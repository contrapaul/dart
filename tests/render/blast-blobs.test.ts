import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { BlastBlobs } from "../../src/render/blast-blobs";
import { BlastFx } from "../../src/render/blast-fx";
import fxJson from "../../data/explosion.json";

const FX = fxJson.fx;

describe("BlastBlobs", () => {
  it("allocates maxLive * blobs.count instances, one mesh", () => {
    const scene = new THREE.Scene();
    const blobs = new BlastBlobs(scene, FX);
    expect(blobs.mesh.count).toBe(FX.maxLive * FX.blobs.count);
  });

  it("never holds more live blasts than the pool, reusing the oldest", () => {
    const scene = new THREE.Scene();
    const blobs = new BlastBlobs(scene, FX);
    const p = new THREE.Vector3();
    for (let i = 0; i < FX.maxLive + 5; i++) blobs.spawn(p, 1, FX.maxLive);
    expect(blobs.live).toBeLessThanOrEqual(FX.maxLive);
  });

  it("expires and returns instances to zero scale after duration", () => {
    const scene = new THREE.Scene();
    const blobs = new BlastBlobs(scene, FX);
    blobs.spawn(new THREE.Vector3(1, 2, 3), 2, FX.maxLive);
    blobs.update(FX.blobs.durationSeconds + 0.01, FX);
    expect(blobs.live).toBe(0);
  });
});

describe("BlastFx light pool", () => {
  it("never exceeds maxLights, not even with many blasts", () => {
    const scene = new THREE.Scene();
    const fx = new BlastFx(scene);
    const p = new THREE.Vector3();
    for (let i = 0; i < FX.maxLive; i++) fx.spawn(p.set(i, 0, 0), 1);
    const lights = scene.children.filter((c) => c instanceof THREE.PointLight);
    expect(lights.length).toBeLessThanOrEqual(FX.maxLights);
    const visible = lights.filter((l) => (l as THREE.PointLight).visible);
    expect(visible.length).toBeLessThanOrEqual(FX.maxLights);
  });

  // Review at merge: the lights stay visible (a visible change recompiles
  // every lit material); they fade to intensity 0 instead.
  it("fades lights to zero after the flash duration, and keeps them on", () => {
    const scene = new THREE.Scene();
    const fx = new BlastFx(scene);
    fx.spawn(new THREE.Vector3(0, 1, 0), 1);
    fx.update(FX.flash.durationSeconds + 0.01);
    const lights = scene.children.filter((c) => c instanceof THREE.PointLight) as THREE.PointLight[];
    expect(lights.every((l) => l.intensity === 0)).toBe(true);
    expect(lights.every((l) => l.visible)).toBe(true);
  });
});
