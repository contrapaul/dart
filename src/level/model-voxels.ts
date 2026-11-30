import * as THREE from "three";
import type RAPIER from "@dimforge/rapier3d-compat";
import editorData from "../../data/editor.json";
import explosionData from "../../data/explosion.json";
import tuning from "../../data/destruction.json";
import type { Rapier } from "../physics/world";
import { SIGHT_QUERY_GROUPS } from "../physics/world";
import { materialId } from "../voxel/materials";
import type { VoxelVolume } from "../voxel/chunk";
import type { VolumeMesh } from "../voxel/volume-mesh";
import type { DebrisSystem } from "../voxel/debris";
import { foamMaterialFor } from "./prims";
import {
  assetOf, loadModelAsset, modelColliders, modelObject, modelTriangles,
} from "./models";
import type { BlastProfileName } from "./breakables";
import type { Level, PieceVolume, PlacedModel, Vec3 } from "./format";

// ED-35: a model that breaks as voxel foam. Its inside is found by rays
// along +X, one per row of voxels (`insideCells`), counting the model's
// triangles crossed before each voxel centre. The
// inside voxels become piece volumes of at most 3.2 m a side, the size a
// voxel piece may be (design/EDITOR.md section 7), so the model carves like
// a foam wall.
//
// Pure data: no Rapier and no page, so the parity test is tested headless.

/** design/EDITOR.md section 7: no voxel piece volume is longer than this. */
export const MAX_MODEL_VOLUME = 3.2;
export const MODEL_VOXEL = 0.1;

export interface ModelVoxels {
  /** Voxel centres inside the model. */
  count: number;
  /** The occupied voxels as boxes, each at most 3.2 m a side. */
  volumes: PieceVolume[];
  /** True when the model was over the cap: nothing was filled and the
   *  caller builds it by hit points instead. */
  capped: boolean;
}

/** The principal colour of a loaded model: the first mesh material's colour,
 *  so the foam a breakable model bursts into looks like the model. */
export function mainColour(object: THREE.Object3D): string {
  let found: string | null = null;
  object.traverse((child) => {
    if (found) return;
    const mesh = child as THREE.Mesh;
    if (!mesh.isMesh) return;
    const material = Array.isArray(mesh.material) ? mesh.material[0] : mesh.material;
    const colour = (material as THREE.MeshStandardMaterial | undefined)?.color;
    if (colour) found = `#${colour.getHexString()}`;
  });
  return found ?? "#f4ecdc";
}

/** The voxel cells a run spans, as a box centred on them. */
function boxOf(lo: Vec3, cells: Vec3, voxel: number, material: string): PieceVolume {
  const pos: Vec3 = [
    lo[0]! + (cells[0]! * voxel) / 2,
    lo[1]! + (cells[1]! * voxel) / 2,
    lo[2]! + (cells[2]! * voxel) / 2,
  ];
  return { pos, size: [cells[0]! * voxel, cells[1]! * voxel, cells[2]! * voxel], material };
}

/** Paul, 2026-11-30: which voxel cells are inside, one +X ray per row of
 *  cells rather than one per cell. Each triangle is put in the rows its
 *  Y-Z extent covers, so a row only meets the triangles that can cross it;
 *  the crossings are sorted along the row and walked once. A cell is inside
 *  when the winding count there is not zero (a surface whose normal faces
 *  -x is entered, +x is left), which counts the overlap of two bodies as
 *  inside, or when the crossings before it are odd (the parity test, for a
 *  file whose faces point the wrong way). The old test was every voxel
 *  against every triangle: seconds for a detailed model, on the main
 *  thread. Stops early past `maxVoxels`. */
