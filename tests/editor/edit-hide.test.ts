import { describe, expect, it } from "vitest";
import { HiddenIds, drawnOut, pickSkipSet } from "../../src/editor/hide";

// R4-05 (the editor card): things hidden while editing stay hidden. The set
// is pure, so it is tested headless; the view's meshes are not.

describe("HiddenIds", () => {
  it("toggles, clears and survives a rebuild", () => {
    const hidden = new HiddenIds();
    expect(hidden.has("prim-1")).toBe(false);
    expect(hidden.toggle("prim-1")).toBe(true);
    expect(hidden.has("prim-1")).toBe(true);
    // A rebuild re-applies the set: hiding again must not be needed.
    expect(hidden.toggle("prim-2")).toBe(true);
    expect(drawnOut(hidden, "prim-1", false, false)).toBe(false);
    expect(drawnOut(hidden, "prim-2", false, false)).toBe(false);
    expect(drawnOut(hidden, "prim-3", false, false)).toBe(true);
    expect(hidden.toggle("prim-1")).toBe(false);
    expect(drawnOut(hidden, "prim-1", false, false)).toBe(true);
    hidden.clear();
    expect(drawnOut(hidden, "prim-2", false, false)).toBe(true);
  });
});

describe("drawnOut", () => {
  it("skips starting-hidden prims when hidden prims are off", () => {
    const hidden = new HiddenIds();
    expect(drawnOut(hidden, "p", true, true)).toBe(false);
    expect(drawnOut(hidden, "p", true, false)).toBe(true);
    expect(drawnOut(hidden, "p", false, true)).toBe(true);
  });

  it("hides an id even if it starts visible", () => {
    const hidden = new HiddenIds();
    hidden.add("m");
    expect(drawnOut(hidden, "m", false, false)).toBe(false);
    expect(drawnOut(hidden, "m", true, false)).toBe(false);
  });
});

describe("pickSkipSet", () => {
  it("skips locked and hidden ids, and the caller's skip set", () => {
    const hidden = new HiddenIds();
    hidden.add("hidden-1");
    hidden.add("hidden-2");
    const skip = pickSkipSet(new Set(["locked-1"]), hidden, new Set(["selected-1"]));
    expect(skip.has("locked-1")).toBe(true);
    expect(skip.has("hidden-1")).toBe(true);
    expect(skip.has("hidden-2")).toBe(true);
    expect(skip.has("selected-1")).toBe(true);
    expect(skip.has("visible-1")).toBe(false);
  });

  it("works with no caller skip set", () => {
    const hidden = new HiddenIds();
    hidden.add("h");
    const skip = pickSkipSet(new Set(), hidden);
    expect(skip.has("h")).toBe(true);
    expect(skip.size).toBe(1);
  });
});
