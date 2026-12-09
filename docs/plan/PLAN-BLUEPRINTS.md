# Blueprints: a 2D floor-plan tool for fast map making (plan)

R5-BP, planned 2026-12-08 from Paul's ask: "a blueprints tool for map
creation that allows for vector drawings that translate to map geometry,
allowing for very fast map creation across multiple elevations, overlay
views, projecting/copying lines and elements from one floor to the next, a
starting point prior to the 3D builder with jumping between them, and spawn
points and weapon drops placed in the 2D view."

Written by Qwen 3.8 Flash Next on the Spark (R5-BP); reviewed by the lead
(Claude Opus 5.5, 2026-12-08). Every function it names in
`src/editor/doc.ts` exists, and the limits it cites (2000 prims, 64 stair
steps, `isVoxelBreakable`) match the code. Lead's view: build it as
planned, BP-01 to BP-09 first since they are pure and independent. Paul's
answers to section 7 come before BP-12 and BP-13, the cards they shape.

**Paul answered on 2026-12-09 (end of section 7). Where this plan says
"panel", a 3.3 m storey or floors at 3.3 and 6.6 m, his answers win: the
blueprint view is its own full-screen tab, and floors are 4 m apart.**

Plan only. No code in this card. Read `AGENTS.md`, `CLAUDE.md`, PLAN.md
sections 7, 9 and 10, `design/EDITOR-V2.md`, then the editor code, before
building any card below.

Short version: the blueprint is a second view of the same level document.
The drawing tools write real `Prim` and marker entries through
`LevelDoc`, so 2D and 3D are always the same level and undo is shared.
Floors are a small editor-only list of named heights. New code is six
pure modules (each with a Vitest test) plus a canvas renderer and one
panel wired into `src/editor/main.ts`.

## 1. What a blueprint is here

There is no `blueprint` concept in this codebase yet. The level file
(`src/level/format.ts`) holds one flat list of things: `prims` (box, ramp,
wedge, cylinder, stairs), `foamers`, `pickups`, `spawnPoints`, `doors`,
`zones`, `buttons`, `lights`, `physics`, `models`, `props`, `triggers`,
plus `terrain`, the `playerStart` and the `exit`. Nothing in it knows about
floors or strokes. The 3D builder (`src/editor/main.ts`, `view.ts`) is the
only view today; the closest thing to a floor view is the section view
(`src/editor/section.ts`, `view.setSection(height)`), a single clip height
with no notion of a storey.

**Recommendation: a second view of the same level document.** The blueprint
panel draws the level from above and its tools write prims and markers
directly, through the existing `LevelDoc` commands. There is one copy of
the truth, the `Level` object, and the 3D view already redraws from it on
every `doc.onChange`.

Why this over its own data:

- Jumping between 2D and 3D is free. Both views read the same `Level`.
  Switching is a panel toggle, no convert, no resave, no drift.
- Losslessness is structural, not a property we have to test. A wall drawn
  in 2D *is* three `Prim` boxes; nudge one in 3D and the plan shows it.
  Nothing is regenerated, so nothing can be lost on a round trip.
- Undo comes free. Every write is a `LevelDoc` command, so the top bar's
  Undo/Redo and Ctrl+Z work in both views, and one Ctrl+Z takes back a
  whole room, because the room's prims are added with one `addMany`.
- The game needs nothing new. `src/level/build.ts`, `src/level/prims.ts`,
  the physics colliders, the nav bake and the validator all already read
  prims and markers. A blueprint-only format would need a compiler plus a
  second set of every one of those paths.
- Reuse is high: `snapValue`, `snapVec3`, `snapPrim`, `makePrim`,
  `newLevel`, `nextId`, `duplicate`, `setGroup`, `addMany` and `change`
  in `src/editor/doc.ts` already do most of what a drawing tool needs.

The cost of this choice, and the fix: a stroke's identity is not stored,
so re-drawing a wall you drew ten minutes ago would mean finding its boxes
one by one. Fix it with the existing `group` field (`Prim.group`, `Prop.group`
and so on, ED-13). Each drawn stroke, room or pillar takes a fresh group
from `doc.nextGroup()`. Clicking a wall in 2D selects its whole group
(`main.ts` `pickGroup` already does this in 3D), re-drawing a stroke deletes
its group and regenerates it, and nothing new enters the file format. The
group is also what the 3D outliner shows, so a "wall-14" room reads the
same in both views.

