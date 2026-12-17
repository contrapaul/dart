/** Blown apart and knocked back (Paul, 2026-12-17): a big hit takes the part
 *  it lands on and leaves the rest limp, and a hard hit that does not kill
 *  shoves a Foamer back a little.
 */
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
import { Foamer } from "../../src/foamers/foamer";
import { FoamerPart } from "../../src/foamers/foamer-part";

const DT = 1 / 60;

function fakeMesher(): Mesher {
  const colors = linearColorTable();
  return { mesh: (padded) => Promise.resolve(greedyMesh(padded, colors)) };
}
/** Let a pending remesh resolve, then step once more. */
async function settle(mesh: { update(): void; busy: boolean }, world: RAPIER.World) {
  while (true) {
    mesh.update();
    if (!mesh.busy) break;
    await new Promise((r) => setTimeout(r, 0));
  }
  world.step();
}
/** Mesh every part once, so a dart can find (and carve) each part. */
async function settleAll(r: R, f: Foamer) {
  for (const part of f.parts.values()) await settle(part.mesh, r.world);
}
type R = { world: RAPIER.World; darts: DartSystem; foamers: FoamerSystem; targets: VoxelTarget[]; debris: DebrisSystem };
function rig(): R {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
  const body = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200), body);
  const darts = new DartSystem(new THREE.Scene(), world, RAPIER, ignore);
  const debris = new DebrisSystem(RAPIER, world);
  const targets: VoxelTarget[] = [];
  const foamers = new FoamerSystem(RAPIER, world, fakeMesher(), debris, darts, targets);
  new DartImpacts(darts, debris, targets);
  foamers.spawnCount = 0; // no replacements: each test counts its own
  world.step();
  return { world, darts, foamers, targets, debris };
}
function tick(r: R, player: THREE.Vector3, dt = DT) {
  r.darts.update(dt);
  r.foamers.update(dt, player);
  r.world.step();
}
/** The part's box centre in world space, from its live body. */
function centreOf(part: FoamerPart) {
  return part.voxelToWorld(new THREE.Vector3(
    part.spec.size[0] / 2, part.spec.size[1] / 2, part.spec.size[2] / 2));
}
beforeAll(async () => { await RAPIER.init(); });

const PLAYER = new THREE.Vector3(0, 1.6, 30);
async function spawn(r: R, type: string, at = new THREE.Vector3()) {
  const f = r.foamers.spawn(at, undefined, type)!;
  r.world.step();
  await settleAll(r, f);
  tick(r, PLAYER);
  return f;
}
/** A blast through the private finish, at an impact: the shot's way is -z. */
function blast(r: R, f: Foamer, part: string, impact: number) {
  const p = f.parts.get(part)!;
  const c = centreOf(p);
  c.z += p.spec.size[2] * p.volume.voxelSize * 0.45;
  (r.foamers as unknown as {
    blowApart(f: Foamer, at: THREE.Vector3, dir: THREE.Vector3, base: number, impact: number): void;
  }).blowApart(f, c, new THREE.Vector3(0, 0, -1), 0.35, impact);
}
const names = (f: Foamer) => [...f.parts.keys()];
const voxels = (f: Foamer) => [...f.parts.values()].reduce((n, p) => n + p.voxelCount, 0);

describe("a localized blast", () => {
  it("takes the head and leaves the rest whole and limp", async () => {
    const r = rig(), f = await spawn(r, "F07");
    blast(r, f, "head", 1);
    expect(f.state).toBe("down");
    expect(r.foamers.stats.popped).toBe(0);
    expect(names(f)).not.toContain("head");
    for (const id of ["body", "armL", "legL", "legR"]) expect(names(f)).toContain(id);
    // Everything left is still one jointed body.
    expect(f.ragdoll.length).toBe(f.parts.size - 1);
  });

  it("through the middle drops the legs and throws the top off them", async () => {
    const r = rig(), f = await spawn(r, "F07");
    const before = voxels(f);
    blast(r, f, "body", 3);
    expect(f.state).toBe("down");
    expect(f.parts.size - f.ragdoll.length, "more than one loose group").toBeGreaterThan(1);
    expect(voxels(f)).toBeLessThan(before * 0.7);
    expect(voxels(f)).toBeGreaterThan(before * 0.2);
    for (let i = 0; i < 90; i++) tick(r, PLAYER);
    const at = [...f.parts.values()].map((p) => centreOf(p).setY(0));
    const spread = Math.max(...at.flatMap((a) => at.map((b) => a.distanceTo(b))));
    expect(spread, "the pieces land apart").toBeGreaterThan(1.5);
  });

  it("takes more the harder it is, and cleans up every body it made", async () => {
    const r = rig();
    const bodies = r.world.bodies.len();
    const left: number[] = [];
    for (const impact of [0.5, 2, 3.5]) {
      const f = await spawn(r, "F02");
      const before = voxels(f);
      blast(r, f, "body", impact);
      left.push(voxels(f) / before);
      for (let i = 0; i < 900 && r.foamers.downed.includes(f); i++) tick(r, PLAYER);
      expect(r.foamers.downed).not.toContain(f);
      expect(r.targets).toHaveLength(0);
    }
    expect(left[1]).toBeLessThan(left[0]!);
    expect(left[2]).toBeLessThan(left[1]!);
    for (let i = 0; i < 1200 && r.debris.live > 0; i++) { r.debris.update(DT); tick(r, PLAYER); }
    expect(r.world.bodies.len() - r.debris.live).toBe(bodies);
  });
});

