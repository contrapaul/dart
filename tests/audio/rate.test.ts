// R4-11a: the slow-time rate multiplier. The AudioEngine is built with a fake
// Web Audio context (it is the only file that touches Web Audio, so tests
// never import the real one), and setRate is then checked one-shot at play
// and loop rates live.
import { describe, expect, it } from "vitest";
import { AudioEngine } from "../../src/audio/audio";

interface FakeGain { gain: { value: number }; connect: (n: unknown) => void; disconnect: () => void; }
interface FakeSource {
  buffer: unknown; loop: boolean; playbackRate: { value: number };
  start: () => void; stop: () => void; disconnect: () => void;
  onended: (() => void) | null; connect: (n: unknown) => void;
}

function fakeCtx() {
  const sources: FakeSource[] = [];
  const ctx = {
    destination: {},
    currentTime: 0,
    state: "running",
    createGain(): FakeGain {
      return { gain: { value: 1 }, connect() {}, disconnect() {} };
    },
    createBufferSource(): FakeSource {
      const s: FakeSource = {
        buffer: null, loop: false, playbackRate: { value: 1 },
        start() {}, stop() {}, disconnect() {},
        onended: null, connect() {},
      };
      sources.push(s);
      return s;
    },
    createPanner() {
      return {
        positionX: { value: 0 }, positionY: { value: 0 }, positionZ: { value: 0 },
        panningModel: "", distanceModel: "", refDistance: 0, maxDistance: 0,
        connect() {}, disconnect() {},
      };
    },
  };
  return { ctx, sources };
}

type EngineCtor = new (ctx: unknown, entries: Map<string, unknown>, camera: unknown) => AudioEngine;

function makeEngine() {
  const { ctx, sources } = fakeCtx();
  const Ctor = AudioEngine as unknown as EngineCtor;
  const entries = new Map<string, unknown>();
  entries.set("TEST", {
    takes: [], placeholder: {}, volume: 1, jitter: 0,
    maxVoices: 4, picker: { pick: () => 0, reset() {} },
  });
  const engine = new Ctor(ctx, entries, null);
  return { engine, sources };
}

describe("setRate", () => {
  it("multiplies a one-shot's rate at play", () => {
    const { engine, sources } = makeEngine();
    engine.setRate(0.5);
    engine.play("TEST", { rate: 2 });
    expect(sources[0].playbackRate.value).toBe(1);
  });

  it("multiplies loop rates, live, when setRate runs", () => {
    const { engine, sources } = makeEngine();
    engine.setRate(0.5);
    const handle = engine.loop("TEST");
    expect(sources[0].playbackRate.value).toBe(0.5);
    handle.set(1, 2);
    expect(sources[0].playbackRate.value).toBe(1);
    engine.setRate(0.25);
    expect(sources[0].playbackRate.value).toBe(0.5);
  });

  it("resets to 1 when the wheel closes", () => {
    const { engine, sources } = makeEngine();
    engine.setRate(0.25);
    const handle = engine.loop("TEST");
    engine.setRate(1);
    expect(sources[0].playbackRate.value).toBe(1);
    handle.stop();
  });
});
