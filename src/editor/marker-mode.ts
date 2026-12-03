import { isUpright } from "./group-transform";

export type HandleMode = "translate" | "rotate" | "scale";

/** The handle a single selected marker gets for the chosen mode. A thing
 *  with a size takes every mode. Without one, an upright thing (the start,
 *  a Foamer, a prop, a door) and a model may turn, and only a model may
 *  scale (its per-axis `scale`); anything else only moves. A light always
 *  scales (its range), but only a spot light turns: a point light's turn
 *  has nothing visible, so it keeps the move handle. Paul,
 *  2026-11-30: a single Foamer or model used to get the move handle in
 *  every mode, so it could not be turned or scaled by its handles. */
export function markerMode(kind: string, sized: boolean, mode: HandleMode, spotLight = false): HandleMode {
  if (sized || mode === "translate") return mode;
  if (kind === "lights") {
    if (mode === "rotate") return spotLight ? "rotate" : "translate";
    return "scale";
  }
  if (mode === "rotate") return isUpright(kind) || kind === "models" ? "rotate" : "translate";
  return kind === "models" ? "scale" : "translate";
}
