import { describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { DartSystem, type DartTypeName } from "../../src/weapons/darts";
import { Blaster, resolveSpec, type BlasterControls, type DartFiring } from "../../src/weapons/blaster";
import dartTuning from "../../data/darts.json";
import blastersJson from "../../data/blasters.json";
import inputJson from "../../data/input.json";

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
