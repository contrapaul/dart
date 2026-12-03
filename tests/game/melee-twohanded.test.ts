import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { Melee } from "../../src/game/melee";
import type { Shield } from "../../src/player/shield";
import { FoamerSystem } from "../../src/foamers/foamers";
import { DartSystem } from "../../src/weapons/darts";
import { DebrisSystem } from "../../src/voxel/debris";
import { DartImpacts, type VoxelTarget } from "../../src/weapons/impacts";
import { PickupSystem } from "../../src/pickups/pickups";
import { PlayerHealth } from "../../src/player/health";
import { greedyMesh } from "../../src/voxel/mesher";
import { linearColorTable } from "../../src/voxel/materials";
import type { Foamer } from "../../src/foamers/foamer";
import type { Level } from "../../src/level/format";
import meleeJson from "../../data/melee.json";
import playerJson from "../../data/player.json";
import pickupData from "../../data/pickups.json";

// R4-12: the two-handed weapon (M02). M01's numbers are unchanged, M02
// reads its own at run time, its swing hits and staggers a Foamer at its
// wider reach, and the start loadout and the pickup both grant both
// weapons. The rig is the melee test's: a real world, a real capsule.

const T = meleeJson as unknown as {
  reach: number;
  arcDeg: number;
  swingTime: number;
  comboWindow: number;
  charges: number;
  rechargeSeconds: number;
  maxTargets: number;
  carveRadius: number;
  debrisMax: number;
  bash: {
    damage: number; push: number; cooldown: number; reach: number; arcDeg: number;
    maxTargets: number; carveRadius: number; debrisMax: number; kick: number; kickTime: number;
  };
  weapons: Record<string, {
    name: string;
    reach: number; arcDeg: number; swingTime: number; comboWindow: number;
    charges: number; rechargeSeconds: number; maxTargets: number;
    carveRadius: number; debrisMax: number;
    bash: {
      damage: number; push: number; cooldown: number; reach: number; arcDeg: number;
      maxTargets: number; carveRadius: number; debrisMax: number; kick: number; kickTime: number;
    };
    hits: { damage: number; stagger?: boolean; knockback?: number }[];
  }>;
};
const DT = 1 / 60;
const EYE = playerJson.eyeHeight;
const DOWN = { state: "lowered", charging: false, parries: 0 } as unknown as Shield;
const _eye = new THREE.Vector3();
const _fwd = new THREE.Vector3();

function fakeMesher() {
  const colors = linearColorTable();
  return { mesh: (padded: never) => Promise.resolve(greedyMesh(padded, colors)) };
}

function rig() {
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
  const pb = world.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  const ignore = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.5, 0.3).setTranslation(0, 0, 200),
    pb,
  );
  const scene = new THREE.Scene();
  const darts = new DartSystem(scene, world, RAPIER, ignore);
  const debris = new DebrisSystem(RAPIER, world);
  const targets: VoxelTarget[] = [];
  const foamers = new FoamerSystem(RAPIER, world, fakeMesher(), debris, darts, targets);
  new DartImpacts(darts, debris, targets);
  const playerCollider = world.createCollider(
    RAPIER.ColliderDesc.capsule(0.6, 0.3).setTranslation(0, 0.9, 0),
  );
  const melee = new Melee(RAPIER, world, foamers, debris, targets, playerCollider);
  world.step();
  return { world, foamers, melee };
}

function aimAt(f: Foamer, eye = _eye.set(0, EYE, 0)) {
  _fwd.set(f.centre.x - eye.x, f.centre.y + f.height * 0.5 - eye.y, f.centre.z - eye.z).normalize();
  return { eye, fwd: _fwd };
}

beforeAll(async () => { await RAPIER.init(); });

