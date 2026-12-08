// R5-10: the fatal headshot burst. A head part that would come off is
// carved instead: about `fraction` of its voxels fly out as foam chunks
// and the rest stays attached. Kept pure so a test can try the choices
// without a world.

export interface HeadBurstSpec {
  fraction: number;
  chunkSpeed: number;
  bodyImpulse: number;
  maxChunks: number;
}

export interface BurstVoxelLike {
  x: number;
  y: number;
  z: number;
  material: number;
}

export interface VoxelReader {
  get(x: number, y: number, z: number): number;
}

/** Which solid voxels go in a head burst. Centre and radius are in voxel
 *  units; `dir` is the shot direction in voxel-local space (unit vector,
 *  the way the voxels move as the Foamer turns) or null when there is no
 *  shot to bias towards. Far side voxels are chosen first (biased away
 *  from the shot). Pure: does not touch the volume. */
export function chooseBurstVoxels(
  volume: VoxelReader,
  size: readonly [number, number, number],
  cx: number, cy: number, cz: number,
  dir: { x: number; y: number; z: number } | null,
  fraction: number,
): BurstVoxelLike[] {
  const scored: { x: number; y: number; z: number; material: number; score: number }[] = [];
  for (let y = 0; y < size[1]; y++)
    for (let z = 0; z < size[2]; z++)
      for (let x = 0; x < size[0]; x++) {
        const m = volume.get(x, y, z);
        if (m === 0) continue;
        const dx = x + 0.5 - cx, dy = y + 0.5 - cy, dz = z + 0.5 - cz;
        const d = Math.sqrt(dx * dx + dy * dy + dz * dz);
        // Far side of the centre (along the shot) scores lower: it is
        // chosen first.
        const bias = dir ? (dx * dir.x + dy * dir.y + dz * dir.z) : 0;
        scored.push({ x, y, z, material: m, score: d - 0.6 * bias });
      }
  scored.sort((a, b) => a.score - b.score);
  const count = Math.min(scored.length, Math.ceil(scored.length * fraction));
  return scored.slice(0, count).map(({ x, y, z, material }) => ({ x, y, z, material }));
}
