import { describe, expect, it } from "vitest";
import { materialFor, buildPrims } from "../../src/level/prims";
import { validateLevel } from "../../src/level/validate";
import * as THREE from "three";
import type { Level, Prim } from "../../src/level/format";

const box = (over: Partial<Prim> = {}): Prim => ({
  id: "p", shape: "box", pos: [0, 0, 0], size: [1, 1, 1],
  colour: "#ff8800", behaviour: "solid", ...over,
});

function level(prims: Prim[]): Level {
  return {
    meta: { id: "t", name: "t", act: 1, targetSeconds: 60, accent: "#ffffff" },
    shell: [], prims,
    playerStart: { pos: [0, 0, 0], yaw: 0 },
    exit: { pos: [0, 0, 0], size: [1, 1, 1] },
  } as unknown as Level;
}

describe("materialFor", () => {
  it("keeps the old look at glow 0", () => {
    const m = materialFor("#ff8800");
    expect(m.color.getHexString()).toBe("ff8800");
    expect(m.emissive.getHexString()).toBe("000000");
    expect(m.emissiveIntensity).toBe(1);
  });

  it("sets emissive and intensity at glow 1", () => {
    const m = materialFor("#ff8800", 1);
    expect(m.emissive.getHexString()).toBe("ff8800");
    expect(m.emissiveIntensity).toBe(1);
  });
});

describe("buildPrims merged groups", () => {
  it("splits a glowing and a non-glowing prim of the same colour into two materials", async () => {
    const group = new THREE.Group();
    // No rapier needed: solid prims take a collider, so pass a fake world.
    const world = { createCollider: () => ({ setEnabled() {} }) } as never;
    const rapier = { ColliderDesc: { cuboid: () => ({ setTranslation: () => ({ setRotation: () => ({}) }) }) } } as never;
    buildPrims(level([
      box({ id: "a", glow: 1 }),
      box({ id: "b", pos: [5, 0, 0] }),
    ]), rapier, world, group);
    const materials = new Set<THREE.MeshStandardMaterial>();
    for (const child of group.children) {
      materials.add((child as THREE.Mesh).material as THREE.MeshStandardMaterial);
    }
    expect(materials.size).toBe(2);
    const glowing = [...materials].find((m) => m.emissiveIntensity === 1 && m.emissive.getHexString() === "ff8800");
    const plain = [...materials].find((m) => m.emissive.getHexString() === "000000");
    expect(glowing).toBeDefined();
    expect(plain).toBeDefined();
  });
});

describe("validateLevel glow", () => {
  it("refuses glow above maxEmissive, glowLight at glow 0, and glow on a hazard", () => {
    const bad = level([
      box({ id: "a", glow: 99 }),
      box({ id: "b", glowLight: true }),
      box({ id: "c", behaviour: "hazard", glow: 1, hazard: { dps: 1, look: "toxic" } }),
    ]);
    const { errors } = validateLevel(bad);
    expect(errors.some((e) => e.includes("glow must be a number"))).toBe(true);
    expect(errors.some((e) => e.includes("glowLight needs glow > 0"))).toBe(true);
    expect(errors.some((e) => e.includes("hazard already glows"))).toBe(true);
  });

  it("accepts a plain glowing shape", () => {
    const good = level([box({ id: "g", glow: 0.5, glowLight: true })]);
    const { errors } = validateLevel(good);
    expect(errors.filter((e) => e.includes("glow"))).toEqual([]);
  });
});
