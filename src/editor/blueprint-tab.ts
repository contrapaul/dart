// BP-12 (docs/plan/PLAN-BLUEPRINTS.md sections 5 and 7): the blueprint tab.
// A full-screen plan view of the same level document the 3D view edits
// (Paul, 2026-12-09: its own tab, not a panel). It owns its canvas, its
// toolbar, the floor picker and its input; the drawing tools plug in
// through PlanTool. Every write goes through LevelDoc, so undo is shared.
import editorData from "../../data/editor.json";
import type { Floor, Level, Vec3 } from "../level/format";
import { GRID, type EntryKind, type LevelDoc } from "./doc";
import { fitBounds, panBy, screenToWorld, zoomAt, type P2, type PlanCam } from "./blueprint-camera";
import { detectFloors } from "./blueprint-detect";
import { floorAt, markersFor, primsFor, stepFloor } from "./blueprint-floors";
import { markerGlyphs } from "./blueprint-markers";
import { pickAt, rectSelect, type Footprint } from "./blueprint-pick";
import { drawPlan, type PlanScene, type PlanTheme } from "./blueprint-render";
import { copyToFloor, projectFloor } from "./blueprint-project";
import { lockedIds, movableIds } from "./lock";
import { EXIT_ID, START_ID } from "./markers";

const BP = editorData.blueprint;
const FLOORS = editorData.floors;

/** What the tab needs from the editor page. */
export interface TabHost {
  doc: LevelDoc;
  selected: Set<string>;
  /** A click on one thing: selects its group, Shift adds (pickGroup). */
  pick(id: string, add: boolean): void;
  /** Several things at once (a box select). */
  selectMany(ids: string[], add: boolean): void;
  colour(): string;
  /** The rotate snap in degrees (0: off). */
  angleStep(): number;
  snapOn(): boolean;
  say(text: string): void;
  /** True when n more prims fit under the cap (it says so when not). */
  roomFor(n: number): boolean;
}

/** What a drawing tool gets from the tab. */
export interface ToolEnv {
  host: TabHost;
  floor(): Floor;
  floors(): Floor[];
  /** A world point snapped to the grid when snap is on. */
  snap(p: P2): P2;
  /** Screen pixels a metre is at the current zoom. */
  pxPerMetre(): number;
  redraw(): void;
}

/** A drawing tool (BP-13 adds them). Points are world (x, z), unsnapped. */
export interface PlanTool {
  id: string;
  label: string;
  key: string;
  hint: string;
  down(p: P2, e: PointerEvent): void;
  move(p: P2, e: PointerEvent): void;
  up?(p: P2, e: PointerEvent): void;
  dblclick?(p: P2): void;
  /** True when the tool used the key. */
  keyDown?(e: KeyboardEvent): boolean;
  ghost(): NonNullable<PlanScene["ghost"]>;
  cancel(): void;
  /** Extra toolbar controls shown while the tool is armed. */
  options?(): HTMLElement | null;
}

type Press =
  | { kind: "pan"; x: number; y: number }
  | { kind: "band"; a: P2; b: P2; add: boolean }
  | { kind: "move"; from: P2; delta: P2; ids: string[] }
  | { kind: "tool" };

const THEME_TOKENS: Record<keyof PlanTheme, string> = {
  background: "--bp-background", grid: "--bp-grid", gridMajor: "--bp-grid-major",
  outline: "--bp-outline", selection: "--bp-selection", ghost: "--bp-ghost",
  band: "--bp-band", text: "--bp-text",
};

/** The floors the tab works with: the level's own, or the defaults until
 *  the level has some. */
export function floorsOf(level: Level): Floor[] {
  if (level.floors?.length) return level.floors;
  // BP-17: an older level gets its floors guessed from its walkable tops.
  return detectFloors(level) ?? (FLOORS.defaults as Floor[]);
}

/** A new floor above the top one, `gap` higher, with a free id. */
export function nextFloor(floors: readonly Floor[], gap = FLOORS.gap): Floor {
  const top = floors[floors.length - 1];
  const ids = new Set(floors.map((f) => f.id));
  let n = floors.length;
  while (ids.has(`floor-${n}`)) n++;
  return {
    id: `floor-${n}`, name: "[Paul]", y: Math.round(((top?.y ?? -gap) + gap) * 1e6) / 1e6,
    thickness: top?.thickness ?? FLOORS.thickness, wallHeight: top?.wallHeight ?? FLOORS.wallHeight,
  };
}

