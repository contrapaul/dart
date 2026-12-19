import materialsData from "../../data/materials.json";
import rigData from "../../data/foamer-rigs.json";
import foamerData from "../../data/foamers.json";
import dartsData from "../../data/darts.json";
import blastersData from "../../data/blasters.json";
import meleeData from "../../data/melee.json";
import type { Arena, Floor, Level, Piece, PieceVolume, Prim, ShellBox, Terrain, TriggerDo } from "./format";
import buttonData from "../../data/buttons.json";
import surfaceData from "../../data/surfaces.json";
import pressTuning from "../../data/press.json";
import hazardData from "../../data/hazards.json";
import editorData from "../../data/editor.json";
import renderData from "../../data/render.json";
import playerData from "../../data/player.json";
import { isPropKind } from "./props";

/** LVL-REF: a library model id is a plain id (letters, digits, dashes), so
 *  it cannot point outside the library folder. */
export const LIBRARY_ID = /^[a-z0-9][a-z0-9-]*$/;

// Checks a level file against design/levels/BLOCKOUT.md section 5. Rule 7
// (secrets) is for a thing LVL-01 does not load yet; the dart type names of
// an ammo pickup (rule 8) are checked here too. The validator is plain
// data: no Three.js, no physics, so it can run in a test or in a tool.
//
// A file with errors does not load. Warnings are budget notes for a human.

export interface ValidationResult {
  errors: string[];
  warnings: string[];
}

/** A voxel volume is 32 x 0.1 m. */
const MAX_VOLUME = 3.2;
/** KIT 6: an arena is at most 6 voxel volumes; 5 is the warning line. */
const ARENA_VOLUMES = 6;
const ARENA_VOLUMES_WARN = 5;
/** Alive at once, per wave: Normal and Foam Fury (KIT 6). */
const WAVE_ALIVE = 12;
const WAVE_ALIVE_FURY = 16;
/** Boxes that touch to this tolerance count as adjacent. */
const TOUCH = 0.01;

const materialNames = new Set(materialsData.materials.map((m) => m.name));
/** A $darts-$ type pickup is a real dart type in data/darts.json (LVL-02a). */
const dartNames = new Set(Object.keys(dartsData.types));
/** MEL-01: a melee pickup is a real hand weapon in data/melee.json. */
const meleeWeapons = meleeData.weapons as Record<string, unknown>;
/** Rule 12 asks for health, so a rig without one does not count. */
const rigIds = new Set(rigData.rigs.filter((r) => typeof r.health === "number" && r.health > 0).map((r) => r.id));

type Vec3 = [number, number, number];

/** ENV-04: the stamp of a full press, for the phase check. Computed here
 *  from the same data the system reads, because the validator is pure
 *  data: no Three.js, no physics. */
const PRESS_CYCLE_TOTAL = (() => {
  const c = (pressTuning as { cycle: { up: number; telegraph: number; slam: number; down: number; rise: number } }).cycle;
  return c.up + c.telegraph + c.slam + c.down + c.rise;
})();

function isVec3(v: unknown): v is Vec3 {
  return Array.isArray(v) && v.length === 3 && v.every((n) => typeof n === "number" && Number.isFinite(n));
}

function boxValid(b: { pos?: unknown; size?: unknown }, what: string, errors: string[]) {
  if (!isVec3(b.pos)) errors.push(`${what}: pos must be three numbers`);
  if (!isVec3(b.size)) errors.push(`${what}: size must be three numbers`);
}

function overlap1D(aMin: number, aMax: number, bMin: number, bMax: number) {
  return Math.min(aMax, bMax) - Math.max(aMin, bMin) > TOUCH;
}

interface Bounds {
  min: Vec3;
  max: Vec3;
}

function boxBounds(pos: Vec3, size: Vec3): Bounds {
  return {
    min: [pos[0] - size[0] / 2, pos[1] - size[1] / 2, pos[2] - size[2] / 2],
    max: [pos[0] + size[0] / 2, pos[1] + size[1] / 2, pos[2] + size[2] / 2],
  };
}

/** True when the point is strictly inside the box (surfaces count as out). */
function inside(b: Bounds, p: Vec3) {
  return p[0] > b.min[0] + TOUCH && p[0] < b.max[0] - TOUCH
    && p[1] > b.min[1] + TOUCH && p[1] < b.max[1] - TOUCH
    && p[2] > b.min[2] + TOUCH && p[2] < b.max[2] - TOUCH;
}

/** Volumes touch (share a face or overlap) rather than being apart. */
function volumesTouch(a: Bounds, b: Bounds) {
  for (let i = 0; i < 3; i++) {
    if (Math.min(a.max[i], b.max[i]) - Math.max(a.min[i], b.min[i]) < -TOUCH) return false;
  }
  // At least one axis must overlap with thickness: two boxes meeting only
  // along an edge are not a path.
  return [0, 1, 2].some((i) => overlap1D(a.min[i], a.max[i], b.min[i], b.max[i]));
}

/** Rule 2. Every volume reaches an anchor through touching volumes. The
 *  touching volume at the anchor's side of the piece is the one holding it. */
function pieceAnchored(piece: Piece, errors: string[]) {
  const boxes = piece.volumes.map((v) => boxBounds(v.pos, v.size));
  const reached = new Set<number>([0]);
  const queue = [0];
  while (queue.length) {
    const i = queue.pop()!;
    for (let j = 0; j < boxes.length; j++) {
      if (reached.has(j) || !volumesTouch(boxes[i], boxes[j])) continue;
      reached.add(j);
      queue.push(j);
    }
  }
  if (reached.size !== boxes.length) {
    errors.push(`piece ${piece.id}: volume ${boxes.findIndex((_, i) => !reached.has(i))} has no path to the anchor`);
    return;
  }
  // BUG-12 review: a piece anchored to nothing has no anchor side to reach.
  if (piece.anchor === "none") return;
  // The anchor side is the extreme of the piece along the anchor's axis.
  const axis = piece.anchor === "floor" || piece.anchor === "ceiling" ? 1 : 0;
  const wantMax = piece.anchor === "ceiling" || piece.anchor === "wall";
  const extreme = boxes.reduce(
    (best, b) => (wantMax ? Math.max(best, b.max[axis]) : Math.min(best, b.min[axis])),
    wantMax ? -Infinity : Infinity,
  );
  const holder = boxes.some((b) => (wantMax ? b.max[axis] === extreme : b.min[axis] === extreme));
  if (!holder) errors.push(`piece ${piece.id}: no volume reaches the ${piece.anchor}`);
}

/** The zone a piece volume has to sit in to count against an arena's voxel
 *  budget: the trigger, doors and rifts, grown by 4 m so cover placed behind
 *  the trigger (README pillar 3) still counts. */
const ARENA_ZONE_MARGIN = 4;

