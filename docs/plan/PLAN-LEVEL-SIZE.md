# The level size cap, loading, and a desktop app

Status: **proposal for Paul** (2026-12-18, section 5 added 2026-12-19).
Built 2026-12-19: LVL-REF and LVL-DISK (`tasks/`). LVL-BAKE and LVL-LOAD are not.

## 1. What the 12 MB cap is

It is our own rule, not a browser or Cloudflare limit:
`data/editor.json` `models.maxTotalBytes` (12 MB) and `maxAssetBytes`
(3 MB), checked in `src/level/validate.ts`. It exists because every model a
level uses is copied into the level file as a base64 `data:` URL
(`design/EDITOR-V2.md`, ED-35), so the cap is really a cap on the level
file's size. Base64 adds a third: 12 MB of models is a 16 MB level file.

Things that make the file size matter today:

- Shipped levels in `data/levels/` are imported into the JavaScript bundle
  (`import.meta.glob(..., { eager: true })` in `src/arena/levels.ts`). A
  level carrying 15 MB of models would make the game's own script 20 MB.
- Cloudflare static assets refuse any single file over 25 MiB.
- A level shared by exported file carries every model it uses.

## 2. What a city level weighs

An example street of 25 different city models (seven buildings, one
damaged, street furniture, road pieces, invasion props):

| Measure | Size |
|---|---|
| The models, as GLB files | 14.8 MB |
| The level file with them inside (base64) | 19.7 MB |
| The same models gzipped, as the server sends them | 8.7 MB |
| **Texture memory on the graphics card** (RGBA with mipmaps) | **about 540 MB** |
| The same textures GPU-compressed (BC7 / ASTC) | about 135 MB |

Textures are 57% of a building's file (`city-arcade`), and an `xl`
building has a 2048 texture plus three at 1024.

The last two rows matter most. The performance target (PLAN 7.1) is a
laptop with integrated graphics, where graphics memory is shared with the
system, and the benchmark is a base Apple Silicon Mac. Half a gigabyte of
textures for one street is a real risk there, whatever the file size cap,
**and a desktop app does not change it**: the GPU is the same.

## 3. Options for the web game

### A. Library models by reference (recommended first)

A placed library model points at its library id (`library:city-arcade`)
instead of carrying a copy. The game loads it from `/models/props/` on our
own domain, as it already does in the editor's picker.

- For: the cap stops applying to library models; a level file stays a few
  hundred KB; the browser caches each model once for every level; the
  server sends it gzipped (about 40% smaller); shipped levels stop
  bloating the script; nothing comes from another host.
- Against: a level depends on the library. If a model is later changed,
  old levels change with it; removed models need to stay (or the export
  embeds a copy). A shared level only plays on a game version that has the
  model, which is always true for the shipped library.
- Keep embedding (and the cap) for the player's own imported GLBs. Export
  could offer "include library models" for safety.
- Size: one card. The format gains one field, the loader one branch, the
  validator one rule.

### B. GPU-compressed textures (KTX2 / Basis)

Bake to KTX2 with Basis Universal compression instead of JPEG. three.js
ships the transcoder (`node_modules/three/examples/jsm/libs/basis/`, wasm)
so it is bundled with the game, nothing fetched.

- For: texture memory about a quarter (540 MB to about 135 MB for the
  street); files similar or smaller; faster upload to the GPU, fewer
  hitches when a level starts.
- Against: one more step in the Blender pipeline (a KTX2 encoder,
  `toktx` or `basisu`, run locally); the wasm transcoder adds a few hundred
  KB to the game; a rebuild of all 155 models (one command, about 15
  minutes).
- Cheaper half-step: 1024 base textures for `xl` buildings (half the
  texture memory, a softer look up close).

### C. A budget meter instead of a hard cap

The editor shows the level's download and texture memory against the
target, warns when over, and only refuses past a much higher hard limit.
Most useful once A and B exist, because then the numbers mean something.

### D. An engaging loading screen

The game already has a loading screen with the controls card. With A, a
level's first load is its models' gzipped size (about 9 MB for the
example street; later levels reuse what is cached). Real progress per
model, a tip or a Foamer card, and a "ready" button so the player starts
when they are. This hides the wait but does not fix texture memory or the
script bloat, so it goes with A and B, not instead of them.

## 4. A desktop app

