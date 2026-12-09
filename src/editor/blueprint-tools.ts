// BP-13: the blueprint drawing tools' builders. Pure: the points a person
// clicked and the floor they are on go in, the level entries to add come
// out. No DOM, no three.js, no Math.random, so Vitest runs them headless.
// Plan: docs/plan/PLAN-BLUEPRINTS.md sections 3 and 7 (Paul's answers win).
import editorData from "../../data/editor.json";
import type { Floor, LevelDoor, Prim, Vec3 } from "../level/format";
import type { EntryKind, IdEntry } from "./doc";
import { wallBoxes, type P2 } from "./blueprint-geometry";
import { rectSlab, polygonSlab } from "./blueprint-slab";
import { flightBetween } from "./blueprint-stairs";
import { isVoxelBreakable } from "../level/validate";

export type { P2 } from "./blueprint-geometry";

/** What every builder needs from the caller (the tool tab, BP-12). */
export interface BuildCtx {
  floor: Floor;
  colour: string; // "#rrggbb", every new prim takes it
  group: string; // every new entry takes it (one group per stroke)
  nextId(prefix: string): string; // a fresh id; called once per entry
}

export type Built =
  | { entries: { kind: EntryKind; entry: IdEntry }[]; warnings: string[] }
  | { error: string };

const BP = editorData.blueprint;
const MIN_WALL_LENGTH = BP.minWallLength;
const DOOR_HEIGHT = BP.doorHeight;
const SILL_HEIGHT = BP.sillHeight;
const WINDOW_HEIGHT = BP.windowHeight;
const STEP_HEIGHT = BP.stepHeight;
const MIN_TREAD = BP.minTread;
const MAX_STEPS = editorData.limits.stairsMaxSteps;
const PILLAR_SIZE = BP.pillarSize;
const CEILING_BY_DEFAULT = BP.ceilingByDefault;
const MAX_SLAB_BOXES = BP.maxSlabBoxes;
// The card fixes a breakable wall's hit points; no data field exists yet,
// so it is a local constant (see docs/requests/bp-tools.md).
const BREAKABLE_HIT_POINTS = 3;
const EPS = 1e-6;
const DEG = 180 / Math.PI;
// Round to 1e-6 and fold -0 to 0 so tests can pin exact numbers.
const R = (n: number): number => Math.round(n * 1e6) / 1e6 + 0;

/** Each coordinate rounded to the nearest `grid` (grid 0: no snap). */
export function snapPoint(p: P2, grid: number): P2 {
  const snap = (v: number): number => (grid > 0 ? Math.round(v / grid) * grid : v) + 0;
  return [snap(p[0]), snap(p[1])];
}

/** Keep the distance from `from` to `to`, turn the direction to the nearest
 *  multiple of `stepDeg` (0: unchanged). */
export function snapAngle(from: P2, to: P2, stepDeg: number): P2 {
  const dx = to[0] - from[0];
  const dz = to[1] - from[1];
  if (!(stepDeg > 0) || (dx === 0 && dz === 0)) return [R(to[0]), R(to[1])];
  const dist = Math.hypot(dx, dz);
  const deg = Math.atan2(dz, dx) * DEG;
  const snapped = (Math.round(deg / stepDeg) * stepDeg) / DEG;
  return [R(from[0] + Math.cos(snapped) * dist), R(from[1] + Math.sin(snapped) * dist)];
}

/** The four corners of the axis-aligned rectangle with opposite corners a
 *  and b, in order around it. */
export function rectPoints(a: P2, b: P2): P2[] {
  const x0 = Math.min(a[0], b[0]);
  const x1 = Math.max(a[0], b[0]);
  const z0 = Math.min(a[1], b[1]);
  const z1 = Math.max(a[1], b[1]);
  return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
}

/** The distinct points, in order, consecutive repeats kept out of the way. */
function distinct(points: P2[]): P2[] {
  const seen = new Set<string>();
  const out: P2[] = [];
  for (const p of points) {
    const key = `${p[0]},${p[1]}`;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push(p);
  }
  return out;
}

