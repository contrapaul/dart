// BP-13: the blueprint tools' builders. Pure functions over clicked points
// and a floor, checked headless.
import { describe, expect, it } from "vitest";
import {
  buildFlight, buildPillar, buildRoom, buildWall, cutOpening, rectPoints, snapAngle, snapPoint,
  type BuildCtx, type Built,
} from "../../src/editor/blueprint-tools";
import type { P2 } from "../../src/editor/blueprint-geometry";
import type { Floor, Prim } from "../../src/level/format";
import { newLevel } from "../../src/editor/doc";
import { validateLevel } from "../../src/level/validate";

const FLOOR: Floor = { id: "floor-0", name: "Ground", y: 0, thickness: 0.3, wallHeight: 3.7 };

function ctx(over: Partial<BuildCtx> = {}): BuildCtx {
  let n = 0;
  return {
    floor: FLOOR,
    colour: "#ff7a1a",
    group: "group-1",
    nextId: (prefix) => `${prefix}-${++n}`,
    ...over,
  };
}

const ok = (r: Built): Extract<Built, { entries: unknown }> => {
  if ("error" in r) throw new Error(r.error);
  return r;
};
const prims = (r: Built): Prim[] => ok(r).entries.filter((e) => e.kind === "prims").map((e) => e.entry as Prim);
/** The world x extent of a yaw-0 box. */
const xSpan = (p: Prim): [number, number] => [p.pos[0] - p.size[0] / 2, p.pos[0] + p.size[0] / 2];

describe("BP-13 snap", () => {
  it("snaps each coordinate to the grid, no -0", () => {
    expect(snapPoint([1.24, -0.01], 0.5)).toEqual([1, 0]);
    expect(Object.is(snapPoint([0, 0], 0.5)[0], 0)).toBe(true);
  });
  it("grid 0 leaves the point alone", () => {
    expect(snapPoint([1.234, 5.678], 0)).toEqual([1.234, 5.678]);
  });
  it("snapAngle keeps the length and turns to the nearest step", () => {
    const to = snapAngle([0, 0], [1, 0.2], 45);
    expect(to[0]).toBeCloseTo(1.019804, 5);
    expect(to[1]).toBeCloseTo(0, 6);
    expect(Math.hypot(to[0], to[1])).toBeCloseTo(Math.hypot(1, 0.2), 6);
  });
  it("snapAngle 0 leaves the direction alone", () => {
    expect(snapAngle([0, 0], [1, 0.2], 0)).toEqual([1, 0.2]);
  });
  it("rectPoints gives the four corners in order", () => {
    const r = rectPoints([4, 3], [1, 7]);
    expect(r).toHaveLength(4);
    expect(new Set(r.map((p) => p.join(",")))).toEqual(new Set(["1,3", "4,3", "4,7", "1,7"]));
  });
});

describe("BP-13 buildWall", () => {
  it("an L of 3 points makes 2 wall prims on the floor, unique ids, one group", () => {
    const r = ok(buildWall([[0, 0], [4, 0], [4, 4]], false, ctx()));
    const boxes = prims(r);
    expect(boxes).toHaveLength(2);
    for (const b of boxes) {
      expect(b.shape).toBe("box");
      expect(b.behaviour).toBe("solid");
      expect(b.pos[1] - b.size[1] / 2).toBeCloseTo(FLOOR.y); // base on the floor
      expect(b.size[1]).toBeCloseTo(FLOOR.wallHeight);
      expect(b.rot).toEqual([0, expect.any(Number), 0]);
      expect(b.group).toBe("group-1");
      expect(b.colour).toBe("#ff7a1a");
    }
    expect(new Set(boxes.map((b) => b.id)).size).toBe(2);
  });
  it("fewer than 2 distinct points is an error", () => {
    expect("error" in buildWall([[1, 1], [1, 1]], false, ctx())).toBe(true);
    expect("error" in buildWall([], false, ctx())).toBe(true);
  });
  it("drops pieces shorter than minWallLength", () => {
    const tiny = ok(buildWall([[0, 0], [0.1, 0], [4, 0]], false, ctx()));
    for (const b of prims(tiny)) expect(b.size[0]).toBeGreaterThanOrEqual(0.25);
  });
  it("a breakable wall gets hitPoints, and a non-90 yaw warns about foam", () => {
    const straight = ok(buildWall([[0, 0], [4, 0]], false, ctx(), { breakable: true }));
    expect(prims(straight)[0]!.behaviour).toBe("breakable");
    expect(prims(straight)[0]!.hitPoints).toBe(3);
    expect(straight.warnings).toEqual([]);
    const angled = ok(buildWall([[0, 0], [4, 3]], false, ctx(), { breakable: true }));
    expect(angled.warnings.length).toBe(1);
    expect(angled.warnings[0]).toMatch(/voxel foam/);
  });
});

