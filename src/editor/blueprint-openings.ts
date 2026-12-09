// BP-04: doors and windows in a wall run (docs/plan/PLAN-BLUEPRINTS.md
// section 3, "Openings"). No boolean geometry: the run's boxes are split at
// each gap, a lintel goes over a door, a sill and a head go around a
// window, and a door opening gets the LevelDoor box the game opens.
import editorData from "../../data/editor.json";
import type { Vec3 } from "../level/format";
import { wallBoxes, type P2, type WallBox, type WallSpec } from "./blueprint-geometry";

export interface Opening {
  kind: "door" | "window";
  /** Metres along the run from its first point to the opening's centre. */
  at: number;
  width: number;
}

export interface OpeningConfig {
  doorHeight: number;
  sillHeight: number;
  windowHeight: number;
}

/** A door's box: drop it in a LevelDoor with an id and a lock. */
export interface DoorBox {
  pos: Vec3;
  size: Vec3;
  rotY: number;
}

export type OpeningResult = { boxes: WallBox[]; doors: DoorBox[] } | { error: string };

const R = (n: number): number => Math.round(n * 1e6) / 1e6 + 0;

/** The wall run with its openings cut. Each opening must sit inside one
 *  segment and not overlap another. */
export function wallWithOpenings(
  points: P2[],
  spec: WallSpec,
  openings: Opening[],
  cfg: OpeningConfig = editorData.blueprint,
  closed = false,
): OpeningResult {
  const boxes = wallBoxes(points, spec, closed);
  // The segments, the same way wallBoxes makes them: repeats dropped, zero
  // lengths skipped. Its first segs.length boxes are theirs, in order.
  const pts = points.filter((p, i) => i === 0 || p[0] !== points[i - 1]![0] || p[1] !== points[i - 1]![1]);
  const ends: [P2, P2][] = pts.slice(1).map((p, i) => [pts[i]!, p]);
  if (closed && pts.length >= 3) ends.push([pts[pts.length - 1]!, pts[0]!]);
  const segs = ends
    .map(([a, b]) => ({ a, len: Math.hypot(b[0] - a[0], b[1] - a[1]), dir: [b[0] - a[0], b[1] - a[1]] as P2 }))
    .filter((s) => s.len > 0)
    .map((s) => ({ ...s, dir: [s.dir[0] / s.len, s.dir[1] / s.len] as P2 }));

  // Which segment each opening is in, and where along it.
  const cuts: { seg: number; from: number; to: number; o: Opening }[] = [];
  let start = 0;
  segs.forEach((s, i) => {
    for (const o of openings) {
      const from = o.at - o.width / 2 - start;
      const to = o.at + o.width / 2 - start;
      if (o.at >= start && o.at < start + s.len) cuts.push({ seg: i, from, to, o });
    }
    start += s.len;
  });
  for (const o of openings) {
    const c = cuts.find((k) => k.o === o);
    if (!(o.width > 0)) return { error: `an opening needs a width above 0 m` };
    if (!c || c.from < 0 || c.to > segs[c.seg]!.len) {
      return { error: `the ${o.kind} at ${o.at} m does not fit inside one straight piece of the wall` };
    }
    if (o.kind === "door" && cfg.doorHeight >= spec.height) {
      return { error: `a door needs a wall taller than ${cfg.doorHeight} m` };
    }
  }
  const sorted = [...cuts].sort((p, q) => p.seg - q.seg || p.from - q.from);
  for (let i = 1; i < sorted.length; i++) {
    const p = sorted[i - 1]!, q = sorted[i]!;
    if (p.seg === q.seg && q.from < p.to) return { error: `the openings at ${p.o.at} m and ${q.o.at} m overlap` };
  }

  const out: WallBox[] = [];
  const doors: DoorBox[] = [];
  boxes.forEach((box, i) => {
    const seg = segs[i];
    const mine = sorted.filter((c) => c.seg === i);
    if (!seg || mine.length === 0) {
      out.push(box);
      return;
    }
    // The box's extent along the segment, extensions included.
    const c = (box.pos[0] - seg.a[0]) * seg.dir[0] + (box.pos[2] - seg.a[1]) * seg.dir[1];
    const piece = (from: number, to: number, bottom: number, top: number) => {
      if (to - from <= 1e-9 || top - bottom <= 1e-9) return;
      const mid = (from + to) / 2;
      out.push({
        pos: [R(seg.a[0] + seg.dir[0] * mid), R(bottom + (top - bottom) / 2), R(seg.a[1] + seg.dir[1] * mid)],
        size: [R(to - from), R(top - bottom), box.size[2]],
        rot: box.rot,
      });
    };
    const base = spec.y, top = spec.y + spec.height;
    let at = c - box.size[0] / 2;
    for (const cut of mine) {
      piece(at, cut.from, base, top);
      if (cut.o.kind === "door") {
        piece(cut.from, cut.to, base + cfg.doorHeight, top);
        const mid = (cut.from + cut.to) / 2;
        doors.push({
          pos: [R(seg.a[0] + seg.dir[0] * mid), R(base + cfg.doorHeight / 2), R(seg.a[1] + seg.dir[1] * mid)],
          size: [R(cut.to - cut.from), R(cfg.doorHeight), box.size[2]],
          rotY: box.rot[1],
        });
      } else {
        piece(cut.from, cut.to, base, base + cfg.sillHeight);
        piece(cut.from, cut.to, base + cfg.sillHeight + cfg.windowHeight, top);
      }
      at = cut.to;
    }
    piece(at, c + box.size[0] / 2, base, top);
  });
  return { boxes: out, doors };
}
