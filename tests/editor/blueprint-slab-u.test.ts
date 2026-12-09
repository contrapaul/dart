// Lead review of BP-03: a U-shaped room keeps the gap between its arms.
import { describe, expect, it } from "vitest";
import { polygonSlab } from "../../src/editor/blueprint-slab";

describe("BP-03 slab, U-shaped room", () => {
  // Arms x 0..2 and 6..8 from z 0 to 6, joined by a base z 6..8.
  const u: [number, number][] = [[0, 0], [2, 0], [2, 6], [6, 6], [6, 0], [8, 0], [8, 8], [0, 8]];
  const { boxes } = polygonSlab(u, 0, 0.3);
  const covered = (x: number, z: number) => boxes.some((b) =>
    Math.abs(x - b.pos[0]) <= b.size[0] / 2 + 1e-9 && Math.abs(z - b.pos[2]) <= b.size[2] / 2 + 1e-9);

  it("does not fill the gap between the arms", () => {
    expect(covered(4, 3)).toBe(false);
    expect(covered(4, 5.5)).toBe(false);
  });

  it("covers both arms and the base", () => {
    for (const [x, z] of [[1, 1], [7, 1], [1, 5.9], [7, 5.9], [4, 7], [0.1, 7.9]] as const) expect(covered(x, z)).toBe(true);
  });
});
