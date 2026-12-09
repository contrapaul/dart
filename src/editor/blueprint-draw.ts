// BP-13 (docs/plan/PLAN-BLUEPRINTS.md section 3): the blueprint's drawing
// tools. Each collects clicks in the tab and hands them to a pure builder
// in blueprint-tools.ts; what comes back is written as one undo step.
// Shift while clicking: no grid or angle snap.
import editorData from "../../data/editor.json";
import type { Prim, Vec3 } from "../level/format";
import type { P2 } from "./blueprint-camera";
import { primsFor, stepFloor } from "./blueprint-floors";
import { pickAt } from "./blueprint-pick";
import type { PlanScene } from "./blueprint-render";
import type { PlanTool, ToolEnv } from "./blueprint-tab";
import {
  buildFlight, buildPillar, buildRoom, buildWall, cutOpening, rectPoints, snapAngle,
  type BuildCtx, type Built,
} from "./blueprint-tools";
import { stairwellCuts } from "./blueprint-stairwell";

const BP = editorData.blueprint;
type Ghost = NonNullable<PlanScene["ghost"]>;

/** A BuildCtx. A ghost (drawn every frame) takes throwaway ids so the
 *  level's id numbers are not used up; a real build takes the doc's. */
function buildCtx(env: ToolEnv, ghost: boolean): BuildCtx {
  const doc = env.host.doc;
  let n = 0;
  return {
    floor: env.floor(),
    colour: env.host.colour(),
    group: ghost ? "ghost" : doc.nextGroup(),
    nextId: (prefix) => (ghost ? `ghost-${prefix}-${++n}` : doc.nextId(prefix)),
  };
}

/** The shapes a build would add, drawn dashed while the tool is in use. */
function ghostOf(built: Built | null): Ghost {
  if (!built || "error" in built) return [];
  return built.entries.map(({ entry }) => {
    const e = entry as unknown as { pos: Vec3; size: Vec3; rot?: Vec3; rotY?: number };
    return { pos: e.pos, size: e.size, rot: e.rot ?? [0, e.rotY ?? 0, 0] };
  }).filter((g) => g.pos && g.size);
}

/** Writes a build as one undo step; says what went wrong if it cannot. */
function commit(env: ToolEnv, built: Built, text: string, remove: string[] = []): boolean {
  const { host } = env;
  if ("error" in built) {
    host.say(built.error);
    return false;
  }
  const prims = built.entries.filter((e) => e.kind === "prims").length - remove.length;
  if (prims > 0 && !host.roomFor(prims)) return false;
  if (remove.length) host.doc.replace(remove, built.entries, text);
  else host.doc.addMixed(built.entries, text);
  host.selectMany(built.entries.map((e) => e.entry.id), false);
  host.say(`${text}: ${built.entries.length} added.${built.warnings.length ? ` ${built.warnings.join(" ")}` : ""} Ctrl+Z takes it back.`);
  return true;
}

/** A clicked point: grid snapped, and turned to the angle snap from the
 *  point before it. Shift turns both off. */
function place(env: ToolEnv, p: P2, prev: P2 | undefined, free: boolean): P2 {
  if (free) return p;
  const q = env.snap(p);
  const step = env.host.angleStep();
  if (!prev || !step) return q;
  const turned = snapAngle(prev, q, step);
  // Keep a turned point on the grid when it lands on an axis.
  return env.snap(turned);
}

function tick(label: string, checked: boolean, change: (on: boolean) => void): HTMLElement {
  const box = document.createElement("input");
  box.type = "checkbox";
  box.checked = checked;
  box.addEventListener("change", () => change(box.checked));
  const l = document.createElement("label");
  l.className = "bp-tick";
  l.append(box, ` ${label}`);
  return l;
}

function choice<T extends string | number>(label: string, values: readonly T[], value: T, text: (v: T) => string,
  change: (v: T) => void): HTMLElement {
  const sel = document.createElement("select");
  for (const v of values) {
    const o = document.createElement("option");
    o.value = String(v);
    o.textContent = text(v);
    sel.append(o);
  }
  sel.value = String(value);
  sel.addEventListener("change", () => change(values.find((v) => String(v) === sel.value)!));
  const l = document.createElement("label");
  l.className = "bp-tick";
  l.append(`${label} `, sel);
  return l;
}

function panel(...children: HTMLElement[]): HTMLElement {
  const d = document.createElement("div");
  d.className = "bp-tool-options";
  d.append(...children);
  return d;
}

/** Wall (W) and polygon room (P): click points, Enter or a double click
 *  finishes, Backspace takes the last point off, Esc cancels. */
