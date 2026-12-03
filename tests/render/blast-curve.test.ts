import { describe, expect, it } from "vitest";
import { sampleCurve, type CurveSample } from "../../src/render/blast-curve";
import fxJson from "../../data/explosion.json";

const FX = fxJson.fx;
const out: CurveSample = { scale: 0, opacity: 0 };

describe("sampleCurve", () => {
  it("starts small and visible, and ends invisible at its duration", () => {
    const flash = sampleCurve(FX.flash, 0, 2, out);
    expect(flash.scale).toBe(2 * FX.flash.scaleStart);
    expect(flash.scale).toBeLessThan(2);
    expect(flash.opacity).toBe(FX.flash.opacityStart);
    expect(flash.opacity).toBeGreaterThan(0);

    const ended = sampleCurve(FX.flash, FX.flash.durationSeconds, 2, out);
    expect(ended.opacity).toBe(0);
    expect(ended.scale).toBe(2 * FX.flash.scaleEnd);

    const ring = sampleCurve(FX.ring, 0, 2, out);
    expect(ring.scale).toBe(2 * FX.ring.scaleStart);
    expect(ring.opacity).toBeGreaterThan(0);
    expect(sampleCurve(FX.ring, FX.ring.durationSeconds, 2, out).opacity).toBe(0);
  });

  it("a bigger radius gives a bigger scale at the same age", () => {
    const small = sampleCurve(FX.flash, 0.06, 1, out).scale;
    const big = sampleCurve(FX.flash, 0.06, 4, out).scale;
    expect(big).toBeCloseTo(small * 4);
    expect(big).toBeGreaterThan(small);
  });

  it("fades and grows through the layer's life", () => {
    for (const layer of [FX.flash, FX.ring]) {
      const d = layer.durationSeconds;
      const aScale = sampleCurve(layer, d * 0.3, 2, out).scale;
      const aOpacity = sampleCurve(layer, d * 0.3, 2, out).opacity;
      const bScale = sampleCurve(layer, d * 0.8, 2, out).scale;
      const bOpacity = sampleCurve(layer, d * 0.8, 2, out).opacity;
      expect(bScale).toBeGreaterThan(aScale);
      expect(bOpacity).toBeLessThan(aOpacity);
      expect(bOpacity).toBeGreaterThan(0);
    }
  });
});
