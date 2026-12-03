# Plan: round 4, GPU1, the world (items 13, 14 and 15)

Status: plan only. No code is built from this yet. Builders and planners
read this before picking up a card. The other work of round 4 is not in
this file: items 1 to 9 are the lead's, items 10 to 12 are the other GPU
planner's.

The three items, in Paul's words (WISHLIST-R4.md):

- Item 13 (GPU1, this file): impact effects for ordinary terrain hits. A
  few cubes, scattering and fading, in the terrain's colour. A hit on a
  hazard throws cubes of its liquid.
- Item 14 (GPU1, this file): illumination on shapes. A shape that glows,
  and lights its surroundings if that is not too costly.
- Item 15 (GPU1, this file): a section view in the Map Builder that hides
  everything above a height, for interiors, tunnels and levels with
  height.

Rules held throughout: nothing is fetched from another host; tuning
numbers live in `data/`; no `Math.random` in game or editor logic; no
`[Paul]` names invented; foam only, ages 10 and up.

## Item 13: impact cubes for hits that are not carved

### What it means in this codebase

A dart hit on a voxel volume carves a crater and throws foam chunks. The
chain is `src/weapons/darts.ts` (`DartHit`, `onDartHit`), then
`src/weapons/impacts.ts` (`DartImpacts.handleHit`, which carves every
voxel target and throws the chunks). The chunks come from
`src/voxel/debris.ts` (`DebrisSystem.spawn`, `sprayCube`, `add`), one
InstancedMesh over a ring that reads `data/destruction.json`
(`debris.max`, `hardMax`, `life`, `lifetime`).

A dart hit on anything else does nothing today:

- The terrain (ED-34, `src/level/terrain.ts`): a heightfield, its
  colours blended per vertex by `blendColour` (from the paint weights and
  the layer colours of `data/terrain.json`, plus the level's palette),
  used by `terrainGeometry`. There is no "colour at a point" helper.
- Solid prims (`src/level/prims.ts`): one mesh per colour group, material
  colour = `prim.colour` (`materialFor`), or the same colour tinted by a
  surface texture (`surfaceMaterial`, `src/render/surfaces.ts`).
- Shell boxes (`src/level/build.ts`, `addShell`): mesh plus a fixed
  collider, neither of which is returned to the page.
- Breakables (`src/level/breakables.ts`): they have their own foam burst
  and hit-point damage. Out of scope on purpose.
- Hazards (`src/level/hazards.ts`): see-through, collisionless meshes,
  drawn by `Hazards` with a pulsing emissive material. No dart ever
  lands on one. Their liquid colour lives in `data/hazards.json`
  (`looks.<key>.color`; toxic, lava, molten-metal and goo).

### Recommended design

A few small cubes, in the colour of the surface hit, thrown into the air
and faded. The existing carve path is untouched; it just grows one sibling.

1. `src/voxel/debris.ts` gains a raw-colour path:
   `sprayImpact(at, normal, colour, count, size, speedShare)` reusing the
   same ring, cap and fade time, with the colour as a `THREE.Color` in
   linear space. The existing material-id path stays (barrels and the
   foamers use it).
2. `src/level/terrain.ts` gains `colorAt(t, x, z): THREE.Color | null`:
   find the cell (same maths as `heightAt`), blend the layer colours the
   same way the geometry does (`blendColour` per corner vertex, "out" into
   a scratch buffer), then interpolate those four vertex colours across
   the triangle the way `heightAt` picks the triangle, in linear space.
   Returns null off the terrain.
3. `src/level/build.ts` returns the plain (non-voxel) impact targets on
   `BuiltLevel`: the terrain collider, every shell collider, every solid
   prim collider, each with its colour function. Hidden prims are left
   out (their colliders exist but are not part of the level).
4. `src/weapons/impacts.ts`: when the hit is not a voxel target, asks the
   plain list for a match by `owns(collider)`; on a match, throws cubes
   at the hit point in the target's colour. Voxel behaviour wins, and a
   hit with no match stays silent (Foamer parts are not in the list).
5. Hazards (see the alternative below): `Hazards` gains
   `crossed(from, to): THREE.Color | null`, sampling the segment
   `from -> to` at `impact.samples` steps and calling `primContains`
   (the hazard stores its `inverse` matrix) against every shown hazard.
   The first hit wins; cubes are thrown at the first sample inside the
   hazard, in the hazard look's colour (`looks.<key>.color`). The dart
   keeps flying through, as today.
6. `src/weapons/darts.ts`: `DartHit` gains a `from` field (the position
   the dart started this flight step from), cloned at hit time the same
   way the hit point is. `DartSystem.onDartHit` forwards it.
7. Clamping: the cube speed scales with the dart speed exactly like the
   carve path does (`hit.speed` clamped 0.3 to 1 against the dart type's
   top speed, `data/darts.json` `types[hit.type].speed`). The count is
   `impact.count` cubes per hit.

### Alternatives

- Hit-point check only (`crossed` on the hit point, not the segment).
  Simpler, but a dart that passes through a free-hanging hazard box and
  then hits the wall behind it throws cubes on the wall, not in the
  liquid. The segment check is about a dozen lines more and is kept.
- Give hazards a sensor collider so darts hit them. Rejected: darts
  exclude sensors (`EXCLUDE_SENSORS` in `src/weapons/darts.ts`), and a
  hazard is meant to be see-through and collisionless. The dart path
  stays untouched.
- A separate small debris ring for impacts. Not needed: an impact throws
  a handful of cubes, the existing 600-chunk ring already absorbs bursts
  and there is a hard cap. More meshes to keep, nothing gained.

### Data

New block in `data/destruction.json` (next to `debris`):

```json
"impact": {
  "count": 5,
  "size": 0.09,
  "minSpeed": 1.5,
  "maxSpeed": 3.5,
  "upBoost": 1.2,
  "life": 2.5,
  "samples": 16
}
```

New types (internal, no level-file changes):

```ts
// src/level/build.ts
export interface ImpactTarget {
  collider: RAPIER.Collider;
  colour(point: THREE.Vector3): THREE.Color | null;
}
// BuiltLevel gains: impacts?: ImpactTarget[];

// src/voxel/debris.ts
sprayImpact(at: THREE.Vector3, normal: THREE.Vector3, colour: THREE.Color,
  count: number, size: number, speedShare?: number): void;

// src/weapons/impacts.ts
setPlainTargets(targets: ImpactTarget[]): void;
setHazards(hazards: { crossed(from: THREE.Vector3, to: THREE.Vector3):
  THREE.Color | null } | null): void;
```

`THREE.Color` is the same type used everywhere else in the codebase, so
no new format or JSON fields are added to `level.format.ts`.

## Item 14: glow on shapes

### What it means in this codebase

- `src/level/format.ts`, `Prim`: no glow field today. Behaviours are
  solid, decor, breakable, hazard.
- `src/level/prims.ts`: `materialFor` (plain) and `surfaceMaterial`
  (surfaced, `src/render/surfaces.ts`) build the materials. Solid prims
  are merged per colour group; moved and hidden prims get own meshes.
  No prim has a non-zero emissive: every surface is lit by the scene's
  hemisphere and sun.
- `src/editor/view.ts`, `primMaterial`: the editor's own copy of the same
  look.
- `src/level/hazards.ts`, `makeMaterial`: the existing glow. Hazard
  prims already glow: `emissive = new Color(look.color)`,
  `emissiveIntensity = look.glow`, with a slow pulse in the vertex shader
  (`setHazardTime`). The wishlist is about ordinary shapes, not hazards.
- `src/level/lights.ts`, `buildLights`: real level lights, capped by
  `data/editor.json` (`lights.maxShadows`, `referenceRange`) with shadows
  off on most presets and `intensity = data * referenceRange^2 / range^2`
  passed to each light. `refreshLights` in the editor rebuilds them on
  every level change.
- `src/render/look.ts` + `data/render.json`: tone mapping (aces, agx,
  neutral, none), exposure, sky light and bounce. There is no bloom
  anywhere: the look is a plain forward renderer with no EffectComposer,
  no postprocessing and no UnrealBloomPass.
- `src/render/quality.ts`: quality presets (full, high, medium, low)
  with `shadows`, `pixelRatioMax`, `skyLightForce`, `ao` etc.

### Recommended design

Emissive on the shape, plus an opt-in real point light. No bloom, ever:

1. `Prim` gains optional `glow?: number` (0 to 2, emissive intensity,
   default 0) and `glowLight?: boolean` (default false).
2. Materials: when a prim has glow > 0, its material gets
   `emissive = new THREE.Color(prim.colour)` and
   `emissiveIntensity = glow`, on the same material path a plain or
   surfaced prim already uses (`materialFor` / `surfaceMaterial` in
   `src/level/prims.ts`, and the editor's `primMaterial` in
   `src/editor/view.ts`). The merged-prim key gains the glow, so a
   glowing and a non-glowing prim of the same colour get separate
   materials.
3. Real light: new `src/level/glow.ts`, `buildGlows(scene, level,
   preset)`: one PointLight per prim that sets `glowLight` and has
   glow > 0, at the prim's centre, intensity = glow * `intensityPerGlow`,
   range = max(`minRange`, half-diagonal * `rangeFactor`), `distance =
   range`, no shadows, no castShadow. Only the first `maxLights`
   glowing prims (file order) get a real light; the rest keep the
   emissive. Hidden prims get no light and visible off. Returns a map
   `id -> { light, setShown }` the same shape as the hazard handles, so
   the trigger show/hide path in `src/arena/extras.ts` (`level.prims
   .get(id)?.setShown(...)`) toggles glow lights the same way. The editor
   view builds them the same way, in `refreshLights`' place, so the
   standalone shapes read as they will in the game.
4. No bloom. A bloom pass is a full postprocessing chain (downsample,
   blur, composite, extra render targets). On integrated graphics that is
   the single most expensive look change available; it would also have to
   live in both the renderer and the editor. The hazards already read as
   glowing with plain emissive; that look is what the new glow should
   match.
5. No point light for a hidden prim and no real light above the cap.
   Hidden prims are not painted in the editor anyway, so a hidden prim
   cannot glow in the editor either.

### Costs and caps

- Emissive: free. No new pass, no new lights; the shader already adds
  emissive to the standard material. (Curve is the same as the hazards.)
- Real light: one point light per glowing prim, added to every lit
  fragment in the forward pass. Each light costs roughly a few percent of
  frame at full resolution on integrated graphics, but many lights add up
  quickly. Today the game runs at most `lights.maxShadows` shadow casters
  plus a small number of non-shadow point lights. Six non-shadow point
  lights is the point where the estimate stops being free: about 10 to
  20% of frame time at full res. So: cap at 6, one light per prim max,
  opt-in per prim, never with shadows, and hidden never. The emissive is
  always on, so even a prim over the cap still glows.
- Shadows: never for glow. Shadows stay at most `lights.maxShadows`
  casters (4) in a level, as today; a glowing shape must never steal a
  shadow slot.

### Alternatives

- Emissive only, no real light. Cheapest and still reads well; chosen as
  the base. The real light is an opt-in on top of it.
- Bloom (UnrealBloomPass with the existing tone mapping). Rejected for
  the cost above; it would also need a viewer-wide postprocessing
  pipeline, not just lights.

### Data

New fields on `Prim` (in `src/level/format.ts`, with a note in the types):

```ts
export interface Prim {
  // ...existing fields...
  /** 0 to 2: emissive intensity. Default 0. */
  glow?: number;
  /** Also a real point light, when the level is under the cap. Default false. */
  glowLight?: boolean;
}
```

New block in `data/render.json`:

```json
"glow": {
  "_note": "R4: a glowing shape. maxLights: at most this many prims get a real point light; others keep the emissive only. intensityPerGlow: candela of light per 1.0 of glow. rangeFactor: the light reaches rangeFactor times the prim's half diagonal, minRange metres. maxEmissive: the highest allowed glow.",
  "maxEmissive": 2,
  "maxLights": 6,
  "intensityPerGlow": 5,
  "rangeFactor": 2,
  "minRange": 2
}
```

New validation in `src/level/validate.ts` (next to the other prim checks):

- `glow` is a number in `[0, maxEmissive]`.
- `glowLight` requires `glow > 0`.
- A hazard prim with `glow > 0` is refused (a hazard already glows via
  its look; the field would be confusing).

The inspector in `src/editor/inspector.ts` gains the two fields next to
the colour and surface fields: a number input for `glow` (step 0.1,
0 to `maxEmissive`), and a checkbox for `glowLight`, greyed out (like
the other fields, disabled) when `glow` is 0.

## Item 15: section view in the Map Builder

### What it means in this codebase

The Map Builder (`src/editor/view.ts`) renders the scene: the sky sphere
(`this.sky`), the shell (`this.shell`), the terrain mesh, the prims group,
the markers group, the linked outline (`this.outline`), the selection
outline (`this.outlineBox`), the faces, the ghost (`this.ghost`) and the
transform controls (`this.controls`). It has a view setting, "hide
hidden things" (`skipHidden`, ED-08, a simple flag plus mesh visibility),
and the fly camera (`src/editor/camera.ts`, `orbit`/`fly`) with keys in
`src/editor/main.ts`. The "grid" is snap only: `GRID` in
`src/editor/doc.ts`, which rounds positions. There is no grid mesh to
hide.

### Recommended design

A clipping plane, not a visibility filter or a bounding box:

1. A new pure helper module `src/editor/section.ts`:
   `sectionPlane(height) -> THREE.Plane` (normal (0, -1, 0), constant =
   height; keeps everything at or below the height), plus
   `keepPoint(y, height)` and `markerVisible(y, height)`.
2. `src/editor/view.ts`: when the section is on, `renderer.localClippingEnabled
   = true`, and every mesh material in the scene (prims, shell, terrain,
   faces, the linked outline, the selection outline, the ghost) gets
   `clippingPlanes = [sectionPlane(height)]`. The sky sphere is never
   clipped (skip paths whose `userData.noClip` is set). The plane is
   re-applied after every rebuild (`refreshPrims`, `refreshMarkers`,
   `setTerrain`, `refreshLights`, `setGhost`) because the rebuilds create
   new materials.
3. Picking: the three.js raycaster does not respect clipping, so hits
   are filtered in `pick` by `point.y <= height`. Marker hits are
   filtered the same way, and marker hits are also skipped when the
   marker is hidden (a visibility check the existing code does not
   currently apply).
4. Markers: hide a marker whose centre is above the height, the same way
   `skipHidden` hides prims. The marker's raycast is skipped for hidden
   markers (see above).
5. The terrain: clipped by the same plane. A brush stroke on a sliced
   terrain still works; the pick filter keeps the brush on the kept side.
6. The grid: nothing to do. Snap is a number, not a mesh.
7. Keys and UI: a "Section" button in the top bar (beside the "Hidden
   things" toggle), a number input next to it (metres, 0.5 step,
   default 0), and the X key toggles the view. The height is a view
   setting, not level data, like `skipHidden` (not saved, not
   validated). Esc does not reset it. The status line says "Section on:
   hide above 2.5 m" and the button reads "Section: on" / "Section:
   off". The help text in `src/editor/help.ts` lists the new control
   and key.

### Alternatives

- Hide-by-bounding-box: a mesh is hidden when its bounding box is fully
  above the height. No shader work, but a tall wall disappears whole and
  an interior reads as nothing. Clipping paints the wall sliced at the
  plane, which is what a section view means; it is kept.
- A capped section (a stencil cap that closes the sliced solid). Rejected:
  it needs a second pass plus stencil settings for one view; not worth it
  in round 4.

### Data

Nothing new in `data/` or in the level file: it is a view setting. A
new module `src/editor/section.ts` (see above) is the only code new for
this item, and it is tested headless (it imports three, like every
other view module).

## Cards

Working order follows dependencies; a card may only be started once its
dependencies are merged. Every card owns disjoint files; files listed
as "hook edits" may be touched by several cards, small, at that moment.

R4-20, 30 min: impact cubes, the debris colour path.
Files: `src/voxel/debris.ts`, `tests/voxel/impact-colour.test.ts` (new).
Hook edits: none.
Steps:
1. Read `sprayCube` and `add` in `src/voxel/debris.ts`.
2. Refactor `add` to accept `number | THREE.Color` (material id, as
   today, or a raw linear colour). `sprayImpact(at, normal, colour,
   count, size, speedShare, life?)` throws `count` cubes out of the
   normal at the given speed share, through the same ring and cap, and
   ages them through `update` as today.
3. No data changes here; the caller (R4-22) owns `data/destruction.json`.
4. Keep the material-id path and its callers (barrels, foamers)
   unchanged.
Tests: spawn an impact, run the ring, assert the instance colours of the
fresh slots equal the given colour in linear space; assert slot reuse,
the cap and the fade time as with the existing tests.

R4-21, 30 min: impact cubes, the terrain colour query.
Files: `src/level/terrain.ts` (`colorAt`), `tests/level/terrain-colour.test.ts` (new).
Hook edits: none.
Steps:
1. Read `blendColour`, `heightAt` and `terrainGeometry` in
   `src/level/terrain.ts`. Blend the four corner colours per cell with
   the same code (a scratch buffer, no allocation).
2. Add `colorAt(t, x, z): THREE.Color | null`: same cell pick as
   `heightAt`, the same two-triangle split, blended in linear space.
3. Handle: no paint (layer 0 of the base colour), fully painted edge
   cells, and off-terrain (returns null).
Tests: flat terrain with and without paint returns the right colour at
both triangle split points and near the edges; an off-terrain point
returns null.

R4-22, 60 min: impact cubes, the hits and the wiring.
Files: `src/weapons/impacts.ts`, `src/level/hazards.ts` (`crossed`),
`src/level/build.ts` (`ImpactTarget`, returned on `BuiltLevel`),
`data/destruction.json` (the `impact` block),
`tests/weapons/impacts-impact.test.ts` (new).
Hook edits: `src/weapons/darts.ts` (`DartHit.from`), `src/game/game.ts`
(`impacts.setPlainTargets(built.impacts ?? [])` and `setHazards(hazards)`),
`src/arena/extras.ts` (the same `setHazards(hazards)` call in `configure`).
Steps:
1. `darts.ts`: `DartHit` gains `from: THREE.Vector3` (the start of the
   flight step), cloned at hit time, forwarded by `onDartHit`.
2. `build.ts`: collect `ImpactTarget[]` in `buildLevel` (terrain
   collider from `buildTerrain`, shell colliders from `addShell`,
   solid-prim colliders from `buildPrims`), each with its colour
   function (`terrain.colorAt`, box material colour, `prim.colour`).
3. `impacts.ts`: `setPlainTargets` matches `owns(collider)` on a non-voxel
   hit, throws cubes at the point in the target's colour; `setHazards`
   samples `crossed(hit.from, hit.point)`, and on the first match throws
   cubes in the liquid at the first sample inside, then skips the plain
   match (a hazard hit wins over no match; the dart keeps flying).
4. `hazards.ts`: `crossed(from, to)`: step `samples` times along the
   segment, `primContains` against each shown hazard, return the look's
   colour at the first inside sample, else null.
5. `data/destruction.json`: add the `impact` block (count, size,
   minSpeed, maxSpeed, upBoost, life, samples).
Tests: a dart aimed at a painted terrain cell throws cubes of the blended
colour; a dart aimed at a solid prim throws cubes of `prim.colour`; a
dart that crosses a shown hazard box throws cubes of the liquid at the
entry point (not the wall behind it); a voxel hit carves as before and
throws no plain impact; breakable hits are untouched. Model on
`tests/weapons/impacts.test.ts` (a real Rapier world, a real volume, a
matched collider).

R4-23, 60 min: glow in the level file and the materials.
Files: `src/level/format.ts` (`Prim.glow`, `Prim.glowLight`),
`src/level/validate.ts` (the three checks), `src/level/prims.ts`
(`materialFor`, `surfaceMaterial` call, merged key),
`tests/level/glow-material.test.ts` (new).
Hook edits: none.
Steps:
1. Add the two optional fields to `Prim` with a plain comment.
2. `materialFor` and the surfaced path: when `glow > 0`, set
   `emissive = new Color(prim.colour)` and `emissiveIntensity = glow`.
   The merged key becomes `colour|surface|glow`.
3. Validate: glow in `[0, maxEmissive]` (read from `data/render.json`),
   glowLight requires glow > 0, glow on a hazard is refused.
4. Keep the same colour for emissive and base; no new palette entry.
Tests: `materialFor` with glow 0 keeps the old look exactly; with glow
1 the emissive and intensity are set; a merged group of a glowing and a
non-glowing prim is two materials; validation refuses glow above
maxEmissive, glowLight at glow 0, and glow on a hazard.

R4-24, 90 min: glow, the real lights and the inspector.
Files: `src/level/glow.ts` (new: `buildGlows`), `data/render.json` (the
`glow` block), `src/editor/inspector.ts` (the two fields),
`tests/level/glow.test.ts` (new).
Hook edits: `src/editor/view.ts` (build glows in `refreshLights`' place,
dispose in the rebuild), `src/arena/extras.ts` (build glows next to the
hazards, wire `setShown` alongside the prim handles), `src/game/game.ts`
(no change expected).
Steps:
1. `buildGlows(scene, level, preset)`: hidden prims get no light; file
   order; cap at `maxLights`; one non-shadow PointLight per prim with
   glow > 0, intensity = glow * intensityPerGlow, range =
   max(minRange, half diagonal * rangeFactor), at the centre. Returns
   the `id -> { light, setShown }` map.
2. The editor view builds it in the same place as the real lights and
   re-applies it in `refreshLights` and `refreshPrims`.
3. `extras.ts`: build it in the same place as the hazards; the prim
   show/hide code toggles `setShown` on the glow handles too.
4. The inspector: number input for `glow` (step 0.1) and a `glowLight`
   checkbox, greyed out at glow 0.
5. A level over the cap keeps the emissive on all prims and the light on
   the first `maxLights`; nothing is raised and nothing is hidden.
Tests: a level with seven glowing prims yields at most six lights, in
file order, and hidden prims get none; the range is
max(minRange, half diagonal * rangeFactor); the inspector round-trips
both fields (doc round-trip test, modelled on the surfaces tests).

R4-25, 75 min: the section view.
Files: `src/editor/section.ts` (new: `sectionPlane`, `keepPoint`,
`markerVisible`), `src/editor/view.ts` (the plane, the rebuild hooks,
the marker hide/show, the pick filter, `setSection`), `src/editor/main.ts`
(top bar button, number input, X key), `editor.html` (the control),
`tests/editor/section.test.ts` (new).
Hook edits: none beyond the files above (help text stays in
`src/editor/help.ts` only if the status line reads well; small).
Steps:
1. `section.ts`: the three functions, all pure.
2. `view.ts`: `setSection(height | null)`; on on, enable
   `localClippingEnabled`, set the plane on every mesh material in the
   scene that has one except the tagged sky, re-apply after every
   rebuild (mirror `refreshLights`' structure), hide markers above the
   plane, filter picks by `keepPoint`, and make marker hits skip hidden
   markers.
3. `main.ts`: the button toggles and the number input sets the height
   (0.5 step); X toggles; the status line and the button text update
   (like the "Hidden things" toggle in the top bar).
4. `editor.html`: the two controls in the top bar.
Tests: the plane keeps the right side (y <= height); `keepPoint` and
`markerVisible` are consistent; a pick filtered by `keepPoint` does not
return a hidden hit.

## Dependencies

R4-20 before R4-22. R4-21 before R4-22. R4-22 can start right after both.
R4-23 before R4-24. R4-24 is independent of R4-22 and R4-25, but it
writes `src/editor/view.ts` for the editor glow lights, so it lands
after R4-25 or in the same pass, otherwise its hook edit conflicts with
the section work. R4-25 is otherwise independent.
