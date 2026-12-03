import { describe, expect, it } from "vitest";
import { blastKickDeg, totalKickDeg } from "../../src/render/blast-kick";

const FX = { kickDeg: 2.5, kickRangeMetres: 12 };

describe("blastKickDeg", () => {
  it("is full at and inside the blast's own radius", () => {
    expect(blastKickDeg(0, 2, 1, FX, false)).toBeCloseTo(2.5);
    expect(blastKickDeg(2, 2, 1, FX, false)).toBeCloseTo(2.5);
  });
  it("falls linearly to zero at kickRangeMetres", () => {
    expect(blastKickDeg(7, 2, 1, FX, false)).toBeCloseTo(2.5 * (1 - 5 / 10));
    expect(blastKickDeg(12, 2, 1, FX, false)).toBe(0);
    expect(blastKickDeg(20, 2, 1, FX, false)).toBe(0);
  });
  it("scales by the profile", () => {
    expect(blastKickDeg(0, 2, 0.3, FX, false)).toBeCloseTo(0.75);
  });
  it("is off under reduce-shake", () => {
    expect(blastKickDeg(0, 2, 1, FX, true)).toBe(0);
  });
});

describe("totalKickDeg", () => {
  it("sums blasts and caps at fx.kickDeg", () => {
    expect(totalKickDeg([1, 1, 1], 2.5)).toBeCloseTo(2.5);
    expect(totalKickDeg([1, 0.5], 2.5)).toBeCloseTo(1.5);
    expect(totalKickDeg([], 2.5)).toBe(0);
  });
});
