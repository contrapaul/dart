# Requests from bp-tools

## BP-13: two `data/editor.json` `blueprint` fields I had to hard-code

`tasks/BP-13.md` pins two tuning numbers that have no data field yet, so I
used local constants in `src/editor/blueprint-tools.ts`. If a data owner
adds them, I (or the merge) can switch the constants to reads.

1. `blueprint.breakableHitPoints` (a number, the card says 3). A breakable
   wall prim is given `hitPoints: 3` in `buildWall`. Today this is the local
   `BREAKABLE_HIT_POINTS = 3`.
2. `blueprint.wallThickness` (a number, in metres). `buildWall` uses
   `floor.thickness` (0.3) for a wall's thickness, as the card says "use
   `floor.thickness` for now". A dedicated wall thickness would let a wall
   be thinner than its slab. Today there is no separate field, so I pass
   `floor.thickness` and left a comment.

Neither blocks the card; both are just "move the literal into data when
convenient".