/** LVL-02b: the space an arena seals when it locks: the box around its
 *  trigger, doors and rifts, ungrown. A later arena's trigger inside it
 *  could never be reached. */
function lockedSpace(arena: Arena): Bounds {
  return arenaZone(arena, 0);
}

function arenaZone(arena: Arena, margin: number): Bounds {
  const boxes = [
    ...arena.doors.map((b) => boxBounds(b.pos, b.size)),
    ...arena.rifts.map((r) => boxBounds(r.pos, [1, 1, 1])),
    boxBounds(arena.trigger.pos, arena.trigger.size),
  ];
  const min: Vec3 = [Infinity, Infinity, Infinity];
  const max: Vec3 = [-Infinity, -Infinity, -Infinity];
  for (const b of boxes) {
    for (let i = 0; i < 3; i++) {
      min[i] = Math.min(min[i], b.min[i] - margin);
      max[i] = Math.max(max[i], b.max[i] + margin);
    }
  }
  return { min, max };
}

export function validateLevel(level: Level): ValidationResult {
  const errors: string[] = [];
  const warnings: string[] = [];

  // Structure that every rule below assumes.
  if (!level.meta || typeof level.meta.id !== "string") errors.push("meta.id is missing");
  // ED-00: an editor level may be built from prims alone, with no shell.
  if (!Array.isArray(level.shell)) errors.push("shell must be an array");
  else if (level.shell.length === 0 && !(level.prims ?? []).length && !level.terrain) {
    errors.push("the level needs shell boxes, prims or terrain");
  }
  if (!level.playerStart || !isVec3(level.playerStart.pos)) errors.push("playerStart.pos must be three numbers");
  if (!level.exit || !isVec3(level.exit.pos)) errors.push("exit.pos must be three numbers");
  if (errors.length) return { errors, warnings };

  const pieces = level.pieces ?? [];
  const arenas = level.arenas ?? [];

  // LVL-02a: a pickups entry of a darts-* type is an ammo box for that dart
  // type, and the type must be a real one in data/darts.json.
  for (const p of level.pickups ?? []) {
    if (p.type === "blaster") {
      // LVL-05: a blaster pickup names a real blaster.
      if (typeof p.blaster !== "string" || !(p.blaster in (blastersData as Record<string, unknown>))) {
        errors.push(`pickup ${p.id}: ${p.blaster} is not a blaster in data/blasters.json`);
      }
      continue;
    }
    if (p.type === "health") {
      // HP-01: a placed health pack heals its own amount.
      if (!(typeof p.amount === "number" && p.amount > 0)) {
        errors.push(`pickup ${p.id}: a health pickup needs a positive amount`);
      }
      continue;
    }
    if (p.type === "melee") {
      // MEL-01: a melee pickup names a real hand weapon (data/melee.json).
      if (typeof p.melee !== "string" || !(p.melee in meleeWeapons)) {
        errors.push(`pickup ${p.id}: ${p.melee} is not a hand weapon in data/melee.json`);
      }
      continue;
    }
    if (!p.type.startsWith("darts-")) continue;
    if (!dartNames.has(p.type.slice("darts-".length))) {
      errors.push(`pickup ${p.id}: ${p.type} is not a dart type in data/darts.json`);
    }
  }

  // ENV-03: a station names a blaster and one of that blaster's mods.
  const blasters = blastersData as Record<string, { name?: string; mods?: Record<string, unknown> }>;
  for (const s of level.stations ?? []) {
    const mods = blasters[s.blaster]?.mods;
    if (!mods) {
      errors.push(`station ${s.id}: ${s.blaster} is not a blaster in data/blasters.json`);
    } else if (!(s.mod in mods)) {
      errors.push(`station ${s.id}: ${s.mod} is not a mod of ${s.blaster}`);
    }
    if (!Number.isFinite(s.facing)) errors.push(`station ${s.id}: facing must be a number`);
    if (!isVec3(s.pos)) errors.push(`station ${s.id}: pos must be three numbers`);
  }

  // Rule 1 and rule 11: every volume is small enough and uses a real material.
  const checkMaterial = (name: string, what: string) => {
    if (!materialNames.has(name)) errors.push(`${what}: unknown material ${name}`);
  };
  for (const box of level.shell) checkMaterial(box.material, `shell ${box.id}`);
  for (const piece of pieces) {
    piece.volumes.forEach((v: PieceVolume, i) => {
      const where = `piece ${piece.id} volume ${i}`;
      checkMaterial(v.material, where);
      if (!isVec3(v.pos) || !isVec3(v.size)) return;
      if (v.size.some((s) => s <= 0)) errors.push(`${where}: size must be positive`);
      if (v.size.some((s) => s > MAX_VOLUME + 0.001)) {
        errors.push(`${where}: ${v.size.join(" x ")} m exceeds the ${MAX_VOLUME} m voxel volume cap`);
      }
    });
    // Rule 2.
    pieceAnchored(piece, errors);
  }

  // Rule 5 and 6, plus the wave size budget (rule 4), and LVL-02b's arena id
  // rule. The trigger rules are with rule 9 below, where the shell is known.
  const seenWaves = new Set<string>();
  const seenArenas = new Set<string>();
  for (const arena of arenas) {
    if (seenArenas.has(arena.id)) errors.push(`arena id ${arena.id} is used twice`);
    seenArenas.add(arena.id);
    const rifts = new Set(arena.rifts.map((r) => r.id));
    const doors = new Set(arena.doors.map((d) => d.id));
    for (const id of arena.unlockOnClear) {
      if (!doors.has(id)) errors.push(`arena ${arena.id}: unlockOnClear names unknown door ${id}`);
    }
    for (const wave of arena.waves) {
      if (seenWaves.has(wave.id)) errors.push(`wave id ${wave.id} is used twice`);
      seenWaves.add(wave.id);
      let alive = 0;
      for (const spawn of wave.spawns) {
        alive += spawn.count;
        // Rule 12.
        if (!rigIds.has(spawn.foamer)) {
          errors.push(`arena ${arena.id} wave ${wave.id}: unknown foamer ${spawn.foamer}`);
        }
        if (!Number.isInteger(spawn.count) || spawn.count < 1) {
          errors.push(`arena ${arena.id} wave ${wave.id}: count for ${spawn.foamer} must be 1 or more`);
        }
      }
      for (const rift of wave.rifts) {
        if (!rifts.has(rift)) {
          errors.push(`arena ${arena.id} wave ${wave.id}: rift ${rift} is not defined in the arena`);
        }
      }
      if (alive > WAVE_ALIVE_FURY) {
        errors.push(`arena ${arena.id} wave ${wave.id}: ${alive} alive at once, over the ${WAVE_ALIVE_FURY} Fury cap`);
      } else if (alive > WAVE_ALIVE) {
        warnings.push(`arena ${arena.id} wave ${wave.id}: ${alive} alive, over the Normal cap of ${WAVE_ALIVE}`);
      }
      if (wave.delaySeconds < 0) errors.push(`arena ${arena.id} wave ${wave.id}: delaySeconds is negative`);
    }

    // Rule 3: count the piece volumes that sit in this arena.
    const bounds = arenaZone(arena, ARENA_ZONE_MARGIN);
    const inArena = pieces.filter((p) =>
      p.volumes.some((v) => v.pos[0] >= bounds.min[0] && v.pos[0] <= bounds.max[0]
        && v.pos[2] >= bounds.min[2] && v.pos[2] <= bounds.max[2]));
    const count = inArena.reduce((n, p) => n + p.volumes.length, 0);
    if (count > ARENA_VOLUMES) {
      errors.push(`arena ${arena.id}: ${count} voxel volumes, over the KIT cap of ${ARENA_VOLUMES}`);
    } else if (count >= ARENA_VOLUMES_WARN) {
      warnings.push(`arena ${arena.id}: ${count} voxel volumes, close to the KIT cap of ${ARENA_VOLUMES}`);
    }
  }

  // Rule 9: the player, the exit and the doors sit in the shell and not in
  // solid geometry. The shell bounds are the union of its boxes. A door is
  // allowed to overlap a shell box: it sits in that wall's opening, which
  // the format cannot express separately. Pieces are always solid.
  const shellBounds = shellUnion(level.shell, level.prims ?? [], level.terrain);
  const outsideShell = (p: Vec3) =>
    p[0] < shellBounds.min[0] - TOUCH || p[0] > shellBounds.max[0] + TOUCH
    || p[1] < shellBounds.min[1] - TOUCH || p[1] > shellBounds.max[1] + TOUCH
    || p[2] < shellBounds.min[2] - TOUCH || p[2] > shellBounds.max[2] + TOUCH;
  const solid = [
    ...level.shell.map((b) => ({ name: `shell ${b.id}`, bounds: boxBounds(b.pos, b.size) })),
    ...pieces.flatMap((p) => p.volumes.map((v, i) => ({
      name: `piece ${p.id} volume ${i}`, bounds: boxBounds(v.pos, v.size),
    }))),
  ];
  const checkSpot = (name: string, p: Vec3, allowShellOverlap: boolean) => {
    if (outsideShell(p)) {
      errors.push(`${name}: outside the shell`);
      return;
    }
    for (const s of solid) {
      if (allowShellOverlap && s.name.startsWith("shell ")) continue;
      if (inside(s.bounds, p)) errors.push(`${name}: inside ${s.name}`);
    }
  };
  checkSpot("playerStart", level.playerStart.pos, false);
  checkSpot("exit", level.exit.pos, false);
  for (const arena of arenas) {
    for (const door of arena.doors) {
      boxValid(door, `arena ${arena.id} door ${door.id}`, errors);
      if (isVec3(door.pos)) checkSpot(`arena ${arena.id} door ${door.id}`, door.pos, true);
      if (door.state !== "open" && door.state !== "locked" && door.state !== "sealed") {
        errors.push(`arena ${arena.id} door ${door.id}: state must be open, locked or sealed`);
      }
    }
    // LVL-02b: the trigger is inside the shell, and the arenas are in an
    // order the player can walk: a trigger may not sit in the space an
    // earlier arena seals when it locks, or no one reaches it.
    if (isVec3(arena.trigger.pos)) {
      if (outsideShell(arena.trigger.pos)) {
        errors.push(`arena ${arena.id}: trigger outside the shell`);
      }
      for (const earlier of arenas.slice(0, arenas.indexOf(arena))) {
        if (inside(lockedSpace(earlier), arena.trigger.pos)) {
          errors.push(`arena ${arena.id}: trigger is inside arena ${earlier.id}, which locks first`);
        }
      }
    }
  }

  // ENV-02 (E08): a button sits in the shell, names a door that exists, and
  // faces out along one axis. Its cap is what a dart or a melee meets, so it
  // is a spot like a door's: it may sit against a wall, not inside one.
  const doorIds = new Set([
    ...arenas.flatMap((a) => a.doors.map((d) => d.id)),
    ...(level.doors ?? []).map((d) => d.id),
  ]);
  const seenButtons = new Set<string>();
  for (const b of level.buttons ?? []) {
    const what = `button ${b.id}`;
    if (seenButtons.has(b.id)) errors.push(`${what}: id used twice`);
    seenButtons.add(b.id);
    if (!isVec3(b.pos)) {
      errors.push(`${what}: pos must be three numbers`);
      continue;
    }
    const f = b.facing;
    if (!isVec3(f)) {
      errors.push(`${what}: facing must be three numbers`);
    } else {
      // ED-31: a button is placed on any face, so any unit vector will do
      // (it used to be an axis only, which could not mount one on a slope).
      const len = Math.hypot(f[0], f[1], f[2]);
      if (Math.abs(len - 1) > 1e-3 || len < 1e-6) {
        errors.push(`${what}: facing must be a unit vector, like [0, 1, 0]`);
      }
    }
    // ED-31: an editor button has no action; its pressed triggers act.
    if (b.action === undefined) {
      // nothing to check
    } else if (typeof b.action.open !== "string") {
      errors.push(`${what}: action.open must name a door`);
    } else if (!doorIds.has(b.action.open)) {
      errors.push(`${what}: action.open names unknown door ${b.action.open}`);
    }
    checkSpot(what, b.pos, true);
    // The cap stands proud of the plate, so a floor button's centre needs
    // the plate and the cap inside the shell's height too. The plate is
    // turned so its own thin axis (size[1]) lies along `facing`.
    const top = b.pos[1] + buttonData.plate.size[1] / 2 + buttonData.cap.height;
    if (top > shellBounds.max[1] + TOUCH) errors.push(`${what}: cap reaches above the shell`);
  }

  // Rule 10 is about shell boxes alone: they may not share volume. Doors
  // are not shell, so a doorway is free to sit in a wall.
  for (let i = 0; i < level.shell.length; i++) {
    const a = boxBounds(level.shell[i].pos, level.shell[i].size);
    for (let j = i + 1; j < level.shell.length; j++) {
      const b = boxBounds(level.shell[j].pos, level.shell[j].size);
      const overlap = [0, 1, 2].every((k) => overlap1D(a.min[k], a.max[k], b.min[k], b.max[k]));
      if (overlap) errors.push(`shell ${level.shell[i].id} overlaps shell ${level.shell[j].id}`);
    }
  }

  // ENV-04 (E14): a press sits on the floor of the shell, its pad is flat
  // (the pad's height, from data, is small), it does not reach the ceiling,
  // and its phase is inside its own cycle. The head's lowest point at rest
  // is the pad top plus the spec's height, so the rest state must clear the
  // player: a level that names a height under the player's reach would
  // close in on a standing player and the card's level is 3 m high.
  const seenPresses = new Set<string>();
  for (const p of level.presses ?? []) {
    const what = `press ${p.id}`;
    if (seenPresses.has(p.id)) errors.push(`${what}: id used twice`);
    seenPresses.add(p.id);
    if (!isVec3(p.pos)) {
      errors.push(`${what}: pos must be three numbers`);
      continue;
    }
    if (!Array.isArray(p.size) || p.size.length !== 2
      || !p.size.every((n) => typeof n === "number" && n > 0)) {
      errors.push(`${what}: size must be two positive numbers, x and z`);
      continue;
    }
    if (typeof p.height !== "number" || p.height <= 0) {
      errors.push(`${what}: height must be positive`);
    }
    if (typeof p.phase !== "number" || p.phase < 0 || p.phase >= PRESS_CYCLE_TOTAL) {
      errors.push(`${what}: phase must be in [0, ${PRESS_CYCLE_TOTAL})`);
    }
    if (!outsideShell(p.pos)) {
      for (const s of solid) {
        if (s.name.startsWith("shell ")) continue;
        if (inside(s.bounds, p.pos)) errors.push(`${what}: inside ${s.name}`);
      }
    }
  }

  // GAME-10m (the ambush): an ambush names a known rig and a piece of kind
  // "growth". An ambush whose growth is missing or of another kind would
  // leave a hidden, undamageable Foamer in the level the page can never
  // wake, so it is an error, not a warning. The type must also carry the
  // ambush block in data/foamers.json (wakeMetres): it is what gives the
  // hidden Foamer its wake range, and an F12 from a wave (a rift) just
  // hunts and pounces, it does not hide.
  const growthKinds = new Map(
    (level.pieces ?? []).map((p) => [p.id, p.kind] as const),
  );
  const seenAmbushes = new Set<string>();
  for (const a of level.ambushes ?? []) {
    const what = `ambush ${a.id}`;
    if (seenAmbushes.has(a.id)) errors.push(`${what}: id used twice`);
    seenAmbushes.add(a.id);
    if (!rigIds.has(a.foamer)) errors.push(`${what}: unknown foamer ${a.foamer}`);
    else if (!(foamerData.types as Record<string, { ambush?: unknown }>)[a.foamer]?.ambush) {
      errors.push(`${what}: foamer ${a.foamer} has no ambush block (only types that ambush may hide in a growth)`);
    }
    const kind = growthKinds.get(a.growth);
    if (kind !== "growth") {
      errors.push(`${what}: growth ${a.growth} is not a growth piece${kind ? ` (it is a ${kind})` : " (no such piece)"}`);
    }
  }

  editorParts(level, errors, warnings, shellBounds, doorIds);
  return { errors, warnings };
}