**One alternative (not recommended): a `blueprint` block in the level file
that generates prims.** Store strokes (`{ floor, points, thickness, height,
kind }`), then compile them to prims on save, keeping generated prims by a
`generatedBy` id so a rebuild replaces only its own. It is better at one
thing: re-editing a polyline's vertices later, and thin walls that must
stay exactly `thickness` everywhere. It costs a compiler, a provenance
field, a rule that prims must never be edited by hand (or the next rebuild
overwrites the edit), and a second truth that can drift from the first.
Given the 3D builder is already shipped and Paul will edit in both, that
drift is the exact failure we do not want. If we ever need it, the group
tag makes the migration mechanical: one group per stroke, one pass to
re-derive the polyline from its boxes.

In short: prims are the pixels, groups are the strokes, floors are the
layers, and the blueprint is a lens over the same document.

## 2. Floors

Floors are named heights. They are editor-only data, like `locked` and
`group`: the game ignores them, the validator checks them, and the plan
view is the only thing that needs them at draw time.

New in `src/level/format.ts` (optional, so every existing level still
loads):

```ts
export interface Floor {
  /** Unique id, editor-only ("floor-1"). */
  id: string;
  /** Display name. "[Paul]" placeholder on a new level, never invented. */
  name: string;
  /** Metres, the walkable surface of this floor. The section height to use. */
  y: number;
  /** Metres the slab is thick, downward from y. Used when the tool draws a
   *  floor slab for a new floor. */
  thickness: number;
  /** Metres a wall drawn on this floor rises. */
  wallHeight: number;
}
// Level: floors?: Floor[]
```

Defaults (`thickness` 0.3, `wallHeight` 3, the gap between storeys, the
new-level floor list) live in `data/editor.json` under a new `floors`
block, not in code. A new level gets three floors by default: `Ground` at
y 0, `[Paul]` at y 3.3, `[Paul]` at y 6.6 (names are Paul's to write, see
section 7). `thickness` and `wallHeight` are per floor so a basement or a
tower room can differ.

Rules the validator enforces: 1 to `limits.floors` (32) entries, unique
ids, `y` inside the level bounds, `thickness` 0.05 to 2, `wallHeight` 1 to
20, floors sorted by `y`, at least 1 m apart so two slabs do not z-fight.

**Active floor.** One floor is active. It is shown at full opacity, its
grid is drawn at its `y`, and every new thing lands on it: a wall's box
bottom sits at `y`, a marker's `pos[1]` is `y` (feet on the floor, which
is what `PlacedFoamer.pos`, `Pickup.pos` and `PlayerStart.pos` all mean).
The panel's floor picker is a list plus PageUp/PageDown (the same keys
`src/editor/nudge.ts` already uses to raise and lower a selection; in the
blueprint panel they change floor when nothing is selected).

**Overlays.** The floors below and above are drawn faded into the plan, in
the same pass, using the colours from `data/editor.json` `markers` plus a
lower alpha:
- below: `floorY - f.y <= floors.overlayBelowMetres` (default 4 m), alpha
  `overlayBelowAlpha` (default 0.25), drawn first so the active floor
  covers it;
- above: `f.y - floorY <= floors.overlayAboveMetres` (default 4 m), alpha
  `overlayAboveAlpha` (default 0.15), drawn as outlines only (no fills) so
  a ceiling above does not read as a floor.
Which prims belong to which floor is one pure function
(`src/editor/blueprint-floors.ts`): a prim is *on* floor f when its base
(`pos[1] - size[1]/2`, its bottom) is within `tolerance` (0.25 m) of `f.y`,
and it *overlaps* f when its box spans `f.y`. Overlap is what the overlay
draws, so a two-storey hall and a stair are visible from both floors.
Markers use their own `pos[1]` within `tolerance`.

