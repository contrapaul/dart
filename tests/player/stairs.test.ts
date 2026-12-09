import { beforeAll, describe, expect, it } from "vitest";
import * as THREE from "three";
import RAPIER from "@dimforge/rapier3d-compat";
import { PlayerController } from "../../src/player/controller";
import { collidersFor } from "../../src/level/prims";
import { validateLevel } from "../../src/level/validate";
import { makePrim, newLevel } from "../../src/editor/doc";
import playerData from "../../data/player.json";
import editorData from "../../data/editor.json";
import { buildFlight } from "../../src/editor/blueprint-tools";
import { stairwellCuts } from "../../src/editor/blueprint-stairwell";
import yard from "../../data/levels/r5-yard.json";
import tiers from "../../data/levels/r5-tiers.json";
import ring from "../../data/levels/r5-ring.json";
import type { Input } from "../../src/core/input";
import type { Level, Prim } from "../../src/level/format";

// Paul, 2026-12-09: stairs could not be walked up without jumping. The
// player steps up fine; the stairs had steps 0.38 to 0.5 m tall. These
// checks keep every step at or under data/player.json stairsMaxRise.

const MAX = playerData.stairsMaxRise;

beforeAll(async () => {
  await RAPIER.init();
});

/** Highest the feet get walking at a flight of 8 steps of `rise`, rising
 *  toward -z, moving with the given stick (x strafe, y forward). */
function climb(rise: number, x: number, y: number, tread = 0.75) {
  const h = rise * 8;
  const run = tread * 8;
  const prim = { id: "s", shape: "stairs", steps: 8, pos: [0, h / 2, -run / 2], size: [20, h, run], rot: [0, 180, 0] } as Prim;
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.createCollider(RAPIER.ColliderDesc.cuboid(30, 0.5, 30).setTranslation(0, -0.5, 0));
  for (const d of collidersFor(RAPIER, prim)) world.createCollider(d);
  const player = new PlayerController(RAPIER, world, new THREE.Vector3(-6, 0, 3));
  const input = { move: () => ({ x, y }), wasPressed: () => false, isDown: () => false } as unknown as Input;
  let top = 0;
  for (let i = 0; i < 300; i++) {
    player.update(1 / 60, input);
    world.step();
    top = Math.max(top, player.feet);
  }
  return { top, h };
}

describe("walking up stairs", () => {
  it("1. walks to the top of stairsMaxRise steps head on, without jumping", () => {
    const { top, h } = climb(MAX, 0, 1);
    expect(top).toBeGreaterThan(h - 0.05);
  });

  it("2. walks to the top of stairsMaxRise steps at 45 degrees", () => {
    const { top, h } = climb(MAX, Math.SQRT1_2, Math.SQRT1_2);
    expect(top).toBeGreaterThan(h - 0.05);
  });

  it("2b. walks up blueprint stairs (0.2 m rise, minTread deep) at 45 degrees", () => {
    const { top, h } = climb(editorData.blueprint.stepHeight, Math.SQRT1_2, Math.SQRT1_2, editorData.blueprint.minTread);
    expect(top).toBeGreaterThan(h - 0.05);
  });

  it("2c. walks up blueprint stairs through the stairwell cut in the slab above, and not without it (BP-18)", () => {
    const floors = editorData.floors.defaults;
    const ctx = { floor: floors[0]!, colour: "#ffffff", group: "g", nextId: (p: string) => p };
    const built = buildFlight([0, 3], [0, -4], 2, "stairs", floors[0]!, floors[1]!, ctx);
    if ("error" in built) throw new Error(built.error);
    const stairs = built.entries[0]!.entry as unknown as Prim;
    const upper: Prim = { id: "upper", shape: "box", pos: [0, 3.85, 0], size: [12, 0.3, 12], colour: "#ffffff", behaviour: "solid" };
    let k = 0;
    const cut = stairwellCuts(stairs, [upper], 0, 4, (p) => `${p}-${++k}`);
    const walk = (prims: Prim[]) => {
      const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
      world.createCollider(RAPIER.ColliderDesc.cuboid(30, 0.5, 30).setTranslation(0, -0.5, 0));
      for (const p of prims) for (const d of collidersFor(RAPIER, p)) world.createCollider(d);
      const player = new PlayerController(RAPIER, world, new THREE.Vector3(0, 0, 4));
      const input = { move: () => ({ x: 0, y: 1 }), wasPressed: () => false, isDown: () => false } as unknown as Input;
      let top = 0;
      for (let i = 0; i < 240; i++) {
        player.update(1 / 60, input);
        world.step();
        top = Math.max(top, player.feet);
      }
      return top;
    };
    expect(walk([stairs, ...cut.add])).toBeGreaterThan(3.95);
    expect(walk([stairs, upper])).toBeLessThan(2.5);
  });

  it("3. the sample levels' stairs are all walkable (no stairs warning)", () => {
    for (const level of [yard, tiers, ring] as unknown as Level[]) {
      const { errors, warnings } = validateLevel(level);
      expect(errors).toEqual([]);
      expect(warnings.filter((w) => w.includes("steps are"))).toEqual([]);
    }
  });

  it("3b. walks up every stairs prim in the sample levels, with the game's colliders", () => {
    for (const level of [yard, tiers, ring] as unknown as Level[]) {
      for (const prim of (level.prims ?? []).filter((p) => p.shape === "stairs")) {
        const yaw = THREE.MathUtils.degToRad(prim.rot?.[1] ?? 0);
        const up = new THREE.Vector3(Math.sin(yaw), 0, Math.cos(yaw)); // local +z, the way the steps rise
        const base = prim.pos[1] - prim.size[1] / 2;
        const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
        world.createCollider(RAPIER.ColliderDesc.cuboid(60, 0.5, 60)
          .setTranslation(prim.pos[0], base - 0.5, prim.pos[2]));
        for (const d of collidersFor(RAPIER, prim)) world.createCollider(d);
        const start = new THREE.Vector3(...prim.pos).setY(base).addScaledVector(up, -(prim.size[2] / 2 + 1.5));
        const player = new PlayerController(RAPIER, world, start);
        player.yaw = Math.atan2(-up.x, -up.z);
        const input = { move: () => ({ x: 0, y: 1 }), wasPressed: () => false, isDown: () => false } as unknown as Input;
        let top = base;
        for (let i = 0; i < 180; i++) {
          player.update(1 / 60, input);
          world.step();
          top = Math.max(top, player.feet);
        }
        expect(top, `${level.meta.id} ${prim.id}`).toBeGreaterThan(base + prim.size[1] - 0.05);
      }
    }
  });

  it("4. the Map Builder's new stairs are walkable", () => {
    const p = makePrim("stairs", [0, 0, 0], "#888888");
    expect(p.size[1] / p.steps!).toBeLessThanOrEqual(MAX);
  });

  it("5. the checker warns about stairs with tall steps, and says how many steps", () => {
    const level = newLevel();
    level.prims = [...(level.prims ?? []), { ...makePrim("stairs", [0, 1, 0], "#888888"), id: "tall", steps: 4 } as Prim];
    const { warnings } = validateLevel(level);
    expect(warnings.find((w) => w.startsWith("prim tall: steps are 0.50 m tall"))).toMatch(/8 steps or more/);
  });
});
