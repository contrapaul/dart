import * as THREE from "three";
import type RAPIER from "@dimforge/rapier3d-compat";
import { RAGDOLL_GROUPS, type Rapier } from "../physics/world";
import { boundsOf } from "./blast-apart";
import type { Foamer } from "./foamer";
import type { FoamerPart } from "./foamer-part";
import type { PartSpec } from "./rig";

// A downed Foamer's body, all physics (ENG-12, reworked 2026-12-17). It used
// to hinge on one axis with every spin zeroed and the same push whatever was
// hit, so every death was the same topple. Now each joint is a ball joint
// with limits, and the push comes from where the shot landed: high tips it
// back, low takes its feet, off to one side spins it. Runs once per death,
// so it allocates freely.

/** A joint between two pieces; `spec` is the child part's, for its place. */
export interface RagdollLink { parent: FoamerPart; child: FoamerPart; spec: PartSpec }

/** How it died. Every field may be missing (a press, a hazard, wear). */
export interface Kill {
  /** The way the shot or blast was going. */
  dir?: THREE.Vector3;
  /** Where it landed. */
  point?: THREE.Vector3;
  /** Times the data's killSpeed. */
  push?: number;
  /** The joints that are left; by default every part to its parent. */
  links?: RagdollLink[];
  /** A localized blast: every loose piece flies from here. */
  blast?: { centre: THREE.Vector3; speed: number };
}

/** The joints of a whole Foamer: each part to its parent, if it has one. */
export function wholeLinks(f: Foamer): RagdollLink[] {
  const links: RagdollLink[] = [];
  for (const child of f.parts.values()) {
    const parent = child.spec.parent === null ? undefined : f.parts.get(child.spec.parent);
    if (parent) links.push({ parent, child, spec: child.spec });
  }
  return links;
}

/** A point of a part given in its own -1 to 1 box, in voxels. */
export function boxPoint(size: readonly number[], p: readonly number[]): THREE.Vector3 {
  return new THREE.Vector3(((p[0]! + 1) / 2) * size[0]!, ((p[1]! + 1) / 2) * size[1]!, ((p[2]! + 1) / 2) * size[2]!);
}

const UP = new THREE.Vector3(0, 1, 0);
const VMAX = 8;

export function buildRagdoll(
  rapier: Rapier, world: RAPIER.World, f: Foamer, kill: Kill, dt: number, rng: () => number,
): void {
  const rag = f.spec.down.ragdoll;
  const vs = f.rig.voxelSize;
  const links = kill.links ?? wholeLinks(f);

  // Bodies: the box round the foam each piece has left.
  const centre = new Map<FoamerPart, THREE.Vector3>();
  const stride = new Map<FoamerPart, THREE.Vector3>();
  for (const part of f.parts.values()) {
    const b = boundsOf(part.volume, part.spec.size) ?? { min: [0, 0, 0], max: part.spec.size };
    const half = [0, 1, 2].map((i) => Math.max(0.02, ((b.max[i]! - b.min[i]!) * vs) / 2 - 0.02));
    const mid = [0, 1, 2].map((i) => ((b.max[i]! + b.min[i]!) * vs) / 2);
    const body = part.body;
    body.setBodyType(rapier.RigidBodyType.Dynamic, true);
    body.setLinearDamping(rag.linearDamping);
    body.setAngularDamping(rag.angularDamping);
    body.setGravityScale(rag.gravityScale, true);
    body.setAdditionalSolverIterations(rag.solverIterations);
    world.createCollider(
      rapier.ColliderDesc.cuboid(half[0]!, half[1]!, half[2]!)
        .setTranslation(mid[0]!, mid[1]!, mid[2]!)
        .setDensity(rag.density).setFriction(rag.friction)
        .setCollisionGroups(RAGDOLL_GROUPS),
      body,
    );
    centre.set(part, new THREE.Vector3(mid[0]!, mid[1]!, mid[2]!).divideScalar(vs));
    part.voxelToWorld(centre.get(part)!);
    // A share of its stride, level (a rising limb does not keep rising),
    // capped: a fresh part's first pose can read as a huge speed.
    const v = new THREE.Vector3().setFromMatrixPosition(part.pose)
      .sub(new THREE.Vector3().setFromMatrixPosition(part.prevPose)).divideScalar(dt).setY(0);
    stride.set(part, v.clampLength(0, VMAX).multiplyScalar(rag.keepStride));
  }

  for (const link of links) f.ragdoll.push(join(rapier, world, link, vs, rag));

  // Each group of joined pieces starts as one thing: a speed and a spin, so
  // the joints have nothing to fight on the first step.
  const push = (kill.push ?? 1) * rag.killSpeed * (0.85 + rng() * 0.3);
  const dir = kill.dir ? kill.dir.clone().setY(0) : new THREE.Vector3();
  if (dir.lengthSq() > 1e-6) dir.normalize();
  const groups = groupsOf([...f.parts.values()], links);
  const total = f.parts.size ? [...f.parts.values()].reduce((n, p) => n + p.voxelCount, 0) : 0;
  for (const group of groups) {
    let mass = 0, low = Infinity, high = -Infinity;
    const com = new THREE.Vector3();
    for (const p of group) {
      const n = Math.max(1, p.voxelCount), c = centre.get(p)!;
      com.addScaledVector(c, n);
      mass += n;
      low = Math.min(low, c.y);
      high = Math.max(high, c.y);
    }
    com.divideScalar(mass);
    const tall = Math.max(0.3, high - low);
    const speed = new THREE.Vector3(), spin = new THREE.Vector3();
    if (kill.blast) {
      // Light pieces fly; what is still most of a Foamer is only rocked.
      const light = THREE.MathUtils.clamp(1.15 - mass / Math.max(1, total), 0.2, 1);
      const out = com.clone().sub(kill.blast.centre);
      if (out.lengthSq() < 1e-6) out.copy(UP);
      out.normalize().multiplyScalar(0.7).addScaledVector(dir, 0.6);
      out.y = Math.max(out.y, 0) + 0.25 * light;
      speed.copy(out).multiplyScalar(kill.blast.speed * light);
      spin.copy(UP).cross(dir).multiplyScalar((2 + 5 * light) * (0.6 + rng() * 0.8));
    } else if (dir.lengthSq() > 0) {
      // How high and how far to the side of its middle the shot landed.
      const r = kill.point ? kill.point.clone().sub(com) : new THREE.Vector3();
      const h = THREE.MathUtils.clamp(r.y / (tall * 0.6), -1, 1);
      const side = THREE.MathUtils.clamp(r.clone().cross(dir).y / 0.35, -1, 1);
      // Tipping about the feet (h up) to the feet going out from under (h down).
      const tip = push / Math.max(0.5, com.y - low + tall * 0.5) * (0.75 + 0.5 * h);
      spin.copy(UP).cross(dir).multiplyScalar(tip);
      spin.addScaledVector(UP, side * push * rag.sideSpin);
      speed.copy(dir).multiplyScalar(push * (0.5 - 0.15 * h));
    }
    // No two deaths alike.
    spin.add(new THREE.Vector3(rng() - 0.5, rng() - 0.5, rng() - 0.5).multiplyScalar(rag.wobble * 2));
    for (const p of group) {
      const c = centre.get(p)!;
      const v = spin.clone().cross(c.clone().sub(com)).add(speed).add(stride.get(p)!);
      // The limbs go slack, each its own way.
      const w = spin.clone();
      if (p.spec.parent !== null)
        w.add(new THREE.Vector3(rng() - 0.5, rng() - 0.5, rng() - 0.5).multiplyScalar(rag.limbWobble * 2));
      p.body.setLinvel(v, true);
      p.body.setAngvel(w, true);
    }
  }

  for (const part of f.parts.values()) {
    const t = part.body.translation(), r = part.body.rotation();
    f.ragdollPrev.set(part.spec.id, {
      t: new THREE.Vector3(t.x, t.y, t.z), q: new THREE.Quaternion(r.x, r.y, r.z, r.w),
    });
  }
}

