import * as THREE from "three";
import type RAPIER from "@dimforge/rapier3d-compat";
import type { Rapier } from "../physics/world";
import tuning from "../../data/darts.json";
import { buildDartGeometry } from "./dart-model";
import type { DartTypeSpec, DartTypeName } from "./dart-model";
import { DART_TYPES } from "./dart-model";
import { CAPSULE_GROUPS, RAGDOLL_GROUPS, DEBRIS_GROUPS } from "../physics/world";

export type { DartTypeName } from "./dart-model";

/** GAME-09b: the chunk block of a blaster or mod that can blow a hole
 *  through a Foamer. carveRadius: the hole's radius in metres. push:
 *  multiplies the ragdoll's kill push along the shot. PT-03 dropped
 *  rangeMetres: the impact rule reads distance itself. */
export interface ShotChunk {
  carveRadius: number;
  push: number;
}

/** PT-03: how far the shot still counts as point blank for the impact
 *  rule (src/foamers/impact.ts). near is 1 within fullMetres of the muzzle
 *  and falls in a straight line to 0 at zeroMetres. A blaster or a mod may
 *  carry its own block; resolveSpec falls back to the shared defaults in
 *  data/blasters.json's impact block. */
export interface ImpactRange {
  fullMetres: number;
  zeroMetres: number;
  /** Paul, 2026-11-13 (B05): the least impact a kill by this blaster has. */
  floor?: number;
}

/** GAME-09b: what a shot's darts carry so a hit can judge the chunk rule.
 *  id groups the darts of one trigger pull; muzzle is where they left. */
/** GAME-09d: what a shot's darts carry so a hit can run the explosion.
 *  explodes: this dart explodes where it first hits (B06's explosive mod).
 *  exploded: set once the blast has run, so a bounce never doubles it.
 *  GAME-09f: clustered: the blast also throws four small blasts around it
 *  (B07's cluster mod). liveRound: the round stops where it first hits and
 *  stays live until it is detonated (B07's remote mod), instead of blasting
 *  on the hit. */
export interface DartShot {
  id: number;
  muzzle: THREE.Vector3;
  chunk: ShotChunk | null;
  /** PT-03: the distance half of the impact rule, or null to fall back to
   *  the shared defaults. Optional so a test shot without one still compiles. */
  impact?: ImpactRange | null;
  explodes?: boolean;
  exploded?: boolean;
  clustered?: boolean;
  liveRound?: boolean;
}

export interface DartHit {
  point: THREE.Vector3;       // world position of the hit
  normal: THREE.Vector3;      // surface normal at the hit
  direction: THREE.Vector3;   // unit flight direction at impact
  speed: number;              // m/s at impact
  type: DartTypeName;
  collider: RAPIER.Collider;  // what was hit
  /** R4-22: the position the dart started this flight step from (cloned).
   *  Optional only because a few tests build a hand-made hit; every real
   *  hit carries it. */
  from?: THREE.Vector3;
  /** The material of the voxel hit, filled in by DartImpacts in its onHit
   *  subscription (which the darts fire before the dart sound's own read),
   *  or a Foamer part's "foamer" label from the Foamer system. Null when
   *  the hit was not on a voxel volume the sounds distinguish. */
  material: string | null;
  /** GAME-09b: the shot this dart left on, when the caller tagged it. */
  shot: DartShot | null;
  /** GAME-09e: the Foamer whose part was hit, as a key (its root body's
   *  handle), set by the Foamer system in the onHit chain. Absent or null
   *  for a wall, a floor, a broken piece: anything that is not a live
   *  Foamer part. A piercing dart uses it to pass through each Foamer once. */
  foamerKey?: number | null;
  /** GAME-09e: for a piercing dart only, the body handles of the Foamer
   *  whose part was hit (its root and every part body), set by the Foamer
   *  system. The dart's ray cast ignores them from here on, so a dart that
   *  went through a Foamer never meets its far side. Absent otherwise. */
  foamerBodies?: number[];
  /** The Foamers this dart has already hurt (their keys): the dart's own
   *  list, which the Foamer system adds to. It bounces about in the hole it
   *  made and meets the same Foamer again, and that does no more damage. */
  hurt?: number[];
  /** R5-09: set by a hit subscriber (the rail round's wall bore) to spend
   *  the round where it met the surface: stepFlying frees the slot instead
   *  of bouncing the dart. Absent unless a subscriber spent it. */
  spent?: boolean;
  /** R5-09: set by a hit subscriber that bored the round clean through a
   *  voxel volume: the round carries on from this point (just past the far
   *  side of the hole) along its direction instead of bouncing. */
  carried?: THREE.Vector3;
}

