# Props: models for the map builder

Every model here is built by code in Blender and exported as a textured GLB
the map builder offers in its Library.

- `catalog.json`: one row per model (id, label, group, size class, target
  size in metres, default collider and behaviour, the brief, status).
- `kit.py`: the shared helpers. Parts, procedural materials, then bake to
  textures, export, and preview renders.
- `<id>/build.py`: one model. Writes `public/models/props/<id>.glb`,
  `public/models/props/thumbs/<id>.png` and `<id>/preview.png`.
- `<id>/REVIEW.md`: review notes for the next revision, when there are any.
- `crate-small/build.py` is the worked example.

Rebuild one or more headless (from the repo root):

```
"$HOME/Library/Application Support/Steam/steamapps/common/Blender/Blender.app/Contents/MacOS/Blender" -b --python art/props/kit.py -- crate-small wall-4m
```

## For the model builder (read all of this)

You build one model at a time with the Blender MCP tools. You cannot see
pictures, so check your layout as numbers with `kit.dry`, and think about
the shape in 3D before you write it.

### Steps

1. Read the brief for your id in `catalog.json` and `crate-small/build.py`.
   If `<id>/REVIEW.md` exists, it lists what to change: do all of it.
2. Write `art/props/<id>/build.py` with one function `build(k)`. Plan the
   parts on paper first: list them with their centre and size in metres.
3. Check it without baking (fast, about a second), with
   `execute_blender_code`:

   ```python
   import sys; sys.path.insert(0, "/Users/paul/Documents/GitHub/dart/art/props")
   import importlib, kit; importlib.reload(kit); print(kit.dry("<id>"))
   ```

   It prints every part's box (lo and hi corners). Check: parts touch or
   overlap where they should join (nothing floats), nothing pokes through
   where it should not, the bottom is at z 0, the total size matches the
   catalogue, the front details are on the +Y side, and the triangles are
   under budget. Fix and run again until it is right.
4. Build it for real (bakes and exports, 20 to 90 seconds):
   `print(kit.run("<id>"))`. It prints stats with a `warnings` list. Fix
   every warning and run again. One exception: if REVIEW.md asked for a
   change that makes the size differ from the catalogue, that size
   warning is expected; say so in your report and stop there. Do not
   look through other models' files.
5. Finish with a short report: the parts you made, the final size and
   triangle count, and anything in the brief you could not do.

### Axes and size

- Metres. Z is up. **The front faces +Y.** X is width, Y is depth.
- Build standing on z 0. `finish` moves the origin to the bottom centre.
- The player is 1.75 m tall with eyes at 1.6 m; doors need 3 m by 3.5 m;
  cover is 1.2 m; one step is at most 0.4 m.
- Modular pieces (walls, floors) must be exactly their catalogue size so
  they line up on the 0.5 m grid.

### The look

A bright toy-box world: chunky, rounded, readable shapes like big toys and
toy-factory equipment. Bevel most box edges (`bevel=0.02` to `0.06`).
Use the kit's palette constants (`k.ORANGE`, `k.PURPLE_D`, `k.TEAL`,
`k.STEEL`, `k.CONCRETE`, ...). Two to four materials a model is typical.
Big flat areas need a pattern material (panel, tiles, concrete, brick,
wood) or a trim band, or they read as blank.

Detail sells it. A model of four plain parts reads as a placeholder. Aim
for about 8 to 15 parts on a small model and 15 to 40 on a medium or large
one: trims and bands, bolts and rivets, panels and frames, rims, feet,
handles, hinges, vents, caps, a second material on the edges. Give every
side some interest, the back too (the player walks round). Proportions
should be chunky: thin poles and thin rails look like wire in the game,
so nothing structural thinner than about 0.06 m.

In build.py, comments and your report: no em dash or en dash characters
(use a comma, a colon or a full stop). The repo's check fails on them.

Never: text, letters, numbers, logos, brand shapes, real products, blood,
skulls, weapons, anything scary. Pink, dart blue `#2ec4ff` and dart yellow
`#ffd23f` mean gameplay things: do not use them.