/** A box prim entry from a plain { pos, size, rot } shape. */
function boxPrim(
  ctx: BuildCtx, prefix: string, shape: Prim["shape"],
  pos: Vec3, size: Vec3, rot: Vec3 | undefined, behaviour: Prim["behaviour"],
): { kind: EntryKind; entry: IdEntry } {
  const prim: Prim = {
    id: ctx.nextId(prefix), shape, pos, size, colour: ctx.colour, behaviour, group: ctx.group,
  };
  if (rot) prim.rot = rot;
  return { kind: "prims", entry: prim };
}

/**
 * One `box` prim per wall segment on `ctx.floor`. Wall thickness is the
 * floor's slab `thickness` (0.3 m) for now; there is no separate wall
 * thickness in the data yet. No floor and no ceiling are ever made, so the
 * wall tool draws walls in the open (trenches, yards, a maze). A breakable
 * wall that is not an upright 90 degree box warns: it will not be voxel
 * foam (see `isVoxelBreakable`).
 */
export function buildWall(
  points: P2[], closed: boolean, ctx: BuildCtx, opts: { breakable?: boolean } = {},
): Built {
  if (distinct(points).length < 2) return { error: "a wall needs at least two points" };
  const { floor } = ctx;
  const boxes = wallBoxes(points, { y: floor.y, height: floor.wallHeight, thickness: floor.thickness }, closed);
  const breakable = opts.breakable === true;
  const entries: { kind: EntryKind; entry: IdEntry }[] = [];
  const warnings: string[] = [];
  for (const box of boxes) {
    if (box.size[0] < MIN_WALL_LENGTH) continue; // a piece too short to be worth a prim
    const built = boxPrim(ctx, "wall", "box", box.pos, box.size, box.rot, breakable ? "breakable" : "solid");
    const prim = built.entry as Prim;
    if (breakable) {
      prim.hitPoints = BREAKABLE_HIT_POINTS;
      if (!isVoxelBreakable(prim)) {
        warnings.push(`wall ${prim.id} is at ${prim.rot?.[1] ?? 0} degrees: it will not be voxel foam`);
      }
    }
    entries.push(built);
  }
  return { entries, warnings };
}

/** The opposite corners of a 4 point axis-aligned rectangle ring, else null. */
function rectCorners(points: P2[]): { a: P2; b: P2 } | null {
  const ring = distinct(points);
  if (ring.length !== 4) return null;
  const xs = ring.map((p) => p[0]);
  const zs = ring.map((p) => p[1]);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minZ = Math.min(...zs);
  const maxZ = Math.max(...zs);
  if (!(maxX - minX > 0 && maxZ - minZ > 0)) return null;
  const have = new Set(ring.map((p) => `${p[0]},${p[1]}`));
  for (const c of [[minX, minZ], [maxX, minZ], [maxX, maxZ], [minX, maxZ]] as P2[]) {
    if (!have.has(`${c[0]},${c[1]}`)) return null;
  }
  return { a: [minX, minZ], b: [maxX, maxZ] };
}

/**
 * A closed room: a ring of 3 or more points. A wall ring (as `buildWall`
 * closed), one floor slab (a single box for an axis-aligned rectangle,
 * otherwise a scanline polygon slab) whose top face is exactly the floor,
 * and by default a ceiling slab whose bottom face is at `floor.y +
 * wallHeight`. Every entry shares `ctx.group`, so one room is one stroke.
 */
