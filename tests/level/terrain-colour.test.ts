import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { colorAt, flatTerrain } from "../../src/level/terrain";
import type { Terrain } from "../../src/level/format";

// R4-21: colorAt blends the layer colours across the same two triangles as
// the mesh, in linear space.

const LAYERS: Terrain["layers"] = [
  { surface: "grass", colour: "#b6ff3b" },
  { surface: "rock", colour: "#6f6788" },
];

function expectColor(c: THREE.Color, hex: string, places = 5) {
  const want = new THREE.Color(hex);
  expect(c.r).toBeCloseTo(want.r, places);
  expect(c.g).toBeCloseTo(want.g, places);
  expect(c.b).toBeCloseTo(want.b, places);
}

describe("R4-21 terrain colour", () => {
  it("returns layer 0's colour with no paint", () => {
    const t = flatTerrain([0, 0], 0, 4, 4, 1, LAYERS);
    expectColor(colorAt(t, 0.5, 0.5)!, "#b6ff3b");
  });

  it("blends across both triangle splits", () => {
    const t = flatTerrain([1, 1], 0, 2, 2, 1, LAYERS); // origin (0,0)
    const L = LAYERS.length;
    t.paint = new Array(9 * L).fill(0);
    for (let v = 0; v < 9; v++) t.paint[v * L] = 255;
    t.paint[2] = 0; t.paint[3] = 255; // vertex 1 (i=1, j=0): layer 1 full
    t.paint[3 * L] = 0; t.paint[3 * L + 1] = 255; // vertex 3 (i=0, j=1): layer 1 full

    const a = new THREE.Color("#b6ff3b");
    const b = new THREE.Color("#6f6788");
    // Vertex 0 (0,0) layer0, vertex 1 (1,0) layer1, vertex 3 (0,1) layer0, vertex 4 (1,1) layer0.
    // u>=v branch, point u=0.75 v=0.25: c00 + u*(c10-c00) + v*(c11-c10).
    const u = 0.75, v = 0.25;
    const want = new THREE.Color(
      a.r + u * (b.r - a.r) + v * (a.r - b.r),
      a.g + u * (b.g - a.g) + v * (a.g - b.g),
      a.b + u * (b.b - a.b) + v * (a.b - b.b),
    );
    const got = colorAt(t, 0.75, 0.25)!;
    expect(got.r).toBeCloseTo(want.r, 6);
    expect(got.g).toBeCloseTo(want.g, 6);
    expect(got.b).toBeCloseTo(want.b, 6);

    // Lower-left triangle branch, u=0.1 v=0.6: c00 + v*(c01-c00) + u*(c11-c01).
    // c00 = a, c01 = b (vertex 3), c11 = a.
    const want2 = new THREE.Color(
      a.r + 0.6 * (b.r - a.r) + 0.1 * (a.r - b.r),
      a.g + 0.6 * (b.g - a.g) + 0.1 * (a.g - b.g),
      a.b + 0.6 * (b.b - a.b) + 0.1 * (a.b - b.b),
    );
    const got2 = colorAt(t, 0.1, 0.6)!;
    expect(got2.r).toBeCloseTo(want2.r, 6);
    expect(got2.g).toBeCloseTo(want2.g, 6);
    expect(got2.b).toBeCloseTo(want2.b, 6);
  });

  it("returns null off the terrain", () => {
    const t = flatTerrain([2, -3], 1, 12, 8, 1, LAYERS);
    expect(colorAt(t, t.origin[0] - 0.01, 0)).toBeNull();
    expect(colorAt(t, 2, t.origin[2] + 8.01)).toBeNull();
    expect(colorAt(t, t.origin[0] + 12, t.origin[2])).not.toBeNull();
  });
});
