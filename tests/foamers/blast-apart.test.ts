import { describe, expect, it } from "vitest";
import { VoxelVolume } from "../../src/voxel/chunk";
import { materialId } from "../../src/voxel/materials";
import { boundsOf, eachSolid, holderOf, holdOf, lumpsOf, ripSphere, type Size } from "../../src/foamers/blast-apart";

const FOAM = materialId("foam-core");
const SIZE: Size = [6, 20, 6];

function post(): VoxelVolume {
  const v = new VoxelVolume(0.05);
  for (let y = 0; y < SIZE[1]; y++) for (let z = 0; z < SIZE[2]; z++) for (let x = 0; x < SIZE[0]; x++) v.set(x, y, z, FOAM);
  return v;
}
function count(v: VoxelVolume): number {
  let n = 0;
  eachSolid(v, SIZE, () => n++);
  return n;
}

describe("the localized blast's voxel work", () => {
  it("a bite through the middle leaves two lumps, and no voxel is lost or counted twice", () => {
    const v = post(), before = count(v);
    const removed = ripSphere(v, SIZE, { x: 3, y: 10, z: 3 }, 6, 0.18, FOAM);
    const lumps = lumpsOf(v, SIZE);
    // The ragged edge may leave crumbs; the two ends are the only big ones.
    expect(lumps.filter((l) => l.length > 40)).toHaveLength(2);
    expect(lumps.reduce((n, l) => n + l.length, removed.length)).toBe(before);
  });

  it("the same bite is the same every time, and a miss takes nothing", () => {
    const bite = () => ripSphere(post(), SIZE, { x: 0, y: 10, z: 3 }, 3, 0.18, FOAM).map((r) => [r.x, r.y, r.z]);
    expect(bite()).toEqual(bite());
    expect(bite().length).toBeGreaterThan(0);
    expect(ripSphere(post(), SIZE, { x: 40, y: 10, z: 3 }, 3, 0.18, FOAM)).toHaveLength(0);
  });

  it("a joint stays with the piece that has its foam, and is lost when its foam is", () => {
    const v = post();
    const top = holdOf(v, SIZE, { x: 3, y: 20, z: 3 });
    const middle = holdOf(v, SIZE, { x: 3, y: 10, z: 3 });
    ripSphere(v, SIZE, { x: 3, y: 10, z: 3 }, 6, 0, FOAM);
    const other = new VoxelVolume(0.05);
    for (const p of lumpsOf(v, SIZE).find((l) => l[0]!.y > 10)!) { v.set(p.x, p.y, p.z, 0); other.set(p.x, p.y, p.z, p.material); }
    expect(holderOf(top, [v, other])).toBe(1);
    expect(holderOf(middle, [v, other])).toBe(-1);
    expect(boundsOf(v, SIZE)!.max[1]).toBeLessThan(10);
  });
});