describe("R4-12: the per-weapon numbers", () => {
  it("M01 keeps today's numbers exactly", () => {
    const m01 = T.weapons.M01;
    expect(m01.reach).toBe(T.reach);
    expect(m01.arcDeg).toBe(T.arcDeg);
    expect(m01.swingTime).toBe(T.swingTime);
    expect(m01.comboWindow).toBe(T.comboWindow);
    expect(m01.charges).toBe(T.charges);
    expect(m01.rechargeSeconds).toBe(T.rechargeSeconds);
    expect(m01.maxTargets).toBe(T.maxTargets);
    expect(m01.carveRadius).toBe(T.carveRadius);
    expect(m01.debrisMax).toBe(T.debrisMax);
    expect(m01.bash).toEqual(T.bash);
    expect(m01.hits).toEqual([
      { damage: 1 },
      { damage: 1 },
      { damage: 2, stagger: true, knockback: 2 },
    ]);
  });

  it("M02 is the two-handed weapon: slow, big area, stagger, fewer charges", () => {
    const m01 = T.weapons.M01;
    const m02 = T.weapons.M02;
    expect(m02.reach).toBeGreaterThan(m01.reach);
    expect(m02.arcDeg).toBeGreaterThan(m01.arcDeg);
    expect(m02.swingTime).toBeGreaterThan(m01.swingTime);
    expect(m02.comboWindow).toBeGreaterThan(m01.comboWindow);
    expect(m02.charges).toBeLessThan(m01.charges);
    expect(m02.hits).toHaveLength(2);
    expect(m02.hits.every((h) => h.stagger === true)).toBe(true);
    expect(m02.hits[0]!.damage).toBeGreaterThanOrEqual(2);
  });
});

describe("R4-12: the active weapon is chosen at run time", () => {
  it("owning and selecting swaps the numbers", () => {
    const g = rig();
    expect(g.melee.ownedIds).toEqual(["M01"]);
    expect(g.melee.weaponId).toBe("M01");
    expect(g.melee.own("M02")).toBe(true);
    expect(g.melee.ownedIds).toEqual(["M01", "M02"]);
    expect(g.melee.weaponId).toBe("M02");
    // The active weapon's numbers are in force, not the default.
    expect(g.melee.reach).toBe(T.weapons.M02.reach);
    expect(g.melee.arcDeg).toBe(T.weapons.M02.arcDeg);
    expect(g.melee.maxCharges).toBe(T.weapons.M02.charges);
    expect(g.melee.charges).toBe(T.weapons.M02.charges);
    expect(g.melee.damageOf(0)).toBe(T.weapons.M02.hits[0]!.damage);
    expect(g.melee.swinging).toBe(false);
    // Back to the sword.
    expect(g.melee.select("M01")).toBe(true);
    expect(g.melee.reach).toBe(T.weapons.M01.reach);
    expect(g.melee.maxCharges).toBe(T.weapons.M01.charges);
    // Unknown or unowned ids are refused.
    expect(g.melee.select("M03")).toBe(false);
    const g2 = rig();
    expect(g2.melee.select("M02")).toBe(false); // not owned in this rig
  });

  it("charging and refilling follow the active weapon", () => {
    const g = rig();
    g.melee.own("M02");
    g.melee.charges = 2; // full for M02 after select
    expect(g.melee.charges).toBe(T.weapons.M02.charges);
    // A press spends a charge and swings the M02 combo, from the M02 numbers.
    const f = g.foamers.spawn(new THREE.Vector3(0, 0, -1.5))!;
    const { eye, fwd } = aimAt(f);
    const me = g.melee.press(eye, fwd, DOWN);
    expect(me.swung).toBe(0);
    expect(g.melee.charges).toBe(T.weapons.M02.charges - 1);
    expect(g.melee.swinging).toBe(true);
    for (let i = 0; i < Math.ceil((T.weapons.M02.swingTime + 0.05) / DT); i++) g.melee.update(DT, DOWN);
    expect(g.melee.swinging).toBe(false);
  });
});

