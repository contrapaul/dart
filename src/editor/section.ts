// R4-25: the section view. Pure helpers, tested headless.
import * as THREE from "three";

/** A clipping plane that keeps everything at or below `height` (metres).
 *  Normal (0, -1, 0), constant = height: a point is kept when
 *  -y + height >= 0, i.e. y <= height. */
export function sectionPlane(height: number): THREE.Plane {
  return new THREE.Plane(new THREE.Vector3(0, -1, 0), height);
}

/** Whether a world point at height `y` is kept by a plane at `height`. */
export function keepPoint(y: number, height: number): boolean {
  return y <= height;
}

/** Whether a marker whose centre is at height `y` is drawn. */
export function markerVisible(y: number, height: number): boolean {
  return keepPoint(y, height);
}
