import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { DartSystem } from "../../src/weapons/darts";
import { DartImpacts, type VoxelTarget } from "../../src/weapons/impacts";
import { DebrisSystem } from "../../src/voxel/debris";
import { VoxelVolume } from "../../src/voxel/chunk";
import { greedyMesh } from "../../src/voxel/mesher";
import { linearColorTable, materialId } from "../../src/voxel/materials";
import { buildLevel } from "../../src/level/build";
import { Hazards } from "../../src/level/hazards";
import { flatTerrain } from "../../src/level/terrain";
import type { Level, Prim } from "../../src/level/format";

// R4-22: a dart that hits anything that is not a carved voxel volume throws
// cubes of the surface's colour. A hazard along the flight segment throws its
// liquid's cubes at the entry point. The voxel path is untouched. Built on a
// real Rapier world and a real level, like the carving tests.

const DT = 1 / 60;
const FAKE = {
  mesh(padded: Uint8Array) {
    return Promise.resolve(greedyMesh(padded, linearColorTable()));
  },
};

function dartsRig(world: RAPIER.World) {
  const scene = new THREE.Scene();
  const pb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(RAPIER.ColliderDesc.capsule(0.3, 0.3), pb);
  return new DartSystem(scene, world, RAPIER, ignore);
}

function minimalLevel(partial: Partial<Level>): Level {
  return {
    meta: { id: "test", name: "test", act: 1, targetSeconds: 30, accent: "#ffffff" },
    shell: partial.shell ?? [],
    playerStart: { pos: [0, 1.5, 3], yaw: 0 } as never,
    exit: { pos: [0, 0, -5], size: [2, 2, 0.1] } as never,
    ...partial,
  } as Level;
}

/** Reads the cubes the ring holds at spawn pose (the onHit chain is called
 *  before the world steps): position and linear colour, slots 0..slots-1. */
function syncCubes(debris: DebrisSystem, slots: number) {
  debris.syncRender(1);
  const cubes: { at: THREE.Vector3; colour: THREE.Color }[] = [];
  const m4 = new THREE.Matrix4();
  for (let i = 0; i < slots; i++) {
    debris.mesh.getMatrixAt(i, m4);
    const pos = new THREE.Vector3();
    const q = new THREE.Quaternion();
    const sc = new THREE.Vector3();
    m4.decompose(pos, q, sc);
    if (sc.x <= 0.01 || sc.x > 0.5) continue;
    const col = new THREE.Color();
    debris.mesh.getColorAt(i, col);
    if (col.r === 1 && col.g === 1 && col.b === 1) continue;
    cubes.push({ at: pos.clone(), colour: col.clone() });
  }
  return cubes;
}

async function waitFor(cond: () => boolean, darts: DartSystem, world: RAPIER.World, max = 300) {
  for (let i = 0; i < max && !cond(); i++) {
    darts.update(DT);
    world.step();
  }
  expect(cond()).toBe(true);
}

beforeAll(async () => {
  await RAPIER.init();
});