/** The level's extent in (x, z), for fitting the view. */
export function levelBounds(level: Level): { min: P2; max: P2 } {
  const pts: P2[] = [];
  for (const p of level.prims ?? []) {
    const r = Math.hypot(p.size[0], p.size[2]) / 2;
    pts.push([p.pos[0] - r, p.pos[2] - r], [p.pos[0] + r, p.pos[2] + r]);
  }
  pts.push([level.playerStart.pos[0], level.playerStart.pos[2]], [level.exit.pos[0], level.exit.pos[2]]);
  const xs = pts.map((p) => p[0]);
  const zs = pts.map((p) => p[1]);
  return { min: [Math.min(...xs), Math.min(...zs)], max: [Math.max(...xs), Math.max(...zs)] };
}

/** What a click can pick on the active floor: its prims and markers. */
export function footprints(level: Level, floor: Floor): Footprint[] {
  const out: Footprint[] = primsFor(level.prims ?? [], floor).map((p) => ({ id: p.id, pos: p.pos, size: p.size, rot: p.rot }));
  for (const g of markersFor(markerGlyphs(level), floor)) {
    const size: Vec3 = g.size ? [g.size[0], 1, g.size[1]] : [g.radius * 2, 1, g.radius * 2];
    out.push({ id: g.id, pos: g.pos, size, rot: [0, g.rotY ?? 0, 0] });
  }
  return out;
}

const MOVABLE: ReadonlySet<EntryKind> = new Set<EntryKind>([
  "prims", "foamers", "pickups", "doors", "spawnPoints", "zones", "props", "buttons", "lights", "physics", "models",
]);

export class BlueprintTab {
  readonly root: HTMLElement;
  private canvas: HTMLCanvasElement;
  private bar: HTMLElement;
  private toolOptions: HTMLElement;
  private statusLine: HTMLElement;
  private floorSelect: HTMLSelectElement;
  private copySelect: HTMLSelectElement;
  private cam: PlanCam | null = null;
  private activeId = "";
  private tools: PlanTool[] = [];
  private tool: PlanTool | null = null;
  private press: Press | null = null;
  private space = false;
  private open = false;
  private frame = 0;

  constructor(root: HTMLElement, private host: TabHost) {
    this.root = root;
    root.innerHTML = "";
    this.bar = el("div", "bp-bar");
    this.toolOptions = el("div", "bp-options");
    const stage = el("div", "bp-stage");
    this.canvas = document.createElement("canvas");
    this.canvas.setAttribute("aria-label", "Blueprint: the level from above");
    this.statusLine = el("div", "bp-status");
    stage.append(this.canvas, this.statusLine);
    this.floorSelect = document.createElement("select");
    this.copySelect = document.createElement("select");
    root.append(this.bar, stage);
    this.buildBar();
    this.listen();
  }

  get isOpen() { return this.open; }

  /** Adds a drawing tool's button (BP-13). */
  addTool(tool: PlanTool) {
    this.tools.push(tool);
    this.buildBar();
  }

  env(): ToolEnv {
    return {
      host: this.host,
      floor: () => this.floor(),
      floors: () => this.floors(),
      snap: (p) => this.snap(p),
      pxPerMetre: () => this.cam?.scale ?? 10,
      redraw: () => this.redraw(),
    };
  }

  /** `floorId`, when given, is the floor to open on (BP-15). */
  setOpen(open: boolean, floorId?: string) {
    if (open === this.open) return;
    if (open && floorId) this.activeId = floorId;
    this.open = open;
    this.root.hidden = !open;
    document.body.classList.toggle("blueprint-open", open);
    if (!open) {
      this.arm(null);
      return;
    }
    // Open on the floor of what is selected, else the one the start is on.
    const floors = this.floors();
    if (!floors.some((f) => f.id === this.activeId)) {
      const y = this.host.doc.level.playerStart.pos[1];
      this.activeId = (floorAt(floors, y) ?? floors[0]!).id;
    }
    this.buildBar();
    requestAnimationFrame(() => {
      if (!this.cam) this.fit();
      this.redraw();
    });
  }