/** Where a dart came to rest on a surface. `point` is the dart's own
 *  vector, read at call time. */
export interface DartRestEvent {
  point: THREE.Vector3;
}

// Darts are not Rapier bodies. At full rate, up to 310 live darts mean 310
// thin ray casts per step, which is far cheaper than 310 rigid bodies. All
// vectors are allocated once at construction; nothing is allocated per shot
// or per step after that.

const TUNE = { ...tuning };
// R4-03: the share of the player's own velocity a fired dart takes.
const CARRY = TUNE.playerCarry;
const FADE = 0.3;          // seconds a resting dart takes to shrink to zero
const REST_SPEED = 1.5;    // m/s: below this speed on the ground, a dart rests
const SINK = 0.3;          // tip depth into the surface, in dart lengths
const KILL_Y = -25;        // darts that fell off the course are freed
const EXCLUDE_SENSORS = 8; // QueryFilterFlags.EXCLUDE_SENSORS

const FLYING = 0;
const STUCK = 1;
const RESTING = 2;
const FADING = 3;
// GAME-09f: a remote round that hit something and sits where it stopped,
// waiting to be detonated. Not simulated: it does not fall or bounce.
const LIVE = 4;

const AXIS_Z = new THREE.Vector3(0, 0, 1);
const UP = new THREE.Vector3(0, 1, 0);

// Dart types come from data/darts.json (GAME-09), not a hard-coded list.
const TYPE_NAMES: DartTypeName[] = DART_TYPES;

interface Slot {
  alive: boolean;
  state: number;
  type: DartTypeName;
  spec: DartTypeSpec;
  canStick: boolean;     // sucked-off darts bounce instead of re-sticking
  pos: THREE.Vector3;
  vel: THREE.Vector3;
  quat: THREE.Quaternion;
  prevPos: THREE.Vector3;  // pose before the last step, for render interpolation
  prevQuat: THREE.Quaternion;
  /** R4-22: where this flight leg started (the muzzle, or the bounce point). */
  flightStart: THREE.Vector3;
  scale: number;
  restT: number;         // seconds in flight, or resting, then fading
  order: number;         // allocation order, for oldest-first recycling
  body: RAPIER.RigidBody | null; // rigid body a stuck dart follows
  coll: RAPIER.Collider | null;  // collider a stuck dart is fixed to
  local: THREE.Vector3;          // stuck offset in body-local space
  lquat: THREE.Quaternion;         // stuck rotation in body-local space
  inst: number;                   // index in list[type]
  shot: DartShot | null;         // GAME-09b: the shot it left on
  shotBuf: DartShot;             // its own copy, so the next pull cannot change it
  /** GAME-09e: the Foamers this dart has already pierced (their keys), at
   *  most the type's pierce. Empty unless the type pierces. */
  pierced: number[];
  /** GAME-09e: every body handle belonging to a pierced Foamer, ignored by
   *  the ray cast while pierced is not empty. */
  piercedBodies: number[];
  /** The Foamers this dart has hurt: each takes its damage once. */
  hurt: number[];
  /** GAME-09g: bounces a foam ball (B08) has left before it falls and
   *  rests like a dart. Set from the type's `bounces` in fire(); 0 for
   *  every dart type. */
  bounceLeft: number;
}

export class DartSystem {
  /** Called once per hit. Other systems subscribe here later. */
  onHit: (hit: DartHit) => void = () => {};

  /** Called once per dart hit, after the onHit chain, so DartImpacts has
   *  filled in the material on the DartHit before the dart sound hears.
   *  The same DartHit object, the same point clone onHit got. AUD-01
   *  reads it for the dart surface sounds. */
  onDartHit: (hit: DartHit) => void = () => {};

  /** Called once per dart that comes to rest on a surface (the RESTING
   *  state). AUD-01 uses the point for the DT-floor sound. */
  onDartRest: (e: DartRestEvent) => void = () => {};

  /** GAME-09d: called once per explosive dart, on its FIRST hit, with that
   *  hit (walls, the floor and Foamer parts all count). DartImpacts wires
   *  it to the shared ExplosionSystem when the page passes one. */
  onExplosiveHit: (hit: DartHit) => void = () => {};

  /** PT-03 stage 3: called once per piercing dart, when its pass through
   *  a body starts. It passes the entry hit and the exit hit: where the
   *  line leaves that body's far side, or null when it does not. The
   *  Foamer system carves the exit face into a part, so the hole shows
   *  on the far side of the body too, not only where the dart met it. */
  onPierceExit: (entry: DartHit, exit: DartHit | null) => void = () => {};

