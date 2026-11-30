import { describe, expect, it } from "vitest";
import { MIN_MODEL_SCALE, modelDragPatch } from "../../src/editor/model-drag";
import { markerMode } from "../../src/editor/marker-mode";
import type { PlacedModel } from "../../src/level/format";

// Paul, 2026-11-30: imported models need rotation and scale by their
// handles, not only in the inspector's boxes. A single Foamer's Rotate
// handle had the same gap.

const model = (extra: Partial<PlacedModel> = {}): PlacedModel => ({
  id: "m1", asset: "a1", pos: [1, 0, 2], behaviour: "decor", ...extra,
});

describe("the handles a single marker gets", () => {
  it("a model turns and scales; it used to only move", () => {
    expect(markerMode("models", false, "rotate")).toBe("rotate");
    expect(markerMode("models", false, "scale")).toBe("scale");
  });
  it("a Foamer and the start turn but do not scale", () => {
    expect(markerMode("foamers", false, "rotate")).toBe("rotate");
    expect(markerMode("start", false, "rotate")).toBe("rotate");
    expect(markerMode("foamers", false, "scale")).toBe("translate");
  });
  it("a pickup only moves; a sized thing takes any mode", () => {
    expect(markerMode("pickups", false, "rotate")).toBe("translate");
    expect(markerMode("zones", true, "scale")).toBe("scale");
  });
});

describe("a model's drag patch", () => {
  it("adds a turn to rot about every axis, snapped and kept in 0 to 360", () => {
    expect(modelDragPatch(model(), [0, 0, 0], [0, 50, 0], [1, 1, 1], 0, 15)).toEqual({ rot: [0, 45, 0] });
    expect(modelDragPatch(model({ rot: [10, 350, 0] }), [0, 0, 0], [5, 20, 0], [1, 1, 1], 0, 0))
      .toEqual({ rot: [15, 10, 0] });
  });

  it("multiplies scale per axis by the handles' ratio, never below the floor", () => {
    expect(modelDragPatch(model(), [0, 0, 0], [0, 0, 0], [2, 1, 0.5], 0, 0)).toEqual({ scale: [2, 1, 0.5] });
    expect(modelDragPatch(model({ scale: [3, 3, 3] }), [0, 0, 0], [0, 0, 0], [0.5, 0.5, 0.5], 0, 0))
      .toEqual({ scale: [1.5, 1.5, 1.5] });
    expect(modelDragPatch(model(), [0, 0, 0], [0, 0, 0], [0.0001, 1, 1], 0, 0)!.scale![0]).toBe(MIN_MODEL_SCALE);
  });

  it("writes only what changed: a move is a pos alone, and nothing is null", () => {
    expect(modelDragPatch(model({ rot: [0, 30, 0], scale: [2, 2, 2] }), [0.4, 0, 0], [0, 0, 0], [1, 1, 1], 0.5, 15))
      .toEqual({ pos: [1.5, 0, 2] });
    expect(modelDragPatch(model(), [0, 0, 0], [0, 0, 0], [1, 1, 1], 0.5, 15)).toBeNull();
  });
});

describe("a model's drag patch from the rings", () => {
  it("writes the rings' own final turn, not the per-axis change", () => {
    // A half turn about Y reads as X 180, Y 0, Z 180 from the rings: it is
    // written as given, kept within 0 to 360.
    expect(modelDragPatch(model(), [0, 0, 0], [180, 0, 180], [1, 1, 1], 0, 15, [-180, 0, 180]))
      .toEqual({ rot: [180, 0, 180] });
    expect(modelDragPatch(model(), [0, 0, 0], [0, 40, 0], [1, 1, 1], 0, 15, [0, 40, 0]))
      .toEqual({ rot: [0, 40, 0] });
  });
});

describe("a model turned by [ and ]", () => {
  it("snaps only the axis it turned, keeping the others as they were", () => {
    expect(modelDragPatch(model({ rot: [326.31, 25.659, 16.102] }), [0, 0, 0], [0, 15, 0], [1, 1, 1], 0, 15))
      .toEqual({ rot: [326.31, 45, 16.102] });
  });
});
