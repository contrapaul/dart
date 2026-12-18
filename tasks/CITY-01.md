# CITY-01: city structures for the earth levels

Status: done (2026-12-18), all 55 approved. Owner: Claude Opus 5.5 (orchestrator and
reviewer), Qwen4 35B A3B via Pi (model builder), the PROPS-01 pipeline.

## Why

Paul's premise (PLAN.md section 6, 2026-12-18): a portal opens and Foamers
invade the earth. The earth levels take place in the hero's home city: a
colourful 1990s Japanese city with the feel of a cartoon game town, some
parts pristine and some damaged. This card builds that city's structures
for the map builder. The Foamer planet (sludge rivers, processing vats) is
a later card.

## What

55 models in four new Model library groups, rows in `art/props/catalog.json`
(ids start `city-`):

- City homes: houses, an apartment block, row houses, garden walls.
- City shops: corner store, shop house, cafe, game arcade, office tower,
  station, shopping arcade gate and roof, billboard, vertical sign.
- City street: utility pole, drink machines, phone booth, postbox, traffic
  light, railway crossing, footbridge, cars, bike rack, guardrail, corner
  mirror, trees, planter, play dome, slide, road, crossing, pavement,
  rooftop tank, air conditioners.
- City invasion: rubble, a foam burst through a wall, a foam spill, a
  crater, a street barricade, a car on its roof.

Every key building (and the wall, pole and car) has a `-damaged` version
built on its approved pristine model with `k.base`, so the pair matches.

## Rules for this set

- The style section "The city" in `art/props/README.md`. References built
  by Claude: `city-house-small` and `city-house-small-damaged`.
- No letters, numbers or kanji on signs: coloured shapes only. No shrines
  or temples (no religious imagery). No copy of any game's buildings,
  characters or symbols. Pink, dart blue and dart yellow stay reserved.
- Damage is playful wreckage: purple foam growths, broken edges, rubble.
  No fire, no burnt black, no people.
- The portal itself is `[Paul]` and not in this set.

## Kit changes

`art/props/kit.py`: the `xl` size class (20000 triangles, 2048 textures,
2 MB) for whole buildings, the city palette constants, the `rooftile`
material, `k.base` / `k.drop` for damaged versions, `k.foam_growth` and
`k.rubble`; a cutter with no material now takes its target's material.

## Results

- All 55 approved and rebuilt headless from their build.py with the final
  kit: no failures. 53 built by Qwen4 35B A3B in 81 runs (29 approved on
  the first run, 20 after one revision, 4 after two); 2 references by
  Claude; 5 finished by hand by Claude (see HANDOFF).
- What went wrong and the fix: long thinking (Qwen checking overlaps by
  hand) used the whole output budget 5 times, fixed by a think-briefly
  rule; opaque glass hid shop interiors (no pane on shop windows); flat
  purple shapes read as paint (foam only through `k.foam_growth`); early
  damaged versions too timid (the 30 m rule); the brick material drew
  stripes on Y-facing walls (kit fixed).
- Sizes: 55 GLBs, 31 MB (largest `city-apartment-damaged` 1.7 MB).
  Overview: `art/props/overview.jpg`.
- Not checked: walking into the models in play; Paul's look at labels,
  colours and the damage level.