  floors(): Floor[] { return floorsOf(this.host.doc.level); }

  floor(): Floor {
    const floors = this.floors();
    return floors.find((f) => f.id === this.activeId) ?? floors[0]!;
  }

  snap(p: P2): P2 {
    if (!this.host.snapOn()) return p;
    return [Math.round(p[0] / GRID) * GRID + 0, Math.round(p[1] / GRID) * GRID + 0];
  }

  /** Re-draws on the next frame (a change, a selection, a move). */
  redraw() {
    if (!this.open || this.frame) return;
    this.frame = requestAnimationFrame(() => {
      this.frame = 0;
      this.draw();
    });
  }

  fit() {
    const { w, h } = this.size();
    const { min, max } = levelBounds(this.host.doc.level);
    this.cam = fitBounds(min, max, w, h);
    this.redraw();
  }

  /** Keys while the tab is open. True when the tab used it. */
  keyDown(e: KeyboardEvent): boolean {
    if (e.code === "Space") {
      this.space = true;
      e.preventDefault();
      return true;
    }
    if (this.tool?.keyDown?.(e)) {
      this.redraw();
      return true;
    }
    if (e.code === "Escape") {
      if (this.tool) this.arm(null);
      else if (this.press) this.press = null;
      this.redraw();
      return true;
    }
    if (e.code === "Digit0" || e.code === "Numpad0") {
      this.fit();
      return true;
    }
    if (e.code === "PageUp" || e.code === "PageDown") {
      e.preventDefault();
      this.setFloor(stepFloor(this.floors(), this.activeId, e.code === "PageUp" ? 1 : -1));
      return true;
    }
    if (e.code === "KeyV") {
      this.arm(null);
      return true;
    }
    const tool = this.tools.find((t) => t.key === e.code);
    if (tool) {
      this.arm(this.tool === tool ? null : tool);
      return true;
    }
    return false;
  }

  keyUp(e: KeyboardEvent) {
    if (e.code === "Space") this.space = false;
  }

  private setFloor(id: string) {
    this.activeId = id;
    this.tool?.cancel();
    this.floorSelect.value = id;
    this.buildCopyChoices();
    this.redraw();
  }

  private arm(tool: PlanTool | null) {
    this.tool?.cancel();
    this.tool = tool;
    this.press = null;
    this.canvas.style.cursor = tool ? "crosshair" : "";
    this.buildBar();
    this.host.say(tool ? tool.hint : "Blueprint: click picks, drag on empty ground box-selects, drag a selected thing to move it.");
    this.redraw();
  }

  private size() {
    const r = this.canvas.getBoundingClientRect();
    return { w: Math.max(1, Math.round(r.width)), h: Math.max(1, Math.round(r.height)) };
  }

  private theme(): PlanTheme {
    const css = getComputedStyle(this.root);
    const out = {} as PlanTheme;
    for (const [key, token] of Object.entries(THEME_TOKENS)) out[key as keyof PlanTheme] = css.getPropertyValue(token).trim();
    return out;
  }

  private draw() {
    const { w, h } = this.size();
    const dpr = window.devicePixelRatio || 1;
    if (this.canvas.width !== Math.round(w * dpr) || this.canvas.height !== Math.round(h * dpr)) {
      this.canvas.width = Math.round(w * dpr);
      this.canvas.height = Math.round(h * dpr);
    }
    if (!this.cam) {
      const { min, max } = levelBounds(this.host.doc.level);
      this.cam = fitBounds(min, max, w, h);
    }
    this.cam = { ...this.cam, w, h };
    const ctx = this.canvas.getContext("2d");
    if (!ctx) return;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const ghost = [...(this.tool?.ghost() ?? []), ...this.moveGhost()];
    const band = this.press?.kind === "band" ? { a: this.press.a, b: this.press.b } : undefined;
    const counts = drawPlan(ctx, {
      level: this.host.doc.level, floors: this.floors(), activeId: this.floor().id,
      cam: this.cam, selected: this.host.selected, ghost, band,
    }, this.theme());
    const f = this.floor();
    const all = this.host.doc.level.prims?.length ?? 0;
    const missing = this.host.doc.level.floors?.length ? ""
      : detectFloors(this.host.doc.level) ? " (guessed floors: Keep these floors saves them to the level)"
      : " (default floors: Add floor saves them to the level)";
    this.statusLine.textContent =
      `${f.name} at ${f.y} m${missing}. On this floor: ${counts.prims} prims, ${counts.markers} markers. ` +
      `Level: ${all} of ${editorData.limits.prims} prims.`;
  }