**Project and copy.** Two verbs, both small:
- *Copy to floor*: take the selected entries and call the existing
  `doc.duplicate(kind, ids, [0, dy, 0])`, where `dy` is the target floor's
  `y` minus the active floor's `y`. `duplicate` already gives fresh ids,
  snaps to the grid, and puts the copies in a new group. Then select the
  copies. Markers work the same way, since `duplicate` is generic over
  `EntryKind`.
- *Project a floor's outline*: copy every prim overlapping the source floor
  (walls and slabs only, not props or markers) to the target floor with the
  same `dy`, in one `addMany` so one Ctrl+Z removes the whole projection.
  Optionally drop the slabs (tick box: "walls only"), which is the usual
  case for stacking a copy of the ground plan on floor 2.
A projected copy is a normal set of prims with a fresh group. It is not
tied to its source, so editing floor 1 later does not move floor 2. That is
deliberate (simplicity, and no dependency graph in the file); say so in the
Help panel, and keep the group name (`wall-14` from floor 1 becomes
`wall-41` on floor 2) so a person can see where a copy came from. Triggers
are never copied by project: a trigger names ids, and copying logic without
its intent makes ghosts. Copy triggers only from the 3D outliner, where the
existing paste path handles them.

## 3. Drawing tools, and the prims each one makes

All shapes are the existing `PrimShape` set in `src/level/format.ts`
(`box`, `ramp`, `wedge`, `cylinder`, `stairs`) with `behaviour` `solid` by
default. The tools are drawing verbs over the same data the 3D palette
places. Every generated thing gets `colour` = the palette's current
`placeColour`, a fresh id from `doc.nextId(prefix)`, and one group per
stroke. All numbers below come from `data/editor.json` `floors` and
`blueprint`, never literals in code.

**Wall polyline.** Click points, Enter or double-click to finish, Esc to
cancel. One `box` prim per segment: `size` `[len, wallHeight, thickness]`,
`pos` at the segment's mid-point with `pos[1] = floor.y + wallHeight/2`,
`rot = [0, yawDeg, 0]` (rot is degrees XYZ, so a lone `rot[1]` is a clean
yaw about Y). `len` is the segment length. Consecutive segments share a
group.
*Corner joins*: no mitre geometry (there is no parallelogram prim shape).
Each box is extended by `thickness / 2` at both ends, so at a corner the
two boxes overlap into a solid right angle with no gap and no hole. The
overlap is inside the wall, so it is invisible in 3D and costs nothing in
colliders. For a join steeper than `blueprint.mitreBelowDeg` (default 30
degrees) the extension would stick out past the corner badly, so the tool
inserts a short filler box instead of extending (pure function, tested).
*Breakable walls*: a tick box on the tool sets `behaviour: "breakable"`
with `hitPoints` from data. Note the constraint from
`src/level/validate.ts` `isVoxelBreakable`: only an upright box at a 90
degree turn becomes voxel foam. A wall at 30 degrees is not voxel foam, so
the panel warns in the status line rather than silently changing the look.

**Room rectangle.** Drag a box. Makes one group: a floor slab (`box`,
`size` `[w, floor.thickness, d]`, `pos[1] = floor.y - thickness/2`, so its
top face is exactly the floor) plus four wall boxes from the wall builder
(minus any opening), and, with a tick box, a ceiling slab at
`floor.y + wallHeight`. Snapped to the grid, so rooms butt up exactly.

**Room polygon.** Click points, Enter to close. Walls come from the same
polyline builder as a rectangle, so the two share code. The slab has to be
boxes, because `box` is the only flat shape a prim can be. Use a scanline:
walk the polygon in `blueprint.slabRow` (default 0.5 m) bands along z, and
merge each run of interior into one long `box`. A 10 x 10 m room is about
20 boxes, not 400, and a concave room gets a few more per notch. Cap it at
`blueprint.maxSlabBoxes` (default 200) and report a problem above that,
rather than quietly eating the level's 2000 prim budget. Overlaps at
notches are harmless: solid prims merge into one mesh and one collider set.

