import { describe, expect, it } from "vitest";
import editorData from "../../data/editor.json";
import { detectFloors } from "../../src/editor/blueprint-detect";
import { floorsOf } from "../../src/editor/blueprint-tab";
import { newLevel } from "../../src/editor/doc";
import { validateLevel } from "../../src/level/validate";
import type { Level, Prim } from "../../src/level/format";
import ring from "../../data/levels/r5-ring.json";
import tiers from "../../data/levels/r5-tiers.json";
import yard from "../../data/levels/r5-yard.json";

const F = editorData.floors;

const box = (id: string, top: number, w: number, d: number, h = 1, extra: Partial<Prim> = {}): Prim =>
  ({ id, shape: "box", pos: [0, top - h / 2, 0], size: [w, h, d], colour: "#888888", behaviour: "solid", ...extra }) as Prim;

function level(prims: Prim[], startY = 0): Level {
  const l = { ...newLevel(), prims, floors: undefined } as Level;
  l.playerStart = { ...l.playerStart, pos: [0, startY, 0] };
  return l;
}

describe("BP-17 guessing the floors of a level that has none", () => {
  it("the sample levels: Tiers skips its 3 m terrace, Yard keeps 4 m, Ring is one floor", () => {
    expect(detectFloors(tiers as unknown as Level)!.map((f) => f.y)).toEqual([0, 6]);
    expect(detectFloors(yard as unknown as Level)!.map((f) => f.y)).toEqual([0, 4]);
    expect(detectFloors(ring as unknown as Level)!.map((f) => f.y)).toEqual([0]);
  });

  it("every guess passes the level checker once saved", () => {
    for (const l of [tiers, yard, ring] as unknown as Level[]) {
      const floors = detectFloors(l)!;
      expect(validateLevel({ ...l, floors }).errors.filter((e) => e.startsWith("floor"))).toEqual([]);
      expect(floors.every((f) => f.name === "[Paul]")).toBe(true);
    }
  });

  it("wall tops, small tops and tilted boxes are not floors", () => {
    const prims = [
      box("ground", 0, 30, 30),
      box("wall", 8, 0.3, 30, 8),
      box("crate", 4, 2, 2),
      box("tilted", 4, 10, 10, 1, { rot: [20, 0, 0] }),
    ];
    expect(detectFloors(level(prims))!.map((f) => f.y)).toEqual([0]);
  });

  it("a level below the start counts too, and the start's floor is kept first", () => {
    const prims = [box("ground", 0, 30, 30), box("basement", -4, 20, 20), box("pit", -1, 20, 20), box("upper", 3.5, 10, 10)];
    expect(detectFloors(level(prims))!.map((f) => f.y)).toEqual([-4, 0, 3.5]);
  });

  it("nearby heights merge into one floor at the bigger surface", () => {
    expect(detectFloors(level([box("a", 0, 30, 30), box("b", 0.2, 10, 10)]))!.map((f) => f.y)).toEqual([0]);
  });

  it("nothing to go on: null, and the tab falls back to the defaults", () => {
    const l = level([]);
    expect(detectFloors(l)).toBeNull();
    expect(floorsOf(l).map((f) => f.id)).toEqual(F.defaults.map((f) => f.id));
    expect(floorsOf(tiers as unknown as Level).map((f) => f.y)).toEqual([0, 6]);
  });
});
