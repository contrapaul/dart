import { describe, expect, it } from "vitest";
import { wallBoxes, type P2, type WallBox, type WallSpec } from "../../src/editor/blueprint-geometry";

// BP-02: a polyline becomes one box per segment, extended by half the
// thickness into each shared corner, with a square filler box at a corner
// too sharp to extend.

const SPEC: WallSpec = { y: 0, height: 3, thickness: 0.3 };
const D2R = Math.PI / 180;

/** Whether a plan point lies inside a box's footprint (inclusive). */
function inside(b: WallBox, x: number, z: number, pad = 1e-6): boolean {
  const yaw = b.rot[1] * D2R;
  const lx = (x - b.pos[0]) * Math.cos(yaw) + (z - b.pos[2]) * Math.sin(yaw);
  const lz = -(x - b.pos[0]) * Math.sin(yaw) + (z - b.pos[2]) * Math.cos(yaw);
  return Math.abs(lx) <= b.size[0] / 2 + pad && Math.abs(lz) <= b.size[2] / 2 + pad;
}

describe("wallBoxes, an open run", () => {
  it("an L gives 2 boxes, extended at the shared corner only", () => {
    const boxes = wallBoxes([[0, 0], [5, 0], [5, 5]], SPEC);
    expect(boxes).toHaveLength(2);
    const [a, b] = boxes;
    // First run: along +x, starts at 0, reaches 0.15 past the corner.
    expect(a.size[0]).toBeCloseTo(5.15, 6);
    expect(a.pos[0]).toBeCloseTo(5.15 / 2, 6);
    expect(a.pos[2]).toBeCloseTo(0, 6);
    expect(a.rot).toEqual([0, 0, 0]);
    // Second run: along +z, starts 0.15 before the corner.
    expect(b.size[0]).toBeCloseTo(5.15, 6);
    expect(b.pos[0]).toBeCloseTo(5, 6);
    expect(b.pos[2]).toBeCloseTo(2.425, 6); // 0.15 before the corner, half of 5.15
    expect(b.rot[1]).toBeCloseTo(-90, 6);
  });

  it("puts the centre at y + height / 2 and the size's height through", () => {
    for (const box of wallBoxes([[0, 0], [4, 0], [4, 4]], { y: 3.3, height: 2.5, thickness: 0.4 })) {
      expect(box.pos[1]).toBeCloseTo(3.3 + 1.25, 6);
      expect(box.size[1]).toBeCloseTo(2.5, 6);
      expect(box.size[2]).toBeCloseTo(0.4, 6);
    }
  });

  it("overlaps the two boxes at a 90 degree corner so there is no gap", () => {
    const boxes = wallBoxes([[0, 0], [5, 0], [5, 5]], SPEC);
    // The outer corner of the join, and the inner one, lie in both boxes.
    for (const [x, z] of [[5.15, -0.15], [4.85, 0.15]] as P2[]) {
      expect(inside(boxes[0], x, z)).toBe(true);
      expect(inside(boxes[1], x, z)).toBe(true);
    }
    // Short of the join on the outside there is nothing, so the fill is
    // local to the corner rather than a box stretched down the whole run.
    expect(inside(boxes[1], 3, -0.15)).toBe(false);
  });

  it("a 20 degree hairpin gives 2 boxes plus 1 filler and no extension", () => {
    // Out along +x, back at 20 degrees off the return: turn of 160 degrees.
    const t = 20 * D2R;
    const boxes = wallBoxes([[0, 0], [6, 0], [6 - 6 * Math.cos(t), 6 * Math.sin(t)]], SPEC, false, 30);
    expect(boxes).toHaveLength(3);
    const [a, b, filler] = boxes;
    expect(a.size[0]).toBeCloseTo(6, 6); // no extension at the sharp corner
    expect(b.size[0]).toBeCloseTo(6, 6);
    expect(filler.size[0]).toBeCloseTo(0.3, 6);
    expect(filler.size[2]).toBeCloseTo(0.3, 6);
    expect(filler.pos[0]).toBeCloseTo(6, 6);
    expect(filler.pos[2]).toBeCloseTo(0, 6);
    expect(filler.pos[1]).toBeCloseTo(1.5, 6);
  });

  it("skips zero-length segments from repeated points", () => {
    const once = wallBoxes([[0, 0], [4, 0], [4, 4]], SPEC);
    const twice = wallBoxes([[0, 0], [0, 0], [4, 0], [4, 0], [4, 4], [4, 4]], SPEC);
    expect(twice).toEqual(once);
    expect(wallBoxes([[1, 1], [1, 1]], SPEC)).toEqual([]);
    expect(wallBoxes([[1, 1]], SPEC)).toEqual([]);
    expect(wallBoxes([], SPEC)).toEqual([]);
  });

  it("yaw 0 runs along +x and yaw 90 runs along -z", () => {
    expect(wallBoxes([[0, 0], [3, 0]], SPEC)[0].rot[1]).toBe(0);
    expect(wallBoxes([[0, 0], [0, -3]], SPEC)[0].rot[1]).toBe(90);
  });
});

describe("wallBoxes, a closed run", () => {
  it("a square gives 4 boxes with every corner extended", () => {
    const boxes = wallBoxes([[0, 0], [4, 0], [4, 4], [0, 4]], SPEC, true);
    expect(boxes).toHaveLength(4);
    for (const b of boxes) expect(b.size[0]).toBeCloseTo(4.3, 6);
    expect(boxes[0].pos[0]).toBeCloseTo(2, 6);
    expect(boxes[0].pos[2]).toBeCloseTo(0, 6);
    // Every corner of the square sits inside two boxes.
    const corners: P2[] = [[4.15, -0.15], [4.15, 4.15], [-0.15, 4.15], [-0.15, -0.15]];
    for (const [x, z] of corners) {
      const covered = boxes.filter((b) => inside(b, x, z));
      expect(covered.length).toBeGreaterThanOrEqual(2);
    }
  });

  it("tolerates a ring whose last point repeats the first", () => {
    const open = wallBoxes([[0, 0], [4, 0], [4, 4], [0, 4]], SPEC, true);
    const ring = wallBoxes([[0, 0], [4, 0], [4, 4], [0, 4], [0, 0]], SPEC, true);
    expect(ring).toEqual(open);
  });
});
