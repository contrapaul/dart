import * as THREE from "three";
import { applyLookEnvironment, applyLookToRenderer, resolveLook } from "../render/look";
import type RAPIER from "@dimforge/rapier3d-compat";
import blastersData from "../../data/blasters.json";
import { buildLevel, type BuiltLevel } from "../level/build";
import type { ArenaContext } from "../level/arena";
import { LevelRunner, type LevelEvents } from "../level/level-runner";
import { FALL_LIMIT, carveBounds } from "../game/shared";
import type { BuildInput, BuiltGame, Game, GameHooks } from "../game/game";
import { RiftVisuals } from "./rifts";
import { Stations, useHeldForStations } from "./stations";
import { chosenLevel } from "./levels";
import {
  applyState, campaignUrl, captureState, nextLevel, writeSave,
  type CampaignState, type LiveCarry,
} from "../game/campaign";
import { cardRows, levelPrint, recordTime } from "../game/results";
import { ButtonSystem, type PressEvent } from "../level/buttons";
import {
  HealthPressPlayer, PressSystem,
} from "../level/presses";
import { buildAmbushes } from "../level/ambush";
import { applySky } from "../render/sky";
import { buildLights, type BuiltLights } from "../level/lights";
import { buildGlows, type BuiltGlows } from "../level/glow";
import { QUALITY } from "../render/quality";
import { PlacedFoamers } from "../level/placed";
import foamerData from "../../data/foamers.json";
import { applyStart } from "../level/start";
import { Hazards } from "../level/hazards";
import { Barrels } from "../level/barrels";
import { leakingBarrels } from "../level/props";
import { PhysicsObjects, type PhysicsTarget } from "../level/physics-objects";
import { TriggerRunner } from "../level/triggers";
import { Movers, registerMovables, type Movable } from "../level/movers";
import type { PrimHandle } from "../level/prims";
import type { Vec3 } from "../level/format";
import { autoDoorChanges, isAutoDoor } from "../level/door-slide";
import { KeyPickups } from "../level/key-pickups";
import type { Foamer } from "../foamers/foamer";
import { dartDamageOf } from "../level/breakables";
import { CLOSE_MESSAGE, editorBackUrl, isFramed, spawnFor, type PlayStart } from "../editor/play";

// What only an arena does (ENG-13, LVL-01 stage 3): the lock-in runner, the
// rifts, the exit pad, the banner and the checkpoint restart. The rest of
// the game, the level build included, is shared in src/game/.

// GAME-10b: the same `?level=` choice as the page (src/arena/levels.ts).
// arena main.ts imports this module only once it has found the level.
const CHOSEN = chosenLevel()!;
const LEVEL = CHOSEN.level;
/** The level's id in the campaign order: the `?level=` name, not meta.id. */
const LEVEL_NAME = CHOSEN.name;

/** ED-09: where this run begins, when the editor's Shift+P named a spot. It
 *  overrides the level's player start for this run only: the level file is
 *  not changed, and a restart comes back here too. */
let startOverride: PlayStart | null = null;
/** The spot worked out from the override and the level, once. */
let runStart: PlayStart | null = null;

/** ED-09: the page calls this before the level is built, with the `start`
 *  parameter it read (or null). */
export function setStartOverride(start: PlayStart | null): void {
  startOverride = start;
  runStart = null;
}

/** Where this run begins: the override when there is one, else the level's
 *  own player start. Worked out once, so every restart lands on the same
 *  spot and the level file is read no more than it has to be. */
function startSpot(): PlayStart {
  runStart ??= spawnFor(LEVEL.playerStart, startOverride);
  return runStart;
}

function startPos(): THREE.Vector3 {
  return new THREE.Vector3(...startSpot().pos);
}

function startYaw(): number {
  return startSpot().yaw;
}

/** LVL-05 stage 2: campaign play on this page. `entry` is the state the
 *  level begins with (the save's own, or a fresh one for this level); it is
 *  what a restart inside the level goes back to. */
export interface CampaignOptions {
  campaign: boolean;
  entry: CampaignState | null;
}
const TEST_PAGE: CampaignOptions = { campaign: false, entry: null };

/** The arena's build: the shared pieces plus the built level its doors live
 *  in. */
export interface ArenaBuilt extends BuiltGame {
  level: BuiltLevel;
  /** ED-03: the level's hazard prims. Built here, before the nav grid is
   *  baked, so Foamers path round them (ED-03b). */
  hazards: Hazards;
  /** ED-32: the level's lights, built here with the sky. */
  lights: BuiltLights;
  /** R4-24: the real lights of the level's glowing prims. */
  glows: BuiltGlows;
}

/** Builds the level file's geometry in the shared game's build hook. */
export function buildArena({ rapier, world, scene, mesherPool, renderer }: BuildInput): ArenaBuilt {
  // ED-01: the level's sky, before its geometry goes in.
  applySky(scene, LEVEL.sky);
  const level = buildLevel(LEVEL, rapier, world, mesherPool, scene);
  const hazards = new Hazards(LEVEL.prims ?? [], scene);
  // ED-32: the level's lights and lighting, after the sky, before the
  // geometry goes in.
  const lights = buildLights(scene, LEVEL, QUALITY.preset);
  // R4-24: the real lights of the glowing prims, built here with the hazards.
  const glows = buildGlows(scene, LEVEL, QUALITY.preset);
  // R3-06 (the lead, from its request): the level's look in the game too,
  // as the editor view shows it. The low preset has no sky light.
  const look = resolveLook(LEVEL.lighting?.gi, undefined, !QUALITY.preset.shadows && !QUALITY.preset.antialias);
  applyLookToRenderer(renderer, look);
  applyLookEnvironment(renderer, scene, LEVEL.sky, look);
  return {
    hazards,
    lights,
    glows,
    impacts: level.impacts,
    blockedAt: hazards.blocksAt,
    voxels: level.voxels,
    voxelMesh: level.voxelMesh,
    // ENV-01 review: the game counts carves against the level's crates
    // only if the page hands them over.
    crates: level.crates,
    navBounds: level.navBounds,
    spawn: startPos(),
    yaw: startYaw(),
    level,
  };
}

export interface ArenaExtras {
  hooks: Partial<GameHooks<ArenaBuilt>>;
  /** For the dev hook and the browser checks. */
  runner: LevelRunner;
  /** ED-01: the Foamers the level placed by hand. A trigger waking one
   *  calls `placed.wake(ids)` (ED-07). */
  placed: PlacedFoamers;
  /** ED-31: the move action's registry. A later kind (a light, a physics
   *  object, a model) plugs in with `register(id, apply)`. */
  movers: Movers;
}

