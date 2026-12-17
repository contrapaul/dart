import * as THREE from "three";
import type { DartSystem, DartHit } from "./darts";
import dartTuning from "../../data/darts.json";
import { carveSphere, type RemovedVoxel } from "../voxel/carve";
import { EMPTY, material } from "../voxel/materials";
import type { VoxelVolume } from "../voxel/chunk";

// R5-09: B09 the railgun's own work. The `rail` round flies straight (its
// dart type's gravityScale 0) and pierces (data/darts.json's pierce 6), so
// the dart system already carries it through the Foamers. What this system
// adds at each pass is the card's two effects: the heavy damage, and a hole
// bored along the line it came through, not only a sphere at the point it
// was met.
//
// The carve is the blast's own: the Foamer system's blastCarve, called at
// points along the line instead of once at a point (the card: "reuse it
// with a line instead of a point"). The per-shot cap (boreMaxVoxels) is this
// file's; the debris ring cap is the debris system's, as everywhere else.
// Every number is in data/darts.json's rail entry, none here.
//
// The wall half of the round is `boreWall` below: it hooks the same hit
// chain (the page hands it the level's voxel volumes and the debris
// system), so impacts.ts needed no change.

const RAIL = dartTuning.types.rail;

/** One Foamer, as far as the bore needs it: the root body's handle is the
 *  key the dart system puts on a hit that landed on one of its parts. */
export interface RailFoamer {
  readonly centre: THREE.Vector3;
  readonly root: { handle: number };
}

/** One voxel volume, as far as the wall bore needs it (the same shape
 *  DartImpacts' VoxelTarget has, kept structural so rail.ts does not import
 *  impacts.ts). */
export interface RailVoxelTarget {
  volume: VoxelVolume;
  owns(collider: { handle: number }): boolean;
  worldToVoxel(v: THREE.Vector3): THREE.Vector3;
  voxelToWorld(v: THREE.Vector3): THREE.Vector3;
  /** Multiplies the carve radius, as VoxelTarget's does. */
  carveScale?: number;
}

/** What one wall bore did. */
export interface WallBore {
  /** The voxels it removed, for the caller to throw as debris. */
  removed: RemovedVoxel[];
  /** True when the round is spent: the shot's solid depth or voxel budget
   *  is used up, or it met voxel it cannot cut. False when the wall was
   *  thin enough to come out the far side of. */
  stopped: boolean;
  /** How far along the line the tunnel reaches, metres from `point`. The
   *  caller carries a round that is not spent to just past it. */
  reached: number;
}

/** What the system calls on the debris system for the wall bore (the same
 *  call a dart carve makes, so the chunks and the ring cap are unchanged). */
export interface RailDebris {
  spawn(
    removed: RemovedVoxel[], centre: THREE.Vector3, voxelSize: number,
    toWorld: (v: THREE.Vector3) => THREE.Vector3, speedShare?: number,
  ): void;
}

/** What the system calls on the Foamer system: the same structural subset
 *  the explosion system uses (its blast damage and its blast carve). */
export interface RailTargets {
  readonly list: readonly RailFoamer[];
  blastDamage(
    f: RailFoamer, amount: number,
    blast?: { point: THREE.Vector3; carveRadius: number; strength: number; dir?: THREE.Vector3 },
  ): void;
  blastCarve(f: RailFoamer, point: THREE.Vector3, radiusMetres: number): number;
}

/** One pass in progress: the round met a Foamer, and onPierceExit may still
 *  tell us where its line leaves the body. */
interface Pass {
  foamer: RailFoamer;
  entry: THREE.Vector3;
  dir: THREE.Vector3;
  shotId: number;
  /** How far along the line the bore has reached, metres from the entry
   *  (the near side is opened behind the entry, at -boreRadius). */
  to: number;
  /** The entry hit, kept so the exit call is matched to the right pass. */
  hit: DartHit;
}

const _p = new THREE.Vector3();
const _carried = new THREE.Vector3();
// The solid steps of one wall march, reused (a bore allocates nothing per hit).
const _steps: number[] = [];

export class RailSystem {
  readonly stats = { passes: 0, foamerVoxels: 0, wallVoxels: 0 };
  /** Called after a wall bore that removed voxels, with the target and the
   *  removed ones, exactly like DartImpacts.onCarve (the pages drop the
   *  islands cut loose by the bore there). */
  onCarve: (target: RailVoxelTarget, removed: RemovedVoxel[]) => void = () => {};
  private foamers: RailTargets | null = null;
  private targets: RailVoxelTarget[] = [];
  private debris: RailDebris | null = null;
  private pass: Pass | null = null;
  /** Voxels the bore has removed per shot id, for the per-shot cap. */
  private removed = new Map<number, number>();
  /** Metres of solid voxel each shot has bored through, for boreDepth. */
  private depths = new Map<number, number>();

