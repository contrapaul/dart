// BP-02: wall polyline geometry. Pure: numbers in, plain boxes out.
// Plan: docs/plan/PLAN-BLUEPRINTS.md section 3, "Wall polyline".
import type { Vec3 } from "../level/format";
import editorData from "../../data/editor.json";

/** A point in the plan, [x, z] in metres. */
export type P2 = [number, number];

/** How a wall run is built: its base height, its height and its thickness. */
export interface WallSpec {
  y: number;
  height: number;
  thickness: number;
}

/** One generated wall piece: the plain shape a Prim is made from later. */
export interface WallBox {
  pos: Vec3;
  size: Vec3;
  rot: Vec3;
}

const MITRE_BELOW = editorData.blueprint.mitreBelowDeg;
// +0 keeps -0 out of the results (atan2(-0, 1) is -0), so tests can pin
// exact numbers.
const R = (n: number): number => Math.round(n * 1e6) / 1e6 + 0;
const DEG = 180 / Math.PI;

interface Seg {
  ax: number;
  az: number;
  dx: number; // unit direction
  dz: number;
  len: number;
  yaw: number; // degrees
}

/** Unit direction of a segment, or null when it has no length. */
function segOf(a: P2, b: P2): Seg | null {
  const dx = b[0] - a[0];
  const dz = b[1] - a[1];
  const len = Math.hypot(dx, dz);
  if (!(len > 0)) return null;
  return {
    ax: a[0],
    az: a[1],
    dx: dx / len,
    dz: dz / len,
    len,
    yaw: Math.atan2(-dz, dx) * DEG,
  };
}

/** The turn angle at a shared corner: 180 straight on, 90 for a right
 *  angle, near 0 for a hairpin. */
function cornerAngle(one: Seg, two: Seg): number {
  const dot = Math.max(-1, Math.min(1, one.dx * two.dx + one.dz * two.dz));
  return 180 - Math.acos(dot) * DEG;
}

/**
 * One box per segment, size [len, height, thickness], pos[1] = y +
 * height/2, rot [0, yawDeg, 0]. `closed`: the last point joins back to
 * the first. Where two segments meet each box is extended by thickness/2
 * so the corner is solid; a corner sharper than `mitreBelowDeg` gets a
 * square filler box instead of extensions. Filler boxes come last.
 */
export function wallBoxes(
  points: P2[],
  spec: WallSpec,
  closed = false,
  mitreBelowDeg = MITRE_BELOW,
): WallBox[] {
  const { y, height, thickness } = spec;
  // Repeated points make no segment, so drop them before anything else.
  const pts = points.filter((p, i) => i === 0 || p[0] !== points[i - 1][0] || p[1] !== points[i - 1][1]);
  if (pts.length < 2) return [];

  const segs: Seg[] = [];
  for (let i = 0; i + 1 < pts.length; i++) {
    const s = segOf(pts[i], pts[i + 1]);
    if (s) segs.push(s);
  }
  if (closed && pts.length >= 3) {
    const s = segOf(pts[pts.length - 1], pts[0]);
    if (s) segs.push(s);
  }
  if (segs.length === 0) return [];

  const half = thickness / 2;
  // ext[i] is whether segment i is extended at its start end; extEnd[i] at
  // its end. A corner joins segment i-1 and segment i at one point.
  const ext = segs.map(() => false);
  const extEnd = segs.map(() => false);
  const fillers: WallBox[] = [];
  const n = segs.length;
  const corners = closed && n >= 3 ? n : n - 1;
  for (let c = 0; c < corners; c++) {
    const one = segs[c];
    const two = segs[(c + 1) % n];
    if (cornerAngle(one, two) < mitreBelowDeg) {
      // Too sharp to extend: one square filler box on the corner point,
      // yawed between the two runs (square, so the yaw is only cosmetic).
      const corner = [one.ax + one.dx * one.len, one.az + one.dz * one.len] as P2;
      fillers.push({
        pos: [R(corner[0]), R(y + height / 2), R(corner[1])],
        size: [R(thickness), R(height), R(thickness)],
        rot: [0, R((one.yaw + two.yaw) / 2), 0],
      });
    } else {
      extEnd[c] = true;
      ext[(c + 1) % n] = true;
    }
  }

  const boxes: WallBox[] = [];
  for (let i = 0; i < n; i++) {
    const s = segs[i];
    const from = ext[i] ? half : 0;
    const to = extEnd[i] ? half : 0;
    const len = s.len + from + to;
    const mid = (s.len + to - from) / 2;
    boxes.push({
      pos: [R(s.ax + s.dx * mid), R(y + height / 2), R(s.az + s.dz * mid)],
      size: [R(len), R(height), R(thickness)],
      rot: [0, R(s.yaw), 0],
    });
  }
  return boxes.concat(fillers);
}
