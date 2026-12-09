// BP-17 (docs/plan/PLAN-BLUEPRINTS.md section 7, answer 7): a guess at the
// floors of a level made before floors existed. Every flat box top wide
// enough to walk on is a candidate; nearby heights merge; then, from the
// floor the player starts on, a height closer than `minGap` to the floor
// last kept is skipped, going up and going down. Pure.
import editorData from "../../data/editor.json";
import type { Floor, Level } from "../level/format";

const F = editorData.floors;

interface Surface { y: number; area: number }

/** Walkable box tops: upright, at least `detectMinWidth` across. */
function surfaces(level: Level): Surface[] {
  const out: Surface[] = [];
  const add = (pos: number[], size: number[], tilted: boolean) => {
    if (tilted || Math.min(size[0]!, size[2]!) < F.detectMinWidth) return;
    out.push({ y: pos[1]! + size[1]! / 2, area: size[0]! * size[2]! });
  };
  for (const p of level.prims ?? []) {
    add(p.pos, p.size, p.shape !== "box" || Math.abs(p.rot?.[0] ?? 0) > 1e-6 || Math.abs(p.rot?.[2] ?? 0) > 1e-6);
  }
  for (const s of level.shell ?? []) add(s.pos, s.size, s.shape !== "box");
  return out;
}

/** The guessed floors, lowest first, or null when the level has no
 *  surface big enough to call a floor. */
export function detectFloors(level: Level): Floor[] | null {
  // Total the area at each height, then merge heights within the
  // tolerance; a group stands at its height with the most area.
  const byY = new Map<number, number>();
  for (const t of surfaces(level)) {
    const y = Math.round(t.y * 1e3) / 1e3 + 0;
    byY.set(y, (byY.get(y) ?? 0) + t.area);
  }
  const sorted = [...byY].map(([y, area]) => ({ y, area })).sort((a, b) => a.y - b.y);
  const groups: { y: number; best: number; area: number; last: number }[] = [];
  for (const s of sorted) {
    const g = groups.at(-1);
    if (g && s.y - g.last <= F.tolerance) {
      g.area += s.area;
      g.last = s.y;
      if (s.area > g.best) { g.best = s.area; g.y = s.y; }
    } else groups.push({ y: s.y, best: s.area, area: s.area, last: s.y });
  }
  const heights = groups.filter((g) => g.area >= F.detectMinArea).map((g) => g.y);
  if (!heights.length) return null;
  // Anchor on the start's floor: the nearest height to its feet.
  const feet = level.playerStart.pos[1];
  const anchor = heights.reduce((a, b) => (Math.abs(b - feet) < Math.abs(a - feet) ? b : a));
  const kept = [anchor];
  let last = anchor;
  for (const y of heights) if (y > anchor && y - last >= F.minGap - 1e-6) kept.push((last = y));
  last = anchor;
  for (const y of [...heights].reverse()) if (y < anchor && last - y >= F.minGap - 1e-6) kept.push((last = y));
  return kept.sort((a, b) => a - b).map((y, i) => ({
    id: `floor-${i}`, name: "[Paul]", y, thickness: F.thickness, wallHeight: F.wallHeight,
  }));
}
