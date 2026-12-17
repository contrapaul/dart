import * as THREE from "three";
import type RAPIER from "@dimforge/rapier3d-compat";
import { DEBRIS_GROUPS, type Rapier } from "../physics/world";
import { linearColorTable } from "./materials";
import type { RemovedVoxel } from "./carve";
import { createFoamMaterial } from "../render/foam-material";
import renderJson from "../../data/render.json";
import tuning from "../../data/destruction.json";

// Foam chunks thrown out by carving. A fixed ring of slots: when it is full,
// the oldest chunk is reused, so the count never exceeds debris.max.
// Chunks live for `lifetime` seconds, shrink away over `fadeTime`, then free.

const T = tuning.debris;
const LAND = T.landing;

/** Paul, 2026-12-03: what a debris landing sounds as, by the chunk's size,
 *  or "scatter" for many landing at once. */
export type DebrisLand = "small" | "medium" | "big" | "scatter";

interface Slot {
  body: RAPIER.RigidBody | null;
  /** The body's one collider, for `owns` (null when the slot is free). */
  collider: RAPIER.Collider | null;
  age: number;
  size: number;
  /** Seconds this chunk lasts (the ring's lifetime unless the caller gave one). */
  life: number;
  /** Pose before the last step, for render interpolation. */
  prevT: THREE.Vector3;
  prevQ: THREE.Quaternion;
  /** Vertical speed at the last step, to see a fall stopped. */
  vy: number;
  /** Landed once already: a chunk sounds one landing, not every bounce. */
  landed: boolean;
}

export class DebrisSystem {
  readonly mesh: THREE.InstancedMesh;
  private slots: Slot[];
  private next = 0;
  private colors = linearColorTable();
  private color = new THREE.Color();
  private m4 = new THREE.Matrix4();
  private q = new THREE.Quaternion();
  private qNow = new THREE.Quaternion();
  private p = new THREE.Vector3();
  private s = new THREE.Vector3();

  /** `lifetime` is the seconds a new chunk lasts; a page may change it live
   *  (the Debris setting). The cap is fixed for the system's life. */
  constructor(
    private rapier: Rapier, private world: RAPIER.World, cap = T.max,
    public lifetime: number = T.lifetime,
  ) {
    this.slots = Array.from({ length: cap }, () => ({ body: null, collider: null, age: 0, size: 0, life: lifetime, prevT: new THREE.Vector3(), prevQ: new THREE.Quaternion(), vy: 0, landed: false }));
    this.mesh = new THREE.InstancedMesh(
      new THREE.BoxGeometry(1, 1, 1),
      createFoamMaterial({ cellsPerUnit: renderJson.foam.poreCellsPerVoxel, wrapCells: 0 }),
      cap,
    );
    this.mesh.castShadow = true;
    this.mesh.frustumCulled = false;
    this.m4.makeScale(0, 0, 0);
    for (let i = 0; i < cap; i++) {
      this.mesh.setMatrixAt(i, this.m4);
      this.mesh.setColorAt(i, this.color.setRGB(1, 1, 1));
    }
  }

  /** Paul, 2026-12-03: debris hitting the ground, for its landing sound
   *  (data/destruction.json debris.landing). At most one call a step, and
   *  none within minGapSeconds of the last. */
  onLand: (kind: DebrisLand, at: THREE.Vector3) => void = () => {};
  private sinceLand = Infinity;
  private landAt = new THREE.Vector3();

  get live() {
    let n = 0;
    for (const s of this.slots) if (s.body) n++;
    return n;
  }

  /**
   * Spawn chunks for a carve. Positions are in the volume's voxel space;
   * toWorld maps a voxel-space point to world space. PT-03: speedShare
   * multiplies the launch speed, so a big impact throws its foam harder
   * (the ring cap stays the cap). Returns how many chunks it threw.
   */
  spawn(
    removed: RemovedVoxel[],
    centre: THREE.Vector3,
    voxelSize: number,
    toWorld: (v: THREE.Vector3) => THREE.Vector3,
    speedShare = 1,
  ): number {
    if (removed.length === 0) return 0;
    const count = Math.min(T.perCarveMax, Math.max(1, Math.round(removed.length / T.voxelsPerPiece ** 2)));
    const size = voxelSize * T.voxelsPerPiece * 0.6;
    const c = toWorld(centre.clone());
    for (let n = 0; n < count; n++) {
      const v = removed[Math.floor((n / count) * removed.length)];
      const pos = toWorld(new THREE.Vector3(v.x + 0.5, v.y + 0.5, v.z + 0.5));
      const dir = pos.clone().sub(c);
      if (dir.lengthSq() < 1e-6) dir.set(Math.random() - 0.5, 1, Math.random() - 0.5);
      dir.normalize();
      const speed = (T.minSpeed + Math.random() * (T.maxSpeed - T.minSpeed)) * speedShare;
      this.add(pos, dir.multiplyScalar(speed).setY(dir.y + T.upBoost), size, v.material);
    }
    return count;
  }

  /** GAME-10a: a burst of loose foam chunks at a world point (a foam ball
   *  breaking up). Not tied to a carve: the chunk count is asked for.
   *  PT-03: speedShare multiplies the launch speed (a pop's burst, harder
   *  the bigger the impact). */
  burst(at: THREE.Vector3, count: number, size: number, mat: number, speedShare = 1) {
    for (let n = 0; n < count; n++) {
      const dir = new THREE.Vector3(
        Math.random() - 0.5, 1 + Math.random(), Math.random() - 0.5,
      ).normalize();
      const speed = (T.minSpeed + Math.random() * (T.maxSpeed - T.minSpeed)) * speedShare;
      this.add(at, dir.multiplyScalar(speed).setY(dir.y * speed), size, mat);
    }
  }

