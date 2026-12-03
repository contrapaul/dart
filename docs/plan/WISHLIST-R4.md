# Round 4 wishlist (Paul, 2026-12-03)

Paul's message, item by item, in his words where they matter, with the
lead's triage. Builders and planners read this first.

| # | Item | Triage |
|---|---|---|
| 1 | Tuning panels: the "reset" button pops up when a value changes and pushes the number box left, so the next click on "up" hits "reset". The reset must always sit to the right of each value, greyed out until the value is changed. All tuning panels. | Bug card R4-01 |
| 2 | "Elements do not remain hidden when working around them." | Bug card R4-05. Cause found: the outliner's eye only sets the mesh's `visible`, and every redraw rebuilds the meshes (src/editor/view.ts), so hidden things come back. Only prims have an eye, and a hidden prim is still picked. |
| 3 | A cap on Foamers alive at once, about 10: placed Foamers past it never spawned. | Bug card R4-02. Cause: `data/foamers.json` spawner.max is 12; `src/level/placed.ts` spawnOne leaves a Foamer that does not fit waiting for a trigger, which a sight woken one never gets. |
| 4 | Dramatically reduce the volume of footsteps. | Lead, data only. |
| 5 | Strafing: darts no longer seem to leave the muzzle, they leave from the left of the blaster. | Bug card R4-03. |
| 6 | Lights cannot be rotated or scaled. | Bug card R4-04. Cause: `src/editor/marker-mode.ts` gives a sizeless marker that is not upright or a model only the move handle. |
| 7 | F09 lives and walks after two legs and its head are gone. Two legs down must be death. | Bug card R4-06. |
| 8 | The crosshair is off, up and right, or the outer circle is. | Lead. Cause found: `#lockmarker` is 30 px plus a 2 px border each side, pulled back by 15 px, so it sits 2 px right and down of the dot. Also check where darts land against the dot. |
| 9 | Reduce the volume of reload, racking and pumping sounds. | Lead, data only. |
| 10 | B07: fire much further, a far more satisfying explosion, and no foam ball left on the map afterwards. The explosion effects are to be done again, not added to. | Plan GPU0, then cards. |
| 11 | Holding Q slows time and brings up a radial weapon wheel, as in the modern arena shooters Paul named. The wheel shows each blaster's rounds and a side (profile) view of it. | Plan GPU0, then cards. |
| 12 | Build a sword and a two-handed weapon. | Plan GPU0, then cards. Names and looks are Paul's: `[Paul]` placeholders. |
| 13 | Impact effects for ordinary terrain hits: a few cubes scattering and fading, in the terrain's colour. A hit on a hazard throws cubes of its liquid. | Plan GPU0, then cards. |
| 14 | Illumination on shapes: a shape that glows (and lights its surroundings, if not too costly). | Plan GPU1, then cards. |
| 15 | A "section view" in the Map Builder that hides everything above a height, for interiors, tunnels and levels with height. | Plan GPU1, then cards. |

Rules that hold for every card (from `AGENTS.md` and `CLAUDE.md`): no em
dashes, nothing fetched from another host, tuning numbers in `data/`, no
`Math.random` in simulation, every spawner has a hard cap, never the words
Nerf or DOOM in the game, Paul writes names and looks.