describe("BP-13 buildRoom", () => {
  const rect: P2[] = rectPoints([0, 0], [4, 3]);
  it("a 4 x 3 rectangle is 1 slab + 4 walls + 1 ceiling", () => {
    const r = ok(buildRoom(rect, ctx()));
    const boxes = prims(r);
    expect(boxes).toHaveLength(6);
    const slab = boxes.find((b) => b.pos[1] < 0)!; // the only box below the floor
    expect(slab.pos[1] + slab.size[1] / 2).toBeCloseTo(FLOOR.y); // top face on the floor
    expect(slab.size).toEqual([4, 0.3, 3]);
    const ceiling = boxes.find((b) => b.pos[1] > FLOOR.wallHeight)!;
    expect(ceiling.pos[1] - ceiling.size[1] / 2).toBeCloseTo(FLOOR.y + FLOOR.wallHeight);
    expect(boxes.filter((b) => b.size[1] === FLOOR.wallHeight)).toHaveLength(4);
  });
  it("ceiling: false drops to 5", () => {
    expect(prims(buildRoom(rect, ctx(), { ceiling: false }))).toHaveLength(5);
  });
  it("an L-shaped (6 point) room has walls plus a few slab boxes, under the cap", () => {
    const l: P2[] = [[0, 0], [6, 0], [6, 2], [2, 2], [2, 6], [0, 6]];
    const r = ok(buildRoom(l, ctx(), { ceiling: false }));
    const boxes = prims(r);
    expect(boxes.length).toBeLessThanOrEqual(6 + 200);
    expect(boxes.filter((b) => b.size[1] === FLOOR.wallHeight)).toHaveLength(6); // the wall ring
    expect(boxes.some((b) => b.pos[1] < 0)).toBe(true); // slab boxes below the floor
  });
  it("fewer than 3 distinct points is an error", () => {
    expect("error" in buildRoom([[0, 0], [4, 0]], ctx())).toBe(true);
  });
});

describe("BP-13 cutOpening", () => {
  const wall = (): Prim => ({
    id: "wall-1", shape: "box", pos: [0, 1.85, 0], size: [6, 3.7, 0.3], rot: [0, 0, 0],
    colour: "#2ec4ff", behaviour: "solid", group: "group-9",
  });
  it("a 1.5 m opening in the middle of a 6 m wall: 2 sides + a lintel, none crossing the gap", () => {
    const r = ok(cutOpening(wall(), [0, 0], 1.5, "opening", ctx())) as Built & { remove?: string };
    expect(r.remove).toBe("wall-1");
    const boxes = prims(r);
    expect(boxes).toHaveLength(3);
    const sides = boxes.filter((b) => b.size[1] === 3.7);
    expect(sides).toHaveLength(2);
    for (const s of sides) {
      const [a, b] = xSpan(s);
      expect(a >= 0.75 - 1e-6 || b <= -0.75 + 1e-6).toBe(true); // none spans the gap
    }
    const lintel = boxes.find((b) => b.size[1] !== 3.7)!;
    expect(lintel.pos[1] - lintel.size[1] / 2).toBeCloseTo(2.1);
    expect(lintel.pos[1] + lintel.size[1] / 2).toBeCloseTo(3.7);
    for (const b of boxes) {
      expect(b.colour).toBe("#2ec4ff");
      expect(b.group).toBe("group-9");
    }
  });
  it("a door adds a LevelDoor at the gap centre", () => {
    const c = ctx();
    const r = ok(cutOpening(wall(), [0, 0], 1.5, "door", c)) as Built & { remove?: string };
    const door = ok(r).entries.find((e) => e.kind === "doors")!.entry as unknown as Record<string, unknown>;
    expect(door.lock).toBe("none");
    expect(door.pos).toEqual([0, 1.05, 0]);
    expect(door.size).toEqual([1.5, 2.1, 0.1]);
    expect(door.open).toBe("slide");
    expect(door.rotY).toBe(0);
    expect(String(door.id).startsWith("door-")).toBe(true);
  });
  it("a window gets a sill and a head and no door", () => {
    const r = ok(cutOpening(wall(), [0, 0], 1.5, "window", ctx()));
    const boxes = prims(r);
    expect(boxes).toHaveLength(4); // 2 sides + sill + head
    const sill = boxes.find((b) => Math.abs(b.pos[1] - 0.9 / 2) < 0.01)!;
    const head = boxes.find((b) => b.pos[1] > 2)!;
    expect(sill.size[1]).toBeCloseTo(0.9);
    expect(head.pos[1] - head.size[1] / 2).toBeCloseTo(0.9 + 1.4);
    expect(head.pos[1] + head.size[1] / 2).toBeCloseTo(3.7);
    expect(ok(r).entries.some((e) => e.kind === "doors")).toBe(false);
  });
  it("a gap too near the end is an error", () => {
    // gap centre 2.1 m along the axis leaves 0.15 m at the right end (< 0.25)
    expect("error" in cutOpening(wall(), [2.1, 0], 1.5, "opening", ctx())).toBe(true);
  });
  it("a gap reaching an end exactly is allowed (no piece there)", () => {
    // centre at half - width/2 so the gap's right edge is the wall's end
    const r = ok(cutOpening(wall(), [2.25, 0], 1.5, "opening", ctx()));
    expect(prims(r).filter((b) => b.size[1] === 3.7)).toHaveLength(1); // only the left side
  });
  it("errors on a too-short wall or a non-upright box", () => {
    const short = { ...wall(), size: [6, 1, 0.3] as [number, number, number] };
    expect("error" in cutOpening(short, [0, 0], 1.5, "door", ctx())).toBe(true);
    const turned = { ...wall(), rot: [10, 0, 0] as [number, number, number] };
    expect("error" in cutOpening(turned, [0, 0], 1.5, "door", ctx())).toBe(true);
    const ramp = { ...wall(), shape: "ramp" as const };
    expect("error" in cutOpening(ramp, [0, 0], 1.5, "door", ctx())).toBe(true);
  });
});