  /** GAME-09f: called once per remote round that goes off, with where it
   *  sits, its dart type (the blast's profile) and its cluster flag. Fires
   *  when the blaster detonates the live rounds and when a round past the
   *  live cap goes off to make room. DartImpacts wires it to the shared
   *  ExplosionSystem when the page passes one. */
  onDetonate: (point: THREE.Vector3, type: DartTypeName, clustered: boolean) => void =
    () => {};

  /** R4-03: the player's own velocity, added to every dart this system
   *  fires by playerCarry (data/darts.json). The muzzle moves with the
   *  player, so a dart that ignored that motion left the muzzle behind
   *  sideways while strafing. The page writes it each fixed step; left at
   *  zero (the tests) a dart's flight is exactly as it was. */
  readonly carry = new THREE.Vector3();

  private world: RAPIER.World;
  private ignore: RAPIER.Collider;
  private capFly = TUNE.maxLive;
  private capStick = TUNE.maxStuck;
  private capRest = TUNE.maxResting;
  /** GAME-09f: live remote rounds at once (B07's cap); firing past it
   *  detonates the oldest. */
  private capLive = TUNE.maxLiveRounds;
  private life = TUNE.lifetime;

  private slots: Slot[] = [];
  private free: number[] = [];
  private list = {} as Record<DartTypeName, number[]>;
  private count: Record<number, number> = { [FLYING]: 0, [STUCK]: 0, [RESTING]: 0, [FADING]: 0, [LIVE]: 0 };
  private meshes: Record<DartTypeName, THREE.InstancedMesh> =
    {} as Record<DartTypeName, THREE.InstancedMesh>;
  private seq = 0;

  // Scratch vectors. Written to, never replaced after construction.
  private _dn = new THREE.Vector3();
  private _hp = new THREE.Vector3();
  private _n3 = new THREE.Vector3();
  private _m = new THREE.Matrix4();
  private _s3 = new THREE.Vector3();
  private _rp = new THREE.Vector3();
  private _rq = new THREE.Quaternion();
  private _q = new THREE.Quaternion();
  private _qi = new THREE.Quaternion();
  private _po = { x: 0, y: 0, z: 0 };
  private _pd = { x: 0, y: 0, z: 0 };
  private _ray: RAPIER.Ray;

