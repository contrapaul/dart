// BP-09: the plan view's marker glyphs, from the same MARKERS table as 3D.
import { describe, expect, it } from "vitest";
import editorData from "../../data/editor.json";
import type { Level } from "../../src/level/format";
import { markerGlyphs, yawFacing } from "../../src/editor/blueprint-markers";

const M = editorData.markers;

function level(): Level {
  return {
    meta: { id: "t", name: "[Paul]", act: 0, targetSeconds: 60, accent: "#ffffff" },
    shell: [],
    prims: [],
    playerStart: { pos: [0, 0, 8], yaw: Math.PI / 2 },
    exit: { pos: [0, 0, -14], size: [2, 1, 3] },
    spawnPoints: [{ id: "rift-1", pos: [4, 0, 0], facing: [0, 1, 0] }, { id: "rift-2", pos: [6, 0, 0], facing: [1, 0, 0] }],
    pickups: [
      { id: "b9", type: "blaster", blaster: "B09", pos: [1, 3.3, 1] },
      { id: "ammo", type: "darts-standard", count: 20, pos: [2, 0, 2] },
      { id: "med", type: "health", amount: 25, pos: [3, 0, 3] },
      { id: "red", type: "key", key: "red", pos: [3, 0, 4] },
    ],
    foamers: [{ id: "f1", foamer: "F01", pos: [5, 0, 5], yaw: 0, hidden: true }],
    zones: [{ id: "zone-1", pos: [0, 1, 0], size: [6, 2, 4] }],
    doors: [{ id: "door-1", pos: [0, 1.5, -5], size: [3, 3, 0.3], rotY: 90, lock: "red" }],
  };
}

describe("BP-09 marker glyphs", () => {
  const glyphs = markerGlyphs(level());
  const byId = (id: string) => glyphs.find((g) => g.id === id)!;

  it("draws zones and doors first and the start last", () => {
    expect(glyphs.map((g) => g.id)).toEqual(["zone-1", "door-1", "@exit", "rift-1", "rift-2", "b9", "ammo", "med", "red", "f1", "@start"]);
  });

  it("the start is an arrow in the start colour pointing along its yaw", () => {
    const s = byId("@start");
    expect(s.shape).toBe("arrow");
    expect(s.colour).toBe(M.startColour);
    expect(s.facing).toEqual([-1, 0]); // yaw +90 degrees turns from -z to -x
  });

  it("yaw 0 faces -z", () => {
    expect(yawFacing(0)).toEqual([0, -1]);
    expect(byId("f1").facing).toEqual([0, -1]);
  });

  it("zones, doors and the exit are rects with their plan size", () => {
    expect(byId("zone-1")).toMatchObject({ shape: "rect", size: [6, 4], colour: M.zoneColour, ghost: true });
    expect(byId("door-1")).toMatchObject({ shape: "rect", size: [3, 0.3], rotY: 90, colour: M.keyColours.red });
    expect(byId("@exit")).toMatchObject({ shape: "rect", size: [2, 3], colour: M.exitColour, label: "Exit" });
  });

  it("spawn points are rings; a wall seam gets a facing tick, a floor seam none", () => {
    expect(byId("rift-1")).toMatchObject({ shape: "ring", radius: M.ringRadius, colour: M.spawnColour });
    expect(byId("rift-1").facing).toBeUndefined();
    expect(byId("rift-2").facing).toEqual([1, 0]);
  });

  it("pickups are squares labelled by what they give, in their 3D colours", () => {
    expect(byId("b9")).toMatchObject({ shape: "square", label: "B09", radius: M.pickupSize / 2, colour: M.pickupColour });
    expect(byId("ammo").label).toBe("Darts");
    expect(byId("med").colour).toBe(M.healthPickupColour);
    expect(byId("red")).toMatchObject({ label: "red key", colour: M.keyColours.red });
  });

  it("a hidden Foamer is drawn as a ghost", () => {
    expect(byId("f1")).toMatchObject({ shape: "circle", ghost: true, label: "F01" });
  });

  it("keeps each marker's height, so the floors model can sort it", () => {
    expect(byId("b9").pos[1]).toBe(3.3);
  });
});
