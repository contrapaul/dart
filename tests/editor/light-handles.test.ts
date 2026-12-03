import { describe, expect, it } from "vitest";
import { markerMode } from "../../src/editor/marker-mode";
import { lightDragPatch } from "../../src/editor/light-drag";
import type { LevelLight } from "../../src/level/format";

// Paul, 2026-12-03: a light is not an upright thing and has no size, so it
// used to only get the move handle. A spot turns (all three rings), and
// both kinds scale (the mean of the axes drives range).

const light = (extra: Partial<LevelLight> = {}): LevelLight => ({
  id: "light1", kind: "spot", pos: [1, 2, 3], colour: "#fff6e8", intensity: 8, range: 8, ...extra,
});

describe("the handles a single light gets", () => {
  it("a spot light turns and scales; a point light scales but does not turn", () => {
    expect(markerMode("lights", false, "rotate", true)).toBe("rotate");
    expect(markerMode("lights", false, "rotate", false)).toBe("translate");
    expect(markerMode("lights", false, "scale")).toBe("scale");
    expect(markerMode("lights", false, "translate")).toBe("translate");
  });
});

describe("a light's drag patch", () => {
  it("moves pos, snapped to the grid", () => {
    expect(lightDragPatch(light(), [0.4, 0, 0], [0, 0, 0], [1, 1, 1], 0.5, 15, 1, 60))
      .toEqual({ pos: [1.5, 2, 3] });
  });

  it("snaps a turn about Y and keeps the other axes", () => {
    expect(lightDragPatch(light({ rot: [10, 350, 20] }), [0, 0, 0], [0, 30, 0], [1, 1, 1], 0, 15, 1, 60))
      .toEqual({ rot: [10, 15, 20] });
  });

  it("writes the rings' own final turn from rotTo", () => {
    expect(lightDragPatch(light(), [0, 0, 0], [180, 0, 180], [1, 1, 1], 0, 15, 1, 60, [-180, 0, 180]))
      .toEqual({ rot: [180, 0, 180] });
  });

  it("scales range by the mean of the three axes, inside the limits", () => {
    expect(lightDragPatch(light(), [0, 0, 0], [0, 0, 0], [2, 1, 1], 0, 15, 1, 60)!.range).toBe(10.667);
    expect(lightDragPatch(light({ range: 59 }), [0, 0, 0], [0, 0, 0], [3, 3, 3], 0, 15, 1, 60)!.range).toBe(60);
    expect(lightDragPatch(light({ range: 1.2 }), [0, 0, 0], [0, 0, 0], [0.1, 0.1, 0.1], 0, 15, 1, 60)!.range).toBe(1);
  });

  it("writes only what changed, and nothing is null", () => {
    expect(lightDragPatch(light({ rot: [10, 350, 20], range: 4 }), [0.01, 0, 0], [0, 0, 0], [1, 1, 1], 0, 15, 1, 60))
      .toEqual({ pos: [1.01, 2, 3] });
    expect(lightDragPatch(light(), [0, 0, 0], [0, 0, 0], [1, 1, 1], 0, 15, 1, 60)).toBeNull();
  });
});
