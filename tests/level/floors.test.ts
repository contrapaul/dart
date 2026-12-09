// BP-01: a level's floors (docs/plan/PLAN-BLUEPRINTS.md section 2). Editor
// only: the game ignores them, the validator checks them.
import { describe, expect, it } from "vitest";
import editorData from "../../data/editor.json";
import type { Floor, Level, Prim } from "../../src/level/format";
import { validateLevel } from "../../src/level/validate";

const ground: Prim = { id: "ground", shape: "box", pos: [0, -0.5, 0], size: [32, 1, 32], colour: "#6f6788", behaviour: "solid" };
const roof: Prim = { ...ground, id: "roof", pos: [0, 6, 0] };

function level(floors?: Floor[]): Level {
  return {
    meta: { id: "t", name: "[Paul]", act: 0, targetSeconds: 60, accent: "#ffffff" },
    shell: [],
    prims: [ground, roof],
    playerStart: { pos: [0, 0, 10], yaw: 0 },
    exit: { pos: [0, 0.5, -10], size: [2, 1, 2] },
    ...(floors ? { floors } : {}),
  };
}
const floor = (id: string, y: number, extra: Partial<Floor> = {}): Floor =>
  ({ id, name: "[Paul]", y, thickness: 0.3, wallHeight: 3, ...extra });
const errs = (floors?: Floor[]) => validateLevel(level(floors)).errors;

describe("BP-01 floors", () => {
  it("a level with no floors list still loads", () => {
    expect(errs()).toEqual([]);
  });

  it("accepts the default floors from data/editor.json", () => {
    expect(errs(editorData.floors.defaults as Floor[])).toEqual([]);
  });

  it("needs at least one floor and at most limits.floors", () => {
    expect(errs([])).toContain("floors: a level needs 1 to 32 floors");
    const many = Array.from({ length: editorData.limits.floors + 1 }, (_, i) => floor(`f${i}`, i * 2));
    expect(errs(many)).toContain("floors: a level needs 1 to 32 floors");
  });

  it("refuses an id used twice", () => {
    expect(errs([floor("a", 0), floor("a", 3)])).toContain("floor a: id a is used twice");
  });

  it("checks y, thickness and wall height", () => {
    const half = editorData.limits.levelSize / 2;
    const e = errs([
      floor("high", half + 1),
      floor("thin", 0, { thickness: 0.01 }),
      floor("thick", 5, { thickness: 2.5 }),
      floor("low", 10, { wallHeight: 0.5 }),
      floor("tall", 20, { wallHeight: 21 }),
    ].sort((a, b) => a.y - b.y));
    expect(e).toContain(`floor high: y must be within ${half} m of 0`);
    expect(e).toContain("floor thin: thickness must be 0.05 to 2 m");
    expect(e).toContain("floor thick: thickness must be 0.05 to 2 m");
    expect(e).toContain("floor low: wallHeight must be 1 to 20 m");
    expect(e).toContain("floor tall: wallHeight must be 1 to 20 m");
  });

  it("needs a name", () => {
    expect(errs([floor("a", 0, { name: "" })])).toContain("floor a: name is missing");
  });

  it("needs floors sorted by y and at least 3.3 m apart (Paul, 2026-12-09)", () => {
    expect(errs([floor("a", 4), floor("b", 0)])).toContain("floor b: floors must be sorted by y, low to high");
    expect(errs([floor("a", 0), floor("b", 3)])).toContain("floor b: only 3 m above floor a, floors must be at least 3.3 m apart");
    expect(errs([floor("a", 0), floor("b", 3.3), floor("c", 6.6)])).toEqual([]);
  });

  it("keeps the blueprint numbers in data/editor.json", () => {
    const b = editorData.blueprint;
    for (const key of ["mitreBelowDeg", "slabRow", "maxSlabBoxes", "doorHeight", "sillHeight", "windowHeight", "stepHeight", "hitRadiusPx"] as const) {
      expect(b[key]).toBeGreaterThan(0);
    }
    const f = editorData.floors;
    for (const key of ["thickness", "wallHeight", "gap", "tolerance", "minGap", "overlayBelowMetres", "overlayAboveMetres", "overlayBelowAlpha", "overlayAboveAlpha"] as const) {
      expect(f[key]).toBeGreaterThan(0);
    }
  });
});
