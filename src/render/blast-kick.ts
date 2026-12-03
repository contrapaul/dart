// R4-10c: the blast's view kick in degrees. Pure: no THREE, no DOM. Full
// inside the blast's own radius, falling linearly to nothing at
// fx.kickRangeMetres, scaled by the profile's kickScale, and off entirely
// under the player's "Reduce screen shake" setting.

export interface KickFxLook {
  readonly kickDeg: number;
  readonly kickRangeMetres: number;
}

export function blastKickDeg(
  distance: number,
  radius: number,
  profileKickScale: number,
  fx: KickFxLook,
  reduceShake: boolean,
): number {
  if (reduceShake) return 0;
  const range = Math.max(fx.kickRangeMetres, radius + 1e-6);
  if (distance >= range) return 0;
  const fall = distance <= radius ? 1 : 1 - (distance - radius) / (range - radius);
  return fx.kickDeg * profileKickScale * fall;
}

/** Sum of per-blast kicks (each already peaked by its own falloff),
 *  capped at fx.kickDeg. Pure. */
export function totalKickDeg(peaks: readonly number[], cap: number): number {
  let sum = 0;
  for (const p of peaks) sum += p;
  return Math.min(sum, cap);
}