export function insideCells(
  vertices: Float32Array, indices: Uint32Array, lo: readonly number[], dim: readonly number[],
  voxel: number, maxVoxels = Infinity,
): Set<number> {
  const [nx, ny, nz] = dim as [number, number, number];
  const rows: number[][] = Array.from({ length: ny * nz }, () => []);
  for (let t = 0; t < indices.length; t += 3) {
    const a = indices[t]! * 3, b = indices[t + 1]! * 3, c = indices[t + 2]! * 3;
    const minY = Math.min(vertices[a + 1]!, vertices[b + 1]!, vertices[c + 1]!);
    const maxY = Math.max(vertices[a + 1]!, vertices[b + 1]!, vertices[c + 1]!);
    const minZ = Math.min(vertices[a + 2]!, vertices[b + 2]!, vertices[c + 2]!);
    const maxZ = Math.max(vertices[a + 2]!, vertices[b + 2]!, vertices[c + 2]!);
    const y0 = Math.max(0, Math.ceil(minY / voxel - 0.5 - lo[1]! - 1e-9) - 1);
    const y1 = Math.min(ny - 1, Math.floor(maxY / voxel - 0.5 - lo[1]! + 1e-9) + 1);
    const z0 = Math.max(0, Math.ceil(minZ / voxel - 0.5 - lo[2]! - 1e-9) - 1);
    const z1 = Math.min(nz - 1, Math.floor(maxZ / voxel - 0.5 - lo[2]! + 1e-9) + 1);
    for (let z = z0; z <= z1; z++) for (let y = y0; y <= y1; y++) rows[z * ny + y]!.push(t);
  }
  const inside = new Set<number>();
  const hits: { x: number; w: number }[] = [];
  for (let z = 0; z < nz; z++) {
    for (let y = 0; y < ny; y++) {
      const list = rows[z * ny + y]!;
      if (list.length === 0) continue;
      // A hair off the cell centre, as before, so a row that grazes an edge
      // does not count one triangle of the pair and miss the other.
      const py = (lo[1]! + y + 0.5) * voxel + 1e-5;
      const pz = (lo[2]! + z + 0.5) * voxel + 2.7e-5;
      hits.length = 0;
      for (const t of list) {
        const a = indices[t]! * 3, b = indices[t + 1]! * 3, c = indices[t + 2]! * 3;
        const ay = vertices[a + 1]!, az = vertices[a + 2]!;
        const e1y = vertices[b + 1]! - ay, e1z = vertices[b + 2]! - az;
        const e2y = vertices[c + 1]! - ay, e2z = vertices[c + 2]! - az;
        // The x part of the triangle's normal: zero for a face along x.
        const nX = e1y * e2z - e1z * e2y;
        if (Math.abs(nX) < 1e-12) continue;
        const dy = py - ay, dz = pz - az;
        const u = (dy * e2z - dz * e2y) / nX;
        const v = (e1y * dz - e1z * dy) / nX;
        if (u < 0 || v < 0 || u + v > 1) continue;
        const x = vertices[a]! + u * (vertices[b]! - vertices[a]!) + v * (vertices[c]! - vertices[a]!);
        hits.push({ x, w: nX < 0 ? 1 : -1 });
      }
      if (hits.length === 0) continue;
      hits.sort((p, q) => p.x - q.x);
      let k = 0, winding = 0, parity = 0;
      for (let x = 0; x < nx; x++) {
        const cx = (lo[0]! + x + 0.5) * voxel;
        while (k < hits.length && hits[k]!.x < cx) {
          winding += hits[k]!.w;
          parity ^= 1;
          k++;
        }
        if (winding === 0 && parity === 0) continue;
        inside.add((z * ny + y) * nx + x);
        if (inside.size > maxVoxels) return inside;
      }
    }
  }
  return inside;
}

/** Fills a loaded, placed model with voxel foam: every 0.1 m centre inside
 *  its world bounds that the parity test finds inside becomes foam, greedy
 *  merged into boxes of at most 3.2 m a side. Over `maxVoxels` inside, the
 *  model is refused (`capped`) and the caller uses hit points. */
export function modelVoxelVolumes(
  object: THREE.Object3D, material: string, maxVoxels = Infinity, voxel = MODEL_VOXEL,
): ModelVoxels {
  const { vertices, indices } = modelTriangles(object);
  const box = new THREE.Box3().setFromObject(object);
  if (box.isEmpty()) return { count: 0, volumes: [], capped: false };
  const lo: [number, number, number] = [0, 0, 0];
  const dim: [number, number, number] = [0, 0, 0];
  for (let a = 0; a < 3; a++) {
    // A voxel centre is at (k + 0.5) * voxel: the k range whose centre lies
    // inside the model's own bounds.
    lo[a] = Math.ceil((box.min.getComponent(a) - voxel / 2) / voxel - 1e-9);
    const hi = Math.floor((box.max.getComponent(a) - voxel / 2) / voxel + 1e-9);
    dim[a] = Math.max(0, hi - lo[a] + 1);
  }
  if (!dim[0] || !dim[1] || !dim[2]) return { count: 0, volumes: [], capped: false };

  const at = (x: number, y: number, z: number) => (z * dim[1] + y) * dim[0] + x;
  const inside = insideCells(vertices, indices, lo, dim, voxel, maxVoxels);
  if (inside.size > maxVoxels) return { count: inside.size, volumes: [], capped: true };

  // Greedy merge: grow a run along x, then z, then y, never past 32 voxels
  // on an axis (3.2 m at 0.1 m) and never into a voxel already used.
  const used = new Set<number>();
  const volumes: PieceVolume[] = [];
  const limit = Math.max(1, Math.round(MAX_MODEL_VOLUME / voxel));
  for (let z = 0; z < dim[2]; z++) {
    for (let y = 0; y < dim[1]; y++) {
      for (let x = 0; x < dim[0]; x++) {
        const start = at(x, y, z);
        if (!inside.has(start) || used.has(start)) continue;
        let sx = 1, sy = 1, sz = 1;
        const free = (ax: number, ay: number, az: number) => {
          const cell = at(ax, ay, az);
          return inside.has(cell) && !used.has(cell);
        };
        while (sx < limit && x + sx < dim[0] && free(x + sx, y, z)) sx++;
        while (sz < limit && z + sz < dim[2] && (() => {
          for (let i = 0; i < sx; i++) if (!free(x + i, y, z + sz)) return false;
          return true;
        })()) sz++;
        while (sy < limit && y + sy < dim[1] && (() => {
          for (let k = 0; k < sz; k++) for (let i = 0; i < sx; i++) if (!free(x + i, y + sy, z + k)) return false;
          return true;
        })()) sy++;
        for (let k = 0; k < sz; k++) for (let j = 0; j < sy; j++) for (let i = 0; i < sx; i++) {
          used.add(at(x + i, y + j, z + k));
        }
        const low: Vec3 = [
          (lo[0] + x) * voxel,
          (lo[1] + y) * voxel,
          (lo[2] + z) * voxel,
        ];
        volumes.push(boxOf(low, [sx, sy, sz], voxel, material));
      }
    }
  }
  return { count: inside.size, volumes, capped: false };
}

