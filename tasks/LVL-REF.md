# LVL-REF: library models by reference

Status: done (2026-12-19), not pushed. Owner: Claude Opus 5.5.
Plan: `docs/plan/PLAN-LEVEL-SIZE.md` sections 3A and 5.

## Why

A model picked from the Model library is copied into the level file as a
base64 `data:` URL, so a city street of 25 models is a 20 MB level file and
the 12 MB cap (`data/editor.json` `models.maxTotalBytes`) stops it.

## What

- `ModelAsset` gains `library`: the library entry's id. An asset has either
  `data` (an imported GLB, inside the level file) or `library` (no bytes in
  the file).
- The game and the editor load a library asset from `/models/props/<id>.glb`
  on our own domain (the gzipped copy in the built site), once per id.
- The validator counts only `data` assets toward the cap. A `library` id
  must be a plain id (letters, digits, dashes).
- The Model library dialog adds a reference, not a copy. A level that
  already has an old embedded copy keeps it and still reuses it.
- Imported GLBs are unchanged: embedded, capped.

## Not in this card

- Export still writes references (the library ships with the game).
  Whether export should offer to embed them is Paul's question 2.
- Converting old embedded copies to references.

## Done when

- Tests: a library asset validates with no bytes counted; a bad id is an
  error; a pick makes a reference; the loader fetches it once and parses it.
- In the dev editor: a library model placed, saved, reopened and played.