**Openings (doors and windows).** No CSG, no boolean. An opening is a gap
in a wall run plus a box over it. The wall polyline is split at each
opening's station along the run: a door of width `w` at station `s`
removes `[s - w/2, s + w/2]` from the run and adds a `box` lintel from
`doorHeight` (default 2.1) to `wallHeight` over the gap; a window adds a
sill box from the floor to `sillHeight` (default 0.9) and a head box from
`sillHeight + windowHeight` (default 1.4 above the sill) to the top. The
gap itself is where a `LevelDoor` goes: the tool can place one for a door
opening (same centre, `size` `[w, wallHeight, thickness]`, `lock` "none"),
so the plan's doors are the real doors the game opens, not geometry.

**Stairs and ramps between two floors.** Stairs: one `stairs` prim,
`size` `[width, riseTotal, run]` with `steps`, `rot[1]` the direction, its
bottom at the source floor and its top at the target floor's `y`.
`steps` comes from `ceil(riseTotal / stepHeight)` (data, default 0.2 m)
and is capped by `limits.stairsMaxSteps` (64). Stairs rise along local +z,
so yaw picks the direction; the tool snaps yaw to the angle snap.
Ramp: one `ramp` prim (a right wedge whose top rises to `size.y` along
+z, walkable), same placement rule. Both are placed at the active floor
and stretch to the floor named in the tool's "to floor" picker.

**Pillars.** Click. A `cylinder` prim (upright; `size[0]` and `size[2]`
are the diameters) of `floor.wallHeight` tall, or a square `box` column
when the tick box "square" is on. One prim, one group of its own.

**Grid, snapping, angles.** Grid: the editor's `GRID` (0.5 m) and
`snapValue`/`snapVec3`; `G` toggles snap as it does in 3D. Angle snap: the
existing rotate-snap choices (0, 1, 5, 15, 45, 90 degrees from the top
bar's `#rotateSnap`), applied to each new segment's yaw, so plans are
orthogonal by default and a 45 degree bay is one key away. Lengths of a
dragged rectangle snap to the grid on both axes. Shift = do not snap,
Alt = copy what is selected while dragging (matches the 3D builder's
modifier habits; list both in Help).

## 4. Markers in 2D

Same data, same ids, same `LevelDoc` calls the 3D builder uses. Nothing new
enters the level file. The 2D panel places, moves and deletes:

| Tool | Level data | Written through |
|---|---|---|
| Player start | `Level.playerStart` (`pos`, `yaw`) | `doc.setStart` |
| Exit | `Level.exit` (a `Box`) | `doc.setExit` |
| Spawn point | `Level.spawnPoints` (`Rift`: `pos`, `facing`) | `doc.add("spawnPoints", ...)` |
| Foamer | `Level.foamers` (`PlacedFoamer`: `foamer`, `pos`, `yaw`, `wake`) | `doc.add("foamers", ...)` |
| Weapon drop | `Level.pickups` with `type: "blaster"` + `blaster` id | `doc.add("pickups", ...)` |
| Ammo and health | `pickups` `type: "darts-standard"`, `"shells-b03"`, `"health"`, `"armor"` ... | `doc.add("pickups", ...)` |
| Zone | `Level.zones` (`Zone`: `pos`, `size`) | `doc.add("zones", ...)` |

Pickup types and blaster ids come from `src/level/format.ts` `PickupType`,
`data/blasters.json` and `data/props.json` via `src/editor/parts.ts`
(`BLASTERS`, `MELEE`, `pickupColour`), so the 2D picker cannot drift from
the 3D one. The rig list for Foamers is `data/foamer-rigs.json`, the same
`RIGS` the palette uses.

Drawing: a glyph per kind in one pure module (`blueprint-markers.ts`:
kind, colour, size, a label), drawing on the plan's world transform.
Colours and sizes are `MARKERS` from `data/editor.json` (the same table
`src/editor/markers.ts` reads), so a spawn ring, a start arrow and a
pickup box look the same in both views. The start's and a Foamer's `yaw`
is the glyph's rotation; `facing` on a spawn point is drawn as a short
tick. A marker on a non-active floor is drawn faded by the overlay rule in
section 2, which is how a person sees that a spawn is under the floor they
are editing. Selecting a marker selects it in the document, so the same
inspector edits it in either view.

Out of scope for the 2D view at first: triggers, stations, presses, lights,
model imports, terrain sculpting, the Paint tool. Those stay in 3D. The
panel still *shows* zones and doors, because they are boxes you want to see
in plan.

## 5. Rendering and input

**Recommendation: canvas 2D**, one `<canvas>` in the panel, not SVG.
Reasons: `limits.prims` is 2000, and 2000 rotated rects plus overlays is a
few thousand canvas ops per frame with no DOM nodes; SVG would put a node
per prim and re-diff them on every `doc.onChange`. The codebase already
draws into canvases for labels (`markers.ts` `labelSprite`) and asset
pictures (`view.picture`), so no new dependency and nothing fetched (a
hard rule in `CLAUDE.md`). The hit test is our own small pure module, which
is also what makes it testable headless. SVG's win (free hit testing, CSS
theming) is not worth a per-node cost at this scale, and canvas gives the
grid, the faded overlays and the in-progress rubber band in one pass.

