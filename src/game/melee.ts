import * as THREE from "three";
import type RAPIER from "@dimforge/rapier3d-compat";
import { CAPSULE_GROUPS, SIGHT_QUERY_GROUPS, type Rapier } from "../physics/world";
import { carveSphere, type RemovedVoxel } from "../voxel/carve";
import type { VoxelTarget } from "../weapons/impacts";
import type { DebrisSystem } from "../voxel/debris";
import type { FoamerSystem } from "../foamers/foamers";
import type { Foamer } from "../foamers/foamer";
import type { Shield } from "../player/shield";
import meleeJson from "../../data/melee.json";

// GAME-06: hand weapons and their charges. The melee key, after the
// finisher had its look at the press: a charged combo, or a weak shield bash
// when the charges are gone. Every number is in data/melee.json under
// `weapons.<id>` (reach, arc, swing time, combo window, charges, recharge,
// maxTargets, carveRadius, debrisMax, bash and hits), read at run time off
// the ACTIVE weapon, never at module load. killDrop is global. The class
// owns the combo, the charges and the hit query; the page owns the key
// order (the finisher first), the sounds and the HUD. R4-12: the player may
// own more than one hand weapon (the sword and the two-handed weapon); the
// active one is the last picked up or the level's first, and `select(id)`
// swaps between them.

interface WeaponHit { damage: number; stagger?: boolean; knockback?: number }
interface WeaponBash {
  damage: number; push: number; cooldown: number; reach: number; arcDeg: number;
  maxTargets: number; carveRadius: number; debrisMax: number; kick: number; kickTime: number;
}
interface WeaponNumbers {
  name: string;
  reach: number; arcDeg: number; swingTime: number; comboWindow: number;
  charges: number; rechargeSeconds: number; maxTargets: number;
  carveRadius: number; debrisMax: number;
  bash: WeaponBash;
  hits: WeaponHit[];
}

interface MeleeData {
  active: string;
  killDrop: { count: number; amount: number };
  weapons: Record<string, WeaponNumbers>;
}
const T = meleeJson as unknown as MeleeData;

const EXCLUDE_SENSORS = 8; // QueryFilterFlags.EXCLUDE_SENSORS (as shield.ts)
const DEG = Math.PI / 180;

/** ENV-01 stage 3: one carve the swing made, with the volume it came from. */
export interface Carve {
  target: VoxelTarget;
  removed: RemovedVoxel[];
}

/** What one press did, for the page's sounds and HUD. */
export interface MeleeEvents {
  /** The combo hit that swung this step (0 is the first), -1 for a bash,
   *  null when the press did nothing. */
  swung: number | null;
  /** A press with no charge and the bash still on cooldown: the empty click. */
  empty: boolean;
  /** The Foamers this press hit (for the hit sound and the watch). */
  hits: Foamer[];
  /** Where a carve happened, for the carve sound. */
  carved: THREE.Vector3[];
  /** ENV-01 stage 3: what the swing carved, with the volume it came from,
   *  so the shared game can count level voxels against a crate (the darts
   *  report theirs through `impacts.onCarve`). */
  carves: Carve[];
  /** Charges a parry or the timer gave back this step. */
  refills: number;
}

// Scratches, one per call batch.
const _chest = new THREE.Vector3();
const _to = new THREE.Vector3();
const _dir = new THREE.Vector3();
const _carve = new THREE.Vector3();
const _drop = new THREE.Vector3();