describe("knocked back by darts", () => {
  /** How far one shot moves it, next to the same Foamer not shot. */
  const shove = async (type: string, dart: "standard" | "mega" | "slug") => {
    const run = async (shoot: boolean) => {
      const r = rig(), f = await spawn(r, type);
      f.health = 1000;
      const from = centreOf(f.parts.get("body")!);
      if (shoot) r.darts.fire(from.add(new THREE.Vector3(0, 0, 1.2)), new THREE.Vector3(0, 0, -1), dart);
      for (let i = 0; i < 60; i++) tick(r, PLAYER);
      return f.centre.z;
    };
    return (await run(false)) - (await run(true));
  };

  it("a heavy dart moves an F01 back a little, a standard one does not push it", async () => {
    const heavy = await shove("F01", "slug"), light = await shove("F01", "standard");
    expect(heavy).toBeGreaterThan(0.15);
    expect(heavy).toBeLessThan(1);
    expect(light).toBeLessThan(heavy / 2);
  });

  it("a Heavy barely moves, and a wall behind stops the slide", async () => {
    expect(await shove("F11", "slug")).toBeLessThan((await shove("F01", "slug")) * 0.7);
    const r = rig(), f = await spawn(r, "F01");
    r.world.createCollider(RAPIER.ColliderDesc.cuboid(5, 3, 0.2).setTranslation(0, 3, -0.8));
    r.world.step();
    f.health = 1000;
    for (let n = 0; n < 4; n++) {
      r.darts.fire(centreOf(f.parts.get("body")!).add(new THREE.Vector3(0, 0, 1.2)), new THREE.Vector3(0, 0, -1), "slug");
      for (let i = 0; i < 15; i++) tick(r, PLAYER);
      expect(f.centre.z).toBeGreaterThan(-0.6);
    }
  });
});

describe("one dart, one hit", () => {
  it("a dart hurts a Foamer once, however it bounces about in the hole it made", async () => {
    for (const type of ["F01", "F02", "F05", "F07"]) {
      for (const dart of ["standard", "slug", "ball"] as const) {
        const r = rig(), f = await spawn(r, type);
        f.health = 1000;
        const body = f.parts.get("body")!;
        let touched = 0, hurt = 0;
        const onHit = r.darts.onHit;
        r.darts.onHit = (h) => {
          const before = f.health;
          onHit(h);
          if (h.foamerKey !== null) touched++;
          if (f.health < before) hurt++;
        };
        r.darts.fire(centreOf(body).add(new THREE.Vector3(0, 0, 1.2)), new THREE.Vector3(0, 0, -1), dart);
        for (let i = 0; i < 90; i++) tick(r, PLAYER);
        expect(touched, `${dart} met ${type}`).toBeGreaterThan(0);
        expect(hurt, `${dart} on ${type}`).toBe(1);
      }
    }
  });

  it("a second dart from the same slot still hurts it, and so does every dart of a spread", async () => {
    const r = rig(), f = await spawn(r, "F07");
    f.health = 1000;
    const shot = () => r.darts.fire(centreOf(f.parts.get("body")!).add(new THREE.Vector3(0, 0, 1.2)), new THREE.Vector3(0, 0, -1), "standard");
    shot();
    for (let i = 0; i < 30; i++) tick(r, PLAYER);
    const one = 1000 - f.health;
    for (let n = 0; n < 4; n++) shot();
    for (let i = 0; i < 30; i++) tick(r, PLAYER);
    expect(one).toBeGreaterThan(0);
    expect(1000 - f.health).toBeCloseTo(one * 5, 5);
  });
});