  constructor(private darts: DartSystem) {
    const previous = darts.onHit;
    darts.onHit = (hit) => {
      previous(hit);
      this.onHit(hit);
    };
    const exit = darts.onPierceExit;
    darts.onPierceExit = (entry, leave) => {
      exit(entry, leave);
      this.onPierceExit(entry, leave);
    };
  }

  /** The Foamer system, set by the page once it exists (the dart system and
   *  this one are built first). Null: the round still flies, it just does
   *  nothing to a Foamer. */
  setFoamers(foamers: RailTargets | null): void {
    this.foamers = foamers;
  }

  /** The voxel volumes the round can bore (the page's DartImpacts targets,
   *  the level's own volume first), and the debris system for its chunks.
   *  Both are already built when the page makes this system. */
  setVoxelTargets(targets: RailVoxelTarget[], debris: RailDebris | null): void {
    this.targets = targets;
    this.debris = debris;
  }

  /** Forget the per-shot bore counts (a page between levels, or a test). */
  reset(): void {
    this.removed.clear();
    this.depths.clear();
    this.pass = null;
  }

  /** Bore the round's tunnel through one voxel wall, from `point` along
   *  `dir`, on this shot (id). The march steps one voxel at a time and
   *  counts only what it can cut, so the shot's total is the metres of
   *  solid voxel it has bored through (boreDepth), not the metres of air.
   *  The carve is the level's own carveSphere, set down every boreRadius
   *  along the line, so the spheres overlap into a tunnel.
   *
   *  Returns stopped true when the round is spent (the shot's depth or its
   *  voxel budget is gone, or it met voxel it cannot cut: an indestructible
   *  material stops it as any dart stops), and false when the wall gave out
   *  first and the round comes out the far side.
   *
   *  `wallPath` calls this from the hit chain; nothing here moves the dart,
   *  it only says the round is spent or carried through the hole. */
  boreWall(
    target: RailVoxelTarget, point: THREE.Vector3, dir: THREE.Vector3, shotId: number,
  ): WallBore {
    const removed: RemovedVoxel[] = [];
    const size = target.volume.voxelSize;
    const radius = RAIL.boreRadius * (target.carveScale ?? 1);
    const used = this.removed.get(shotId) ?? 0;
    let budget = RAIL.boreMaxVoxels - used;
    // What this shot has already bored through, in metres of solid voxel.
    let depth = this.depths.get(shotId) ?? 0;
    if (budget <= 0 || depth >= RAIL.boreDepth) return { removed, stopped: true, reached: 0 };
    let stopped = false;
    let reached = 0;
    // 1. Walk the line and note where it is solid, one voxel step at a time,
    // before anything is carved: carving as it went would have the round
    // walking through the hole it just opened and counting no depth. Air
    // costs the shot nothing, so a thin wall is bored and the round comes
    // out the far side; an indestructible voxel stops it as any dart stops.
    const steps = _steps;
    let n = 0;
    let lastSolid = -Infinity;
    for (let d = 0; d <= RAIL.boreDepth + radius * 2; d += size) {
      _p.copy(dir).multiplyScalar(d + size * 0.5).add(point);
      target.worldToVoxel(_p);
      const m = target.volume.get(Math.floor(_p.x), Math.floor(_p.y), Math.floor(_p.z));
      if (m === EMPTY) {
        // Past the far side of the wall: nothing left to cut.
        if (n > 0 && d - lastSolid > radius * 2) break;
        continue;
      }
      const mat = material(m);
      if (!mat || mat.indestructible) { stopped = true; break; }
      depth += size;
      lastSolid = d;
      reached = d + size;
      steps[n] = d;                      // module scratch: grows once
      n++;
      if (depth >= RAIL.boreDepth) { stopped = true; break; }
    }
    this.depths.set(shotId, depth);
    // 2. Set the blast's sphere down along what it found, every boreRadius,
    // so the spheres overlap into a tunnel. The shot's voxel budget is a
    // hard cap: at 400 a bore is a tunnel, not a demolished wall.
    let sinceCarve = 0;
    for (let k = 0; k < n; k++) {
      sinceCarve += size;
      if (sinceCarve < radius && k < n - 1) continue;
      sinceCarve = 0;
      _p.copy(dir).multiplyScalar(steps[k] + size * 0.5).add(point);
      target.worldToVoxel(_p);
      const gone = carveSphere(target.volume, _p.x, _p.y, _p.z, radius / size);
      if (gone.length === 0) continue;
      for (const v of gone) removed.push(v);
      budget -= gone.length;
      this.stats.wallVoxels += gone.length;
      if (budget <= 0) break;
    }
    this.removed.set(shotId, used + removed.length);
    return { removed, stopped, reached };
  }

