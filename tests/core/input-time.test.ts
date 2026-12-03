import { afterEach, describe, expect, it } from "vitest";
import { Input } from "../../src/core/input";
import { WheelTime } from "../../src/core/wheel-time";

// The time-slow action (R4-11a): the hold is the "time" action (Q on the
// keyboard, pad button 4), the dash re-key (C on the keyboard, button 13 on
// the pad), and the pure WheelTime machine the page drives.

type Listener = (e: Event) => void;
class Emitter {
  readonly listeners = new Map<string, Listener[]>();
  addEventListener(type: string, fn: Listener) {
    this.listeners.set(type, [...(this.listeners.get(type) ?? []), fn]);
  }
  dispatch(type: string, e: Event = new Event(type)) {
    for (const fn of this.listeners.get(type) ?? []) fn(e);
  }
}

function setup() {
  const canvas = new Emitter();
  const doc = new Emitter();
  const win = new Emitter();
  const g = globalThis as Record<string, unknown>;
  const prior = { document: g.document, window: g.window, navigator: g.navigator };
  g.document = doc;
  g.window = win;
  Object.defineProperty(g, "navigator", { value: { getGamepads: () => [] }, configurable: true });
  const input = new Input(canvas as unknown as HTMLCanvasElement);
  input.setReady();
  // The game runs unlocked only before the first lock: keys ride the lock.
  input.locked = true;
  return {
    canvas, doc, win, input,
    restore() {
      g.document = prior.document;
      g.window = prior.window;
      Object.defineProperty(g, "navigator", { value: prior.navigator, configurable: true });
    },
  };
}

let ctx: ReturnType<typeof setup> | null = null;
afterEach(() => {
  ctx?.restore();
  ctx = null;
});

describe("input: the time action", () => {
  it("hold Q: isDown and wasPressed, released on keyup", () => {
    ctx = setup();
    ctx.win.dispatch("keydown", Object.assign(new Event("keydown"), { code: "KeyQ", repeat: false, preventDefault() {} }) as Event);
    expect(ctx.input.isDown("time")).toBe(true);
    expect(ctx.input.wasPressed("time")).toBe(true);
    ctx.input.endStep();
    expect(ctx.input.wasPressed("time")).toBe(false);
    expect(ctx.input.isDown("time")).toBe(true);
    ctx.win.dispatch("keyup", Object.assign(new Event("keyup"), { code: "KeyQ" }) as Event);
    expect(ctx.input.wasReleased("time")).toBe(true);
    expect(ctx.input.isDown("time")).toBe(false);
  });

  it("the dash re-key: C dashes, Q does not", () => {
    ctx = setup();
    ctx.win.dispatch("keydown", Object.assign(new Event("keydown"), { code: "KeyC", repeat: false, preventDefault() {} }) as Event);
    expect(ctx.input.wasPressed("dash")).toBe(true);
    expect(ctx.input.isDown("dash")).toBe(true);
    ctx.input.endStep();
    ctx.win.dispatch("keyup", Object.assign(new Event("keyup"), { code: "KeyC" }) as Event);
    expect(ctx.input.isDown("dash")).toBe(false);

    ctx.win.dispatch("keydown", Object.assign(new Event("keydown"), { code: "KeyQ", repeat: false, preventDefault() {} }) as Event);
    expect(ctx.input.wasPressed("dash")).toBe(false);
    expect(ctx.input.isDown("dash")).toBe(false);
  });
});

describe("WheelTime", () => {
  it("runs at full speed while not held, at the wheel's fraction while held", () => {
    const w = new WheelTime(0.25);
    expect(w.fraction()).toBe(1);
    w.update(true);
    expect(w.fraction()).toBe(0.25);
    w.update(true);
    expect(w.fraction()).toBe(0.25);
    w.update(false);
    expect(w.fraction()).toBe(1);
  });

  it("latches the release edge once, and only on a real release", () => {
    const w = new WheelTime(0.25);
    w.update(false);
    expect(w.takeRelease()).toBe(false);
    w.update(true);
    expect(w.takeRelease()).toBe(false);
    w.update(false);
    expect(w.takeRelease()).toBe(true);
    expect(w.takeRelease()).toBe(false);
  });

  it("the held flag tracks the update", () => {
    const w = new WheelTime(0.25);
    expect(w.held).toBe(false);
    w.update(true);
    expect(w.held).toBe(true);
    w.update(false);
    expect(w.held).toBe(false);
  });
});

// R4 review (GPU1, findings 4 and 5): a digit pick or a pause closes the
// wheel while Q is still down. The hold must end there and not come back
// until Q is let go, or the world stays slow with no wheel on screen.
describe("WheelTime cancel", () => {
  it("ends the hold at once and ignores Q until it is released", () => {
    const w = new WheelTime(0.25);
    w.update(true);
    expect(w.held).toBe(true);
    w.cancel();
    expect(w.held).toBe(false);
    expect(w.fraction()).toBe(1);
    w.update(true); // Q still down: stays cancelled
    expect(w.held).toBe(false);
    expect(w.takeRelease()).toBe(false);
    w.update(false); // let go: no release edge, nothing to select
    expect(w.takeRelease()).toBe(false);
    w.update(true); // a fresh press works again
    expect(w.held).toBe(true);
  });
});