export function buildRoom(
  points: P2[], ctx: BuildCtx, opts: { ceiling?: boolean } = {},
): Built {
  if (distinct(points).length < 3) return { error: "a room needs at least three points" };
  const { floor } = ctx;
  const ceiling = opts.ceiling ?? CEILING_BY_DEFAULT;
  const rect = rectCorners(points);

  // The floor slab first, so its ids are the room's lowest.
  let floorSlabs: { pos: Vec3; size: Vec3 }[];
  let ceilingSlabs: { pos: Vec3; size: Vec3 }[] = [];
  const top = floor.y + floor.wallHeight;
  if (rect) {
    floorSlabs = [rectSlab(rect.a, rect.b, floor.y, floor.thickness)];
    if (ceiling) ceilingSlabs = [rectSlab(rect.a, rect.b, top + floor.thickness, floor.thickness)];
  } else {
    const slab = polygonSlab(points, floor.y, floor.thickness);
    if (slab.over) {
      return { error: `the room floor needs more than ${MAX_SLAB_BOXES} slab boxes` };
    }
    floorSlabs = slab.boxes;
    if (ceiling) ceilingSlabs = polygonSlab(points, top + floor.thickness, floor.thickness).boxes;
  }

  const entries: { kind: EntryKind; entry: IdEntry }[] = [];
  const warnings: string[] = [];
  for (const s of floorSlabs) entries.push(boxPrim(ctx, "slab", "box", s.pos, s.size, undefined, "solid"));

  const walls = buildWall(points, true, ctx);
  if ("error" in walls) return walls;
  entries.push(...walls.entries);
  warnings.push(...walls.warnings);

  for (const s of ceilingSlabs) entries.push(boxPrim(ctx, "ceiling", "box", s.pos, s.size, undefined, "solid"));
  return { entries, warnings };
}

/**
 * Cut a gap in an existing upright `box` wall prim. `at` (a plan point) is
 * projected onto the wall's long axis (its local x); the gap is `width`
 * wide, centred there. The wall is replaced by its pieces (they keep the
 * wall's colour, behaviour, group and thickness): a left part, a right
 * part, and over the gap a lintel from `doorHeight` to the top for an
 * `opening` or `door`, or a sill and a head for a `window`. A `door` also
 * adds a `LevelDoor`. `remove` is the old wall's id, so the caller deletes
 * it. Errors when the gap does not fit, the wall is shorter than
 * `doorHeight`, or the prim is not an upright box.
 */
