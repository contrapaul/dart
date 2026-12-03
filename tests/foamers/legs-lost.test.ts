import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { linearColorTable } from "../../src/voxel/materials";
import { greedyMesh } from "../../src/voxel/mesher";
import type { Mesher } from "../../src/voxel/pieces";
import { DebrisSystem } from "../../src/voxel/debris";
import { DartSystem } from "../../src/weapons/darts";
import { DartImpacts, type VoxelTarget } from "../../src/weapons/impacts";
import { FoamerSystem } from "../../src/foamers/foamers";
import type { Foamer } from "../../src/foamers/foamer";

// R4-06: a type with a legsLostToDown field goes down at once when that
// many legs are gone, the same way it goes down when its health runs out.
// F09 has four legs and legsLostToDown 2.

const DT = 1 / 60;

function fakeMesher(): Mesher {
  const colors = linearColorTable();
  return { mesh: (padded) => Promise.resolve(greedyMesh(padded, colors)) };
}

function rig() {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
  const body = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200),
    body,
  );
  const darts = new DartSystem(new THREE.Scene(), world, RAPIER, ignore);
  const debris = new DebrisSystem(RAPIER, world);
  const targets: VoxelTarget[] = [];
  const foamers = new FoamerSystem(RAPIER, world, fakeMesher(), debris, darts, targets);
  new DartImpacts(darts, debris, targets);
  world.step();
  return { world, darts, debris, targets, foamers };
}

function tick(r: ReturnType<typeof rig>, player: THREE.Vector3, dt = DT) {
  r.darts.update(dt);
  r.foamers.update(dt, player);
  r.debris.update(dt);
  r.world.step();
}

async function settle(mesh: { update(): void; busy: boolean }, world: RAPIER.World) {
  for (;;) {
    mesh.update();
    if (!mesh.busy) break;
    await new Promise((res) => setTimeout(res, 0));
  }
  world.step();
}

async function settleAll(r: ReturnType<typeof rig>, f: Foamer) {
  for (const part of f.parts.values()) await settle(part.mesh, r.world);
}

async function make(r: ReturnType<typeof rig>, type: string) {
  const f = r.foamers.spawn(new THREE.Vector3(0, 0, 0), undefined, type)!;
  r.world.step();
  await settleAll(r, f);
  return f;
}

function breakLeg(f: Foamer, id: string) {
  f.parts.get(id)!.hp = 0;
}

const PLAYER = new THREE.Vector3(0, 1.6, 8);

beforeAll(async () => { await RAPIER.init(); });

describe("R4-06: legs lost to down", () => {
  it("1. F09 with one leg lost is still up", async () => {
    const r = rig();
    const f = await make(r, "F09");
    expect(f.startLegs().length, "four legs").toBe(4);
    breakLeg(f, "legFL");
    tick(r, PLAYER);
    expect(f.state, "still up").not.toBe("down");
    expect(r.foamers.downed.length).toBe(0);
    expect(f.legs().length, "three legs left").toBe(3);
  });

  it("2. F09 loses a second leg and goes down at once", async () => {
    const r = rig();
    const f = await make(r, "F09");
    breakLeg(f, "legFL");
    tick(r, PLAYER);
    expect(f.state, "up after one").not.toBe("down");
    breakLeg(f, "legFR");
    tick(r, PLAYER);
    expect(f.state, "down at once").toBe("down");
    expect(r.foamers.downed.length, "counted once as downed").toBe(1);
    expect(f.legs().length, "two legs gone").toBe(2);
  });

  // Review at merge: a Foamer already on the ground (prone, from an earlier
  // leg or a fall) is still done when the second leg goes.
  it("2b. a prone F09 that loses its second leg goes down too", async () => {
    const r = rig();
    const f = await make(r, "F09");
    breakLeg(f, "legFL");
    tick(r, PLAYER);
    f.prone = true;
    breakLeg(f, "legFR");
    tick(r, PLAYER);
    expect(f.state, "down").toBe("down");
    expect(r.foamers.downed.length, "counted once").toBe(1);
  });

  it("3. a type without the field keeps walking on fewer legs", async () => {
    const r = rig();
    const f = await make(r, "F01");
    expect((f.spec as { legsLostToDown?: number }).legsLostToDown, "no field").toBeUndefined();
    breakLeg(f, "legL");
    tick(r, PLAYER);
    expect(f.state, "not down (it falls instead, as before)").not.toBe("down");
    expect(r.foamers.downed.length).toBe(0);
    expect(f.legs().length, "one leg left").toBe(1);
  });
});
