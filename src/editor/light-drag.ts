import type { LevelLight, Vec3 } from "../level/format";

export const round3 = (n: number) => Math.round(n * 1000) / 1000;
const snapTo = (n: number, step: number) => (step > 0 ? Math.round(n / step) * step : n);

/** Paul, 2026-12-03 (R4-04): the patch for one drag of a single light's
 *  handles, or null when the drag changed nothing. A move adds to `pos`
 *  (snapped to `grid` metres, 0 off); a turn adds degrees to `rot` (XYZ);
 *  a scale multiplies `range` by the mean of the three axes (so the yellow
 *  cube and any arrow both work), kept inside [minRange, maxRange]. Only
 *  what the drag changed is written. `rotTo`, when given, is the rings'
 *  own final turn (XYZ degrees): the same rule a model's drag uses. */
export function lightDragPatch(
  light: LevelLight, move: Vec3, turn: Vec3, ratio: Vec3,
  grid: number, rotateStep: number, minRange: number, maxRange: number,
  rotTo?: Vec3,
): Partial<LevelLight> | null {
  const patch: Partial<LevelLight> = {};
  if (move.some((n) => Math.abs(n) > 1e-4)) {
    patch.pos = light.pos.map((n, i) => round3(snapTo(n + move[i]!, grid))) as Vec3;
  }
  if (turn.some((n) => Math.abs(n) > 1e-4)) {
    const rot = light.rot ?? [0, 0, 0];
    patch.rot = rot.map((n, i) => {
      const deg = rotTo ? rotTo[i]! : Math.abs(turn[i]!) > 1e-4 ? snapTo(n + turn[i]!, rotateStep) : n;
      return round3(((deg % 360) + 360) % 360) % 360;
    }) as Vec3;
  }
  if (ratio.some((n) => Math.abs(n - 1) > 1e-4)) {
    const mean = (ratio[0]! + ratio[1]! + ratio[2]!) / 3;
    const range = Math.min(maxRange, Math.max(minRange, round3(light.range * mean)));
    if (Math.abs(range - light.range) > 1e-4) patch.range = range;
  }
  return Object.keys(patch).length ? patch : null;
}
