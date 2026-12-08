import { describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { DartSystem, type DartTypeName } from "../../src/weapons/darts";
import { Blaster, resolveSpec, type BlasterControls, type DartFiring } from "../../src/weapons/blaster";
import dartTuning from "../../data/darts.json";
import blastersJson from "../../data/blasters.json";
import inputJson from "../../data/input.json";
import { linearColorTable } from "../../src/voxel/materials";
import { greedyMesh } from "../../src/voxel/mesher";
import type { Mesher } from "../../src/voxel/pieces";
import { DebrisSystem } from "../../src/voxel/debris";
import { DartImpacts, type VoxelTarget } from "../../src/weapons/impacts";
import { FoamerSystem } from "../../src/foamers/foamers";
import type { Foamer } from "../../src/foamers/foamer";
import type { FoamerPart } from "../../src/foamers/foamer-part";
import { RailSystem } from "../../src/weapons/rail";

// R5-09: B09, the railgun. It fires B07's launcher ammo as a new `rail`
// round that flies dead straight, pierces up to six Foamers, takes a heavy
// bite out of each one it passes and bores through breakable voxel walls.
// The numbers are in data/darts.json (the round and its bore) and
// data/blasters.json (the blaster).

const DT = 1 / 60;
const AIM = new THREE.Vector3(0, 0, -1);
const MUZ = Array.from({ length: 8 }, (_, i) => new THREE.Vector3(0, 1.4 - i * 0.05, -0.5));

function lcg(seed: number): () => number {
  let s = seed >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/** A DartFiring fake that records what left the muzzle. */
class FakeDarts implements DartFiring {
  readonly types: DartTypeName[] = [];
  fire(
    _o: THREE.Vector3, _d: THREE.Vector3, t: DartTypeName,
    _shot?: { explodes?: boolean } | null,
  ): void {
    this.types.push(t);
  }
  get count(): number { return this.types.length; }
}

function make(id: string, mods: string[] = []): { b: Blaster; darts: FakeDarts } {
  const darts = new FakeDarts();
  const b = new Blaster(resolveSpec(id, mods), darts, (i) => MUZ[i], lcg(7));
  return { b, darts };
}
const TAP: BlasterControls = { fireHeld: true, firePressed: true, reloadPressed: false };
const NO_FIRE: BlasterControls = { fireHeld: false, firePressed: false, reloadPressed: false };

/** An open world with a player collider to ignore and nothing else. */
function openRig() {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  const pb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200), pb,
  );
  const darts = new DartSystem(new THREE.Scene(), world, RAPIER, ignore);
  return { world, darts };
}

describe("R5-09: the rail round", () => {
  it("4. does not drop: after 1 s of flight its height is unchanged", () => {
    const r = openRig();
    const start = new THREE.Vector3(0, 1.4, 0);
    r.darts.fire(start, AIM, "rail");
    const mesh = (r.darts as unknown as { meshes: Record<string, THREE.InstancedMesh> }).meshes.rail;
    const m = new THREE.Matrix4();
    const p = new THREE.Vector3();
    for (let i = 0; i < 60; i++) {
      r.darts.update(DT);
      r.world.step();
      r.darts.syncRender();
      mesh.getMatrixAt(0, m);
      m.decompose(p, new THREE.Quaternion(), new THREE.Vector3());
      expect(p.y).toBeCloseTo(1.4, 6);
    }
    // And it is still flying, fast: 160 m/s with a little drag in a second.
    expect(r.darts.stats().flying).toBe(1);
    expect(-p.z).toBeGreaterThan(100);
    expect(dartTuning.types.rail.gravityScale).toBe(0);
    expect(dartTuning.types.rail.speed).toBe(160);
  });

  it("fires the rail round but counts as launcher ammo", () => {
    const { b, darts } = make("B09");
    b.update(DT, TAP, AIM);
    expect(darts.types[0]).toBe("rail");
    expect(b.dartType).toBe("launcher");   // the ammo name B07 shares
    expect(b.fireType).toBe("rail");       // what actually leaves
  });
});

