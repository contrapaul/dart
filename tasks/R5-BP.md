# R5-BP: plan the Blueprints tool (plan only, no code)

Asked (Paul, 2026-12-08): "Plan a 'blueprints' tool for map creation that
allows for vector drawings that translate to map geometry, allowing for very
fast map creation across multiple elevations. The tool should allow for
overlay views and projecting/copying lines/elements from one floor/level to
the next. This would act as a starting point prior to the 3D builder, but we
should be able to jump between them, and also add elements like spawn points
and weapon drops in the 2D view."

Write ONE document: `docs/plan/PLAN-BLUEPRINTS.md`. Do not edit any other
file. Do not commit.

Read first: `AGENTS.md`, `CLAUDE.md`, `PLAN.md` sections 7, 9 and 10 (the
editor), `design/EDITOR-V2.md` if present, then the Map Builder code:
`src/editor/doc.ts` (the level document), `src/level/format.ts` (the level
file shape: prims, markers, terrain), `src/editor/markers.ts`,
`src/editor/marker-mode.ts`, `src/editor/section.ts` (the section view, a
cut by height, the closest thing to floors today), `src/level/prims.ts`,
`src/editor/main.ts` (how the 3D builder is laid out), `editor.html`.

The document, plain short sentences, no em or en dashes, at most about 450
lines:
1. What a blueprint is in this codebase. Recommend: is it a second view of
   the same level document (the 2D view edits prims and markers directly),
   or its own data (`blueprint` inside the level file) that generates prims?
   Say which you recommend and why, and what makes jumping between 2D and
   3D lossless both ways. One alternative.
2. Floors: how floors are defined (a list of named heights with a floor
   thickness and a wall height), the active floor, the overlay of the floor
   below and above (faded), and project/copy: copy selected lines or
   elements to another floor, or project a whole floor's outline.
3. Drawing tools: wall polyline (thickness, height from the floor), room
   rectangle and polygon (floor slab plus walls), openings (doors, windows
   as gaps in a wall), stairs and ramps between two floors, pillars, a
   snapping grid and angle snap, joins at corners. For each: what prims it
   makes in the level (cite the prim kinds in `src/level/prims.ts`).
4. Markers in 2D: spawn points, the start, the exit, Foamers, weapon and
   ammo pickups, zones, using the same marker data the 3D builder uses.
5. Rendering and input: SVG or canvas 2D (recommend one), pan and zoom,
   phone and keyboard use, undo through the editor's existing undo.
6. Cards: split the build into cards of 30 to 90 minutes, each owning
   disjoint files, with tests for every pure part (geometry: polyline to
   wall boxes, corner joins, openings, stairs). Order and dependencies.
7. Risks and a few open questions for Paul.

Work in short bursts. Write the document in parts of at most 150 lines
(create it, then append). Start writing within 20 minutes.
