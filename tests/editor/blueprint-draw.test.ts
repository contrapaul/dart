import { describe, expect, it } from "vitest";
import { LevelDoc, newLevel } from "../../src/editor/doc";
import { drawingTools } from "../../src/editor/blueprint-draw";
import type { PlanTool, TabHost, ToolEnv } from "../../src/editor/blueprint-tab";
import type { P2 } from "../../src/editor/blueprint-camera";
import { validateLevel } from "../../src/level/validate";

const ev = (shift = false) => ({ shiftKey: shift }) as PointerEvent;
const key = (code: string) => ({ code, preventDefault() {} }) as KeyboardEvent;

function setup() {
  const doc = new LevelDoc(newLevel());
  const said: string[] = [];
  const selected = new Set<string>();
  const host: TabHost = {
    doc, selected,
    pick: (id) => { selected.clear(); selected.add(id); },
    selectMany: (ids) => { selected.clear(); for (const id of ids) selected.add(id); },
    colour: () => "#ff7a1a", angleStep: () => 15, snapOn: () => true,
    say: (t) => { said.push(t); }, roomFor: () => true,
  };
  let floorIndex = 0;
  const env: ToolEnv = {
    host,
    floor: () => doc.level.floors![floorIndex]!,
    floors: () => doc.level.floors!,
    snap: (p) => [Math.round(p[0] * 2) / 2 + 0, Math.round(p[1] * 2) / 2 + 0],
    pxPerMetre: () => 20,
    redraw: () => {},
  };
  const tools = drawingTools(env);
  const tool = (id: string) => tools.find((t) => t.id === id)!;
  return { doc, said, selected, tool, setFloor: (i: number) => { floorIndex = i; } };
}

function drag(t: PlanTool, a: P2, b: P2) {
  t.down(a, ev());
  t.move(b, ev());
  t.up!(b, ev());
}

const prims = (doc: LevelDoc) => doc.level.prims!.length;

describe("BP-13 the drawing tools through the document", () => {
  it("a dragged room is 1 slab, 4 walls and a ceiling, one undo step, and the level stays valid", () => {
    const { doc, tool, selected } = setup();
    const before = prims(doc);
    drag(tool("room"), [0, 0], [4, 3]);
    expect(prims(doc) - before).toBe(6);
    expect(selected.size).toBe(6);
    expect(validateLevel(doc.level).errors).toEqual([]);
    doc.undo();
    expect(prims(doc)).toBe(before);
  });

  it("a wall: click points, Enter ends it; no slab, no ceiling", () => {
    const { doc, tool } = setup();
    const t = tool("wall");
    const before = prims(doc);
    t.down([0, 0], ev());
    t.down([6, 0], ev());
    t.down([6, 4], ev());
    expect(t.ghost().length).toBe(2);
    t.keyDown!(key("Enter"));
    expect(prims(doc) - before).toBe(2);
    expect(doc.level.prims!.slice(before).every((p) => p.id.startsWith("wall"))).toBe(true);
  });

  it("a shaped room closes on a click near its first point", () => {
    const { doc, tool } = setup();
    const t = tool("polygon");
    const before = prims(doc);
    for (const p of [[0, 0], [6, 0], [6, 2], [3, 2], [3, 5], [0, 5]] as P2[]) t.down(p, ev());
    t.down([0.1, 0.1], ev()); // within closeRadiusPx at 20 px a metre
    expect(prims(doc) - before).toBeGreaterThan(6 + 1);
    expect(validateLevel(doc.level).errors).toEqual([]);
  });

  it("a door click on a wall replaces it with its pieces and a door, one undo step", () => {
    const { doc, tool } = setup();
    const w = tool("wall");
    w.down([0, 0], ev());
    w.down([6, 0], ev());
    w.keyDown!(key("Enter"));
    const wall = doc.level.prims![doc.level.prims!.length - 1]!;
    tool("door").down([3, 0], ev());
    expect(doc.prim(wall.id)).toBeUndefined();
    expect(doc.level.doors?.length).toBe(1);
    doc.undo();
    expect(doc.prim(wall.id)).toBeTruthy();
    expect(doc.level.doors?.length ?? 0).toBe(0);
  });

  it("stairs dragged on the ground floor reach the floor above, in walkable steps", () => {
    const { doc, tool } = setup();
    drag(tool("stairs"), [0, 0], [0, -7]);
    const s = doc.level.prims!.find((p) => p.shape === "stairs")!;
    expect(s.pos[1] + s.size[1] / 2).toBeCloseTo(doc.level.floors![1]!.y);
    expect(s.size[1] / s.steps!).toBeLessThanOrEqual(0.25);
    expect(validateLevel(doc.level).warnings.filter((x) => x.includes("steps are"))).toEqual([]);
  });

  it("stairs in a room with a ceiling cut a stairwell in it, and one undo takes both back (BP-18)", () => {
    const { doc, tool } = setup();
    drag(tool("room"), [-5, -5], [5, 5]);
    const ceiling = doc.level.prims!.find((p) => p.id.startsWith("ceiling"))!;
    const before = structuredClone(doc.level.prims);
    drag(tool("stairs"), [0, 4], [0, -3]); // 7 m run inside the room
    expect(doc.prim(ceiling.id)).toBeUndefined();
    const pieces = doc.level.prims!.filter((p) => p.id.startsWith("ceiling"));
    expect(pieces).toHaveLength(4);
    expect(pieces.every((p) => p.colour === ceiling.colour)).toBe(true);
    // Nothing of the ceiling is over the middle of the stairs.
    const over = (p: { pos: number[]; size: number[] }, x: number, z: number) =>
      Math.abs(p.pos[0]! - x) < p.size[0]! / 2 && Math.abs(p.pos[2]! - z) < p.size[2]! / 2;
    expect(pieces.some((p) => over(p, 0, 0.5))).toBe(false);
    expect(validateLevel(doc.level).errors).toEqual([]);
    doc.undo();
    expect(doc.level.prims).toEqual(before);
  });

  it("stairs too short for the treads say how long they must be", () => {
    const { doc, tool, said } = setup();
    const before = prims(doc);
    drag(tool("stairs"), [0, 0], [0, -2]);
    expect(prims(doc)).toBe(before);
    expect(said.at(-1)).toMatch(/run of at least 6 m/);
  });

  it("ghosts use throwaway ids, so drawing does not use up the level's numbers", () => {
    const { doc, tool } = setup();
    const t = tool("pillar");
    for (let i = 0; i < 50; i++) t.move([i, 0], ev());
    expect(t.ghost()[0]).toBeTruthy();
    t.down([1, 1], ev());
    expect(doc.level.prims!.some((p) => p.id === "pillar-1")).toBe(true);
  });
});