/** One placed model that breaks by hit points, and what is left of it. */
export interface ModelBreakable {
  readonly model: PlacedModel;
  readonly centre: THREE.Vector3;
  readonly radius: number;
  hp: number;
  readonly maxHp: number;
  alive: boolean;
}

interface LiveModel extends ModelBreakable {
  object: THREE.Group;
  colliders: RAPIER.Collider[];
  shown: boolean;
}

const _hit = new THREE.Vector3();
const _box = new THREE.Box3();

/** ED-35: the breakable models, the way ED-06's Breakables are the breakable
 *  prims. The hit point kind is a mesh and colliders of its own; at zero it
 *  is removed and bursts into foam chunks in its tint or its main colour.
 *  The voxel kind is filled into the level's voxel volume instead and carves
 *  like a foam wall. A model over `models.maxVoxels` is built as hit points
 *  rather than as millions of voxels. */
export class ModelBreakables {
  /** A handle for a hidden breakable model, keyed by model id, put in the
   *  same map the drawn models use so a trigger's show and hide finds it. */
  readonly handles: Map<string, { setShown(shown: boolean): void }>;
  /** The level's chunk burst, set by the page once the debris system is
   *  there (buildLevel runs before it). */
  debris: DebrisSystem | null = null;
  onBreak: (b: ModelBreakable, at: THREE.Vector3) => void = () => {};
  onDamage: (b: ModelBreakable, amount: number, at: THREE.Vector3) => void = () => {};
  /** Resolves once every breakable model is in the level. */
  readonly ready: Promise<void>;
  private readonly live: LiveModel[] = [];
  private readonly byCollider = new Map<number, LiveModel>();
  private readonly ray: RAPIER.Ray;

  constructor(
    level: Level,
    rapier: Rapier,
    private world: RAPIER.World,
    group: THREE.Group,
    voxels: VoxelVolume,
    voxelMesh: VolumeMesh,
    origin: THREE.Vector3,
    handles: Map<string, { setShown(shown: boolean): void }>,
  ) {
    this.handles = handles;
    this.ray = new rapier.Ray({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: -1 });
    const jobs: Promise<void>[] = [];
    for (const model of level.models ?? []) {
      if (model.behaviour !== "breakable") continue;
      const asset = assetOf(level, model.asset);
      if (!asset) continue;
      jobs.push(loadModelAsset(asset).then((scene) => {
        const object = modelObject(model, scene);
        const colour = model.tint ?? mainColour(object);
        if (model.voxel && !model.hidden) {
          const fill = modelVoxelVolumes(object, foamMaterialFor(colour), editorData.models.maxVoxels);
          // A fill of nothing (a mesh that is not closed) would leave the
          // model out of play altogether: it breaks by hit points instead.
          if (!fill.capped && fill.count > 0) {
            for (const volume of fill.volumes) {
              const lo: [number, number, number] = [0, 0, 0];
              const hi: [number, number, number] = [0, 0, 0];
              for (let a = 0; a < 3; a++) {
                const centre = volume.pos[a]! - origin.getComponent(a);
                lo[a] = Math.round((centre - volume.size[a]! / 2) / MODEL_VOXEL);
                hi[a] = Math.round((centre + volume.size[a]! / 2) / MODEL_VOXEL) - 1;
              }
              voxels.fillBox(lo[0], lo[1], lo[2], hi[0], hi[1], hi[2], materialId(volume.material));
            }
            voxelMesh.update();
            return;
          }
          // Over the cap, or empty: the same model is a hit point breakable
          // instead, which is what the editor's inspector and Problems say.
        }
        // A hit point breakable, a hidden voxel one included: it must be
        // drawn to be shown later, so it is built like the hit point kind.
        object.visible = !model.hidden;
        group.add(object);
        object.updateMatrixWorld(true);
        _box.setFromObject(object);
        const colliders = modelColliders(rapier, object, { ...model, behaviour: "solid" })
          .map((d) => world.createCollider(d));
        const hp = model.hitPoints ?? tuning.breakables.defaultHitPoints;
        const size = _box.getSize(new THREE.Vector3());
        const state: LiveModel = {
          model,
          centre: _box.getCenter(new THREE.Vector3()),
          radius: size.length() / 2,
          hp,
          maxHp: hp,
          alive: true,
          object,
          colliders,
          shown: true,
        };
        if (model.hidden) {
          this.setShown(state, false);
          this.handles.set(model.id, { setShown: (shown) => this.setShown(state, shown) });
        }
        this.live.push(state);
        for (const c of colliders) this.byCollider.set(c.handle, state);
      }).catch((e: unknown) => {
        console.warn((e as Error)?.message ?? e);
      }));
    }
    this.ready = Promise.all(jobs).then(() => undefined);
  }

