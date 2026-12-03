# Review: R4-03, R4-10a/b/c, R4-11a/b, R4-12, R4-02 and R4-06

Scope: the merged round 4 combat work. Files: `src/weapons/darts.ts`,
`src/weapons/loadout.ts`, `src/weapons/explosion.ts`, `src/weapons/impacts.ts`,
`src/render/blast-fx.ts`, `src/render/blast-ring.ts`, `src/render/blast-blobs.ts`,
`src/render/blast-kick.ts`, `src/render/blast-curve.ts`, `src/render/side-view.ts`,
`data/explosion.json`, `data/darts.json`, `src/core/wheel-time.ts`, `src/core/input.ts`,
`src/audio/audio.ts` (setRate), `src/ui/wheel.ts`, `src/ui/wheel-view.ts`,
`src/game/melee.ts`, `src/game/meleeView.ts`, `data/melee.json`,
`src/pickups/pickups.ts`, `src/level/start.ts`, `src/arena/extras.ts`,
`src/level/placed.ts`, `src/foamers/foamers.ts` (breakPart, removeFoamer, the
placed-cap wiring). Cards: `tasks/R4-03.md`, `R4-10a/b/c.md`, `R4-11a/b.md`,
`R4-12.md`, `R4-02.md`, `R4-06.md` (`data/foamers.json` F09).

Tests run: `npx vitest run tests/weapons tests/game` (35 files, 283 pass),
`npx vitest run tests/ui tests/render tests/level tests/audio` (66 files, 544 pass),
and `npx vitest run tests/foamers/legs-lost.test.ts` (4 pass).

No em dashes, no new `Math.random` in the new code, tuning numbers are data (the
`WHEEL_LOOK` constants live in `wheel-view.ts`, which the card allows). The blast
kick does its own Math in `blast-kick.ts`, pure, and the blob layer is hash-driven,
not random. Test suite green. The findings below are real; the clean parts are
listed at the end.

## Summary

The R4-03 fix, the R4-10a flight change, the wheel math and the R4-06 breakPart
check are sound and tested. Two real bugs sit in the hook wiring at merge time:
`extras.ts` wraps `onExplode` and drops the profile, which silently cancels the
per-profile FX-explode volume/rate and the size-scaled blast kick; and
`applyLevelStart` grants both hand weapons via `melee.setOwned` and then
`applyStart` re-arms from the active weapon only, dropping any second hand weapon
a level start asks for. A third production bug is in the restart path: fresh
placed-Foamer tags are pushed to `tagged` and then wiped by `resetEditorLogic`,
so no killed-trigger on a placed id can fire after a restart. Three smaller notes:
the wheel stays up through pause, the digit shortcut leaves the world slowed with
no visible wheel, and the melee/vacuum/health timers and the kick decay tick in
real time while the world runs at 0.25x under slow-time.

## Findings

### 1. The barrels wrapper drops the profile, so the blast sounds and the
    camera kick ignore per-profile tuning

`src/arena/extras.ts` lines 566-569:

```ts
const barrelsExplode = g.explosion.onExplode;
g.explosion.onExplode = (p, radius) => {
    barrelsExplode(p, radius);
    barrels.onBlast(p, radius);
};
```

The game's handler (`src/game/game.ts` ~line 349) is built to take
`(point, radius, profile)` and reads `profile` for the FX-explode volume and rate
(`soundVolume`/`soundRate`) and the kick (`kickScale`). This wrapper re-wraps it
with a two-argument signature, so `profile` is `undefined` at the handler and it
falls back to volume 1.0, rate 1.0, kickScale 1.0. (The R4-10b card says the
hook passes the profile through "so extras.ts and the barrels keep working";
the barrels keep working, but the profile is lost for everyone else.)

Concrete case (launcher profile, `data/explosion.json`): the launcher round's own
card says it plays louder and slower (1.15 / 0.9). Today it plays at 1.0 / 1.0.
The dart and cluster profiles ask for a kick of `kickScale` 0.3 (full inside its
radius, falling to nothing at 12 m); they now get kickScale 1.0, so every explosive
dart (B05, B06) and every cluster follow-up kicks about 3.3x harder than the
card asks.

