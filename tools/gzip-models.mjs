// R5 load time: Cloudflare does not compress .glb, so the build writes a
// gzipped copy beside every model in dist/models (the page reads it, see
// src/weapons/model-fetch.ts). Run by `npm run build` after vite build.
import { readdirSync, readFileSync, writeFileSync, statSync } from "node:fs";
import { join } from "node:path";
import { gzipSync, constants } from "node:zlib";

const root = new URL("../dist/models", import.meta.url).pathname;
let before = 0;
let after = 0;
function walk(dir) {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) { walk(p); continue; }
    if (!name.endsWith(".glb")) continue;
    const raw = readFileSync(p);
    const gz = gzipSync(raw, { level: constants.Z_BEST_COMPRESSION });
    writeFileSync(`${p}.gz`, gz);
    before += raw.length;
    after += gz.length;
  }
}
walk(root);
console.log(`gzip-models: ${(before / 1e6).toFixed(2)} MB of .glb, ${(after / 1e6).toFixed(2)} MB gzipped`);