  /** R4-20: raw-colour impact cubes. Same ring, cap and fade as every other
   *  chunk; the colour is a THREE.Color in linear space (not a voxel material id). */
  sprayImpact(at: THREE.Vector3, normal: THREE.Vector3, colour: THREE.Color,
    count: number, size: number, speedShare = 1, life = this.lifetime) {
    const n = normal.clone().normalize();
    for (let k = 0; k < count; k++) {
      const dir = new THREE.Vector3(
        n.x + (Math.random() - 0.5) * 0.8,
        n.y + Math.random() * 0.6 + 0.4,
        n.z + (Math.random() - 0.5) * 0.8,
      ).normalize();
      const speed = (T.minSpeed + Math.random() * (T.maxSpeed - T.minSpeed)) * speedShare;
      this.add(at, dir.multiplyScalar(speed).setY(dir.y + T.upBoost), size, colour, life);
      // A dart's few impact cubes make no landing sound (they come with
      // every hit; a firehose would tick without end).
      this.slots[(this.next + this.slots.length - 1) % this.slots.length]!.landed = true;
    }
  }

  /** ENV-05: one loose chunk with a velocity the caller picked (a barrel's
   *  leak spray), so a seeded caller can aim it. The same ring slots and
   *  the same hard cap as every other chunk; the colour is a material id.
   *  FX-spurt: `life` is this chunk's own seconds (a quick spurt leaves
   *  early); without one it lasts the ring's lifetime. */
  sprayCube(at: THREE.Vector3, vel: THREE.Vector3, size: number, mat: number, life = this.lifetime) {
    this.add(at, vel, size, mat, life);
  }

  /** True when `c` is one of the live chunks. Compares objects only, so it
   *  is safe on a collider another hit handler already removed. */
  owns(c: RAPIER.Collider): boolean {
    for (const s of this.slots) if (s.collider === c) return true;
    return false;
  }

  /** Fixed step, before world.step(): age chunks and free the expired ones. */
  update(dt: number) {
    let landed = 0;
    let biggest = 0;
    this.sinceLand += dt;
    for (const s of this.slots) {
      if (!s.body) continue;
      const t = s.body.translation();
      const r = s.body.rotation();
      s.prevT.set(t.x, t.y, t.z);
      s.prevQ.set(r.x, r.y, r.z, r.w);
      // A fall stopped: it was going down fast and something took most of
      // that away in one step.
      const vy = s.body.linvel().y;
      if (!s.landed && s.vy < -LAND.minSpeed && vy - s.vy > LAND.minSpeed / 2) {
        s.landed = true;
        if (landed === 0) this.landAt.set(t.x, t.y, t.z);
        landed++;
        biggest = Math.max(biggest, s.size);
      }
      s.vy = vy;
      s.age += dt;
      if (s.age >= s.life) this.free(s);
    }
    if (landed > 0 && this.sinceLand >= LAND.minGapSeconds) {
      this.sinceLand = 0;
      this.onLand(
        landed >= LAND.scatterCount ? "scatter"
          : biggest >= LAND.bigSize ? "big"
            : biggest >= LAND.mediumSize ? "medium" : "small",
        this.landAt,
      );
    }
  }

  /** Render frame: copy body transforms into the instanced mesh, alpha (0
   *  to 1) of the way from the pose before the last step to the current. */
  syncRender(alpha = 1) {
    for (let i = 0; i < this.slots.length; i++) {
      const s = this.slots[i];
      if (!s.body) continue;
      const t = s.body.translation();
      const r = s.body.rotation();
      const k = s.size * Math.min(1, (s.life - s.age) / T.fadeTime);
      this.p.set(t.x, t.y, t.z).sub(s.prevT).multiplyScalar(alpha).add(s.prevT);
      this.q.copy(s.prevQ).slerp(this.qNow.set(r.x, r.y, r.z, r.w), alpha);
      this.m4.compose(this.p, this.q, this.s.setScalar(k));
      this.mesh.setMatrixAt(i, this.m4);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }

  private add(pos: THREE.Vector3, vel: THREE.Vector3, size: number, mat: number | THREE.Color, life = this.lifetime) {
    const i = this.next;
    this.next = (this.next + 1) % this.slots.length;
    const s = this.slots[i];
    if (s.body) this.free(s);
    s.body = this.world.createRigidBody(
      this.rapier.RigidBodyDesc.dynamic()
        .setTranslation(pos.x, pos.y, pos.z)
        .setLinvel(vel.x, vel.y, vel.z)
        .setAngvel({ x: (Math.random() - 0.5) * 12, y: (Math.random() - 0.5) * 12, z: (Math.random() - 0.5) * 12 }),
    );
    s.collider = this.world.createCollider(
      this.rapier.ColliderDesc.cuboid(size / 2, size / 2, size / 2)
        .setDensity(T.density)
        .setRestitution(T.restitution)
        .setFriction(T.friction)
        .setCollisionGroups(DEBRIS_GROUPS),
      s.body,
    );
    s.age = 0;
    s.vy = vel.y;
    s.landed = false;
    s.size = size;
    s.life = life;
    s.prevT.copy(pos);
    s.prevQ.identity();
    if (typeof mat === "number") {
      this.color.setRGB(this.colors[mat * 3], this.colors[mat * 3 + 1], this.colors[mat * 3 + 2]);
    } else {
      this.color.copy(mat);
    }
    this.mesh.setColorAt(i, this.color);
    this.mesh.instanceColor!.needsUpdate = true;
  }

  private free(s: Slot) {
    this.world.removeRigidBody(s.body!);
    s.body = null;
    s.collider = null;
    const i = this.slots.indexOf(s);
    this.mesh.setMatrixAt(i, this.m4.makeScale(0, 0, 0));
  }
}
