import editorData from "../../data/editor.json";
import type { Floor, Prim, Vec3 } from "../level/format";

// BP-06 (docs/plan/PLAN-BLUEPRINTS.md section 2): which things belong to
// which floor, and which floors the plan view draws faded around the active
// one. Pure: the renderer (BP-10) and the project tool (BP-11) read it.

const FLOORS = editorData.floors;

/** The overlay numbers, from data/editor.json `floors`. */
export interface OverlayConfig {
  tolerance: number;
  overlayBelowMetres: number;
  overlayAboveMetres: number;
  overlayBelowAlpha: number;
  overlayAboveAlpha: number;
}
export const OVERLAY: OverlayConfig = FLOORS;

/** A prim's bottom and top in metres. Uses its box only: a prim tilted
 *  about x or z is treated as upright (good enough for a plan). */
export function primBase(p: Prim): number {
  return p.pos[1] - p.size[1] / 2;
}
export function primTop(p: Prim): number {
  return p.pos[1] + p.size[1] / 2;
}

/** True when the prim stands on the floor: its base is within tolerance of
 *  the floor's y, or it is the floor's own slab (its top is at y). */
export function primOnFloor(p: Prim, floor: Floor, tol = FLOORS.tolerance): boolean {
  return Math.abs(primBase(p) - floor.y) <= tol || Math.abs(primTop(p) - floor.y) <= tol;
}

/** True when the prim is on the floor or its box spans the floor's height,
 *  so a two storey hall or a stair shows on every floor it passes. */
export function primSpansFloor(p: Prim, floor: Floor, tol = FLOORS.tolerance): boolean {
  return primBase(p) <= floor.y + tol && primTop(p) >= floor.y - tol;
}

/** The prims the plan draws for this floor. */
export function primsFor(prims: readonly Prim[], floor: Floor, tol = FLOORS.tolerance): Prim[] {
  return prims.filter((p) => primSpansFloor(p, floor, tol));
}

/** The markers on this floor: a point marker by its feet (pos[1]), a box
 *  marker with a height (a door, a zone, the exit: pos is its centre) on
 *  every floor its box spans, as for prims. */
export function markersFor<T extends { pos: Vec3; height?: number }>(items: readonly T[], floor: Floor, tol = FLOORS.tolerance): T[] {
  return items.filter((m) => m.height === undefined
    ? Math.abs(m.pos[1] - floor.y) <= tol
    : m.pos[1] - m.height / 2 <= floor.y + tol && m.pos[1] + m.height / 2 >= floor.y - tol);
}

/** The floor a height belongs to (within tolerance), or null. */
export function floorAt(floors: readonly Floor[], y: number, tol = FLOORS.tolerance): Floor | null {
  return floors.find((f) => Math.abs(f.y - y) <= tol) ?? null;
}

/** The active floor and the floors drawn faded below and above it, with
 *  their alphas. Below is nearest last, so the nearest is drawn on top. */
export function floorLayers(floors: readonly Floor[], activeId: string, cfg: OverlayConfig = OVERLAY): {
  active: Floor | null;
  below: { floor: Floor; alpha: number }[];
  above: { floor: Floor; alpha: number }[];
} {
  const active = floors.find((f) => f.id === activeId) ?? null;
  if (!active) return { active: null, below: [], above: [] };
  const below = floors
    .filter((f) => f.y < active.y && active.y - f.y <= cfg.overlayBelowMetres)
    .sort((a, b) => a.y - b.y)
    .map((floor) => ({ floor, alpha: cfg.overlayBelowAlpha }));
  const above = floors
    .filter((f) => f.y > active.y && f.y - active.y <= cfg.overlayAboveMetres)
    .sort((a, b) => a.y - b.y)
    .map((floor) => ({ floor, alpha: cfg.overlayAboveAlpha }));
  return { active, below, above };
}

/** PageUp (+1) and PageDown (-1): the next floor's id, or the same one at
 *  either end. The list is sorted by y (the validator holds it to that). */
export function stepFloor(floors: readonly Floor[], activeId: string, dir: 1 | -1): string {
  const i = floors.findIndex((f) => f.id === activeId);
  if (i < 0) return floors[0]?.id ?? activeId;
  return floors[Math.min(floors.length - 1, Math.max(0, i + dir))]!.id;
}

/** Metres from one floor up to another (negative going down). */
export function floorDelta(floors: readonly Floor[], fromId: string, toId: string): number {
  const from = floors.find((f) => f.id === fromId);
  const to = floors.find((f) => f.id === toId);
  return from && to ? to.y - from.y : 0;
}
