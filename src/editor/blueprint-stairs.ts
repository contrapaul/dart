// BP-05: stairs and ramps between two floors. Pure: two plan points and two
// floor heights in, one plain prim shape out.
// Plan: docs/plan/PLAN-BLUEPRINTS.md section 3, "Stairs and ramps between
// two floors".
import type { Vec3 } from "../level/format";
import type { P2 } from "./blueprint-geometry";
import editorData from "../../data/editor.json";

// The plan's point type lives in blueprint-geometry; re-exported so a
// caller of this module need not know which one declares it.
export type { P2 } from "./blueprint-geometry";

/** How a flight is drawn: from the middle of its bottom edge, toward a
 *  point that gives both its direction and its run. */
export interface FlightSpec {
  shape: "stairs" | "ramp";
  /** The middle of the bottom edge. */
  from: P2;
  /** A point in the direction of climb; its distance from `from` is the run. */
  toward: P2;
  width: number;
  /** The lower floor's y. */
  fromY: number;
  /** The upper floor's y. */
  toY: number;
}

export type Flight =
  | { pos: Vec3; size: Vec3; rot: Vec3; steps?: number }
  | { error: string };

const STEP_HEIGHT = editorData.blueprint.stepHeight;
const MAX_STEPS = editorData.limits.stairsMaxSteps;
// The shortest drawable flight. There is no data key for this yet; see
// docs/requests/bp-qwen.md.
const MIN_RUN = 0.5;
const R = (n: number): number => Math.round(n * 1e6) / 1e6 + 0;
const DEG = 180 / Math.PI;

/** Fold a yaw into (-180, 180], so -180 always reads as 180. */
function wrapDeg(deg: number): number {
  let d = deg % 360;
  if (d <= -180) d += 360;
  else if (d > 180) d -= 360;
  return d;
}

/**
 * One `stairs` or `ramp` prim between two floors. `size` is [width, rise,
 * run], it rises along local +z so its yaw is atan2(dx, dz) in degrees,
 * snapped to `angleSnapDeg` (0: no snap) after the run is measured. The
 * bottom sits at `fromY` and the top face lands on `toY`. Stairs get
 * `steps` from `stepHeight`; ramps have none.
 */
export function flightBetween(
  spec: FlightSpec,
  stepHeight = STEP_HEIGHT,
  maxSteps = MAX_STEPS,
  angleSnapDeg = 0,
): Flight {
  const { shape, from, toward, width, fromY, toY } = spec;
  const rise = toY - fromY;
  if (!(rise > 0)) {
    return { error: `a flight must rise: its top is at ${R(toY)} m and its bottom at ${R(fromY)} m` };
  }
  const dx = toward[0] - from[0];
  const dz = toward[1] - from[1];
  const run = Math.hypot(dx, dz);
  if (!(run >= MIN_RUN)) {
    return { error: `a flight needs a run of at least ${MIN_RUN} m, this one is ${R(run)} m` };
  }
  if (!(width > 0)) {
    return { error: `a flight needs a width above 0 m, this one is ${R(width)} m` };
  }

  let yaw = Math.atan2(dx, dz) * DEG;
  if (angleSnapDeg > 0) yaw = Math.round(yaw / angleSnapDeg) * angleSnapDeg;
  yaw = wrapDeg(yaw);
  // Local +z points along world (sin yaw, cos yaw), the direction the climb
  // goes in. The run was measured before the snap.
  const t = yaw / DEG;
  const half = run / 2;

  let steps: number | undefined;
  if (shape === "stairs") {
    steps = Math.max(2, Math.ceil(rise / stepHeight));
    if (steps > maxSteps) {
      return {
        error: `the flight needs ${steps} steps of ${stepHeight} m, over the limit of ${maxSteps}`,
      };
    }
  }

  const box: { pos: Vec3; size: Vec3; rot: Vec3; steps?: number } = {
    pos: [R(from[0] + Math.sin(t) * half), R(fromY + rise / 2), R(from[1] + Math.cos(t) * half)],
    size: [R(width), R(rise), R(run)],
    rot: [0, R(yaw), 0],
  };
  if (steps !== undefined) box.steps = steps;
  return box;
}