/** ED-00: a prim's box after its rotation, made bigger to its half
 *  diagonal on every axis: rough, but it never leaves out a corner. */
function primBounds(p: Prim): Bounds {
  const r = Math.hypot(p.size[0], p.size[1], p.size[2]) / 2;
  const turned = (p.rot ?? [0, 0, 0]).some((d) => d % 360 !== 0);
  return turned ? boxBounds(p.pos, [2 * r, 2 * r, 2 * r]) : boxBounds(p.pos, p.size);
}

function shellUnion(shell: ShellBox[], prims: Prim[], terrain?: Terrain): Bounds {
  const min: Vec3 = [Infinity, Infinity, Infinity];
  const max: Vec3 = [-Infinity, -Infinity, -Infinity];
  const all = [
    ...shell.map((box) => boxBounds(box.pos, box.size)),
    ...prims.filter((p) => isVec3(p.pos) && isVec3(p.size) && p.behaviour !== "hazard" && p.behaviour !== "decor")
      .map(primBounds),
  ];
  // ED-34: the terrain is ground under open sky: its box runs from its
  // lowest point to `terrain.headroom` metres over its highest.
  if (terrain && isVec3(terrain.origin) && Array.isArray(terrain.heights) && terrain.heights.length) {
    const lo = Math.min(...terrain.heights) + terrain.origin[1];
    const hi = Math.max(...terrain.heights) + terrain.origin[1];
    all.push({
      min: [terrain.origin[0], lo, terrain.origin[2]],
      max: [terrain.origin[0] + terrain.nx * terrain.cell, hi + editorData.terrain.headroom, terrain.origin[2] + terrain.nz * terrain.cell],
    });
  }
  for (const b of all) {
    for (let i = 0; i < 3; i++) {
      min[i] = Math.min(min[i], b.min[i]);
      max[i] = Math.max(max[i], b.max[i]);
    }
  }
  return { min, max };
}