Confidence: sure (read both call sites; `ExplosionSystem.explode` calls
`this.onExplode(point, T.fxRadius, profile)`; the wrapper drops the third arg;
the game's handler defaults `prof?.kickScale ?? 1`).

Smallest fix: forward the third argument:

```ts
g.explosion.onExplode = (p, radius, profile) => {
    barrelsExplode(p, radius, profile);
    barrels.onBlast(p, radius);
};
```

### 2. A level start that grants two hand weapons ends up owning only the
    first, because `applyStart` re-arms from the active weapon alone

`src/arena/extras.ts` (`applyLevelStart`) then `src/level/start.ts`:

```ts
// extras.ts, applyLevelStart
const startMelee = LEVEL.start.melee ?? [];
if (startMelee.length) {
  melee.setOwned(startMelee);            // grants both, e.g. ["M01", "M02"]
  const first = startMelee[0]!;
  if (melee.weaponId !== first) melee.select(first);
}
applyStart(LEVEL.start, { loadout, health, melee });
```

`applyStart` (`start.ts` ~line 23) ends with:

```ts
t.melee.setArmed((start.melee ?? []).includes(t.melee.weaponId));
```

`Melee.setArmed(true)` is `setOwned([this.active])`
(`src/game/melee.ts`): it re-owns exactly the active weapon. So a level whose
`start` block names `["M01", "M02"]` ends the load with `ownedIds == ["M01"]` and
the M02 gone until a pickup grants it again. The R4-12 card asks for "the start
loadout grants both"; the test replicates the two lines inline rather than going
through the real `applyLevelStart`, so the bug is not caught.

Concrete case: `tests/data`-style level start, `start: { blasters: ["B01"], melee: ["M01", "M02"], health: 60 }`. After a restart (`respawnAtEntry` calls `applyLevelStart` too, line 644): `ownedIds` is `["M01"]`, the M02 node is missing from the wheel's inner ring, and `pickups.ts`'s M02 pickup still grants M02 as the last-picked (fine), but the start grant is broken.

Confidence: sure (read `setArmed`, `applyStart`, `applyLevelStart`).

Smallest fix: stop `applyStart` from re-owning. Either make `setArmed` only
disarm when asked (`setArmed(false)`), or pass the start's own list to
`setOwned` inside `applyStart` when `start.melee` is non-empty. The health and
first-blaster logic in `applyStart` should stay unchanged.

### 3. A restart pushes fresh placed-Foamer tags and then wipes them, so a
    "killed" trigger on a placed id can never fire again

`src/arena/extras.ts`: `respawnAtEntry` calls `placed.spawnAll()` (line 626),
which fires `placed.onSpawned` and pushes every freshly spawned placed Foamer
into `tagged` (~line 849). It then calls `resetEditorLogic()` (line 663),
whose first line is `tagged.length = 0` (~line 914). The wipe exists so stale
tags from before the restart cannot re-fire; the fresh tags are wiped in the
same step, so the post-restart placed Foamers carry no tag. The killed report
(lines 986-991) reads `tagged`, so a `killed: { ids: ["<placed id>"] }` trigger
fails silently after any restart (full restart or retry).

Concrete case: ED-07-style level, trigger `when: killed [p01], do: spawn ...`.
First session: kill p01, the trigger fires. Restart the level: p01 comes back,
the trigger can never fire again.

Confidence: sure (read the order in `respawnAtEntry` and the first lines of
`resetEditorLogic`; the wipe is intended for stale tags).

Smallest fix: clear `tagged` (and `pendingSpawns`) before `placed.spawnAll()`
runs in `respawnAtEntry`, not in `resetEditorLogic`. Alternatively, move the
`tagged.length = 0` line out of `resetEditorLogic` and into the spawnAll caller.

### 4. The digit shortcut closes the wheel but leaves the hold, so the world
    slows and the camera freezes with no visible wheel

`src/game/game.ts` ~line 888: pressing 1-8 while the wheel is open calls
`wheelView?.hide()` and sets `wheelOpen = false`, but the `wheel` state machine
still holds (the player has not released Q). The world then runs at 0.25x and
the frame loop keeps taking the wheel branch (the `wheel.held` check in
`frame()`), the camera ignores the mouse, and `wheelView.setPointer` still runs
on a hidden overlay. The expected shortcut behavior is "the wheel closes, the
blaster switches".

Concrete case: hold Q, point at a blaster, press 3. The blaster switches; the
world stays slowed; the pointer keeps moving an invisible wheel; the camera is
frozen until Q is released.

Confidence: likely (read both paths; the close is visible, the hold state is not).

Smallest fix: on digit close, also clear the hold (e.g. a `wheel.release()`
that latches the release edge so the same step closes and selects, or a
flag that lets the frame loop take the normal look branch once the wheel is
closed). Note the release-select path already exists for a plain close on
release; the digit path should go through the same shape.

### 5. The wheel stays up through a pause (and its release after an unpause
    selects whatever is under the pointer)

The wheel overlay is a DOM element hidden only by `wheelView.hide()`, called from
the release-select path (game.ts ~line 778) and the digit path (~line 896).
Nothing hides it on pause: `ui.paused` freezes the frame loop before the wheel
branch (game.ts ~line 1155), so while paused the wheel's nodes, hub and rounds
stay in the DOM behind the pause menu (same z-index 40, the menu added later).
If Q is released while paused, the hold is not updated while paused, so on the
first unpaused fixed step `wheel.update(false)` latches a release,
`takeRelease()` returns true with `wheelOpen` still true, and the wheel hides
and selects whatever the frozen pointer happens to sit on.

Confidence: likely (read the pause flow and the wheel branch; a freeze in a
browser would be the check).

