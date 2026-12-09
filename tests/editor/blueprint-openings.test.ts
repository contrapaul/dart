// BP-04: doors and windows cut into a wall run, with no boolean geometry:
// the run is split, and boxes go over (and under) each gap.
import { describe, expect, it } from "vitest";
import { wallWithOpenings, type OpeningResult } from "../../src/editor/blueprint-openings";
import type { P2 } from "../../src/editor/blueprint-geometry";

const spec = { y: 0, height: 3, thickness: 0.2 };
const cfg = { doorHeight: 2.1, sillHeight: 0.9, windowHeight: 1.4 };
const ok = (r: OpeningResult) => {
  if ("error" in r) throw new Error(r.error);
  return r;
};
/** The x extent of a yaw-0 box. */
const span = (b: { pos: number[]; size: number[] }) => [b.pos[0]! - b.size[0]! / 2, b.pos[0]! + b.size[0]! / 2];

describe("BP-04 openings", () => {
  const run: P2[] = [[0, 0], [10, 0]];

  it("a door at 4 m on a 10 m run: two side walls, a lintel and the door", () => {
    const r = ok(wallWithOpenings(run, spec, [{ kind: "door", at: 4, width: 1 }], cfg));
    const full = r.boxes.filter((b) => b.size[1] === 3);
    expect(full.map(span)).toEqual([[0, 3.5], [4.5, 10]]);
    const lintel = r.boxes.find((b) => b.size[1] !== 3)!;
    expect(span(lintel)).toEqual([3.5, 4.5]);
    expect(lintel.pos[1]).toBeCloseTo((2.1 + 3) / 2);
    expect(lintel.size[1]).toBeCloseTo(0.9);
    expect(r.doors).toEqual([{ pos: [4, 1.05, 0], size: [1, 2.1, 0.2], rotY: 0 }]);
    // No full height box spans the gap.
    expect(full.map(span).some(([a, b]) => a! < 4 && b! > 4)).toBe(false);
  });

  it("a window gets a sill and a head and no door", () => {
    const r = ok(wallWithOpenings(run, spec, [{ kind: "window", at: 5, width: 2 }], cfg));
    expect(r.doors).toEqual([]);
    const parts = r.boxes.filter((b) => b.size[1] !== 3);
    expect(parts).toHaveLength(2);
    const sill = parts.find((b) => b.pos[1] < 1)!;
    const head = parts.find((b) => b.pos[1] > 1)!;
    expect(sill.size[1]).toBeCloseTo(0.9);
    expect(head.pos[1] - head.size[1] / 2).toBeCloseTo(0.9 + 1.4);
    expect(head.pos[1] + head.size[1] / 2).toBeCloseTo(3);
  });

  it("keeps the wall's corner extensions around an L", () => {
    const l: P2[] = [[0, 0], [6, 0], [6, 6]];
    const r = ok(wallWithOpenings(l, spec, [{ kind: "door", at: 9, width: 1 }], cfg));
    // The first segment is untouched, extended by half the thickness at the corner.
    expect(r.boxes[0]!.size[0]).toBeCloseTo(6.1);
    // The door is 3 m along the second segment, which runs along +z.
    expect(r.doors[0]!.pos).toEqual([6, 1.05, 3]);
    expect(r.doors[0]!.rotY).toBeCloseTo(-90);
  });

  it("a wall at a height takes its floor's y", () => {
    const r = ok(wallWithOpenings(run, { ...spec, y: 3.3 }, [{ kind: "door", at: 5, width: 1 }], cfg));
    expect(r.doors[0]!.pos[1]).toBeCloseTo(3.3 + 1.05);
  });

  it("refuses an opening off the run, across a corner, or overlapping another", () => {
    expect("error" in wallWithOpenings(run, spec, [{ kind: "door", at: 9.8, width: 1 }], cfg)).toBe(true);
    expect("error" in wallWithOpenings([[0, 0], [6, 0], [6, 6]], spec, [{ kind: "door", at: 6, width: 1 }], cfg)).toBe(true);
    expect("error" in wallWithOpenings(run, spec, [{ kind: "door", at: 4, width: 1 }, { kind: "window", at: 4.8, width: 1 }], cfg)).toBe(true);
    expect("error" in wallWithOpenings(run, { ...spec, height: 2 }, [{ kind: "door", at: 4, width: 1 }], cfg)).toBe(true);
  });

  it("with no openings it is the plain wall", () => {
    const r = ok(wallWithOpenings(run, spec, [], cfg));
    expect(r.boxes).toHaveLength(1);
    expect(r.doors).toEqual([]);
  });
});
