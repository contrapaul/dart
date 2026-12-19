import { describe, expect, it } from "vitest";
import { DISK_ID, joinLevel, splitLevel } from "../../src/level/disk-format";
import type { Level } from "../../src/level/format";

// LVL-DISK: a level folder on disk (level.json and models/*.glb).

const glb = (n: number) => btoa(String.fromCharCode(...Array.from({ length: 64 }, (_, i) => (i * n) % 256)));

const level = {
  meta: { name: "Test street" },
  modelAssets: [
    { id: "rock", name: "rock.glb", data: `data:model/gltf-binary;base64,${glb(3)}` },
    { id: "Rock", name: "Rock copy.glb", data: `data:model/gltf-binary;base64,${glb(5)}` },
    { id: "city-arcade", name: "Game arcade", library: "city-arcade" },
  ],
  models: [{ id: "m1", asset: "rock", pos: [0, 0, 0], behaviour: "solid" }],
} as unknown as Level;

describe("a level on disk", () => {
  it("keeps imported GLBs as files and library models as references", () => {
    const { json, files } = splitLevel(level);
    expect(files.map((f) => f.path)).toEqual(["models/rock.glb", "models/rock-2.glb"]);
    expect(json).not.toContain("base64");
    const disk = JSON.parse(json);
    expect(disk.modelAssets).toEqual([
      { id: "rock", name: "rock.glb", file: "models/rock.glb" },
      { id: "Rock", name: "Rock copy.glb", file: "models/rock-2.glb" },
      { id: "city-arcade", name: "Game arcade", library: "city-arcade" },
    ]);
    expect(Array.from(files[0]!.bytes.subarray(0, 4))).toEqual([0, 3, 6, 9]);
  });

  it("joins back to the same level", () => {
    const { json, files } = splitLevel(level);
    const byPath = new Map(files.map((f) => [f.path, f.bytes]));
    expect(joinLevel(json, (p) => byPath.get(p)!)).toEqual(level);
  });

  it("refuses a file path that leaves the models folder", () => {
    const json = JSON.stringify({ meta: {}, modelAssets: [{ id: "x", name: "x", file: "../../secret.glb" }] });
    expect(() => joinLevel(json, () => new Uint8Array())).toThrow(/not a models/);
  });

  it("a folder id is a plain id", () => {
    expect(DISK_ID.test("test-street-2")).toBe(true);
    for (const bad of ["", "../x", "a/b", "Street", "-x", "a.json"]) expect(DISK_ID.test(bad), bad).toBe(false);
  });
});