function polyline(env: ToolEnv, mode: "wall" | "room"): PlanTool {
  let points: P2[] = [];
  let cursor: P2 | null = null;
  let breakable = false;
  let ceiling = BP.ceilingByDefault;
  const build = (pts: P2[], g: boolean): Built | null => {
    if (mode === "wall") return pts.length >= 2 ? buildWall(pts, false, buildCtx(env, g), { breakable }) : null;
    if (pts.length >= 3) return buildRoom(pts, buildCtx(env, g), { ceiling });
    return pts.length === 2 && g ? buildWall(pts, false, buildCtx(env, g)) : null;
  };
  const finish = () => {
    const built = build(points, false);
    if (built && commit(env, built, mode === "wall" ? "draw a wall" : "draw a room")) points = [];
    else if (!built) env.host.say(mode === "wall" ? "A wall needs two points." : "A room needs three points.");
    cursor = null;
  };
  return {
    id: mode === "wall" ? "wall" : "polygon",
    label: mode === "wall" ? "Wall" : "Room (shape)",
    key: mode === "wall" ? "KeyW" : "KeyP",
    hint: mode === "wall"
      ? "Wall: click points, Enter or double click ends it. No floor or ceiling, so it works in the open (trenches, yards)."
      : "Room of any shape: click its corners, click the first one again or press Enter to close it.",
    down(p, e) {
      const q = place(env, p, points[points.length - 1], e.shiftKey);
      const first = points[0];
      // A click near the first point closes a room.
      if (mode === "room" && first && points.length >= 3) {
        const px = Math.hypot(q[0] - first[0], q[1] - first[1]) * env.pxPerMetre();
        if (px <= BP.closeRadiusPx) return finish();
      }
      const last = points[points.length - 1];
      if (!last || last[0] !== q[0] || last[1] !== q[1]) points.push(q);
    },
    move(p, e) { cursor = place(env, p, points[points.length - 1], e.shiftKey); },
    dblclick() { if (points.length) finish(); },
    keyDown(e) {
      if (e.code === "Enter" || e.code === "NumpadEnter") {
        finish();
        return true;
      }
      if (e.code === "Backspace" && points.length) {
        points.pop();
        e.preventDefault();
        return true;
      }
      return false;
    },
    ghost() {
      const pts = cursor ? [...points, cursor] : points;
      return ghostOf(build(pts, true));
    },
    cancel() { points = []; cursor = null; },
    options() {
      return mode === "wall"
        ? panel(tick("breakable", breakable, (on) => { breakable = on; }))
        : panel(tick("ceiling", ceiling, (on) => { ceiling = on; }));
    },
  };
}

/** Room (R): drag a rectangle. */
function rectRoom(env: ToolEnv): PlanTool {
  let a: P2 | null = null;
  let b: P2 | null = null;
  let ceiling = BP.ceilingByDefault;
  const build = (g: boolean) => (a && b && a[0] !== b[0] && a[1] !== b[1] ? buildRoom(rectPoints(a, b), buildCtx(env, g), { ceiling }) : null);
  return {
    id: "room", label: "Room", key: "KeyR",
    hint: "Room: drag a rectangle. It gets a floor, four walls and, with the tick on, a ceiling.",
    down(p, e) { a = e.shiftKey ? p : env.snap(p); b = a; },
    move(p, e) { if (a) b = e.shiftKey ? p : env.snap(p); },
    up() {
      const built = build(false);
      if (built) commit(env, built, "draw a room");
      a = b = null;
    },
    ghost() { return ghostOf(build(true)); },
    cancel() { a = b = null; },
    options() { return panel(tick("ceiling", ceiling, (on) => { ceiling = on; })); },
  };
}

/** Opening (O), Door (D): click on a wall. */
function opening(env: ToolEnv, kind: "door" | "opening"): PlanTool {
  let width = BP.openingWidths[kind === "door" ? 0 : 1] ?? 1;
  let sort: "opening" | "window" = "opening";
  let hover: { wall: Prim; at: P2 } | null = null;
  const wallAt = (p: P2): Prim | null => {
    const prims = primsFor(env.host.doc.level.prims ?? [], env.floor()).filter((x) => x.shape === "box");
    const id = pickAt(prims.map((x) => ({ id: x.id, pos: x.pos, size: x.size, rot: x.rot })), p, BP.hitRadiusPx / env.pxPerMetre());
    return prims.find((x) => x.id === id) ?? null;
  };
  const build = (g: boolean) => (hover ? cutOpening(hover.wall, hover.at, width, kind === "door" ? "door" : sort, buildCtx(env, g)) : null);
  return {
    id: kind, label: kind === "door" ? "Door" : "Opening", key: kind === "door" ? "KeyD" : "KeyO",
    hint: kind === "door"
      ? "Door: click a wall to cut a doorway with a door in it."
      : "Opening: click a wall to cut a gap (or a window) in it.",
    down(p, e) {
      const wall = wallAt(p);
      if (!wall) return env.host.say("Click on a wall.");
      hover = { wall, at: e.shiftKey ? p : env.snap(p) };
      const built = build(false);
      if (built) commit(env, built, kind === "door" ? "add a door" : `add ${sort === "window" ? "a window" : "an opening"}`, "error" in built ? [] : [wall.id]);
      hover = null;
    },
    move(p, e) {
      const wall = wallAt(p);
      hover = wall ? { wall, at: e.shiftKey ? p : env.snap(p) } : null;
    },
    ghost() { return ghostOf(build(true)); },
    cancel() { hover = null; },
    options() {
      const parts = [choice("width", BP.openingWidths, width, (v) => `${v} m`, (v) => { width = v; })];
      if (kind === "opening") parts.push(choice("kind", ["opening", "window"] as const, sort, (v) => v, (v) => { sort = v; }));
      return panel(...parts);
    },
  };
}

