import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { buildGlows, glowRange } from "../../src/level/glow";
import { LevelDoc, newLevel } from "../../src/editor/doc";
import type { Level, Prim } from "../../src/level/format";
import type { QualityPreset } from "../../src/render/quality";

// R4-24: the real lights of a glowing prim. Emissive is free and always on
// (tests/level/glow-material.test.ts); these are the lights.

const PRESET: QualityPreset = { pixelRatioMax: 2, antialias: true, shadows: true, shadowMapMax: 2048, debrisMax: 150, breakoffMaxPieces: 16 };

function prim(id: string, over: Partial<Prim> = {}): Prim {
  return {
    id, shape: "box", pos: [0, 1, 0], size: [2, 2, 2],
    colour: "#ff8800", behaviour: "solid", glow: 1, glowLight: true, ...over,
  };
}

function level(prims: Prim[]): Level {
  return { prims } as Level;
}

describe("buildGlows", () => {
  // Review at merge: a hidden glowing prim gets its light too, dark until a
  // trigger shows it (with none, a shown prim never lit), and show and hide
  // change only the intensity (a light's visible change recompiles every
  // lit material: a stutter).
  it("caps at maxLights in file order; a hidden prim's light starts dark", () => {
    const prims = Array.from({ length: 9 }, (_, i) => prim(`p${i}`, { pos: [i * 3, 1, 0] }));
    prims[3] = prim("p3", { pos: [3 * 3, 1, 0], hidden: true });
    const scene = new THREE.Scene();
    const built = buildGlows(scene, level(prims), PRESET);
    expect([...built.handles.keys()]).toEqual(["p0", "p1", "p2", "p3", "p4", "p5"]);
    expect(scene.children.filter((c) => c instanceof THREE.PointLight).length).toBe(6);
    const dark = built.handles.get("p3")!;
    expect(dark.light.intensity).toBe(0);
    expect(dark.light.visible).toBe(true);
    dark.setShown(true);
    expect(dark.light.intensity).toBe(1 * 5);
    dark.setShown(false);
    expect(dark.light.intensity).toBe(0);
    expect(dark.light.visible).toBe(true);
  });

  it("skips prims without glow or without glowLight", () => {
    const scene = new THREE.Scene();
    const built = buildGlows(scene, level([
      prim("plain", { glow: 0, glowLight: false }),
      prim("emissive-only", { glow: 1, glowLight: false }),
      prim("light", { glow: 1 }),
      prim("hazard-like", { behaviour: "hazard", glowLight: false, glow: 0.5 }),
    ]), PRESET);
    expect([...built.handles.keys()]).toEqual(["light"]);
  });

  it("uses intensity = glow * intensityPerGlow, range = max(minRange, half diagonal * rangeFactor)", () => {
    const scene = new THREE.Scene();
    const built = buildGlows(scene, level([prim("big", { size: [10, 10, 10], glow: 2 })]), PRESET);
    const light = built.handles.get("big")!.light;
    expect(light.intensity).toBe(2 * 5);
    const halfDiag = Math.hypot(10, 10, 10) / 2;
    expect(light.distance).toBe(Math.max(2, halfDiag * 2));
    expect(light.decay).toBe(2);
    expect(light.castShadow).toBe(false);
    expect(light.position.y).toBe(1);
  });

  it("minRange wins for a small prim", () => {
    const scene = new THREE.Scene();
    const built = buildGlows(scene, level([prim("small", { size: [0.5, 0.5, 0.5] })]), PRESET);
    expect(built.handles.get("small")!.light.distance).toBe(2);
  });

  it("setShown darkens and relights (never hides) and dispose removes the light", () => {
    const scene = new THREE.Scene();
    const built = buildGlows(scene, level([prim("p")]), PRESET);
    const handle = built.handles.get("p")!;
    handle.setShown(false);
    expect(handle.light.intensity).toBe(0);
    expect(handle.light.visible).toBe(true);
    handle.setShown(true);
    expect(handle.light.intensity).toBe(5);
    const before = scene.children.length;
    built.dispose();
    expect(scene.children.length).toBe(before - 1);
  });

  it("glowRange matches the data block", () => {
    expect(glowRange(prim("p", { size: [4, 0, 0] }))).toBe(Math.max(2, 2 * 2));
  });
});

describe("inspector via the doc", () => {
  it("changes glow and glowLight in one undo step and undoes it", () => {
    const doc = new LevelDoc(newLevel());
    doc.add("prims", prim("g", { glow: undefined, glowLight: undefined }));
    doc.change("prims", [{ id: "g", patch: { glow: 1.4, glowLight: true } }], "glow 1.4");
    expect(doc.prim("g")!.glow).toBe(1.4);
    expect(doc.prim("g")!.glowLight).toBe(true);
    doc.undo();
    expect(doc.prim("g")!.glow).toBeUndefined();
    expect(doc.prim("g")!.glowLight).toBeUndefined();
    doc.redo();
    expect(doc.prim("g")!.glow).toBe(1.4);
    expect(doc.prim("g")!.glowLight).toBe(true);
  });
});
