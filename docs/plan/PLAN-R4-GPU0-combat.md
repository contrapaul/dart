# PLAN-R4-GPU0: combat (round 4, items 10, 11, 12)

Scope: Paul's wishlist items 10 (B07: range, a new explosion that replaces
the old effects rather than adding to them, no foam ball left after), 11
(hold Q: time slows and a radial weapon wheel shows, with each blaster's
rounds and a side view of it) and 12 (a sword and a two-handed weapon).
Items 1 to 9 are the lead's, items 13 to 15 are planned elsewhere, and
this document does not plan them. Nothing here changes the game's AI,
physics or render code beyond the files named.

Rules that hold throughout (from AGENTS.md and CLAUDE.md): no em dashes,
nothing fetched from another host, tuning numbers in data/, no
Math.random in simulation (visual debris may keep its own), Paul writes
names and looks, every spawner has a hard cap, no Nerf or DOOM words.

What the game reads today: tuning numbers are data/*.json, imported at
build time by Vite. The pages (arena, range, sandbox) read the same data;
this round adds one DOM overlay (the wheel) and one small new render
module. All pages that run the wheel get it through the shared
src/game/game.ts, so the arena is the primary target; the range keeps
what it has.

Non-goals: no new Foamer kinds, no new levels, no new blaster cards, no
new melee weapons beyond the two named, no wheels, no new input sources.

## Item 10: B07 fires further, and the explosion is done again

### What it means today

B07 (Collateral, design/blasters/B07.md) is a pump launcher whose round
("launcher", data/darts.json) is slow and drops hard: speed 18 m/s,
gravityScale 1.0 against mega's 0.5, drag 0.15, length 0.24, radius
0.036, shape "ball", sticks false, restitution 0.2, impulse 3.0,
carveRadius 0.24, pierce 0. It is fired from muzzle 1 (the blaster's
recoil spreads it a little), every shot is tagged explosive
(explosiveEvery 1, design data/blasters.json line 100). The range is
short for a launcher: a 45 degree launch gives about 33 m
(v^2 / g = 324 / 9.81), which is what "fire much further" means today.

The round then flies, and at its first hit:

- src/weapons/darts.ts stepFlying (line ~230): the hit calls onHit
  (DartImpacts), then onExplosiveHit (the explosive tag), then pushes
  any dynamic body under the impact point.
- DartImpacts (src/weapons/impacts.ts line 61) wires onExplosiveHit to
  ExplosionSystem.explode(point, "launcher", clustered), because
  profileFor() (line 26) maps the launcher type to the launcher profile.
- The blast (src/weapons/explosion.ts line 100) carves a sphere through
  the voxel carve path, damages every Foamer in range (falloff to 0 at
  rangeMetres, through the non-dart path, with blastKnock for the shove),
  pushes loose debris and broken pieces outward, bursts foam chunks
  (debris.burst, capped by the debris ring), queues cluster follow-ups,
  and calls onExplode (the page plays FX-explode there).
- After the blast, the round itself is unaffected: it reflects with the
  spec's restitution (0.2) off the surface, then falls and rests (a dart
  under 1.5 m/s on a surface with a normal above 0.7 becomes RESTING) and
  stays for lifetime 8 s, then shrinks over a 0.3 s fade. maxResting is 60.
  That is exactly why a foam ball is left on the map after every shot:
  the launcher round is the one explosive dart that lands and lies there.
  (B06's mega darts rest too, but they are small and the carve crater is
  bigger than the dart, so nothing is visible.)

The old explosion FX is src/render/blast-fx.ts: one pooled slot per blast
(maxLive 12) with a core flash (0.12 s, orange, scale 0.25 to 1, soft edge)
and a foam puff (0.4 s, cream, scale 0.7 to 1.35, soft edge). Puff
and flash are soft-edged spheres driven by src/render/blast-curve.ts, a
linear curve in the pure module. Sound is the shared FX-explode
(data/sounds.json, a 3-layer synth: a sine tone 500 Hz to 120 Hz in
0.14 s, a noisy sweep 2400 Hz to 300 Hz at 0.3 s, and a 40 Hz crackle at
0.35 s) played once per blast at the point (src/game/game.ts line 341,
audio.play("FX-explode", { position: p })). There is no ring, no extra
debris and no camera kick: the blast reads as two soft spheres and a
pop.

### Design

Fire further: put the launcher round on a longer flight in data only.
Range scales as v^2 / g_eff, so doubling the range needs about 1.4x the
speed with the same drop, or a flatter arc at the same drop. Recommend:
speed 26 (about 1.4x), gravityScale 0.55 (a flatter flight with the same
high-arc feel, g_eff 5.4 m/s^2, range about 125 m at 45 degrees), drag
0.12, keep radius, carveRadius, impulse and pierce as they are (the
window is tuned on the range). The round is still a ball and still
explodes at the first hit.

A new explosion, not an added one. The old flash-and-puff pair is
replaced by:

- A core flash: a small, sharp bright flash (not soft) for the first 0.1 s,
  fading to 0, sized well below the carve. This is the "pop".
- A foam chunk burst: keep debris.burst (the chunks), with the
  launcher's chunk count raised from 14 to 18 (same debris ring cap as
  everywhere: debris.max 150, quality-preset counted, hardMax 600).
- A flat ring that expands from the blast point in the world's XZ plane,
  bright cream fading to 0 at its duration, sized to the profile's
  fxRadius. This is the blast's "shockwave" and is new.
- The debris burst is the debris; chunks fly outward in 3D with the
  profile's pushLift bias, exactly as the blast's own push does (a
  circle of chunks, not a shower).
- The sound is re-tuned: the FX-explode synth becomes the shared bigger
  explosion (deeper tone, more crackle, 0.45 s of noise), with per-profile
  volume and rate hooks from the page (launcher louder and a touch slower
  in rate).
- A camera kick: the view climbs briefly on a blast, through the same
  climb path the blaster recoil, the parry and the melee kick use
  (game.ts renderFrame: climb = loadout.active.climb + shield.kick +
  shield.parryKick + melee.kick). One decaying value set on each blast,
  added to the climb, no cap needed.

The round leaves nothing: at the moment the blast runs (the first hit,
or the detonate for a live remote round), the round's slot is killed
(killSlot) instead of reflected and rested. The LIVE remote path keeps
its ball (it is the point of remote detonate: the round waits where it
hit until the fire press detonates it), and the detonate path already
kills the round.

Alternative (not recommended): keep the flash-and-puff layers and add a
ring. That is the "added to" shape Paul rejected, and it doubles the
layers in the pool for a look he has already asked to redo.

### Data

data/darts.json, the launcher type (only speed / gravityScale / drag
change):

```ts
launcher: {
  speed: 26,            // was 18
  gravityScale: 0.55,   // was 1.0
  drag: 0.12,           // was 0.15
  // unchanged: length 0.24, radius 0.036, shape ball, sticks false,
  // restitution 0.2, impulse 3.0, fireInterval 0.1, carveRadius 0.24,
  // pierce 0, colors
}
```

data/explosion.json, the fx block is rewritten (the profiles keep their
own numbers; only fx changes):

```ts
fx: {
  _note: "FX v2: the core flash is small and sharp, the ring is new,
           the burst is the debris system's own chunks. Replaces flash and puff.",
  maxLive: 12,
  flash: { "durationSeconds": 0.1, "scaleStart": 0.35, "scaleEnd": 1.15,
           "opacityStart": 1.0, "color": "#ffd23f" },   // sharp core, no soft edge
  ring:  { "durationSeconds": 0.5, "scaleStart": 0.5, "scaleEnd": 1.6,
           "opacityStart": 0.85, "color": "#fff6e8" },
  kickDeg: 2.5,        // view climb at the blast, radians are in the module
  kickTime: 0.25,      // seconds the kick decays over
  soundVolume: 1.15,   // per-profile volume multiplier for FX-explode
  soundRate: 0.9       // per-profile rate (slower, deeper) for FX-explode
}
```

The launcher profile in data/explosion.json keeps carveRadius,
damageCentre, rangeMetres, fxRadius, pushSpeed, foamerCarveRadius,
knockSpeed, knockDecay and liftSpeed as they are, and only burstChunks
rises 14 to 18. The kick, the ring and the puffs live in fx, not per
profile: a blast looks the same whoever threw it, which is the shared
system's own rule. The sound volume and rate above are per-profile:
the page reads the profile's own soundVolume/soundRate (a cluster blast
gets the dart's numbers: 1.0 / 1.0).

data/sounds.json, the FX-explode synth is re-tuned in place (a single
shared sound, not a new tune per blaster):

```ts
FX-explode: {
  volume: 1, jitter: 0.05, maxVoices: 4,
  synth: { layers: [
    { tone: { dur: 0.2, f0: 320, f1: 70, wave: "sine", attack: 0.001, decay: 0.18 }, gain: 1.0 },
    { noise: { dur: 0.45, attack: 0.003, decay: 0.4, lowpass: 1800, highpass: 80, lowpassEnd: 150 }, gain: 0.9 },
    { crackle: { dur: 0.5, rate: 55, decay: 0.12 }, gain: 0.55 }
  ] }
}
```

The launcher profile's high-arc feel is unchanged in shape; Paul tunes
on the range after the rework. The old flash-and-puff look is not kept
anywhere.

## Item 11: hold Q, the radial weapon wheel

### What it means today

Q is bound to dash (data/input.json keyboard dash: KeyQ; gamepad dash:
button 4). Dash is the ability bite the player takes an obstacle with,
consumed in src/game/game.ts line 719 (the shield takes the press first)
and by the shield's fight charge (src/player/shield.ts). The weapon
wheel does not exist: the blaster switch is one key per blaster
(weapon1..8, 1 to 8), wheel up/down for next/prev, or the number pad;
the loadout's select/next/prev (src/weapons/loadout.ts line 131) runs
the switch timer and the viewmodel dip. The mouse is the player's look
(look is suppressed with the lock only by the pause menu); time is never
slowed except the tiny parry hit-stop (shield.slowed, src/player/shield.ts
line 228: return dt * 0.5 while hitStopLeft counts down). The audio is a
web audio context with one engine (src/audio/audio.ts) and one place
that plays sounds (src/audio/sink.ts); loops carry a per-frame rate via
the LoopHandle.set(volume, rate) shape.

### Design

Hold Q: time slows and a radial weapon wheel appears.

- Input: hold Q (keyboard) or pad button 4 (keyboard dash moves, see
  Risks). While held, the sim runs at data's slowTime.fraction
  (default 0.25, i.e. four times slower than real time) and the wheel
  is shown. Release selects the highlighted node. While held: the
  camera does not look with the mouse (the mouse aims the wheel), fire
  and reload are blocked, melee and the shield are blocked, dash is
  spent (it is the Q key's old action, and it is now the wheel), and
  movement stays but runs slow (the player can walk in the slow-mo).
- Aiming the wheel, mouse: the node nearest to the direction from the
  crosshair to the mouse pointer is highlighted, only within the wheel's
  radius. Release selects it. Digits 1-8 also select directly while the
  wheel is open (a keyboard-only shortcut).
- Aiming the wheel, pad: the right stick aims (look is suppressed, like
  the mouse); the left stick moves (slow). Release pad button 4 selects.
- Aiming the wheel, keyboard-only: the digits, or the arrow keys (no new
  binding: the digit keys are already the weapon keys and do the same
  thing, so the wheel is a look, not a keyboard's only path).
- The wheel draws each owned blaster (unowned ones are not shown, so the
  wheel never offers what the player cannot take): the blaster's side
  view, its name, its rounds (the live dart type and the live mag/reserve),
  and its hands in the corner. The highlighted node is larger and
  brighter; the active blaster's node is marked (its own small
  "active" label). The draw is DOM, not three.js, so no per-frame three.js
  work.

Time slow: like the parry hit-stop, a new sim fraction applies in
fixedStep (src/game/game.ts, line 693): `const w = wheel.slowed(dt)`
instead of shield.slowed (the parry stays a separate multiplier: the two
compose to the slowest). Everything that stepped with the slowed dt
keeps that (foamers, darts, debris, the player controller is stepped by
the page, so it gets w too in the same style). The audio engine gains a
setRate(rate) hooks that multiplies every one-shot rate and every loop
rate; the page calls it with the wheel fraction each frame (and resets to
1 when the wheel closes). Sprites and 3D stay frame-time based, exactly as
the parry's hit-stop does today.

The side views are rendered at load, not committed as images: a small
offscreen three.js scene (built once per wheel page) holds each owner's
model already loaded for the viewmodel, a front-on-side orthographic
camera at fixed distance, and one render per blaster at boot (or on the
first wheel open) into a 256 x 192 canvas, used as the node's image. No
fetch happens anywhere: the GLBs are already served from /models/blasters/.
The wheel re-renders only when the model or the blaster changes (switch,
restart), not per frame.

Alternative (not recommended): commit one PNG per blaster
(art/blasters/*/renders/side.png already exists, ~500 KB each) in
public/models/blasters/<id>-side.png. It avoids a render pass at load,
but it doubles the served asset weight, is stale the moment a model
changes, and the files the wheel needs are already in the repo with no
way to keep them in sync. Render-at-load keeps the wheel honest forever,
at the cost of one small offscreen scene and a few renders at boot.