/** Stairs (S): drag from the bottom step the way it climbs, to the floor
 *  above. Stairs by default (Paul, 2026-12-09); a ramp is one choice away. */
function flight(env: ToolEnv): PlanTool {
  let a: P2 | null = null;
  let b: P2 | null = null;
  let shape: "stairs" | "ramp" = "stairs";
  let width = BP.flightWidth;
  let well = true;
  const upFloor = () => {
    const floors = env.floors();
    const up = floors.find((f) => f.id === stepFloor(floors, env.floor().id, 1));
    return up && up.id !== env.floor().id ? up : null;
  };
  const build = (g: boolean) => {
    if (!a || !b || (a[0] === b[0] && a[1] === b[1])) return null;
    const up = upFloor();
    if (!up) return { error: "Add a floor above to build stairs to." } as Built;
    return buildFlight(a, b, width, shape, env.floor(), up, buildCtx(env, g), env.host.angleStep());
  };
  // BP-18: the flight with its stairwell cut out of the slabs above it, as
  // one undo step.
  const place = () => {
    const built = build(false);
    const up = upFloor();
    if (!built || "error" in built || !well || !up) return built && commit(env, built, `add ${shape}`);
    const doc = env.host.doc;
    const flight = built.entries[0]!.entry as unknown as Prim;
    const cut = stairwellCuts(flight, doc.level.prims ?? [], env.floor().y, up.y, (p) => doc.nextId(p));
    const entries = [...built.entries, ...cut.add.map((entry) => ({ kind: "prims" as const, entry }))];
    const warnings = cut.remove.length ? [...built.warnings, `Cut a stairwell in ${cut.remove.length} slab${cut.remove.length === 1 ? "" : "s"}.`] : built.warnings;
    return commit(env, { entries, warnings }, `add ${shape}`, cut.remove);
  };
  return {
    id: "stairs", label: "Stairs", key: "KeyS",
    hint: "Stairs: drag from the bottom step the way they climb. They reach the floor above, and a stairwell is cut in the ceiling and floor over them.",
    down(p, e) { a = e.shiftKey ? p : env.snap(p); b = a; },
    move(p, e) { if (a) b = e.shiftKey ? p : env.snap(p); },
    up() {
      place();
      a = b = null;
    },
    ghost() { return ghostOf(build(true)); },
    cancel() { a = b = null; },
    options() {
      return panel(
        choice("shape", ["stairs", "ramp"] as const, shape, (v) => v, (v) => { shape = v; }),
        choice("width", [1, 1.5, 2, 3, 4], width, (v) => `${v} m`, (v) => { width = v; }),
        tick("cut stairwell", well, (on) => { well = on; }),
      );
    },
  };
}

/** Pillar (C): click. */
function pillar(env: ToolEnv): PlanTool {
  let square = false;
  let at: P2 | null = null;
  return {
    id: "pillar", label: "Pillar", key: "KeyC",
    hint: "Pillar: click to place a column from the floor to the wall top.",
    down(p, e) {
      commit(env, buildPillar(e.shiftKey ? p : env.snap(p), buildCtx(env, false), square), "add a pillar");
    },
    move(p, e) { at = e.shiftKey ? p : env.snap(p); },
    ghost() { return at ? ghostOf(buildPillar(at, buildCtx(env, true), square)) : []; },
    cancel() { at = null; },
    options() { return panel(tick("square", square, (on) => { square = on; })); },
  };
}

/** Every drawing tool, in toolbar order. */
export function drawingTools(env: ToolEnv): PlanTool[] {
  return [
    polyline(env, "wall"), rectRoom(env), polyline(env, "room"), opening(env, "opening"),
    opening(env, "door"), flight(env), pillar(env),
  ];
}