const SHAPES = new Set(["box", "ramp", "wedge", "cylinder", "stairs"]);
const BEHAVIOURS = new Set(["solid", "breakable", "hazard", "decor"]);
const KEYS = new Set(["red", "blue", "yellow"]);
const LOCKS = new Set(["none", "trigger", ...KEYS]);
const WAKES = new Set(["sight", "trigger"]);
const hazardLooks = hazardData.looks as Record<string, unknown>;
const LIMITS = editorData.limits;
// R4-23: glow is read from data/render.json's glow block (landed with R4-24);
// until then the documented ceiling is 2.
const MAX_GLOW = (renderData as { glow?: { maxEmissive?: number } }).glow?.maxEmissive ?? 2;
const isColour = (c: unknown) => typeof c === "string" && /^#[0-9a-fA-F]{6}$/.test(c);

/** BP-01: 1 to limits.floors floors, unique ids, sane sizes, sorted by y
 *  and at least floors.minGap apart. */
function checkFloors(floors: Floor[], errors: string[]) {
  if (!Array.isArray(floors) || floors.length < 1 || floors.length > LIMITS.floors) {
    errors.push(`floors: a level needs 1 to ${LIMITS.floors} floors`);
    return;
  }
  const half = LIMITS.levelSize / 2;
  const { minGap } = editorData.floors;
  const ids = new Set<string>();
  floors.forEach((f, i) => {
    const what = `floor ${f.id}`;
    if (typeof f.id !== "string" || f.id === "") errors.push(`floor ${i}: id is missing`);
    else if (ids.has(f.id)) errors.push(`${what}: id ${f.id} is used twice`);
    else ids.add(f.id);
    if (typeof f.name !== "string" || f.name === "") errors.push(`${what}: name is missing`);
    if (!(Number.isFinite(f.y) && Math.abs(f.y) <= half)) errors.push(`${what}: y must be within ${half} m of 0`);
    if (!(f.thickness >= 0.05 && f.thickness <= 2)) errors.push(`${what}: thickness must be 0.05 to 2 m`);
    if (!(f.wallHeight >= 1 && f.wallHeight <= 20)) errors.push(`${what}: wallHeight must be 1 to 20 m`);
    const below = floors[i - 1];
    if (!below || !Number.isFinite(f.y) || !Number.isFinite(below.y)) return;
    const gap = f.y - below.y;
    if (gap < 0) errors.push(`${what}: floors must be sorted by y, low to high`);
    else if (gap < minGap - 1e-6) errors.push(`${what}: only ${+gap.toFixed(2)} m above floor ${below.id}, floors must be at least ${minGap} m apart`);
  });
}