describe("R5-09: B09 reads its card", () => {
  it("joins the order after B08 and carries the card's numbers", () => {
    expect(blastersJson.order).toEqual(
      ["B01", "B02", "B03", "B04", "B05", "B06", "B07", "B08", "B09"],
    );
    const s = resolveSpec("B09", []);
    expect(s.mode).toBe("pump");
    expect(s.dartType).toBe("launcher");
    expect(s.fireAs).toBe("rail");
    expect(s.dartsPerShot).toBe(1);
    expect(s.magSize).toBe(3);
    expect(s.primeTime).toBeCloseTo(1.1, 6);   // about 1.1 s between shots
    expect(s.reloadTime).toBeCloseTo(2.4, 6);
    expect(s.muzzles).toEqual(["muzzle_1"]);
    expect(s.explosiveEvery).toBe(0);          // no blast at the end of anything
    // A strong recoil kick, bigger than B07's.
    expect(s.motion.kick).toBeGreaterThan(resolveSpec("B07", []).motion.kick);
    // Look: B07's model for now, and Paul writes the name.
    expect(s.model).toBe("/models/blasters/B07.glb");
    expect(s.name).toBe("[Paul]");
  });

  it("needs the pump between shots: one round per pump", () => {
    const { b, darts } = make("B09");
    b.update(DT, TAP, AIM);
    expect(darts.count).toBe(1);
    for (let i = 0; i < 40; i++) b.update(DT, TAP, AIM);
    expect(darts.count).toBe(1);            // still priming
    for (let i = 0; i < 40; i++) b.update(DT, NO_FIRE, AIM);
    b.update(DT, TAP, AIM);
    expect(darts.count).toBe(2);
  });

  it("9 selects it: key 9 is bound to weapon9, after the eight that work", () => {
    expect(inputJson.keyboard.weapon9).toEqual(["Digit9"]);
    expect(inputJson.keyboard.weapon8).toEqual(["Digit8"]);
  });
});

describe("R5-09: the launcher reserve is shared with B07", () => {
  it("5. one launcher ammo box fills B09 and B07 like the other types", async () => {
    const { PickupSystem } = await import("../../src/pickups/pickups");
    const { PlayerHealth } = await import("../../src/player/health");
    const pickupData = (await import("../../data/pickups.json")).default;
    const A = pickupData.ammo;
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
    const pickups = new PickupSystem(RAPIER, world, new THREE.Scene(), new PlayerHealth());
    const b09 = new Blaster(resolveSpec("B09", []), new FakeDarts() as DartFiring, () => new THREE.Vector3());
    const b07 = new Blaster(resolveSpec("B07", []), new FakeDarts() as DartFiring, () => new THREE.Vector3());
    const b01 = new Blaster(resolveSpec("B01", []), new FakeDarts() as DartFiring, () => new THREE.Vector3());
    b09.reserve = 4; b07.reserve = 4; b01.reserve = 10;
    pickups.blasters = [b09, b07, b01];
    pickups.spawn("ammo", new THREE.Vector3(0, A.size / 2, 0), new THREE.Vector3(), "launcher", 6);
    for (let i = 0; i < 30; i++) { pickups.update(DT, new THREE.Vector3()); world.step(); }
    // Both launchers took the rounds; the Dartman (standard ammo) did not.
    expect(b09.reserve).toBe(10);
    expect(b07.reserve).toBe(10);
    expect(b01.reserve).toBe(10);
    expect(pickups.count("ammo")).toBe(0);
  });
});

// ---- the round against Foamers (real rigs, real dart system) ------------

function fakeMesher(): Mesher {
  const colors = linearColorTable();
  return { mesh: (padded) => Promise.resolve(greedyMesh(padded, colors)) };
}

/** An arena with a floor, a dart system, a debris system, a Foamer system
 *  and the rail system behind them all (so its hit runs after the Foamer
 *  system put the key on the hit). */
function railRig() {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
  const pb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200), pb,
  );
  const darts = new DartSystem(new THREE.Scene(), world, RAPIER, ignore);
  const debris = new DebrisSystem(RAPIER, world);
  const targets: VoxelTarget[] = [];
  const foamers = new FoamerSystem(RAPIER, world, fakeMesher(), debris, darts, targets);
  new DartImpacts(darts, debris, targets);
  const rail = new RailSystem(darts);
  rail.setFoamers(foamers);
  return { world, darts, debris, foamers, rail, targets };
}