Layout: a panel over the 3D view (it can be docked left or full screen),
with its own toolbar of tools, the floor picker, and the status line reused
from the top bar. `editor.html` gains the panel skeleton; `main.ts` gains
the mount and the tool wiring; `editor.css` gains the panel's rules.

Input:
- Wheel zooms about the cursor; Space+drag or middle-drag pans; `0` resets
  to fit the level bounds (`view.frame` has the same idea in 3D).
- Click picks, Shift-click adds, drag on empty ground rubber-band selects
  (everything whose centre is inside the rect, on the active floor).
- Drag on a selected thing moves it in x/z; the arrow keys nudge it by
  `GRID` (reuse `src/editor/nudge.ts`), PageUp/PageDown change floor when
  nothing is selected and raise or lower the selection when something is,
  matching 3D.
- Delete removes the selection (whole groups, as in 3D). Ctrl+C/Ctrl+V use
  `src/editor/clipboard.ts` unchanged, so a copy made in 3D pastes in 2D.
- Keys: `W` wall, `R` room, `P` polygon, `O` opening, `S` stairs, `D` door,
  `B` pillar, `Esc` cancels a tool. Every tool is a button too, so nothing
  depends on hover or on a keyboard being present.
- Phone and tablet: the panel is usable down to a phone width (stacked
  toolbar, big hit targets, `blueprint.hitRadiusPx` in px not metres).
  One-finger pan, pinch zoom, tap to place, long-press for the type picker.
  Pointer Events only, no mouse-only handlers. It is a viewer plus quick
  placement on a phone, not the main authoring surface.
- Undo and redo are the top bar's buttons and Ctrl+Z / Shift+Ctrl+Z,
  because every write is a `LevelDoc` command (section 1). The blueprint
  view holds no state that needs its own undo.

## 6. Cards

Eighteen cards, 30 to 90 minutes each. Each owns whole files of its own;
only BP-12, BP-13 and BP-15 add short hook lines to the shared files
(`src/editor/main.ts`, `editor.html`, `src/editor/editor.css`,
`src/editor/help.ts`), and the lead merges those, the way
`design/EDITOR-V2.md` does. Every pure module gets a Vitest test under
`tests/editor/`; the renderer test drives a recording stub context, so
nothing needs a browser. `.swarm/preflight.sh` must be green on every card.

