# R5 review: wheel redraw + gzipped blaster models

Review of `33c7748` and `3632bd8`, read-only. No code changed.

## Wheel (33c7748)

The change is sound. `pickNode` reads the pointer's offset from the hub (src/ui/wheel-view.ts, `setPointer` / `currentPick`), and game.ts accumulates the mouse delta into `wheelPointer` (src/game/game.ts:1190-1197), so moving the hub does not shift the pick. Nodes are drawn at `center + radius * (cos, sin)` and the hub at the same center with `translate(-50%, -50%)` (src/ui/wheel-view.ts:69-71, 80-90, src/style.css .wheel-hub/.wheel-node), so they stay on the rings. `wheelCentre` clamps to keep the wheel on screen, and the small-screen fallback centers it.

Findings, all minor:

1. src/ui/wheel-view.ts:72-73 and 92-98: `show()` does not clear `this.nodes` before pushing. `hide()` resets it, so the normal show/hide cycle is fine, but a second `show()` without an intervening `hide()` would leave stale (detached) nodes in `this.nodes`; `setPointer` would then `classList.add("is-hot")` on detached nodes (harmless, but the hot-node index math in `setPointer` counts `blasters.length + melee.length`, which is still consistent). Not a live bug given the current caller guards with `wheelOpen`. Confidence: high that it is benign today, low that it is latent.
2. src/ui/wheel-view.ts:74-75: `this.root.clientWidth || window.innerWidth`: on a normal screen the root is `position: fixed; inset: 0`, so clientWidth is the viewport width; fine. The `||` fallback covers a zero-size read; if the root is ever clipped by the layout it would silently fall back to the window size, which would place the wheel off-screen. Cosmetic only. Confidence: medium.
3. No finding: the pick still matches what is drawn. Confidence: high.

## Blaster model loading (3632bd8)

1. src/weapons/loadout.ts:137-155: `onLoaded` now fires in arrival order, not data order, and the attach/creation block now runs after all models load. Previously the progress callback fired after each model was attached, in data order. Today the only consumer is `boot.progress("Loading blasters", i, n)` in src/game/game.ts:267-268, which only reads the count (`done / total`), so the reordering is invisible. No caller relies on one model loading before another (there is no per-model attach or hook). Confidence: high.
2. src/weapons/loadout.ts:138-150: failure behavior: `Promise.all` rejects as soon as one model fails; the other models keep loading and their `.then` handlers still call `onLoaded` (progress callbacks) after the rejection. So a boot abort can still fire "Loading blasters 3 / 8" after the game hit the error. Benign (the boot report writes to a status line), but it is a new order versus before. Confidence: high on the mechanism, medium on the visible impact.
3. src/weapons/model-fetch.ts:14-24: the gzip fallback path: if `r.ok && r.body` and the body is not gzip (a 200 SPA-fallback HTML page), `pipeThrough(DecompressionStream("gzip"))` throws, `await` rejects inside the `try`, and the catch falls back to the plain file. Correct. If the .gz is missing entirely, Cloudflare's `not_found_handling: "single-page-application"` (wrangler.jsonc) answers with the index.html at status 200, not a 404, so this catch is load-bearing and it does work. If the .gz is missing AND the plain file is also missing, the plain fetch returns the HTML page with `r.ok === true`, so `r.arrayBuffer()` returns HTML bytes and the `GLTFLoader.parseAsync` in src/weapons/viewmodel.ts:164 throws: same as the pre-change behavior (equivalent to a missing model failing). The `r.ok` check in the fallback cannot detect the SPA fallback, so a genuinely missing model reports as a parse error, not a fetch error. Confidence: high.
4. src/weapons/model-fetch.ts:15-17: one real edge: if `r.body` is present but the response is gzip-encoded-by-Cloudflare (the server sets `Content-Encoding: gzip` on a .gz response that it does not also decompress), `r.body.pipeThrough` might see an already-decoded body and throw, falling back to the plain file (works). Not a bug.
5. src/weapons/viewmodel.ts:163-165: `parseAsync` is given the decompressed buffer and the base path derived from `spec.model`. `GLTFLoader.loadAsync` and `parseAsync` with the same base resolve external textures the same way, so no regression. Confidence: high.
6. No other .glb loader reads the plain file in the built game: the only other GLTFLoader is src/level/models.ts:59, which parses an ArrayBuffer from an embedded base64 data URI (model import feature), unaffected. Confidence: high.
7. tools/gzip-models.mjs: runs after `vite build` on `dist/models`, which is where the models are copied to; nothing in the build re-zips or re-gzips them after. It ignores non-.glb files and walks recursively, so no gap. Confidence: high.
8. src/weapons/model-fetch.ts:14: `import.meta.env.PROD` gates the gz path, so the dev server and the tests still read the plain file. Good. Confidence: high.

## Summary

No crash-level bugs in either commit. The one substantive observation is that the single-page fallback turns a missing .gz (or .glb) into a 200, which is handled gracefully for the .gz path, but never for the plain path: a missing model in prod surfaces as a GLTF parse error from HTML bytes rather than a fetch error. `onLoaded` reordering and the delayed attach are invisible to the only caller today. Wheel pick still matches the drawn wheel.