export class Melee {
  /** Charges of the ACTIVE weapon left (full at level start and on retry). */
  charges = T.weapons[T.active]?.charges ?? 0;
  /** MEL-01: whether the player owns a hand weapon. A campaign that has not
   *  found one owns none, and the key is the bash only (its charges are
   *  never spent, and the view never shows). The test pages and the range
   *  own it, as they always did. Kept as a plain field for the old shape. */
  armed = true;
  /** The hand weapons the player owns, in pickup order. */
  private owned: string[] = [T.active];
  /** The hand weapon in use (its id in data/melee.json `weapons`). */
  active = T.active;
  /** The combo hit the next press swings (0 to hits-1). */
  comboStep = 0;
  /** Seconds left of the running swing (0 when none is). */
  swingLeft = 0;
  /** Seconds left of the bash's cooldown. */
  bashLeft = 0;
  /** ENV-02: presses that spent a swing or a bash, ever. A page that asks
   *  what else a swing reached reads the change, so a held key does not
   *  press a button every step. */
  presses = 0;
  /** ED-06: the combo hit the last press swung (0 to hits-1, -1 for the
   *  bash), null before the first press. `damageOf` turns it into the
   *  damage that swing dealt, so a page can take the same off a breakable. */
  lastSwung: number | null = null;
  /** HP-01: a melee hit killed a Foamer, at the point its health drops. */
  onKill: (f: Foamer, at: THREE.Vector3) => void = () => {};
  /** Fired after the active weapon changed (a pickup took it, a level
   *  started, a restart reset the set) so the page can put the view on the
   *  new weapon. */
  onWeaponChange: () => void = () => {};
  private rechargeLeft = T.weapons[T.active]?.rechargeSeconds ?? 0;
  private lastParries = 0;
  private lastPress = -1e9; // sim time of the last press (the combo window)
  private time = 0;
  private kickLeft = 0;
  private debrisThisSwing = 0;
  private ray: RAPIER.Ray;

