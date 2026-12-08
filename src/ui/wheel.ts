// The pure wheel math: where a pointer lands on the ring, and which node
// the hub picks. No DOM, no three.js: the DOM overlay (wheel-view.ts) maps
// these decisions to pixels. The pointer is the offset from the hub in
// pixels; the angle is atan2(dy, dx) with 0 pointing right and the first
// node placed at the top of the circle.

/** One wheel node. A blaster: its name, live rounds and dart type. A hand
 *  weapon rides the same shape: its id, name and rounds are all it has, so
 *  the melee ring reuses this type with mag/reserve left at 0. */
export interface WheelNode {
  id: string;
  label: string;
  mag: number;
  reserve: number;
  magSize: number;
  type: string;
}

/** Point on the ring for node i of count: the first node sits at the top
 *  (angle -PI/2) and the rest follow clockwise. */
export function nodeAngle(i: number, count: number): number {
  return -Math.PI / 2 + (i * 2 * Math.PI) / count;
}

/** The index of the node nearest the pointer's angle, or -1 when the
 *  pointer is outside the ring (inside the inner radius, or beyond the
 *  outer radius). nearest-angle wins within the band, so a slightly off
 *  pointer still lands on the node it is pointing at. */
export function pickRing(
  count: number,
  pointerDist: number,
  pointerAngle: number,
  innerRadiusPx: number,
  outerRadiusPx: number,
): number {
  if (count <= 0) return -1;
  if (pointerDist < innerRadiusPx || pointerDist > outerRadiusPx) return -1;
  let best = -1;
  let bestDiff = Infinity;
  for (let i = 0; i < count; i++) {
    const d = Math.abs(angDiff(nodeAngle(i, count), pointerAngle));
    if (d < bestDiff) { bestDiff = d; best = i; }
  }
  return best;
}

/** Signed smallest difference between two angles. */
export function angDiff(a: number, b: number): number {
  let d = a - b;
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  return d;
}

/** Which ring the pointer is in, and the node inside it. The blasters
 *  ride the outer ring, the hand weapons the inner one. -1 for the ring
 *  means no selection. */
export function pickNode(
  pointerDist: number,
  pointerAngle: number,
  blasterCount: number,
  meleeCount: number,
  outer: { innerRadiusPx: number; outerRadiusPx: number },
  inner: { innerRadiusPx: number; outerRadiusPx: number },
): { ring: "blasters" | "melee"; index: number } | null {
  if (pointerDist >= inner.innerRadiusPx && pointerDist <= inner.outerRadiusPx && meleeCount > 0) {
    const i = pickRing(meleeCount, pointerDist, pointerAngle, inner.innerRadiusPx, inner.outerRadiusPx);
    if (i >= 0) return { ring: "melee", index: i };
  }
  if (pointerDist >= outer.innerRadiusPx && pointerDist <= outer.outerRadiusPx && blasterCount > 0) {
    const i = pickRing(blasterCount, pointerDist, pointerAngle, outer.innerRadiusPx, outer.outerRadiusPx);
    if (i >= 0) return { ring: "blasters", index: i };
  }
  return null;
}

/** Where the wheel's hub sits on a w by h screen (R5, Paul 2026-12-08: the
 *  upper right). reachX and reachY are how far the wheel spreads from its
 *  hub, so the whole wheel stays on screen. A screen too small for that
 *  centres it instead. Picking reads the pointer's offset from the hub, so
 *  where the wheel is drawn changes nothing about choosing. */
export function wheelCentre(w: number, h: number, reachX: number, reachY: number): { x: number; y: number } {
  return { x: Math.max(w - reachX, w / 2), y: Math.min(reachY, h / 2) };
}
