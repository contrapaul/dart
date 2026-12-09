# Blueprints cards: shared rules (BP-02 to BP-09)

The design is `docs/plan/PLAN-BLUEPRINTS.md`. Read sections 1 to 3 and your
card's section before writing code.

- Pure TypeScript modules: no DOM, no three.js, no `Math.random`. Plain
  maths on numbers and arrays, so Vitest runs them headless.
- A plan point is `type P2 = [number, number]`, meaning `[x, z]` in metres.
  Use `Vec3` from `src/level/format.ts` for 3D.
- Prims: `pos` is the CENTRE of the shape. `rot` is degrees, XYZ order
  (three.js Euler). These modules set only `rot[1]`, the yaw about Y.
  With yaw t (radians), local +x points along world `(cos t, -sin t)` in
  (x, z), and local +z points along `(sin t, cos t)`.
  So a box whose length is its `size[0]`, lying along direction (dx, dz),
  has yaw `atan2(-dz, dx)` in degrees. Stairs and ramps rise along local
  +z, so a stair climbing along (dx, dz) has yaw `atan2(dx, dz)`.
- Every tuning number comes from `data/editor.json` (`floors`,
  `blueprint`, `limits`). Take them as function arguments, with the data
  value as the default, so tests can pass their own.
- The modules return plain shapes (`{ pos, size, rot }` and so on), not
  full `Prim`s. The tools card (BP-13) adds the id, the colour and the
  group later.
- Round outputs to 1e-6 so the tests can use exact numbers where it
  makes sense; use `toBeCloseTo` otherwise.
- No em dash characters anywhere. Names are `[Paul]` placeholders.
- Your test file goes under `tests/editor/`. `.swarm/preflight.sh` is
  green before every commit.
