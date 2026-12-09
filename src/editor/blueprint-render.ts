// BP-10 (docs/plan/PLAN-BLUEPRINTS.md section 5): the plan view's canvas
// renderer. No DOM: it draws through a small context interface (DrawCtx) so
// a test can pass a recording stub; a real CanvasRenderingContext2D fits it.
// Draws the grid, the floors below/active/above, the marker glyphs, the
// selection, the tool's ghost shapes and the rubber-band band, in one pass.
import editorData from "../../data/editor.json";
import type { Floor, Level, Prim, Vec3 } from "../level/format";
import { GRID } from "./doc";
import type { P2, PlanCam } from "./blueprint-camera";
import { visibleWorld, worldToScreen } from "./blueprint-camera";
import { floorLayers, markersFor, primsFor } from "./blueprint-floors";
import { markerGlyphs, type Glyph } from "./blueprint-markers";
import { MARKERS } from "./parts";

const BP = editorData.blueprint;
const TAU = Math.PI * 2;
const DEG = Math.PI / 180;

/** The canvas calls the renderer uses (a CanvasRenderingContext2D fits). */
export type DrawCtx = Pick<CanvasRenderingContext2D,
  "save" | "restore" | "beginPath" | "closePath" | "moveTo" | "lineTo" |
  "rect" | "arc" | "ellipse" | "fill" | "stroke" | "fillRect" |
  "clearRect" | "fillText" | "setLineDash"> & {
  fillStyle: unknown; strokeStyle: unknown; lineWidth: number;
  globalAlpha: number; font: string; textAlign: unknown;
};

/** Colours the panel reads from CSS tokens and passes in. */
export interface PlanTheme {
  background: string; grid: string; gridMajor: string;
  outline: string; selection: string; ghost: string; band: string; text: string;
}

export interface PlanScene {
  level: Level;
  floors: Floor[];          // the level's floors (the panel passes defaults if none)
  activeId: string;
  cam: PlanCam;
  selected: ReadonlySet<string>;
  /** The tool's in-progress shapes (a wall being drawn), drawn dashed. */
  ghost?: { pos: Vec3; size: Vec3; rot?: Vec3 }[];
  /** A rubber band selection rectangle in world (x, z). */
  band?: { a: P2; b: P2 };
}

function r(n: number): number { return Math.round(n * 1e6) / 1e6; }

/** The four plan corners of a box footprint (yaw only), in world (x, z).
 *  Local +x -> (cos t, -sin t), local +z -> (sin t, cos t) (BP-COMMON yaw). */
export function footprintCorners(pos: Vec3, size: Vec3, yawDeg: number): P2[] {
  const t = yawDeg * DEG;
  const c = Math.cos(t), s = Math.sin(t);
  const hx = size[0] / 2, hz = size[2] / 2;
  const signs: [number, number][] = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  return signs.map(([sx, sz]) => [
    r(pos[0] + sx * hx * c + sz * hz * s),
    r(pos[2] - sx * hx * s + sz * hz * c),
  ]);
}

/** A local (x, z) offset from a box's centre, turned by yaw, to world (x, z). */
function localToWorld(pos: Vec3, yawDeg: number, lx: number, lz: number): P2 {
  const t = yawDeg * DEG;
  const c = Math.cos(t), s = Math.sin(t);
  return [r(pos[0] + lx * c + lz * s), r(pos[2] - lx * s + lz * c)];
}

/** True when a footprint's bounding box lies wholly outside the view. */
function outside(corners: P2[], vis: { min: P2; max: P2 }): boolean {
  let minx = Infinity, minz = Infinity, maxx = -Infinity, maxz = -Infinity;
  for (const [x, z] of corners) {
    if (x < minx) minx = x;
    if (x > maxx) maxx = x;
    if (z < minz) minz = z;
    if (z > maxz) maxz = z;
  }
  return maxx < vis.min[0] || minx > vis.max[0] || maxz < vis.min[1] || minz > vis.max[1];
}