Smallest fix: hide the wheel on pause (`wheelView?.hide(); wheelOpen = false;`
in the pause path), or stop the hold-Q while paused.

### 6. Under slow time the melee, the vacuum and the health grace tick at full
    speed, and the camera kick decays on frame time

`fixedStep` slows the sim with `const w = Math.min(shield.slowed(dt), dt * wheel.fraction())`
and passes `w` to the foamers, projectiles, darts and the level hooks, but the
same step also calls `health.update(dt)`, `vacuum.stepCharge(dt)` and
`melee.update(dt, shield)` with the true `dt` (game.ts ~lines 769-805). The
camera kick decays in `renderFrame` (line ~1026) with frame time, not `w`. None
of this is structural, but it is a noticeable inconsistency under hold-Q: a
melee recharge (8 s for M01) fills in 8 real seconds instead of 32, a vacuum
charge fills in its rechargeSeconds real seconds, and the parry hit-stop and
kicks are unaffected. The card asks for the simulation to run at 0.25x; the
charge and recharge timers are part of the simulation.

Confidence: sure (read the calls; the sim is the one thing the card names).
Borderline on whether the kick decay should be frame-time (a view effect, the
R4-10b card says "the kick on the page's render loop"). The timers are the part
worth fixing.

Smallest fix: thread the slowed `w` into `health.update`, `vacuum.stepCharge`
and `melee.update`, or state in the card that they intentionally run in true
time.

### 7. Stale comment in `blast-fx.ts`

The header says "no lights and no shadows" and "one pooled slot per page", but
the class adds up to `fx.maxLights` pooled `PointLight`s (the R4-10c card asks
for the light kiss). Cosmetic; the tests don't check the comment.

## What is clean (one line each)

- **R4-03**: the muzzle-carry and the pre-step aim in `game.ts`/`darts.ts` are
  the right fix and are tested (`tests/weapons/muzzle-strafe.test.ts`);
  `Loadout.aim` reads the pre-step pose deliberately.
- **R4-10a**: `stepFlying` kills the slot right after the blast (`killSlot`
  before the `return`, the LIVE path returns earlier), and the B07 spec
  retune lives in `data/darts.json`.
- **R4-10b**: the ring/flash pool in `blast-fx.ts`/`blast-ring.ts`, the 18-chunk
  launcher burst and the per-profile fields in `data/explosion.json` are as the
  card asks; the pooled effect is capped by `maxLive`.
- **R4-10c**: `blast-kick.ts` (distance falloff, profile scale, reduceShake,
  cap) and `blast-blobs.ts` (one InstancedMesh, maxLive x count, hash-driven,
  deterministic) are right and tested (`blast-kick.test.ts`,
  `blast-blobs.test.ts`); the blob reuse case and the light pool are sound.
- **R4-11a**: the `WheelTime` state machine, the `min(shield.slowed, dt *
  fraction)` step and the audio wiring are right. `setRate` applies the
  multiplier to one-shots at play (file `rate * this._rate`) and re-applies it
  live to loops; the wheel branch in `frame()` reads only the wheel, not the
  camera; the release edge fires exactly one step.
- **R4-11b**: `wheel.ts` (pure, band-and-nearest, gap routing),
  `wheel-view.ts` (DOM overlay, pointer-events off, fail-safe image,
  show-once rebuild), `side-view.ts` (per-id cache, silent null on WebGL
  failure) and the input seams (`takeWheelDelta`/`wheelPadStick`) are all as
  the card asks; tests pass.
- **R4-12**: `data/melee.json` carries the M02 (`[Paul]`, 2.8 m reach, 100 deg
  arc, 0.6 s swing, 2 charges), `buildWeapon`/`MeleeView` build the two-arm
  layout and the two-hand strokes, the owner/select/own semantics in `melee.ts`
  are right (`setArmed` re-owns the active, `own` adds and selects, `select`
  resets for the new weapon), the pickup grants and selects, and the wheel
  lists owned hand weapons (`openWheel`). Tests pass, including the pickup's
  two-arm model check.
- **R4-02**: the cap (`min(levelMax, placed + spawner.max)`), the queue
  (placed order, dedup by id, clear on restart, retry on removal) and the
  `onRemoved` hook (pop, suck, sink-out) are all right and tested
  (`tests/level/placed-cap.test.ts`). Known limitation: the cap counts trigger-
  woken placed Foamers too (a level with many trigger wakes wastes headroom),
  which is harmless.
- **R4-06**: `breakPart` checks `legsLostToDown` after the part is removed,
  the `legs()` filter excludes legs whose parent is a leg, F09's spec carries
  `2`, and the 4 legs-lost tests pass.

Not verified without a browser: the actual blast feel (kick on eye, blob
swelling, light kiss), the wheel feel (highlight, narrow-pointer layout on a
small window, the active mark, the digit shortcut while held), the M02 swing,
the wheel's melee ring, and the start-loadout grant through a real level. The
coverage above is from the test suite and the code paths.
