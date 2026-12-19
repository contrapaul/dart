import type { Level, ModelAsset } from "./format";

// LVL-DISK: a level on disk is a folder, levels/<id>/ in the repo:
// level.json, and each imported GLB as its own file under models/, which
// the JSON names (`file`) instead of carrying the bytes. Library models are
// references already (LVL-REF) and stay as they are. The dev server's
// plugin (tools/levels-disk.ts) uses these two functions; the editor only
// ever sees an ordinary level with data: URLs. Pure, so it is tested
// headless and the later bake (LVL-BAKE) can read the same folders.

/** A level folder's or a model file's name: letters, digits and dashes, so
 *  no request can reach a path outside levels/. */
export const DISK_ID = /^[a-z0-9][a-z0-9-]*$/;

const MODEL_FILE = /^models\/[a-z0-9][a-z0-9-]*\.glb$/;

/** An asset as level.json keeps it: `file` in place of an imported GLB's
 *  data. */
export type DiskAsset = Omit<ModelAsset, "data"> & { file?: string };

export interface DiskFile {
  /** Relative to the level's folder, such as "models/rock.glb". */
  path: string;
  bytes: Uint8Array;
}

function bytesOf(dataUrl: string): Uint8Array {
  const comma = dataUrl.indexOf(",");
  if (!dataUrl.startsWith("data:") || comma < 0 || !dataUrl.slice(0, comma).endsWith(";base64")) {
    throw new Error("model data is not a base64 data: URL");
  }
  return Uint8Array.from(atob(dataUrl.slice(comma + 1)), (c) => c.charCodeAt(0));
}

function base64Of(bytes: Uint8Array): string {
  let text = "";
  for (let i = 0; i < bytes.length; i += 0x8000) text += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(text);
}

/** A plain file name from an asset id, numbered on when two would clash. */
function fileName(id: string, taken: Set<string>): string {
  const stem = id.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "model";
  let name = stem;
  for (let n = 2; taken.has(name); n++) name = `${stem}-${n}`;
  taken.add(name);
  return `models/${name}.glb`;
}

/** The level as level.json's text and the GLB files beside it. */
export function splitLevel(level: Level): { json: string; files: DiskFile[] } {
  const files: DiskFile[] = [];
  const taken = new Set<string>();
  const out: Record<string, unknown> = { ...level };
  if (level.modelAssets) {
    out.modelAssets = level.modelAssets.map((a): DiskAsset => {
      if (a.data === undefined) return a;
      const { data, ...rest } = a;
      const path = fileName(a.id, taken);
      files.push({ path, bytes: bytesOf(data) });
      return { ...rest, file: path };
    });
  }
  return { json: `${JSON.stringify(out, null, 2)}\n`, files };
}

/** The level back from level.json's text, reading each named GLB with
 *  `read` (a path relative to the folder). A file path that is not a plain
 *  models/<name>.glb is refused. */
export function joinLevel(json: string, read: (path: string) => Uint8Array): Level {
  const level = JSON.parse(json) as Level;
  const assets = level.modelAssets as DiskAsset[] | undefined;
  if (assets) {
    level.modelAssets = assets.map((a): ModelAsset => {
      if (a.file === undefined) return a;
      if (!MODEL_FILE.test(a.file)) throw new Error(`model asset ${a.id}: ${a.file} is not a models/<name>.glb path`);
      const { file, ...rest } = a;
      return { ...rest, data: `data:model/gltf-binary;base64,${base64Of(read(file))}` };
    });
  }
  return level;
}
