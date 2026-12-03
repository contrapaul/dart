// R4-01: a tuning reset button is always in the row, disabled (greyed) when
// the value is committed and enabled when it is changed, so the layout never
// reflows on a change.
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { buildTuningPanel } from "../../src/editor/tuning-panel";
import { TunePanel } from "../../src/editor/blaster-tune";
import type { PlacedFoamer } from "../../src/level/format";
import { setLocalTuningForTest } from "../../src/core/tuning";

type Listener = () => void;

class FakeEl {
  tag: string;
  children: FakeEl[] = [];
  className = "";
  title = "";
  value = "";
  type = "";
  step = "";
  min = "";
  max = "";
  disabled = false;
  hidden = false;
  private listeners = new Map<string, Listener[]>();
  private text = "";
  classList = {
    add: (c: string) => { this.className = `${this.className} ${c}`.trim(); },
    toggle: (c: string, force: boolean) => {
      const parts = this.className.split(" ").filter(Boolean);
      const has = parts.includes(c);
      if (force === has) return;
      this.className = force ? `${this.className} ${c}`.trim() : parts.filter((p) => p !== c).join(" ");
    },
    remove: (c: string) => { this.className = this.className.split(" ").filter((p) => p && p !== c).join(" "); },
    contains: (c: string) => this.className.split(" ").includes(c),
  };
  constructor(tag = "div") { this.tag = tag; }
  set textContent(v: string) { this.text = v; this.children = []; }
  get textContent() { return this.text; }
  append(...els: FakeEl[]) { this.children.push(...els); }
  appendChild(el: FakeEl) { this.children.push(el); }
  addEventListener(type: string, fn: Listener) {
    this.listeners.set(type, [...(this.listeners.get(type) ?? []), fn]);
  }
  fire(type: string) {
    // A browser never dispatches a click on a disabled button.
    if (type === "click" && this.disabled) return;
    for (const fn of this.listeners.get(type) ?? []) fn();
  }
}

function fakeDocument() {
  const doc = {
    createElement: (tag: string) => new FakeEl(tag),
    activeElement: null as FakeEl | null,
  };
  (globalThis as unknown as { document: typeof doc }).document = doc;
}

function flat(el: FakeEl): FakeEl[] {
  const out: FakeEl[] = [];
  for (const c of el.children) { out.push(c); out.push(...flat(c)); }
  return out;
}

afterEach(() => {
  setLocalTuningForTest({ version: 1, foamers: {}, blasters: {} });
});

describe("Foamer tuning panel", () => {
  let host: FakeEl;
  let f: PlacedFoamer;

  beforeEach(() => {
    fakeDocument();
    f = { id: "p1", foamer: "F01", promoted: false } as PlacedFoamer;
    host = new FakeEl("div");
  });

  function build(panelF: PlacedFoamer) {
    host.children = [];
    (host as unknown as { append: (s: FakeEl) => void }).append(buildPanel(panelF));
  }

  function buildPanel(panelF: PlacedFoamer) {
    const container = new FakeEl("section");
    const ctx = {
      change: (patch: Record<string, unknown>) => { (panelF as { tuning?: unknown }).tuning = patch.tuning; },
      redraw: () => build(panelF),
    };
    // Build through the real entry point with a fresh host each time.
    const realHost = new FakeEl("div");
    buildTuningPanel(realHost as unknown as HTMLElement, panelF, ctx);
    container.append(...realHost.children);
    return container;
  }

  function rows() {
    return flat(host).filter((el) => el.className.split(" ").includes("tuning-row"));
  }

  it("every row always has a reset button; it is disabled when committed, enabled after a change, and the row shape never moves", () => {
    build(f);
    const before = rows();
    expect(before.length).toBeGreaterThan(0);
    const shape = before.map((r) => r.children.map((c) => c.tag).join(","));
    for (const r of before) {
      const reset = r.children[r.children.length - 1]!;
      expect(reset.tag).toBe("button");
      expect(reset.disabled).toBe(true);
    }

    // Change the first row's number.
    const row = before[0]!;
    const input = row.children.find((c) => c.tag === "input")!;
    input.value = "3.5";
    input.fire("change");

    const after = rows();
    expect(after.length).toBe(before.length);
    expect(after.map((r) => r.children.map((c) => c.tag).join(","))).toEqual(shape);
    const changedRow = after.find((r) => r.children.some((c) => c.tag === "input" && c.value === "3.5"))!;
    const reset = changedRow.children[changedRow.children.length - 1]!;
    expect(reset.tag).toBe("button");
    expect(reset.disabled).toBe(false);
  });

  it("a disabled reset swallows its click (never changes anything)", () => {
    build(f);
    const row = rows()[0]!;
    const reset = row.children[row.children.length - 1]!;
    expect(reset.disabled).toBe(true);
    reset.fire("click");
    expect((f as { tuning?: unknown }).tuning).toBeUndefined();
  });
});

describe("Blaster Tune panel", () => {
  let root: FakeEl;

  beforeEach(() => {
    fakeDocument();
    root = new FakeEl("div");
  });

  function makePanel() {
    return new TunePanel(root as unknown as HTMLElement, { id: () => "B01", mods: () => [] });
  }

  function rows() {
    return flat(root).filter((el) => el.className.split(" ").includes("tuneRow"));
  }

  it("every row always has a reset button; disabled before, enabled after a change; children order and count stable", () => {
    const panel = makePanel();
    const before = rows();
    expect(before.length).toBeGreaterThan(0);
    const shape = before.map((r) => r.children.map((c) => c.tag).join(","));
    for (const r of before) expect(r.children[r.children.length - 1]!.disabled).toBe(true);

    const input = before[0]!.children.find((c) => c.tag === "input")!;
    input.value = "20";
    input.fire("input");

    const after = rows();
    expect(after.length).toBe(before.length);
    expect(after.map((r) => r.children.map((c) => c.tag).join(","))).toEqual(shape);
    const changedRow = after.find((r) => r.children.some((c) => c.tag === "input" && c.value === "20"))!;
    expect(changedRow.children[changedRow.children.length - 1]!.disabled).toBe(false);
    panel.stop();
  });

  it("a disabled reset swallows its click", () => {
    const panel = makePanel();
    const row = rows()[0]!;
    const reset = row.children[row.children.length - 1]!;
    expect(reset.disabled).toBe(true);
    reset.fire("click");
    // nothing was untuned, and the row is still disabled
    expect(rows()[0]!.children[rows()[0]!.children.length - 1]!.disabled).toBe(true);
    panel.stop();
  });
});