  /** Hit points left, or undefined for an id that is not breakable here. */
  hpOf(id: string): number | undefined {
    return this.live.find((b) => b.model.id === id)?.hp;
  }

  get list(): readonly ModelBreakable[] { return this.live; }

  /** A dart's hit, for the damage that dart deals a Foamer. */
  dartHit(
    hit: { collider: RAPIER.Collider; point: THREE.Vector3; direction: THREE.Vector3 },
    amount: number,
  ): void {
    const b = this.byCollider.get(hit.collider.handle);
    if (!b || !b.alive) return;
    _hit.copy(hit.point).addScaledVector(hit.direction, -0.02);
    this.damage(b, amount, _hit);
  }

  /** A blast, in the profile's own falloff, measured to the model's middle:
   *  a little generous for a long model, never a miss. */
  blast(point: THREE.Vector3, profile: BlastProfileName = "dart"): void {
    const T = explosionData.profiles[profile];
    for (const b of this.live) {
      if (!b.alive || !b.shown) continue;
      const d = Math.max(0, point.distanceTo(b.centre) - b.radius);
      if (d > T.rangeMetres) continue;
      const amount = T.damageCentre * (1 - d / T.rangeMetres);
      if (amount > 0) this.damage(b, amount, point);
    }
  }

  /** A swing: the first breakable model the line from the eye meets within
   *  reach takes the swing's damage. */
  swing(
    eye: THREE.Vector3, forward: THREE.Vector3, reach: number, damage: number,
    exclude?: RAPIER.Collider,
  ): void {
    this.ray.origin = { x: eye.x, y: eye.y, z: eye.z };
    this.ray.dir = { x: forward.x, y: forward.y, z: forward.z };
    const hit = this.world.castRay(this.ray, reach, true, undefined, SIGHT_QUERY_GROUPS, exclude);
    if (!hit) return;
    const b = this.byCollider.get(hit.collider.handle);
    if (!b || !b.alive) return;
    _hit.copy(eye).addScaledVector(forward, hit.timeOfImpact);
    this.damage(b, damage, _hit);
  }

  /** A restart puts every breakable model back, hidden ones hidden again. */
  reset(): void {
    for (const b of this.live) {
      b.hp = b.maxHp;
      b.alive = true;
      this.setShown(b, !b.model.hidden);
    }
  }

  private damage(b: LiveModel, amount: number, at: THREE.Vector3): void {
    if (!b.alive) return;
    b.hp -= amount;
    if (b.hp > 0) {
      this.onDamage(b, amount, at);
      return;
    }
    b.hp = 0;
    b.alive = false;
    this.setShown(b, false);
    _box.setFromObject(b.object);
    const size = _box.getSize(new THREE.Vector3());
    const count = THREE.MathUtils.clamp(
      Math.round(size.x * size.y * size.z * tuning.breakables.chunksPerCubicMetre),
      tuning.breakables.minChunks, tuning.breakables.maxChunks,
    );
    const colour = b.model.tint ?? mainColour(b.object);
    this.debris?.burst(b.centre, count, tuning.breakables.chunkSize, materialId(foamMaterialFor(colour)));
    this.onBreak(b, b.centre);
  }

  private setShown(b: LiveModel, shown: boolean): void {
    b.shown = shown;
    b.object.visible = shown;
    for (const c of b.colliders) c.setEnabled(shown);
  }
}
