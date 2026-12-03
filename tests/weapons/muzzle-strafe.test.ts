import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { PlayerController } from "../../src/player/controller";
import type { Input } from "../../src/core/input";
import { DartSystem } from "../../src/weapons/darts";
import { Loadout, type LoadoutViewmodel } from "../../src/weapons/loadout";

// R4-03 (Paul, 2026-12-03): "When strafing side to side darts no longer
// appear to fire from the muzzle, but instead fire from the left of the
// blaster." The page's camera holds the drawn pose, which is a render frame
// behind the physics, so the muzzle read inside the fixed step was a step
// to the left of where the blaster is drawn; and a dart had none of the
// player's own velocity, so it fell behind the strafing player.
//
// This runs the page's step order (src/game/game.ts fixedStep) on a player
// strafing right at full speed: the aim read, the fire, the dart step, then
// the drawn frame. The loop draws the leftover of the fixed clock, which at
// 60 Hz is about 0: the near side of the step's interpolation.

const DT = 1 / 60;
/** What the loop hands render as alpha after a whole step at 60 Hz. */
const ALPHA = 0;
/** The card's 3 cm: the start point against the drawn muzzle. */
const START_CM = 0.03;
/** Sideways drift allowed over the dart's first 0.15 s. A dart's drag bleeds
 *  the motion it began with (0.4 a second on a standard dart), so it falls
 *  back off the muzzle by a few cm; without the player's share of its
 *  velocity it is a metre and a half back. */
const DRIFT_M = 0.1;
/** 0.15 s of flight. */
const DRIFT_STEPS = 9;
const AIM_RANGE = 50; // updateAim's open-view distance (src/weapons/aim.ts)

beforeAll(async () => {
  await RAPIER.init();
});

/** Input that holds a strafe right and the sprint key, pressing nothing. */
function strafing(): Input {
  const move = { x: 1, y: 0 };
  return {
    move: () => move,
    wasPressed: () => false,
    isDown: (a: string) => a === "sprint",
  } as unknown as Input;
}

/** The parts of the real Viewmodel the aim read uses: a fixed muzzle in
 *  camera space, below and right of the eye as the models are. */
class FakeVM implements LoadoutViewmodel {
  readonly camPoint = new THREE.Vector3(0.25, -0.15, -0.5);
  setVisible(_on: boolean): void {}
  setMods(_s: string[], _h: string[]): void {}
  muzzleCameraPoint(_i: number, out: THREE.Vector3): THREE.Vector3 {
    return out.copy(this.camPoint);
  }
  onShot = (_m: number): void => {};
}

class Rig {
  readonly world: RAPIER.World;
  readonly player: PlayerController;
  readonly camera = new THREE.PerspectiveCamera();
  readonly vm = new FakeVM();
  readonly darts: DartSystem;
  readonly muzzle = new THREE.Vector3();
  readonly dir = new THREE.Vector3();
  readonly drawnMuzzle = new THREE.Vector3();
  readonly aimPoint = new THREE.Vector3();
  /** Where the fired dart started, or null before a shot. */
  fired: THREE.Vector3 | null = null;
  private readonly eye = new THREE.Vector3();
  private readonly fwd = new THREE.Vector3();

  constructor() {
    this.world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    this.world.createCollider(
      RAPIER.ColliderDesc.cuboid(60, 0.5, 60).setTranslation(0, -0.5, 0),
    );
    this.player = new PlayerController(RAPIER, this.world, new THREE.Vector3(0, 0, 0));
    this.darts = new DartSystem(new THREE.Scene(), this.world, RAPIER, this.player.collider);
  }

  /** One frame: the fixed step, then the drawn frame. */
  frame(fire: boolean): void {
    this.player.update(DT, strafing());
    // The step's aim, from the player's own pose (the page's call).
    Loadout.aim(
      this.camera, this.world, this.player.collider,
      { eye: this.player.eye(0, this.eye), yaw: this.player.yaw, pitch: this.player.pitch },
      this.vm, 0, this.muzzle, this.dir,
    );
    // R4-03: the muzzle moves with the player, so its darts do too.
    this.darts.carry.copy(this.player.vel);
    if (fire) {
      this.darts.fire(this.muzzle, this.dir, "standard");
      this.fired = this.muzzle.clone();
    }
    this.darts.update(DT);
    this.world.step();
    this.draw();
    this.darts.syncRender(ALPHA);
  }

  /** The drawn frame: renderFrame's camera at the drawn pose, then the
   *  muzzle as the viewmodel draws it, and the aim point down the view. */
  private draw(): void {
    this.player.eye(ALPHA, this.eye);
    this.camera.position.copy(this.eye);
    this.camera.rotation.set(this.player.pitch, this.player.yaw, 0);
    this.camera.updateMatrixWorld();
    this.drawnMuzzle.copy(this.vm.camPoint);
    this.camera.localToWorld(this.drawnMuzzle);
    this.camera.getWorldDirection(this.fwd);
    this.aimPoint.copy(this.eye).addScaledVector(this.fwd, AIM_RANGE);
  }

  /** The dart as it is drawn, instance 0 of the standard darts. */
  dartDrawn(out: THREE.Vector3): THREE.Vector3 {
    const mesh = (this.darts as unknown as { meshes: Record<string, THREE.InstancedMesh> })
      .meshes.standard;
    const m = new THREE.Matrix4();
    mesh.getMatrixAt(0, m);
    m.decompose(out, new THREE.Quaternion(), new THREE.Vector3());
    return out;
  }

  /** How far sideways the dart is from the line the drawn muzzle and the aim
   *  point make, in the player's frame: the horizontal part of the dart's
   *  offset from that line, so gravity's drop does not count. */
  sideways(dart: THREE.Vector3): number {
    const line = new THREE.Vector3().subVectors(this.aimPoint, this.drawnMuzzle);
    line.y = 0;
    line.normalize();
    const off = new THREE.Vector3().subVectors(dart, this.drawnMuzzle);
    off.y = 0;
    // The 2D cross product: the offset across the line.
    return Math.abs(off.x * -line.z + off.z * line.x);
  }
}

describe("R4-03: darts leave the muzzle while strafing", () => {
  it("1. a full speed strafe fires from where the muzzle is drawn", () => {
    const rig = new Rig();
    // Up to full speed on the ground first (the controller accelerates in
    // about 0.15 s), then one shot.
    for (let i = 0; i < 40; i++) rig.frame(false);
    expect(Math.abs(rig.player.vel.x)).toBeGreaterThan(9);
    rig.frame(true);
    expect(rig.fired).not.toBeNull();
    expect(rig.fired!.distanceTo(rig.drawnMuzzle)).toBeLessThan(START_CM);
  });

  it("2. over the first 0.15 s the dart stays on the muzzle and aim line", () => {
    const rig = new Rig();
    for (let i = 0; i < 40; i++) rig.frame(false);
    rig.frame(true);
    const before = rig.player.eye(1, new THREE.Vector3()).x;
    const at = new THREE.Vector3();
    let worst = 0;
    for (let i = 0; i < DRIFT_STEPS; i++) {
      rig.frame(false);
      rig.dartDrawn(at);
      worst = Math.max(worst, rig.sideways(at));
    }
    // The player really did strafe (a dart with no share of the player's
    // velocity would be this far behind it: speed times the time).
    expect(Math.abs(rig.player.eye(1, at).x - before)).toBeGreaterThan(1.5);
    expect(worst).toBeLessThan(DRIFT_M);
  });

});