describe("BP-13 buildFlight", () => {
  const up: Floor = { ...FLOOR, id: "floor-1", y: 4 };
  it("a floor at 0 to one at 4 makes 20 steps landing its top at 4", () => {
    const r = ok(buildFlight([0, 0], [0, 7], 1.2, "stairs", FLOOR, up, ctx()));
    const p = prims(r)[0]!;
    expect(p.shape).toBe("stairs");
    expect(p.steps).toBe(20);
    expect(p.size[1]).toBeCloseTo(4);
    expect(p.pos[1] + p.size[1] / 2).toBeCloseTo(4); // top face at the target floor
    expect(p.pos[1] - p.size[1] / 2).toBeCloseTo(0);
  });
  it("a run too short for the tread errors, naming the shortest run", () => {
    const r = buildFlight([0, 0], [0, 5], 1.2, "stairs", FLOOR, up, ctx());
    expect("error" in r).toBe(true);
    expect((r as { error: string }).error).toMatch(/6(\.0)? m/); // 20 steps * 0.3 tread
  });
  it("a ramp has no steps and passes flightBetween errors on", () => {
    const r = ok(buildFlight([0, 0], [0, 7], 1.2, "ramp", FLOOR, up, ctx()));
    expect(prims(r)[0]!.steps).toBeUndefined();
    expect("error" in buildFlight([0, 0], [0, 7], 1.2, "stairs", up, FLOOR, ctx())).toBe(true); // no rise
  });
});

describe("BP-13 buildPillar", () => {
  it("a cylinder by default, a box when square, base on the floor", () => {
    const round = prims(buildPillar([2, 3], ctx()))[0]!;
    expect(round.shape).toBe("cylinder");
    expect(round.size).toEqual([0.6, 3.7, 0.6]);
    expect(round.pos[1] - round.size[1] / 2).toBeCloseTo(FLOOR.y);
    expect(round.pos[0]).toBe(2);
    expect(round.pos[2]).toBe(3);
    expect(prims(buildPillar([2, 3], ctx(), true))[0]!.shape).toBe("box");
  });
});

describe("BP-13 validateLevel", () => {
  it("a room added to a new level validates with no errors", () => {
    const level = newLevel();
    const c = ctx();
    const room = ok(buildRoom(rectPoints([6, 6], [10, 9]), c));
    for (const e of room.entries) {
      const list = (level as unknown as Record<string, unknown[]>)[e.kind] ??= [];
      list.push(e.entry);
    }
    expect(validateLevel(level).errors).toEqual([]);
  });
});