const EYE = new THREE.Vector3(0, 1.6, 30);

async function settle(r: ReturnType<typeof railRig>) {
  for (const f of r.foamers.list) {
    for (const part of f.parts.values()) {
      for (;;) {
        part.mesh.update();
        if (!part.mesh.busy) break;
        await new Promise((x) => setTimeout(x, 0));
      }
    }
  }
  for (let i = 0; i < 5; i++) {
    r.darts.update(DT);
    r.foamers.update(DT, EYE);
    r.world.step();
  }
}

function fly(r: ReturnType<typeof railRig>, steps: number) {
  for (let i = 0; i < steps; i++) {
    r.darts.update(DT);
    r.foamers.update(DT, EYE);
    r.world.step();
    if (r.darts.stats().flying === 0) return;
  }
}

/** Three F01s in a row down the sight line, too healthy to die, so a pass
 *  is measured on live bodies. */
async function lineUp(r: ReturnType<typeof railRig>, n: number, spacing: number) {
  const list: Foamer[] = [];
  for (let i = 0; i < n; i++) {
    const f = r.foamers.spawn(new THREE.Vector3(0, 0, -4 - i * spacing), EYE, "F01")!;
    f.health = 1000;
    for (const part of f.parts.values()) part.hp = 9999;   // stay standing
    list.push(f);
  }
  await settle(r);
  return list;
}

/** Every voxel one part holds. */
function voxelsIn(part: FoamerPart): number {
  let n = 0;
  const [sx, sy, sz] = part.spec.size;
  for (let x = 0; x < sx; x++)
    for (let y = 0; y < sy; y++)
      for (let z = 0; z < sz; z++)
        if (part.volume.get(x, y, z) !== 0) n++;
  return n;
}

/** Every voxel a Foamer's parts hold. */
function voxelCount(f: Foamer): number {
  let n = 0;
  for (const part of f.parts.values()) n += voxelsIn(part);
  return n;
}

/** The material id at a world point inside one part (0 = gone). */
function voxelIn(part: FoamerPart, p: THREE.Vector3): number {
  const c = part.worldToVoxel(p.clone());
  const [sx, sy, sz] = part.spec.size;
  if (c.x < 0 || c.y < 0 || c.z < 0) return 0;
  if (c.x >= sx || c.y >= sy || c.z >= sz) return 0;
  return part.volume.get(Math.floor(c.x), Math.floor(c.y), Math.floor(c.z));
}

