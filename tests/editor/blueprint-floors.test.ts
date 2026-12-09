// BP-06: which things belong to which floor, and the faded overlays.
import { describe, expect, it } from "vitest";
import type { Floor, Prim } from "../../src/level/format";
import {
  floorAt, floorDelta, floorLayers, markersFor, primOnFloor, primSpansFloor, primsFor, stepFloor,
} from "../../src/editor/blueprint-floors";

const f = (id: string, y: number): Floor => ({ id, name: "[Paul]", y, thickness: 0.3, wallHeight: 3 });
const floors = [f("g", 0), f("one", 3.3), f("two", 6.6), f("roof", 12)];
const box = (id: string, base: number, height: number): Prim =>
  ({ id, shape: "box", pos: [0, base + height / 2, 0], size: [4, height, 0.2], colour: "#6f6788", behaviour: "solid" });

describe("BP-06 floors model", () => {
  const wall = box("wall", 0, 3);
  const slab1 = box("slab1", 3.0, 0.3); // floor one's slab, top at 3.3
  const hall = box("hall", 0, 7);       // a two storey hall
  const stair: Prim = { ...box("stair", 0, 3.3), shape: "stairs", steps: 17 };

  it("a wall stands on its floor and not on the one above", () => {
    expect(primOnFloor(wall, floors[0]!)).toBe(true);
    expect(primSpansFloor(wall, floors[1]!)).toBe(false);
  });

  it("a floor's own slab belongs to it", () => {
    expect(primOnFloor(slab1, floors[1]!)).toBe(true);
    expect(primSpansFloor(slab1, floors[0]!)).toBe(false);
  });

  it("a two storey prim and a stair show on every floor they pass", () => {
    expect(primsFor([wall, slab1, hall, stair], floors[0]!).map((p) => p.id)).toEqual(["wall", "hall", "stair"]);
    expect(primsFor([wall, slab1, hall, stair], floors[1]!).map((p) => p.id)).toEqual(["slab1", "hall", "stair"]);
    expect(primsFor([wall, slab1, hall, stair], floors[2]!).map((p) => p.id)).toEqual(["hall"]);
  });

  it("a marker belongs to the floor its feet are on, within tolerance", () => {
    const spawn = { id: "s", pos: [0, 0.1, 0] as [number, number, number] };
    const drop = { id: "d", pos: [0, 3.3, 0] as [number, number, number] };
    expect(markersFor([spawn, drop], floors[0]!).map((m) => m.id)).toEqual(["s"]);
    expect(markersFor([spawn, drop], floors[1]!).map((m) => m.id)).toEqual(["d"]);
    expect(floorAt(floors, 3.4)?.id).toBe("one");
    expect(floorAt(floors, 1.5)).toBeNull();
  });

  it("overlays: floors within reach below and above, with their alphas", () => {
    const cfg = { tolerance: 0.25, overlayBelowMetres: 4, overlayAboveMetres: 4, overlayBelowAlpha: 0.25, overlayAboveAlpha: 0.15 };
    const l = floorLayers(floors, "one", cfg);
    expect(l.active?.id).toBe("one");
    expect(l.below).toEqual([{ floor: floors[0], alpha: 0.25 }]);
    expect(l.above).toEqual([{ floor: floors[2], alpha: 0.15 }]);
    const top = floorLayers(floors, "two", cfg);
    expect(top.below.map((b) => b.floor.id)).toEqual(["one"]);
    expect(top.above).toEqual([]); // the roof is 5.4 m up, past 4 m
    expect(floorLayers(floors, "nope", cfg).active).toBeNull();
  });

  it("PageUp and PageDown step through the floors and stop at the ends", () => {
    expect(stepFloor(floors, "g", 1)).toBe("one");
    expect(stepFloor(floors, "g", -1)).toBe("g");
    expect(stepFloor(floors, "roof", 1)).toBe("roof");
    expect(stepFloor(floors, "nope", 1)).toBe("g");
  });

  it("the height between two floors", () => {
    expect(floorDelta(floors, "g", "two")).toBeCloseTo(6.6);
    expect(floorDelta(floors, "two", "one")).toBeCloseTo(-3.3);
  });
});
