import { describe, expect, it } from "vitest";
import { LevelDoc, newLevel } from "../../src/editor/doc";
import type { Prim } from "../../src/level/format";

const wall = (id: string, x: number): Prim =>
  ({ id, shape: "box", pos: [x, 1.85, 0], size: [2, 3.7, 0.3], colour: "#ffffff", behaviour: "solid" });

describe("BP-13 LevelDoc.replace", () => {
  it("takes one wall out and puts its pieces in as one undo step", () => {
    const doc = new LevelDoc(newLevel());
    doc.add("prims", wall("w", 0));
    doc.replace(["w"], [{ kind: "prims", entry: wall("a", -1) }, { kind: "prims", entry: wall("b", 1) }], "cut");
    expect(doc.prim("w")).toBeUndefined();
    expect(doc.prim("a") && doc.prim("b")).toBeTruthy();
    doc.undo();
    expect(doc.prim("w")).toBeTruthy();
    expect(doc.prim("a")).toBeUndefined();
    doc.redo();
    expect(doc.prim("w")).toBeUndefined();
    expect(doc.prim("b")).toBeTruthy();
  });
});
