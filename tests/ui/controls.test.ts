import { describe, expect, it } from "vitest";
import { ACTIONS } from "../../src/core/input";
import { controlRows, keyName } from "../../src/ui/controls";
import ARENA_HTML from "../../arena.html?raw";

// The controls card reads its keys from data/input.json.
describe("the controls card", () => {
  const keys = (does: string) => controlRows().find((r) => r.does === does)!.keys;

  it("names keys as they are printed on the keyboard", () => {
    expect(["KeyW", "Digit1", "Space", "ShiftLeft"].map(keyName)).toEqual(["W", "1", "Space", "Left Shift"]);
  });

  it("covers every action the game has but the debug blast", () => {
    const listed = controlRows().flatMap((r) => r.actions);
    expect([...listed].sort()).toEqual(ACTIONS.filter((a) => a !== "debugBlast").sort());
  });

  it("shows the bound keys and mouse buttons", () => {
    expect(keys("Move")).toBe("W A S D");
    expect(keys("Shoot")).toBe("Left click");
    expect(keys("Melee")).toBe("F or Middle click");
    expect(keys("Change blaster")).toBe("1 to 9 or Mouse wheel");
    expect(keys("Slow time, pick a weapon")).toBe("Hold Q");
    for (const r of controlRows()) expect(r.keys, r.does).not.toMatch(/undefined|Key|Digit|^$/);
  });

  it("is on the loading screen and in the pause menu", () => {
    const [overlay, pause] = [ARENA_HTML.indexOf('id="overlay"'), ARENA_HTML.indexOf('id="pausemenu"')];
    const spots = [...ARENA_HTML.matchAll(/class="controls/g)].map((m) => m.index!);
    expect(spots).toHaveLength(2);
    expect(spots[0]).toBeGreaterThan(overlay);
    expect(spots[0]).toBeLessThan(ARENA_HTML.indexOf('id="hud"'));
    expect(spots[1]).toBeGreaterThan(pause);
    expect(spots[1]).toBeLessThan(ARENA_HTML.indexOf('id="settings"'));
  });
});