  private moveGhost(): NonNullable<PlanScene["ghost"]> {
    if (this.press?.kind !== "move") return [];
    const [dx, dz] = this.press.delta;
    const out: NonNullable<PlanScene["ghost"]> = [];
    for (const f of footprints(this.host.doc.level, this.floor())) {
      if (!this.press.ids.includes(f.id)) continue;
      out.push({ pos: [f.pos[0] + dx, f.pos[1], f.pos[2] + dz], size: f.size, rot: f.rot });
    }
    return out;
  }

  private world(e: { clientX: number; clientY: number }): P2 {
    const r = this.canvas.getBoundingClientRect();
    return screenToWorld(this.cam!, [e.clientX - r.left, e.clientY - r.top]);
  }

  private listen() {
    const c = this.canvas;
    c.addEventListener("contextmenu", (e) => e.preventDefault());
    c.addEventListener("wheel", (e) => {
      e.preventDefault();
      if (!this.cam) return;
      const r = c.getBoundingClientRect();
      const factor = e.deltaY < 0 ? BP.zoomStep : 1 / BP.zoomStep;
      this.cam = zoomAt(this.cam, [e.clientX - r.left, e.clientY - r.top], factor);
      this.redraw();
    }, { passive: false });
    c.addEventListener("pointerdown", (e) => this.down(e));
    c.addEventListener("pointermove", (e) => this.moveTo(e));
    c.addEventListener("pointerup", (e) => this.up(e));
    c.addEventListener("pointercancel", () => { this.press = null; this.redraw(); });
    c.addEventListener("dblclick", (e) => {
      if (this.tool?.dblclick && this.cam) {
        this.tool.dblclick(this.world(e));
        this.redraw();
      }
    });
    new ResizeObserver(() => this.redraw()).observe(c);
  }

  private down(e: PointerEvent) {
    if (!this.cam) return;
    this.canvas.setPointerCapture(e.pointerId);
    if (e.button === 1 || e.button === 2 || this.space) {
      this.press = { kind: "pan", x: e.clientX, y: e.clientY };
      return;
    }
    if (e.button !== 0) return;
    const p = this.world(e);
    if (this.tool) {
      this.press = { kind: "tool" };
      this.tool.down(p, e);
      this.redraw();
      return;
    }
    const level = this.host.doc.level;
    const pad = BP.hitRadiusPx / this.cam.scale;
    const hit = pickAt(footprints(level, this.floor()), p, pad);
    if (!hit) {
      this.press = { kind: "band", a: p, b: p, add: e.shiftKey };
      return;
    }
    if (!this.host.selected.has(hit) || e.shiftKey) this.host.pick(hit, e.shiftKey);
    this.press = { kind: "move", from: p, delta: [0, 0], ids: [...this.host.selected] };
    this.redraw();
  }

  private moveTo(e: PointerEvent) {
    if (!this.cam) return;
    const p = this.world(e);
    const press = this.press;
    if (press?.kind === "pan") {
      this.cam = panBy(this.cam, e.clientX - press.x, e.clientY - press.y);
      press.x = e.clientX;
      press.y = e.clientY;
    } else if (press?.kind === "band") {
      press.b = p;
    } else if (press?.kind === "move") {
      const d: P2 = [p[0] - press.from[0], p[1] - press.from[1]];
      press.delta = this.host.snapOn() ? [Math.round(d[0] / GRID) * GRID + 0, Math.round(d[1] / GRID) * GRID + 0] : d;
    } else if (this.tool) {
      this.tool.move(p, e);
    } else return;
    this.redraw();
  }

