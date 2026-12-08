import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { linearColorTable, materialId } from "../../src/voxel/materials";
import { greedyMesh } from "../../src/voxel/mesher";
import type { Mesher } from "../../src/voxel/pieces";
import { DebrisSystem } from "../../src/voxel/debris";
import { DartSystem } from "../../src/weapons/darts";
import { DartImpacts, type VoxelTarget } from "../../src/weapons/impacts";
import { FoamerSystem, specFor } from "../../src/foamers/foamers";
import type { Foamer } from "../../src/foamers/foamer";
import { chooseBurstVoxels } from "../../src/foamers/head-burst";

// R5-10: a fatal headshot bursts the head instead of popping it off.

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

function coreCount(part: { volume: { chunks: Map<number, { get(x: number, y: number, z: number): number }> }; spec: { size: [number, number, number] } }) {
  const CORE = materialId("foam-core");
  let n = 0;
  const s = part.spec.size;
  for (const chunk of part.volume.chunks.values())
    for (let y = 0; y < s[1]; y++)
      for (let z = 0; z < s[2]; z++)
        for (let x = 0; x < s[0]; x++)
          if (chunk.get(x, y, z) === CORE) n++;
  return n;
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

const PLAYER = new THREE.Vector3(0, 1.6, 8);

beforeAll(async () => { await RAPIER.init(); });

describe("R5-10: the head burst (the pure choice)", () => {
  it("1. takes away the fraction, biased away from the shot", () => {
    // 4x4x4 all-solid volume, centre (2,2,2), shot travels +x (far side +x).
    const volume = { get: () => 1 };
    const size = [4, 4, 4] as [number, number, number];
    const removed = chooseBurstVoxels(volume, size, 2, 2, 2, { x: 1, y: 0, z: 0 }, 0.5);
    expect(removed.length, "about half gone").toBe(32);
    const meanX = removed.reduce((a, v) => a + v.x, 0) / removed.length;
    expect(meanX, "far side blows out more").toBeGreaterThan(2);
    // With no dir (a wear break, a blast) the choice is centred and roughly
    // half the voxels go.
    const plain = chooseBurstVoxels(volume, size, 2, 2, 2, null, 0.5);
    const meanX2 = plain.reduce((a, v) => a + v.x, 0) / plain.length;
    expect(Math.abs(meanX2 - 1.5), "no shot to bias towards").toBeLessThan(0.5);
  });
});

describe("R5-10: the head burst in the Foamer", () => {
  it("2. a dart hit that would break an F01's head leaves the head attached (20-40%)", async () => {
    const r = rig();
    const f = await make(r, "F01");
    const health = f.health;
    const head0 = f.parts.get("head")!;
    const start = head0.startVoxels;
    const c = head0.voxelToWorld(new THREE.Vector3(
      head0.spec.size[0] / 2, head0.spec.size[1] / 2, head0.spec.size[2] / 2));
    r.darts.fire(new THREE.Vector3(c.x, c.y, c.z + 1), new THREE.Vector3(0, 0, -1), "standard");
    for (let i = 0; i < 240 && f.state !== "down"; i++) tick(r, PLAYER);
    expect(f.state, "down").toBe("down");
    const head = f.parts.get("head");
    expect(head, "the head stays attached").toBeTruthy();
    const left = head!.voxelCount / start;
    expect(left, "between 20% and 40% left").toBeGreaterThanOrEqual(0.2);
    expect(left, "between 20% and 40% left").toBeLessThanOrEqual(0.4);
    expect(r.foamers.broken.length, "no pop-off piece").toBe(0);
    expect(coreCount(head!), "the hole shows a foam-core rim").toBeGreaterThan(0);
    expect(f.health, "health unspent by the burst").toBeGreaterThan(0);
    expect(f.health, "the dart's own health damage still applied").toBeLessThanOrEqual(health);
  });

  it("3. the Foamer goes down, counted once, like a PT-02 head-off", async () => {
    const r = rig();
    const f = await make(r, "F01");
    const head0 = f.parts.get("head")!;
    const c = head0.voxelToWorld(new THREE.Vector3(
      head0.spec.size[0] / 2, head0.spec.size[1] / 2, head0.spec.size[2] / 2));
    r.darts.fire(new THREE.Vector3(c.x, c.y, c.z + 1), new THREE.Vector3(0, 0, -1), "standard");
    for (let i = 0; i < 240 && f.state !== "down"; i++) tick(r, PLAYER);
    expect(f.state).toBe("down");
    expect(f.health).toBeGreaterThan(0);
    expect(r.foamers.downed.length).toBe(1);
    expect(r.foamers.stats.popped).toBe(0);
  });

  it("4. the burst throws chunks, never more than headBurst.maxChunks", async () => {
    const r = rig();
    const f = await make(r, "F01");
    const spec = specFor("F01");
    expect(spec.headBurst, "the type carries a headBurst spec").toBeTruthy();
    const head0 = f.parts.get("head")!;
    const c = head0.voxelToWorld(new THREE.Vector3(
      head0.spec.size[0] / 2, head0.spec.size[1] / 2, head0.spec.size[2] / 2));
    // Watch the debris ring: the head burst is the one call whose
    // speedShare is the data's chunkSpeed (a dart's own wound debris uses
    // the dart-speed share instead). Spy on spawn to count its chunks.
    const bursts: { voxels: number; speedShare: number }[] = [];
    const orig = r.debris.spawn.bind(r.debris);
    r.debris.spawn = (removed: { x: number; y: number; z: number; material: number }[], centre: THREE.Vector3, vs: number, toWorld: (v: THREE.Vector3) => THREE.Vector3, speedShare = 1) => {
      if (speedShare === spec.headBurst.chunkSpeed) bursts.push({ voxels: removed.length, speedShare });
      return orig(removed, centre, vs, toWorld, speedShare);
    };
    r.darts.fire(new THREE.Vector3(c.x, c.y, c.z + 1), new THREE.Vector3(0, 0, -1), "standard");
    for (let i = 0; i < 240 && f.state !== "down"; i++) tick(r, PLAYER);
    expect(bursts.length, "the head burst spawned chunks").toBeGreaterThan(0);
    // One burst call; its chunk count is min(perCarveMax, round(removed/9))
    // internally, so capping the voxel slice at maxChunks * 9 caps the
    // chunks at maxChunks.
    const chunks = bursts.reduce((a, b) => a + Math.min(14, Math.max(1, Math.round(b.voxels / 9))), 0);
    expect(chunks, "never more than maxChunks").toBeLessThanOrEqual(spec.headBurst.maxChunks);
    expect(chunks, "more than zero").toBeGreaterThan(0);
  });

  it("5. a type with headOffDowns false is unchanged: the head pops off", async () => {
    const r = rig();
    const f = await make(r, "F01");
    const spec = f.spec;
    const saved = spec.headOffDowns;
    spec.headOffDowns = false;
    try {
      f.parts.get("head")!.hp = 0;
      tick(r, PLAYER);
      expect(f.parts.has("head"), "the head came off as a piece").toBe(false);
      expect(r.foamers.broken.length, "it shed one piece").toBe(1);
      expect(f.state, "not down").not.toBe("down");
      expect(r.debris.live, "no burst chunks").toBe(0);
    } finally {
      spec.headOffDowns = saved;
    }
  });

  it("6. the head bursts once: a second wear break does not burst again", async () => {
    const r = rig();
    const f = await make(r, "F01");
    const head0 = f.parts.get("head")!;
    // Force the break through the wear check with no hit (the blast path).
    const { carveSphere } = await import("../../src/voxel/carve");
    const [sx, sy, sz] = head0.spec.size;
    carveSphere(head0.volume, sx / 2, sy / 2, sz / 2, Math.max(sx, sy, sz));
    tick(r, PLAYER);
    expect(f.state, "down").toBe("down");
    expect(f.parts.has("head"), "the head stayed").toBe(true);
    const left = f.parts.get("head")!.voxelCount;
    expect(left, "mostly burst").toBeLessThan(head0.startVoxels * 0.5);
    // The wear check is done and the Foamer is down, so the second check
    // cannot re-burst. A downed one is inert anyway.
    const liveBefore = r.debris.live;
    tick(r, PLAYER);
    tick(r, PLAYER);
    expect(r.debris.live, "no second burst").toBeLessThanOrEqual(liveBefore + 1);
  });
});

describe("R5-10 (lead): a headshot that kills by health bursts the head too", () => {
  it("an F01 on its last health, shot in the head, goes down with 20-40% of the head left", async () => {
    const r = rig();
    const f = await make(r, "F01");
    f.health = 0.5;
    const head0 = f.parts.get("head")!;
    const start = head0.startVoxels;
    const c = head0.voxelToWorld(new THREE.Vector3(
      head0.spec.size[0] / 2, head0.spec.size[1] / 2, head0.spec.size[2] / 2));
    r.darts.fire(new THREE.Vector3(c.x, c.y, c.z + 1), new THREE.Vector3(0, 0, -1), "standard");
    for (let i = 0; i < 240 && f.state !== "down"; i++) tick(r, PLAYER);
    expect(f.state).toBe("down");
    expect(f.health).toBeLessThanOrEqual(0);
    const head = f.parts.get("head");
    expect(head, "the head stays attached").toBeTruthy();
    const left = head!.voxelCount / start;
    expect(left).toBeGreaterThanOrEqual(0.2);
    expect(left).toBeLessThanOrEqual(0.4);
  });
});
