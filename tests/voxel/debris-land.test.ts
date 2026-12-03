import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { DebrisSystem, type DebrisLand } from "../../src/voxel/debris";
import { materialId } from "../../src/voxel/materials";
import tuning from "../../data/destruction.json";

// Paul, 2026-12-03: his debris recordings are for chunks hitting the
// ground. A chunk that was falling and is stopped has landed: one sound for
// it, once, by its size; many landing at once are one scatter instead of a
// sound each, and two landings closer than the gap are one.

const DT = 1 / 60;
const L = tuning.debris.landing;

function rig() {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(20, 0.5, 20).setTranslation(0, -0.5, 0));
  const debris = new DebrisSystem(RAPIER, world, 64, 10);
  const lands: { kind: DebrisLand; at: THREE.Vector3 }[] = [];
  debris.onLand = (kind, at) => lands.push({ kind, at: at.clone() });
  return { world, debris, lands };
}

function run(r: ReturnType<typeof rig>, steps: number) {
  for (let i = 0; i < steps; i++) {
    r.debris.update(DT);
    r.world.step();
  }
}

const FOAM = materialId("foam-orange");

beforeAll(async () => {
  await RAPIER.init();
});

describe("debris landing", () => {
  it("a small chunk dropped from 2 m lands once, as small, on the floor", () => {
    const r = rig();
    r.debris.sprayCube(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 0, 0), 0.15, FOAM);
    run(r, 120);
    expect(r.lands.map((l) => l.kind)).toEqual(["small"]);
    expect(r.lands[0]!.at.y).toBeLessThan(0.4);
  });

  it("a big chunk lands as big, a medium one as medium", () => {
    const r = rig();
    r.debris.sprayCube(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 0, 0), L.bigSize + 0.05, FOAM);
    run(r, 120);
    r.debris.sprayCube(new THREE.Vector3(3, 2, 0), new THREE.Vector3(0, 0, 0), L.mediumSize + 0.02, FOAM);
    run(r, 120);
    expect(r.lands.map((l) => l.kind)).toEqual(["big", "medium"]);
  });

  it("many chunks landing together are one scatter, not a sound each", () => {
    const r = rig();
    for (let i = 0; i < 10; i++) {
      r.debris.sprayCube(new THREE.Vector3(i * 0.4 - 2, 2, 0), new THREE.Vector3(0, 0, 0), 0.15, FOAM);
    }
    run(r, 120);
    expect(r.lands.map((l) => l.kind)).toEqual(["scatter"]);
  });

  it("a chunk that never falls (thrown sideways along the floor) makes no landing", () => {
    const r = rig();
    r.debris.sprayCube(new THREE.Vector3(0, 0.08, 0), new THREE.Vector3(1, 0, 0), 0.15, FOAM);
    run(r, 120);
    expect(r.lands).toEqual([]);
  });

  it("a dart's impact cubes land without a sound", () => {
    const r = rig();
    r.debris.sprayImpact(new THREE.Vector3(0, 2, 0), new THREE.Vector3(0, 1, 0), new THREE.Color(1, 0, 0), 3, 0.09);
    run(r, 180);
    expect(r.lands).toEqual([]);
  });
});
