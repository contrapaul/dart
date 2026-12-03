import * as THREE from "three";
import type { Level, Prim } from "./format";
import type { QualityPreset } from "../render/quality";
import renderData from "../../data/render.json";

// R4-24: the real lights of a glowing shape. Emissive is free and always on
// (see materialFor); the real light is opt-in per prim (glowLight), capped
// at data/render.json `glow.maxLights`, and never has shadows. A hidden
// prim's light is there but dark until a trigger shows it; show and hide
// change only the intensity, never `visible` (that changes the light count
// and recompiles every lit material). Review at merge.

const GLOW = (renderData as { glow?: { maxLights?: number; intensityPerGlow?: number; rangeFactor?: number; minRange?: number } }).glow ?? {};
const MAX_LIGHTS = GLOW.maxLights ?? 6;
const INTENSITY_PER_GLOW = GLOW.intensityPerGlow ?? 5;
const RANGE_FACTOR = GLOW.rangeFactor ?? 2;
const MIN_RANGE = GLOW.minRange ?? 2;

export interface GlowHandle {
  id: string;
  light: THREE.PointLight;
  setShown(shown: boolean): void;
}

export interface BuiltGlows {
  handles: Map<string, GlowHandle>;
  dispose(): void;
}

/** The half diagonal of a prim, in metres. Rotation does not change it. */
function halfDiagonal(prim: Prim): number {
  return Math.hypot(prim.size[0], prim.size[1], prim.size[2]) / 2;
}

export function glowRange(prim: Prim): number {
  return Math.max(MIN_RANGE, halfDiagonal(prim) * RANGE_FACTOR);
}

/** Builds one point light per prim that opts in (glowLight and glow > 0),
 *  in file order, capped at maxLights. A hidden prim's starts dark. Returns a
 *  map id -> handle, the same shape as the hazard handles, so the prim
 *  show/hide path can toggle both the same way. */
export function buildGlows(scene: THREE.Scene, level: Level, _preset: QualityPreset): BuiltGlows {
  const handles = new Map<string, GlowHandle>();
  let count = 0;
  for (const prim of level.prims ?? []) {
    if (count >= MAX_LIGHTS) break;
    const glow = prim.glow ?? 0;
    if (!prim.glowLight || glow <= 0) continue;
    const on = glow * INTENSITY_PER_GLOW;
    const light = new THREE.PointLight(new THREE.Color(prim.colour), prim.hidden === true ? 0 : on, glowRange(prim), 2);
    light.position.set(...prim.pos);
    light.castShadow = false;
    scene.add(light);
    handles.set(prim.id, {
      id: prim.id,
      light,
      setShown: (shown: boolean) => { light.intensity = shown ? on : 0; },
    });
    count += 1;
  }
  return {
    handles,
    dispose() {
      for (const [, handle] of handles) {
        scene.remove(handle.light);
        handle.light.dispose();
      }
    },
  };
}