The rounds line. The wheel shows each blaster's live rounds from its
Blaster (dartType, mag/reserve), which is all the loadout hands over.
Round names (data/darts.json has no `name` today) are left as dart-type
identifiers on purpose: Paul's round names are [Paul]'s reply to the
wishlist, and the wheel shows the type as-is rather than invent one.

The wheel is not a pause menu. Time slows and the wheel appears, and the
game keeps running: it is the usual slow-mo flow, and its key is a
hold, not a toggle.

### Data

data/input.json, the slow-time block and the wheel (new keys; the
dash re-key is the one change the wishlist implies):

```ts
"slowTime": { "key": "KeyQ", "fraction": 0.25, "padButton": 4 },
```

and dash moves (this is Paul's call, flagged in Risks):

```ts
"keyboard": { "dash": ["ShiftRight"],        // was ["KeyQ"]
  ... },
"gamepad": { "dash": [13],                    // was [4]
  "time": [4], ... }
```

The pad button assignment for dash is also a question for Paul
(button 13 is the unbound right shoulder).

data/input.json also gains a small "wheel" block for the wheel's own
look, or stays in the DOM module if Paul prefers keep it there:

```ts
"wheel": { "maxRadiusPx": 260, "outerRadiusPx": 130, "nodeSizePx": 128 }
```

The wheel's pure module (src/ui/wheel.ts) is DOM-free, so it can be
tested headless:

```ts
interface WheelNode { id: string; label: string; mag: number; reserve: number;
  type: DartTypeName; elapsed: number }  // elapsed is not needed; see code notes

function pick(nodes: WheelNode[], angleDeg: number, outerRadiusPx: number,
  innerRadiusPx: number, pointer: { x: number; y: number },
  center: { x: number; y: number }, radiusPx: number): number {
  // returns the index of the node nearest to the pointer direction, or -1
  // when the pointer is inside the inner radius (no selection)
}
```

Actually the pick is simpler: the pointer direction from the hub; the
node nearest that angle wins if the pointer is at least outerRadiusPx
from the hub and on the right side of the circle's radius band. The
tests assert this, not the DOM.

The DOM module (src/ui/wheel-view.ts) owns the DOM: the overlay, the
nodes (image + name + rounds + hand badge), the highlight (scale,
label, the active mark), and the show/hide lifecycle. The CSS is tokens
in src/style.css, matching the rest of the HUD.

## Item 12: a sword and a two-handed weapon

### What it means today

The sword (M01) is already built and selectable in the campaign as a
hand weapon found in 2-1 (data/campaign.json foundMelee: 2-1 -> M01;
data/melee.json weapons.M01, one entry): a code-built foam sword
(buildSword, src/game/meleeView.ts lines 37-85): every part (pommel,
grip, guard, blade, tip) is matte foam in toy colours, data/melee.json
look, the strokes (STROKES) are three sweeps across the view
(low right to high left, back across, overhead), and MeleeView wraps it
in a swing group with an arm (src/weapons/arms.ts, ARM-01) and a blaster
dip. The look is the placeholder (no GLB, no hand-drawn foam), the name
is [Paul] in data, and the sword's look is not Paul's yet.

The two-handed weapon is not built. CONTENT-PLAN section 3.2 names three
melee weapons: Melee 1 (level 2-1), fast, light, combo hits, more charges;
Melee 2 (level 2-4), slow, big area, stagger bonus; Melee 3 (level 3-2),
charged slam. Only Melee 1 exists. melee.ts reads the active weapon's
numbers at module load (T.active, weapons[T.active], T.bash), so a
second weapon is a small amount of data plus a selector, not a new
system. data/melee.json is written as "weapons 2 and 3 are data plus
small code later" in its _note.

### Design: the sword

Paul draws the sword: a GLB built in code like the blasters (art
/melee/sword/build.py, Blender 5; parent code in art/blasters/ pattern),
with the swap from the placeholder code-built model to the real one
through the same path the blasters take (a `model` field in
data/melee.json and a loader in the view that falls back to the
code-built placeholder when no GLB is present). The look data (position,
rest, parts, dip) stays in data/melee.json, with the placeholder's
numbers replaced by Paul's. Names stay [Paul] until he writes them. The
pickup path (src/pickups/pickups.ts line 197 uses buildSword()) keeps
working: the pickup shows the real sword at world size through the same
loader.

Alternative (not recommended): keep the placeholder code-built sword
forever and skip the GLB. That leaves Paul's wishlist unmet; the art
budget already exists (every blaster is code-built).

### Design: the two-handed weapon

A new weapon M02, a two-handed foam axe/hammer, found in level 2-4
(foundMelee 2-4 -> M02; CONTENT-PLAN 3.2: slow, big area, stagger
bonus: the combo is fewer, bigger hits, longer swingTime, wider reach
and arc, knockback into stagger). Data: a new entry under weapons in
data/melee.json and a look block for the two-handed view (its own
parts: a bigger grip, a pommel at the bottom, the blade wider and two-hand
gripped). Code: the two-handed variant of the same view pattern, in the
same meleeView module (a second STROKES list and a second build function,
kept next to buildSword), two arms on a two-hand grip (ARM-01 has the
arm class and the ARMS data; the two-handed view reuses it with two
holds), and a third look in data. The melee system swaps to the weapon
the level found: foundMelee names the weapon, and the player's owned
set picks the newest (Melee 2 after Melee 1), not a separate switch UI.

The two-handed weapon also needs a way to be the active one when it is
found: melee.ts reads T.active at module load, so the design is
"found in a level -> the melee swaps to that weapon", not a selector.
The swap happens at the level start (applyStart, src/arena/extras.ts line
202), the same path the melee's sword pickup uses today.

Alternative (not recommended): a separate weapon-switch UI (a melee
wheel item). That adds a second wheel with no card for it, and the
level-found pattern is already the way hand weapons reach the player.

### Data

data/melee.json (new entry; sword's look is replaced in place by Paul):

```ts
weapons: {
  "M01": { name: "[Paul]", model: "/models/melee/sword.glb",  // from art/melee/sword/build.py
           hits: [ { damage: 1 }, { damage: 1 }, { damage: 2, stagger: true, knockback: 2 } ] },
  "M02": { name: "[Paul]", model: "/models/melee/twohanded.glb",
           hits: [ { damage: 2, stagger: true } ] },  // one or two big hits
},
```

plus a per-weapon section (not a global):

```ts
weapons: {
  "M02": {
    name: "[Paul]",
    look: { position: [...], rest: {...}, grip: {...}, handle: {...},
            blade: {...}, tip: {...}, dip: 0.28, twoHands: true },
    reach: 2.8, arcDeg: 100, swingTime: 0.6, comboWindow: 0.9,
    charges: 2, rechargeSeconds: 10, bash: { ... },  // slow, big area
  }
}
```

The look block is data, the strokes are data (or a second static list in
the view, like STROKES), and the hit numbers are per-weapon. The
per-weapon combos replace the shared reach/arc/swingTime/bash/charges/
rechargeSeconds/comboWindow the module reads today: one source, one
per-weapon block, plus a "weapons" map and a per-weapon active
selection in the level-found path.

data/campaign.json:

```ts
"foundMelee": { "2-1": "M01", "2-4": "M02" }
```

(no other changes; the levels that ship today do not use 2-4, the card
records the decision for the levels build later).

data/input.json: no change. melee stays on F.

## Cards

Card IDs: R4-1x. Order within the round is by dependency. Every card
names the files it owns and the small hook edits it may make. Files
that two cards would edit are listed as hooks in one card only.

### R4-10a: B07 fires further, and the ball leaves the map

Files it owns: data/darts.json (launcher type: speed, gravityScale,
drag), src/weapons/darts.ts (kill the round when the blast runs),
tests/weapons/b07.test.ts (the launcher kills its own round on the hit;
the flight numbers match the spec).

Hook edits: none (the blaster, the dart fields and the arm loop are
untouched).

Steps:
1. Change the launcher dart (speed 26, gravityScale 0.55, drag 0.12) and
   update the flight test (b07.test.ts test 1, which asserts speed < mega
   and gravityScale > mega, goes red by design: it is the bug's
   regression test: it now asserts speed is higher than the old 18 and
   gravityScale is lower than mega's 0.5).
2. In stepFlying (src/weapons/darts.ts), after the onExplosiveHit call
   (and the LIVE path returns early as today), kill the round's slot.
   In the test, a re-read of stats() after the blast shows flying 0.
3. Preflight, the dart test, the launcher test.

Tests: tests/weapons/b07.test.ts: the round's flight numbers match the
spec; a round that blasts leaves nothing in the world (no stuck,
resting or flying launcher dart); the rest are unchanged.

Depends on: nothing.

### R4-10b: the explosion is done again

Files it owns: data/explosion.json (the fx block, and the launcher
profile's burstChunks 14 to 18), data/sounds.json (the FX-explode synth),
src/render/blast-fx.ts (rewritten: the core flash, a ring, the pool),
src/render/blast-ring.ts (new, the expanding ring), tests/render/
blast-fx.test.ts (new, the flash and ring's curves), tests/weapons/
explosion.test.ts (updated chunks and caps).

Hook edits: src/weapons/explosion.ts (the blast sets the kick and counts
the ring against the pool), src/game/game.ts (the blast hook: the new
sound with the per-profile rate and volume, the camera kick on the
blast, and the kick decay); the two files are named as hook edits for
this card only.

Steps:
1. Rewrite data/explosion.json: the fx block (see Item 10) and the
   launcher's burstChunks.
2. Rewrite src/render/blast-fx.ts: one pooled slot per page, a small
   sharp core flash and the new ring in one module (or a ring module
   next to it), using the same pool pattern (maxLive 12) and the same
   fade-out data.
3. Update src/render/blast-curve.ts if the ring needs an ease (or
   leave it linear and note it).
4. src/game/game.ts: on the explosion hook, play FX-explode with the
   profile's soundRate and soundVolume; set the blast kick; the render
   loop decays it like melee.kick.
5. src/audio/audio.ts is not touched (the rate and volume ride on the
   play call's existing opts).
6. tests: the FX curve math (pure), the caps (pool reuses the oldest,
   as the flash did), the kick value, the launcher burst chunks.

Depends on: R4-10a (the burst chunk count and the shot's own blast path
share the darts.ts slot kill; this card changes the fx, not the dart).

### R4-11a: time slows on Q

Files it owns: data/input.json (the slowTime block; the dash re-key),
src/core/input.ts (a new "time" action: isDown/wasPressed/held),
src/core/wheel-time.ts (new, the pure slow-time state machine: is Held?,
fraction, release semantics), src/audio/audio.ts (setRate),
tests/core/input-time.test.ts (new), tests/audio/rate.test.ts (new, the
setRate multiplier with a fake engine).

Hook edits: src/game/game.ts (the w value from the time-slow state
machine instead of the shield's alone; suppress fire/reload/melee while
the wheel is held; call setRate per frame). The input.ts changes the
page's _actions list and the key bindings.

Steps:
1. Add the slowTime block and the wheel/dash re-key in data/input.json.
   Paul's call on where dash goes; this card ships it as ShiftRight for
   the keyboard and button 13 for the pad (flag in Risks).
2. src/core/input.ts: an "time" Action in the ACTIONS list, a held()
   read, and the release edge for the wheel.
3. src/core/wheel-time.ts: the pure machine. `held`, `fraction()`,
   `release()`; nothing else (no DOM, no three.js).
4. src/audio/audio.ts: setRate(rate) multiplies one-shot and loop rates.
5. src/game/game.ts: wire it. w = the slower of the wheel and the
   parry hit-stop (the wheel wins when both run); suppress the same
   inputs the finisher holds (fire, reload, melee, use, the vacuum, the
   finisher); setRate(fraction) per frame, reset to 1 on release; the
   player keeps movement.
6. Tests: the fraction, the edges, the rate multipliers, the movement
   suppression.

Depends on: nothing.

### R4-11b: the radial weapon wheel (UI + views)

Files it owns: src/ui/wheel.ts (new, the pure pick math), src/ui/
wheel-view.ts (new, the DOM overlay), src/render/side-view.ts (new, the
offscreen render of a blaster's side view), src/style.css (the wheel's
tokens), arena.html (the wheel overlay element), tests/ui/wheel.test.ts
(new, the pick math, the node order, the highlight), tests/ui/
side-view.test.ts (the render module's fallback: the image is set once
and the fail path is silent).

Hook edits: src/game/game.ts (show/hide the wheel on the time-slow state,
the mouse-aim suppression while the wheel is held, the wheel's own
select on release), src/weapons/loadout.ts (read each blaster's live
state: the wheel reads dartType, mag, reserve off the active blaster and
not the spec), data/input.json (the wheel block, if Paul prefers it in
data).

Steps:
1. src/ui/wheel.ts: the pure pick. Returns the index of the node nearest
   the pointer in angle, within the outer and inner radius of the wheel.
2. src/render/side-view.ts: given the model already loaded (an
   Object3D), render it once to a 256 x 192 canvas (side-on orthographic
   camera, front-on, no animation); cache per blaster id; return the
   CanvasImageSource.
3. src/ui/wheel-view.ts: the DOM overlay. The show/hide, the nodes
   (image, name, live rounds, hand badge), the highlight (scale +
   label), the active mark. Tokens in src/style.css.
4. arena.html: the wheel element (a single #wheel div), and the title
   hud hidden while the wheel runs (or kept, per Paul).
5. src/game/game.ts: on the time-slow machine's edges, show/hide the
   wheel, drive the pick, and call loadout.select(node) on release.
6. src/weapons/loadout.ts: expose the wheel's read path: readEach(i)
   returning { id, name, dartType, mag, reserve, magSize, reserveMax },
   or expose the getters for what the wheel needs.
7. Tests: the pick (answers for a known center, radius, angle, pointer),
   the node set (only owned blasters), the highlight, and the silent
   fallback when a side view fails.

Depends on: R4-11a (the time-slow state machine and the input action).

### R4-12a: the sword (Paul's look)

Files it owns: data/melee.json (M01's look block: the parts, the rest
placement, the dip, the parts of the look, the model field),
art/melee/sword/build.py (new, the GLB), src/game/meleeView.ts (the
loader: the model path from data, fallback to the placeholder
code-built sword, the pickup's path unchanged), tests/game/
melee-sword.test.ts (updated: the view shows the real sword when the
GLB is present, and falls back cleanly).

Hook edits: src/pickups/pickups.ts (line 197: the pickup shows the real
sword instead of the placeholder, through the same loader),
public/models/melee/sword.glb (new, generated by build.py).

Steps:
1. Paul's art brief for the sword (colours, parts, weight, dimensions,
   the strokes' shape if he wants them changed). This card does not
   invent the look; the [Paul] placeholder stays until he writes it.
2. art/melee/sword/build.py: the code build (the blaster pattern: Blender
   5, Blender axes, matte foam parts, GLB export with a name and
   parent, the renders directory with the turnaround views).
3. data/melee.json: the look block for M01 (Paul's numbers).
4. src/game/meleeView.ts: load the GLB at construction (like
   Viewmodel.load), falling back to buildSword when the GLB fails or is
   absent, so the placeholder path keeps working.
5. src/pickups/pickups.ts line 197: the pickup renders the same sword
   (through the same loader).
6. tests: the loader (GLB present, fallback), the pickup, the view
   still showing the rest.

Depends on: nothing.

### R4-12b: the two-handed weapon

Files it owns: data/melee.json (the M02 block: weapons.M02 and its
two-handed look block), data/campaign.json (foundMelee 2-4 -> M02),
src/game/melee.ts (per-weapon numbers: the active weapon in each level's
start, and the per-weapon bash/charges/swingTime/reach/arc),
src/game/campaign.ts (MELEE_IDS_KNOWN reads both, the find in the level
gives the weapon, nothing else), src/pickups/pickups.ts (the pickup
name), tests/game/melee-twohanded.test.ts (new), tests/game/melee.test.ts
(the M01 regression).

Hook edits: src/game/meleeView.ts (the two-handed look and a second
build path; the sword path is unchanged and keeps its [Paul] numbers),
src/game/game.ts (the level-start path sets the melee to the level's
found weapon), arena.html (nothing).

Steps:
1. Data: M02's numbers (slow, big area, stagger bonus: fewer hits,
   hits with knockback and stagger, wider reach/arc, longer swing,
   fewer charges), its look (two hands on a wide grip, the two-handed
   chest-level silhouette), and foundMelee 2-4 -> M02.
2. melee.ts: a per-weapon read (T.active is a level-start question,
   now answered by the level's melee owner). The bash, charges,
   rechargeSeconds, comboWindow, swingTime, reach, arcDeg, maxTargets,
   carveRadius, debrisMax, killDrop, and bash are all per weapon; the
   combo path is identical for both (one source, per-weapon numbers).
3. meleeView.ts: the two-handed look in data + the loader; when the
   melee is the two-handed weapon, the view has two arms on the grip,
   a deeper dip and a slower stroke (a second STROKES list, like the
   sword's, in the same module).
4. src/game/campaign.ts: foundMelee in the level gives the melee
   (the level's `melee` entry triggers the swap); MELEE_IDS_KNOWN
   gains M02.
5. src/game/game.ts: the level-start path swaps the melee the same way
   the sword does (applyStart); a found weapon replaces the sword's
   look (the player's melee is one weapon at a time; the choice is
   Paul's if he wants to keep both).
6. tests: the swap at level start, the per-weapon numbers (reach, arc,
   swing time, combo), the two-handed view (two arms, deeper dip), the
   pickup, and the regression on the sword.

Depends on: R4-12a (the sword's loader and the view file, so the
two-handed variant copies them; the JSON edit is serialized after 12a).

Summary of the dependency graph:

    R4-10a (data + darts) ----+
                              |--- R4-10b (fx rework)
    R4-11a (time slow) ------+--- R4-11b (wheel)
    R4-12a (sword) ------------- R4-12b (two-handed)

R4-10a and R4-11a and R4-12a are independent of each other. R4-10b
depends on R4-10a (same blast path, shared test fixtures). R4-11b
depends on R4-11a. R4-12b depends on R4-12a.

## Risks and open questions for Paul

1. Where does dash go? Q holds the wheel; dash's key moves off Q.
   Proposed: keyboard ShiftRight, pad button 13 (right shoulder). This
   is your call: the wishlist names the wheel's key, not the dash's.
2. Which weapon does the melee fight with when both is found? The plan
   is "the newest found wins" (M02 in 2-4 replaces M01). If you want
   the player to choose, or to carry both, that is a bigger card.
3. Names and looks, all [Paul]: the sword's look (art + data), the
   two-handed look, the rounds' display names, the wheel layout and
   the dash re-key. The placeholder numbers in the cards are mine,
   to be replaced by yours.
4. The wheel is DOM, not 3D. It looks like the HUD, not like the
   blasters in the view. If you want a three.js wheel, that is a
   bigger card.
5. The wheel shows owned blasters only. If a campaign grants a blaster
   mid-level, the wheel updates at the next level start.
6. The side views render at load (each blaster once, one small offscreen
   scene). This is a modest boot cost the range page does not share.
   Say the word if you want the committed PNGs instead.

## What this plan does not change

- The AI, physics, Foamer system, the shield, the vacuum, the finisher,
  the range pages' feel.
- Items 1 to 9 and items 13 to 15 (the lead and the other planner own
  those).
- The sword's art, the two-handed look, round names and the wheel's look:
  Paul's to draw. This plan only picks the wiring and the data.
