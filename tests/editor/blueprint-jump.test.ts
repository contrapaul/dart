import { describe, expect, it } from "vitest";
import { floorForSection, sectionOnReturn } from "../../src/editor/blueprint-jump";
import { HELP } from "../../src/editor/help";
import type { Floor } from "../../src/level/format";

const floors: Floor[] = [0, 4, 8].map((y, i) => ({ id: `f${i}`, name: "[Paul]", y, thickness: 0.3, wallHeight: 3.7 }));

describe("BP-15 jumping between the plan and 3D", () => {
  it("on the way into 3D the section cuts above the active floor's walk height", () => {
    expect(sectionOnReturn(floors, "f1", false, 2)).toEqual({ height: 6, on: true });
    expect(sectionOnReturn(floors, "f2", true, 2)).toEqual({ height: 10, on: true });
  });

  it("on the lowest floor it sets the height but keeps the section as it was", () => {
    expect(sectionOnReturn(floors, "f0", false, 2)).toEqual({ height: 2, on: false });
    expect(sectionOnReturn(floors, "f0", true, 2)).toEqual({ height: 2, on: true });
  });

  it("on the way into the plan, the section height picks the floor it cuts", () => {
    expect(floorForSection(floors, 6, 2)?.id).toBe("f1");
    expect(floorForSection(floors, 2, 2)?.id).toBe("f0");
    expect(floorForSection(floors, 11, 2)?.id).toBe("f2");
    expect(floorForSection(floors, null, 2)).toBeNull();
  });

  it("Help lists the blueprint keys", () => {
    const rows = HELP.find((s) => s.title === "Blueprint")?.rows.map((r) => r[0]) ?? [];
    for (const k of ["B", "M", "W", "R", "S", "PageUp, PageDown"]) expect(rows.join("|")).toContain(k);
  });
});