/** ED-00: a breakable box that turns only in 90 degree steps is voxel foam;
 *  every other breakable prim breaks by hit points. */
export function isVoxelBreakable(p: Prim): boolean {
  return p.behaviour === "breakable" && p.shape === "box" && (p.rot ?? [0, 0, 0]).every((d) => d % 90 === 0);
}

/** R3-04: the side in pixels of an uploaded texture, read from its image
 *  header (PNG or JPEG). Returns null when the header is not a known one. */
export function textureImageSize(image: string): { width: number; height: number } | null {
  if (typeof image !== "string") return null;
  const match = /^data:image\/(png|jpeg|jpg);base64,(.*)$/i.exec(image);
  if (!match) return null;
  let bytes: Uint8Array;
  try {
    const bin = atob(match[2]!);
    bytes = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  } catch {
    return null;
  }
  if (/png/i.test(match[1]!)) {
    if (bytes.length < 24 || bytes[0] !== 0x89 || bytes[1] !== 0x50) return null;
    const width = (bytes[16]! << 24) | (bytes[17]! << 16) | (bytes[18]! << 8) | bytes[19]!;
    const height = (bytes[20]! << 24) | (bytes[21]! << 16) | (bytes[22]! << 8) | bytes[23]!;
    return width > 0 && height > 0 ? { width, height } : null;
  }
  // JPEG: scan for a start-of-frame marker, the payload's first two bytes
  // are the height and width, big endian.
  let i = 2;
  while (i + 9 < bytes.length) {
    if (bytes[i] !== 0xff) { i++; continue; }
    const marker = bytes[i + 1]!;
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      const height = (bytes[i + 5]! << 8) | bytes[i + 6]!;
      const width = (bytes[i + 7]! << 8) | bytes[i + 8]!;
      return width > 0 && height > 0 ? { width, height } : null;
    }
    if (marker === 0xd8 || marker === 0xd9) { i += 2; continue; }
    const len = ((bytes[i + 2]! << 8) | bytes[i + 3]!);
    i += 2 + len;
  }
  return null;
}

/** R3-04: a surface name is a built-in or `tex:<id>` of an existing upload. */
function isSurfaceRef(name: string, texIds: Set<string>): boolean {
  if (name in surfaceData.surfaces) return true;
  if (!name.startsWith("tex:")) return false;
  return texIds.has(name.slice(4));
}

