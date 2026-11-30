import type { PlacedModel, Vec3 } from "../level/format";

/** The smallest scale on any axis, as the inspector's scale boxes keep it. */
export const MIN_MODEL_SCALE = 0.01;

const round3 = (n: number) => Math.round(n * 1000) / 1000;
const snapTo = (n: number, step: number) => (step > 0 ? Math.round(n / step) * step : n);

/** Paul, 2026-11-30: the patch for one drag of a single model's handles, or
 *  null when it changed nothing. Like a prim's: a move adds to `pos`, a turn
 *  adds degrees to `rot` (about X, Y and Z), and a scale multiplies `scale`
 *  per axis by the handles' ratio. Only what the drag changed is written,
 *  and only that is snapped (`grid` metres, `rotateStep` degrees, 0 off).
 *  `rotTo`, when given, is the handles' own final turn (XYZ degrees): a
 *  drag of the rings writes that rather than adding the change per axis,
 *  since one turn reads as different X, Y and Z angles past 90 degrees
 *  (the rings snap the drag themselves). */
export function modelDragPatch(
  model: PlacedModel, move: Vec3, turn: Vec3, ratio: Vec3, grid: number, rotateStep: number,
  rotTo?: Vec3,
): Partial<PlacedModel> | null {
  const patch: Partial<PlacedModel> = {};
  if (move.some((n) => Math.abs(n) > 1e-4)) {
    patch.pos = model.pos.map((n, i) => round3(snapTo(n + move[i]!, grid))) as Vec3;
  }
  if (turn.some((n) => Math.abs(n) > 1e-4)) {
    const rot = model.rot ?? [0, 0, 0];
    patch.rot = rot.map((n, i) => {
      // Only the axis that turned is snapped, so a turn made by the rings
      // is not bent by a later `[` or `]`.
      const deg = rotTo ? rotTo[i]! : Math.abs(turn[i]!) > 1e-4 ? snapTo(n + turn[i]!, rotateStep) : n;
      return round3(((deg % 360) + 360) % 360) % 360;
    }) as Vec3;
  }
  if (ratio.some((n) => Math.abs(n - 1) > 1e-4)) {
    const scale = model.scale ?? [1, 1, 1];
    patch.scale = scale.map((n, i) => Math.max(MIN_MODEL_SCALE, round3(n * (ratio[i] || 1)))) as Vec3;
  }
  return Object.keys(patch).length ? patch : null;
}
