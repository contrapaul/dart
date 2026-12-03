// R4-10c: soft foam blobs for a blast. One InstancedMesh for all blasts,
// capped by fx.maxLive * fx.blobs.count. Each blast owns `blobs.count`
// instances that pop out fast, swell, then shrink to nothing over
// blobs.durationSeconds (scale-shrink stands in for the fade: one mesh,
// no per-instance opacity). Deterministic directions from a hash, no
// Math.random.
import * as THREE from "three";

export interface BlobLook {
  readonly count: number;
  readonly durationSeconds: number;
  readonly speed: number;
  readonly sizeStart: number;
  readonly sizePeak: number;
  readonly color: string;
  readonly accentColor: string;
  readonly accentCount: number;
}

export interface BlobFxLook {
  readonly maxLive: number;
  readonly blobs: BlobLook;
}

interface BlobSlot {
  age: number;
  radius: number;
  point: THREE.Vector3;
  seed: number;
  active: boolean;
}

function hashDir(seed: number, i: number, out: THREE.Vector3): THREE.Vector3 {
  // Deterministic pseudo-random unit vector (no Math.random).
  let h = (seed * 73856093) ^ (i * 19349663) ^ 0x9e3779b9;
  h = Math.imul(h ^ (h >>> 13), 1274126177);
  const a = (h >>> 8) / 16777216 * Math.PI * 2;
  const b = (h >>> 16) / 65536;
  const up = b - 0.5;
  const flat = Math.sqrt(Math.max(0, 1 - up * up));
  out.set(Math.cos(a) * flat, up + 0.4, Math.sin(a) * flat).normalize();
  return out;
}

export class BlastBlobs {
  readonly mesh: THREE.InstancedMesh;
  private readonly slots: BlobSlot[];
  private liveCount = 0;
  private seedCounter = 1;
  private readonly _pos = new THREE.Vector3();
  private readonly _mat = new THREE.Matrix4();
  private readonly _quat = new THREE.Quaternion();
  private readonly _scale = new THREE.Vector3();

  constructor(scene: THREE.Scene, fx: BlobFxLook) {
    const per = fx.blobs.count;
    const max = fx.maxLive * per;
    const geometry = new THREE.SphereGeometry(1, 10, 8);
    const material = new THREE.MeshBasicMaterial({
      color: 0xffffff,
      transparent: true,
      opacity: 0.92,
      depthWrite: false,
    });
    this.mesh = new THREE.InstancedMesh(geometry, material, max);
    this.mesh.castShadow = false;
    this.mesh.receiveShadow = false;
    this.mesh.renderOrder = 3;
    this.mesh.frustumCulled = false;
    const cream = new THREE.Color(fx.blobs.color);
    const accent = new THREE.Color(fx.blobs.accentColor);
    for (let s = 0; s < fx.maxLive; s++) {
      for (let i = 0; i < per; i++) {
        this.mesh.setColorAt(s * per + i, i < fx.blobs.accentCount ? accent : cream);
        this.mesh.setMatrixAt(s * per + i, this._mat.makeScale(0, 0, 0));
      }
    }
    if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true;
    this.slots = Array.from({ length: fx.maxLive }, () => ({
      age: 0, radius: 0, point: new THREE.Vector3(), seed: 0, active: false,
    }));
    scene.add(this.mesh);
  }

  /** Show blobs for one blast at a world point. */
  spawn(point: THREE.Vector3, radius: number, maxLive: number): void {
    const slot = this.pickSlot(maxLive);
    slot.age = 0;
    slot.radius = radius;
    slot.point.copy(point);
    slot.seed = this.seedCounter++;
    slot.active = true;
  }

  private pickSlot(maxLive: number): BlobSlot {
    if (this.liveCount < maxLive) {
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

  get live(): number {
    return this.liveCount;
  }

  update(dt: number, fx: BlobFxLook): void {
    const per = fx.blobs.count;
    const look = fx.blobs;
    for (let s = 0; s < this.slots.length; s++) {
      const slot = this.slots[s]!;
      if (!slot.active) continue;
      slot.age += dt;
      if (slot.age >= look.durationSeconds) {
        slot.active = false;
        this.liveCount--;
        for (let i = 0; i < per; i++)
          this.mesh.setMatrixAt(s * per + i, this._mat.makeScale(0, 0, 0));
        continue;
      }
      const t = slot.age / look.durationSeconds;
      const dist = look.speed * t * (1 + slot.radius * 0.25);
      const grow = Math.min(1, t / 0.35);
      const shrink = t > 0.35 ? 1 - (t - 0.35) / 0.65 : 1;
      const size = THREE.MathUtils.lerp(look.sizeStart, look.sizePeak, grow) * shrink;
      for (let i = 0; i < per; i++) {
        hashDir(slot.seed, i, this._pos);
        this._pos.multiplyScalar(dist).add(slot.point);
        this._scale.setScalar(Math.max(0.0001, size));
        this._mat.compose(this._pos, this._quat, this._scale);
        this.mesh.setMatrixAt(s * per + i, this._mat);
      }
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}
