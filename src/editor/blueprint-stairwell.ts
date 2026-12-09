// BP-18: stairwells. Stairs drawn under a ceiling, or under the slab of the
// floor they climb to, would run into it. This cuts the flight's footprint
// out of every flat box above the stairs, up to and including the floor
// they arrive at: each such box is replaced by up to four boxes round the
// hole. Pure: no DOM, no three.js.
import editorData from "../../data/editor.json";
import type { Prim, Vec3 } from "../level/format";

const MAX_SLAB = editorData.blueprint.stairwellMaxSlab;
const TOL = editorData.floors.tolerance;
const EPS = 1e-6;
const DEG = Math.PI / 180;
const R = (n: number): number => Math.round(n * 1e6) / 1e6 + 0;

export interface FlightBox { pos: Vec3; size: Vec3; rot?: Vec3 }

/** The flight's four plan corners in world (x, z). Local +x is world
 *  (cos t, -sin t) and local +z is (sin t, cos t) (BP-COMMON yaw). */
function corners(b: FlightBox): [number, number][] {
  const t = (b.rot?.[1] ?? 0) * DEG;
  const c = Math.cos(t), s = Math.sin(t);
  const hx = b.size[0] / 2, hz = b.size[2] / 2;
  return ([[-1, -1], [1, -1], [1, 1], [-1, 1]] as const).map(([sx, sz]) =>
    [b.pos[0] + sx * hx * c + sz * hz * s, b.pos[2] - sx * hx * s + sz * hz * c]);
}

/** A flat, upright box whose base is above the floor the stairs stand on
 *  and below the floor they reach: a ceiling or the upper floor's slab. */
function overStairs(p: Prim, fromY: number, toY: number): boolean {
  if (p.shape !== "box" || p.size[1] > MAX_SLAB + EPS) return false;
  if ((p.rot?.[0] ?? 0) !== 0 || (p.rot?.[2] ?? 0) !== 0) return false;
  const base = p.pos[1] - p.size[1] / 2;
  return base > fromY + TOL && base < toY + TOL;
}

/**
 * The slabs to take out and the pieces to put in for a stairwell over
 * `flight` (stairs from `fromY` up to `toY`). The hole is the flight's
 * footprint as a rectangle in each slab's own frame: exact when the two
 * line up, a little larger when the stairs are turned against the slab.
 * The pieces keep everything of the slab they came from but its id, its
 * position and its size.
 */
export function stairwellCuts(flight: FlightBox, prims: readonly Prim[], fromY: number, toY: number,
  nextId: (prefix: string) => string): { remove: string[]; add: Prim[] } {
  const remove: string[] = [];
  const add: Prim[] = [];
  const pts = corners(flight);
  for (const p of prims) {
    if (!overStairs(p, fromY, toY)) continue;
    const t = (p.rot?.[1] ?? 0) * DEG;
    const c = Math.cos(t), s = Math.sin(t);
    const hx = p.size[0] / 2, hz = p.size[2] / 2;
    // The footprint in the slab's local (x, z), clipped to the slab.
    const local = pts.map(([wx, wz]) => {
      const dx = wx - p.pos[0], dz = wz - p.pos[2];
      return [dx * c - dz * s, dx * s + dz * c];
    });
    const x0 = Math.max(-hx, Math.min(...local.map((q) => q[0]!)));
    const x1 = Math.min(hx, Math.max(...local.map((q) => q[0]!)));
    const z0 = Math.max(-hz, Math.min(...local.map((q) => q[1]!)));
    const z1 = Math.min(hz, Math.max(...local.map((q) => q[1]!)));
    if (x1 - x0 <= EPS || z1 - z0 <= EPS) continue;
    remove.push(p.id);
    // Up to four pieces: the full-depth strips left and right of the hole,
    // then the parts in front of and behind it.
    const parts: [number, number, number, number][] = [
      [-hx, x0, -hz, hz], [x1, hx, -hz, hz], [x0, x1, -hz, z0], [x0, x1, z1, hz],
    ];
    for (const [a0, a1, b0, b1] of parts) {
      if (a1 - a0 <= EPS || b1 - b0 <= EPS) continue;
      const mx = (a0 + a1) / 2, mz = (b0 + b1) / 2;
      const piece: Prim = structuredClone(p);
      piece.id = nextId(idStem(p.id));
      piece.pos = [R(p.pos[0] + mx * c + mz * s), p.pos[1], R(p.pos[2] - mx * s + mz * c)];
      piece.size = [R(a1 - a0), p.size[1], R(b1 - b0)];
      add.push(piece);
    }
  }
  return { remove, add };
}

/** `slab-12` gives `slab`, so the pieces keep their kind of name. */
function idStem(id: string): string {
  return id.replace(/[-_]?\d+$/, "") || "slab";
}