  private up(e: PointerEvent) {
    const press = this.press;
    this.press = null;
    if (!press || !this.cam) return;
    if (press.kind === "tool") this.tool?.up?.(this.world(e), e);
    if (press.kind === "band") {
      const items = footprints(this.host.doc.level, this.floor());
      const px = Math.abs(press.a[0] - press.b[0]) * this.cam.scale + Math.abs(press.a[1] - press.b[1]) * this.cam.scale;
      if (px < 4) {
        if (!press.add) this.host.selectMany([], false);
      } else this.host.selectMany(rectSelect(items, press.a, press.b), press.add);
    }
    if (press.kind === "move" && (press.delta[0] || press.delta[1])) this.moveBy(press.ids, press.delta);
    this.redraw();
  }

  /** Moves things in x and z: one change per kind, the start and the exit
   *  through their own calls. Locked things stay put. */
  private moveBy(ids: string[], [dx, dz]: P2) {
    const doc = this.host.doc;
    const { ok, skipped } = movableIds(ids, lockedIds(doc.level));
    if (skipped.length) this.host.say(`${skipped.join(", ")} is locked.`);
    const shift = (pos: Vec3): Vec3 => [r6(pos[0] + dx), pos[1], r6(pos[2] + dz)];
    const byKind = new Map<EntryKind, { id: string; patch: Record<string, unknown> }[]>();
    for (const id of ok) {
      if (id === START_ID) doc.setStart({ pos: shift(doc.level.playerStart.pos) });
      else if (id === EXIT_ID) doc.setExit({ pos: shift(doc.level.exit.pos) });
      const kind = doc.kindOf(id);
      const entry = doc.entry(id) as { pos?: Vec3 } | undefined;
      if (!kind || !MOVABLE.has(kind) || !entry?.pos) continue;
      const list = byKind.get(kind) ?? [];
      list.push({ id, patch: { pos: shift(entry.pos) } });
      byKind.set(kind, list);
    }
    for (const [kind, edits] of byKind) doc.change(kind, edits, `move ${edits.length} in the blueprint`);
  }

  // The toolbar: tools, floors, copy between floors.
  private buildBar() {
    const bar = this.bar;
    bar.innerHTML = "";
    const tools = el("div", "bp-tools");
    const select = button("Select (V)", !this.tool, () => this.arm(null));
    tools.append(select);
    for (const t of this.tools) {
      const key = t.key.replace(/^Key|^Digit/, "");
      tools.append(button(`${t.label} (${key})`, this.tool === t, () => this.arm(this.tool === t ? null : t)));
    }
    bar.append(heading("Draw"), tools);
    this.toolOptions.innerHTML = "";
    const opts = this.tool?.options?.();
    if (opts) this.toolOptions.append(opts);
    bar.append(this.toolOptions);

    // Floors.
    const floors = this.floors();
    this.floorSelect.innerHTML = "";
    for (const f of [...floors].reverse()) {
      const o = document.createElement("option");
      o.value = f.id;
      o.textContent = `${f.name} (${f.y} m)`;
      this.floorSelect.append(o);
    }
    this.floorSelect.value = this.floor().id;
    this.floorSelect.title = "The floor you draw on (PageUp and PageDown)";
    this.floorSelect.onchange = () => this.setFloor(this.floorSelect.value);
    const updown = el("div", "bp-row");
    updown.append(
      button("Up", false, () => this.setFloor(stepFloor(this.floors(), this.activeId, 1)), "One floor up (PageUp)"),
      button("Down", false, () => this.setFloor(stepFloor(this.floors(), this.activeId, -1)), "One floor down (PageDown)"),
    );
    const add = button("Add floor", false, () => this.addFloor(), `A new floor ${FLOORS.gap} m above the top one`);
    bar.append(heading("Floor"), this.floorSelect, updown, add);
    // BP-17: a level with no floors works on a guess until it is kept.
    if (!this.host.doc.level.floors?.length) {
      bar.append(button("Keep these floors", false, () => {
        this.saveFloors(this.floors(), "keep the floors");
        this.buildBar();
        this.host.say(`Kept ${this.floors().length} floor${this.floors().length === 1 ? "" : "s"}. Their names are yours to write in the level file.`);
      }, "Write these floors into the level, so they stay as they are"));
    }

    // Copy between floors (BP-11).
    this.buildCopyChoices();
    const copySel = button("Copy selection", false, () => this.copySelection(), "Copy what is selected to the chosen floor, the same place in plan");
    const wallsOnly = document.createElement("input");
    wallsOnly.type = "checkbox";
    wallsOnly.checked = true;
    const wallsLabel = el("label", "bp-tick");
    wallsLabel.append(wallsOnly, " walls only");
    const project = button("Copy whole floor", false, () => this.projectTo(wallsOnly.checked), "Copy everything standing on this floor to the chosen floor");
    bar.append(heading("Copy to"), this.copySelect, copySel, project, wallsLabel);

    const fit = button("Fit view (0)", false, () => this.fit(), "Fit the whole level in the view");
    bar.append(heading("View"), fit);
  }

