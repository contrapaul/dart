import type { Level } from "../level/format";

// LVL-DISK: the editor's side of levels on disk. Only the dev server
// (`npm run dev`, tools/levels-disk.ts) answers /__levels, so these are
// offered only in a dev build. The one place the editor reaches the disk:
// a later desktop wrapper or a browser folder picker would answer here.

export const diskAvailable = import.meta.env.DEV;

export interface DiskLevel {
  id: string;
  name: string;
  /** Milliseconds since 1970. */
  saved: number;
}

async function ask<T>(url: string, init?: RequestInit): Promise<T> {
  const r = await fetch(url, init);
  const body = await r.json() as T & { error?: string };
  if (!r.ok) throw new Error(body.error ?? `${url}: ${r.status}`);
  return body;
}

export function listDiskLevels(): Promise<DiskLevel[]> {
  return ask<DiskLevel[]>("/__levels");
}

export function readDiskLevel(id: string): Promise<Level> {
  return ask<Level>(`/__levels/${id}`);
}

export async function writeDiskLevel(id: string, level: Level): Promise<void> {
  await ask(`/__levels/${id}`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify(level) });
}
