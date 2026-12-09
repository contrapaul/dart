// BP-15 (docs/plan/PLAN-BLUEPRINTS.md section 5): jumping between the plan
// and the 3D view. The 3D camera is never touched by the tab, so it is where
// it was left. What carries across is the floor: into 3D, the section view
// cuts above the floor the plan was on; into the plan, the floor the section
// cuts is the one shown.
import type { Floor } from "../level/format";

/** The section on the way into 3D: `above` metres over the active floor.
 *  It is turned on above the lowest floor (else the floor over it hides the
 *  one just drawn); on the lowest floor it stays as it was. */
export function sectionOnReturn(floors: readonly Floor[], activeId: string, on: boolean, above: number): { height: number; on: boolean } {
  const floor = floors.find((f) => f.id === activeId) ?? floors[0];
  if (!floor) return { height: above, on };
  const lowest = Math.min(...floors.map((f) => f.y));
  return { height: floor.y + above, on: on || floor.y > lowest };
}

/** The floor a section at `height` shows: the highest one at least `above`
 *  metres under the cut, else the lowest. Null with the section off. */
export function floorForSection(floors: readonly Floor[], height: number | null, above: number): Floor | null {
  if (height === null || !floors.length) return null;
  const sorted = [...floors].sort((a, b) => a.y - b.y);
  return sorted.filter((f) => f.y + above <= height + 1e-6).at(-1) ?? sorted[0]!;
}
