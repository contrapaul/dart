// R4-10b and R4-10c: the blast effect, one pool per page. spawn(point,
// radius) shows a small sharp core flash, a flat expanding ring and a burst
// of foam blobs, sized by the explosion's fxRadius, and lights the nearby
// walls with one of `fx.maxLights` pooled point lights (no shadows, always
// on, dark when idle). When the pool is full the oldest slot is reused.
// Replaces the flash-and-puff of FX-01.
import * as THREE from "three";
import fxJson from "../../data/explosion.json";
import { sampleCurve, type CurveSample } from "./blast-curve";
import { buildBlastRing } from "./blast-ring";
import { BlastBlobs } from "./blast-blobs";

const FX = fxJson.fx;

interface Slot {
  flash: THREE.Mesh<THREE.SphereGeometry, THREE.MeshBasicMaterial>;
  ring: THREE.Mesh<THREE.RingGeometry, THREE.MeshBasicMaterial>;
  age: number;
  radius: number;
  active: boolean;
}

export class BlastFx {
  readonly group = new THREE.Group();

  private readonly slots: Slot[] = [];
  private readonly blobs: BlastBlobs;
  private readonly lights: THREE.PointLight[] = [];
  private readonly _curve: CurveSample = { scale: 0, opacity: 0 };
  private liveCount = 0;

  constructor(scene: THREE.Scene) {
    const flashGeometry = new THREE.SphereGeometry(1, 16, 12);
    for (let i = 0; i < FX.maxLive; i++) {
      // A sharp core: no soft edge, additive blend.
      const flash = new THREE.Mesh(
        flashGeometry,
        new THREE.MeshBasicMaterial({
          color: FX.flash.color,
          transparent: true,
          opacity: 0,
          depthWrite: false,
          blending: THREE.AdditiveBlending,
        }),
      );
      flash.castShadow = false;
      flash.receiveShadow = false;
      flash.visible = false;
      flash.renderOrder = 1;
      const ringMesh = buildBlastRing(FX.ring.color);
      ringMesh.mesh.renderOrder = 2;
      this.group.add(flash, ringMesh.mesh);
      this.slots.push({ flash, ring: ringMesh.mesh, age: 0, radius: 0, active: false });
    }
    this.blobs = new BlastBlobs(scene, FX);
    // Pooled light kiss: never more than fx.maxLights, no shadows.
    for (let i = 0; i < FX.maxLights; i++) {
      const light = new THREE.PointLight(FX.lights.color, 0, FX.lights.range, 2);
      light.castShadow = false;
      // Always on, at intensity 0 when idle: switching a light's visible
      // changes the scene's light count, which recompiles every lit
      // material (a stutter on the first blast). Review at merge.
      scene.add(light);
      this.lights.push(light);
    }
    scene.add(this.group);
  }

  /** Live blasts in the pool. Never more than FX.maxLive. */
  get live(): number {
    return this.liveCount;
  }

  /** Show one blast at a world point, scaled by radius in metres. */
  spawn(point: THREE.Vector3, radius: number): void {
    const slot = this.pickSlot();
    slot.age = 0;
    slot.radius = radius;
    slot.active = true;
    slot.flash.position.copy(point);
    slot.ring.position.copy(point);
    slot.flash.scale.setScalar(radius * FX.flash.scaleStart);
    slot.ring.scale.setScalar(radius * FX.ring.scaleStart);
    slot.flash.material.opacity = FX.flash.opacityStart;
    slot.ring.material.opacity = FX.ring.opacityStart;
    slot.flash.visible = true;
    slot.ring.visible = true;
    this.blobs.spawn(point, radius, FX.maxLive);
    // Wake the newest blasts' lights; update() fades them out.
    this.syncLights();
  }

  /** Advance every live blast by dt seconds. The page calls this from its
   *  render hook, so the effect follows frame time and freezes when paused. */
  update(dt: number): void {
    this.blobs.update(dt, FX);
    for (const slot of this.slots) {
      if (!slot.active) continue;
      slot.age += dt;

      const flash = sampleCurve(FX.flash, slot.age, slot.radius, this._curve);
      if (slot.age >= FX.flash.durationSeconds) {
        slot.flash.visible = false;
      } else {
        slot.flash.visible = true;
        slot.flash.scale.setScalar(flash.scale);
        slot.flash.material.opacity = flash.opacity;
      }

      const ring = sampleCurve(FX.ring, slot.age, slot.radius, this._curve);
      if (slot.age >= FX.ring.durationSeconds) {
        slot.ring.visible = false;
        slot.active = false;
        this.liveCount--;
      } else {
        slot.ring.visible = true;
        slot.ring.scale.setScalar(ring.scale);
        slot.ring.material.opacity = ring.opacity;
      }
    }
    this.syncLights();
  }

  /** Flash the newest live blasts with the pooled lights, fading over the flash's duration. */
  private syncLights(): void {
    if (!this.lights.length) return;
    const live = this.slots.filter((s) => s.active).sort((a, b) => a.age - b.age);
    for (let i = 0; i < this.lights.length; i++) {
      const light = this.lights[i]!;
      const slot = live[i];
      if (!slot || slot.age >= FX.flash.durationSeconds) {
        light.intensity = 0;
        continue;
      }
      const t = slot.age / FX.flash.durationSeconds;
      light.position.copy(slot.flash.position);
      light.intensity = FX.lights.intensity * (1 - t);
    }
  }

  /** The first free slot, or the oldest live slot when the pool is full. */
  private pickSlot(): Slot {
    if (this.liveCount < FX.maxLive) {
      for (const slot of this.slots) {
        if (!slot.active) {
          this.liveCount++;
          return slot;
        }
      }
    }
    let oldest = this.slots[0]!;
    for (const slot of this.slots) {
      if (slot.active && slot.age > oldest.age) oldest = slot;
    }
    return oldest;
  }
}
