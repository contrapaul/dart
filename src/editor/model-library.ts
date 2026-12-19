import type { ModelAsset, PlacedModel } from "../level/format";
import { assetIdFromName } from "./models-editor";

// PROPS-01: the model library. Ready-made GLBs built in Blender from
// art/props (see art/props/README.md) are served with the game under
// /models/props/, listed in /models/props/index.json. LVL-REF: picking one
// adds a reference to it (its library id), not a copy, so the level file
// stays small and the game loads the model from this site in play. Old
// levels with an embedded copy keep it. Pure parts here; the dialog is in
// model-library-ui.ts.

export { LIBRARY_BASE } from "../level/models";

export interface LibraryEntry {
  id: string;
  label: string;
  group: string;
  /** Metres: width, depth, height. */
  size: [number, number, number];
  collider: NonNullable<PlacedModel["collider"]>;
  behaviour: PlacedModel["behaviour"];
  /** A breakable model's hit points. */
  hitPoints?: number;
}

export interface LibraryIndex {
  dart: "dart-props";
  version: 1;
  entries: LibraryEntry[];
}

/** The entries by group, groups in first-seen order, entries by label. A
 *  search keeps entries whose label, group or id holds every word. */
export function libraryGroups(entries: LibraryEntry[], search = ""): [string, LibraryEntry[]][] {
  const words = search.toLowerCase().split(/\s+/).filter(Boolean);
  const groups = new Map<string, LibraryEntry[]>();
  for (const e of entries) {
    const text = `${e.label} ${e.group} ${e.id}`.toLowerCase();
    if (!words.every((w) => text.includes(w))) continue;
    if (!groups.has(e.group)) groups.set(e.group, []);
    groups.get(e.group)!.push(e);
  }
  for (const list of groups.values()) list.sort((a, b) => a.label.localeCompare(b.label));
  return [...groups];
}

/** The level asset a library entry already is in this level, if any: a
 *  reference to it, or an old embedded copy (its name is the entry's label
 *  and its id starts with the entry's id). */
export function libraryAssetIn(assets: ModelAsset[], entry: LibraryEntry): ModelAsset | undefined {
  return assets.find((a) => a.library === entry.id)
    ?? assets.find((a) => a.library === undefined && a.name === entry.label && (a.id === entry.id || a.id.startsWith(`${entry.id}-`)));
}

/** A new level asset for an entry: a reference by its library id. Its id
 *  is the entry's id (numbered on if that is taken by something else), its
 *  name the entry's label. */
export function libraryAsset(entry: LibraryEntry, taken: Iterable<string>): ModelAsset {
  return { id: assetIdFromName(entry.id, taken), name: entry.label, library: entry.id };
}

/** The defaults a placed copy of a library model takes (collider,
 *  behaviour and a breakable one's hit points), or null for an asset that
 *  did not come from the library. */
export function libraryDefaults(
  entries: LibraryEntry[], asset: ModelAsset | undefined,
): Pick<PlacedModel, "collider" | "behaviour" | "hitPoints"> | null {
  if (!asset) return null;
  const entry = entries.find((e) => libraryAssetIn([asset], e));
  if (!entry) return null;
  const hp = entry.behaviour === "breakable" ? { hitPoints: entry.hitPoints } : {};
  return { collider: entry.collider, behaviour: entry.behaviour, ...hp };
}
