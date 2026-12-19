# LVL-DISK: levels as folders on disk (dev only)

Status: done (2026-12-19), not pushed. Owner: Claude Opus 5.5.
Plan: `docs/plan/PLAN-LEVEL-SIZE.md` section 5. Needs LVL-REF.

## Why

Paul builds levels on his own machine. Levels saved in the browser's
IndexedDB are not files: they cannot be committed, diffed, or read by the
later bake step (LVL-BAKE).

## What

- A level on disk is a folder `levels/<id>/` in the repo: `level.json`, and
  each imported GLB as its own file in `models/<asset id>.glb`, with the
  JSON pointing at it (`"file": "models/<asset id>.glb"`) instead of
  carrying the bytes. Library models are references (LVL-REF).
- A Vite plugin (`tools/levels-disk.ts`), only under `npm run dev`, serves
  `/__levels` (list), and reads and writes one level. The deployed site
  has no such route and its editor is unchanged.
- In the dev editor, the File menu gains "Save to disk" and "Open from
  disk". Once a level is on disk, every autosave writes it there too.
- Ids are plain (letters, digits, dashes), so a request cannot reach a
  path outside `levels/`.

## Not in this card

- No size readout or budget (LVL-BAKE's report).
- The game does not play from disk folders yet (LVL-LOAD).

## Done when

- Tests: splitting a level into JSON and GLB files and joining it back
  gives the same level; bad ids are refused.
- In the dev editor: a level with a library model and an imported GLB is
  saved to disk, the files are there, and it opens again.
