// BP-10: the plan view's canvas renderer. Drives a recording stub context, so
// nothing needs a browser (docs/plan/PLAN-BLUEPRINTS.md section 5).
import { describe, expect, it } from "vitest";
import editorData from "../../data/editor.json";
import type { Floor, Level, Prim } from "../../src/level/format";
import type { PlanCam } from "../../src/editor/blueprint-camera";
import { drawPlan, footprintCorners, type DrawCtx, type PlanScene, type PlanTheme } from "../../src/editor/blueprint-render";

const BP = editorData.blueprint;
const F = editorData.floors;

type Ev = { name: string; args: unknown[]; alpha: number; fill: unknown; stroke: unknown; dash: unknown[] };

/** A CanvasRenderingContext2D-shaped recorder: save/restore are a real stack,
 *  and every call logs its arguments plus the current style state. */
function makeCtx() {
  const events: Ev[] = [];
  let dash: unknown[] = [];
  const state: Record<string, unknown> = {
    fillStyle: undefined, strokeStyle: undefined, lineWidth: 0, globalAlpha: 1, font: "", textAlign: undefined,
  };
  const stack: { s: typeof state; d: unknown[] }[] = [];
  const log = (name: string, args: unknown[]): void => {
    events.push({ name, args, alpha: state.globalAlpha as number, fill: state.fillStyle, stroke: state.strokeStyle, dash });
  };
  const ctx = {
    ...state,
    save: () => { stack.push({ s: { ...state }, d: dash }); },
    restore: () => { const p = stack.pop(); if (p) { Object.assign(state, p.s); dash = p.d; Object.assign(ctx, state); } },
    beginPath: () => log("beginPath", []),
    closePath: () => log("closePath", []),
    moveTo: (x: number, y: number) => log("moveTo", [x, y]),
    lineTo: (x: number, y: number) => log("lineTo", [x, y]),
    rect: (x: number, y: number, w: number, h: number) => log("rect", [x, y, w, h]),
    arc: (x: number, y: number, r: number) => log("arc", [x, y, r]),
    ellipse: (x: number, y: number, rx: number, ry: number) => log("ellipse", [x, y, rx, ry]),
    fill: () => log("fill", []),
    stroke: () => log("stroke", []),
    fillRect: (x: number, y: number, w: number, h: number) => log("fillRect", [x, y, w, h]),
    clearRect: (x: number, y: number, w: number, h: number) => log("clearRect", [x, y, w, h]),
    fillText: (t: string, x: number, y: number) => log("fillText", [t, x, y]),
    setLineDash: (d: unknown[]) => { dash = [...d]; log("setLineDash", [d]); },
  } as unknown as DrawCtx;
  // Keep the recorder's style props pointing at the mutable state object.
  for (const k of ["fillStyle", "strokeStyle", "lineWidth", "globalAlpha", "font", "textAlign"] as const) {
    Object.defineProperty(ctx, k, {
      get: () => (state as Record<string, unknown>)[k],
      set: (v: unknown) => { (state as Record<string, unknown>)[k] = v; },
      enumerable: true,
    });
  }
  return { ctx, events };
}

const theme: PlanTheme = {
  background: "#000", grid: "#333", gridMajor: "#555", outline: "#fff",
  selection: "#0f0", ghost: "#0ff", band: "#f0f", text: "#eee",
};

const floors: Floor[] = [
  { id: "f0", name: "a", y: 0, thickness: 0.3, wallHeight: 3 },
  { id: "f1", name: "b", y: 3.3, thickness: 0.3, wallHeight: 3 },
  { id: "f2", name: "c", y: 6.6, thickness: 0.3, wallHeight: 3 },
];

function box(id: string, pos: [number, number, number], colour: string, extra: Partial<Prim> = {}): Prim {
  return { id, shape: "box", pos, size: [4, 3, 0.3], colour, behaviour: "solid", ...extra };
}

function level(): Level {
  return {
    meta: { id: "t", name: "[Paul]", act: 0, targetSeconds: 60, accent: "#fff" },
    shell: [],
    playerStart: { pos: [0, 3.3, 0], yaw: 0 },
    exit: { pos: [0, 0, -30], size: [2, 1, 3] },
    prims: [
      box("below", [0, 1.5, 0], "#111111"),
      box("active", [0, 4.8, 2], "#222222"),
      box("far", [10000, 4.8, 10000], "#555555"),
      box("above", [0, 8.1, 4], "#333333"),
    ],
    pickups: [{ id: "med", type: "health", amount: 25, pos: [1, 3.3, 1] }],
  };
}

const cam: PlanCam = { cx: 0, cz: 0, scale: 10, w: 400, h: 400 };

function scene(over: Partial<PlanScene> = {}): PlanScene {
  return { level: level(), floors, activeId: "f1", cam, selected: new Set(), ...over };
}

describe("BP-10 footprintCorners", () => {
  it("yaw 0 is an axis-aligned box", () => {
    expect(footprintCorners([0, 0, 0], [4, 0, 2], 0)).toEqual([[-2, -1], [2, -1], [2, 1], [-2, 1]]);
  });
  it("yaw 90 turns length onto the z axis (local +x -> (cos,-sin))", () => {
    expect(footprintCorners([0, 0, 0], [4, 0, 2], 90)).toEqual([[-1, 2], [-1, -2], [1, -2], [1, 2]]);
  });
});

