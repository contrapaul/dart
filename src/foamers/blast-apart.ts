import type { VoxelVolume } from "../voxel/chunk";
import type { RemovedVoxel } from "../voxel/carve";
import { EMPTY, material } from "../voxel/materials";

// The localized blast (2026-12-17): the voxel side of blowing part of a
// Foamer off. A ragged bite comes out of each part the blast reaches; what
// the bite cut apart is found here, so the system can give each piece a body
// of its own and keep a joint only where the foam that held it is still
// there. Pure: volumes and numbers, no world and no three.js.

export type Size = readonly [number, number, number];
interface P3 { x: number; y: number; z: number }

const SIDES = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]] as const;

const at = (s: Size, x: number, y: number, z: number) => x + s[0] * (z + s[2] * y);

/** Calls fn for every solid voxel of a part. */
export function eachSolid(v: VoxelVolume, s: Size, fn: (x: number, y: number, z: number, m: number) => void): void {
  for (let y = 0; y < s[1]; y++)
    for (let z = 0; z < s[2]; z++)
      for (let x = 0; x < s[0]; x++) {
        const m = v.get(x, y, z);
        if (m !== EMPTY) fn(x, y, z, m);
      }
}

/** A steady 0 to 1 from a voxel's place, so an edge is ragged but the same
 *  every time. */
function grain(x: number, y: number, z: number): number {
  const n = Math.imul(x + 11, 374761393) ^ Math.imul(y + 5, 668265263) ^ Math.imul(z + 3, 2147483647);
  return ((Math.imul(n ^ (n >>> 13), 1274126177) >>> 8) & 0xffff) / 0xffff;
}

/** Takes a ragged ball out of the part: centre and radius in its voxels,
 *  `ragged` the share of the radius the edge wanders by. Hard materials
 *  shrink it, as they shrink every carve. The rim left shows `core`. */
export function ripSphere(
  v: VoxelVolume, s: Size, c: P3, radius: number, ragged: number, core: number,
): RemovedVoxel[] {
  const removed: RemovedVoxel[] = [];
  const R = radius * (1 + ragged);
  if (c.x < -R || c.y < -R || c.z < -R || c.x > s[0] + R || c.y > s[1] + R || c.z > s[2] + R) return removed;
  eachSolid(v, s, (x, y, z, m) => {
    const mat = material(m);
    if (!mat || mat.indestructible) return;
    const d = Math.hypot(x + 0.5 - c.x, y + 0.5 - c.y, z + 0.5 - c.z);
    const r = (radius / mat.hardness) * (1 + ragged * (grain(x, y, z) * 2 - 1));
    if (d <= r) removed.push({ x, y, z, material: m });
  });
  for (const r of removed) v.set(r.x, r.y, r.z, EMPTY);
  // Only what the bite laid bare: a wider band speckles the whole part.
  for (const r of removed) {
    for (const [dx, dy, dz] of SIDES) {
      const m = v.get(r.x + dx, r.y + dy, r.z + dz);
      if (m !== EMPTY && !material(m)?.indestructible) v.set(r.x + dx, r.y + dy, r.z + dz, core);
    }
  }
  return removed;
}

/** The connected lumps (face neighbours) left in a part, biggest first. */
export function lumpsOf(v: VoxelVolume, s: Size): RemovedVoxel[][] {
  const seen = new Uint8Array(s[0] * s[1] * s[2]);
  const lumps: RemovedVoxel[][] = [];
  eachSolid(v, s, (x0, y0, z0, m0) => {
    if (seen[at(s, x0, y0, z0)]) return;
    seen[at(s, x0, y0, z0)] = 1;
    const lump: RemovedVoxel[] = [{ x: x0, y: y0, z: z0, material: m0 }];
    for (let i = 0; i < lump.length; i++) {
      const p = lump[i]!;
      for (const [dx, dy, dz] of SIDES) {
        const x = p.x + dx, y = p.y + dy, z = p.z + dz;
        if (x < 0 || y < 0 || z < 0 || x >= s[0] || y >= s[1] || z >= s[2]) continue;
        if (seen[at(s, x, y, z)]) continue;
        const m = v.get(x, y, z);
        if (m === EMPTY) continue;
        seen[at(s, x, y, z)] = 1;
        lump.push({ x, y, z, material: m });
      }
    }
    lumps.push(lump);
  });
  return lumps.sort((a, b) => b.length - a.length);
}

/** The foam that holds a joint: the part's solid voxels nearest the joint's
 *  point (which often sits just outside the part), with about two more
 *  voxels round them. Read before the blast. */
export function holdOf(v: VoxelVolume, s: Size, p: P3): P3[] {
  let best = Infinity;
  const dist = (x: number, y: number, z: number) => Math.hypot(x + 0.5 - p.x, y + 0.5 - p.y, z + 0.5 - p.z);
  eachSolid(v, s, (x, y, z) => { best = Math.min(best, dist(x, y, z)); });
  const hold: P3[] = [];
  eachSolid(v, s, (x, y, z) => { if (dist(x, y, z) <= best + 2) hold.push({ x, y, z }); });
  return hold;
}

/** Which of the part's pieces still has the joint's foam, or -1 when less
 *  than a third of it is left in any one of them. */
export function holderOf(hold: readonly P3[], pieces: readonly VoxelVolume[]): number {
  let best = -1, most = hold.length / 3;
  pieces.forEach((v, i) => {
    let n = 0;
    for (const h of hold) if (v.get(h.x, h.y, h.z) !== EMPTY) n++;
    if (n > 0 && n >= most) { most = n; best = i; }
  });
  return best;
}

/** The inclusive-exclusive bounds of the foam left, or null when none is. */
export function boundsOf(v: VoxelVolume, s: Size): { min: [number, number, number]; max: [number, number, number] } | null {
  const min: [number, number, number] = [Infinity, Infinity, Infinity];
  const max: [number, number, number] = [-Infinity, -Infinity, -Infinity];
  eachSolid(v, s, (x, y, z) => {
    min[0] = Math.min(min[0], x); min[1] = Math.min(min[1], y); min[2] = Math.min(min[2], z);
    max[0] = Math.max(max[0], x + 1); max[1] = Math.max(max[1], y + 1); max[2] = Math.max(max[2], z + 1);
  });
  return min[0] === Infinity ? null : { min, max };
}