  constructor(scene: THREE.Scene, world: RAPIER.World, rapier: Rapier, ignore: RAPIER.Collider) {
    this.world = world;
    this.ignore = ignore;
    const n = TUNE.maxLive + TUNE.maxStuck + TUNE.maxResting;
    for (const type of TYPE_NAMES) {
      this.list[type] = [];
      const geo = buildDartGeometry(TUNE.types[type]);
      const mat = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 });
      const inst = new THREE.InstancedMesh(geo, mat, n);
      inst.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
      inst.count = 0;
      inst.frustumCulled = false; // instances move; skip the tiny static bounds
      scene.add(inst);
      this.meshes[type] = inst;
    }
    for (let i = 0; i < n; i++) {
      this.slots.push({
        alive: false,
        state: FLYING,
        type: DART_TYPES[0],
        spec: TUNE.types[DART_TYPES[0]],
        canStick: true,
        pos: new THREE.Vector3(),
        vel: new THREE.Vector3(),
        quat: new THREE.Quaternion(),
        prevPos: new THREE.Vector3(),
        prevQuat: new THREE.Quaternion(),
        flightStart: new THREE.Vector3(),
        scale: 1,
        restT: 0,
        order: 0,
        body: null,
        coll: null,
        local: new THREE.Vector3(),
        lquat: new THREE.Quaternion(),
        inst: 0,
        shot: null,
        shotBuf: { id: 0, muzzle: new THREE.Vector3(), chunk: null },
        pierced: [],
        piercedBodies: [],
        hurt: [],
        bounceLeft: 0,
      });
      this.free.push(i);
    }
    this._ray = new rapier.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: -1 });
  }

  fire(
    origin: THREE.Vector3,
    direction: THREE.Vector3,
    type: DartTypeName,
    shot: DartShot | null = null,
  ): void {
    const spec = TUNE.types[type];
    if (this.count[FLYING] >= this.capFly) this.killOldest(FLYING);
    // GAME-09f: a live cap already full: the oldest live round goes off to
    // make room before this one flies (the card: a fourth is fired).
    while (shot?.liveRound && this.count[LIVE] >= this.capLive) {
      const oldest = this.oldest(LIVE);
      if (oldest < 0) break;
      const o = this.slots[oldest];
      this.onDetonate(o.pos.clone(), o.type, o.shot?.clustered ?? false);
      this.kill(oldest);
    }
    const i = this.free.pop();
    if (i === undefined) return; // every slot busy; drop this shot
    const s = this.slots[i];
    s.alive = true;
    s.state = FLYING;
    s.type = type;
    s.spec = spec;
    s.canStick = true;
    s.pos.copy(origin);
    s.flightStart.copy(origin);
    this._dn.copy(direction);
    if (this._dn.lengthSq() < 1e-9) this._dn.set(0, 0, -1);
    this._dn.normalize();
    s.vel.copy(this._dn).multiplyScalar(spec.speed);
    // R4-03: the muzzle moves with the player, so the dart leaves it with
    // that motion too, or it drifts off the muzzle while strafing.
    s.vel.addScaledVector(this.carry, CARRY);
    s.quat.setFromUnitVectors(AXIS_Z, this._dn);
    s.prevPos.copy(s.pos);
    s.prevQuat.copy(s.quat);
    s.scale = 1;
    s.restT = 0;
    s.order = this.seq++;
    s.body = null;
    s.coll = null;
    s.pierced.length = 0;
    s.piercedBodies.length = 0;
    s.hurt.length = 0;
    // GAME-09g: a foam ball starts with its type's bounce budget.
    s.bounceLeft = "bounces" in spec ? spec.bounces : 0;
    this.count[FLYING]++;
    // A copy: the blaster reuses one shot object, and its next trigger pull
    // must not rewrite the id and muzzle of darts still in flight.
    if (shot) {
      s.shotBuf.id = shot.id;
      s.shotBuf.muzzle.copy(shot.muzzle);
      s.shotBuf.chunk = shot.chunk;
      // The blaster's own impact block (B03's point blank, B05's): left
      // out of this copy, every kill read the shared defaults instead.
      s.shotBuf.impact = shot.impact ?? null;
      // GAME-09d: the explosive flag comes from the blaster's shot; the
      // fired flag is the slot's own, reset here so a recycled slot never
      // inherits a blast that already ran.
      s.shotBuf.explodes = shot.explodes ?? false;
      s.shotBuf.exploded = false;
      s.shotBuf.clustered = shot.clustered ?? false;
      s.shotBuf.liveRound = shot.liveRound ?? false;
      s.shot = s.shotBuf;
    } else s.shot = null;
    s.inst = this.list[type].length;
    this.list[type].push(i);
  }

  /** GAME-09d: called at the top of every fixed step, with dt. The page
   *  that wires an ExplosionSystem through DartImpacts uses it to tick the
   *  blast cap's simulation clock (no wall clock, so tests are load
   *  proof). */
  onUpdate: (dt: number) => void = () => {};

  /** Fixed step. Call before world.step(). */
  update(dt: number): void {
    this.onUpdate(dt);
    for (let i = 0; i < this.slots.length; i++) {
      const s = this.slots[i];
      if (!s.alive) continue;
      s.prevPos.copy(s.pos);
      s.prevQuat.copy(s.quat);
      if (s.state === STUCK) {
        this.stepStuck(s);
        continue;
      }
      if (s.state === LIVE) continue; // a waiting remote round is not simulated
      if (s.state === FLYING) {
        this.stepFlying(s, dt);
        continue;
      }
      // Resting and fading share an age countdown.
      s.restT += dt;
      if (s.state === RESTING && s.restT >= this.life) {
        s.state = FADING;
        s.restT = 0;
        this.count[RESTING]--;
        this.count[FADING]++;
      }
      if (s.state === FADING) {
        s.scale = Math.max(0, 1 - s.restT / FADE);
        if (s.scale <= 0) this.kill(i);
      }
    }
    // Trim to the caps. A batch of darts can land in the same step, so a
    // while loop, not a single kill.
    while (this.count[STUCK] > this.capStick) this.killOldest(STUCK);
    while (this.count[RESTING] > this.capRest) this.killOldest(RESTING);
  }

  /** Write instance matrices. Call once per render frame. alpha (0 to 1)
   *  places each dart between its last two steps, so darts move smoothly
   *  on displays faster than the 60 Hz step. */
  syncRender(alpha = 1): void {
    for (const type of TYPE_NAMES) {
      const mesh = this.meshes[type];
      const list = this.list[type];
      const count = list.length;
      mesh.count = count;
      for (let k = 0; k < count; k++) {
        const s = this.slots[list[k]];
        this._s3.setScalar(s.scale);
        this._rp.lerpVectors(s.prevPos, s.pos, alpha);
        this._rq.slerpQuaternions(s.prevQuat, s.quat, alpha);
        this._m.compose(this._rp, this._rq, this._s3);
        mesh.setMatrixAt(k, this._m);
      }
      if (count > 0) mesh.instanceMatrix.needsUpdate = true;
    }
  }

  /** For tests and debug: counts by state. */
  stats(): { flying: number; stuck: number; resting: number } {
    return {
      flying: this.count[FLYING],
      stuck: this.count[STUCK],
      resting: this.count[RESTING],
    };
  }

  /** GAME-09f: the live remote rounds waiting to be detonated (B07's
   *  remote mod). The blaster reads this on a fire press: any live round
   *  turns the press into a detonation instead of a shot. */
  liveRounds(): number {
    return this.count[LIVE];
  }

  /** GAME-09f: every live remote round goes off at its own spot, oldest
   *  first, each through onDetonate. Returns how many went off. */
  detonateLive(): number {
    let n = 0;
    for (let i = 0; i < this.slots.length; i++) {
      const s = this.slots[i];
      if (!s.alive || s.state !== LIVE) continue;
      this.onDetonate(s.pos.clone(), s.type, s.shot?.clustered ?? false);
      this.kill(i);
      n++;
    }
    return n;
  }

  // -- steps ------------------------------------------------------------

  private stepFlying(s: Slot, dt: number) {
    // A dart that never lands (wedged inside geometry) is freed after the
    // same lifetime as a resting one.
    s.restT += dt;
    if (s.restT >= this.life) return this.killSlot(s);
    s.vel.y -= 9.81 * s.spec.gravityScale * dt;
    const f = Math.max(0, 1 - s.spec.drag * dt);
    s.vel.x *= f;
    s.vel.y *= f;
    s.vel.z *= f;
    const speed = s.vel.length();
    if (speed < 1e-4) {
      if (s.pos.y < KILL_Y) this.killSlot(s);
      return;
    }
    this._dn.copy(s.vel).multiplyScalar(1 / speed);
    // PT-06: a dart in flight turns along its velocity every step, so its
    // tip leads through the arc and after each bounce. A ball (B08, and
    // PT-06 the B07 launcher round) is round and does not need to turn.
    if (!("shape" in s.spec && s.spec.shape === "ball")) {
      s.quat.setFromUnitVectors(AXIS_Z, this._dn);
    }
    const maxDist = speed * dt;
    this._po.x = s.pos.x; this._po.y = s.pos.y; this._po.z = s.pos.z;
    this._pd.x = this._dn.x; this._pd.y = this._dn.y; this._pd.z = this._dn.z;
    this._ray.origin = this._po;
    this._ray.dir = this._pd;
    const hit = this.world.castRayAndGetNormal(
      this._ray, maxDist, true, EXCLUDE_SENSORS, undefined, this.ignore, undefined,
      // Ragdolls are scenery: darts fly through them. Only the ragdoll part
      // builders set RAGDOLL_GROUPS, so an exact-match check cannot exclude
      // any default-group collider. A Foamer's movement capsule is not drawn
      // and its parts take the hits, so darts pass it too (exact match
      // again: a default collider's membership has every bit set).
      (c) => {
        const g = c.collisionGroups();
        if (g === RAGDOLL_GROUPS || g === CAPSULE_GROUPS) return false;
        // A piercing dart flies through loose foam chunks: the ones its own
        // entry hole throws out at random speeds stopped it on some shots
        // (review: B05 heavy flaky, "damaged 2 of 4").
        if (s.spec.pierce > 0 && g === DEBRIS_GROUPS) return false;
        // GAME-09e: a dart that has pierced a Foamer ignores that Foamer's
        // colliders for the rest of its flight, so it never meets the same
        // one twice (the far side of the one it just went through).
        if (s.pierced.length > 0) {
          const h = c.parent()?.handle;
          if (h !== undefined && s.piercedBodies.includes(h)) return false;
        }
        return true;
      },
    );
    if (hit) {
      // timeOfImpact is a distance in metres along the unit ray, already
      // capped at maxDist by the engine, but the min keeps it in range.
      const t = Math.min(maxDist, hit.timeOfImpact);
      this._hp.copy(this._dn).multiplyScalar(t).add(s.pos);
      this._n3.set(hit.normal.x, hit.normal.y, hit.normal.z);
      // The body's parent is looked up before the hit callback: a dart can
      // pop the Foamer it hit (the system removes its body inside onHit),
      // and a collider without a live body must not be queried.
      const hitBody = hit.collider.parent();
      const hitDynamic = hitBody ? hitBody.isDynamic() : false;
      const dartHit: DartHit = {
        point: this._hp.clone(),
        normal: this._n3.clone(),
        direction: this._dn.clone(),
        speed,
        type: s.type,
        collider: hit.collider,
        from: s.flightStart.clone(),
        material: null,
        shot: s.shot,
        foamerKey: null,
        hurt: s.hurt,
      };
      this.onHit(dartHit);
      // After the onHit chain, so the sounds read the material.
      this.onDartHit(dartHit);
      // GAME-09d: an explosive dart blasts on its first hit whatever it
      // hit. The flag lives on the slot's own shot copy, so a bounce off a
      // hard surface never fires a second blast. GAME-09f: a remote round
      // does not blast here: it stops where it hit and stays live until
      // detonated (the round's own copy keeps the exploded flag, so it
      // never blasts twice even after a detonation).
      if (s.shot && s.shot.explodes && !s.shot.exploded) {
        s.shot.exploded = true;
        if (s.shot.liveRound) {
          s.pos.copy(this._hp);
          s.vel.set(0, 0, 0);
          s.state = LIVE;
          this.count[FLYING]--;
          this.count[LIVE]++;
          return;
        }
        this.onExplosiveHit(dartHit);
        // The round's own blast consumed it: nothing is left flying,
        // resting or stuck.
        this.killSlot(s);
        return;
      }
      // R5-09: a hit subscriber spent the round here (the rail round's wall
      // bore, when the shot's depth or voxel budget is used up, or it met
      // voxel it cannot cut): it does not bounce, it drops out of the sky.
      if (dartHit.spent) {
        this.killSlot(s);
        return;
      }
      // R5-09: the round bored clean through the volume it met: it carries
      // on from the far side of the hole, the way a dart that pierced a
      // Foamer steps past the face it went in through.
      if (dartHit.carried) {
        s.pos.copy(dartHit.carried);
        s.flightStart.copy(s.pos);
        if (s.pos.y < KILL_Y) this.killSlot(s);
        return;
      }
      // Push dynamic bodies along the flight direction at the impact point.
      // The push never changes a body's speed by more than maxPushSpeed: a
      // foam chunk weighs a few grams, and the full impulse would fling it
      // at hundreds of m/s. A body removed inside onHit (a popped Foamer,
      // or an impact cube the hit's own new cubes pushed out of the ring)
      // must not be touched: Rapier panics and the game stops.
      const bodyGone = hitBody !== null && !this.world.getRigidBody(hitBody.handle);
      if (hitBody && hitDynamic && !bodyGone) {
        const k = Math.min(s.spec.impulse, hitBody.mass() * tuning.maxPushSpeed);
        hitBody.applyImpulseAtPoint(
          { x: this._dn.x * k, y: this._dn.y * k, z: this._dn.z * k },
          { x: this._hp.x, y: this._hp.y, z: this._hp.z },
          true,
        );
      }
      // GAME-09e: a piercing dart that met a live Foamer part it has not
      // hit yet, and still has pierce to spend, carries on through: the
      // damage and the carve above already ran for this hit. A wall or the
      // floor (no foamerKey), or the same Foamer again, stops it, and so
      // does a dart that has used up its pierce. The step past the surface
      // is along the flight line, so the entry face is not met twice.
      const key = dartHit.foamerKey;
      const pierce = s.spec.pierce;
      if (pierce > 0 && typeof key === "number" && !s.pierced.includes(key) && s.pierced.length < pierce) {
        s.pierced.push(key);
        const bodies = dartHit.foamerBodies ?? [];
        for (const h of bodies) if (!s.piercedBodies.includes(h)) s.piercedBodies.push(h);
        // PT-03 stage 3: where its line leaves the body it goes through:
        // the punch shows on that far face. The entry carve may have
        // opened the near face (in the test, whose mesher is at once) or
        // not (in the game, whose colliders remesh behind), so the line is
        // walked face to face: a face met is stepped past, and the LAST
        // face the walk meets is the exit. It ends when a step past a face
        // meets no other part of any crossed body. The exit is measured
        // from the walk's own line (the face's own origin and distance),
        // not from the entry, and a body gone to debris tells as null.
        this._po.x = this._hp.x + this._dn.x * 0.02;
        this._po.y = this._hp.y + this._dn.y * 0.02;
        this._po.z = this._hp.z + this._dn.z * 0.02;
        this._ray.origin = this._po;
        this._ray.dir = this._pd;
        const faceOf = () =>
          this.world.castRay(
            this._ray, 12, true, EXCLUDE_SENSORS, undefined, undefined, undefined,
            (c) => {
              const h = c.parent()?.handle;
              return h !== undefined && bodies.includes(h);
            },
          ) ?? null;
        let cur = faceOf();
        let exX = NaN, exY = NaN, exZ = NaN;
        for (let face = 0; face < 4 && cur && cur.timeOfImpact >= 1e-4; face++) {
          const t = Math.min(12, cur.timeOfImpact);
          exX = this._po.x + this._dn.x * t;
          exY = this._po.y + this._dn.y * t;
          exZ = this._po.z + this._dn.z * t;
          this._po.x += this._dn.x * (t + 0.02);
          this._po.y += this._dn.y * (t + 0.02);
          this._po.z += this._dn.z * (t + 0.02);
          this._ray.origin = this._po;
          cur = faceOf();
        }
        if (!Number.isNaN(exX)) {
          this.onPierceExit(dartHit, {
            point: new THREE.Vector3(exX, exY, exZ),
            normal: dartHit.normal.clone(),
            direction: dartHit.direction.clone(),
            speed: dartHit.speed,
            type: s.type,
            collider: dartHit.collider,
            from: (dartHit.from ?? dartHit.point).clone(),
            material: dartHit.material,
            shot: dartHit.shot,
            foamerKey: key,
            foamerBodies: bodies,
          });
        } else {
          this.onPierceExit(dartHit, null);
        }
        s.pos.copy(this._hp).addScaledVector(this._dn, 0.03);
        if (s.pos.y < KILL_Y) this.killSlot(s);
        return;
      }
      // A body removed inside onHit (a popped Foamer) has nothing left to
      // stick to: the dart bounces off where it was and, like a released
      // dart, does not stick again (not even to the foam chunks).
      if (bodyGone) s.canStick = false;
      if (s.spec.sticks && s.canStick && !bodyGone) {
        this.stick(s, hit, hitBody);
        return;
      }
      // GAME-09g: a foam ball (B08) ricochets off a hard surface: it
      // bounces with restitution of its speed up to its type's `bounces`
      // times, never coming to rest on one of them. With the budget spent
      // it takes the ordinary dart path below: it bounces off and falls,
      // and rests on the floor like a dart (review: it used to stop dead
      // where it touched, so a ball could hang on a wall).
      if (s.bounceLeft > 0) {
        s.bounceLeft -= 1;
        // Reflect the velocity about the surface normal, scaled by restitution.
        const n = this._n3;
        const d = s.vel.x * n.x + s.vel.y * n.y + s.vel.z * n.z;
        s.vel.x = (s.vel.x - 2 * d * n.x) * s.spec.restitution;
        s.vel.y = (s.vel.y - 2 * d * n.y) * s.spec.restitution;
        s.vel.z = (s.vel.z - 2 * d * n.z) * s.spec.restitution;
        // Step off the surface a touch so it does not re-hit the same face.
        s.pos.copy(this._hp).addScaledVector(n, 0.004);
        s.flightStart.copy(s.pos);
        return;
      }
      // Reflect the velocity about the surface normal, scaled by restitution.
      const n = this._n3;
      const d = s.vel.x * n.x + s.vel.y * n.y + s.vel.z * n.z;
      s.vel.x -= 2 * d * n.x;
      s.vel.y -= 2 * d * n.y;
      s.vel.z -= 2 * d * n.z;
      s.vel.multiplyScalar(s.spec.restitution);
      // Step off the surface a touch so it does not re-hit the same face.
      s.pos.copy(this._hp).addScaledVector(n, 0.004);
      s.flightStart.copy(s.pos);
      if (s.vel.length() < REST_SPEED && n.y > 0.7) {
        // Resting: lies flat on the surface along its flight heading and
        // stops being simulated.
        s.state = RESTING;
        s.pos.copy(this._hp).addScaledVector(UP, s.spec.radius);
        this._s3.set(this._dn.x, 0, this._dn.z);
        if (this._s3.lengthSq() < 1e-6) this._s3.set(0, 0, 1);
        s.quat.setFromUnitVectors(AXIS_Z, this._s3.normalize());
        s.vel.set(0, 0, 0);
        s.restT = 0;
        this.count[FLYING]--;
        this.count[RESTING]++;
        this.onDartRest({ point: s.pos });
      }
      return;
    }
    s.pos.addScaledVector(this._dn, maxDist);
    if (s.pos.y < KILL_Y) this.killSlot(s);
  }

  /**
   * Every stuck dart within `radius` metres of `centre` becomes a falling
   * non-sticking dart (the same path as the collider-removed case in
   * stepStuck). Returns how many were released.
   */
  releaseInSphere(centre: THREE.Vector3, radius: number): number {
    const r2 = radius * radius;
    let n = 0;
    for (const s of this.slots) {
      if (!s.alive || s.state !== STUCK) continue;
      if (s.pos.distanceToSquared(centre) <= r2) {
        s.state = FLYING;
        s.vel.set(0, 0, 0);
        s.body = null;
        s.coll = null;
        s.canStick = false;
        this.count[STUCK]--;
        this.count[FLYING]++;
        n++;
      }
    }
    return n;
  }

  // A stuck dart is glued to its body's local frame and rides along. When
  // the collider, or the whole body, is gone the dart falls as an unstuck
  // dart (rule 3).
  private stepStuck(s: Slot) {
    if (!s.body) return; // stuck to a fixed collider with no body: transform is static
    if (!this.world.getRigidBody(s.body.handle)) {
      // The body was removed from the world (the Foamer popped): the dart
      // falls, exactly like the collider-removed case below.
      s.state = FLYING;
      s.vel.set(0, 0, 0);
      s.body = null;
      s.coll = null;
      s.canStick = false;
      this.count[STUCK]--;
      this.count[FLYING]++;
      return;
    }
    if (s.coll && !this.world.getCollider(s.coll.handle)) {
      s.state = FLYING;
      s.vel.set(0, 0, 0);
      s.body = null;
      s.coll = null;
      s.canStick = false;
      this.count[STUCK]--;
      this.count[FLYING]++;
      return;
    }
    const p = s.body.translation();
    const r = s.body.rotation();
    this._q.set(r.x, r.y, r.z, r.w);
    s.pos.copy(s.local).applyQuaternion(this._q).add(p);
    s.quat.copy(s.lquat).premultiply(this._q);
  }

  private stick(s: Slot, hit: RAPIER.RayColliderIntersection, hitBody: RAPIER.RigidBody | null) {
    // The tip is sunk 0.3 * length into the surface, the dart points along
    // its flight direction (+Z is the tip of the geometry).
    s.pos.copy(this._hp).addScaledVector(this._n3, -SINK * s.spec.length);
    s.quat.setFromUnitVectors(AXIS_Z, this._dn);
    s.state = STUCK;
    this.count[FLYING]--;
    this.count[STUCK]++;
    const rb = hitBody;
    // A fixed collider is never replaced by a remesh while the dart rides
    // with it, so keep body and coll null: the dart stays stuck in place.
    // A kinematic body (a Foamer) is re-meshed as it is carved, which
    // replaces its chunk colliders, so keep the body but leave coll null:
    // the dart rides on the body's transform alone and survives the remesh.
    // The body is gone for good when the Foamer pops, and stepStuck drops
    // the dart then, exactly like the collider-removed case.
    if (rb && !rb.isFixed()) {
      const p = rb.translation();
      const r = rb.rotation();
      this._q.set(r.x, r.y, r.z, r.w);
      this._qi.copy(this._q).invert();
      s.local.copy(s.pos).sub(p).applyQuaternion(this._qi);
      s.lquat.copy(this._qi).multiply(s.quat);
      s.body = rb;
      s.coll = !rb.isKinematic() ? hit.collider : null;
    }
  }

  // -- pooling -----------------------------------------------------------

  // Oldest-first recycle: the stale dart in this state is freed when a cap is
  // reached. Called at most once per step and only then.
  private oldest(state: number): number {
    let best = -1;
    let bestOrd = Infinity;
    for (let i = 0; i < this.slots.length; i++) {
      const s = this.slots[i];
      if (s.alive && s.state === state && s.order < bestOrd) {
        bestOrd = s.order;
        best = i;
      }
    }
    return best;
  }

  private killOldest(state: number) {
    const best = this.oldest(state);
    if (best >= 0) this.kill(best);
  }

  private kill(i: number) {
    this.killSlot(this.slots[i]);
  }

  private killSlot(s: Slot) {
    if (!s.alive) return;
    const list = this.list[s.type];
    const last = list.length - 1;
    const other = list[last];
    list[s.inst] = other;
    this.slots[other].inst = s.inst;
    list.pop();
    this.count[s.state]--;
    s.alive = false;
    s.body = null;
    s.coll = null;
    this.free.push(this.slots.indexOf(s));
  }
}
