import { describe, expect, it } from "vitest";
import yard from "../../data/levels/r5-yard.json";
import tiers from "../../data/levels/r5-tiers.json";
import ring from "../../data/levels/r5-ring.json";
import type { Level, Prim, Vec3 } from "../../src/level/format";
import { validateLevel } from "../../src/level/validate";
import { TriggerRunner, type TriggerHost } from "../../src/level/triggers";

// R5 (Paul, 2026-12-08): three fast sample levels with the blasters spread
// around the map. These check what a play test would trip on first.

const LEVELS: [string, Level][] = [
  ["r5-yard", yard as unknown as Level],
  ["r5-tiers", tiers as unknown as Level],
  ["r5-ring", ring as unknown as Level],
];

/** A point stands on something: inside an unrotated solid box's x and z
 *  and level with its top, or on a stairs or ramp top end (a pickup on a
 *  stair is not wanted, so only boxes count). */
function standsOn(p: Vec3, prims: Prim[]): boolean {
  return prims.some((q) => {
    if (q.behaviour !== "solid" && q.behaviour !== "breakable") return false;
    if (q.shape !== "box" || (q.rot && q.rot.some((v) => v !== 0))) return false;
    const top = q.pos[1] + q.size[1] / 2;
    return Math.abs(top - p[1]) < 0.05
      && Math.abs(p[0] - q.pos[0]) <= q.size[0] / 2
      && Math.abs(p[2] - q.pos[2]) <= q.size[2] / 2;
  });
}

/** Inside a solid box (not just on its top). */
function insideSolid(p: Vec3, prims: Prim[]): string | null {
  for (const q of prims) {
    if (q.behaviour === "hazard" || q.behaviour === "decor") continue;
    const h = [q.size[0] / 2, q.size[1] / 2, q.size[2] / 2];
    const turned = q.rot && q.rot[1] % 180 !== 0 ? [h[2], h[1], h[0]] : h;
    if (Math.abs(p[0] - q.pos[0]) < turned[0] - 0.01
      && p[1] > q.pos[1] - turned[1] - 0.01 && p[1] < q.pos[1] + turned[1] - 0.05
      && Math.abs(p[2] - q.pos[2]) < turned[2] - 0.01) return q.id;
  }
  return null;
}

describe.each(LEVELS)("R5 sample level %s", (_name, level) => {
  const prims = level.prims ?? [];

  it("validates with no errors", () => {
    expect(validateLevel(level).errors).toEqual([]);
  });

  it("starts with one blaster and has at least four more to find, none at the start", () => {
    expect(level.start?.blasters).toEqual(["B01"]);
    const found = (level.pickups ?? []).filter((p) => p.type === "blaster");
    expect(found.length).toBeGreaterThanOrEqual(4);
    const s = level.playerStart.pos;
    for (const p of found) expect(Math.hypot(p.pos[0] - s[0], p.pos[2] - s[2])).toBeGreaterThan(8);
  });

  it("puts every pickup, Foamer, spawn point and the start on a floor, not in a wall", () => {
    const spots: [string, Vec3][] = [
      ["start", level.playerStart.pos],
      ...(level.pickups ?? []).map((p): [string, Vec3] => [`pickup ${p.id}`, p.pos]),
      ...(level.foamers ?? []).map((f): [string, Vec3] => [`foamer ${f.id}`, f.pos]),
      ...(level.spawnPoints ?? []).map((r): [string, Vec3] => [`spawn ${r.id}`, r.pos]),
    ];
    const bad = spots.flatMap(([name, p]) => {
      const inside = insideSolid(p, prims);
      if (inside) return [`${name} inside ${inside}`];
      return standsOn(p, prims) ? [] : [`${name} stands on nothing`];
    });
    expect(bad).toEqual([]);
  });

  it("every placed Foamer runs faster than its type", () => {
    for (const f of level.foamers ?? []) {
      expect((f.tuning?.rig as { speed?: number } | undefined)?.speed, f.id).toBeGreaterThan(0);
    }
  });

  it("opens the exit once everything is down", () => {
    const log: string[] = [];
    const spawned = new Map<string, number>();
    const host: TriggerHost = {
      spawnOne: (_f, _at, tag) => { log.push(`spawn ${tag}`); spawned.set(tag, (spawned.get(tag) ?? 0) + 1); },
      wake: (ids) => log.push(`wake ${ids}`),
      show: () => {}, hide: () => {},
      open: (d) => log.push(`open ${d}`),
      close: () => {}, message: () => {}, checkpoint: () => {},
    };
    const r = new TriggerRunner(level, host);
    r.start();
    // Walk every zone in turn, waiting long enough for any timed trigger.
    const zones = level.zones ?? [];
    for (let round = 0; round < 6 && !log.includes("open exit-door"); round++) {
      for (const z of [...zones.map((zz) => zz.pos), level.playerStart.pos]) {
        for (let i = 0; i < 400; i++) r.update(0.1, z);
      }
      for (const f of level.foamers ?? []) r.killed(f.id);
      for (const [tag, n] of spawned) for (let i = 0; i < n; i++) r.killed(tag);
      spawned.clear();
    }
    expect(log).toContain("open exit-door");
  });
});
