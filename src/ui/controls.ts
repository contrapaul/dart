import config from "../../data/input.json";
import type { Action } from "../core/input";

// The controls card (2026-12-16): what each key does, on the loading screen
// and beside the pause menu. The keys are read from data/input.json, so the
// card cannot drift from the real bindings. The list is pure, so it is tested
// headless; drawControls puts it on the page.

export interface ControlRow {
  does: string;
  keys: string;
  /** The actions the row covers. The test checks that none is left out. */
  actions: Action[];
}

const KEYS = config.keyboard as Partial<Record<Action, string[]>>;
const MOUSE = config.mouse as Partial<Record<Action, number[]>>;
const CLICKS = ["Left click", "Middle click", "Right click"];

/** A key code as it is printed on the key: KeyW is W, Digit1 is 1. */
export function keyName(code: string): string {
  if (code === "ShiftLeft") return "Left Shift";
  return code.replace(/^(Key|Digit)/, "");
}

/** Every key and mouse button of one action: "F or Middle click". */
function keysOf(action: Action): string {
  return [
    ...(KEYS[action] ?? []).map(keyName),
    ...(MOUSE[action] ?? []).map((b) => CLICKS[b] ?? `Mouse ${b + 1}`),
  ].join(" or ");
}
const first = (action: Action) => keyName(KEYS[action]![0]!);

export function controlRows(): ControlRow[] {
  const row = (does: string, action: Action): ControlRow => ({ does, keys: keysOf(action), actions: [action] });
  const move: Action[] = ["moveForward", "moveLeft", "moveBack", "moveRight"];
  const blasters = (Object.keys(KEYS) as Action[]).filter((a) => a.startsWith("weapon"));
  return [
    { does: "Move", keys: move.map(first).join(" "), actions: move },
    { does: "Look", keys: "Mouse", actions: [] },
    row("Jump", "jump"),
    row("Sprint", "sprint"),
    row("Dash", "dash"),
    row("Shoot", "fire"),
    row("Reload", "reload"),
    { does: "Zoom (some blasters)", keys: `Hold ${keysOf("zoom")}`, actions: ["zoom"] },
    {
      does: "Change blaster",
      keys: `${first(blasters[0]!)} to ${first(blasters.at(-1)!)} or Mouse wheel`,
      actions: [...blasters, "weaponNext", "weaponPrev"],
    },
    { does: "Slow time, pick a weapon", keys: `Hold ${keyName(config.slowTime.key)}`, actions: ["time"] },
    row("Shield", "shield"),
    { does: "Throw shield", keys: `${keysOf("fire")}, shield up`, actions: [] },
    { does: "Parry", keys: "Shield up just before a hit", actions: [] },
    { does: "Charge a Foamer", keys: `${keysOf("dash")}, shield up`, actions: [] },
    row("Melee", "melee"),
    { does: "Finish a wobbling Foamer", keys: `${first("melee")}, close up`, actions: [] },
    { does: "Or vacuum it for ammo", keys: `${first("use")}, close up`, actions: [] },
    row("Use a station or button", "use"),
    { does: "Pause", keys: `Esc or ${keysOf("pause")}`, actions: ["pause"] },
    row("Sound on or off", "mute"),
  ];
}

/** Fills every controls list on the page. */
export function drawControls(root: ParentNode = document): void {
  for (const list of root.querySelectorAll<HTMLElement>(".controls dl")) {
    list.replaceChildren(...controlRows().map((r) => {
      const pair = document.createElement("div");
      const does = document.createElement("dt");
      does.textContent = r.does;
      const keys = document.createElement("dd");
      keys.textContent = r.keys;
      pair.append(does, keys);
      return pair;
    }));
  }
}
