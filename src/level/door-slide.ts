// BP-16 (docs/plan/PLAN-BLUEPRINTS.md section 7, answer 5): doors that slide
// open. A LevelDoor with `open: "slide"` moves its own width along its local
// +x, into the wall beside the gap, over `doors.slideSeconds`; its collider
// moves with it. Pure: the build code and the level loop call these.
import editorData from "../../data/editor.json";
import type { DoorState, LevelDoor, Vec3 } from "./format";

export const SLIDE = editorData.doors;

/** The next slide offset (metres along +x) toward fully open (`width`) or
 *  shut (0), at the width per `slideSeconds`. */
export function slideStep(offset: number, open: boolean, width: number, dt: number): number {
  const target = open ? width : 0;
  const step = (width / SLIDE.slideSeconds) * dt;
  return offset < target ? Math.min(target, offset + step) : Math.max(target, offset - step);
}

/** The door's centre slid `offset` metres along its local +x. */
export function slideCentre(pos: Vec3, rotYDeg: number, offset: number): Vec3 {
  const t = (rotYDeg * Math.PI) / 180;
  return [pos[0] + Math.cos(t) * offset, pos[1], pos[2] - Math.sin(t) * offset];
}

/** True when a point (feet or centre) is within `autoReach` across the
 *  floor of the door and within its height of the door's middle. */
export function nearDoor(door: Pick<LevelDoor, "pos" | "size">, points: Iterable<Vec3>, reach = SLIDE.autoReach): boolean {
  for (const p of points) {
    const dx = p[0] - door.pos[0];
    const dz = p[2] - door.pos[2];
    if (dx * dx + dz * dz <= reach * reach && Math.abs(p[1] - door.pos[1]) <= door.size[1]) return true;
  }
  return false;
}

/** An unlocked sliding door opens for whoever comes near and shuts behind
 *  them; every other door keeps its lock. */
export function isAutoDoor(door: LevelDoor): boolean {
  return door.open === "slide" && door.lock === "none";
}

/** The state changes the unlocked sliding doors want this step: open with
 *  someone near, shut with nobody. */
export function autoDoorChanges(
  doors: readonly LevelDoor[], points: readonly Vec3[], stateOf: (id: string) => DoorState | undefined,
): { id: string; state: DoorState }[] {
  const out: { id: string; state: DoorState }[] = [];
  for (const d of doors) {
    if (!isAutoDoor(d)) continue;
    const want = nearDoor(d, points);
    const state = stateOf(d.id);
    if (want && state !== "open") out.push({ id: d.id, state: "open" });
    else if (!want && state === "open") out.push({ id: d.id, state: "locked" });
  }
  return out;
}