  /** The dart system's hit chain. A rail round that met a Foamer's part is
   *  the card's pass: the heavy damage and the hole along the line. One
   *  that met a voxel volume is the wall: the bore. */
  private onHit(hit: DartHit): void {
    if (hit.type !== "rail") return;
    const key = hit.foamerKey;
    if (typeof key !== "number") {
      // Not a Foamer's part: the wall bore takes the hit when it met a voxel
      // volume (the level, a crate). Anything else (the floor, a shell box)
      // is left to the dart's ordinary bounce.
      const target = this.targets.find((t) => t.owns(hit.collider));
      if (target) this.wallPath(hit, target);
      return;
    }
    if (!this.foamers) return;
    const f = this.foamers.list.find((x) => x.root.handle === key);
    if (!f) return;
    const shotId = hit.shot?.id ?? 0;
    this.stats.passes++;
    // The damage: one heavy hit per Foamer the round passes. It goes
    // through the blast path, so a pass can down, chunk or pop, and the
    // strength is the round's own damage: a rail round does not lose
    // anything with distance. The per-part dart damage table carries 0 for
    // rail, so the pass is scored once, here.
    // The hole: the near side and one radius past the entry. The exit call
    // carries it on out through the body.
    this.pass = {
      foamer: f,
      entry: hit.point.clone(),
      dir: hit.direction.clone(),
      shotId,
      to: RAIL.boreRadius,
      hit,
    };
    // Lead fix: the hole first, the damage after. A kill can pop the Foamer,
    // which removes its bodies at once; a carve after that touched removed
    // Rapier bodies and the engine panicked (RuntimeError: unreachable).
    this.bore(f, this.pass.entry, this.pass.dir, -RAIL.boreRadius, this.pass.to, shotId);
    this.foamers.blastDamage(f, RAIL.damage, {
      point: hit.point,
      carveRadius: RAIL.boreRadius,
      strength: RAIL.damage,
      dir: hit.direction,
    });
  }

  private onPierceExit(entry: DartHit, leave: DartHit | null): void {
    const pass = this.pass;
    if (!pass || entry !== pass.hit || !this.foamers) return;
    this.pass = null;
    if (!leave) return;                            // the body is gone to debris
    const to = _p.copy(leave.point).sub(pass.entry).dot(pass.dir);
    if (to > pass.to) this.bore(pass.foamer, pass.entry, pass.dir, pass.to, to, pass.shotId);
  }

  /** One wall hit: bore along the round's line, throw the foam out of the
   *  hole and spend the round when the shot's depth or budget is gone. */
  private wallPath(hit: DartHit, target: RailVoxelTarget): void {
    const shotId = hit.shot?.id ?? 0;
    const bore = this.boreWall(target, hit.point, hit.direction, shotId);
    hit.spent = bore.stopped;
    // A wall thinner than the round's depth: it carries on from the far end
    // of the tunnel instead of bouncing off the face it met.
    if (!bore.stopped && bore.reached > 0) {
      hit.carried = _carried.copy(hit.direction)
        .multiplyScalar(bore.reached + target.volume.voxelSize)
        .add(hit.point);
    }
    if (bore.removed.length === 0) return;
    const size = target.volume.voxelSize;
    this.debris?.spawn(bore.removed, hit.point, size, (v) => target.voxelToWorld(v));
    this.darts.releaseInSphere(hit.point, RAIL.boreRadius + size);
    this.onCarve(target, bore.removed);
  }

  /** Carve the line from `from` to `to` (metres along `dir` from `entry`)
   *  through one Foamer's parts: the blast's sphere carve set down every
   *  boreRadius along the line, so the spheres overlap and the tunnel is
   *  continuous. Stops at the shot's cap. */
  private bore(
    f: RailFoamer, entry: THREE.Vector3, dir: THREE.Vector3,
    from: number, to: number, shotId: number,
  ): void {
    const foamers = this.foamers;
    // A Foamer popped by the pass's damage has left the list and its bodies
    // are gone: the exit half of its bore must not touch them.
    if (!foamers || !foamers.list.includes(f)) return;
    let used = this.removed.get(shotId) ?? 0;
    for (let d = from; d <= to; d += RAIL.boreRadius) {
      _p.copy(dir).multiplyScalar(d).add(entry);
      const gone = foamers.blastCarve(f, _p, RAIL.boreRadius);
      if (gone === 0) continue;
      used += gone;
      this.stats.foamerVoxels += gone;
      if (this.removed.size > 64) {
        // The oldest shots are done with: keep the map small.
        const oldest = shotId - 64;
        for (const k of this.removed.keys()) if (k < oldest) this.removed.delete(k);
      }
      if (used >= RAIL.boreMaxVoxels) break;
    }
    this.removed.set(shotId, used);
  }
}
