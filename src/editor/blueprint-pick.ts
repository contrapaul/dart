// Hit testing in the plan view. No DOM, pure maths.
import type { Vec3 } from '../level/format';
import type { P2 } from './blueprint-camera';

export interface Footprint { id: string; pos: Vec3; size: Vec3; rot?: Vec3 }

function r(n: number): number { return Math.round(n * 1e6) / 1e6; }

export function inFootprint(f: Footprint, p: P2, pad = 0): boolean {
  const t = ((f.rot?.[1] ?? 0) * Math.PI) / 180;
  const cos = Math.cos(t), sin = Math.sin(t);
  const dx = p[0] - f.pos[0], dz = p[1] - f.pos[2];
  const lx = dx * cos - dz * sin;
  const lz = dx * sin + dz * cos;
  const hx = f.size[0] / 2 + pad, hz = f.size[2] / 2 + pad;
  return Math.abs(lx) <= hx && Math.abs(lz) <= hz;
}

export function pickAt(items: Footprint[], p: P2, pad = 0): string | null {
  let best: string | null = null;
  let bestArea = Infinity;
  for (const f of items) {
    if (!inFootprint(f, p, pad)) continue;
    const area = f.size[0] * f.size[2];
    if (area < bestArea) { bestArea = area; best = f.id; }
  }
  return best;
}

export function rectSelect(items: { id: string; pos: Vec3 }[], a: P2, b: P2): string[] {
  const minX = Math.min(a[0], b[0]), maxX = Math.max(a[0], b[0]);
  const minZ = Math.min(a[1], b[1]), maxZ = Math.max(a[1], b[1]);
  const out: string[] = [];
  for (const it of items) {
    if (it.pos[0] >= minX && it.pos[0] <= maxX && it.pos[2] >= minZ && it.pos[2] <= maxZ) out.push(it.id);
  }
  return out;
}

export function nearestPoint(points: P2[], p: P2, radius: number): number {
  let best = -1, bestD = radius;
  for (let i = 0; i < points.length; i++) {
    const dx = points[i][0] - p[0], dz = points[i][1] - p[1];
    const d = Math.hypot(dx, dz);
    if (d <= bestD) { bestD = d; best = i; }
  }
  return best;
}

export function closestOnSegment(a: P2, b: P2, p: P2): { at: P2; t: number; dist: number } {
  const abx = b[0] - a[0], abz = b[1] - a[1];
  const len2 = abx * abx + abz * abz;
  let t = len2 === 0 ? 0 : ((p[0] - a[0]) * abx + (p[1] - a[1]) * abz) / len2;
  t = Math.min(1, Math.max(0, t));
  const at: P2 = [r(a[0] + abx * t), r(a[1] + abz * t)];
  const dist = r(Math.hypot(p[0] - at[0], p[1] - at[1]));
  return { at, t: r(t), dist };
}
