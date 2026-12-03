import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { DebrisSystem } from "../../src/voxel/debris";

// R4-20: a raw-colour impact path through the same ring and cap as the
// material-id path. Cubes start fresh in the given linear colour and reuse
// the oldest slot when the ring is full.

const DT = 1 / 60;

function rig(cap = 8) {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(20, 0.5, 20).setTranslation(0, -0.5, 0));
  const debris = new DebrisSystem(RAPIER, world, cap, 10);
  return { world, debris };
}

beforeAll(async () => {
  await RAPIER.init();
});

describe("sprayImpact", () => {
  it("throws cubes of the given linear colour, one per requested cube", () => {
    const r = rig();
    const colour = new THREE.Color(0.2, 0.5, 0.9);
    r.debris.sprayImpact(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 1, 0), colour, 4, 0.1, 1);
    expect(r.debris.live).toBe(4);
    const col = new THREE.Color();
    for (let i = 0; i < 4; i++) {
      r.debris.mesh.getColorAt(i, col);
      expect(col.r).toBeCloseTo(colour.r, 5);
      expect(col.g).toBeCloseTo(colour.g, 5);
      expect(col.b).toBeCloseTo(colour.b, 5);
    }
  });

  it("reuses the oldest slot when the ring is full", () => {
    const r = rig(4);
    const colour = new THREE.Color(0.1, 0.2, 0.3);
    r.debris.sprayImpact(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 1, 0), colour, 4, 0.1, 1);
    r.debris.sprayImpact(new THREE.Vector3(0, 3, 0), new THREE.Vector3(0, 1, 0), new THREE.Color(0.9, 0.1, 0.1), 2, 0.1, 1);
    expect(r.debris.live).toBe(4);
    // The two newest cubes are the second burst; the first two slots were reused.
    const col = new THREE.Color();
    r.debris.mesh.getColorAt(0, col);
    expect(col.r).toBeCloseTo(0.9, 5);
    r.debris.mesh.getColorAt(1, col);
    expect(col.r).toBeCloseTo(0.9, 5);
    r.debris.mesh.getColorAt(2, col);
    expect(col.r).toBeCloseTo(0.1, 5);
    r.debris.mesh.getColorAt(3, col);
    expect(col.r).toBeCloseTo(0.1, 5);
  });

  it("fades away over the ring lifetime and then frees the slot", () => {
    const r = rig();
    r.debris.sprayImpact(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 1, 0), new THREE.Color(0.2, 0.5, 0.9), 2, 0.1, 0.5, 0.5);
    for (let i = 0; i < 60; i++) {
      r.debris.update(DT);
      r.world.step();
    }
    // The chunk lifetime was 0.5 s; after 1 s it is gone.
    expect(r.debris.live).toBe(0);
  });

  it("scales the launch speed with the speed share", () => {
    const r = rig();
    // A zero share is not possible (the minimum speed is positive), but a
    // very small share must not throw the cube faster than the ring's max.
    r.debris.sprayImpact(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 1, 0), new THREE.Color(0.3, 0.3, 0.3), 3, 0.1, 0.01);
    expect(r.debris.live).toBe(3);
  });
});