describe("R5-09: the rail round through Foamers", () => {
  it("lead: kills the Foamers it passes (they pop up close) without touching their removed bodies", async () => {
    const r = railRig();
    const three: Foamer[] = [];
    for (let i = 0; i < 3; i++) three.push(r.foamers.spawn(new THREE.Vector3(0, 0, -3 - i * 1.7), EYE, "F01")!);
    await settle(r);
    const b = new Blaster(resolveSpec("B09"), r.darts, () => new THREE.Vector3(0, 1.1, -1), lcg(5));
    b.update(DT, TAP, AIM);
    expect(() => fly(r, 60 * 3)).not.toThrow();
    for (const f of three) expect(f.health).toBeLessThanOrEqual(0);
  });

  it("1. fired along a line of three Foamers it passes through all three and damages each", async () => {
    const r = railRig();
    const three = await lineUp(r, 3, 1.7);
    // Which Foamer each hit landed on, whichever part of it it met.
    const owner = new Map<number, number>();
    three.forEach((f, i) => {
      owner.set(f.root.handle, i);
      for (const p of f.parts.values()) owner.set(p.body.handle, i);
    });
    const hits: number[] = [];
    const prev = r.darts.onHit;
    r.darts.onHit = (hit) => {
      const h = hit.collider.parent()?.handle;
      if (h !== undefined && owner.has(h)) hits.push(owner.get(h)!);
      prev(hit);
    };
    const before = three.map((f) => f.health);
    const b = new Blaster(resolveSpec("B09"), r.darts, () => new THREE.Vector3(0, 1.1, -1), lcg(5));
    b.update(DT, TAP, AIM);
    fly(r, 60 * 3);
    expect(hits).toContain(0);
    expect(hits).toContain(1);
    expect(hits).toContain(2);
    // Each took the round's damage once, and only once.
    const D = dartTuning.types.rail.damage;
    expect(three[0].health).toBeCloseTo(before[0] - D, 6);
    expect(three[1].health).toBeCloseTo(before[1] - D, 6);
    expect(three[2].health).toBeCloseTo(before[2] - D, 6);
    expect(r.rail.stats.passes).toBe(3);
    // It is still flying: the round did not stop inside the third one.
    expect(r.darts.stats().flying).toBe(1);
  });

  it("2. it carves voxels near the line in each Foamer it passed", async () => {
    const r = railRig();
    const three = await lineUp(r, 3, 1.7);
    const owner = new Map<number, number>();
    const partOf = new Map<number, FoamerPart>();
    three.forEach((f, i) => {
      owner.set(f.root.handle, i);
      for (const p of f.parts.values()) {
        owner.set(p.body.handle, i);
        partOf.set(p.body.handle, p);
      }
    });
    // The first time the round meets each Foamer: the part and the point.
    const entries: { index: number; part: FoamerPart; p: THREE.Vector3;
      dir: THREE.Vector3 }[] = [];
    const seen = new Set<number>();
    const prev = r.darts.onHit;
    r.darts.onHit = (hit) => {
      const h = hit.collider.parent()?.handle;
      if (h !== undefined && owner.has(h)) {
        const i = owner.get(h)!;
        if (!seen.has(i)) {
          seen.add(i);
          entries.push({
            index: i, part: partOf.get(h)!,
            p: hit.point.clone(), dir: hit.direction.clone(),
          });
        }
      }
      prev(hit);
    };
    const aside = r.foamers.spawn(new THREE.Vector3(3, 0, -4), EYE, "F01")!;
    aside.health = 1000;
    for (const part of aside.parts.values()) part.hp = 9999;
    await settle(r);
    const asideBefore = voxelCount(aside);
    const before = three.map(voxelCount);
    const partBefore = new Map<FoamerPart, number>();
    for (const f of three) for (const p of f.parts.values()) partBefore.set(p, voxelsIn(p));
    const b = new Blaster(resolveSpec("B09"), r.darts, () => new THREE.Vector3(0, 1.1, -1), lcg(5));
    b.update(DT, TAP, AIM);
    fly(r, 60 * 3);
    expect(entries.length, "the round met all three").toBe(3);
    for (const e of entries) {
      const f = three[e.index];
      // The part it met is holed where the line came in and along it.
      expect(voxelIn(e.part, e.p), `Foamer ${e.index} is holed at the entry`).toBe(0);
      const deep = e.p.clone().addScaledVector(e.dir, 0.3);
      expect(voxelIn(e.part, deep), `Foamer ${e.index} is holed down the line`).toBe(0);
      expect(voxelCount(f), `Foamer ${e.index} lost voxels`).toBeLessThan(before[e.index]);
      expect(voxelsIn(e.part), `Foamer ${e.index}'s part is bored`).toBeLessThan(
        partBefore.get(e.part)!,
      );
      // Bored, not erased: some of it is left.
      expect(voxelCount(f), `Foamer ${e.index} is not erased`).toBeGreaterThan(0);
    }
    // The control: a Foamer standing aside from the line lost nothing.
    expect(voxelCount(aside), "the one aside from the line is untouched")
      .toBe(asideBefore);
    expect(r.rail.stats.foamerVoxels).toBeGreaterThan(0);
  });
});

// ---- the round against voxel walls --------------------------------------

import { VoxelVolume } from "../../src/voxel/chunk";
import { materialId } from "../../src/voxel/materials";
import { VolumeMesh } from "../../src/voxel/volume-mesh";
import type { RailVoxelTarget } from "../../src/weapons/rail";

const VS = 0.2;                 // the test wall's voxel edge, metres
const WALL_FRONT = -5;          // world z of the face the round meets

