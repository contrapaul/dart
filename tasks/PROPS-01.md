# PROPS-01: a library of 100 textured models for the map builder

Asked (Paul, 2026-12-18): about 100 terrain, building and decor objects,
textured, made in Blender through the Blender MCP by Qwen4 35B A3B (on
linuxaimachine, via Pi), with Claude as orchestrator and reviewer, ready
to place in the map builder. Paul's note: the model is very fast and does
best when its work is reviewed and revised, not trusted on one run.

Owner: Qwen4 35B A3B via Pi (models), Claude Opus 5.5 (pipeline, kit,
review, editor library).

## How it works

- `art/props/catalog.json`: the 100 models, with a brief each, a size
  class, a target size, the collider and behaviour a placed copy starts
  with, and a status (todo, approved).
- `art/props/kit.py` (Claude): the parts, procedural materials in object
  space, then join, unwrap, bake to textures (base colour, packed
  roughness and metal, normal, emission), GLB export and preview renders.
  `kit.dry(id)` lists every part's box as numbers, because the model
  builder cannot see pictures.
- `art/props/README.md`: the builder's guide (axes, look, helpers,
  budgets, style families).
- `art/props/<id>/build.py` (Qwen): one model. Outputs
  `public/models/props/<id>.glb`, `public/models/props/thumbs/<id>.png`
  and `art/props/<id>/preview.png`.
- `tools/blender/start-mcp.py` starts the MCP for Blender addon's server
  in a GUI Blender on a port; `~/.pi/agent/bin/blender-mcp-bridge.mjs` is
  the stdio MCP server Pi talks to (one per worker, in
  `~/.pi/agent/props-workers/w<port>/.pi/mcp.json`).
- `tools/blender/props-run.py` runs one Pi per Blender, from a list or a
  live queue (`props-queue.py`, `--front` for revisions);
  `props-pending.py` and `props-sheet.py` make the review sheets;
  `props-status.py` approves.
- The review loop: Claude looks at each preview (two views and a 1.75 m
  person), approves it or writes `art/props/<id>/REVIEW.md` with numbered,
  measurable changes and queues it again. Used reviews are kept in
  `art/props/.logs/` (gitignored).
- `python3 art/props/make_index.py` writes `public/models/props/index.json`
  from the approved rows. The map builder's File menu has Model library:
  a picture grid by group with search; a pick copies the GLB into the
  level as an ordinary model asset and arms it.

## Results

2026-12-18 (Claude Opus 5.5, reviewing): 100 of 100 approved.

- Qwen4 35B A3B (`--provider qwen4-machine --model qwen4-35b-a3b
  --thinking low`) built 99; `crate-small` is Claude's worked example.
- 127 Pi runs on six workers (six GUI Blenders, ports 9876 to 9881), 1 to
  8 minutes each. 75 models were approved on their first run, 21 after
  one revision, 2 after two (`wall-window`, `barrel-metal`), and
  `cliff-chunk` after three (it needed a new plan, not more notes).
- 28 written reviews. The usual asks: shapes that read wrong (sandbags as
  balls, a toy ball with rings), style matching its family's reference,
  hidden backs, letter-like marks (the hydrant), parts across a doorway.
- Two runs stopped on the model's output limit (one huge reply, nothing
  written): `arch-gate` round 1 and `cliff-chunk` round 3. A note asking
  for a short file first, then edits, fixed both.
- Qwen chased a size warning for 15 minutes once (the sign post) when my
  review had changed the size; the README now says that warning is
  expected.
- Kit fixes found by review, not by Qwen: preview framing, smooth shading
  across boolean cuts, metal capped at 0.6 (the game has no environment
  map without a sky, so fully metallic parts drew black), wood grain as
  rings round the axis (bands read as rope), sphere lunes for the ball.
- Every GLB was rebuilt at the end from its build.py by the final kit,
  headless (`Blender -b --python art/props/kit.py -- <ids>`): 100 built,
  no warnings. 19 MB of GLB in all, the largest 0.39 MB; 2.5 MB of
  thumbnails. `art/props/overview.jpg` shows all of them.
- Map builder: File, Model library. Checked in the dev server and in the
  built site (`dart-dist`, the gzipped copy is read), placed in the
  editor and seen in play mode with a Foamer, no console errors.

Not done or not checked:

- Looks, names and colours are start values for Paul. Labels are plain
  descriptions, not fiction names.
- Breakable hit points (10, 20, 40 by size) are untuned.
- Only a handful of models were placed and seen in play; collisions were
  not walked against for each one. Doorways (`wall-door`, `door-frame`,
  `arch-gate`) default to the mesh collider so the opening stays open;
  that was checked by numbers, not by walking through.
- A level carries each library model inside its file (the 12 MB level
  cap holds about 40 distinct library models at their average 0.19 MB).

