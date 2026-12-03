// R4-05: the ids hidden while editing, kept by the view and never saved in
// the level. Pure helpers so the set and the pick skip can be tested
// headless.

/** The set of ids hidden while editing. Not saved; cleared on New and on
 *  opening another map. */
export class HiddenIds {
  private ids = new Set<string>();
  has(id: string): boolean {
    return this.ids.has(id);
  }
  add(id: string): void {
    this.ids.add(id);
  }
  remove(id: string): void {
    this.ids.delete(id);
  }
  toggle(id: string): boolean {
    if (this.ids.has(id)) {
      this.ids.delete(id);
      return false;
    }
    this.ids.add(id);
    return true;
  }
  clear(): void {
    this.ids.clear();
  }
  get size(): number {
    return this.ids.size;
  }
  /** The ids, for the outliner to read the eye state. */
  all(): string[] {
    return [...this.ids];
  }
}

/** Whether a mesh or marker should be drawn: not hidden by the eye, and
 *  not "starting hidden" while hidden-prim drawing is off. */
export function drawnOut(hidden: HiddenIds, id: string, startsHidden: boolean, skipHidden: boolean): boolean {
  if (hidden.has(id)) return false;
  if (skipHidden && startsHidden) return false;
  return true;
}

/** The set a pick skips: the caller's skip, the locked ids, and the ids
 *  hidden while editing. */
export function pickSkipSet(locked: Set<string>, hidden: HiddenIds, skip?: Set<string>): Set<string> {
  const all = new Set([...locked, ...hidden.all()]);
  if (skip) for (const id of skip) all.add(id);
  return all;
}
