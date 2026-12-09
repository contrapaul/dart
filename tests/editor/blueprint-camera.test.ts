import { describe, it, expect } from 'vitest';
import { worldToScreen, screenToWorld, zoomAt, panBy, fitBounds, visibleWorld, type PlanCam } from '../../src/editor/blueprint-camera';

const cam: PlanCam = { cx: 10, cz: 5, scale: 20, w: 800, h: 600 };

describe('worldToScreen / screenToWorld', () => {
  it('round-trips at two scales', () => {
    for (const scale of [5, 40]) {
      const c = { ...cam, scale };
      const p: [number, number] = [7.3, 2.1];
      const s = worldToScreen(c, p);
      const back = screenToWorld(c, s);
      expect(back[0]).toBeCloseTo(p[0], 5);
      expect(back[1]).toBeCloseTo(p[1], 5);
    }
  });
  it('world centre maps to screen centre', () => {
    expect(worldToScreen(cam, [10, 5])).toEqual([400, 300]);
  });
});

describe('zoomAt', () => {
  it('keeps the world point under the cursor fixed', () => {
    const s: [number, number] = [600, 150];
    const z = zoomAt(cam, s, 1.5, 2, 200);
    const back = screenToWorld(z, s);
    const before = screenToWorld(cam, s);
    expect(back[0]).toBeCloseTo(before[0], 4);
    expect(back[1]).toBeCloseTo(before[1], 4);
  });
  it('clamps at both ends', () => {
    const s: [number, number] = [100, 100];
    expect(zoomAt(cam, s, 1000, 2, 200).scale).toBe(200);
    expect(zoomAt(cam, s, 0.0001, 2, 200).scale).toBe(2);
  });
});

describe('panBy', () => {
  it('moves every world point 10 px right on screen', () => {
    const p: [number, number] = [12, 3];
    const before = worldToScreen(cam, p);
    const p2 = panBy(cam, 10, 0);
    const after = worldToScreen(p2, p);
    expect(after[0] - before[0]).toBeCloseTo(10, 5);
    expect(after[1] - before[1]).toBeCloseTo(0, 5);
  });
});

describe('fitBounds', () => {
  it('shows all four corners inside the margin, centred', () => {
    const f = fitBounds([0, 0], [32, 32], 800, 600, 24, 2, 200);
    expect(f.cx).toBeCloseTo(16);
    expect(f.cz).toBeCloseTo(16);
    for (const p of [[0, 0], [32, 0], [0, 32], [32, 32]] as [number, number][]) {
      const s = worldToScreen(f, p);
      expect(s[0]).toBeGreaterThanOrEqual(24 - 1e-3);
      expect(s[0]).toBeLessThanOrEqual(800 - 24 + 1e-3);
      expect(s[1]).toBeGreaterThanOrEqual(24 - 1e-3);
      expect(s[1]).toBeLessThanOrEqual(600 - 24 + 1e-3);
    }
  });
  it('does not divide by zero on a zero-size box', () => {
    const f = fitBounds([4, 4], [4, 4], 800, 600, 24, 2, 200);
    expect(isFinite(f.scale)).toBe(true);
    expect(f.cx).toBe(4);
  });
});

describe('visibleWorld', () => {
  it('matches the screen extent', () => {
    const v = visibleWorld(cam);
    expect(v.max[0] - v.min[0]).toBeCloseTo(800 / 20, 5);
    expect(v.max[1] - v.min[1]).toBeCloseTo(600 / 20, 5);
  });
});
