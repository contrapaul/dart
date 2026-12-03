// The offscreen side view: a blaster or a hand weapon's code-built model,
// rendered once to a small canvas for the wheel's node image. The render
// happens once per model, at wheel open or first use; the wheel never
// re-renders on a switch. The fail path is silent: a browser with no
// WebGL (or a broken model) yields null and the wheel shows the node
// without an image, never a broken thumbnail.

import * as THREE from "three";

export const SIDE_VIEW_W = 256;
export const SIDE_VIEW_H = 192;

let renderer: THREE.WebGLRenderer | null | undefined;
let scene: THREE.Scene | null = null;
let camera: THREE.OrthographicCamera | null = null;
const cache = new Map<string, string | null>();

function ensureRenderer(): THREE.WebGLRenderer | null {
  if (renderer !== undefined) return renderer;
  try {
    const canvas = document.createElement("canvas");
    const r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    r.setSize(SIDE_VIEW_W, SIDE_VIEW_H, false);
    r.setClearColor(0x000000, 0);
    renderer = r;
    scene = new THREE.Scene();
    scene.add(new THREE.HemisphereLight(0xfff2e0, 0x4a3a60, 1.3));
    const key = new THREE.DirectionalLight(0xffffff, 1.6);
    key.position.set(3, 4, 2);
    scene.add(key);
    camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.01, 100);
  } catch {
    // No WebGL here, or the canvas is unusable: the wheel hides the image.
    renderer = null;
    scene = null;
    camera = null;
  }
  return renderer;
}

/** Render `model` once, from the side (along +X, up +Y), into a 256x192
 *  canvas fit to the model's bounding box. Cached per key. Returns the
 *  canvas data URL, or null when the render is impossible. */
export function sideView(key: string, model: THREE.Object3D): string | null {
  if (cache.has(key)) return cache.get(key) ?? null;
  const r = ensureRenderer();
  if (!r || !scene || !camera) {
    cache.set(key, null);
    return null;
  }
  try {
    const clone = model.clone(true);
    const box = new THREE.Box3().setFromObject(clone);
    if (box.isEmpty()) {
      cache.set(key, null);
      return null;
    }
    const center = box.getCenter(new THREE.Vector3());
    const size = box.getSize(new THREE.Vector3());
    const halfH = Math.max(size.y, size.z) / 2 * 1.18;
    const halfW = halfH * (SIDE_VIEW_W / SIDE_VIEW_H);
    camera.left = -halfW;
    camera.right = halfW;
    camera.top = halfH;
    camera.bottom = -halfH;
    camera.position.set(
      center.x + Math.max(size.x, size.y, size.z) * 2, center.y, center.z,
    );
    camera.up.set(0, 1, 0);
    camera.lookAt(center);
    camera.updateProjectionMatrix();
    scene.add(clone);
    r.render(scene, camera);
    scene.remove(clone);
    const url = r.domElement.toDataURL("image/png");
    cache.set(key, url);
    return url;
  } catch {
    cache.set(key, null);
    return null;
  }
}

/** Reset the cache and the renderer (tests, or a new page). */
export function resetSideViews(): void {
  cache.clear();
  if (renderer) renderer.dispose();
  renderer = undefined;
  scene = null;
  camera = null;
}