The same game wrapped as an app: Electron (bundles Chromium) or Tauri
(uses the system's web view). The code stays web code either way.

**For**

- No download per visit: every model ships on disk, so file size stops
  mattering for loading (memory still does).
- Steam is a place to be found, with reviews, workshop-style level sharing
  later, and controller support players expect.
- Levels as real files on disk, easy to share and mod.
- No browser quirks: Esc leaving fullscreen, pointer lock prompts, Ctrl+W
  closing the tab, browser zoom. One known Chromium version (Electron) to
  test against.
- Works offline.

**Against**

- Friction: a link becomes a download and an install. Many of the
  players (students, school machines) cannot install software at all.
- China: the web game on our own domain is reachable; a desktop download
  needs a host that is also reachable (GitHub release downloads are often
  slow there), and Steam's reachability there needs checking before
  counting on it.
- Signing and trust: an unsigned app shows scary warnings. macOS needs the
  Apple Developer Program (yearly fee) and notarization; Windows needs a
  code signing certificate (yearly) or SmartScreen warns every player.
  Steam has its own fee per game.
- Three platforms to build, test and update, and an update system to run.
  Today a push to `main` updates everyone in a minute.
- Electron adds about 100 MB or more to every download; Tauri is small but
  uses the system web view, whose WebGL speed differs per platform
  (Safari's engine on macOS, WebView2 on Windows, WebKitGTK on Linux,
  the weakest).
- It does not fix texture memory, which is the real limit (section 2).

**Verdict (proposed):** stay a web game. Do A and B now; they remove the
cap for library models and fix the memory problem for web and desktop
alike. A desktop build stays possible later as a wrapper around the same
code (most likely Electron for Steam), as an extra, not a replacement,
when there is a reason such as a Steam release.

## 5. An offline editor with a build step (Paul, 2026-12-19)

Paul's idea: author levels in an editor that reads everything from disk,
then optimize each level once it is laid out, for the web game. For Paul
first, maybe for others later.

### What already exists

Paul already runs the editor offline: `npm run dev` serves it from his own
machine. What it lacks is the disk. Today a level is saved in the
browser's IndexedDB or downloaded as one JSON file, with every model
inside it, and shipped levels are bundled into the script. The build
already has a post-step that rewrites models (`tools/gzip-models.mjs`).

### Proposed shape

1. **Levels as folders on disk.** `levels/<id>/level.json` with library
   models by reference (section 3A) and the level's own GLBs as files
   beside it. A dev-only Vite plugin lets the editor open and save these
   (only under `npm run dev`; the deployed editor is unchanged). No size
   cap while authoring, only a budget readout.
2. **A level build ("bake"), run on Paul's machine.** A Node script reads
   a level folder and writes an optimized package to
   `public/levels/<id>/`: only the models the level uses, deduplicated
   and pruned, textures converted to KTX2 (section 3B), small static parts
   merged, and a report of download size and texture memory that stops
   the bake when a level is over budget. Use glTF-Transform for this (a
   mature, maintained glTF library, a dev dependency only, nothing at
   runtime). The KTX2 encoder (KTX-Software's `toktx`) is a local install.
3. **The game loads a package from our own domain** when a level starts,
   behind the loading screen, instead of bundling it into the script.

Why the bake runs locally and its output is committed: Cloudflare builds
the site on every push and has no `toktx`, and baking every level on
every push would be slow. The baked package is a build product, like the
model GLBs are today.

### For

- No cap while building; every resource on disk; levels and models are
  plain files in git, so they diff, roll back, and Claude or Qwen can
  build or check them.
- The players get the optimized result: small downloads, a quarter of the
  texture memory, nothing bundled into the script.
- KTX2 happens in the bake, so the Blender pipeline and the source models
  stay as they are (JPEG, editable).
- No installer, no signing, no app stores. The game stays one link.
- The editor stays one editor: the disk is just another place to save.

### Against

- Two save paths (browser and disk) to keep in step; tests must cover
  both.
- A bake step to remember: a changed level is not live until it is baked
  and committed (the report and a check in `npm run check` can catch a
  stale package).
- The players' in-browser editor keeps its embedded models and a cap
  (higher once library models are references), so their levels are not
  baked. Fine for now.
- `toktx` has to be installed on Paul's Mac (one download, KTX-Software).

### Others later

The disk access sits behind one small interface. For other creators it
can later be served by Chrome's File System Access API (the deployed
editor opens a folder, Chrome and Edge only) or by a desktop wrapper
(Electron) around the same editor with Node's file system. Either is a
later card; the bake and the package format stay the same.

### Suggested cards

| Card | What |
|---|---|
| LVL-REF | Library models by reference (3A). Needed by everything below |
| LVL-DISK | Levels as folders, dev-only open and save from disk |
| LVL-BAKE | The bake script, KTX2, the budget report, `public/levels/` packages |
| LVL-LOAD | The game loads a package at level start, with real progress on the loading screen |

## 6. Questions for Paul

1. The offline editor and bake (section 5): start with LVL-REF and
   LVL-DISK?
2. Library models by reference (A): should export embed them anyway?
3. KTX2 textures (B) in the bake, or 1024 textures for buildings for now?
4. Is a Steam release something you want one day? It is the main reason
   to build a desktop version.
5. The loading screen: what should it show (Foamer cards, tips, lore,
   a mini game)? That part is yours.