/** ED-00 (design/EDITOR.md): the editor's parts of a level file. */
function editorParts(level: Level, errors: string[], warnings: string[], shell: Bounds, arenaAndLevelDoors: Set<string>) {
  const prims = level.prims ?? [];
  const foamers = level.foamers ?? [];
  const spawnPoints = level.spawnPoints ?? [];
  const zones = level.zones ?? [];
  const doors = level.doors ?? [];
  const triggers = level.triggers ?? [];

  // One id space for everything a trigger can name.
  const seen = new Set<string>();
  const claim = (id: unknown, what: string) => {
    if (typeof id !== "string" || id === "") errors.push(`${what}: id is missing`);
    else if (seen.has(id)) errors.push(`${what}: id ${id} is used twice`);
    else seen.add(id);
  };

  // BP-01: floors are editor only, so they have their own ids and never
  // meet a trigger.
  if (level.floors !== undefined) checkFloors(level.floors, errors);

  if (prims.length > LIMITS.prims) errors.push(`${prims.length} prims, over the limit of ${LIMITS.prims}`);
  if (foamers.length > LIMITS.foamers) errors.push(`${foamers.length} placed Foamers, over the limit of ${LIMITS.foamers}`);
  if (triggers.length > LIMITS.triggers) errors.push(`${triggers.length} triggers, over the limit of ${LIMITS.triggers}`);
  const props = level.props ?? [];
  if (props.length > LIMITS.props) errors.push(`${props.length} props, over the limit of ${LIMITS.props}`);
  for (const p of props) {
    const what = `prop ${p.id}`;
    claim(p.id, what);
    if (!isPropKind(p.kind)) errors.push(`${what}: unknown kind ${p.kind}`);
    if (!isVec3(p.pos)) errors.push(`${what}: pos must be three numbers`);
    if (p.rotY !== undefined && !Number.isFinite(p.rotY)) errors.push(`${what}: rotY must be a number`);
    if (p.solid !== undefined && typeof p.solid !== "boolean") errors.push(`${what}: solid must be true or false`);
  }
  // ED-30 to ED-37 (design/EDITOR-V2.md): lights, physics objects, models
  // and the terrain. Each kind's own module may add finer checks; these are
  // the shapes every page relies on.
  const lights = level.lights ?? [];
  if (lights.length > LIMITS.lights) errors.push(`${lights.length} lights, over the limit of ${LIMITS.lights}`);
  for (const l of lights) {
    const what = `light ${l.id}`;
    claim(l.id, what);
    if (l.kind !== "point" && l.kind !== "spot") errors.push(`${what}: kind must be point or spot`);
    if (!isVec3(l.pos)) errors.push(`${what}: pos must be three numbers`);
    if (l.rot !== undefined && !isVec3(l.rot)) errors.push(`${what}: rot must be three numbers`);
    if (!isColour(l.colour)) errors.push(`${what}: colour must be #rrggbb`);
    if (!(typeof l.intensity === "number" && l.intensity >= 0)) errors.push(`${what}: intensity must be 0 or more`);
    if (!(typeof l.range === "number" && l.range > 0)) errors.push(`${what}: range must be positive`);
    if (l.angle !== undefined && !(l.angle > 0 && l.angle < 180)) errors.push(`${what}: angle must be between 0 and 180`);
  }
  const lg = level.lighting;
  if (lg?.gi) {
    const gi = lg.gi;
    if (gi.toneMapping !== undefined && !["none", "aces", "agx", "neutral"].includes(gi.toneMapping)) {
      errors.push(`lighting gi: unknown toneMapping ${gi.toneMapping}`);
    }
    if (gi.exposure !== undefined && !(typeof gi.exposure === "number" && Number.isFinite(gi.exposure) && gi.exposure > 0)) {
      errors.push("lighting gi: exposure must be positive");
    }
    if (gi.skyLight !== undefined && !(typeof gi.skyLight === "number" && Number.isFinite(gi.skyLight) && gi.skyLight >= 0)) {
      errors.push("lighting gi: skyLight must be 0 or more");
    }
    if (gi.bounce !== undefined && !isColour(gi.bounce)) errors.push("lighting gi: bounce must be #rrggbb");
  }
  const shadows = lights.filter((l) => l.castShadow).length;
  if (shadows > editorData.lights.maxShadows) errors.push(`${shadows} lights cast shadows, over the limit of ${editorData.lights.maxShadows}`);
  // R3-04: uploaded textures. The image is kept in the level file, so it
  // is capped like the sky picture is: count, bytes and side length.
  const TEX_CAP = editorData.textures;
  const textures = level.textures ?? [];
  const texIds = new Set<string>();
  if (textures.length > TEX_CAP.maxCount) errors.push(`${textures.length} textures, over the limit of ${TEX_CAP.maxCount}`);
  for (const t of textures) {
    const what = `texture ${t.id}`;
    if (typeof t.id !== "string" || !t.id || texIds.has(t.id)) errors.push(`${what}: id missing or used twice`);
    texIds.add(t.id);
    if (typeof t.name !== "string" || !t.name) errors.push(`${what}: name must be a string`);
    if (typeof t.image !== "string" || !t.image.startsWith("data:image/")) errors.push(`${what}: image must be a data:image URL`);
    else {
      const bytes = t.image.length * 0.75;
      if (bytes > TEX_CAP.maxBytes) errors.push(`${what}: image is about ${Math.round(bytes / 1000)} KB, over the ${Math.round(TEX_CAP.maxBytes / 1000)} KB limit`);
      const size = textureImageSize(t.image);
      if (!size) errors.push(`${what}: image could not be read (a png or jpg)`);
      else if (size.width > TEX_CAP.maxSize || size.height > TEX_CAP.maxSize) errors.push(`${what}: ${size.width} x ${size.height} px is over the ${TEX_CAP.maxSize} px a side limit`);
    }
    if (!(typeof t.scale === "number" && t.scale > 0 && Number.isFinite(t.scale))) errors.push(`${what}: scale must be a positive number`);
  }
  const physics = level.physics ?? [];
  if (physics.length > LIMITS.physics) errors.push(`${physics.length} physics objects, over the limit of ${LIMITS.physics}`);
  for (const o of physics) {
    const what = `physics object ${o.id}`;
    claim(o.id, what);
    if (!["box", "cylinder", "sphere"].includes(o.shape)) errors.push(`${what}: unknown shape ${o.shape}`);
    if (!isVec3(o.pos)) errors.push(`${what}: pos must be three numbers`);
    if (!isVec3(o.size) || o.size.some((n) => n <= 0)) errors.push(`${what}: size must be three positive numbers`);
    if (o.rot !== undefined && !isVec3(o.rot)) errors.push(`${what}: rot must be three numbers`);
    if (!isColour(o.colour)) errors.push(`${what}: colour must be #rrggbb`);
    if (!(typeof o.mass === "number" && o.mass > 0)) errors.push(`${what}: mass must be positive`);
    if (!(typeof o.damage === "number" && o.damage >= 0)) errors.push(`${what}: damage must be 0 or more`);
    if (o.breakable && !(typeof o.hitPoints === "number" && o.hitPoints > 0)) errors.push(`${what}: a breakable one needs hitPoints`);
    if (o.surface !== undefined && !isSurfaceRef(o.surface, texIds)) errors.push(`${what}: unknown surface ${o.surface}`);
  }
  const assets = level.modelAssets ?? [];
  const assetIds = new Set<string>();
  let assetBytes = 0;
  for (const a of assets) {
    if (typeof a.id !== "string" || !a.id || assetIds.has(a.id)) errors.push(`model asset ${a.id}: id missing or used twice`);
    assetIds.add(a.id);
    // LVL-REF: a library asset carries no bytes, so it is not counted.
    if (a.library !== undefined) {
      if (typeof a.library !== "string" || !LIBRARY_ID.test(a.library)) errors.push(`model asset ${a.id}: library must be a library model id`);
      if (a.data !== undefined) errors.push(`model asset ${a.id}: has both data and a library id`);
    } else if (typeof a.data !== "string" || !a.data.startsWith("data:")) errors.push(`model asset ${a.id}: data must be a data: URL`);
    else assetBytes += a.data.length * 0.75;
  }
  if (assetBytes > editorData.models.maxTotalBytes) {
    errors.push(`models take ${(assetBytes / 1e6).toFixed(1)} MB, over the limit of ${(editorData.models.maxTotalBytes / 1e6).toFixed(0)} MB`);
  }
  const models = level.models ?? [];
  if (models.length > LIMITS.models) errors.push(`${models.length} models, over the limit of ${LIMITS.models}`);
  for (const m of models) {
    const what = `model ${m.id}`;
    claim(m.id, what);
    if (!assetIds.has(m.asset)) errors.push(`${what}: unknown asset ${m.asset}`);
    if (!isVec3(m.pos)) errors.push(`${what}: pos must be three numbers`);
    if (m.rot !== undefined && !isVec3(m.rot)) errors.push(`${what}: rot must be three numbers`);
    if (m.scale !== undefined && (!isVec3(m.scale) || m.scale.some((n) => n <= 0))) errors.push(`${what}: scale must be three positive numbers`);
    if (!["solid", "decor", "breakable"].includes(m.behaviour)) errors.push(`${what}: unknown behaviour ${m.behaviour}`);
    if (m.collider !== undefined && !["box", "hull", "mesh"].includes(m.collider)) errors.push(`${what}: unknown collider ${m.collider}`);
    if (m.behaviour === "breakable" && !m.voxel && !(typeof m.hitPoints === "number" && m.hitPoints > 0)) {
      errors.push(`${what}: a breakable model needs hitPoints or voxel`);
    }
    if (m.tint !== undefined && !isColour(m.tint)) errors.push(`${what}: tint must be #rrggbb`);
  }
  const terrain = level.terrain;
  if (terrain) {
    const t = terrain;
    const what = "terrain";
    if (!isVec3(t.origin)) errors.push(`${what}: origin must be three numbers`);
    if (!(t.cell > 0)) errors.push(`${what}: cell must be positive`);
    if (!(Number.isInteger(t.nx) && Number.isInteger(t.nz) && t.nx >= 1 && t.nz >= 1)) errors.push(`${what}: nx and nz must be whole numbers, 1 or more`);
    else if (t.nx > editorData.terrain.maxCells || t.nz > editorData.terrain.maxCells) errors.push(`${what}: over ${editorData.terrain.maxCells} cells along a side`);
    const verts = (t.nx + 1) * (t.nz + 1);
    if (!Array.isArray(t.heights) || t.heights.length !== verts || t.heights.some((h) => !Number.isFinite(h))) {
      errors.push(`${what}: heights must be ${verts} numbers`);
    }
    if (!Array.isArray(t.layers) || t.layers.length < 1 || t.layers.length > 4) errors.push(`${what}: 1 to 4 layers`);
    else {
      for (const l of t.layers) {
        if (!isColour(l.colour)) errors.push(`${what}: a layer colour must be #rrggbb`);
        if (!isSurfaceRef(l.surface, texIds)) errors.push(`${what}: unknown surface ${l.surface}`);
      }
      if (t.paint !== undefined && (!Array.isArray(t.paint) || t.paint.length !== verts * t.layers.length)) {
        errors.push(`${what}: paint must be ${verts * t.layers.length} numbers`);
      }
    }
  }
  for (let k = 0; k < 3; k++) {
    if (shell.max[k] - shell.min[k] > LIMITS.levelSize) {
      errors.push(`the level is ${(shell.max[k] - shell.min[k]).toFixed(1)} m along ${"xyz"[k]}, over the limit of ${LIMITS.levelSize}`);
      break;
    }
  }

  const primIds = new Set<string>();
  for (const p of prims) {
    const what = `prim ${p.id}`;
    claim(p.id, what);
    primIds.add(p.id);
    if (!SHAPES.has(p.shape)) errors.push(`${what}: unknown shape ${p.shape}`);
    if (!BEHAVIOURS.has(p.behaviour)) errors.push(`${what}: unknown behaviour ${p.behaviour}`);
    boxValid(p, what, errors);
    if (isVec3(p.size) && p.size.some((n) => n <= 0)) errors.push(`${what}: size must be positive`);
    if (p.rot !== undefined && !isVec3(p.rot)) errors.push(`${what}: rot must be three numbers`);
    if (!isColour(p.colour)) errors.push(`${what}: colour must be #rrggbb`);
    if (p.surface !== undefined && !isSurfaceRef(p.surface, texIds)) errors.push(`${what}: unknown surface ${p.surface}`);
    if (p.shape === "stairs" && !(Number.isInteger(p.steps) && p.steps! >= 2 && p.steps! <= LIMITS.stairsMaxSteps)) {
      errors.push(`${what}: stairs need 2 to ${LIMITS.stairsMaxSteps} steps`);
    } else if (p.shape === "stairs" && isVec3(p.size) && p.size[1] / p.steps! > playerData.stairsMaxRise + 1e-6) {
      // Measured: the player walks up steps to this rise from any angle;
      // taller steps stop them, at an angle from 0.3 m and head on from 0.36 m.
      const need = Math.ceil(p.size[1] / playerData.stairsMaxRise - 1e-6);
      warnings.push(`${what}: steps are ${(p.size[1] / p.steps!).toFixed(2)} m tall, over the ${playerData.stairsMaxRise} m the player can walk up; give it ${need} steps or more`);
    }
    if (p.behaviour === "hazard") {
      const h = p.hazard;
      if (!h) errors.push(`${what}: a hazard needs a hazard block`);
      else {
        if (!(h.look in hazardLooks)) errors.push(`${what}: unknown hazard look ${h.look}`);
        if (!(typeof h.dps === "number" && h.dps >= 0)) errors.push(`${what}: hazard dps must be 0 or more`);
        if (h.slow !== undefined && !(h.slow >= 0 && h.slow <= 1)) errors.push(`${what}: hazard slow must be 0 to 1`);
      }
    }
    if (p.behaviour === "breakable" && !isVoxelBreakable(p) && !(typeof p.hitPoints === "number" && p.hitPoints > 0)) {
      errors.push(`${what}: a breakable ${p.shape} that is not an upright box needs hitPoints`);
    }
    // R4-23: glow. Hazard prims glow via their look, so a glow field there
    // is refused; glowLight needs glow > 0; maxEmissive comes from data.
    if (p.glow !== undefined) {
      if (typeof p.glow !== "number" || !Number.isFinite(p.glow) || p.glow < 0 || p.glow > MAX_GLOW) {
        errors.push(`${what}: glow must be a number in [0, ${MAX_GLOW}]`);
      }
      if (p.behaviour === "hazard" && p.glow > 0) {
        errors.push(`${what}: a hazard already glows via its look; glow is refused`);
      }
    }
    if (p.glowLight !== undefined) {
      if (typeof p.glowLight !== "boolean") {
        errors.push(`${what}: glowLight must be true or false`);
      } else if (p.glowLight && !(typeof p.glow === "number" && p.glow > 0)) {
        errors.push(`${what}: glowLight needs glow > 0`);
      }
    }
  }

  const foamerIds = new Set<string>();
  for (const f of foamers) {
    const what = `foamer ${f.id}`;
    claim(f.id, what);
    foamerIds.add(f.id);
    if (!rigIds.has(f.foamer)) errors.push(`${what}: unknown foamer ${f.foamer}`);
    if (!isVec3(f.pos)) errors.push(`${what}: pos must be three numbers`);
    if (!Number.isFinite(f.yaw)) errors.push(`${what}: yaw must be a number`);
    if (f.tuning !== undefined && (typeof f.tuning !== "object" || f.tuning === null || Array.isArray(f.tuning))) {
      errors.push(`${what}: tuning must be an object`);
    }
    if (f.wake !== undefined && !WAKES.has(f.wake)) errors.push(`${what}: wake must be sight or trigger`);
  }

  const spawnIds = new Set<string>();
  for (const r of spawnPoints) {
    claim(r.id, `spawn point ${r.id}`);
    spawnIds.add(r.id);
    if (!isVec3(r.pos)) errors.push(`spawn point ${r.id}: pos must be three numbers`);
  }
  const zoneIds = new Set<string>();
  for (const z of zones) {
    claim(z.id, `zone ${z.id}`);
    zoneIds.add(z.id);
    boxValid(z, `zone ${z.id}`, errors);
  }

  const keysPlaced = new Set((level.pickups ?? []).filter((p) => p.type === "key").map((p) => p.key));
  for (const p of level.pickups ?? []) {
    if (p.type === "key" && !KEYS.has(p.key as string)) errors.push(`pickup ${p.id}: key must be red, blue or yellow`);
  }
  for (const d of doors) {
    const what = `door ${d.id}`;
    claim(d.id, what);
    boxValid(d, what, errors);
    if (!LOCKS.has(d.lock)) errors.push(`${what}: lock must be none, trigger, red, blue or yellow`);
    else if (KEYS.has(d.lock) && !keysPlaced.has(d.lock as "red")) errors.push(`${what}: no ${d.lock} key in the level opens it`);
    if (d.colour !== undefined && !isColour(d.colour)) errors.push(`${what}: colour must be #rrggbb`);
    if (d.open !== undefined && d.open !== "vanish" && d.open !== "slide") errors.push(`${what}: open must be vanish or slide`);
  }
  const allDoors = new Set([...arenaAndLevelDoors]);

  if (level.sky) {
    const sky = level.sky;
    if (sky.kind === "gradient") {
      if (![sky.top, sky.horizon, sky.bottom].every(isColour)) errors.push("sky: gradient colours must be #rrggbb");
    } else if (sky.kind === "image") {
      if (typeof sky.image !== "string" || !sky.image.startsWith("data:image/")) {
        errors.push("sky: an image sky must be a data:image URL (nothing is fetched)");
      }
    } else errors.push("sky: kind must be gradient or image");
  }

  if (level.start) {
    const st = level.start;
    if (!Array.isArray(st.blasters) || st.blasters.length === 0) errors.push("start: blasters must name at least one");
    for (const b of st.blasters ?? []) {
      if (!(b in (blastersData as Record<string, unknown>))) errors.push(`start: ${b} is not a blaster`);
    }
    for (const m of st.melee ?? []) if (!(m in meleeWeapons)) errors.push(`start: ${m} is not a hand weapon`);
    if (st.health !== undefined && !(st.health > 0)) errors.push("start: health must be positive");
  }

  // Triggers name what they act on; a name that is not there is an error.
  const triggerIds = new Set(triggers.map((t) => t.id));
  const buttonIds = new Set((level.buttons ?? []).map((b) => b.id));
  const pickupIds = new Set((level.pickups ?? []).map((p) => p.id));
  const spawnActions = new Set<string>();
  for (const t of triggers) for (const d of t.do ?? []) if (d.kind === "spawn") spawnActions.add(d.id);
  const showable = new Set([
    ...primIds, ...foamerIds, ...lights.map((l) => l.id), ...models.map((m) => m.id), ...physics.map((o) => o.id),
  ]);
  // ED-31: what a move may carry. Breakable and hazard prims and models
  // are built by systems that cannot move yet, so a move on one is refused
  // rather than doing nothing in play.
  const movable = new Set([
    ...prims.filter((p) => p.behaviour === "solid" || p.behaviour === "decor").map((p) => p.id),
    ...props.map((p) => p.id), ...lights.map((l) => l.id),
    ...physics.map((o) => o.id), ...(level.buttons ?? []).map((b) => b.id),
  ]);
  for (const t of triggers) {
    const what = `trigger ${t.id}`;
    claim(t.id, what);
    const w = t.when;
    const need = (ok: boolean, msg: string) => { if (!ok) errors.push(`${what}: ${msg}`); };
    switch (w?.kind) {
      case "start": break;
      case "enter": need(zoneIds.has(w.zone), `unknown zone ${w.zone}`); break;
      case "killed":
        need(Array.isArray(w.ids) && w.ids.length > 0, "killed needs ids");
        for (const id of w.ids ?? []) need(foamerIds.has(id) || spawnActions.has(id), `killed names ${id}, not a placed Foamer or a spawn`);
        if (w.count !== undefined) need(Number.isInteger(w.count) && w.count >= 1, "killed count must be 1 or more");
        break;
      case "pressed": need(buttonIds.has(w.button), `unknown button ${w.button}`); break;
      case "taken": need(pickupIds.has(w.pickup), `unknown pickup ${w.pickup}`); break;
      case "after":
        need(triggerIds.has(w.trigger) && w.trigger !== t.id, `after names unknown trigger ${w.trigger}`);
        need(typeof w.seconds === "number" && w.seconds >= 0, "after seconds must be 0 or more");
        break;
      default: errors.push(`${what}: unknown when ${(w as { kind?: string })?.kind}`);
    }
    // A trigger that does nothing itself is fine when an `after` waits on
    // it (a timer start: a converted arena's delayed first wave).
    const timed = triggers.some((o) => o.when?.kind === "after" && o.when.trigger === t.id);
    if (!Array.isArray(t.do) || (t.do.length === 0 && !timed)) {
      errors.push(`${what}: do is empty`);
      continue;
    }
    for (const d of t.do as TriggerDo[]) {
      switch (d.kind) {
        case "spawn":
          claim(d.id, `${what} spawn ${d.id}`);
          need(rigIds.has(d.foamer), `spawn ${d.id}: unknown foamer ${d.foamer}`);
          need(Number.isInteger(d.count) && d.count >= 1, `spawn ${d.id}: count must be 1 or more`);
          need(Array.isArray(d.at) && d.at.length > 0, `spawn ${d.id}: at names no spawn point`);
          for (const a of d.at ?? []) need(spawnIds.has(a), `spawn ${d.id}: unknown spawn point ${a}`);
          break;
        case "wake":
          for (const id of d.ids ?? []) need(foamerIds.has(id), `wake names unknown Foamer ${id}`);
          break;
        case "show":
        case "hide":
          for (const id of d.ids ?? []) need(showable.has(id), `${d.kind} names unknown prim or Foamer ${id}`);
          break;
        case "open":
        case "close":
          need(allDoors.has(d.door), `${d.kind} names unknown door ${d.door}`);
          break;
        case "message":
          need(typeof d.text === "string" && d.text.length > 0, "message needs text");
          break;
        case "checkpoint":
          need(isVec3(d.pos) && Number.isFinite(d.yaw), "checkpoint needs pos and yaw");
          break;
        case "move":
          need(Array.isArray(d.ids) && d.ids.length > 0, "move names nothing");
          for (const id of d.ids ?? []) need(movable.has(id), `move names ${id}, which is unknown or cannot move (breakable and hazard prims and models cannot yet)`);
          need(isVec3(d.by), "move needs by, three numbers");
          need(typeof d.seconds === "number" && d.seconds > 0, "move seconds must be positive");
          need(d.turn === undefined || Number.isFinite(d.turn), "move turn must be a number");
          break;
        default: errors.push(`${what}: unknown do ${(d as { kind?: string }).kind}`);
      }
    }
  }
  for (const f of foamers) {
    if (f.wake === "trigger" || f.hidden) {
      const woken = triggers.some((t) => t.do?.some((d) => d.kind === "wake" && d.ids?.includes(f.id)));
      if (!woken) warnings.push(`foamer ${f.id}: waits for a trigger, but no trigger wakes it`);
    }
  }
  // ED-13: an editor group is a name. The game does not read it.
  const grouped: { id: string; group?: unknown }[] = [
    ...(level.prims ?? []), ...(level.foamers ?? []), ...(level.pickups ?? []),
    ...(level.doors ?? []), ...(level.spawnPoints ?? []), ...(level.zones ?? []),
  ];
  for (const e of grouped) {
    if (e.group !== undefined && (typeof e.group !== "string" || !e.group)) {
      errors.push(`${e.id}: group must be a name`);
    }
  }
}