| Card | What it builds | Owns | Needs |
|---|---|---|---|
| BP-01 | `Floor` type, `Level.floors`, validator rules and caps, the `floors` and `blueprint` blocks in `data/editor.json` | `src/level/format.ts`, `src/level/validate.ts`, `data/editor.json`, `tests/level/floors.test.ts` | no |
| BP-02 | Wall polyline geometry: points to wall `box` prims, corner joins with the half-thickness extension and the steep-corner filler | `src/editor/blueprint-geometry.ts`, `tests/editor/blueprint-geometry.test.ts` | BP-01 |
| BP-03 | Slab geometry: rectangle and polygon scanline slabs, the max-boxes cap | `src/editor/blueprint-slab.ts`, `tests/editor/blueprint-slab.test.ts` | BP-01 |
| BP-04 | Openings: split a run at a door or window, lintel, sill and head boxes, the matching `LevelDoor` | `src/editor/blueprint-openings.ts`, `tests/editor/blueprint-openings.test.ts` | BP-02 |
| BP-05 | Stairs and ramps between two floors: run, rise, `steps` from the data step height, yaw snap, the `stairsMaxSteps` cap | `src/editor/blueprint-stairs.ts`, `tests/editor/blueprint-stairs.test.ts` | BP-01 |
| BP-06 | Floors model: active floor, which prims are on a floor and which overlap it, the overlay sets below and above | `src/editor/blueprint-floors.ts`, `tests/editor/blueprint-floors.test.ts` | BP-01 |
| BP-07 | Plan camera: world to screen and back, zoom about the cursor, pan, fit-to-bounds | `src/editor/blueprint-camera.ts`, `tests/editor/blueprint-camera.test.ts` | no |
| BP-08 | Hit testing: point in a rotated box, nearest wall segment and endpoint, rubber-band select | `src/editor/blueprint-pick.ts`, `tests/editor/blueprint-pick.test.ts` | BP-07 |
| BP-09 | Marker glyphs: kind to shape, colour, size and label, from `MARKERS` | `src/editor/blueprint-markers.ts`, `tests/editor/blueprint-markers.test.ts` | BP-01 |
| BP-10 | The canvas renderer: grid, active floor, faded overlays, in-progress rubber band and ghost, marker glyphs | `src/editor/blueprint-render.ts`, `tests/editor/blueprint-render.test.ts` | BP-06, BP-07, BP-09 |
| BP-11 | Project and copy: selected entries to another floor, a whole floor's outline, walls only option, one undo step | `src/editor/blueprint-project.ts`, `tests/editor/blueprint-project.test.ts` | BP-06 |
| BP-12 | The panel: mount, toolbar, floor picker, `doc.onChange` redraw, shared hooks | `editor.html`, `src/editor/editor.css`, hook lines in `src/editor/main.ts`, `tests/editor/blueprint-panel.test.ts` | BP-07, BP-08, BP-10, BP-11 |
| BP-13 | The tools: wall, room, polygon, opening, stairs, pillar, door. Groups per stroke, one undo step per room, grid and angle snap, the writes through `LevelDoc` | `src/editor/blueprint-tools.ts`, `tests/editor/blueprint-tools.test.ts`, hook lines in `src/editor/main.ts` | BP-02 to BP-05, BP-12 |
| BP-14 | Markers in 2D: place, drag, delete the start, the exit, spawn points, Foamers, pickups, zones | `src/editor/blueprint-marker-edit.ts`, `tests/editor/blueprint-marker-edit.test.ts` | BP-09, BP-12 |
| BP-15 | Jump between views: the toggle, remembers the 3D camera, sets the section height to the active floor on the way into 3D, Help text | `src/editor/blueprint-jump.ts`, `src/editor/help.ts`, hook lines in `src/editor/main.ts`, `tests/editor/blueprint-jump.test.ts` | BP-12, BP-13 |
| BP-16 | Sliding doors in the game: a `LevelDoor` with `open: "slide"` moves along its width into the wall over a time in `data/`, its collider moving with it; the blueprint door tool places one | `src/level/build.ts` door code, `src/level/format.ts`, `src/level/validate.ts`, a test | BP-04 |
| BP-17 | Guess floors for a level with none: cluster the prims' base heights, skip a height under `minGap` above the one below, offer the list on Open | `src/editor/blueprint-detect.ts`, `tests/editor/blueprint-detect.test.ts` | BP-06 |
| BP-18 | Stairwells: stairs drawn under a ceiling or the next floor's slab climb into it. Cut a hole the size of the flight out of the slab boxes above it (split each box it overlaps into the parts outside the hole), as one undo step with the stairs | `src/editor/blueprint-stairwell.ts`, its test, a line in `src/editor/blueprint-draw.ts` | BP-13 |

Merge order: BP-01, then BP-02 to BP-09 in any order (they are independent
of each other apart from BP-04 needing BP-02 and BP-08 needing BP-07), then
BP-10, BP-11, BP-12, BP-13, BP-14, BP-15.

The tests that matter most, and what each pins:
- polyline to boxes: a 3-point run gives 2 boxes of the right length,
  centre and yaw, and `pos[1]` sits at `floor.y + wallHeight / 2`;
