import { describe, expect, it } from "vitest";
import { flightBetween, type FlightSpec } from "../../src/editor/blueprint-stairs";

// BP-05: a flight between two floors is one prim: [width, rise, run], its
// bottom on the lower floor, its top face on the upper one, yawed so it
// climbs along local +z.

const D2R = Math.PI / 180;

function specOf(over: Partial<FlightSpec> = {}): FlightSpec {
  return { shape: "stairs", from: [0, 0], toward: [0, 5], width: 1.2, fromY: 0, toY: 3.3, ...over };
}

function ok(f: ReturnType<typeof flightBetween>) {
  if ("error" in f) throw new Error(`unexpected error: ${f.error}`);
  return f;
}

describe("flightBetween, stairs", () => {
  it("gives 3.3 m of rise at 0.2 m steps 17 steps with its top on the floor above", () => {
    const f = ok(flightBetween(specOf()));
    expect(f.steps).toBe(17);
    expect(f.size).toEqual([1.2, 3.3, 5]);
    expect(f.pos[1]).toBeCloseTo(1.65, 6);
    expect(f.pos[1] + f.size[1] / 2).toBeCloseTo(3.3, 6);
    expect(f.pos[1] - f.size[1] / 2).toBeCloseTo(0, 6);
  });

  it("never gives fewer than 2 steps", () => {
    expect(ok(flightBetween(specOf({ toY: 0.1 }))).steps).toBe(2);
    expect(ok(flightBetween(specOf({ toY: 0.4 }))).steps).toBe(2);
  });

  it("points its climb along local +z", () => {
    const D = 5;
    expect(ok(flightBetween(specOf({ toward: [0, D] }))).rot).toEqual([0, 0, 0]); // +z
    expect(ok(flightBetween(specOf({ toward: [D, 0] }))).rot).toEqual([0, 90, 0]); // +x
    expect(ok(flightBetween(specOf({ toward: [0, -D] }))).rot).toEqual([0, 180, 0]); // -z
    expect(ok(flightBetween(specOf({ toward: [-D, 0] }))).rot).toEqual([0, -90, 0]); // -x
    // The centre is run/2 along the climb, so the bottom edge is at `from`.
    const east = ok(flightBetween(specOf({ toward: [D, 0] })));
    expect(east.pos[0]).toBeCloseTo(D / 2, 6);
    expect(east.pos[2]).toBeCloseTo(0, 6);
  });

  it("snaps the yaw to 45 degrees and moves the centre with it", () => {
    const run = 5;
    const a = 40 * D2R; // 40 degrees off +z, toward +x
    const toward: [number, number] = [run * Math.sin(a), run * Math.cos(a)];
    const raw = ok(flightBetween(specOf({ toward })));
    expect(raw.rot[1]).toBeCloseTo(40, 4);
    const snapped = ok(flightBetween(specOf({ toward }), 0.2, 64, 45));
    expect(snapped.rot[1]).toBe(45);
    expect(snapped.size[2]).toBeCloseTo(run, 6); // the run was measured before the snap
    expect(snapped.pos[0]).toBeCloseTo((run / 2) * Math.sin(45 * D2R), 6);
    expect(snapped.pos[2]).toBeCloseTo((run / 2) * Math.cos(45 * D2R), 6);
  });

  it("puts the centre at from plus half the run", () => {
    const f = ok(flightBetween(specOf({ from: [2, -3], toward: [2, 2] })));
    expect(f.pos[0]).toBe(2);
    expect(f.pos[2]).toBeCloseTo(-0.5, 6);
  });

  it("refuses a flight over the step cap, naming it", () => {
    const f = flightBetween(specOf({ toY: 20 }));
    if (!("error" in f)) throw new Error("expected an error");
    expect(f.error).toContain("100");
    expect(f.error).toContain("64");
  });
});

describe("flightBetween, ramps", () => {
  it("carries no steps", () => {
    const f = ok(flightBetween(specOf({ shape: "ramp" })));
    expect("steps" in f).toBe(false);
    expect(f.size).toEqual([1.2, 3.3, 5]);
  });
});

describe("flightBetween, errors", () => {
  const bad = (over: Partial<FlightSpec>) => flightBetween(specOf(over));

  it("refuses a downhill or flat flight", () => {
    expect(bad({ toY: -1 })).toEqual({ error: expect.stringContaining("must rise") });
    expect(bad({ toY: 0 })).toEqual({ error: expect.stringContaining("must rise") });
  });

  it("refuses a run under half a metre", () => {
    expect(bad({ toward: [0.4, 0] })).toEqual({ error: expect.stringContaining("run") });
    expect(bad({ toward: [0, 0] })).toEqual({ error: expect.stringContaining("run") });
  });

  it("refuses a width of zero or less", () => {
    expect(bad({ width: 0 })).toEqual({ error: expect.stringContaining("width") });
    expect(bad({ width: -2 })).toEqual({ error: expect.stringContaining("width") });
  });
});
