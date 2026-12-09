import { describe, it, expect } from 'vitest';
import { inFootprint, pickAt, rectSelect, nearestPoint, closestOnSegment, type Footprint } from '../../src/editor/blueprint-pick';

const box = (id: string, pos: [number, number, number], size: [number, number, number], yaw = 0): Footprint =>
  ({ id, pos, size, rot: [0, yaw, 0] });

describe('inFootprint', () => {
  it('yaw 0: points inside and outside', () => {
    const f = box('b', [0, 0, 0], [4, 1, 1], 0);
    expect(inFootprint(f, [1.9, 0.4])).toBe(true);
    expect(inFootprint(f, [2.5, 0])).toBe(false);
    expect(inFootprint(f, [0, 0.6])).toBe(false);
  });
  it('yaw 90: box lies along world z', () => {
    const f = box('b', [0, 0, 0], [4, 1, 1], 90);
    expect(inFootprint(f, [0.4, 1.9])).toBe(true);
    expect(inFootprint(f, [1.9, 0])).toBe(false);
  });
  it('yaw 45: long axis 1.9 out is inside, world-x 1.9 out is not', () => {
    const f = box('b', [0, 0, 0], [4, 1, 1], 45);
    // local +x points world (cos45, -sin45)
    const c = Math.cos(Math.PI / 4);
    expect(inFootprint(f, [1.9 * c, -1.9 * c])).toBe(true);
    expect(inFootprint(f, [1.9, 0])).toBe(false);
  });
  it('pad picks a point just outside', () => {
    const f = box('b', [0, 0, 0], [4, 1, 1], 0);
    expect(inFootprint(f, [2.3, 0], 0.5)).toBe(true);
    expect(inFootprint(f, [2.3, 0], 0)).toBe(false);
  });
});

describe('pickAt', () => {
  it('prefers the small box over the big one', () => {
    const big = box('room', [0, 0, 0], [10, 1, 10], 0);
    const small = box('pillar', [0, 0, 0], [1, 1, 1], 0);
    expect(pickAt([big, small], [0, 0])).toBe('pillar');
    expect(pickAt([big], [5.5, 0])).toBe(null);
  });
});

describe('rectSelect', () => {
  it('works in either corner order', () => {
    const items = [{ id: 'a', pos: [1, 0, 1] as [number, number, number] }, { id: 'b', pos: [10, 0, 10] as [number, number, number] }];
    expect(rectSelect(items, [0, 0], [5, 5])).toEqual(['a']);
    expect(rectSelect(items, [5, 5], [0, 0])).toEqual(['a']);
  });
});

describe('nearestPoint', () => {
  it('returns the nearest within radius, else -1', () => {
    const pts: [number, number][] = [[0, 0], [1, 0], [10, 0]];
    expect(nearestPoint(pts, [0.4, 0], 0.5)).toBe(0);
    expect(nearestPoint(pts, [2, 0], 0.5)).toBe(-1);
  });
});

describe('closestOnSegment', () => {
  it('clamps t to 0..1', () => {
    const a: [number, number] = [0, 0], b: [number, number] = [10, 0];
    const mid = closestOnSegment(a, b, [4, 3]);
    expect(mid.t).toBeCloseTo(0.4);
    expect(mid.dist).toBeCloseTo(3);
    const past = closestOnSegment(a, b, [20, 3]);
    expect(past.t).toBe(1);
    expect(past.at).toEqual([10, 0]);
    const before = closestOnSegment(a, b, [-5, 0]);
    expect(before.t).toBe(0);
  });
});
