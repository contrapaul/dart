# B09 railgun model notes

Built from `design/blasters/B09.md` by `art/blasters/B09/build.py`, a
standalone Blender script. It writes `public/models/blasters/B09.glb` and
the five renders in `renders/`.

Run from the repository root:

    /opt/homebrew/bin/blender --background --python art/blasters/B09/build.py

## Look

The blaster is deliberately longer and slimmer than B07: 78.0 cm long,
9.6 cm wide and 23.4 cm tall.

- A chunky warm white receiver with a charcoal top spine, a cyan rear
  sight and a charcoal side panel.
- Two charcoal rails, stacked one above the other, running forward with a
  clear 5.2 cm open gap between them. The dart leaves from the middle of
  that gap.
- Four bright cyan coil clamps around both rails, 3.4 cm thick, shrinking
  toward the muzzle (outer width 9.6 cm down to 7.2 cm).
- A sliding pump that rides the lower rail: charcoal sleeve and hanging
  foregrip with two cyan ribs.
- A small charcoal box magazine with a side slot showing three separate
  yellow foam rounds, on a cyan base plate.
- A soft, thick orange foam bumper at the muzzle, rounded and bevelled,
  with the bore through the middle.
- A smooth charcoal pistol grip, charcoal trigger guard and an orange
  trigger on a top pivot.

Colours are flat toy plastic: warm white `#f3ead8`, charcoal `#2b2d33`,
cyan `#2ec4ff`, orange `#ff7a1a`, yellow `#ffd23f`. Five materials, no
textures, no text, no logos, no pink.

## Nodes

All origins follow the `.glb` contract in PLAN 5.2.

| node | parent | origin (m) | note |
| --- | --- | --- | --- |
| `body` | none | 0, 0, 0 | origin at the trigger-hand grip |
| `pump` | body | 0, 0.40075, 0.0195 | at its rest bounds centre; slides back along Y |
| `trigger` | body | 0, 0.022, 0.030 | top pivot; positive local X pulls it toward the grip |
| `mag` | body | 0, 0.095, -0.020 | at its rest bounds centre; drops straight down, path clear |
| `muzzle_1` | body | 0, 0.705, 0.085 | empty in the middle of the rail gap |

No `drum`, no `bolt`, no mods.

## Check

`art/blasters/check_glb.py` passes:

    SIZE_METRES: X width=0.0960, Y length=0.7800, Z height=0.2340
    GLB_SIZE_BYTES: 303116
    TRIANGLES: 6316
    MATERIALS: 5 Bright cyan coils, Charcoal rails, Foam yellow rounds,
               Orange bumper, Warm white body
    SUMMARY: PASS

Every line was PASS: size budget, triangle budget, material budget,
textures (none), no text nodes, named body, origin at the grip, true
metres, +Y up in glTF, one forward muzzle, every modifier applied, pump
and magazine origins at their rest centres, trigger origin at the top
pivot, and the trigger moving toward the grip at +15 degrees.

Two builds from scratch produced the same bytes, SHA-256
`5faf3ae1752ea7e07df618b1ac743e7b696b36c77db72f0bc7f0d10f1ce83a3a`.

## Renders and what changed

The renders were looked at and the model changed three times.

1. Rough blaster: passed the check but the pump had a long rod that read
   as a third rail, a rail end cap poked through the receiver top, and
   the first person view hid the rails behind the receiver and coils.
2. Removed the rod (the pump sleeve now wraps the lower rail), removed
   the receiver end caps and added the top spine, cyan rear sight and
   rounder coil bevels.
3. Reframed the first person camera so the two rails and the open gap
   read through the coil rings; then made the magazine taller so the
   three rounds sit separately instead of overlapping into one blob.

## Still to improve

- From a pure side view the coil clamps are edge-on, so they read as
  solid cyan pillars; the ring shape only shows in the three-quarter and
  first person views. A shallow groove or a two part clamp would help.
- The receiver side panel is a plain charcoal rectangle. It could carry
  a small moulded shape or a second colour without adding a decal.
- The trigger is small and partly hidden by the guard from the side.
- The first person render is a concept framing, not the game's actual
  viewmodel camera; the motion and placement in game are the lead's.
- The grip has no rib texture. It is smooth charcoal because the toy
  look did not need one and no texture keeps the file small.
- The model has not been seen in the game or a browser, and is not wired
  into `data/blasters.json`; the lead does that.
