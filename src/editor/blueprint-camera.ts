// Plan camera for the 2D blueprint view. No DOM, pure math.
import editorData from "../../data/editor.json";

export type P2 = [number, number];

export interface PlanCam {
  cx: number; cz: number;
  scale: number;
  w: number; h: number;
}

const DEFAULT_MIN = editorData.blueprint.minPxPerMetre;
const DEFAULT_MAX = editorData.blueprint.maxPxPerMetre;
const DEFAULT_MARGIN = editorData.blueprint.fitMarginPx;

function r(n: number): number { return Math.round(n * 1e6) / 1e6; }

export function worldToScreen(cam: PlanCam, p: P2): [number, number] {
  return [r((p[0] - cam.cx) * cam.scale + cam.w / 2), r((p[1] - cam.cz) * cam.scale + cam.h / 2)];
}

export function screenToWorld(cam: PlanCam, s: [number, number]): P2 {
  return [r((s[0] - cam.w / 2) / cam.scale + cam.cx), r((s[1] - cam.h / 2) / cam.scale + cam.cz)];
}

export function zoomAt(cam: PlanCam, s: [number, number], factor: number,
  min = DEFAULT_MIN, max = DEFAULT_MAX): PlanCam {
  const world = screenToWorld(cam, s);
  const scale = Math.min(max, Math.max(min, cam.scale * factor));
  // Keep the world point under s fixed: new centre = world - (s - centre)/scale
  const cx = world[0] - (s[0] - cam.w / 2) / scale;
  const cz = world[1] - (s[1] - cam.h / 2) / scale;
  return { cx: r(cx), cz: r(cz), scale: r(scale), w: cam.w, h: cam.h };
}

export function panBy(cam: PlanCam, dx: number, dy: number): PlanCam {
  // World follows the pointer: the centre moves opposite to the screen delta.
  return { cx: r(cam.cx - dx / cam.scale), cz: r(cam.cz - dy / cam.scale), scale: cam.scale, w: cam.w, h: cam.h };
}

export function fitBounds(min: P2, max: P2, w: number, h: number,
  margin = DEFAULT_MARGIN, minScale = DEFAULT_MIN, maxScale = DEFAULT_MAX): PlanCam {
  const bw = Math.max(0, max[0] - min[0]);
  const bh = Math.max(0, max[1] - min[1]);
  const availW = Math.max(1, w - 2 * margin);
  const availH = Math.max(1, h - 2 * margin);
  const sx = bw > 0 ? availW / bw : maxScale;
  const sy = bh > 0 ? availH / bh : maxScale;
  // Zero-size box: use the max scale instead of dividing by zero.
  const scale = Math.min(maxScale, Math.max(minScale, Math.min(sx, sy)));
  return {
    cx: r((min[0] + max[0]) / 2),
    cz: r((min[1] + max[1]) / 2),
    scale: r(scale),
    w, h,
  };
}

export function visibleWorld(cam: PlanCam): { min: P2; max: P2 } {
  return {
    min: [r(cam.cx - cam.w / 2 / cam.scale), r(cam.cz - cam.h / 2 / cam.scale)],
    max: [r(cam.cx + cam.w / 2 / cam.scale), r(cam.cz + cam.h / 2 / cam.scale)],
  };
}