/** A breakable voxel wall across the sight line, `thickness` metres deep,
 *  with its colliders built (and rebuilt as it is bored) by a VolumeMesh. */
function wallRig(thickness: number) {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
  const pb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200), pb,
  );
  const darts = new DartSystem(new THREE.Scene(), world, RAPIER, ignore);
  const debris = new DebrisSystem(RAPIER, world);
  const nx = Math.round(4 / VS), ny = Math.round(4 / VS);
  const nz = Math.max(1, Math.round(thickness / VS));
  const volume = new VoxelVolume(VS);
  volume.fillBox(0, 0, 0, nx - 1, ny - 1, nz - 1, materialId("foam-orange"));
  const mesh = new VolumeMesh(
    volume, fakeMesher(), RAPIER, world, new THREE.Vector3(-2, 0, WALL_FRONT - thickness),
  );
  const rail = new RailSystem(darts);
  rail.setVoxelTargets([mesh as unknown as RailVoxelTarget], debris);
  // The voxel on the shot line, `d` metres past the front face.
  const at = (d: number) => volume.get(
    Math.floor(2 / VS), Math.floor(1.1 / VS), Math.floor((thickness - d) / VS),
  );
  return { world, darts, debris, volume, mesh, rail, at, thickness };
}

async function pump(mesh: VolumeMesh) {
  for (let i = 0; i < 20; i++) {
    mesh.update();
    await new Promise((x) => setTimeout(x, 0));
    if (!mesh.busy) return;
  }
}

async function shootWall(r: ReturnType<typeof wallRig>, steps: number) {
  await pump(r.mesh);
  const b = new Blaster(resolveSpec("B09"), r.darts, () => new THREE.Vector3(0, 1.1, -1), lcg(5));
  b.update(DT, TAP, AIM);
  const m = new THREE.Matrix4();
  const p = new THREE.Vector3();
  const mesh = (r.darts as unknown as { meshes: Record<string, THREE.InstancedMesh> }).meshes.rail;
  let z = 0;
  for (let i = 0; i < steps; i++) {
    r.darts.update(DT);
    r.world.step();
    r.darts.syncRender();
    if (mesh.count > 0) {
      mesh.getMatrixAt(0, m);
      m.decompose(p, new THREE.Quaternion(), new THREE.Vector3());
      z = p.z;
    }
    await pump(r.mesh);
  }
  return z;
}

describe("R5-09: the rail round through voxel walls", () => {
  it("3a. into a wall thicker than boreDepth it removes voxels up to that depth and stops", async () => {
    const T = dartTuning.types.rail;
    const r = wallRig(4);
    expect(r.at(0.5)).not.toBe(0);                 // solid to start with
    const z = await shootWall(r, 60);
    expect(r.rail.stats.wallVoxels).toBeGreaterThan(0);
    // The tunnel: open along the line as far as the shot's depth.
    expect(r.at(0.3)).toBe(0);
    expect(r.at(T.boreDepth - 0.5)).toBe(0);
    // And solid again past it (the last sphere reaches boreRadius further).
    expect(r.at(T.boreDepth + T.boreRadius + 0.3)).not.toBe(0);
    // The round is spent: nothing left flying (z never went behind the wall).
    expect(r.darts.stats().flying).toBe(0);
    expect(z).toBeGreaterThan(WALL_FRONT);
  });

  it("3b. into a thin wall it bores clean through and comes out the far side", async () => {
    const r = wallRig(0.4);
    const z = await shootWall(r, 10);
    expect(r.at(0.1)).toBe(0);
    expect(r.at(0.3)).toBe(0);                     // the whole depth is open
    expect(r.rail.stats.wallVoxels).toBeGreaterThan(0);
    // It is still flying, behind the wall it came through.
    expect(r.darts.stats().flying).toBe(1);
    expect(z).toBeLessThan(WALL_FRONT - 0.4);
  });

  it("3c. the shot's voxel budget is a hard cap", async () => {
    const T = dartTuning.types.rail;
    const r = wallRig(4);
    await shootWall(r, 60);
    expect(r.rail.stats.wallVoxels).toBeLessThanOrEqual(T.boreMaxVoxels);
  });
});
