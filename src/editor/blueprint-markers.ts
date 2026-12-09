import type { Level, Vec3 } from "../level/format";
import { AMMO_TYPES, MARKERS, doorColour, foamerColour, pickupColour } from "./parts";

// BP-09 (docs/plan/PLAN-BLUEPRINTS.md section 4): how each placed thing is
// drawn in the plan view. Pure: kind to shape, colour, size and label, from
// the same MARKERS table the 3D markers use, so both views look alike. The
// renderer (BP-10) turns a glyph into canvas calls.

export type GlyphKind = "start" | "exit" | "spawnPoints" | "foamers" | "pickups" | "zones" | "doors";
export type GlyphShape = "arrow" | "ring" | "circle" | "square" | "rect";

export interface Glyph {
  /** The entry's id; the start and the exit use @start and @exit, as in 3D. */
  id: string;
  kind: GlyphKind;
  shape: GlyphShape;
  pos: Vec3;
  colour: string;
  /** Metres: the half width of a ring, circle, square or arrow. */
  radius: number;
  /** Metres in x and z, for a rect (zones, doors, the exit). */
  size?: [number, number];
  /** Metres tall, for a rect: its pos is the box's centre, so the floors
   *  model places it on every floor its box spans. */
  height?: number;
  /** Degrees about Y of a rect (a door's rotY). */
  rotY?: number;
  /** A unit vector in (x, z) the glyph points along: the start's and a
   *  Foamer's facing, a spawn point's seam normal. */
  facing?: [number, number];
  /** Filled at markerOpacity rather than solid. */
  ghost: boolean;
  label: string;
}

/** Yaw (radians, 0 faces -z) as a unit (x, z) direction. */
export function yawFacing(yaw: number): [number, number] {
  return round2([-Math.sin(yaw), -Math.cos(yaw)]);
}

function round2(v: [number, number]): [number, number] {
  return [Math.round(v[0] * 1e6) / 1e6 || 0, Math.round(v[1] * 1e6) / 1e6 || 0];
}

/** Every placed thing the plan view draws, in draw order: zones and doors
 *  under the point markers, the start last so it is never covered. */
export function markerGlyphs(level: Level): Glyph[] {
  const out: Glyph[] = [];
  for (const z of level.zones ?? []) {
    out.push({ id: z.id, kind: "zones", shape: "rect", pos: z.pos, colour: MARKERS.zoneColour,
      radius: 0, size: [z.size[0], z.size[2]], height: z.size[1], ghost: true, label: z.id });
  }
  for (const d of level.doors ?? []) {
    out.push({ id: d.id, kind: "doors", shape: "rect", pos: d.pos, colour: doorColour(d),
      radius: 0, size: [d.size[0], d.size[2]], height: d.size[1], rotY: d.rotY ?? 0, ghost: false, label: d.id });
  }
  out.push({ id: "@exit", kind: "exit", shape: "rect", pos: level.exit.pos, colour: MARKERS.exitColour,
    radius: 0, size: [level.exit.size[0], level.exit.size[2]], height: level.exit.size[1], ghost: true, label: "Exit" });
  for (const s of level.spawnPoints ?? []) {
    const flat = Math.hypot(s.facing[0], s.facing[2]);
    out.push({ id: s.id, kind: "spawnPoints", shape: "ring", pos: s.pos, colour: MARKERS.spawnColour,
      radius: MARKERS.ringRadius, ghost: false, label: s.id,
      ...(flat > 1e-6 ? { facing: round2([s.facing[0] / flat, s.facing[2] / flat]) } : {}) });
  }
  for (const p of level.pickups ?? []) {
    out.push({ id: p.id, kind: "pickups", shape: "square", pos: p.pos, colour: pickupColour(p),
      radius: MARKERS.pickupSize / 2, ghost: false, label: pickupLabel(p) });
  }
  for (const f of level.foamers ?? []) {
    out.push({ id: f.id, kind: "foamers", shape: "circle", pos: f.pos, colour: foamerColour(f.foamer),
      radius: MARKERS.ringRadius / 2, facing: yawFacing(f.yaw), ghost: !!f.hidden, label: f.foamer });
  }
  out.push({ id: "@start", kind: "start", shape: "arrow", pos: level.playerStart.pos, colour: MARKERS.startColour,
    radius: MARKERS.noseLength, facing: yawFacing(level.playerStart.yaw), ghost: false, label: "Start" });
  return out;
}

/** A short label: the blaster or hand weapon id, the ammo name, the key. */
function pickupLabel(p: NonNullable<Level["pickups"]>[number]): string {
  if (p.type === "blaster") return p.blaster ?? "blaster";
  if (p.type === "melee") return p.melee ?? "melee";
  if (p.type === "key") return `${p.key ?? ""} key`.trim();
  return AMMO_TYPES.find((a) => a.type === p.type)?.label ?? p.type;
}
