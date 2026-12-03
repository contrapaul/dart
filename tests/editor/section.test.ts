import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { keepPoint, markerVisible, sectionPlane } from "../../src/editor/section";

// R4-25: the plane keeps the right side (y <= height); keepPoint and
// markerVisible are consistent; a pick filtered by keepPoint does not
// return a hidden hit.

describe("sectionPlane", () => {
  it("keeps points at or below the height", () => {
    const plane = sectionPlane(2.5);
    expect(plane.normal.y).toBe(-1);
    expect(plane.constant).toBe(2.5);
    // THREE.Plane.distanceToPoint is signed: negative is clipped away.
    expect(plane.distanceToPoint(new THREE.Vector3(0, 2.5, 0))).toBeCloseTo(0);
    expect(plane.distanceToPoint(new THREE.Vector3(0, 2.4, 0))).toBeGreaterThan(0);
    expect(plane.distanceToPoint(new THREE.Vector3(0, 3, 0))).toBeLessThan(0);
  });
});

describe("keepPoint", () => {
  it("keeps y at or below height", () => {
    expect(keepPoint(2.5, 2.5)).toBe(true);
    expect(keepPoint(0, 2.5)).toBe(true);
    expect(keepPoint(3, 2.5)).toBe(false);
  });
});

describe("markerVisible", () => {
  it("agrees with keepPoint", () => {
    for (const y of [-1, 0, 2.5, 3, 10]) {
      expect(markerVisible(y, 2.5)).toBe(keepPoint(y, 2.5));
    }
  });
});

describe("a pick filtered by keepPoint", () => {
  it("does not return a hit above the plane", () => {
    const height = 2.5;
    const hits = [
      { point: new THREE.Vector3(0, 4, 0), id: "high" },
      { point: new THREE.Vector3(0, 1, 0), id: "low" },
    ];
    const visible = hits.filter((h) => keepPoint(h.point.y, height));
    expect(visible.map((h) => h.id)).toEqual(["low"]);
  });
});
