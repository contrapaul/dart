import { describe, expect, it } from "vitest";
import { LevelDoc, newLevel } from "../../src/editor/doc";
import { markerTool, yawFrom } from "../../src/editor/blueprint-marker-edit";
import type { PlanTool, TabHost, ToolEnv } from "../../src/editor/blueprint-tab";
import type { P2 } from "../../src/editor/blueprint-camera";
import { yawFacing } from "../../src/editor/blueprint-markers";
import { validateLevel } from "../../src/level/validate";

const ev = (shift = false) => ({ shiftKey: shift }) as PointerEvent;

function setup(floorIndex = 0) {
  const doc = new LevelDoc(newLevel());
  const said: string[] = [];
  const selected = new Set<string>();
  const host: TabHost = {
    doc, selected,
    pick: (id) => { selected.clear(); selected.add(id); },
    selectMany: (ids) => { selected.clear(); for (const id of ids) selected.add(id); },
    colour: () => "#ff7a1a", angleStep: () => 15, snapOn: () => true,
    say: (t) => { said.push(t); }, roomFor: () => true,
  };
  const env: ToolEnv = {
    host,
    floor: () => doc.level.floors![floorIndex]!,
    floors: () => doc.level.floors!,
    snap: (p) => [Math.round(p[0] * 2) / 2 + 0, Math.round(p[1] * 2) / 2 + 0],
    pxPerMetre: () => 20,
    redraw: () => {},
  };
  return { doc, said, selected, tool: markerTool(env) };
}

function click(t: PlanTool, a: P2, b: P2 = a) {
  t.down(a, ev());
  t.move(b, ev());
  t.up!(b, ev());
}

describe("BP-14 markers placed in the plan", () => {
  it("yawFrom turns a drag into the yaw the glyph points along", () => {
    for (const [dx, dz] of [[0, -1], [1, 0], [0, 1], [-1, 0], [1, 1]] as const) {
      const f = yawFacing(yawFrom([0, 0], [dx, dz], 0)!);
      const n = Math.hypot(dx, dz);
      expect(f[0]).toBeCloseTo(dx / n, 5);
      expect(f[1]).toBeCloseTo(dz / n, 5);
    }
    expect(yawFrom([0, 0], [0.01, 0], 0)).toBeNull();
  });

  it("a Foamer lands on the active floor, snapped, and a drag sets its facing", () => {
    const { doc, tool, selected } = setup(1);
    click(tool, [2.2, 3.1], [2.2, 6]);
    const f = doc.level.foamers!.at(-1)!;
    expect(f.pos).toEqual([2, doc.level.floors![1]!.y, 3]);
    expect(yawFacing(f.yaw)[1]).toBeCloseTo(1, 5);
    expect([...selected]).toEqual([f.id]);
    expect(validateLevel(doc.level).errors).toEqual([]);
    doc.undo();
    expect(doc.level.foamers ?? []).toEqual([]);
  });

  it("moves the start and the exit onto the active floor, one undo step each", () => {
    const { doc, tool } = setup(1);
    const y = doc.level.floors![1]!.y;
    const startBefore = structuredClone(doc.level.playerStart);
    tool.setKind!("start");
    click(tool, [5, 5], [5, 0]);
    expect(doc.level.playerStart.pos).toEqual([5, y, 5]);
    expect(yawFacing(doc.level.playerStart.yaw)[1]).toBeCloseTo(-1, 5);
    tool.setKind!("exit");
    click(tool, [-4, 2]);
    expect(doc.level.exit.pos).toEqual([-4, y + doc.level.exit.size[1] / 2, 2]);
    doc.undo();
    doc.undo();
    expect(doc.level.playerStart).toEqual(startBefore);
  });

  it("places spawn points, pickups and zones the level checker accepts", () => {
    const { doc, tool } = setup();
    for (const kind of ["spawnPoints", "pickups", "zones"] as const) {
      tool.setKind!(kind);
      click(tool, [1, 1]);
    }
    expect(doc.level.spawnPoints).toHaveLength(1);
    expect(doc.level.pickups).toHaveLength(1);
    expect(doc.level.zones).toHaveLength(1);
    expect(doc.level.zones![0]!.pos[1]).toBe(doc.level.zones![0]!.size[1] / 2);
    expect(validateLevel(doc.level).errors).toEqual([]);
  });

  it("the ghost follows the cursor, snapped", () => {
    const { tool } = setup();
    tool.move([1.2, 0.9], ev());
    const g = tool.ghost();
    expect(g).toHaveLength(1);
    expect([g[0]!.pos[0], g[0]!.pos[2]]).toEqual([1, 1]);
  });
});
