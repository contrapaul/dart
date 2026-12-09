import { beforeAll, describe, expect, it } from "vitest";
import RAPIER from "@dimforge/rapier3d-compat";
import { buildLevel } from "../../src/level/build";
import { autoDoorChanges, nearDoor, slideCentre, slideStep, SLIDE } from "../../src/level/door-slide";
import { greedyMesh } from "../../src/voxel/mesher";
import { linearColorTable } from "../../src/voxel/materials";
import { validateLevel } from "../../src/level/validate";
import { newLevel } from "../../src/editor/doc";
import type { Level, LevelDoor } from "../../src/level/format";

const FAKE = { mesh: (padded: Uint8Array) => Promise.resolve(greedyMesh(padded, linearColorTable())) };
const DT = 1 / 60;

/** The Map Builder's new level (a floor slab at y 0) with these doors. */
function level(doors: LevelDoor[]): Level {
  return { ...newLevel(), doors };
}

const door = (patch: Partial<LevelDoor> = {}): LevelDoor =>
  ({ id: "door-1", pos: [0, 1.05, 0], size: [2, 2.1, 0.3], lock: "trigger", open: "slide", ...patch });

/** True when a ray down through (x, z) from above the door hits a collider
 *  before the floor's top. */
function blocked(world: RAPIER.World, x: number, z: number): boolean {
  world.step();
  const hit = world.castRay(new RAPIER.Ray({ x, y: 5, z }, { x: 0, y: -1, z: 0 }), 10, true);
  return !!hit && hit.timeOfImpact < 4.9;
}

beforeAll(async () => { await RAPIER.init(); });

describe("BP-16 sliding doors", () => {
  it("slideStep runs the width in the data's time, out and back", () => {
    let o = 0;
    for (let t = 0; t < SLIDE.slideSeconds - 1e-9; t += DT) o = slideStep(o, true, 2, DT);
    expect(o).toBeCloseTo(2, 5);
    expect(slideStep(2, true, 2, DT)).toBe(2);
    expect(slideStep(2, false, 2, DT)).toBeLessThan(2);
  });

  it("slides along the door's own +x, turned by rotY", () => {
    expect(slideCentre([1, 2, 3], 0, 2)).toEqual([3, 2, 3]);
    const t = slideCentre([0, 0, 0], 90, 2);
    expect(t[0]).toBeCloseTo(0, 6);
    expect(t[2]).toBeCloseTo(-2, 6);
  });

  it("nearDoor: someone within reach and about the door's height", () => {
    const d = door();
    expect(nearDoor(d, [[0, 0, SLIDE.autoReach - 0.1]])).toBe(true);
    expect(nearDoor(d, [[0, 0, SLIDE.autoReach + 0.1]])).toBe(false);
    expect(nearDoor(d, [[0, 6, 0]])).toBe(false);
  });

  it("an unlocked sliding door opens for someone near and shuts behind them; locked ones are left", () => {
    const doors = [door({ lock: "none" }), door({ id: "door-2", lock: "red" }), door({ id: "door-3", lock: "none", open: "vanish" })];
    const state = new Map<string, "open" | "locked">([["door-1", "locked"], ["door-2", "locked"], ["door-3", "open"]]);
    expect(autoDoorChanges(doors, [[0, 0, 1]], (id) => state.get(id))).toEqual([{ id: "door-1", state: "open" }]);
    state.set("door-1", "open");
    expect(autoDoorChanges(doors, [[0, 0, 1]], (id) => state.get(id))).toEqual([]);
    expect(autoDoorChanges(doors, [[0, 0, 9]], (id) => state.get(id))).toEqual([{ id: "door-1", state: "locked" }]);
  });

  it("an open sliding door moves its collider out of the gap and stays solid", () => {
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const built = buildLevel(level([door()]), RAPIER, world, FAKE);
    const h = built.doors.get("door-1")!;
    expect(h.state).toBe("locked");
    expect(blocked(world, 0, 0)).toBe(true);
    h.setState("open");
    for (let t = 0; t < SLIDE.slideSeconds + DT; t += DT) h.update(DT);
    expect(blocked(world, 0, 0)).toBe(false);
    expect(blocked(world, 2, 0)).toBe(true);
    h.setState("locked");
    for (let t = 0; t < SLIDE.slideSeconds + DT; t += DT) h.update(DT);
    expect(blocked(world, 0, 0)).toBe(true);
  });

  it("an unlocked sliding door starts shut; a vanishing one still starts open", () => {
    const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
    const built = buildLevel(level([door({ lock: "none" }), door({ id: "door-2", pos: [6, 1.05, 0], lock: "none", open: undefined })]), RAPIER, world, FAKE);
    expect(built.doors.get("door-1")!.state).toBe("locked");
    expect(built.doors.get("door-2")!.state).toBe("open");
    expect(blocked(world, 6, 0)).toBe(false);
  });

  it("the checker accepts slide and vanish and refuses anything else", () => {
    expect(validateLevel(level([door()])).errors).toEqual([]);
    expect(validateLevel(level([door({ open: "vanish" })])).errors).toEqual([]);
    expect(validateLevel(level([door({ open: "spin" as never })])).errors.join()).toContain("open must be vanish or slide");
  });
});
