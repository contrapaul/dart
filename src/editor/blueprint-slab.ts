// BP-03: floor slab geometry. Pure: a plan polygon in, axis-aligned boxes
// out. Plan: docs/plan/PLAN-BLUEPRINTS.md section 3, "Room rectangle" and
// "Room polygon".
import type { Vec3 } from "../level/format";
import type { P2 } from "./blueprint-geometry";
import editorData from "../../data/editor.json";

// The plan's point type lives in blueprint-geometry; re-exported so a
// caller of this module need not know which one declares it.
export type { P2 } from "./blueprint-geometry";

/** One slab piece, axis aligned: it never carries a rotation. */
export interface SlabBox {
  pos: Vec3;
  size: Vec3;
}

const ROW = editorData.blueprint.slabRow;
const MAX_BOXES = editorData.blueprint.maxSlabBoxes;
const R = (n: number): number => Math.round(n * 1e6) / 1e6 + 0;
const EPS = 1e-6;

interface Run {
  x0: number;
  x1: number;
  z0: number;
  z1: number;
}

interface Rect {
  x0: number;
  x1: number;
  z0: number;
  z1: number;
}

/** A slab whose TOP face is at y. `a` and `b` are opposite corners in any
 *  order. */
export function rectSlab(a: P2, b: P2, y: number, thickness: number): SlabBox {
  const x0 = Math.min(a[0], b[0]);
  const x1 = Math.max(a[0], b[0]);
  const z0 = Math.min(a[1], b[1]);
  const z1 = Math.max(a[1], b[1]);
  return {
    pos: [R((x0 + x1) / 2), R(y - thickness / 2), R((z0 + z1) / 2)],
    size: [R(x1 - x0), R(thickness), R(z1 - z0)],
  };
}

/** Signed area x2 of a ring; its sign tells the winding, 0 means no area. */
function area2(points: P2[]): number {
  let sum = 0;
  for (let i = 0; i < points.length; i++) {
    const a = points[i];
    const b = points[(i + 1) % points.length];
    sum += a[0] * b[1] - b[0] * a[1];
  }
  return sum;
}

/** x crossings of a ring at height z, half-open in z so a vertex on a band
 *  edge is counted once. */
function crossingsAt(points: P2[], z: number): number[] {
  const xs: number[] = [];
  for (let i = 0; i < points.length; i++) {
    const a = points[i];
    const b = points[(i + 1) % points.length];
    const lo = Math.min(a[1], b[1]);
    const hi = Math.max(a[1], b[1]);
    if (z < lo || z >= hi || hi === lo) continue;
    const t = (z - a[1]) / (b[1] - a[1]);
    xs.push(a[0] + t * (b[0] - a[0]));
  }
  return xs.sort((p, q) => p - q);
}

/** The x spans strictly inside the ring at height z. */
function spansAt(points: P2[], z: number): Run[] {
  const xs = crossingsAt(points, z);
  const out: Run[] = [];
  for (let i = 0; i + 1 < xs.length; i += 2) out.push({ x0: xs[i], x1: xs[i + 1], z0: z, z1: z });
  return out;
}

/** The x extent that covers a whole band: the union of the spans at the
 *  band's bottom, centre, top and at any vertex inside it (an edge's x is
 *  linear in z, so its extremes are at those heights). Spans that touch are
 *  merged, so a notch never leaves a hole; a small overhang is allowed. */
function bandRuns(points: P2[], z0: number, z1: number): Run[] {
  // The top is sampled just inside the band: at z1 itself the half-open
  // crossings already belong to the band above (lead review, a U-shaped
  // room's gap was filled).
  const heights = [z0, (z0 + z1) / 2, z1 - EPS];
  for (const p of points) if (p[1] > z0 && p[1] < z1) heights.push(p[1]);
  // Merge in x order, so a span is only joined to one it overlaps.
  const spans = heights.flatMap((z) => spansAt(points, z)).sort((a, b) => a.x0 - b.x0);
  const union: Run[] = [];
  for (const s of spans) {
    const last = union[union.length - 1];
    if (last && s.x0 <= last.x1 + EPS) last.x1 = Math.max(last.x1, s.x1);
    else union.push({ x0: s.x0, x1: s.x1, z0, z1 });
  }
  return union;
}

/**
 * The floor of a simple polygon (convex or concave, either winding) as
 * boxes: a scanline in `row` metre bands along z, one box per interior x
 * run, and a box merged with the one in the band below when its x extent is
 * the same. `over` is true when more than `maxBoxes` were needed, in which
 * case the boxes are cut off at the cap.
 */
export function polygonSlab(
  points: P2[],
  y: number,
  thickness: number,
  row = ROW,
  maxBoxes = MAX_BOXES,
): { boxes: SlabBox[]; over: boolean } {
  const ring = points.filter((p, i) => i === 0 || p[0] !== points[i - 1][0] || p[1] !== points[i - 1][1]);
  if (ring.length > 2 && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1]) {
    ring.pop();
  }
  if (ring.length < 3 || row <= 0 || Math.abs(area2(ring)) < 1e-9) return { boxes: [], over: false };

  let zMin = Infinity;
  let zMax = -Infinity;
  for (const p of ring) {
    zMin = Math.min(zMin, p[1]);
    zMax = Math.max(zMax, p[1]);
  }

  // Band edges are shared numbers, so two neighbouring bands agree exactly.
  const edges: number[] = [];
  for (let z = zMin; z < zMax - EPS; z += row) edges.push(Math.min(z + row, zMax));
  const rects: Rect[] = [];
  let below: Run[] = [];
  let over = false;
  for (let i = 0; i < edges.length; i++) {
    const z0 = i === 0 ? zMin : edges[i - 1];
    const z1 = edges[i];
    const runs = bandRuns(ring, z0, z1);
    const here: Run[] = [];
    for (const run of runs) {
      // Same x extent as the box in the band below, so grow that box.
      const match = below.find(
        (b) => b.z1 === z0 && Math.abs(b.x0 - run.x0) <= EPS && Math.abs(b.x1 - run.x1) <= EPS,
      );
      if (match) {
        match.z1 = z1;
        here.push(match);
      } else {
        const box = { x0: run.x0, x1: run.x1, z0, z1 };
        rects.push(box);
        here.push(box);
      }
    }
    below = here;
    // Boxes are only ever added, so once the cap is passed it stays passed.
    if (rects.length > maxBoxes) {
      over = true;
      break;
    }
  }

  const boxes = rects.slice(0, maxBoxes).map((r) => ({
    pos: [R((r.x0 + r.x1) / 2), R(y - thickness / 2), R((r.z0 + r.z1) / 2)] as Vec3,
    size: [R(r.x1 - r.x0), R(thickness), R(r.z1 - r.z0)] as Vec3,
  }));
  return { boxes, over };
}
