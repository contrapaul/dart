import { describe, expect, it } from "vitest";
import editorData from "../../data/editor.json";
import { floorsOf, footprints, levelBounds, nextFloor } from "../../src/editor/blueprint-tab";
import { newLevel } from "../../src/editor/doc";
import { validateLevel } from "../../src/level/validate";
import type { Floor, Level } from "../../src/level/format";

const F = editorData.floors;

describe("BP-12 the blueprint tab's helpers", () => {
  it("a new level starts with the default floors, 4 m apart, and is valid", () => {
    const level = newLevel();
    expect(level.floors?.map((f) => f.y)).toEqual([0, 4, 8]);
    expect(validateLevel(level).errors).toEqual([]);
  });

  it("a level without floors works with a guess (BP-17), or the defaults with nothing to go on", () => {
    const level = { ...newLevel(), floors: undefined } as Level;
    expect(floorsOf(level).map((f) => f.y)).toEqual([0]);
    expect(floorsOf({ ...level, prims: [] }).map((f) => f.id)).toEqual(F.defaults.map((f) => f.id));
  });

  it("a new floor goes gap metres above the top one, with a free id", () => {
    const floors = F.defaults as Floor[];
    const f = nextFloor(floors);
    expect(f.y).toBe(8 + F.gap);
    expect(floors.some((x) => x.id === f.id)).toBe(false);
    expect(f.name).toBe("[Paul]");
    expect(nextFloor([]).y).toBe(0);
  });

  it("the bounds hold every prim, the start and the exit", () => {
    const { min, max } = levelBounds(newLevel());
    expect(min[0]).toBeLessThanOrEqual(-16);
    expect(max[1]).toBeGreaterThanOrEqual(16);
  });

  it("a click can pick the ground floor's slab, the start and the exit, not a floor-2 box", () => {
    const level = newLevel();
    level.prims!.push({ id: "up", shape: "box", pos: [0, 9, 0], size: [1, 2, 1], colour: "#ffffff", behaviour: "solid" });
    const ids = footprints(level, level.floors![0]!).map((f) => f.id);
    expect(ids).toContain("floor-1");
    expect(ids).toContain("@start");
    expect(ids).toContain("@exit");
    expect(ids).not.toContain("up");
  });
});
