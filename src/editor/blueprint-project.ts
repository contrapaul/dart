// BP-11 (docs/plan/PLAN-BLUEPRINTS.md section 2, "Project and copy"): copy
// things to another floor, or a whole floor's prims up or down. The copies
// are plain entries with fresh ids and fresh groups, not tied to their
// source, added as one undo step.
//
// Not `doc.duplicate`: that snaps a copy's position to the grid, which
// moves a wall centred at 4.8 m to 5.0 m. A floor copy keeps the exact gap.
import type { Floor } from "../level/format";
import { idPrefix, type EntryKind, type IdEntry, type LevelDoc } from "./doc";
import { primOnFloor, primTop } from "./blueprint-floors";
import editorData from "../../data/editor.json";

/** Copies the entries named to the target floor, moved up (or down) by the
 *  gap between the two floors. Triggers are never copied (a copy of logic
 *  without its intent makes ghosts). Returns the new ids, in order. */
export function copyToFloor(doc: LevelDoc, ids: string[], from: Floor, to: Floor): string[] {
  const dy = to.y - from.y;
  if (dy === 0) return [];
  const groups = new Map<string, string>();
  const added: { kind: EntryKind; entry: IdEntry }[] = [];
  for (const id of ids) {
    const kind = doc.kindOf(id);
    const src = kind && kind !== "triggers" ? doc.find(kind, id) : undefined;
    if (!kind || !src?.pos) continue;
    const copy: IdEntry = { ...structuredClone(src), id: doc.nextId(idPrefix(kind, src)) };
    copy.pos = [src.pos[0], src.pos[1] + dy, src.pos[2]];
    if (src.group) {
      if (!groups.has(src.group)) groups.set(src.group, doc.nextGroup(groups.values()));
      copy.group = groups.get(src.group)!;
    }
    // The batch is not in the level yet, but nextId's counter only climbs,
    // so its ids never repeat within the batch.
    added.push({ kind, entry: copy });
  }
  doc.addMixed(added, `copy ${added.length} thing${added.length === 1 ? "" : "s"} to ${to.name}`);
  return added.map((a) => a.entry.id);
}

/** Copies every prim standing on `from` (walls, pillars, stairs, and its
 *  slab unless wallsOnly) to `to`, as one undo step. Markers stay. */
export function projectFloor(doc: LevelDoc, from: Floor, to: Floor, wallsOnly: boolean,
  tol = editorData.floors.tolerance): string[] {
  const ids = (doc.level.prims ?? [])
    .filter((p) => primOnFloor(p, from, tol))
    .filter((p) => !wallsOnly || Math.abs(primTop(p) - from.y) > tol)
    .map((p) => p.id);
  return copyToFloor(doc, ids, from, to);
}