/** A ball joint with limits. Its frames are lined up with the child's own
 *  axes at the moment of death, so every limit is measured from that pose:
 *  `limits` about x (the walk's swing, negative forward), `sideways` about z
 *  (out from the body) and `twist` about y (round its own length). */
function join(
  rapier: Rapier, world: RAPIER.World, { parent, child, spec }: RagdollLink, vs: number,
  rag: Foamer["spec"]["down"]["ragdoll"],
): Foamer["ragdoll"][number] {
  const frame = (part: FoamerPart) => {
    const t = part.body.translation(), r = part.body.rotation();
    return { t: new THREE.Vector3(t.x, t.y, t.z), q: new THREE.Quaternion(r.x, r.y, r.z, r.w) };
  };
  const p = frame(parent), c = frame(child);
  const anchorP = boxPoint(parent.spec.size, spec.at ?? [0, 0, 0]).multiplyScalar(vs);
  const anchorC = boxPoint(spec.size, spec.pivot ?? [0, 1, 0]).multiplyScalar(vs);
  const neutralQ = p.q.clone().invert().multiply(c.q).normalize();
  const { LinX, LinY, LinZ } = rapier.JointAxesMask;
  const joint = world.createImpulseJoint(
    rapier.JointData.generic(anchorP, anchorC, { x: 1, y: 0, z: 0 }, LinX | LinY | LinZ),
    parent.body, child.body, true,
  );
  joint.setLocalFrame1(anchorP, neutralQ);
  joint.setLocalFrame2(anchorC, { x: 0, y: 0, z: 0, w: 1 });
  const of = (table: unknown, other: number[]) => (table as Record<string, number[]>)[spec.kind] ?? other;
  const swing = of(rag.limits, [-0.5, 0.5]);
  const side = of(rag.sideways, [-0.4, 0.4]);
  const twist = of(rag.twist, [-0.4, 0.4]);
  // The engine sets limits on any axis, but its typed wrapper only offers
  // them on one-axis joints.
  const raw = (joint as unknown as { rawSet: { jointSetLimits(h: number, axis: number, min: number, max: number): void } }).rawSet;
  const { AngX, AngY, AngZ } = rapier.JointAxis;
  raw.jointSetLimits(joint.handle, AngX, swing[0]!, swing[1]!);
  raw.jointSetLimits(joint.handle, AngY, twist[0]!, twist[1]!);
  raw.jointSetLimits(joint.handle, AngZ, side[0]!, side[1]!);
  joint.setContactsEnabled(false);
  return {
    joint, parent: parent.body, child: child.body, anchorLocal: anchorP, pivotLocal: anchorC,
    kind: spec.kind, neutralQ,
  };
}

/** The pieces, grouped by the joints that hold them together. */
function groupsOf(parts: FoamerPart[], links: RagdollLink[]): FoamerPart[][] {
  const group = new Map<FoamerPart, FoamerPart[]>(parts.map((p) => [p, [p]]));
  for (const { parent, child } of links) {
    const a = group.get(parent), b = group.get(child);
    if (!a || !b || a === b) continue;
    a.push(...b);
    for (const p of b) group.set(p, a);
  }
  return [...new Set(group.values())];
}