  private buildCopyChoices() {
    this.copySelect.innerHTML = "";
    for (const f of [...this.floors()].reverse()) {
      if (f.id === this.floor().id) continue;
      const o = document.createElement("option");
      o.value = f.id;
      o.textContent = `${f.name} (${f.y} m)`;
      this.copySelect.append(o);
    }
    this.copySelect.title = "The floor Copy puts things on";
  }

  private target(): Floor | null {
    const f = this.floors().find((x) => x.id === this.copySelect.value);
    if (!f) this.host.say("Add a floor to copy to first.");
    return f ?? null;
  }

  /** Saves the floors to the level: the defaults the first time. */
  private saveFloors(floors: Floor[], text: string) {
    this.host.doc.setFields({ floors: floors.map((f) => ({ ...f })) }, text);
  }

  private addFloor() {
    const floors = this.floors();
    if (floors.length >= editorData.limits.floors) {
      this.host.say(`A level has at most ${editorData.limits.floors} floors.`);
      return;
    }
    const f = nextFloor(floors);
    this.saveFloors([...floors, f], "add a floor");
    this.setFloor(f.id);
    this.buildBar();
    this.host.say(`Added a floor at ${f.y} m. Its name is yours to write in the level file.`);
  }

  private copySelection() {
    const to = this.target();
    const ids = [...this.host.selected].filter((id) => id !== START_ID && id !== EXIT_ID);
    if (!to || !ids.length) {
      if (to) this.host.say("Select something to copy first.");
      return;
    }
    if (!this.host.roomFor(ids.length)) return;
    this.ensureFloorsSaved();
    const made = copyToFloor(this.host.doc, ids, this.floor(), to);
    this.setFloor(to.id);
    this.host.selectMany(made, false);
    this.host.say(`Copied ${made.length} to ${to.name}. Ctrl+Z takes the copy back.`);
  }

  private projectTo(wallsOnly: boolean) {
    const to = this.target();
    if (!to) return;
    const count = primsFor(this.host.doc.level.prims ?? [], this.floor()).length;
    if (!this.host.roomFor(count)) return;
    this.ensureFloorsSaved();
    const made = projectFloor(this.host.doc, this.floor(), to, wallsOnly);
    this.setFloor(to.id);
    this.host.selectMany(made, false);
    this.host.say(`Copied ${made.length} prims to ${to.name}. Ctrl+Z takes the copy back.`);
  }

  /** A level still on the default floors gets them written in before a
   *  copy, so the floors it copied between stay put. */
  private ensureFloorsSaved() {
    if (!this.host.doc.level.floors?.length) this.saveFloors(this.floors(), "save the floors");
  }
}

function r6(n: number) { return Math.round(n * 1e6) / 1e6 + 0; }

function el(tag: string, cls: string): HTMLElement {
  const e = document.createElement(tag);
  e.className = cls;
  return e;
}

function heading(text: string): HTMLElement {
  const h = el("div", "bp-heading");
  h.textContent = text;
  return h;
}

function button(text: string, on: boolean, act: () => void, title?: string): HTMLButtonElement {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = text;
  if (title) b.title = title;
  b.classList.toggle("on", on);
  b.setAttribute("aria-pressed", String(on));
  b.addEventListener("click", act);
  return b;
}