describe("BP-10 drawPlan overlays", () => {
  const { ctx, events } = makeCtx();
  const counts = drawPlan(ctx, scene(), theme);

  it("a prim on the floor below is filled at overlayBelowAlpha in its colour", () => {
    expect(events.some((e) => e.name === "fill" && e.fill === "#111111" && e.alpha === F.overlayBelowAlpha)).toBe(true);
  });
  it("a prim on the floor above is stroked, never filled, at overlayAboveAlpha", () => {
    expect(events.some((e) => e.name === "stroke" && e.alpha === F.overlayAboveAlpha)).toBe(true);
    expect(events.some((e) => e.name === "fill" && e.fill === "#333333")).toBe(false);
  });
  it("an active floor prim is filled in its own colour at full alpha", () => {
    expect(events.some((e) => e.name === "fill" && e.fill === "#222222" && e.alpha === 1)).toBe(true);
  });
  it("a prim far off screen is culled, so the active count drops", () => {
    expect(counts.prims).toBe(1); // only "active" survives; "far" is culled
  });
  it("globalAlpha is back to 1 after drawPlan", () => {
    expect(ctx.globalAlpha).toBe(1);
  });
});

describe("BP-10 selection, hidden, grid, labels", () => {
  it("a selected prim gets a stroke in the selection colour", () => {
    const { ctx, events } = makeCtx();
    drawPlan(ctx, scene({ selected: new Set(["active"]) }), theme);
    expect(events.some((e) => e.name === "stroke" && e.stroke === theme.selection)).toBe(true);
  });
  it("a hidden prim is stroked dashed and never filled", () => {
    const lv = level();
    lv.prims!.push(box("hid", [3, 4.8, 0], "#666666", { hidden: true }));
    const { ctx, events } = makeCtx();
    drawPlan(ctx, scene({ level: lv }), theme);
    expect(events.some((e) => e.name === "fill" && e.fill === "#666666")).toBe(false);
    expect(events.some((e) => e.name === "stroke" && e.dash.length > 0)).toBe(true);
  });
  it("zoomed out, the grid steps up to coarser lines rather than none (lead, BP-12)", () => {
    const out: PlanCam = { cx: 0, cz: 0, scale: 5, w: 400, h: 400 }; // 5*0.5 < gridMinPx, 5*2 is not
    const { ctx, events } = makeCtx();
    drawPlan(ctx, scene({ cam: out }), theme);
    const lines = events.filter((e) => e.name === "stroke" && (e.stroke === theme.grid || e.stroke === theme.gridMajor)).length;
    // 80 m across at 2 m lines: about 40 each way, not 160.
    expect(lines).toBeGreaterThan(60);
    expect(lines).toBeLessThan(100);
  });
  it("the grid draws lines when zoomed in enough", () => {
    const { ctx, events } = makeCtx();
    drawPlan(ctx, scene({ cam: { cx: 0, cz: 0, scale: 40, w: 400, h: 400 } }), theme);
    expect(events.filter((e) => e.name === "stroke" && (e.stroke === theme.grid || e.stroke === theme.gridMajor)).length).toBeGreaterThan(0);
  });
  it("labels show only once a metre is labelMinPx pixels", () => {
    const small = makeCtx();
    drawPlan(small.ctx, scene({ cam: { cx: 0, cz: 0, scale: 10, w: 400, h: 400 } }), theme);
    expect(small.events.some((e) => e.name === "fillText")).toBe(false);
    const big = makeCtx();
    drawPlan(big.ctx, scene({ cam: { cx: 0, cz: 0, scale: BP.labelMinPx, w: 400, h: 400 } }), theme);
    expect(big.events.some((e) => e.name === "fillText")).toBe(true);
  });
});

// Lead review: a door, a zone and the exit store their centre height, so a
// door 3 m tall at y 1.5 must still draw on the ground floor.
describe("BP-10 boxes on a floor", () => {
  it("draws a door, a zone and the exit on the floor they stand on", async () => {
    const { drawPlan } = await import("../../src/editor/blueprint-render");
    const { newLevel } = await import("../../src/editor/doc");
    const level = newLevel();
    level.prims = [];
    level.exit = { pos: [0, 0.5, -4], size: [2, 1, 2] };
    level.doors = [{ id: "door-1", pos: [0, 1.5, 0], size: [3, 3, 0.3], lock: "none" }];
    level.zones = [{ id: "zone-1", pos: [3, 1, 0], size: [2, 2, 2] }];
    level.playerStart = { pos: [0, 3.3, 4], yaw: 0 }; // on the floor above
    const floors = [
      { id: "g", name: "[Paul]", y: 0, thickness: 0.3, wallHeight: 3 },
      { id: "one", name: "[Paul]", y: 3.3, thickness: 0.3, wallHeight: 3 },
    ];
    const noop = () => {};
    const ctx = new Proxy({ globalAlpha: 1 } as Record<string, unknown>, {
      get: (t, k) => (k in t ? t[k as string] : noop),
      set: (t, k, v) => { t[k as string] = v; return true; },
    });
    const cam = { cx: 0, cz: 0, scale: 20, w: 400, h: 400 };
    const theme = { background: "#000", grid: "#111", gridMajor: "#222", outline: "#fff", selection: "#ff0", ghost: "#0ff", band: "#f0f", text: "#fff" };
    const ground = drawPlan(ctx as never, { level, floors, activeId: "g", cam, selected: new Set() }, theme);
    expect(ground.markers).toBe(3);
    const up = drawPlan(ctx as never, { level, floors, activeId: "one", cam, selected: new Set() }, theme);
    expect(up.markers).toBe(1);
  });
});