describe("R4-22 impact cubes", () => {
  it("a dart aimed at a painted terrain cell throws cubes of the blended colour", async () => {
    const terrain = flatTerrain([0, 0], 0, 2, 2, 1, [
      { surface: "grass", colour: "#b6ff3b" },
      { surface: "rock", colour: "#6f6788" },
    ]);
    // Vertex 0 (the -1,-1 corner) is fully rock; the other vertices grass.
    const paint = new Array(9 * 2).fill(0);
    paint[1] = 255;
    for (let v = 1; v < 9; v++) paint[v * 2] = 255;
    terrain.paint = paint;
    const level = minimalLevel({ terrain });
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const built = buildLevel(level, RAPIER, world, FAKE);
    const darts = dartsRig(world);
    const debris = new DebrisSystem(RAPIER, world);
    const impacts = new DartImpacts(darts, debris, []);
    impacts.setPlainTargets(built.impacts);
    let cubes: { at: THREE.Vector3; colour: THREE.Color }[] = [];
    const prev = darts.onHit;
    darts.onHit = (hit) => {
      prev(hit);
      cubes = syncCubes(debris, 5);
    };
    darts.fire(new THREE.Vector3(-0.9, 1.5, -0.9), new THREE.Vector3(0, -1, 0), "standard");
    await waitFor(() => impacts.stats.hits === 1, darts, world);
    expect(cubes.length).toBeGreaterThan(0);
    // A rock-heavy blend, visibly not the grass layer alone.
    const grass = new THREE.Color("#b6ff3b");
    for (const c of cubes) {
      expect(Math.abs(c.colour.g - grass.g)).toBeGreaterThan(0.1);
      expect(c.at.y).toBeGreaterThan(-0.05);
    }
  });

  it("a dart aimed at a solid prim throws cubes of the prim colour", async () => {
    const boxPrim: Prim = {
      id: "p1", behaviour: "solid", shape: "box",
      pos: [0, 0.5, -1], size: [1, 1, 1], colour: "#3b82f6",
    };
    const level = minimalLevel({ prims: [boxPrim] });
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const built = buildLevel(level, RAPIER, world, FAKE);
    const darts = dartsRig(world);
    const debris = new DebrisSystem(RAPIER, world);
    const impacts = new DartImpacts(darts, debris, []);
    impacts.setPlainTargets(built.impacts);
    let cubes: { at: THREE.Vector3; colour: THREE.Color }[] = [];
    const prev = darts.onHit;
    darts.onHit = (hit) => {
      prev(hit);
      if (cubes.length) return; // first hit only
      cubes = syncCubes(debris, 5);
    };
    darts.fire(new THREE.Vector3(0, 0.5, 3), new THREE.Vector3(0, 0, -1), "standard");
    await waitFor(() => impacts.stats.hits === 1, darts, world);
    expect(cubes.length).toBeGreaterThan(0);
    const want = new THREE.Color("#3b82f6");
    for (const c of cubes) {
      expect(c.colour.r).toBeCloseTo(want.r, 4);
      expect(c.colour.g).toBeCloseTo(want.g, 4);
      expect(c.colour.b).toBeCloseTo(want.b, 4);
    }
  });

  it("a dart that crosses a shown hazard box throws liquid cubes at the entry point", async () => {
    const hazard: Prim = {
      id: "hz1", behaviour: "hazard", shape: "box",
      pos: [0, 0.5, 0], size: [1, 1, 2], colour: "#ff5a1f",
      hazard: { look: "lava", dps: 20, slow: 0.6, hurtsFoamers: true },
    };
    const wall = {
      id: "w1", shape: "box" as const, material: "concrete" as never,
      pos: [0, 0.5, -2] as [number, number, number], size: [1, 1, 0.5] as [number, number, number],
    };
    const level = minimalLevel({ shell: [wall], prims: [hazard] });
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const built = buildLevel(level, RAPIER, world, FAKE);
    const scene = new THREE.Scene();
    const hazards = new Hazards([hazard], scene);
    const darts = dartsRig(world);
    const debris = new DebrisSystem(RAPIER, world);
    const impacts = new DartImpacts(darts, debris, []);
    impacts.setPlainTargets(built.impacts);
    impacts.setHazards(hazards);
    let cubes: { at: THREE.Vector3; colour: THREE.Color }[] = [];
    const prev = darts.onHit;
    darts.onHit = (hit) => {
      prev(hit);
      if (cubes.length) return; // first hit only
      cubes = syncCubes(debris, 5);
    };
    // From in front, aiming at the wall behind the hazard.
    darts.fire(new THREE.Vector3(0, 0.5, 3), new THREE.Vector3(0, 0, -1), "standard");
    await waitFor(() => impacts.stats.hits === 1, darts, world);
    expect(cubes.length).toBeGreaterThan(0);
    const lava = new THREE.Color("#ff5a1f");
    for (const c of cubes) {
      expect(c.colour.r).toBeCloseTo(lava.r, 4);
      expect(c.colour.g).toBeCloseTo(lava.g, 4);
      expect(c.colour.b).toBeCloseTo(lava.b, 4);
    }
    // Cubes are thrown at the hazard's entry (front face, z around 1.0),
    // not at the wall behind it (z around -1.75).
    for (const c of cubes) {
      expect(c.at.z).toBeGreaterThan(0.5);
      expect(c.at.z).toBeLessThan(1.5);
    }
  });

  it("a voxel hit carves and throws no plain impact", async () => {
    const m = materialId("foam-orange");
    const volume = new VoxelVolume(0.1);
    volume.fillBox(0, 0, 0, 9, 9, 9, m);
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const body = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
    const collider = world.createCollider(
      RAPIER.ColliderDesc.cuboid(0.5, 0.5, 0.5).setTranslation(0.5, 0.5, 0.5),
      body,
    );
    const target: VoxelTarget = {
      volume,
      owns: (c) => c === collider,
      worldToVoxel: (v) => v.divideScalar(0.1),
      voxelToWorld: (v) => v.multiplyScalar(0.1),
    };
    const darts = dartsRig(world);
    const debris = new DebrisSystem(RAPIER, world);
    const impacts = new DartImpacts(darts, debris, [target]);
    const unique = new THREE.Color(0.91, 0.31, 0.17);
    impacts.setPlainTargets([{ owns: () => false, colour: () => unique.clone() }]);
    darts.fire(new THREE.Vector3(0.5, 0.5, 1.5), new THREE.Vector3(0, 0, -1), "standard");
    await waitFor(() => impacts.stats.hits === 1, darts, world);
    expect(impacts.stats.carves).toBe(1);
    // The carve threw material-id chunks; none of them is the unique colour.
    const col = new THREE.Color();
    for (let i = 0; i < 8; i++) {
      debris.mesh.getColorAt(i, col);
      expect(col.r).not.toBeCloseTo(unique.r, 2);
    }
  });

  it("a breakable hit is untouched (no cubes, no match)", async () => {
    const brk: Prim = {
      id: "b1", behaviour: "breakable", shape: "cylinder",
      pos: [0, 0.5, 0], size: [1, 1, 1], colour: "#332266",
      hitPoints: 30,
    };
    const level = minimalLevel({ prims: [brk] });
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const built = buildLevel(level, RAPIER, world, FAKE);
    const darts = dartsRig(world);
    const debris = new DebrisSystem(RAPIER, world);
    const impacts = new DartImpacts(darts, debris, []);
    impacts.setPlainTargets(built.impacts);
    darts.fire(new THREE.Vector3(0, 0.5, 3), new THREE.Vector3(0, 0, -1), "standard");
    await waitFor(() => impacts.stats.hits === 1, darts, world);
    // The breakable is not in the plain list, so nothing was thrown.
    expect(debris.live).toBe(0);
  });
});
