import { beforeEach, describe, expect, it } from "vitest";
import { BEST_KEY, MAX_BESTS, bestTime, cardRows, levelPrint, recordTime } from "../../src/game/results";
import { newLevel } from "../../src/editor/doc";

// The result card: best times per level in localStorage, and the rows.
let kept: Map<string, string>;
beforeEach(() => {
  kept = new Map();
  (globalThis as Record<string, unknown>).window = {
    localStorage: { getItem: (k: string) => kept.get(k) ?? null, setItem: (k: string, v: string) => void kept.set(k, v) },
  };
});

describe("best times", () => {
  it("keeps the fastest run in whole seconds and returns the best before it", () => {
    expect(recordTime("a", "p", 90.8)).toBeNull();
    expect(bestTime("a", "p")).toBe(90);
    expect(recordTime("a", "p", 100)).toBe(90);
    expect(bestTime("a", "p")).toBe(90);
    expect(recordTime("a", "p", 80)).toBe(90);
    expect(bestTime("a", "p")).toBe(80);
  });

  it("a changed level starts again, a renamed one keeps its time", () => {
    const level = newLevel();
    const print = levelPrint(level);
    recordTime("a", print, 50);
    level.meta = { ...level.meta, name: "Renamed", author: "Sam" };
    expect(bestTime("a", levelPrint(level))).toBe(50);
    level.playerStart = { ...level.playerStart, yaw: level.playerStart.yaw + 1 };
    expect(bestTime("a", levelPrint(level))).toBeNull();
    expect(recordTime("a", levelPrint(level), 70)).toBeNull();
    expect(bestTime("a", levelPrint(level))).toBe(70);
  });

  it("has a hard cap, oldest out first", () => {
    for (let i = 0; i <= MAX_BESTS; i++) recordTime(`l${i}`, "p", 10);
    expect(JSON.parse(kept.get(BEST_KEY)!)).toHaveLength(MAX_BESTS);
    expect(bestTime("l0", "p")).toBeNull();
    expect(bestTime(`l${MAX_BESTS}`, "p")).toBe(10);
  });

  it("blocked or damaged storage is no best, not a crash", () => {
    for (const bad of ["{", "{}", "[null, 3, {\"id\":\"a\"}]"]) {
      kept.set(BEST_KEY, bad);
      expect(bestTime("a", "p")).toBeNull();
    }
    (globalThis as Record<string, unknown>).window = {};
    expect(recordTime("a", "p", 5)).toBeNull();
  });
});

describe("the card's rows", () => {
  const run = { seconds: 65.9, target: 90, finishers: 3, parries: 2, health: 40.2, healthMax: 100 };
  const row = (rows: ReturnType<typeof cardRows>, label: string) => rows.find((r) => r.label === label);

  it("a first finish shows its own time as the best, with no cheer", () => {
    const rows = cardRows(run, null);
    expect(rows.map((r) => [r.label, r.value])).toEqual([
      ["Time", "1:05"], ["Target", "1:30"], ["Best", "1:05"],
      ["Finishers", "3"], ["Parries", "2"], ["Health left", "41 of 100"],
    ]);
    expect(row(rows, "Target")!.note).toBe("Beaten");
    expect(row(rows, "Best")!.note).toBeUndefined();
  });

  it("says New best only when the old one is beaten", () => {
    expect(row(cardRows(run, 70), "Best")).toEqual({ label: "Best", value: "1:05", note: "New best" });
    expect(row(cardRows(run, 65), "Best")).toEqual({ label: "Best", value: "1:05", note: undefined });
    expect(row(cardRows(run, 60), "Best")!.value).toBe("1:00");
  });

  it("no Best row on a Map Builder test run, no Target row without one", () => {
    const rows = cardRows({ ...run, target: 0 }, undefined);
    expect(row(rows, "Best")).toBeUndefined();
    expect(row(rows, "Target")).toBeUndefined();
  });
});