  constructor(
    rapier: Rapier,
    private world: RAPIER.World,
    private foamers: FoamerSystem,
    private debris: DebrisSystem,
    private targets: VoxelTarget[],
    private playerCollider: RAPIER.Collider,
  ) {
    this.ray = new rapier.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: -1 });
  }

  /** The active weapon's numbers, read fresh off the data each call.
   *  The active id always names a real weapon (setOwned/select only ever
   *  set known ids). */
  private get w(): WeaponNumbers {
    return T.weapons[this.active]!;
  }
  get ownedIds(): readonly string[] { return this.owned; }
  get maxCharges(): number { return this.w.charges; }
  get swinging(): boolean { return this.swingLeft > 0; }
  get weaponId(): string { return this.active; }
  /** MEL-01: take the hand weapon up (a pickup) or put it away (a restart
   *  that goes back to a level's entry state, where it had not been found).
   *  Bringing it up fills its charges; putting it away drops the swing, so
   *  no stroke outlives the weapon. */
  setArmed(on: boolean): void {
    if (on) {
      this.setOwned([this.active]);
    } else {
      this.setOwned([]);
    }
  }
  /** The hand weapons the player owns, in pickup order, deduped against
   *  the data. Setting the list keeps the active weapon if it is still
   *  owned, otherwise takes the first one owned (or the default if
   *  none). Setting an empty list is the fists: the key is the bash only. */
  setOwned(ids: readonly string[]): void {
    const next: string[] = [];
    for (const id of ids) {
      if (typeof id === "string" && T.weapons[id] && !next.includes(id)) next.push(id);
    }
    this.owned = next;
    this.armed = next.length > 0;
    if (!this.armed) {
      this.charges = 0;
      this.swingLeft = 0;
      this.comboStep = 0;
      this.rechargeLeft = 0;
      this.onWeaponChange();
      return;
    }
    if (!next.includes(this.active)) {
      this.active = next[0]!;
      this.resetForActive();
      this.onWeaponChange();
      return;
    }
    this.charges = this.w.charges;
    this.rechargeLeft = this.w.rechargeSeconds;
  }
  /** The player takes this weapon in hand: owns it, then selects it.
   *  Returns false when the id is not a hand weapon the melee knows. */
  own(id: string): boolean {
    if (!T.weapons[id]) return false;
    if (!this.owned.includes(id)) this.setOwned([...this.owned, id]);
    return this.select(id);
  }
  /** Swap the active weapon for one the player owns. Returns false for an
   *  id that is not owned (a level or pickup naming an unknown weapon). */
  select(id: string): boolean {
    if (!T.weapons[id]) return false;
    if (!this.owned.includes(id)) return false;
    if (this.active === id) return true;
    this.active = id;
    this.resetForActive();
    this.onWeaponChange();
    return true;
  }
  /** The numbers of the active weapon, for the page's buttons and
   *  breakables. */
  get reach(): number { return this.w.reach; }
  get arcDeg(): number { return this.w.arcDeg; }
  get comboHits(): number { return this.w.hits.length; }
  /** ED-06: the damage the swing just made dealt a Foamer, so the page can
   *  take the same off a breakable. `swung` is the press's own index (0 to
   *  hits-1, -1 for the bash), null when the press did nothing. */
  damageOf(swung: number | null): number {
    if (swung === null) return 0;
    return swung < 0 ? this.w.bash.damage : this.w.hits[swung]?.damage ?? 0;
  }
  /** HP-01: the health a melee kill sprays, from data/melee.json. */
  get killDrop(): { count: number; amount: number } { return T.killDrop; }
  /** The bash's view kick in radians; the page adds it to the camera's
   *  climb like the shield's kicks. */
  get kick(): number {
    return this.kickLeft > 0 ? this.w.bash.kick * (this.kickLeft / this.w.bash.kickTime) : 0;
  }

  /** Charges, recharge timer, combo step and the running swing for the
   *  weapon the player is on. */
  private resetForActive(): void {
    this.charges = this.w.charges;
    this.rechargeLeft = this.w.rechargeSeconds;
    this.comboStep = 0;
    this.swingLeft = 0;
    this.bashLeft = 0;
    this.kickLeft = 0;
  }

  /** Full at level start and on retry (the page's restart hooks). */
  reset(): void {
    // MEL-01: a restart fills the charges of a weapon the player owns; none
    // are shown for fists.
    this.charges = this.armed ? this.w.charges : 0;
    this.comboStep = 0;
    this.swingLeft = 0;
    this.bashLeft = 0;
    this.rechargeLeft = this.armed ? this.w.rechargeSeconds : 0;
    this.lastParries = 0;
    this.lastPress = -1e9;
    this.presses = 0;
    this.lastSwung = null;
  }

  /** One fixed step: the timers. The parry refill reads the shield's own
   *  count, so the page just hands over the shield it already has. */
  update(dt: number, shield: Shield): MeleeEvents {
    const e = { swung: null, empty: false, hits: [], carved: [], carves: [], refills: 0 } as MeleeEvents;
    this.time += dt;
    if (this.swingLeft > 0) this.swingLeft = Math.max(0, this.swingLeft - dt);
    if (this.bashLeft > 0) this.bashLeft = Math.max(0, this.bashLeft - dt);
    if (this.kickLeft > 0) this.kickLeft = Math.max(0, this.kickLeft - dt);
    if (shield.parries > this.lastParries) {
      let gained = shield.parries - this.lastParries;
      this.lastParries = shield.parries;
      while (gained-- > 0 && this.give()) e.refills++;
    }
    if (this.armed && this.charges < this.w.charges) {
      this.rechargeLeft -= dt;
      if (this.rechargeLeft <= 0) {
        this.rechargeLeft = this.w.rechargeSeconds;
        if (this.give()) e.refills++;
      }
    } else {
      this.rechargeLeft = this.w.rechargeSeconds;
    }
    return e;
  }

  private give(): boolean {
    // MEL-01: a parry or a recharge cannot arm a weapon that was not found.
    if (!this.armed || this.charges >= this.w.charges) return false;
    this.charges++;
    return true;
  }

  /** The melee press, after the page let the finisher look at it first.
   *  A charged press swings the combo's next hit and spends one charge; a
   *  press with no charge is the shield bash; a press with the bash on
   *  cooldown is the empty click (never nothing). Returns what happened. */
  press(eye: THREE.Vector3, forward: THREE.Vector3, shield: Shield): MeleeEvents {
    const e = { swung: null, empty: false, hits: [], carved: [], carves: [], refills: 0 } as MeleeEvents;
    if (this.swinging) return e;
    if (shield.state === "raised" || shield.charging) return e;
    this.debrisThisSwing = 0;
    // MEL-01: with no hand weapon there is nothing to swing: the key is the
    // bash, which spends no charge.
    if (!this.armed || this.charges <= 0) return this.bash(eye, forward, e);
    const hits = this.w.hits;
    const within = this.time - this.lastPress <= this.w.comboWindow;
    const idx = within ? this.comboStep % hits.length : 0;
    this.lastPress = this.time;
    this.comboStep = (idx + 1) % hits.length;
    this.charges--;
    this.swingLeft = this.w.swingTime;
    const h = hits[idx]!;
    this.strike(eye, forward, this.w.reach, this.w.arcDeg, this.w.maxTargets, h.damage, e);
    if (h.stagger || h.knockback) {
      for (const f of e.hits) {
        if (f.state === "down") continue;
        if (h.stagger) this.foamers.startStagger(f, false, f.spec.stagger.time);
        if (h.knockback) this.push(eye, f, h.knockback);
      }
    }
    this.carveLine(eye, forward, this.w.reach, this.w.carveRadius, this.w.debrisMax, e);
    e.swung = idx;
    this.lastSwung = idx;
    this.presses++;
    return e;
  }

  /** The press with no charge: weak damage, a small push, no stagger, a
   *  longer cooldown, and the view's short shove (the kick getter). */
  private bash(eye: THREE.Vector3, forward: THREE.Vector3, e: MeleeEvents): MeleeEvents {
    const b = this.w.bash;
    if (this.bashLeft > 0) {
      e.empty = true;
      return e;
    }
    this.bashLeft = b.cooldown;
    this.kickLeft = b.kickTime;
    this.lastPress = this.time;
    this.comboStep = 0;
    this.strike(eye, forward, b.reach, b.arcDeg, b.maxTargets, b.damage, e);
    for (const f of e.hits) {
      if (f.state === "down") continue;
      this.push(eye, f, b.push);
    }
    this.carveLine(eye, forward, b.reach, b.carveRadius, b.debrisMax, e);
    e.swung = -1;
    this.lastSwung = -1;
    this.presses++;
    return e;
  }

  /** The Foamers the swing takes: in reach (to the chest), inside the
   *  arc, in sight of the eye, nearest first, at most maxTargets. */
  private strike(
    eye: THREE.Vector3, forward: THREE.Vector3,
    reach: number, arcDeg: number, maxTargets: number, damage: number,
    e: MeleeEvents,
  ): void {
    const cone = Math.cos((arcDeg / 2) * DEG);
    const picked: { f: Foamer; d2: number }[] = [];
    for (const f of this.foamers.list) {
      if (f.state === "down") continue;
      _chest.set(f.centre.x, f.centre.y + f.height * 0.5, f.centre.z);
      const d2 = _chest.distanceToSquared(eye);
      if (d2 > reach * reach) continue;
      _to.copy(_chest).sub(eye);
      const len = _to.length();
      if (len < 1e-6) continue;
      _to.divideScalar(len);
      if (_to.dot(forward) < cone) continue;
      if (!this.inSight(f, eye)) continue;
      picked.push({ f, d2 });
    }
    picked.sort((a, b) => a.d2 - b.d2);
    for (const p of picked.slice(0, maxTargets)) {
      // The non-dart hit: health and the finishable band, no part break
      // and no pop (a foam blade is a bounce, not a dart).
      this.foamers.parryDamage(p.f, damage);
      // HP-01: this hit took it down, so the page sprays the kill's health
      // blobs. The strike skips Foamers already down, so this is the hit
      // that killed it, once.
      if (p.f.state === "down") {
        this.onKill(p.f, _drop.set(p.f.centre.x, p.f.centre.y + 0.3, p.f.centre.z));
      }
      e.hits.push(p.f);
    }
  }

  /** Drive a Foamer along the line from the player through its own
   *  controller (a wall stops it), the shield charge's pattern. */
  private push(eye: THREE.Vector3, f: Foamer, metres: number): void {
    _dir.set(f.centre.x - eye.x, 0, f.centre.z - eye.z);
    const len = Math.hypot(_dir.x, _dir.z);
    if (len < 1e-6) return;
    _dir.x /= len;
    _dir.z /= len;
    let left = metres;
    for (let i = 0; i < 8; i++) {
      const moved = this.foamers.knockStep(f, _dir.x, _dir.z, left);
      if (moved <= 1e-4) break;
      left -= moved;
    }
  }

  /** A small foam sphere where the swing's line meets cover or a Foamer,
   *  through the carve path, capped as darts are. */
  private carveLine(
    eye: THREE.Vector3, forward: THREE.Vector3,
    reach: number, radius: number, cap: number, e: MeleeEvents,
  ): void {
    const room = cap - this.debrisThisSwing;
    if (room <= 0) return;
    this.ray.origin = { x: eye.x, y: eye.y, z: eye.z };
    this.ray.dir = { x: forward.x, y: forward.y, z: forward.z };
    const me = this.playerCollider;
    const hit = this.world.castRay(
      this.ray, reach, true, EXCLUDE_SENSORS, SIGHT_QUERY_GROUPS,
      undefined, undefined,
      (c) => c !== me && c.collisionGroups() !== CAPSULE_GROUPS,
    );
    if (!hit) return;
    const target = this.targets.find((t) => t.owns(hit.collider));
    if (!target) return;
    const vs = target.volume.voxelSize;
    const r = radius * (target.carveScale ?? 1);
    _carve.copy(eye).addScaledVector(forward, Math.max(0, hit.timeOfImpact - vs * 0.5));
    target.worldToVoxel(_carve);
    const removed = carveSphere(target.volume, _carve.x, _carve.y, _carve.z, r / vs);
    if (removed.length === 0) return;
    this.debrisThisSwing += Math.min(room, removed.length);
    e.carves.push({ target, removed });
    _dir.copy(eye).addScaledVector(forward, hit.timeOfImpact);
    this.debris.spawn(removed.slice(0, room), _dir, vs, (v) => target.voxelToWorld(v));
    e.carved.push(_dir.clone());
  }

  /** The chest in sight of the eye: the shield lock's sight test, with the
   *  candidate's capsule and the player's own excluded. */
  private inSight(f: Foamer, from: THREE.Vector3): boolean {
    _to.copy(f.centre).setY(f.centre.y + f.height * 0.5).sub(from);
    const len = _to.length();
    if (len < 1e-6) return true;
    _to.divideScalar(len);
    this.ray.origin = { x: from.x, y: from.y, z: from.z };
    this.ray.dir = { x: _to.x, y: _to.y, z: _to.z };
    const a = f.capsule;
    const me = this.playerCollider;
    const hit = this.world.castRay(
      this.ray, len - 0.1, true, EXCLUDE_SENSORS, SIGHT_QUERY_GROUPS,
      undefined, undefined,
      (c) => c !== a && c !== me && c.collisionGroups() !== CAPSULE_GROUPS,
    );
    return !hit;
  }
}

/** The card's key order on melee, in one place the page and the tests
 *  share: the finisher sees the press first, and the weapon gets it only
 *  when finisherHas() says none can take it. Returns null when the
 *  finisher took it. */
export function meleePress(
  melee: Melee, eye: THREE.Vector3, forward: THREE.Vector3,
  shield: Shield, finisherHas: () => boolean,
): MeleeEvents | null {
  if (finisherHas()) return null;
  return melee.press(eye, forward, shield);
}