/** Trace a world-space polygon (a list of (x, z) corners) into screen space. */
function pathPolygon(ctx: DrawCtx, cam: PlanCam, corners: P2[]): void {
  ctx.beginPath();
  for (let i = 0; i < corners.length; i++) {
    const [x, y] = worldToScreen(cam, corners[i]);
    if (i === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  }
  ctx.closePath();
}

/** True when the prim's plan footprint could be on screen. A box uses its
 *  rotated corners; a cylinder uses its bounding square. */
function primVisible(p: Prim, vis: { min: P2; max: P2 }): boolean {
  return !outside(footprintCorners(p.pos, p.size, p.rot?.[1] ?? 0), vis);
}

/** Trace a prim's own shape into screen space (a box a polygon, a cylinder
 *  an ellipse). Assumes the prim was not culled. */
function traceShape(ctx: DrawCtx, cam: PlanCam, p: Prim): void {
  const yaw = p.rot?.[1] ?? 0;
  if (p.shape === "cylinder") {
    const [cx, cy] = worldToScreen(cam, [p.pos[0], p.pos[2]]);
    ctx.beginPath();
    ctx.ellipse(cx, cy, (p.size[0] / 2) * cam.scale, (p.size[2] / 2) * cam.scale,
      -yaw * DEG, 0, TAU);
    return;
  }
  pathPolygon(ctx, cam, footprintCorners(p.pos, p.size, yaw));
}

/** Extra strokes that read a stair or ramp direction: one line per step
 *  across a stair's run, or an arrow to a ramp/wedge's high end (local +z). */
function traceRunDetail(ctx: DrawCtx, cam: PlanCam, p: Prim): void {
  const yaw = p.rot?.[1] ?? 0;
  const hz = p.size[2] / 2, hx = p.size[0] / 2;
  if (p.shape === "stairs") {
    const steps = Math.max(0, Math.floor(p.steps ?? 0));
    for (let i = 0; i < steps; i++) {
      const lz = ((i + 0.5) / steps) * p.size[2] - hz;
      const a = worldToScreen(cam, localToWorld(p.pos, yaw, -hx, lz));
      const b = worldToScreen(cam, localToWorld(p.pos, yaw, hx, lz));
      ctx.moveTo(a[0], a[1]);
      ctx.lineTo(b[0], b[1]);
    }
  } else if (p.shape === "ramp" || p.shape === "wedge") {
    const tip = worldToScreen(cam, localToWorld(p.pos, yaw, 0, hz));
    const tail = worldToScreen(cam, localToWorld(p.pos, yaw, 0, 0));
    const bl = p.size[2] * 0.25, bw = p.size[0] * 0.2;
    const l = worldToScreen(cam, localToWorld(p.pos, yaw, -bw, hz - bl));
    const rr = worldToScreen(cam, localToWorld(p.pos, yaw, bw, hz - bl));
    ctx.moveTo(tail[0], tail[1]);
    ctx.lineTo(tip[0], tip[1]);
    ctx.moveTo(tip[0], tip[1]);
    ctx.lineTo(l[0], l[1]);
    ctx.moveTo(tip[0], tip[1]);
    ctx.lineTo(rr[0], rr[1]);
  }
}

type PrimMode = "below" | "active" | "above";

/** Draw one prim: below fills in its colour, above outlines only, active
 *  fills and outlines. A hidden prim is a dashed outline with no fill; a
 *  decor prim on the active floor fills at half alpha. Returns true when it
 *  was actually drawn (not culled). */
function drawPrim(ctx: DrawCtx, cam: PlanCam, p: Prim, mode: PrimMode,
  theme: PlanTheme, alpha: number, vis: { min: P2; max: P2 }): boolean {
  if (!primVisible(p, vis)) return false;
  const hidden = !!p.hidden;
  const wantFill = mode !== "above" && !hidden;
  const wantStroke = mode !== "below"; // above and active outline
  ctx.save();
  ctx.globalAlpha = mode === "active" && p.behaviour === "decor" ? alpha * 0.5 : alpha;
  if (hidden) ctx.setLineDash([4, 3]);
  traceShape(ctx, cam, p);
  if (wantFill) {
    ctx.fillStyle = p.colour;
    ctx.fill();
  }
  if (wantStroke) {
    ctx.strokeStyle = theme.outline;
    ctx.lineWidth = 1;
    if (mode === "active") traceRunDetail(ctx, cam, p);
    ctx.stroke();
  }
  ctx.restore();
  return true;
}

/** Draw one marker glyph (a zone/door/exit rect, a spawn ring, a pickup
 *  square, a Foamer circle, the start arrow). A ghost glyph is filled at
 *  MARKERS.markerOpacity. Labels show only when labels is true. */
function drawGlyph(ctx: DrawCtx, cam: PlanCam, g: Glyph, theme: PlanTheme,
  alpha: number, labels: boolean): void {
  ctx.save();
  ctx.globalAlpha = alpha * (g.ghost ? MARKERS.markerOpacity : 1);
  ctx.lineWidth = 1;
  const [cx, cy] = worldToScreen(cam, [g.pos[0], g.pos[2]]);
  const rr = g.radius * cam.scale;
  if (g.shape === "rect") {
    pathPolygon(ctx, cam, footprintCorners(g.pos, [g.size![0], 0, g.size![1]], g.rotY ?? 0));
    ctx.fillStyle = g.colour;
    ctx.fill();
  } else if (g.shape === "ring") {
    ctx.beginPath();
    ctx.arc(cx, cy, rr, 0, TAU);
    ctx.strokeStyle = g.colour;
    ctx.stroke();
    if (g.facing) drawTick(ctx, cam, g, cx, cy, rr);
  } else if (g.shape === "circle") {
    ctx.beginPath();
    ctx.arc(cx, cy, rr, 0, TAU);
    ctx.fillStyle = g.colour;
    ctx.fill();
    if (g.facing) drawTick(ctx, cam, g, cx, cy, rr);
  } else if (g.shape === "square") {
    ctx.beginPath();
    ctx.rect(cx - rr, cy - rr, rr * 2, rr * 2);
    ctx.fillStyle = g.colour;
    ctx.fill();
  } else if (g.shape === "arrow") {
    const [fx, fz] = g.facing ?? [0, -1];
    const tip = worldToScreen(cam, [g.pos[0] + fx * g.radius, g.pos[2] + fz * g.radius]);
    const bx = -fx * g.radius * 0.6, bz = -fz * g.radius * 0.6;
    const pw = -fz * g.radius * 0.4, pz = fx * g.radius * 0.4;
    const l = worldToScreen(cam, [g.pos[0] + fx * g.radius + bx + pw, g.pos[2] + fz * g.radius + bz + pz]);
    const rgt = worldToScreen(cam, [g.pos[0] + fx * g.radius + bx - pw, g.pos[2] + fz * g.radius + bz - pz]);
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(tip[0], tip[1]);
    ctx.moveTo(tip[0], tip[1]);
    ctx.lineTo(l[0], l[1]);
    ctx.moveTo(tip[0], tip[1]);
    ctx.lineTo(rgt[0], rgt[1]);
    ctx.strokeStyle = g.colour;
    ctx.stroke();
  }
  if (labels) {
    ctx.fillStyle = theme.text;
    ctx.font = "12px ui-sans-serif, system-ui, sans-serif";
    ctx.textAlign = "left";
    ctx.fillText(g.label, cx + Math.max(rr, 4) + 2, cy - 2);
  }
  ctx.restore();
}

/** A spawn point's facing: a short tick just outside the ring. */
function drawTick(ctx: DrawCtx, cam: PlanCam, g: Glyph, cx: number, cy: number, rr: number): void {
  const [fx, fz] = g.facing!;
  ctx.beginPath();
  ctx.moveTo(cx + fx * rr, cy + fz * rr);
  ctx.lineTo(cx + fx * (rr + 0.3 * cam.scale), cy + fz * (rr + 0.3 * cam.scale));
  ctx.strokeStyle = g.colour;
  ctx.stroke();
}

/** Outline a selected prim or marker in the selection colour. */
function drawSelection(ctx: DrawCtx, cam: PlanCam, g: Glyph, theme: PlanTheme): void {
  ctx.save();
  ctx.strokeStyle = theme.selection;
  ctx.lineWidth = BP.selectWidthPx;
  const [cx, cy] = worldToScreen(cam, [g.pos[0], g.pos[2]]);
  if (g.shape === "rect") {
    pathPolygon(ctx, cam, footprintCorners(g.pos, [g.size![0], 0, g.size![1]], g.rotY ?? 0));
  } else {
    ctx.beginPath();
    ctx.arc(cx, cy, g.radius * cam.scale + BP.selectWidthPx, 0, TAU);
  }
  ctx.stroke();
  ctx.restore();
}

function drawGrid(ctx: DrawCtx, cam: PlanCam, vis: { min: P2; max: P2 },
  theme: PlanTheme, step: number): void {
  // Zoomed out, the lines would crowd: step up to the major lines (and
  // their majors) until they are gridMinPx apart, rather than draw none.
  while (step * cam.scale < BP.gridMinPx && step < 1e4) step *= BP.gridMajorEvery;
  ctx.save();
  ctx.lineWidth = 1;
  const [left] = worldToScreen(cam, [vis.min[0], 0]);
  const [right] = worldToScreen(cam, [vis.max[0], 0]);
  const [, top] = worldToScreen(cam, [0, vis.min[1]]);
  const [, bot] = worldToScreen(cam, [0, vis.max[1]]);
  for (let i = Math.ceil(vis.min[0] / step); i * step <= vis.max[0]; i++) {
    ctx.strokeStyle = i % BP.gridMajorEvery === 0 ? theme.gridMajor : theme.grid;
    const [sx] = worldToScreen(cam, [i * step, 0]);
    ctx.beginPath();
    ctx.moveTo(sx, top);
    ctx.lineTo(sx, bot);
    ctx.stroke();
  }
  for (let i = Math.ceil(vis.min[1] / step); i * step <= vis.max[1]; i++) {
    ctx.strokeStyle = i % BP.gridMajorEvery === 0 ? theme.gridMajor : theme.grid;
    const [, sy] = worldToScreen(cam, [0, i * step]);
    ctx.beginPath();
    ctx.moveTo(left, sy);
    ctx.lineTo(right, sy);
    ctx.stroke();
  }
  ctx.restore();
}

/** Draws one frame of the plan view. Returns how many prims and markers were
 *  drawn on the active floor, for the status line and the tests. */
export function drawPlan(ctx: DrawCtx, scene: PlanScene, theme: PlanTheme,
  grid: number = GRID): { prims: number; markers: number } {
  const { cam, level, floors, activeId, selected } = scene;
  const vis = visibleWorld(cam);
  const glyphs = markerGlyphs(level);
  const layers = floorLayers(floors, activeId);
  const labels = cam.scale >= BP.labelMinPx;
  const prims = level.prims ?? [];

  ctx.save();
  ctx.globalAlpha = 1;
  // 1. background
  ctx.clearRect(0, 0, cam.w, cam.h);
  ctx.fillStyle = theme.background;
  ctx.fillRect(0, 0, cam.w, cam.h);
  // 2. grid
  drawGrid(ctx, cam, vis, theme, grid);

  // 3. floors below (farthest first): filled in each prim's own colour.
  for (const layer of layers.below) {
    for (const p of primsFor(prims, layer.floor)) drawPrim(ctx, cam, p, "below", theme, layer.alpha, vis);
  }
  // 4. the active floor: filled in colour, outlined.
  let primsDrawn = 0;
  if (layers.active) {
    for (const p of primsFor(prims, layers.active)) {
      if (drawPrim(ctx, cam, p, "active", theme, 1, vis)) primsDrawn++;
    }
  }
  // 5. floors above: outlines only.
  for (const layer of layers.above) {
    for (const p of primsFor(prims, layer.floor)) drawPrim(ctx, cam, p, "above", theme, layer.alpha, vis);
  }

  // 6. markers, faded on the non-active floors the same way as prims.
  for (const layer of layers.below) {
    for (const g of markersFor(glyphs, layer.floor)) drawGlyph(ctx, cam, g, theme, layer.alpha, labels);
  }
  let markersDrawn = 0;
  if (layers.active) {
    for (const g of markersFor(glyphs, layers.active)) {
      drawGlyph(ctx, cam, g, theme, 1, labels);
      markersDrawn++;
    }
  }
  for (const layer of layers.above) {
    for (const g of markersFor(glyphs, layer.floor)) drawGlyph(ctx, cam, g, theme, layer.alpha, labels);
  }

  // 7. selection on the active floor.
  if (layers.active) {
    for (const p of primsFor(prims, layers.active)) {
      if (!selected.has(p.id)) continue;
      if (!primVisible(p, vis)) continue;
      ctx.save();
      ctx.globalAlpha = 1;
      ctx.strokeStyle = theme.selection;
      ctx.lineWidth = BP.selectWidthPx;
      traceShape(ctx, cam, p);
      ctx.stroke();
      ctx.restore();
    }
    for (const g of markersFor(glyphs, layers.active)) {
      if (selected.has(g.id)) drawSelection(ctx, cam, g, theme);
    }
  }

  // 8. the tool's in-progress ghost shapes and the rubber-band band.
  if (scene.ghost) {
    ctx.save();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = theme.ghost;
    ctx.lineWidth = 1;
    ctx.setLineDash([6, 4]);
    for (const s of scene.ghost) pathPolygon(ctx, cam, footprintCorners(s.pos, s.size, s.rot?.[1] ?? 0));
    ctx.stroke();
    ctx.restore();
  }
  if (scene.band) {
    const a = worldToScreen(cam, scene.band.a);
    const b = worldToScreen(cam, scene.band.b);
    ctx.save();
    ctx.globalAlpha = 1;
    ctx.strokeStyle = theme.band;
    ctx.lineWidth = 1;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.rect(Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.abs(b[0] - a[0]), Math.abs(b[1] - a[1]));
    ctx.stroke();
    ctx.restore();
  }
  ctx.restore();
  return { prims: primsDrawn, markers: markersDrawn };
}
