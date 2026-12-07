import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { DartSystem } from "../../src/weapons/darts";
import { DartImpacts } from "../../src/weapons/impacts";
import { DebrisSystem } from "../../src/voxel/debris";
import { Hazards } from "../../src/level/hazards";
import type { Prim } from "../../src/level/format";

// BUG (R4-22 follow-up): shooting into a hazard froze the game. A dart hit
// an impact cube; the hazard check threw more cubes; with the ring full the
// new cubes freed the oldest, which could be the cube just hit; the dart then
// read that removed body's mass and Rapier panicked, stopping the loop with
// every dart hanging in the air.

const DT = 1 / 60;

beforeAll(async () => {
  await RAPIER.init();
});

function dartsRig(world: RAPIER.World) {
  const scene = new THREE.Scene();
  const pb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(RAPIER.ColliderDesc.capsule(0.3, 0.3), pb);
  return new DartSystem(scene, world, RAPIER, ignore);
}

describe("a body removed inside the onHit chain", () => {
  it("does not crash the dart's push", () => {
    const world = new RAPIER.World({ x: 0, y: 0, z: 0 });
    const body = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0, 1, -2));
    world.createCollider(RAPIER.ColliderDesc.cuboid(0.5, 0.5, 0.5), body);
    world.step();
    const darts = dartsRig(world);
    let hits = 0;
    darts.onHit = (hit) => {
      hits++;
      const b = hit.collider.parent();
      if (b) world.removeRigidBody(b);
    };
    darts.fire(new THREE.Vector3(0, 1, 2), new THREE.Vector3(0, 0, -1), "ball");
    expect(() => {
      for (let i = 0; i < 60; i++) {
        darts.update(DT);
        world.step();
      }
    }).not.toThrow();
    expect(hits).toBe(1);
  });
});

describe("a hit on an impact cube inside a hazard", () => {
  it("throws no more cubes", () => {
    const hazard: Prim = {
      id: "hz", behaviour: "hazard", shape: "box",
      pos: [0, 1, 0], size: [4, 2, 4], colour: "#8cff3a",
      hazard: { look: "toxic", dps: 10 },
    };
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const darts = dartsRig(world);
    const debris = new DebrisSystem(RAPIER, world);
    const impacts = new DartImpacts(darts, debris, []);
    impacts.setHazards(new Hazards([hazard], new THREE.Scene()));
    debris.sprayImpact(new THREE.Vector3(0, 1, 0), new THREE.Vector3(0, 1, 0), new THREE.Color(1, 0, 0), 1, 0.1);
    const cube = (debris as unknown as { slots: { collider: RAPIER.Collider | null }[] }).slots[0]!.collider!;
    const before = debris.live;
    darts.onHit({
      point: new THREE.Vector3(0, 1, 0), normal: new THREE.Vector3(0, 1, 0),
      direction: new THREE.Vector3(0, -1, 0), speed: 20, type: "standard",
      collider: cube, from: new THREE.Vector3(0, 3, 0),
      material: null, shot: null, foamerKey: null,
    });
    expect(debris.live).toBe(before);
  });
});
