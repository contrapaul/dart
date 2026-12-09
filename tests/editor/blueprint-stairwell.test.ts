import { describe, expect, it } from "vitest";
import { stairwellCuts } from "../../src/editor/blueprint-stairwell";
import type { Prim, Vec3 } from "../../src/level/format";

const slab = (id: string, pos: Vec3, size: Vec3, extra: Partial<Prim> = {}): Prim =>
  ({ id, shape: "box", pos, size, colour: "#abcdef", behaviour: "solid", group: "g", ...extra });

// Stairs 2 m wide, 6 m run, from y 0 to y 4, centred on the origin, rising
// along +z (yaw 0): footprint x -1..1, z -3..3.
const flight = { pos: [0, 2, 0] as Vec3, size: [2, 4, 6] as Vec3, rot: [0, 0, 0] as Vec3 };
let n = 0;
const nextId = (p: string) => `${p}-${++n}`;

/** Plan area covered by boxes that are yaw 0. */
const area = (ps: { size: Vec3 }[]) => ps.reduce((a, p) => a + p.size[0] * p.size[2], 0);
const overlapsHole = (p: { pos: Vec3; size: Vec3 }) =>
  p.pos[0] - p.size[0] / 2 < 1 - 1e-6 && p.pos[0] + p.size[0] / 2 > -1 + 1e-6 &&
  p.pos[2] - p.size[2] / 2 < 3 - 1e-6 && p.pos[2] + p.size[2] / 2 > -3 + 1e-6;

describe("BP-18 stairwells", () => {
  it("cuts the flight's footprint out of the slab of the floor above: four pieces round the hole", () => {
    const upper = slab("up", [0, 3.85, 0], [10, 0.3, 10]);
    const { remove, add } = stairwellCuts(flight, [upper], 0, 4, nextId);
    expect(remove).toEqual(["up"]);
    expect(add).toHaveLength(4);
    expect(area(add)).toBeCloseTo(100 - 12);
    expect(add.some(overlapsHole)).toBe(false);
    for (const p of add) {
      expect(p.pos[1]).toBe(3.85);
      expect(p.size[1]).toBe(0.3);
      expect(p.colour).toBe("#abcdef");
      expect(p.group).toBe("g");
      expect(p.id).not.toBe("up");
    }
  });

  it("cuts a room's ceiling and the floor above it too (both are over the stairs)", () => {
    const ceiling = slab("ceil", [0, 3.85, 0], [10, 0.3, 10]);
    const upper = slab("up", [0, 3.85, 0], [20, 0.3, 20]);
    expect(stairwellCuts(flight, [ceiling, upper], 0, 4, nextId).remove.sort()).toEqual(["ceil", "up"]);
  });

  it("leaves the floor the stairs stand on, walls, thick boxes and things beside the flight", () => {
    const ground = slab("ground", [0, -0.15, 0], [10, 0.3, 10]);
    const wall = slab("wall", [0, 1.85, 0], [10, 3.7, 0.3]);
    const block = slab("block", [0, 3, 0], [4, 2, 4]);
    const aside = slab("aside", [8, 3.85, 0], [4, 0.3, 4]);
    const higher = slab("roof", [0, 7.85, 0], [10, 0.3, 10]);
    const { remove, add } = stairwellCuts(flight, [ground, wall, block, aside, higher], 0, 4, nextId);
    expect(remove).toEqual([]);
    expect(add).toEqual([]);
  });

  it("a hole at the slab's edge leaves three pieces; a slab inside the hole goes entirely", () => {
    const edge = slab("edge", [0, 3.85, -6], [10, 0.3, 6]); // z -9..-3: touches the hole at z -3
    expect(stairwellCuts(flight, [edge], 0, 4, nextId).remove).toEqual([]);
    const half = slab("half", [0, 3.85, -4], [10, 0.3, 6]); // z -7..-1: hole covers z -3..-1
    const cut = stairwellCuts(flight, [half], 0, 4, nextId);
    expect(cut.add).toHaveLength(3);
    expect(area(cut.add)).toBeCloseTo(60 - 4);
    const inside = slab("inside", [0, 3.85, 0], [1, 0.3, 1]);
    const gone = stairwellCuts(flight, [inside], 0, 4, nextId);
    expect(gone.remove).toEqual(["inside"]);
    expect(gone.add).toEqual([]);
  });

  it("stairs turned 90 degrees cut a hole turned with them", () => {
    const turned = { ...flight, rot: [0, 90, 0] as Vec3 }; // footprint x -3..3, z -1..1
    const upper = slab("up", [0, 3.85, 0], [10, 0.3, 10]);
    const { add } = stairwellCuts(turned, [upper], 0, 4, nextId);
    expect(area(add)).toBeCloseTo(100 - 12);
    const inHole = (p: { pos: Vec3; size: Vec3 }) =>
      p.pos[0] - p.size[0] / 2 < 3 - 1e-6 && p.pos[0] + p.size[0] / 2 > -3 + 1e-6 &&
      p.pos[2] - p.size[2] / 2 < 1 - 1e-6 && p.pos[2] + p.size[2] / 2 > -1 + 1e-6;
    expect(add.some(inHole)).toBe(false);
  });

  it("a turned slab keeps its turn, and its pieces still cover all but the hole", () => {
    const upper = slab("up", [0, 3.85, 0], [10, 0.3, 10], { rot: [0, 90, 0] });
    const { add } = stairwellCuts(flight, [upper], 0, 4, nextId);
    expect(area(add)).toBeCloseTo(100 - 12);
    for (const p of add) expect(p.rot).toEqual([0, 90, 0]);
  });
});
