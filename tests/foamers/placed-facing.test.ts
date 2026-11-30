import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { linearColorTable } from "../../src/voxel/materials";
import { greedyMesh } from "../../src/voxel/mesher";
import type { Mesher } from "../../src/voxel/pieces";
import { DebrisSystem } from "../../src/voxel/debris";
import { DartSystem } from "../../src/weapons/darts";
import { FoamerSystem } from "../../src/foamers/foamers";
import { Director } from "../../src/ai/director";
import { NavGrid } from "../../src/ai/nav-grid";

// Paul, 2026-11-30: Foamers placed in the Map Builder all ended up facing
// the same way in play, whatever their yaw. They spawned facing their yaw,
// then turned to the player every step, even while idle and unaware of
// them. An idle Foamer now keeps the way it was placed; it turns to the
// player once it is alert (the alert's head turn is its telegraph).

const DT = 1 / 60;
const HALF = 40;

function rig() {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(HALF, 0.5, HALF).setTranslation(0, -0.5, 0));
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200),
    world.createRigidBody(RAPIER.RigidBodyDesc.fixed()),
  );
  const colors = linearColorTable();
  const mesher: Mesher = { mesh: (padded) => Promise.resolve(greedyMesh(padded, colors)) };
  const darts = new DartSystem(new THREE.Scene(), world, RAPIER, ignore);
  const foamers = new FoamerSystem(RAPIER, world, mesher, new DebrisSystem(RAPIER, world), darts, []);
  foamers.director = new Director("normal");
  const grid = new NavGrid(RAPIER, world, { minX: -HALF, maxX: HALF, minZ: -HALF, maxZ: HALF });
  foamers.navGrid = grid;
  foamers.spawnState = "idle";
  world.step();
  grid.bake();
  return { world, foamers };
}

function steps(r: ReturnType<typeof rig>, player: THREE.Vector3, n: number) {
  for (let i = 0; i < n; i++) {
    r.foamers.update(DT, player);
    r.world.step();
  }
}

/** The angle between a yaw and the way to the player, in radians. */
function offPlayer(f: { yaw: number; centre: THREE.Vector3 }, player: THREE.Vector3): number {
  let d = Math.atan2(player.x - f.centre.x, player.z - f.centre.z) - f.yaw;
  while (d > Math.PI) d -= 2 * Math.PI;
  while (d < -Math.PI) d += 2 * Math.PI;
  return Math.abs(d);
}

beforeAll(async () => {
  await RAPIER.init();
});

describe("a placed Foamer's facing", () => {
  it("is kept while idle, then turns to the player once alert", () => {
    const r = rig();
    // Out of sight range (data/ai.json sightRangeMetres 20), straight south.
    const player = new THREE.Vector3(0, 1.6, 30);
    // Facing east (+x), a quarter turn away from the player.
    const f = r.foamers.spawn(new THREE.Vector3(0, 0, 0), new THREE.Vector3(1, 0, 0), "F01")!;
    expect(f.state).toBe("idle");
    const placed = f.yaw;
    steps(r, player, 120);
    expect(f.state).toBe("idle");
    expect(f.yaw).toBeCloseTo(placed, 5);

    // In range and in sight: it goes alert and turns to face the player.
    player.set(0, 1.6, 8);
    steps(r, player, 120);
    expect(f.state).not.toBe("idle");
    expect(offPlayer(f, player)).toBeLessThan(0.2);
  });
});
