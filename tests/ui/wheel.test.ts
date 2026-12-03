import { describe, it, expect } from "vitest";
import { pickRing, pickNode, nodeAngle, angDiff } from "../../src/ui/wheel";

const BLASTERS = { innerRadiusPx: 85, outerRadiusPx: 165 };
const MELEE = { innerRadiusPx: 16, outerRadiusPx: 70 };

describe("wheel: node order and angles", () => {
  it("places the first node at the top (angle -90 degrees)", () => {
    expect(nodeAngle(0, 4)).toBeCloseTo(-Math.PI / 2);
  });
  it("spaces the nodes evenly around the circle", () => {
    const a0 = nodeAngle(0, 4);
    const a1 = nodeAngle(1, 4);
    const a2 = nodeAngle(2, 4);
    expect(angDiff(a1, a0)).toBeCloseTo(Math.PI / 2);
    expect(angDiff(a2, a1)).toBeCloseTo(Math.PI / 2);
  });
});

describe("wheel: pickRing", () => {
  it("selects the node nearest the pointer angle", () => {
    // Four nodes: top, right, bottom, left.
    expect(pickRing(4, 130, -Math.PI / 2, 85, 165)).toBe(0);
    expect(pickRing(4, 130, 0, 85, 165)).toBe(1);
    expect(pickRing(4, 130, Math.PI / 2, 85, 165)).toBe(2);
    expect(pickRing(4, 130, Math.PI, 85, 165)).toBe(3);
  });
  it("returns -1 inside the inner radius (no selection)", () => {
    expect(pickRing(4, 50, -Math.PI / 2, 85, 165)).toBe(-1);
  });
  it("returns -1 outside the outer radius", () => {
    expect(pickRing(4, 200, -Math.PI / 2, 85, 165)).toBe(-1);
  });
  it("returns -1 for an empty ring", () => {
    expect(pickRing(0, 130, -Math.PI / 2, 85, 165)).toBe(-1);
  });
  it("keeps the nearest node for a slightly-off pointer", () => {
    // Pointer 20 degrees off top leans toward the top node.
    expect(pickRing(4, 130, -Math.PI / 2 + 0.35, 85, 165)).toBe(0);
  });
});

describe("wheel: pickNode", () => {
  it("routes a pointer inside the melee band to the melee ring", () => {
    const pick = pickNode(50, -Math.PI / 2, 4, 2, BLASTERS, MELEE);
    expect(pick).not.toBeNull();
    expect(pick!.ring).toBe("melee");
    expect(pick!.index).toBe(0);
  });
  it("routes a pointer in the outer band to the blaster ring", () => {
    const pick = pickNode(130, 0, 4, 2, BLASTERS, MELEE);
    expect(pick).not.toBeNull();
    expect(pick!.ring).toBe("blasters");
    expect(pick!.index).toBe(1);
  });
  it("returns null when the pointer is in the gap between the rings", () => {
    expect(pickNode(77, 0, 4, 2, BLASTERS, MELEE)).toBeNull();
  });
  it("returns null when the blaster band has no owned blasters", () => {
    expect(pickNode(130, 0, 0, 1, BLASTERS, MELEE)).toBeNull();
  });
  it("routes to the blaster ring only when melee weapons do not exist, in the blaster band", () => {
    expect(pickNode(130, 0, 4, 0, BLASTERS, MELEE)?.ring).toBe("blasters");
  });
});
