// BP-11: copy things to another floor, and project a whole floor's walls up.
import { describe, expect, it } from "vitest";
import { LevelDoc, newLevel } from "../../src/editor/doc";
import type { Floor, Prim } from "../../src/level/format";
import { copyToFloor, projectFloor } from "../../src/editor/blueprint-project";

const f = (id: string, y: number): Floor => ({ id, name: "[Paul]", y, thickness: 0.3, wallHeight: 3 });
const ground = f("g", 0), one = f("one", 3.3);
const box = (id: string, base: number, height: number, group?: string): Prim => ({
  id, shape: "box", pos: [2, base + height / 2, 1], size: [4, height, 0.2], rot: [0, 90, 0],
  colour: "#6f6788", behaviour: "solid", ...(group ? { group } : {}),
});

function doc() {
  const level = newLevel();
  level.prims = [
    box("slab-g", -0.3, 0.3),          // the ground floor's slab, top at 0
    box("wall-a", 0, 3, "room-1"),
    box("wall-b", 0, 3, "room-1"),
    box("pillar", 0, 3),
    box("slab-1", 3.0, 0.3),           // floor one's slab
  ];
  level.pickups = [{ id: "drop", type: "blaster", blaster: "B02", pos: [1, 0, 1] }];
  level.triggers = [];
  return new LevelDoc(level);
}

describe("BP-11 copy to floor", () => {
  it("copies the selection by exactly the floor gap, with fresh ids and groups", () => {
    const d = doc();
    const made = copyToFloor(d, ["wall-a", "wall-b", "drop"], ground, one);
    expect(made).toHaveLength(3);
    const copies = made.map((id) => d.entry(id)!);
    expect(new Set(made).size).toBe(3);
    for (const id of made) expect(["wall-a", "wall-b", "drop"]).not.toContain(id);
    // 1.5 + 3.3 = 4.8 exactly: not snapped to the 0.5 m grid.
    expect(copies[0]!.pos![1]).toBeCloseTo(4.8, 9);
    expect(copies[0]!.pos![0]).toBe(2);
    expect(copies[2]!.pos![1]).toBeCloseTo(3.3, 9);
    // The two walls stay together in a new group, not the old one.
    expect(copies[0]!.group).toBeDefined();
    expect(copies[0]!.group).toBe(copies[1]!.group);
    expect(copies[0]!.group).not.toBe("room-1");
    expect((copies[0] as Prim).rot).toEqual([0, 90, 0]);
  });

  it("is one undo step", () => {
    const d = doc();
    const before = d.level.prims!.length + d.level.pickups!.length;
    copyToFloor(d, ["wall-a", "wall-b", "drop"], ground, one);
    d.undo();
    expect(d.level.prims!.length + d.level.pickups!.length).toBe(before);
  });

  it("never copies a trigger, and copies nothing to the same floor", () => {
    const d = doc();
    d.add("triggers", { id: "t1", when: { kind: "start" }, do: [] } as never);
    expect(copyToFloor(d, ["t1"], ground, one)).toEqual([]);
    expect(copyToFloor(d, ["wall-a"], ground, ground)).toEqual([]);
  });
});

describe("BP-11 project a floor", () => {
  it("copies every prim on the floor, slab included, up by the gap", () => {
    const d = doc();
    const made = projectFloor(d, ground, f("two", 6.6), false);
    const ids = made.map((id) => d.prim(id)!);
    expect(ids).toHaveLength(4); // slab-g, wall-a, wall-b, pillar; not floor one's slab
    expect(ids.map((p) => +p.pos[1].toFixed(6)).sort()).toEqual([6.45, 8.1, 8.1, 8.1]);
  });

  it("walls only leaves the slab behind", () => {
    const d = doc();
    const made = projectFloor(d, ground, one, true);
    expect(made).toHaveLength(3);
    expect(made.map((id) => d.prim(id)!.size[1])).toEqual([3, 3, 3]);
  });

  it("leaves markers behind and takes one undo step", () => {
    const d = doc();
    const pickups = d.level.pickups!.length, prims = d.level.prims!.length;
    projectFloor(d, ground, one, true);
    expect(d.level.pickups!.length).toBe(pickups);
    d.undo();
    expect(d.level.prims!.length).toBe(prims);
  });
});