export function arenaExtras(
  g: Game<ArenaBuilt>,
  campaign: CampaignOptions = TEST_PAGE,
): ArenaExtras {
  const { audio, foamers, hud, health, player, loadout, built, scene, pickups, camera, melee } = g;
  // g.ui, not a destructured copy: the UI controller is built after this
  // hook returns (src/game/game.ts). ENV-03: rapier and world come here too,
  // for the mod stations; input, finisher and vacuum are read from g in the
  // step hook, where the tools own the use key first.
  const { level } = built;
  // R4-22: the hazard cuber source. Also wired in game.ts from the built
  // level, the same call, idempotent.
  g.impacts.setHazards(built.hazards ?? null);
  // ED-06: the prims that break by hit points, built with the level.
  const breakables = level.breakables;
  // ED-35: the imported models that break by hit points (a voxel one that
  // went over the cap falls back to this).
  const modelBreakables = level.modelBreakables;

  // LVL-02a: the level file's ammo boxes: they refill the loadout's
  // blasters in place, and they respawn on every restart (respawnAtEntry)
  // so a collected box comes back.
  pickups.blasters = loadout.blasters;
  pickups.loadLevelBoxes(LEVEL);

  // LVL-05 stage 2: the carried state, read from the live game and put back
  // on it. The campaign's own blasters and health go through it; the test
  // page never does.
  // Only the blasters the player owns: carrying every blaster in the
  // loadout would hand the campaign all eight after its first level.
  // A restore asks for every blaster (`everyBlaster`), because the state
  // itself decides the owned set and it is applied after this list is
  // built: filtering here would restore only the blasters owned a moment
  // before the restore, leaving a carried blaster's ammo at its full start.
  // The mag and the reserve are accessors onto the real blaster: a plain
  // copy would be written by applyState and thrown away, leaving the game's
  // ammo at its full start while the health (a real object) came back right.
  const live = (everyBlaster = false): LiveCarry => ({
    blasters: loadout.blasters
      .map((b, i) => ({
        id: loadout.ids[i]!,
        get mag() { return b.mag; },
        set mag(v: number) { b.mag = v; },
        get reserve() { return b.reserve; },
        set reserve(v: number) { b.reserve = v; },
        loaded: b.loaded,
      }))
      .filter((b) => everyBlaster || loadout.owns(b.id)),
    health,
    setOwned: (ids) => loadout.setOwned(ids),
    // MEL-01: the hand weapons a campaign owns. A state naming none means
    // the sword was not found yet, so the key is the bash and the view stays
    // away. The test page never reaches here (it never applies a state) and
    // keeps its melee armed.
    melee: [...melee.ownedIds],
    setOwnedMelee: (ids) => melee.setOwned(ids),
  });
  // ED-01: outside the campaign, a level's own start block decides what the
  // player holds: only its blasters (the first held), the hand weapons in
  // its list (the first held), and its health. A level with none leaves the
  // test page's full loadout. R4-12: a level owning more than one hand
  // weapon owns them all; the first named is the active one.
  const applyLevelStart = () => {
    if (campaign.campaign || !LEVEL.start) return;
    const startMelee = LEVEL.start.melee ?? [];
    if (startMelee.length) {
      melee.setOwned(startMelee);
      const first = startMelee[0]!;
      if (melee.weaponId !== first) melee.select(first);
    }
    applyStart(LEVEL.start, { loadout, health, melee });
  };
  applyLevelStart();
  if (campaign.campaign && campaign.entry) {
    // The level starts with what the player carried in (a Continue, or a
    // level after one that was finished), and that is the state a restart
    // comes back to. It is written now as well as at the exit: a player who
    // leaves mid-level has a save that names this level, so Continue starts
    // it over from here rather than from the level before.
    applyState(campaign.entry, live(true));
    writeSave(campaign.entry);
  }

  const banner = document.querySelector<HTMLDivElement>("#banner")!;
  const bannerText = document.querySelector<HTMLSpanElement>("#bannerText")!;
  const complete = document.querySelector<HTMLDivElement>("#complete")!;
  // LVL-05 stage 2: the end screen. The result card is on every level; the
  // ways on are the campaign's, and everywhere else has Play again.
  const completeName = document.querySelector<HTMLParagraphElement>("#completeName");
  const completeStats = document.querySelector<HTMLDListElement>("#completeStats");
  const completeNext = document.querySelector<HTMLButtonElement>("#nextLevel");
  const completeMenu = document.querySelector<HTMLButtonElement>("#mainMenu");
  const completeEnd = document.querySelector<HTMLParagraphElement>("#actEnd");
  const completePlayAgain = document.querySelector<HTMLButtonElement>("#playAgain");
  /** The next level in the order, or null after the last one. */
  const nextId = campaign.campaign ? nextLevel(LEVEL_NAME) : null;
  // Seconds on the level's clock: counts while the level is being played,
  // stops on the end screen, and starts fresh on a full restart. A retry from
  // a checkpoint is the same run, so the clock and the counts go on.
  let levelTime = 0;
  let timing = true;
  // The result card's counts are the game's own running totals, less what
  // they were when this run began.
  const runBase = { finishers: 0, parries: 0 };
  function newRun(): void {
    levelTime = 0;
    timing = true;
    runBase.finishers = g.finisher.finished;
    runBase.parries = g.shield.parries;
    // The old run's checkpoint is past fights this run has not won.
    triggerCheckpoint = null;
  }
  // Read before play starts. A test run from the Map Builder keeps no best
  // time: it may begin anywhere (Shift+P).
  const print = editorBackUrl(location.search) || startOverride ? null : levelPrint(LEVEL);

  // LVL-02b: a level's arenas play in file order. One RiftVisuals per arena
  // (so two arenas may reuse a rift id), and only the current arena's seams
  // ever glow.
  const arenas = LEVEL.arenas ?? [];
  const riftSets = arenas.map((arena) => new RiftVisuals(arena.rifts));
  for (const set of riftSets) scene.add(set.group);
  let currentSet = riftSets[0];

  /** Dim every arena's rifts, then put the current arena's into `state`. */
  function setRifts(state: "dim" | "open"): void {
    for (const set of riftSets) set.setAll("dim");
    currentSet?.setAll(state);
  }

  const start = startPos();
  const _playerPos = new THREE.Vector3();
  const _riftFeet = new THREE.Vector3();
  const _riftFacing = new THREE.Vector3();
  const _padPos = new THREE.Vector3();
  const _aimDir = new THREE.Vector3();
  const _ambushFeet = new THREE.Vector3();
  let swingsSeen = 0;

  /** The player's feet as a vector: the controller exposes the height as
   *  a number, and the eye helper is the only way to read x and z. */
  function feetPos(out: THREE.Vector3): THREE.Vector3 {
    return player.eye(1, out).setY(player.feet);
  }

  let bannerTimer = -1;
  function showBanner(text: string, seconds: number): void {
    bannerText.textContent = text;
    banner.hidden = false;
    bannerTimer = seconds;
  }

  const events: LevelEvents = {
    setDoor(id, state) {
      const door = level.doors.get(id);
      if (!door || door.state === state) return;
      door.setState(state);
      audio.play("LV-door", { position: doorMeshPos(id) });
    },
    spawn(foamerId, rift, promoted) {
      // GAME-10a: the id in the file is the type (the validator checked it
      // exists in the rigs, and every rig id has a spec entry).
      // LVL-04b: a promoted spawn gets the mini-boss health and plates.
      _riftFeet.set(rift.pos[0], rift.pos[1], rift.pos[2]);
      _riftFacing.copy(player.eye(1, _playerPos));
      const f = foamers.spawn(_riftFeet, _riftFacing, foamerId, promoted, true);
      if (!f) return false;
      audio.play("FX-spawn", { position: _riftFeet });
      return true;
    },
    onLocked() {
      showBanner("Clear the arena", 2.2);
      setRifts("dim");
      audio.play("LV-arena-lock");
    },
    onWaveStart(wave, index, count) {
      void wave; void count;
      const total = runner.currentArena?.waves.length ?? 1;
      showBanner("Wave " + (index + 1) + " of " + total, 1.8);
      setRifts("open");
      audio.play("LV-rift-open");
      audio.play("LV-wave");
    },
    onCleared() {
      showBanner("Arena clear", 2.5);
      setRifts("dim");
      audio.play("LV-arena-clear");
    },
    onEscaped() {
      // LVL-03b: the hall's drop ends the chase. The Swarmers up there
      // cannot follow, so they are taken off the board here rather than left
      // to block anything later. No banner: the Rings's own arena start
      // follows, and this is not a clear.
      foamers.clear();
      setRifts("dim");
    },
    onArenaStart(arena, index) {
      void arena;
      // The arenas after this one keep their file door states (every runner
      // was built at construction), so only the visuals move here.
      currentSet = riftSets[index];
      setRifts("dim");
      if (arenas.length > 1) showBanner("Arena " + (index + 1) + " of " + arenas.length, 2.2);
    },
    onLevelCleared() {
      setRifts("dim");
    },
  };

  const runner = new LevelRunner(arenas, events);

  // ENV-04: the level's crushes, built by the page in buildLevel and kept
  // here with the buttons and the stations. Their swims run every step on
  // their own timer (phase in the file off the others); a level without
  // any builds an empty system, so a level without presses plays as
  // before (the ENV-01 rule: built here, so the page runs them and not
  // only the unit tests). `pressPlayer` is the page's own example, through
  // the page's own health and the usual go-down (ENV-04's `HealthPressPlayer`).
  // Review: g.ui is built after this hook returns (see the top of this
  // function), so the press reads it when a crush lands, never here: handed
  // over now it was null and the first crush threw.
  const pressUi = {
    get paused() { return g.ui.paused; },
    get poppedOut() { return g.ui.poppedOut; },
    pop: () => g.ui.pop(),
  };
  const pressPlayer = new HealthPressPlayer(health, pressUi, hud, audio);
  // ED-03: the level's hazard prims (a lake, lava). Their ticks land
  // through the press's own path (crush: no grace, so every tick counts,
  // the HUD flash, the hurt sound and the go-down), Foamers take theirs as
  // a hit that is not a dart, and the slow scales the walk.
  const { hazards } = built;
  // ED-03b: a hazard a trigger shows or hides changes where Foamers walk.
  hazards.onChanged = (minX, minZ, maxX, maxZ) => g.levelAI.carveChanged(minX, minZ, maxX, maxZ);
  const presses = new PressSystem(level.presses);

  // GAME-10m: the ambushes. A level's hidden F12s live here, not in the
  // FoamerSystem's lists (that is what makes them inert: nothing to draw,
  // collide with, path or damage, and the wave and level counters, which
  // read foamers.live and the alive list, cannot see them). Waking builds
  // one through the ordinary spawn, carves the growth open around it and
  // starts the pounce at once. The counts of the growths' voxels are
  // taken now, after buildLevel filled the volume: a growth holding fewer
  // than its count is a growth losing voxels, and wakes its ambusher.
  // The burst's carve goes to the page's own island and grid path.
  const ambushes = buildAmbushes(LEVEL, foamers, level.voxels, level.voxelMesh, player);
  ambushes.countVoxels();
  ambushes.onCarveReport = (removed) => {
    // What game.ts's carve report does for a dart carve, for the burst's
    // own hole (a growth has no crates, so crates.take is not needed).
    g.pieces.afterCarve(level.voxelMesh, removed);
    const box = carveBounds(level.voxelMesh, removed);
    if (box) g.levelAI.carveChanged(box[0], box[1], box[2], box[3]);
  };

  // ENV-02: the level's buttons, wired to the door verb above. The press
  // runs the action through `events.setDoor`, so a button opens a door the
  // same way the lock-in does, sound and all.
  const buttons = new ButtonSystem(level.buttons, (open) => events.setDoor(open, "open"), g.world);
  function playPress(e: PressEvent | null): void {
    if (!e) return;
    audio.play(e.opened ? "ENV-button-press" : "ENV-button-dead", { position: e.pos });
    // ED-31: a placed button needs no action of its own: its pressed
    // triggers act. A dead click (the button was already pressed) is not a
    // press. An ENV-02 button keeps its door action as well.
    if (e.opened) triggers.pressed(e.id);
  }

  // ED-31: the move action. Every thing a move may name registers an apply
  // that puts it at its rest transform plus an offset and a turn, so a move
  // is measured from where the level put it. A button mounted on a thing
  // (`on`) rides on it.
  const movers = new Movers();
  const centreOf = (id: string): Vec3 => {
    const thing = [...(LEVEL.prims ?? []), ...(LEVEL.props ?? []), ...(LEVEL.buttons ?? [])]
      .find((t) => t.id === id);
    return thing ? ([...thing.pos] as Vec3) : [0, 0, 0];
  };
  const movables: Movable[] = [];
  const propParts = new Map<string, PrimHandle[]>();
  for (const [id, handle] of level.prims) {
    const move = handle.move;
    if (!move) continue;
    // A prop's parts are `<prop id>#<n>`: the prop's id is the thing.
    const hash = id.indexOf("#");
    if (hash < 0) {
      movables.push({ id, apply: (x, y, z, turn) => move([x, y, z], turn) });
      continue;
    }
    const base = id.slice(0, hash);
    const list = propParts.get(base) ?? [];
    list.push(handle);
    propParts.set(base, list);
  }
  for (const [id, parts] of propParts) {
    const centre = centreOf(id);
    movables.push({ id, apply: (x, y, z, turn) => {
      for (const part of parts) part.move!([x, y, z], turn, centre);
    } });
  }
  for (const b of level.buttons) {
    const onId = b.spec.on;
    movables.push({
      id: b.id,
      apply: (x, y, z, turn) => b.move([x, y, z], turn, b.spec.pos),
      on: onId ? {
        id: onId,
        apply: (x, y, z, turn) => b.move([x, y, z], turn, centreOf(onId)),
      } : undefined,
    });
  }
  registerMovables(movers, movables);
  // The dart's own hit chain ends with this: a cap that stopped the dart is
  // a press. `impacts` and the Foamers wrap `onHit` in front of it, so this
  // runs after them and does not disturb them.
  const dartOnHit = g.darts.onHit;
  g.darts.onHit = (hit) => {
    dartOnHit(hit);
    playPress(buttons.pressByCollider(hit.collider, hit.point));
    // ED-06: a breakable takes the damage that dart deals a Foamer, and a
    // dart stuck in one is freed when it breaks (the barrel's own rule).
    breakables.dartHit(hit, dartDamageOf(hit.type));
    modelBreakables.dartHit(hit, dartDamageOf(hit.type));
  };

  // ED-06: the hit point breakables. They are built with the level; here
  // they get the game's debris system, the sounds of a hit and a break, and
  // the explosion's own hook (chained, so the blast FX still plays).
  breakables.debris = g.debris;
  breakables.onDamage = (_b, _amount, at) => audio.play("DT-hit-wood", { position: at });
  breakables.onBreak = (b, at) => {
    audio.play("FX-chunk", { position: at });
    g.darts.releaseInSphere(at, b.radius);
  };
  modelBreakables.debris = g.debris;
  modelBreakables.onDamage = (_b, _amount, at) => audio.play("DT-hit-wood", { position: at });
  modelBreakables.onBreak = (b, at) => {
    audio.play("FX-chunk", { position: at });
    g.darts.releaseInSphere(at, b.radius);
  };
  g.explosion.onBlast = (point, profile) => {
    breakables.blast(point, profile);
    modelBreakables.blast(point, profile);
  };

  // ENV-03: the mod stations (E13). A level with none builds an empty set
  // and the page never reads the use key for them, so a level without
  // stations plays as before (the ENV-01 lesson: built here, in the same
  // place the crates are handed to the game, so they reach the arena
  // page and not only the unit tests). A grant is claimed (setMod on and
  // on in the data), so it stays for the run, as the shield does; the
  // restart's respawnAtEntry below resets the spent flags.
  const stations = new Stations(g.rapier, g.world, scene, LEVEL.stations ?? []);

  // ED-33: the level's physics objects, built here like the barrels. A
  // dart shoves one and a blast throws it; a fast one that meets the player
  // or a Foamer hurts it once per contact (the targets below). Breakable
  // ones burst into chunks through the same debris system as ED-06's.
  const physics = new PhysicsObjects(g.rapier, g.world, scene, LEVEL.physics ?? []);
  physics.debris = g.debris;
  // ED-31 with ED-33 and ED-32 (the lead, at merge): a move carries physics
  // objects and lights too. A mover hands each apply the offset and turn
  // from rest; a physics object moves by the step since its last one, so
  // where it has rolled to since is kept.
  for (const o of LEVEL.physics ?? []) {
    const last = { x: 0, y: 0, z: 0, turn: 0 };
    movers.register(o.id, (x, y, z, turn) => {
      physics.moveBy(o.id, new THREE.Vector3(x - last.x, y - last.y, z - last.z));
      if (turn !== last.turn) physics.turnBy(o.id, turn - last.turn);
      Object.assign(last, { x, y, z, turn });
    });
  }
  for (const l of LEVEL.lights ?? []) {
    const handle = built.lights.handles.get(l.id);
    if (!handle) continue;
    const rest = new THREE.Vector3(...l.pos);
    const target = handle.light instanceof THREE.SpotLight ? handle.light.target : null;
    const restTarget = target ? target.position.clone() : null;
    movers.register(l.id, (x, y, z) => {
      handle.light.position.set(rest.x + x, rest.y + y, rest.z + z);
      if (target && restTarget) target.position.set(restTarget.x + x, restTarget.y + y, restTarget.z + z);
    });
  }
  physics.onBreak = (o, at) => {
    audio.play("FX-chunk", { position: at });
    g.darts.releaseInSphere(at, Math.hypot(...o.spec.size) / 2);
  };
  // A capsule's radius, read off the collider the game already made: the
  // player's and a Foamer's, so no size is repeated here.
  const capsuleOf = (c: RAPIER.Collider) => c.shape as unknown as { radius: number; halfHeight: number };
  const _physPos = new THREE.Vector3();
  physics.targets = (): PhysicsTarget[] => {
    const p = capsuleOf(player.collider);
    const list: PhysicsTarget[] = [{
      key: "player",
      position: new THREE.Vector3().copy(player.eye(1, _physPos)).setY(player.feet + p.halfHeight + p.radius),
      radius: p.radius,
      hit: (amount) => { health.damage(amount, "physics"); },
    }];
    for (const f of foamers.list) {
      if (f.state === "down") continue;
      list.push({
        key: "foamer" + f.root.handle,
        position: f.centre.clone(),
        radius: capsuleOf(f.capsule).radius,
        hit: (amount) => foamers.parryDamage(f, amount),
      });
    }
    return list;
  };
  const physicsHit = g.darts.onHit;
  g.darts.onHit = (hit) => {
    physicsHit(hit);
    physics.onDartHit(hit);
  };
  const physicsBlast = g.explosion.onBlast;
  g.explosion.onBlast = (point, profile) => {
    physicsBlast(point, profile);
    physics.blast(point, profile);
  };

  // The level's leaking barrels (editor props), run as the Range runs its
  // own (ENV-05): a dart punctures one after the rest of the hit chain, a
  // blast that reaches one sets it off a chainDelay later, and darts stuck
  // in one come loose when it goes. A level with none builds an empty set.
  const barrels = new Barrels(g.rapier, g.world, scene, g.debris, g.explosion, leakingBarrels(LEVEL));
  const barrelsHit = g.darts.onHit;
  g.darts.onHit = (hit) => {
    barrelsHit(hit);
    barrels.hit(hit);
  };
  barrels.onGone = (centre, radius) => g.darts.releaseInSphere(centre, radius);
  const barrelsExplode = g.explosion.onExplode;
  // R4 review (GPU1, finding 1): the profile goes through, or the blast's
  // sound and kick fall back to the defaults.
  g.explosion.onExplode = (p, radius, profile) => {
    barrelsExplode(p, radius, profile);
    barrels.onBlast(p, radius);
  };
  const blasterName = (id: string) =>
    (blastersData as Record<string, { name?: string }>)[id]?.name ?? id;
  stations.onGranted = (it) => {
    showBanner(it.mod + " taken: " + blasterName(it.blaster), 2.2);
    audio.play("ENV-station-grant", { position: it.point });
  };
  stations.onNeedBlaster = (it) => {
    showBanner(blasterName(it.blaster) + " required", 2.2);
    audio.play("ENV-station-spent", { position: it.point });
  };
  stations.onSpent = (it) => audio.play("ENV-station-spent", { position: it.point });

  const _stationEye = new THREE.Vector3();
  const _stationFwd = new THREE.Vector3();

  function doorMeshPos(id: string): THREE.Vector3 {
    // The level's own doors (ED-01) are in level.doors as well as the arenas'.
    const door = level.doors.get(id);
    return new THREE.Vector3(...(door ? door.pos : [0, 0, 0]));
  }

  const arenaCtx: ArenaContext = { playerPos: [0, 0, 0], aliveCount: 0, aliveHealth: 0 };

  /** Reaching the exit pad ends the level (BLOCKOUT 4: a lit pad behind
   *  the locked door). A box test is enough; the pad is flat. */
  function onExitPad(): boolean {
    const e = LEVEL.exit;
    const p = feetPos(_padPos);
    return Math.abs(p.x - e.pos[0]) <= e.size[0] / 2
      && Math.abs(p.y + 0.9 - e.pos[1]) <= e.size[1] / 2 + 1.2
      && Math.abs(p.z - e.pos[2]) <= e.size[2] / 2;
  }

  /** A player who pops restarts at the current arena's entry, not the level
   *  start, with that arena back to waiting and the Foamers cleared. The
   *  earlier arenas stay cleared (the card's checkpoint rule). The voxels
   *  stay as they are. */
  function entryPos(): THREE.Vector3 {
    // ED-07b: a trigger's checkpoint wins over the arenas' own.
    if (triggerCheckpoint) return triggerCheckpoint.clone();
    const arena = runner.currentArena;
    return new THREE.Vector3(...(arena?.checkpointPos ?? LEVEL.playerStart.pos));
  }

  /** `all` is a full level restart (Play again, a fall out of the world);
   *  otherwise only the current arena goes back to waiting. */
  function respawnAtEntry(all: boolean): void {
    health.reset();
    // LVL-05 stage 2: a restart goes back to the state the level began with,
    // not to a fresh loadout. The campaign's entry state is that answer; the
    // test page keeps the old full refill below.
    const entry = campaign.campaign ? campaign.entry : null;
    player.teleport(entryPos());
    player.pitch = 0;
    foamers.clear();
    // ED-01: the placed Foamers come back with the ammo boxes.
    // R4 review (GPU1, finding 3): the old tags go before the fresh spawn,
    // not after it in resetEditorLogic (that wiped the new ones too, so a
    // killed trigger on a placed Foamer never fired after a restart).
    tagged.length = 0;
    placed.spawnAll();
    pickups.clear();
    pickups.loadLevelBoxes(LEVEL); // LVL-02a: the file boxes come back
    stations.reset(); // ENV-03: the stations grant again on a restart
    barrels.reset(); // the leaking barrels come back whole
    presses.reset(); // ENV-04: the heads are back up on their own timers
    // GAME-10m: the woken ambusher goes with the other Foamers and the
    // hidden ones go back to their growths. The carved voxels stay as
    // they are (the rule of every restart here), so the growth counts are
    // retaken: a growth already opened hides its F12 in the hole rather
    // than wake it on the spot for a loss it took before the restart.
    ambushes.reset();
    hud.clearFlash();
    if (entry) {
      applyState(entry, live(true));
    } else {
      // ED-01: a level's own start comes back on a retry too, health and
      // held blaster included.
      applyLevelStart();
      // Back to the ammo the player had at the start: there are no pickups
      // yet, so a retry with what was left could not win the arena.
      for (const b of loadout.blasters) {
        b.refill();
        b.reserve = b.spec.reserveStart;
      }
    }
    if (all) {
      runner.resetAll();
    } else {
      runner.resetCurrent();
    }
    // ED-07b: the editor's logic goes back to the level's start on every
    // restart (the Foamers it spawned were just cleared, so a half run
    // fight could never finish); the trigger checkpoint is kept, so the
    // player comes back past the fights already won. Hidden prims, hazards
    // and the level's own doors go back to the file's states, keys to the
    // floor.
    resetEditorLogic();
    // ENV-02: the doors are back to the file's states, so the buttons are
    // back to unpressed, lit again and able to open them.
    buttons.reset();
    // ED-06: every breakable comes back, hit points and all. Only a full
    // restart puts them back (the checkpoint rule keeps the level's other
    // damage: a retry inside an arena does not refill the walls).
    // ED-33 and ED-35: the physics objects and the breakable models go back
    // where the level put them, whole.
    if (all) {
      breakables.reset();
      modelBreakables.reset();
      physics.reset();
    }
    setRifts("dim");
  }

  function showComplete(): void {
    complete.hidden = false;
    timing = false;
    audio.play("LV-exit");
    if (completeName) completeName.textContent = LEVEL.meta.name;
    const before = print === null ? undefined : recordTime(LEVEL_NAME, print, levelTime);
    completeStats?.replaceChildren(...cardRows({
      seconds: levelTime,
      target: LEVEL.meta.targetSeconds,
      finishers: g.finisher.finished - runBase.finishers,
      parries: g.shield.parries - runBase.parries,
      health: health.hp,
      healthMax: health.max,
    }, before).flatMap((row) => {
      const label = document.createElement("dt");
      label.textContent = row.label;
      const value = document.createElement("dd");
      value.textContent = row.value;
      if (row.note) {
        const note = document.createElement("b");
        note.textContent = row.note;
        value.append(" ", note);
      }
      return [label, value];
    }));
    if (campaign.campaign) {
      // LVL-05 stage 2: the campaign's own panel: Next level or the act's
      // end instead of Play again. The carried state is written now, so a
      // Continue reads the finish.
      if (completeMenu) completeMenu.hidden = false;
      if (completeNext) completeNext.hidden = nextId === null;
      if (completeEnd) completeEnd.hidden = nextId !== null;
      if (completePlayAgain) completePlayAgain.hidden = true;
      // After the last level of the order there is no next one to carry
      // into, so the save goes back to the level's entry state: Continue
      // replays the last level from where it began, not from a finished
      // run at whatever health was left.
      const state = nextId === null && campaign.entry
        ? campaign.entry
        : captureState(LEVEL_NAME, live());
      writeSave(state);
    }
    g.ui.setPaused(true);
  }

  /** LVL-05 stage 2: the end screen's two ways on, from the buttons and the
   *  keys. Next level starts the next one with what the player carried;
   *  Main menu goes to the title, where Continue picks the save up. */
  function goNext(): void {
    if (nextId === null) return;
    location.href = campaignUrl(nextId);
  }
  function goMenu(): void {
    location.href = "/";
  }

  /** A full restart: every arena back to waiting and the player at the level
   *  start. Rebuilding the carved voxels is out of scope; the shell is never
   *  destructible, so the level still walks. */
  function restartLevel(): void {
    newRun(); // first: a level's own start trigger may set a checkpoint
    respawnAtEntry(true);
    player.teleport(start);
    player.yaw = startYaw();
  }
  function levelReset(): void {
    complete.hidden = true;
    newRun(); // first: a level's own start trigger may set a checkpoint
    respawnAtEntry(true);
    player.teleport(start);
    player.yaw = startYaw();
  }

  // ED-09: a run started from the editor gets a way back to it in the pause
  // panel. The button is made here rather than in arena.html, so the page
  // keeps its own markup and a run from anywhere else has no button.
  const backUrl = editorBackUrl(location.search);
  // ED-11: in the editor's frame the way back is a message to the editor,
  // which removes the frame. The page itself goes nowhere, or the editor
  // would load inside its own frame.
  const framed = backUrl !== null && isFramed(location.search) && window.parent !== window;
  if (backUrl) {
    const goBack = () => {
      if (framed) window.parent.postMessage(CLOSE_MESSAGE, location.origin);
      else location.href = backUrl;
    };
    const backButton = (id: string) => {
      const back = document.createElement("button");
      back.type = "button";
      back.id = id;
      back.textContent = "Back to the editor";
      back.addEventListener("click", goBack);
      return back;
    };
    const panel = document.querySelector<HTMLDivElement>("#pausemenu .panel");
    const restart = document.querySelector<HTMLButtonElement>("#restartBtn");
    if (panel) {
      const back = backButton("backToEditor");
      if (restart) restart.after(back);
      else panel.append(back);
    }
    if (framed) {
      // No title menu: the status line's "Click to play" is the whole card.
      document.body.classList.add("framed");
      // The shared UI writes "Esc to pause" on the status line; here Esc
      // goes back, so the line says that instead whenever it is written.
      const statusLine = document.querySelector<HTMLParagraphElement>("#status");
      if (statusLine) {
        const fix = () => {
          if (statusLine.textContent === "Click to play. Esc to pause.") {
            statusLine.textContent = "Click to play. Esc goes back to the editor.";
          }
        };
        new MutationObserver(fix).observe(statusLine, { childList: true, characterData: true, subtree: true });
        fix();
      }
      // The end screens keep their own buttons and gain the way back.
      document.querySelector("#complete .choices")?.append(backButton("completeBackToEditor"));
      document.querySelector("#popped")?.append(backButton("poppedBackToEditor"));
      // Esc releases the mouse, and in a test run that means back to the
      // editor, with no pause panel. The end screens release it too, and
      // they stay up.
      document.addEventListener("pointerlockchange", () => {
        if (!document.pointerLockElement && g.ui.started && !g.ui.poppedOut && complete.hidden) goBack();
      });
      // Before the first click there is no mouse to release.
      window.addEventListener("keydown", (e) => {
        if (e.code === "Escape" && !g.ui.started) goBack();
      });
    }
  }

  // The end screen's buttons (only the campaign's panel shows them).
  completeNext?.addEventListener("click", goNext);
  completeMenu?.addEventListener("click", goMenu);
  // Enter is Next level, Esc is Main menu, and only while the panel is up
  // (the game's own Esc pauses). Captured before the input's own listener
  // gets the key, so a pause does not open behind the panel.
  window.addEventListener("keydown", (e) => {
    if (complete.hidden || !campaign.campaign) return;
    if (e.code === "Enter" && !e.repeat) {
      e.preventDefault();
      e.stopPropagation();
      goNext();
    } else if (e.code === "Escape" && !e.repeat) {
      e.preventDefault();
      e.stopPropagation();
      goMenu();
    }
  }, true);

  // The arena issues its own spawns at the rifts, so the old spawner stays
  // off on this page: the wave runner owns the count.
  foamers.spawnCount = 0;

  // ED-01: the level's placed Foamers stand where the file puts them, every
  // load and every restart (respawnAtEntry above clears the board, so the
  // spawn goes in again beside the pickups).
  const placed = new PlacedFoamers(LEVEL.foamers ?? [], foamers);
  // R4-02: the live cap is the level's need: every placed Foamer (sight or
  // trigger woken) plus the data's max for arena waves on top, at most
  // levelMax (review at merge: max(placed, 12) left no room for a wave
  // while 30 placed ones stood). A Foamer past it queues and spawns as
  // room comes.
  foamers.spawnCap = Math.min(
    foamerData.spawner.levelMax,
    (LEVEL.foamers ?? []).length + foamerData.spawner.max,
  );
  // R4-02: a live Foamer going out of the world frees a slot: try the queue.
  foamers.onRemoved = () => placed.retryQueue();

  // ED-07b: the editor's when/do triggers (src/level/triggers.ts) on this
  // page. Every Foamer a trigger can count carries a tag (its placed id, or
  // the spawn action that made it); a tagged Foamer that is down or gone is
  // reported once. A spawn the system refuses (the live cap) waits and is
  // tried again each step, or a "killed all" over it could never fire.
  const tagged: { f: object; tag: string }[] = [];
  const pendingSpawns: { foamer: string; at: string; tag: string; promoted: boolean }[] = [];
  const spawnPoints = new Map((LEVEL.spawnPoints ?? []).map((r) => [r.id, r] as const));
  let triggerCheckpoint: THREE.Vector3 | null = null;
  const _spawnFeet = new THREE.Vector3();
  placed.onSpawned = (id, f) => tagged.push({ f, tag: id });
  function trySpawn(foamer: string, at: string, tag: string, promoted: boolean): boolean {
    const r = spawnPoints.get(at);
    if (!r) return true; // the validator rejects a file naming no such point
    _spawnFeet.set(r.pos[0], r.pos[1], r.pos[2]);
    const f = foamers.spawn(_spawnFeet, player.eye(1, _riftFacing), foamer, promoted, true);
    if (!f) return false;
    tagged.push({ f, tag });
    audio.play("FX-spawn", { position: _spawnFeet });
    return true;
  }
  const levelDoorIds = new Set((LEVEL.doors ?? []).map((d) => d.id));
  const levelDoorStart = new Map((LEVEL.doors ?? []).map((d) => [d.id, d.lock === "none" && !isAutoDoor(d) ? "open" as const : "locked" as const]));
  // BP-16: unlocked sliding doors open for the player or a Foamer nearby.
  const autoDoors = (LEVEL.doors ?? []).filter(isAutoDoor);
  const near: Vec3[] = [];
  // ED-31: a button mounted on a thing goes with it.
  const onButtons = new Map<string, typeof level.buttons>();
  for (const b of level.buttons) {
    if (!b.spec.on) continue;
    const list = onButtons.get(b.spec.on) ?? [];
    list.push(b);
    onButtons.set(b.spec.on, list);
  }
  function setShown(ids: string[], shown: boolean) {
    for (const id of ids) {
      level.prims.get(id)?.setShown(shown);
      breakables.handles.get(id)?.setShown(shown);
      level.models.handles.get(id)?.setShown(shown);
      hazards.setShown(id, shown);
      built.lights.handles.get(id)?.setVisible(shown);
      built.glows.handles.get(id)?.setShown(shown);
      for (const b of onButtons.get(id) ?? []) b.setShown(shown);
      physics.setShown(id, shown);
      if (shown) placed.wake([id]);
    }
  }
  const triggers = new TriggerRunner(LEVEL, {
    spawnOne(foamer, at, tag, promoted) {
      if (!trySpawn(foamer, at, tag, promoted)) pendingSpawns.push({ foamer, at, tag, promoted });
    },
    wake: (ids) => { placed.wake(ids); },
    show: (ids) => setShown(ids, true),
    hide: (ids) => setShown(ids, false),
    move: (ids, by, turn, seconds) => movers.start(ids, by, turn, seconds),
    open: (door) => events.setDoor(door, "open"),
    close: (door) => events.setDoor(door, "locked"),
    message: (text, seconds) => showBanner(text, seconds),
    checkpoint: (pos) => { triggerCheckpoint = new THREE.Vector3(...pos); },
  });
  const keys = new KeyPickups(LEVEL.pickups ?? [], LEVEL.doors ?? []);
  scene.add(keys.group);
  pickups.onTaken = (id) => triggers.taken(id);
  // The HUD line for the keys held: shown only in a level that has keys.
  const keysLine = document.createElement("div");
  keysLine.className = "keys-held";
  keysLine.hidden = true;
  document.body.append(keysLine);
  let keysShown = "";
  function showKeys() {
    const text = keys.held().map((c) => c[0]!.toUpperCase() + c.slice(1) + " key").join("  ");
    if (text === keysShown) return;
    keysShown = text;
    keysLine.textContent = text;
    keysLine.hidden = text === "";
  }
  let keyHintCooldown = 0;
  function resetEditorLogic() {
    pendingSpawns.length = 0;
    for (const id of level.prims.keys()) level.prims.get(id)!.setShown(false);
    for (const h of breakables.handles.values()) h.setShown(false);
    // A button on a thing that starts hidden starts hidden too.
    const hiddenThings = new Set((LEVEL.prims ?? []).filter((p) => p.hidden).map((p) => p.id));
    for (const b of level.buttons) if (b.spec.on) b.setShown(!hiddenThings.has(b.spec.on));
    for (const h of level.models.handles.values()) h.setShown(false);
    for (const p of LEVEL.prims ?? []) if (p.behaviour === "hazard") hazards.setShown(p.id, !p.hidden);
    for (const l of LEVEL.lights ?? []) built.lights.handles.get(l.id)?.setVisible(!l.hidden);
    for (const g of built.glows.handles.values()) g.setShown(!(LEVEL.prims ?? []).find((p) => p.id === g.id)?.hidden);
    for (const [id, state] of levelDoorStart) level.doors.get(id)?.setState(state);
    keys.reset();
    showKeys();
    movers.reset();
    triggers.reset();
    triggers.start();
  }
  placed.spawnAll();
  triggers.start();

  const hooks: Partial<GameHooks<ArenaBuilt>> = {
    step(dt: number) {
      // The arena runs after the Foamers so a cleared wave is seen the same
      // step its last Foamer goes down.
      const at = feetPos(_playerPos);
      arenaCtx.playerPos = [at.x, at.y, at.z];
      arenaCtx.aliveCount = foamers.live - foamers.downed.length;
      // LVL-04b: the Ring's second wave arrives at half the pair's health, so
      // the runner is told what is left, downed ones excluded: theirs is spent.
      let aliveHealth = 0;
      for (const f of foamers.list) if (f.state !== "down") aliveHealth += Math.max(0, f.health);
      arenaCtx.aliveHealth = aliveHealth;
      runner.update(dt, arenaCtx);
      barrels.update(dt);
      // GAME-10m: the wake tests (the player's feet within wakeMetres of
      // a growth, or the growth holding fewer voxels than it was counted
      // with). F12-burst plays where it came out; the woken Foamer's own
      // crouch hiss rides onSound, as the pounce's does.
      for (const w of ambushes.step(dt, feetPos(_ambushFeet))) {
        audio.play("F12-burst", { position: w.at });
      }
      // ENV-04: the crushing toy presses, each on its own timer at every
      // fixed step, so a pause keeps them stopped with the rest. The crush
      // lands through the player's own path (pressPlayer: health.damage,
      // with the grace and the difficulty, and the shield that never blocks
      // it because a head is coming from above), and a Foamer under the head
      // pops the same way a fatal one would through the same pop chain as
      // the finisher (FX-pop and the bar). ENV-press-windup plays at
      // telegraph start, ENV-press-slam at every slam's end.
      pressPlayer.feet.copy(at);
      const pressRes = presses.step(dt, pressPlayer, {
        list: foamers.list,
        pop: (f) => {
          foamers.pop(f);
          hud.popFlash();
          audio.play("FX-pop");
        },
      });
      for (const w of pressRes.windups) audio.play("ENV-press-windup", { position: w.pos });
      for (const s of pressRes.slams) audio.play("ENV-press-slam", { position: s.pos });
      const hz = hazards.update(dt, at, foamers.list);
      if (hz.playerDamage > 0) pressPlayer.crush(hz.playerDamage);
      player.hazardMoveScale = hz.slow;
      for (const [f, amount] of hz.foamerDamage) foamers.parryDamage(f as Foamer, amount);
      // ED-07b: the editor's triggers, keys and key doors.
      for (let i = pendingSpawns.length - 1; i >= 0; i--) {
        const p = pendingSpawns[i]!;
        if (trySpawn(p.foamer, p.at, p.tag, p.promoted)) pendingSpawns.splice(i, 1);
      }
      for (let i = tagged.length - 1; i >= 0; i--) {
        const t = tagged[i]!;
        const f = t.f as Foamer;
        if (f.state === "down" || !foamers.list.includes(f)) {
          tagged.splice(i, 1);
          triggers.killed(t.tag);
        }
      }
      movers.update(dt);
      triggers.update(dt, arenaCtx.playerPos);
      if (autoDoors.length) {
        near.length = 0;
        near.push([at.x, at.y, at.z]);
        for (const f of foamers.list) if (f.state !== "down") near.push([f.centre.x, f.centre.y, f.centre.z]);
        for (const c of autoDoorChanges(autoDoors, near, (id) => level.doors.get(id)?.state)) events.setDoor(c.id, c.state);
      }
      for (const door of level.doors.values()) door.update(dt);
      const doorLocked = (id: string) => levelDoorIds.has(id) && level.doors.get(id)?.state !== "open";
      for (const k of keys.update(dt, at, doorLocked, (id) => events.setDoor(id, "open"))) {
        showBanner(k.colour[0]!.toUpperCase() + k.colour.slice(1) + " key", 1.8);
        audio.play("PU-ammo", { position: k.pos });
        triggers.taken(k.id);
        showKeys();
      }
      keyHintCooldown -= dt;
      if (keyHintCooldown <= 0) {
        const need = keys.neededNear(at, doorLocked);
        if (need) {
          showBanner("Needs the " + need + " key", 1.5);
          keyHintCooldown = 3;
        }
      }
      // ENV-02: a swing presses a button within its own reach and arc, and
      // a step presses a floor one. The melee counts its presses, so a held
      // key does not press a button every step: only a new swing asks.
      if (melee.presses !== swingsSeen) {
        swingsSeen = melee.presses;
        const eye = player.eye(1, _playerPos);
        const fwd = camera.getWorldDirection(_aimDir);
        playPress(buttons.pressNear(eye, fwd, melee.reach, melee.arcDeg, player.collider));
        // ED-06: the same swing takes the damage it deals a Foamer off the
        // first breakable it reaches (the bash's own weaker number included,
        // which is what the melee reports it swung).
        const dmg = melee.damageOf(melee.lastSwung);
        if (dmg > 0) {
          breakables.swing(eye, fwd, melee.reach, dmg, player.collider);
          modelBreakables.swing(eye, fwd, melee.reach, dmg, player.collider);
          physics.swing(eye, fwd, melee.reach, dmg, player.collider);
        }
      }
      playPress(buttons.step(at));

      // ENV-03: the stations take the use key only when no one else does
      // (useHeldForStations: the finisher's press, the vacuum's target, or
      // a tool mid-use takes the key first, so a tool with a target keeps
      // it); a level without stations pays nothing for the call.
      const eye = g.player.eye(1, _stationEye);
      const fwd = g.camera.getWorldDirection(_stationFwd);
      // ED-31: a button set to need the use key is pressed here, within reach
      // and looking at it, and it takes the key before a station does.
      const useKey = g.input.isDown("use");
      const usedButton = useKey
        ? buttons.pressWithUse(eye, fwd, melee.reach, melee.arcDeg, player.collider)
        : null;
      playPress(usedButton);
      const held = useHeldForStations(
        { finisher: g.finisher, vacuum: g.vacuum, useHeld: useKey && !usedButton }, eye, fwd);
      stations.update(dt, eye, fwd, held, loadout);
    },
    afterWorld(dt: number) {
      // LVL-05 stage 2: the end screen's clock, while the level is played. It
      // counts here on the true time: `step` is slowed while Q is held, and
      // slow time must not buy a better time.
      if (timing) levelTime += dt;
      // ED-33: after the step, so the meshes and the contact tests read the
      // bodies' new poses.
      physics.update(dt);
      if (player.feet < FALL_LIMIT) {
        player.teleport(start);
        foamers.clear();
        tagged.length = 0; // the old tags go with the old Foamers
        placed.spawnAll();
        pickups.clear();
        pickups.loadLevelBoxes(LEVEL);
        // ED-06: a fall out of the world is a full restart, so the
        // breakables come back with it.
        breakables.reset();
        physics.reset();
        modelBreakables.reset();
        runner.resetAll();
        setRifts("dim");
      }
      // LVL-02b: the pad only ends the level once every arena has cleared.
      // In a one arena level the door in front of it already kept the player
      // out until the arena was clear.
      if (complete.hidden && !g.ui.poppedOut && runner.state.phase === "complete" && onExitPad()) {
        showComplete();
      }
      if (bannerTimer > 0) {
        bannerTimer -= dt;
        if (bannerTimer <= 0) banner.hidden = true;
      }
    },
    render(dt: number) {
      for (const set of riftSets) set.update(dt);
    },
    stationPrompt(eye, fwd) {
      return stations.prompt(eye, fwd)?.mod ?? null;
    },
    popEffect() {
      hud.popFlash();
      audio.play("FX-pop");
    },
    completeOpen: () => complete.hidden === false,
    overlayAllowed: () => complete.hidden === true,
    onRestart: restartLevel,
    onTryAgain: () => respawnAtEntry(false),
    onPlayAgain: levelReset,
    watchName: "dartArena",
    // The arena's own fields in dartArena.state(), next to the shared ones:
    // the arena being played, its wave, the doors and the complete panel.
    watchState: () => ({
      // LVL-05 stage 2: the carried state the page plays with, and the
      // end screen's clock. `owned` and `ammo` are the same reading the
      // save is written from, so a check can see the carry arrive.
      campaign: campaign.campaign,
      carried: {
        level: LEVEL_NAME, health: health.hp, seconds: levelTime,
        owned: loadout.ids.filter((id) => loadout.owns(id)),
        ammo: Object.fromEntries(loadout.blasters
          .map((b, i) => [loadout.ids[i]!, { mag: b.mag, reserve: b.reserve }])
          .filter(([id]) => loadout.owns(id as string))),
      },
      nextId,
      phase: runner.state.phase,
      // LVL-02b: which arena of the level is being played.
      arena: runner.state.arenaIndex,
      arenaId: runner.state.arenaId,
      arenasCleared: runner.state.arenasCleared,
      wave: runner.state.arena.waveIndex + 1,
      cleared: runner.state.arena.cleared,
      alive: foamers.live - foamers.downed.length,
      doors: Object.fromEntries([...level.doors].map(([id, d]) => [id, d.state])),
      complete: complete.hidden === false,
      // LVL-02a: the ammo boxes are still on the floor.
      ammoBoxes: pickups.count("ammo"),
      // ENV-02: which buttons have been pressed.
      buttons: Object.fromEntries(buttons.ids.map((id) => [id, buttons.isPressed(id)])),
      // ENV-04: which phase each crush is in.
      presses: Object.fromEntries(presses.ids.map((id) => [id, presses.phaseOf(id)])),
      // GAME-10m: which ambushers are still hidden.
      ambushes: Object.fromEntries(ambushes.ids.map((id) => [id, ambushes.isHidden(id)])),
      // ED-01: which placed Foamers are still waiting for their trigger.
      placedFoamers: placed.waitingIds,
      // ED-06: the hit points left in each breakable (0 once broken).
      breakables: Object.fromEntries(
        breakables.list.map((b) => [b.prim.id, b.alive ? b.hp : 0])),
      // ED-33: the hit points left in each breakable physics object.
      physicsObjects: Object.fromEntries(
        physics.list.filter((o) => o.maxHp > 0).map((o) => [o.spec.id, o.alive ? o.hp : 0])),
      // ED-35: the same for the imported breakable models.
      models: Object.fromEntries(
        modelBreakables.list.map((b) => [b.model.id, b.alive ? b.hp : 0])),
    }),
  };

  return { hooks, runner, placed, movers };
}