- corner joins: two segments at 90 degrees leave no gap (the boxes
  overlap by `thickness / 2`) and a 20 degree join takes the filler;
- openings: a run of 10 m with a door at 4 m gives the two side segments,
  the lintel above the gap and the door box, and no wall box spans the gap;
- stairs: 3.3 m of rise at the data step height gives the right `steps`,
  inside `stairsMaxSteps`, and its top face is the target floor's `y`;
- slabs: a concave polygon stays under `maxSlabBoxes` and covers its
  corners;
- floors: a two-storey prim appears on both floors, a marker on the floor
  below is in the below-overlay set only;
- camera: a screen point round-trips to the world point it came from at
  two zoom levels;
- project: copying the active floor's walls up gives fresh ids, a new
  group, `pos[1]` moved by `dy`, and one undo step takes them all back.

A person should then look at: a drawn room in 2D, the same room in 3D with
the section view at the floor height; the joins at a corner; a door gap you
can walk through in Play; a stair that reaches the floor above; a projected
floor 2 that lines up with floor 1; a spawn point and a blaster drop placed
in 2D that show up in Play; and Ctrl+Z through a whole room.

## 7. Risks, and questions for Paul

Risks:

- **Prim budget.** `limits.prims` is 2000. A wall every 0.5 m of a big
  house, plus scanline slabs, gets there fast. Mitigate: merge collinear
  runs, cap slabs (`maxSlabBoxes`), and show the prim count live in the
  blueprint status line, not only in the top bar.
- **Non-90 degree walls and foam.** `isVoxelBreakable`
  (`src/level/validate.ts`) only accepts upright boxes at 90 degree turns.
  A wall drawn at 30 degrees can never be voxel foam, so a breakable wall
  at that angle breaks by hit points and looks different. Warn, do not
  silently change it.
- **One truth, two editors.** With prims editable from both views, an
  awkward 3D nudge can leave a wall off the plan grid. That is a feature
  (nothing is regenerated), but it means "re-snap this room to the grid"
  is worth having later.
- **Overlays are a lie at the edges.** Faded drawing of the floors above
  and below can read as "there is a wall here on this floor". Mitigate:
  outlines only for the floor above, and a legend line in the panel.
- **Floors do not clip.** The 2D overlay uses each prim's box, so a prim
  between floors (a stair, a hanging sign) shows on two floors. That is
  intended, but it can confuse; the panel says which floor each thing
  belongs to when it is selected.
- **Canvas 2D cost at 2000 prims.** Draw the overlay sets only (not the
  whole level) and re-draw on change rather than every frame. If it
  measures slow, cache the active floor to an offscreen canvas.
- **Duplicate sprawl.** Projecting a whole floor copies a lot of prims. A
  person can project twice by accident. Mitigate: the copies come in
  selected, so Delete undoes the mistake, and one Ctrl+Z takes the whole
  projection back.

Questions for Paul:

1. Floor names, and the default storey height. The plan puts three floors
   at 0, 3.3 and 6.6 m with `[Paul]` names. Your call on names and whether
   3.3 m reads right for a foam house.
2. Polygon room floors: scanline boxes are fine but not a real slab. Is
   "the floor of a polygon room is a handful of overlapping boxes"
   acceptable, or do you want polygon rooms limited to rectangles until a
   slab shape exists in the prim set?
3. Should the blueprint view *replace* the 3D view full screen (a tab per
   view), or sit beside it as a panel? The plan assumes a panel you can
   also make full screen.
4. Do you want a ceiling by default when you draw a room? It makes 3D read
   as a real building, and makes the section view much more useful, at the
   cost of a dark level if the lighting is not set.
5. Should openings be `LevelDoor` entries (they open on a trigger or a
   key, they are not geometry) or solid low boxes you shoot through? The
   plan places a real door for a door opening and plain geometry for a
   window.
6. Stairs or ramps by default between floors? Stairs read better in plan
   and cost one prim; ramps are smoother to walk and easier for the camera.
7. Auto-detect floors from an existing level (cluster the prims' base
   heights) for the Act 1 levels that have no `floors` yet? It is about
   half a card, and it decides whether Open on an old level starts with an
   empty floor list.