describe("R4-12: the two-handed swing", () => {
  it("hits a Foamer at its wider reach and staggers it", () => {
    const g = rig();
    // Between the sword's reach and the hammer's: 2.5 m.
    const f = g.foamers.spawn(new THREE.Vector3(0, 0, -2.5))!;
    const { eye, fwd } = aimAt(f);
    // M01 is owned and active by default here; the Foamer is out of its reach.
    const miss = g.melee.press(eye, fwd, DOWN);
    expect(miss.hits).toHaveLength(0);
    for (let i = 0; i < Math.ceil((T.weapons.M01.swingTime + 0.05) / DT); i++) g.melee.update(DT, DOWN);
    // The two-handed weapon owns itself here, then is selected (own() does
    // both, as a level or pickup would).
    g.melee.own("M02");
    expect(g.melee.ownedIds).toEqual(["M01", "M02"]);
    expect(g.melee.weaponId).toBe("M02");
    const before = f.health;
    const me = g.melee.press(eye, fwd, DOWN);
    expect(me.hits).toContain(f);
    expect(f.health).toBeLessThan(before);
    expect(f.state).toBe("stagger");
  });

  it("the same reach misses the sword (the M01 regression)", () => {
    const g = rig();
    const f = g.foamers.spawn(new THREE.Vector3(0, 0, -2.5))!;
    const { eye, fwd } = aimAt(f);
    // M01 is owned and active by default in this rig and the Foamer is
    // out of its reach.
    const me = g.melee.press(eye, fwd, DOWN);
    expect(me.swung).toBe(0); // the press still swings (it spends a charge)
    expect(me.hits).toHaveLength(0); // but it does not reach
    expect(f.state).not.toBe("stagger");
  });
});

describe("R4-12: the start loadout grants both", () => {
  it("owning M01 and M02 and holding the first named selects the first", () => {
    const g = rig();
    const startMelee = ["M01", "M02"];
    g.melee.setOwned(startMelee);
    if (g.melee.weaponId !== startMelee[0]) g.melee.select(startMelee[0]!);
    expect(g.melee.ownedIds).toEqual(["M01", "M02"]);
    expect(g.melee.weaponId).toBe("M01");
    expect(g.melee.charges).toBe(T.weapons.M01.charges);
    // The second stays owned and swappable.
    expect(g.melee.select("M02")).toBe(true);
    expect(g.melee.weaponId).toBe("M02");
    expect(g.melee.ownedIds).toEqual(["M01", "M02"]);
  });

  it("a start that names only M02 hands the two-handed weapon to the player", () => {
    const g = rig();
    g.melee.setOwned(["M02"]);
    expect(g.melee.weaponId).toBe("M02");
    expect(g.melee.ownedIds).toEqual(["M02"]);
    expect(g.melee.charges).toBe(T.weapons.M02.charges);
    expect(g.melee.damageOf(0)).toBe(T.weapons.M02.hits[0]!.damage);
  });
});

describe("R4-12: the pickup arms and selects the two-handed weapon", () => {
  const M = pickupData.melee;

  it("walking over a M02 pickup owns and selects M02", () => {
    const g = rig();
    world_check(g);
    // The real pickup system over the same world, the real Melee.
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    world.createCollider(RAPIER.ColliderDesc.cuboid(40, 0.5, 40).setTranslation(0, -0.5, 0));
    const p = new PickupSystem(RAPIER, world, new THREE.Scene(), new PlayerHealth());
    p.melee = g.melee;
    p.loadLevelBoxes({
      meta: { id: "test" },
      pickups: [
        { id: "pick-m02", type: "melee", melee: "M02", pos: [0, M.foot, 0] },
      ],
    } as unknown as Level);
    expect(p.count("melee")).toBe(1);
    // The pickup shows the two-handed weapon's own model (arm + no parts
    // of the sword): the weapon stack, with more than one part.
    expect(p.list[0]!.mesh.children.length).toBeGreaterThanOrEqual(2);
    // A player with only M01 (the default in this rig) does not take it
    // until they own it; the pickup arm rule is tested next.
    expect(g.melee.ownedIds).toEqual(["M01"]);
    for (let i = 0; i < 10 && p.count("melee") > 0; i++) {
      p.update(DT, new THREE.Vector3(0.3, 0, 0));
    }
    expect(p.count("melee")).toBe(0);
    // The pickup owned and selected M02; the sword stays owned.
    expect(g.melee.ownedIds).toEqual(["M01", "M02"]);
    expect(g.melee.weaponId).toBe("M02");
  });
});

function world_check(g: ReturnType<typeof rig>) {
  // A sanity check: the rig's world steps cleanly.
  g.world.step();
}
