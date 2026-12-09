import { describe, expect, it } from "vitest";
import { polygonSlab, rectSlab, type SlabBox } from "../../src/editor/blueprint-slab";
import type { P2 } from "../../src/editor/blueprint-geometry";

// BP-03: a room's floor becomes axis-aligned boxes whose top face is the
// floor. A rectangle is one box; a polygon is a scanline of them.

const T = 0.3;

/** Closed point-in-polygon, used to check the boxes really cover the room. */
function inPolygon(p: P2, poly: P2[]): boolean {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const [xi, zi] = poly[i];
    const [xj, zj] = poly[j];
    const onEdge = Math.abs((xj - xi) * (p[1] - zi) - (p[0] - xi) * (zj - zi)) < 1e-9
      && p[0] >= Math.min(xi, xj) - 1e-9 && p[0] <= Math.max(xi, xj) + 1e-9
      && p[1] >= Math.min(zi, zj) - 1e-9 && p[1] <= Math.max(zi, zj) + 1e-9;
    if (onEdge) return true;
    if ((zi > p[1]) !== (zj > p[1])) {
      const xAt = xi + ((p[1] - zi) / (zj - zi)) * (xj - xi);
      if (p[0] < xAt) inside = !inside;
    }
  }
  return inside;
}

function inBox(b: SlabBox, x: number, z: number, pad = 1e-6): boolean {
  return Math.abs(x - b.pos[0]) <= b.size[0] / 2 + pad && Math.abs(z - b.pos[2]) <= b.size[2] / 2 + pad;
}

function covers(boxes: SlabBox[], p: P2): boolean {
  return boxes.some((b) => inBox(b, p[0], p[1]));
}

describe("rectSlab", () => {
  it("reads the same from either pair of opposite corners", () => {
    const one = rectSlab([1, 2], [7, 9], 3.3, T);
    expect(one).toEqual(rectSlab([7, 9], [1, 2], 3.3, T));
    expect(one).toEqual(rectSlab([7, 2], [1, 9], 3.3, T));
    expect(one.size).toEqual([6, T, 7]);
  });

  it("puts its top face at y", () => {
    const s = rectSlab([0, 0], [4, 4], 5, T);
    expect(s.pos[1]).toBeCloseTo(5 - T / 2, 6);
    expect(s.pos[1] + s.size[1] / 2).toBeCloseTo(5, 6);
  });
});

describe("polygonSlab", () => {
  const RECT: P2[] = [[1, 2], [7, 2], [7, 9], [1, 9]];

  it("gives a rectangle one box, the same as rectSlab", () => {
    const { boxes, over } = polygonSlab(RECT, 3.3, T);
    expect(over).toBe(false);
    expect(boxes).toEqual([rectSlab([1, 2], [7, 9], 3.3, T)]);
  });

  it("does not care about the winding", () => {
    expect(polygonSlab([...RECT].reverse(), 3.3, T)).toEqual(polygonSlab(RECT, 3.3, T));
  });

  it("covers an L with a few boxes", () => {
    const L: P2[] = [[0, 0], [6, 0], [6, 3], [3, 3], [3, 6], [0, 6]];
    const { boxes, over } = polygonSlab(L, 0, T);
    expect(over).toBe(false);
    expect(boxes.length).toBeLessThan(10);
    expect(boxes.length).toBeLessThanOrEqual(4);
    for (let x = 0; x <= 6.0001; x += 0.1) {
      for (let z = 0; z <= 6.0001; z += 0.1) {
        const p: P2 = [+x.toFixed(4), +z.toFixed(4)];
        if (inPolygon(p, L)) expect(covers(boxes, p)).toBe(true);
      }
    }
    // Nothing outside the notch is filled.
    expect(covers(boxes, [5, 5])).toBe(false);
  });

  it("covers a triangle at its corners", () => {
    const tri: P2[] = [[0, 0], [10, 0], [0, 7]];
    const { boxes } = polygonSlab(tri, 0, T);
    const cx = (0 + 10 + 0) / 3;
    const cz = (0 + 0 + 7) / 3;
    for (const v of tri) {
      const dx = cx - v[0];
      const dz = cz - v[1];
      const len = Math.hypot(dx, dz);
      const p: P2 = [v[0] + (dx / len) * 0.2, v[1] + (dz / len) * 0.2];
      expect(inPolygon(p, tri)).toBe(true);
      expect(covers(boxes, p)).toBe(true);
    }
  });

  it("covers a slanted quad along its whole edge", () => {
    const quad: P2[] = [[0, 0], [8, 0], [4, 5], [0, 5]];
    const { boxes } = polygonSlab(quad, 0, T);
    for (let z = 0.05; z < 5; z += 0.05) {
      for (let x = 0.05; x < 8; x += 0.1) {
        const p: P2 = [+x.toFixed(4), +z.toFixed(4)];
        if (inPolygon(p, quad)) expect(covers(boxes, p)).toBe(true);
      }
    }
  });

  it("stays under the cap for a 10 m diamond and reports over when capped", () => {
    const diamond: P2[] = [[5, 0], [10, 5], [5, 10], [0, 5]];
    const room = polygonSlab(diamond, 0, T);
    expect(room.over).toBe(false);
    expect(room.boxes.length).toBeLessThan(200);
    const capped = polygonSlab(diamond, 0, T, 0.5, 3);
    expect(capped.over).toBe(true);
    expect(capped.boxes).toHaveLength(3);
  });

  it("returns nothing for a degenerate ring", () => {
    expect(polygonSlab([], 0, T)).toEqual({ boxes: [], over: false });
    expect(polygonSlab([[0, 0], [4, 0]], 0, T)).toEqual({ boxes: [], over: false });
    expect(polygonSlab([[0, 0], [4, 0], [8, 0]], 0, T)).toEqual({ boxes: [], over: false });
    expect(polygonSlab([[0, 0], [0, 0], [4, 0], [4, 4], [4, 4], [0, 4]], 0, T).boxes).toEqual([
      rectSlab([0, 0], [4, 4], 0, T),
    ]);
  });

  it("accepts a ring that repeats its first point", () => {
    const ring: P2[] = [[0, 0], [4, 0], [4, 4], [0, 4], [0, 0]];
    expect(polygonSlab(ring, 1, T).boxes).toEqual([rectSlab([0, 0], [4, 4], 1, T)]);
  });
});