### Paul's answers (2026-12-09), and what they change

1. **Storey height.** 4 m between floors is the default, 3.3 m the least
   (`floors.gap` 4, `floors.minGap` 3.3, done). A wall is 3.7 m so it meets
   the 0.3 m slab above. Names stay `[Paul]` until he writes them.
2. **Room shapes.** Rooms may be any shape. Keeping the prim count low is
   the point of the tool, so BP-13's polygon room must merge slab rows and
   collinear wall runs, and the status line shows the prim count.
3. **Layout.** The blueprint view is its own tab, full screen, not a panel
   beside the 3D view. BP-12 builds a tab; BP-15 is the switch between
   tabs (keeping the 3D camera as before).
4. **Ceilings.** On by default for a room, with a toggle on the toolbar.
   The wall tool never adds a floor or a ceiling, so it can draw walls in
   the open: trenches, yards, a maze.
5. **Openings and doors.** Two things to place in a wall: an *opening* (a
   gap with a lintel, no door), in sizes from a list in
   `data/editor.json`, and a *door* that slides open. Today a `LevelDoor`
   vanishes when it opens, so the sliding door is game work: new card
   BP-16.
6. **Between floors.** Stairs by default. Paul found stairs needed a jump:
   the player steps up fine, but the sample levels' steps were 0.38 to
   0.42 m tall and the Map Builder's new stairs 0.5 m. Measured: steps up
   to 0.25 m climb from any angle (`player.stairsMaxRise`), 0.3 m fails at
   an angle, 0.36 m fails head on. Fixed: the levels have more steps, new
   stairs have 8, and the checker warns about taller steps. The blueprint
   step is 0.2 m, so blueprint stairs are walkable.
7. **Old levels.** Work out the floors when a level without them opens.
   Only a few levels need it. Watch: Tiers has terraces 3 m apart, under
   the 3.3 m least gap, so the guess must skip a height too close to the
   one below rather than make a level that fails the check. New card BP-17.

Built 2026-12-09: BP-12 is `src/editor/blueprint-tab.ts` (the tab, its
input, floors, copy) and BP-13 is `src/editor/blueprint-tools.ts` (the pure
builders, Qwen on the Spark) plus `src/editor/blueprint-draw.ts` (the
tools that collect the clicks). Keys in the tab: V select, W wall, R room,
P room of any shape, O opening (or window), D door, S stairs (or ramp),
C pillar (B is the tab itself, so the pillar moved to C), 0 fits the view,
PageUp and PageDown change floor.
BP-18 built the same day: `src/editor/blueprint-stairwell.ts`. Stairs or a
ramp placed with "cut stairwell" ticked (the default) split every flat box
(up to `stairwellMaxSlab` thick) whose base is above the floor they stand
on and below the floor they reach, round the flight's footprint. A ceiling
and the upper floor's slab are both cut; the floor underfoot, walls and a
roof further up are not. Stairs turned against a slab get a slightly
larger, square-to-the-slab hole.
BP-14 and BP-15 built the same day. BP-14 is `src/editor/blueprint-marker-edit.ts`:
the Marker tool (M) places the start, the exit, a spawn point, a Foamer, a
pickup or a zone on the active floor; a drag faces the start or a Foamer.
BP-15 is `src/editor/blueprint-jump.ts`: back in 3D the section view cuts
`blueprint.sectionAbove` (2 m) over the plan's floor, turned on above the
lowest floor; with the section on, the plan opens on the floor it cuts.
Help has a Blueprint section.
BP-16 built the same day: `src/level/door-slide.ts` and the door code in
`src/level/build.ts`. A door with `open: "slide"` moves its width along its
own +x into the wall over `doors.slideSeconds`, collider and all. With no
lock it opens for the player or a Foamer within `doors.autoReach` and shuts
behind them. The door tool places sliding doors, `blueprint.doorThickness`
thick.
BP-17 built the same day: `src/editor/blueprint-detect.ts`. A level with
no floors works on a guess (Tiers 0 and 6 m, Yard 0 and 4 m, Ring 0 m) and
the tab's Keep these floors button writes it in.
