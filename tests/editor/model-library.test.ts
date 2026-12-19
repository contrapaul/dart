// @ts-nocheck
// Reads the shipped GLBs from public/; Node types are not installed (as in
// tests/weapons/models.test.ts), so ts-checking is off in this file only.
import { existsSync, readFileSync, statSync } from "node:fs";
import { describe, expect, it } from "vitest";
import editorData from "../../data/editor.json";
import {
  libraryAsset, libraryAssetIn, libraryDefaults, libraryGroups, type LibraryEntry, type LibraryIndex,
} from "../../src/editor/model-library";
import type { ModelAsset } from "../../src/level/format";

// PROPS-01: the map builder's model library (art/props, public/models/props).

const entry = (id: string, label: string, group: string, extra: Partial<LibraryEntry> = {}): LibraryEntry => ({
  id, label, group, size: [1, 1, 1], collider: "box", behaviour: "solid", ...extra,
});
const ENTRIES = [
  entry("rock-small", "Small rock", "Rocks and nature", { collider: "hull" }),
  entry("crate-small", "Small crate", "Crates and storage", { behaviour: "breakable", hitPoints: 12 }),
  entry("barrel-metal", "Metal barrel", "Crates and storage"),
];

describe("the library's groups", () => {
  it("keeps groups in catalogue order and sorts each by label", () => {
    const groups = libraryGroups(ENTRIES);
    expect(groups.map(([g]) => g)).toEqual(["Rocks and nature", "Crates and storage"]);
    expect(groups[1]![1].map((e) => e.label)).toEqual(["Metal barrel", "Small crate"]);
  });

  it("a search keeps entries holding every word", () => {
    expect(libraryGroups(ENTRIES, "small").flatMap(([, l]) => l.map((e) => e.id))).toEqual(["rock-small", "crate-small"]);
    expect(libraryGroups(ENTRIES, "crate small").flatMap(([, l]) => l.map((e) => e.id))).toEqual(["crate-small"]);
    expect(libraryGroups(ENTRIES, "nothing")).toEqual([]);
  });
});

describe("a library model in a level", () => {
  it("is added by reference under its own id, numbered on when that id is taken", () => {
    // LVL-REF: no bytes in the level file, only the library id.
    const a = libraryAsset(ENTRIES[1]!, []);
    expect(a).toEqual({ id: "crate-small", name: "Small crate", library: "crate-small" });
    expect(libraryAsset(ENTRIES[1]!, ["crate-small"])).toEqual({ id: "crate-small-2", name: "Small crate", library: "crate-small" });
  });

  it("is found again, so a second pick reuses the reference", () => {
    const assets: ModelAsset[] = [{ id: "crate-small-2", name: "Small crate", library: "crate-small" }];
    expect(libraryAssetIn(assets, ENTRIES[1]!)?.id).toBe("crate-small-2");
    expect(libraryAssetIn([{ id: "crate-small", name: "my crate.glb", data: "" }], ENTRIES[1]!)).toBeUndefined();
  });

  it("an old level's embedded copy is still found, so a pick reuses it", () => {
    const assets: ModelAsset[] = [{ id: "crate-small-2", name: "Small crate", data: "data:x" }];
    expect(libraryAssetIn(assets, ENTRIES[1]!)?.id).toBe("crate-small-2");
  });

  it("places with the catalogue's collider and behaviour; an imported file gets none", () => {
    expect(libraryDefaults(ENTRIES, { id: "rock-small", name: "Small rock", data: "" })).toEqual({ collider: "hull", behaviour: "solid" });
    expect(libraryDefaults(ENTRIES, { id: "crate-small", name: "Small crate", data: "" })).toEqual({ collider: "box", behaviour: "breakable", hitPoints: 12 });
    expect(libraryDefaults(ENTRIES, { id: "x", name: "x.glb", data: "" })).toBeNull();
    expect(libraryDefaults(ENTRIES, undefined)).toBeNull();
  });
});

describe("the shipped library", () => {
  const dir = "public/models/props/";
  const index = JSON.parse(readFileSync(`${dir}index.json`, "utf8")) as LibraryIndex;

  it("every entry has its GLB and thumbnail, each GLB under the import cap", () => {
    expect(index.dart).toBe("dart-props");
    for (const e of index.entries) {
      expect(existsSync(`${dir}${e.id}.glb`), e.id).toBe(true);
      expect(existsSync(`${dir}thumbs/${e.id}.png`), e.id).toBe(true);
      expect(statSync(`${dir}${e.id}.glb`).size, e.id).toBeLessThan(editorData.models.maxAssetBytes);
      // A GLB the game cannot load (Draco or KTX2) would be refused on pick.
      const head = readFileSync(`${dir}${e.id}.glb`).subarray(0, 4000).toString("latin1");
      expect(head.startsWith("glTF"), e.id).toBe(true);
      expect(head.includes("KHR_draco_mesh_compression") || head.includes("KHR_texture_basisu"), e.id).toBe(false);
    }
  });

  it("ids are unique and every collider and behaviour is one the editor knows", () => {
    const ids = index.entries.map((e) => e.id);
    expect(new Set(ids).size).toBe(ids.length);
    for (const e of index.entries) {
      expect(["box", "hull", "mesh"]).toContain(e.collider);
      expect(["solid", "decor", "breakable"]).toContain(e.behaviour);
      // The validator refuses a breakable model without hit points.
      if (e.behaviour === "breakable") expect(e.hitPoints, e.id).toBeGreaterThan(0);
    }
  });
});
