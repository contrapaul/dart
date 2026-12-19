# PLANET-01: the Foamer planet set

Status: done (2026-12-19), not committed. Owner: Claude Opus 5.5 (orchestrator and
reviewer), Muse Glimmer 1.5 on the DGX Spark via Pi (model builder,
provider `dgx-spark-glimmer`), the PROPS-01 pipeline.

## Why

Paul's premise (PLAN.md section 6): the Foam Slayer goes through the portal
to the Foamer planet, an industrial world where new Foamers are made:
glowing rivers of sludge filling vats used for processing, a darker
atmosphere that never sets out to scare players or evoke DOOM's hell
levels. Paul asked (2026-12-19) for terrain, structures and decor for it,
built with Muse Glimmer 1.5.

## What

55 models in four new Model library groups, rows in
`art/props/catalog.json` (ids start `planet-`):

- Planet ground: ground slab, raised platform, ramp, rocks, a rock column,
  cliff wall and corner, glowing bubble cluster, vent.
- Planet sludge: river straight, corner, outflow, pool, fall, a grate
  bridge, a puddle. Modular on the 4 m grid.
- Planet factory: vats (large, small, mixer), tank tower, big pipe pieces,
  chimney, factory hall and tower, factory walls, gantries, conveyor,
  hopper, mould press, foam pods, crane, power coil, control desk, silos,
  tunnel entrance.
- Planet decor: barrel, crate, lamp, floor grate, valve station, cables,
  beacon, foam heap, shape signs, generator, scrap heap, small pipes.

Style and rules: `art/props/README.md`, "The Foamer planet". New palette
in `kit.py` (`PL_ROCK*`, `PL_METAL*`, `SLUDGE`, `SLUDGE_MINT`). No red,
orange or yellow glow, no fire or lava, nothing spiky, no skulls, faces,
cages or symbols. References written by Claude: `planet-sludge-straight`,
`planet-wall-4m`.

Labels and looks are start values for Paul. The planet's name is [Paul].

## Done when

Every row is approved from renders, the library index lists them, and the
dev editor places them textured. Results go below.

## Results

All 55 approved from renders (2026-12-19). The library lists 210 models,
55 of them in the four planet groups (ground 10, sludge 7, factory 26,
decor 12). Planet GLBs total 18.0 MB; the biggest is `planet-factory-hall`
at 1.28 MB, inside the xl class's 2 MB.

Who built what:

- Glimmer, approved as built: 31.
- Glimmer, then fixed by Claude: 15 (`ramp-4m`, `pipe-valve`, `wall-gate`,
  `scrap-heap`, `generator`, `sludge-end`, `sludge-pool`, `sludge-fall`,
  `vat-mixer`, `chimney`, `tank-tower`, `platform`, `vat-large`, `silos`,
  `factory-hall`). Glimmer's versions are kept in `art/props/.logs` until
  cleanup.
- Written by Claude: 9 (the references `wall-4m` and `sludge-straight`,
  plus `ground-raised`, `rock-spire`, `cliff-4m`, `cliff-corner`,
  `sludge-corner`, `gantry-stairs`, `tunnel`).

Glimmer ran 67 times on four Blenders. 8 runs ended on a malformed tool
call (`</atem:invoke>` with an `<|eot|>` token) and were requeued. It is
good at machines and decor, weak at large rock faces (it stacks lumps that
read as pillows or figures) and at parts that must connect (floating
funnels, braces and walkways that miss their legs).

Most fixes were the never-list in practice: pairs of lamps or bolts that
read as eyes, round lumps stacked into figures, a ball on a post. The
README now says how to avoid each.

Checked: all 55 rebuild headless from their `build.py` with no warnings
beyond `planet-foam-pod`'s trailing cables (catalogue size updated);
preflight 2159 passed, 2 skipped, no em dashes; `npm run build` passes;
the dev editor's library shows the four groups and 55 thumbnails, and a
planet model (Cable bundle) places textured with no console errors.

Not checked: the models in a lit planet level, since there is none yet,
and the live site (nothing is pushed).
