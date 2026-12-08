import * as THREE from "three";
import type { DartSystem, DartHit } from "./darts";
import dartTuning from "../../data/darts.json";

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
// The wall half of the round is in impacts.ts (the voxel bore), not here.

const RAIL = dartTuning.types.rail;

/** One Foamer, as far as the bore needs it: the root body's handle is the
 *  key the dart system puts on a hit that landed on one of its parts. */
export interface RailFoamer {
  readonly centre: THREE.Vector3;
  readonly root: { handle: number };
}

/** What the system calls on the Foamer system: the same structural subset
 *  the explosion system uses (its blast damage and its blast carve). */
export interface RailTargets {
  readonly list: readonly RailFoamer[];
  blastDamage(
    f: RailFoamer, amount: number,
    blast?: { point: THREE.Vector3; carveRadius: number; strength: number },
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

export class RailSystem {
  readonly stats = { passes: 0, foamerVoxels: 0 };
  private foamers: RailTargets | null = null;
  private pass: Pass | null = null;
  /** Voxels the bore has removed per shot id, for the per-shot cap. */
  private removed = new Map<number, number>();

  constructor(darts: DartSystem) {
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

  /** Forget the per-shot bore counts (a page between levels, or a test). */
  reset(): void {
    this.removed.clear();
    this.pass = null;
  }

  private onHit(hit: DartHit): void {
    if (hit.type !== "rail" || !this.foamers) return;
    const key = hit.foamerKey;
    if (typeof key !== "number") return;          // a wall, the floor, a chunk
    const f = this.foamers.list.find((x) => x.root.handle === key);
    if (!f) return;
    const shotId = hit.shot?.id ?? 0;
    this.stats.passes++;
    // The damage: one heavy hit per Foamer the round passes. It goes
    // through the blast path, so a pass can down, chunk or pop, and the
    // strength is the round's own damage: a rail round does not lose
    // anything with distance. The per-part dart damage table carries 0 for
    // rail, so the pass is scored once, here.
    this.foamers.blastDamage(f, RAIL.damage, {
      point: hit.point,
      carveRadius: RAIL.boreRadius,
      strength: RAIL.damage,
    });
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
    this.bore(f, this.pass.entry, this.pass.dir, -RAIL.boreRadius, this.pass.to, shotId);
  }

  private onPierceExit(entry: DartHit, leave: DartHit | null): void {
    const pass = this.pass;
    if (!pass || entry !== pass.hit || !this.foamers) return;
    this.pass = null;
    if (!leave) return;                            // the body is gone to debris
    const to = _p.copy(leave.point).sub(pass.entry).dot(pass.dir);
    if (to > pass.to) this.bore(pass.foamer, pass.entry, pass.dir, pass.to, to, pass.shotId);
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
    if (!foamers) return;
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