export function cutOpening(
  wall: Prim, at: P2, width: number, kind: "opening" | "door" | "window", ctx: BuildCtx,
): Built & { remove?: string } {
  if (wall.shape !== "box") return { error: "an opening can only be cut into a box wall" };
  if (!(width > 0)) return { error: "an opening needs a width above 0 m" };
  const rot = wall.rot ?? [0, 0, 0];
  if (rot[0] !== 0 || rot[2] !== 0) return { error: "the wall must turn only about y" };
  const height = wall.size[1];
  const thickness = wall.size[2];
  if (!(height > 0) || !(thickness > 0)) return { error: "the wall has no size" };
  if (height < DOOR_HEIGHT) return { error: `the wall is shorter than a door (${DOOR_HEIGHT} m)` };

  const yaw = rot[1];
  const t = yaw / DEG;
  const cos = Math.cos(t);
  const sin = Math.sin(t);
  const half = wall.size[0] / 2;
  const base = wall.pos[1] - height / 2;
  const top = wall.pos[1] + height / 2;
  // Local x of the gap centre: (at - centre) dot the wall's long axis.
  const s = (at[0] - wall.pos[0]) * cos - (at[1] - wall.pos[2]) * sin;
  const g0 = s - width / 2;
  const g1 = s + width / 2;
  if (g0 < -half - EPS || g1 > half + EPS) return { error: "the gap does not fit inside the wall" };
  const leftLen = g0 + half;
  const rightLen = half - g1;
  if (leftLen > EPS && leftLen < MIN_WALL_LENGTH) return { error: `the gap must leave at least ${MIN_WALL_LENGTH} m of wall at its left end` };
  if (rightLen > EPS && rightLen < MIN_WALL_LENGTH) return { error: `the gap must leave at least ${MIN_WALL_LENGTH} m of wall at its right end` };

  const entries: { kind: EntryKind; entry: IdEntry }[] = [];
  // A box from local x `from`..`to` and world y `bottom`..`top`; empty ones
  // are skipped (a gap that reaches an end leaves no piece on that side).
  const piece = (from: number, to: number, bottom: number, to2: number): void => {
    if (to - from <= EPS || to2 - bottom <= EPS) return;
    const mid = (from + to) / 2;
    const pos: Vec3 = [R(wall.pos[0] + cos * mid), R((bottom + to2) / 2), R(wall.pos[2] - sin * mid)];
    const built = boxPrim(ctx, "wall", "box", pos, [R(to - from), R(to2 - bottom), R(thickness)], [0, R(yaw), 0], wall.behaviour);
    const prim = built.entry as Prim;
    prim.colour = wall.colour; // the pieces keep the wall they came from
    prim.group = wall.group;
    if (wall.hitPoints !== undefined) prim.hitPoints = wall.hitPoints;
    entries.push(built);
  };
  piece(-half, g0, base, top);
  piece(g1, half, base, top);
  if (kind === "window") {
    piece(g0, g1, base, base + SILL_HEIGHT);
    piece(g0, g1, base + SILL_HEIGHT + WINDOW_HEIGHT, top);
  } else {
    piece(g0, g1, base + DOOR_HEIGHT, top);
  }

  if (kind === "door") {
    const mid = (g0 + g1) / 2;
    const door: LevelDoor = {
      id: ctx.nextId("door"),
      pos: [R(wall.pos[0] + cos * mid), R(base + DOOR_HEIGHT / 2), R(wall.pos[2] - sin * mid)],
      size: [R(width), R(DOOR_HEIGHT), R(thickness)],
      rotY: R(yaw),
      lock: "none",
      group: ctx.group,
    };
    entries.push({ kind: "doors", entry: door });
  }
  return { entries, warnings: [], remove: wall.id };
}

/**
 * One `stairs` or `ramp` prim between two floors, from the middle of its
 * bottom edge at `from`, climbing toward `toward` (whose distance from
 * `from` is the run). `flightBetween` does the geometry; for stairs a run
 * too short for `minTread` is an error naming the shortest run that works.
 */
export function buildFlight(
  from: P2, toward: P2, width: number, shape: "stairs" | "ramp",
  from_: Floor, to: Floor, ctx: BuildCtx, angleSnapDeg = 0,
): Built {
  const flight = flightBetween(
    { shape, from, toward, width, fromY: from_.y, toY: to.y }, STEP_HEIGHT, MAX_STEPS, angleSnapDeg,
  );
  if ("error" in flight) return flight;
  if (shape === "stairs" && flight.steps !== undefined) {
    const run = flight.size[2];
    if (run / flight.steps < MIN_TREAD) {
      const shortest = Math.round(flight.steps * MIN_TREAD * 10) / 10;
      return { error: `a ${flight.steps} step stair needs a run of at least ${shortest} m (a ${MIN_TREAD} m tread)` };
    }
  }
  const built = boxPrim(ctx, shape, shape, flight.pos, flight.size, flight.rot, "solid");
  if (flight.steps !== undefined) (built.entry as Prim).steps = flight.steps;
  return { entries: [built], warnings: [] };
}

/** One pillar at `at`: a `cylinder` (a `box` when `square`), `pillarSize`
 *  wide and the floor's `wallHeight` tall, its base on the floor. */
export function buildPillar(at: P2, ctx: BuildCtx, square = false): Built {
  const { floor } = ctx;
  const h = floor.wallHeight;
  const size: Vec3 = [R(PILLAR_SIZE), R(h), R(PILLAR_SIZE)];
  const pos: Vec3 = [R(at[0]), R(floor.y + h / 2), R(at[1])];
  return { entries: [boxPrim(ctx, "pillar", square ? "box" : "cylinder", pos, size, undefined, "solid")], warnings: [] };
}
