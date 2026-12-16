import type { Level } from "../level/format";
import { formatTime } from "./campaign";

// The result card (2026-12-16): what a finished level says about the run,
// and the best time kept for it in this browser. Pure apart from
// localStorage, so it is tested headless; src/arena/extras.ts draws the
// card and src/menu/level-list.ts lists the best time.
//
// A level id here is the arena page's own `?level=` name ("r5-ring", or
// "local:<key>" for a level made here).

export const BEST_KEY = "dart.best.v1";
/** The most best times kept; the one set longest ago goes first. */
export const MAX_BESTS = 200;

interface Best {
  id: string;
  /** levelPrint of the level the time was set on. */
  print: string;
  /** Whole seconds, as the card shows them. */
  seconds: number;
}

export interface RunResult {
  seconds: number;
  target: number;
  finishers: number;
  parries: number;
  health: number;
  healthMax: number;
}

/** A short print of everything in the level but its `meta`: a changed level
 *  starts with no best time, a renamed one keeps it. (FNV-1a.) */
export function levelPrint(level: Level): string {
  const text = JSON.stringify({ ...level, meta: undefined });
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) h = Math.imul(h ^ text.charCodeAt(i), 0x01000193);
  return (h >>> 0).toString(36) + "-" + text.length.toString(36);
}

/** Every best time kept, oldest first. Blocked or damaged storage is none. */
function readAll(): Best[] {
  try {
    const list: unknown = JSON.parse(window.localStorage.getItem(BEST_KEY) ?? "[]");
    if (!Array.isArray(list)) return [];
    return list.filter((b) => typeof b?.id === "string" && typeof b.print === "string" && Number.isFinite(b.seconds));
  } catch {
    return [];
  }
}

/** The best time for this exact level, or null. */
export function bestTime(id: string, print: string): number | null {
  return readAll().find((b) => b.id === id && b.print === print)?.seconds ?? null;
}

/** Keeps the time if it is the best. Returns the best before this run, or
 *  null on a first finish. */
export function recordTime(id: string, print: string, seconds: number): number | null {
  const s = Math.floor(seconds);
  const before = bestTime(id, print);
  if (before !== null && before <= s) return before;
  const rest = readAll().filter((b) => b.id !== id);
  try {
    window.localStorage.setItem(BEST_KEY, JSON.stringify([...rest, { id, print, seconds: s }].slice(-MAX_BESTS)));
  } catch {
    // Blocked or full storage: the card still shows this run.
  }
  return before;
}

export interface CardRow {
  label: string;
  value: string;
  /** A short cheer beside the value, or none. */
  note?: string;
}

/** The card's rows. `before` is the best before this run, null on a first
 *  finish, or undefined when the run keeps no best (a test run from the
 *  Map Builder). */
export function cardRows(run: RunResult, before: number | null | undefined): CardRow[] {
  const s = Math.floor(run.seconds);
  const rows: CardRow[] = [{ label: "Time", value: formatTime(s) }];
  if (run.target > 0) {
    rows.push({ label: "Target", value: formatTime(run.target), note: s <= run.target ? "Beaten" : undefined });
  }
  if (before !== undefined) {
    const better = before !== null && s < before;
    rows.push({ label: "Best", value: formatTime(Math.min(s, before ?? s)), note: better ? "New best" : undefined });
  }
  rows.push(
    { label: "Finishers", value: String(run.finishers) },
    { label: "Parries", value: String(run.parries) },
    { label: "Health left", value: `${Math.ceil(run.health)} of ${run.healthMax}` },
  );
  return rows;
}