### Helpers (k is the kit)

All take `at=(x, y, z)` for the centre, `rot=(rx, ry, rz)` in degrees and
`mat=`, and return the Blender object.

| Helper | What |
|---|---|
| `k.box(name, (sx, sy, sz), at, rot, mat, bevel=0)` | Box of full size, centred on at |
| `k.cyl(name, r, h, at, rot, mat, r2=None, verts=24, bevel=0)` | Cylinder along Z; r2 makes a cone or frustum |
| `k.sphere(name, r, at, rot, mat, scale=(1,1,1), segments=16, lunes=None)` | Ball; scale squashes it; `lunes=[m1, m2, ...]` colours it in segments round Z like a beach ball |
| `k.torus(name, R, r, at, rot, mat)` | Ring in the XY plane |
| `k.lathe(name, [(radius, z), ...], at, rot, mat, verts=24)` | Spin a profile round Z (barrels, posts, lamps). Begin and end at radius 0 to close it |
| `k.prism(name, [(x, z), ...], depth, at, rot, mat, bevel=0)` | Extrude a 2D outline (seen from the front) along Y |
| `k.wedge(name, (sx, sy, sz), at, rot, mat)` | Ramp: 0 high at -Y, full height at +Y |
| `k.tube(name, r_out, r_in, h, at, rot, mat)` | Hollow pipe along Z |
| `k.pipe(name, [(x,y,z), ...], r, mat)` | Pipe through points, a ball at each bend |
| `k.rock(name, (sx, sy, sz), at, rot, mat, seed=1, rough=0.35)` | Lumpy rock |
| `k.dup(obj, name, at, rot, scale)` | Copy a part |
| `k.cut(target, cutter)` | Boolean: cut cutter out of target (windows, doors). Make the cutter a little deeper than the wall |

Rotations: a cylinder lies along X with `rot=(0, 90, 0)`, along Y with
`rot=(90, 0, 0)`.

`k.mat(name, colour, kind, colour2=None, rough=None, metal=None, scale=1.0,
bump=1.0, axis="X", wear=0.0, glow=0.0)` makes a material. Kinds:

| kind | Use | colour2 |
|---|---|---|
| plastic | toy plastic (default) | |
| foam | soft foam | |
| metal | bare steel, brushed along axis | |
| painted | painted metal | |
| rubber | tyres, belts, seals | |
| concrete | concrete, speckled | darker patches |
| wood | wood grain along axis | grain colour |
| stripes | diagonal hazard stripes | second stripe (default ink) |
| tiles | 0.5 m tiles with grout (scale changes size) | grout |
| panel | 1 m panels with seams | seam colour |
| brick | bricks with mortar | mortar |
| rock, grass, dirt, sand | ground | second shade |
| glow | lamps, screens (emissive) | |
| fabric | sandbags, awnings | |

`wear` (0 to 1) lightens worn edges. `glow` (1 to 5) makes any material
emissive. Patterns are in metres in the model's own space, so a 0.5 m tile
is 0.5 m on every model.

### Budgets (`class` in the catalogue)

| class | triangles | texture | GLB |
|---|---|---|---|
| small | 2000 | 512 | 350 KB |
| medium | 6000 | 1024 | 700 KB |
| large | 14000 | 1024 | 1 MB |

Keep cylinders at 12 to 16 verts when small, 24 when big. Bevel
segments 1 or 2. Do not make hidden parts.

### Families: match the approved reference

Models in one group must look like one set. Before you start, read the
reference model's build.py for your group and reuse its materials,
colours, trims and proportions.

| Group | Reference | Its style |
|---|---|---|
| Walls and structure | `wall-4m` | concrete panel body, steel pilasters, orange cap, teal band over a dark skirting |
| Rocks and nature | `rock-medium` | merged lumps, rock kind with darker patches, moss caps |
| Street | `lamp-post` | teal painted metal, concrete feet, orange accents |
| Crates and storage | `crate-small` | thick bevelled frame, recessed panels |

Doorways and openings stay clear down to the floor: no skirting, sill or
strip across the floor of a doorway.
