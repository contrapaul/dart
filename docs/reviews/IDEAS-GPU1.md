# DART review: ideas (GPU1)

A game designer and engineer's read of the repo as of this review. The game is the
player loop and the Map Builder ("the Map Builder"), its level sharing, menus and
onboarding. Paul writes names, story, characters and looks; I mark those `[Paul]`.

## 1. What I read

- `AGENTS.md`, `CLAUDE.md` (short), `PLAN.md` lines 18-149, 151-189, 250-275, 631-711
  (vision, blasters, story, phase 3-4 tasks, open questions). Skipped the rest of
  PLAN.md (330 KB).
- `HANDOFF.md` lines 1-100 and `grep '^### '` for late builds. Skipped the rest.
- `docs/plan/WISHLIST.md` (editor round 3, Paul's words) and `docs/plan/WISHLIST-R4.md`
  (Paul's 15 items, round 4).
- Data: `data/blasters.json` (partially, B01-B08), `data/melee.json`, `data/campaign.json`,
  `data/pickups.json`, `data/difficulty.json`, parts of `data/foamers.json`
  (base spec + F01/F02/F05/F03/F04/F07/F09/F08/F06/F10/F11/F12/F13/F14 type blocks).
  Skipped: `data/sounds.json`, `data/foamer-rigs.json` (large), all other data files.
- Code: `src/menu/title.ts`, `src/menu/levels-page.ts`, `src/game/my-levels.ts`,
  `src/game/ui.ts`, `src/game/game.ts` (head), `src/level/format.ts` (head),
  `src/editor/files.ts`, `src/ui/hud.ts` (head), `src/menu/level-list.ts` (via imports).
  Skipped: most of `src/editor/main.ts` (3400 lines, skimmed by size),
  `src/voxel/debris.ts` (known `Math.random`, noted in HANDOFF).

## 2. Where the game stands

Strong: combat reads well, the game loop is real (HUD, melee, shield, vacuum,
finishers, explosions, destruction), the Map Builder is deep (prims, triggers,
blueprints, saved assets, tuning), and the pipeline is honest (tests + smoke
checks, CI, deploy). The biggest hold-back is that the game is almost
entirely a sandbox: `data/campaign.json` has `ready: false`, levels are "test
fixtures", the campaign is greyed out in menus, and the story, acts and level
list are all `[Paul]`. The second is level sharing: students can export and
import a level file but there is no in-game way to show, find or discuss a
level, and no per-level feedback (likes, plays, a picture) beyond an export.
Performance looks OK (QA-01 passed 60 fps) but that was the sandbox, not the
act files. Net: a strong toy and a deep editor with no front door yet.

## 3. Ideas

### 1. A front door that does not depend on Paul's story
Title slots: Make a level, Play a level, and a "Play (sandbox)" for the
existing demo arena. Once `ready` flips, New game and Continue replace the sandbox.
Evidence: `data/campaign.json` line 3 (`ready: false`, "the levels in order no
longer ship (they are test fixtures)"), `src/menu/title.ts` (`NOT_READY`,
greyed slot), `src/menu/levels-page.ts` (shipped list is empty).
Build: wire the Levels page's list with an empty-state that says "No levels
yet. Make one in the Map Builder." so a newcomer lands on a working path; keep
the sandbox as an explicit button, not the default. No new assets.
Size: S. Risk: it might read as hollow; cheapest test is a child who has never
seen the game clicking through and saying what they wanted to do.

### 2. Level cards: picture, name, author, duration, a goal
A level card once chosen shows a generated thumbnail (from the editor's own
picture), a target time, a difficulty tag, a goal line, and the author. Today
the detail pane shows a picture, a name and an author only.
Evidence: `src/menu/levels-page.ts` (drawDetail), `src/level/format.ts`
(`LevelMeta` has targetSeconds, accent, author, no goal), `src/editor/files.ts`
(picture travels with export).
Build: add `goal` and `difficulty` to `LevelMeta` (optional, [Paul]-written
text; an empty value hides), a small duration estimate from targetSeconds, and
a thumbnail in the store. Storage stays in localStorage.
Size: M. Risk: the card may be too thin to be a reason to replay; cheapest
test is a 5 minute classroom pass: "Play this" before and after.

### 3. A "play this level once more" loop: replay, best time, finishers
The Levels page lists levels but never tells you whether you beat them. Add a
best-time and finish count in localStorage, and a "Play again" on the
level-complete panel that does not require leaving the page.
Evidence: `src/game/ui.ts` (level-complete panel with only Play again),
`src/game/campaign.ts` (save system only).
Build: a per-level record in the same store pattern as campaign.json; a time
best in the level-complete panel and on the Levels page row.
Size: S/M. Risk: time-best needs a fair way to handle "restart"; cheapest
test is a two-person playtest: one plays, the other says if it felt
replayable.

### 4. An onboarding path in the game, not only the editor Help panel
The Map Builder has a Help button and the title menu has links, but the arena
has no first-time guidance. A short, skippable walkthrough: "aim", "shoot",
"melee a staggered Foamer", "use the shield", "finishers spray health".
Evidence: `src/game/ui.ts` (pause/settings but no tutorial),
`src/editor/help.ts` (editor-only help). `src/menu/title.ts`.
Build: a small `src/game/onboarding.ts` that shows a step, advances on a
trigger, persists "done" in localStorage. 8 to 10 sentences, aimed at 10-year
olds, no sound required.
Size: M. Risk: skippable but not ignored; cheapest test is 3 children with
no time limit and no tutorial, then with it.

### 5. Sound identity: one short pack per blaster, and a "pop" per kit
Sounds live in `data/sounds.json`, synthesized; distinct blasters, Foamer
classes and finishers should carry distinct voices, and the game currently
has only one finisher voice and a "pop" per event.
Evidence: `src/audio/game-sounds.ts` (297 lines), `src/game/finisher.ts`,
HANDOFF logs about sound recordings being in the game.
Build: a `[Paul]`-authored short bark set, three to five per class, routed by
blaster id and a single finisher voice. Reuse the existing synth, no new code
framework.
Size: M. Risk: it can crowd the audio mix on a school laptop; cheapest
test is the sound design playback in the game with headphones.

### 6. The Map Builder: a "view" before the "playtest"
Quick playtest (Tab) is great, but a student exporting a level has no way to
preview it statically. Add a "picture" step: one in-engine shot at the start
camera, saved with the export (as a `picture` in the level file, like
`skyImageDataUrl`).
Evidence: `src/editor/play.ts`, `src/editor/files.ts` (picture travels with
export), `src/editor/main.ts` (playtest frame).
Build: a `src/editor/picture.ts` that renders one frame at the start spot
with no UI, compresses to JPEG, writes into the export.
Size: S. Risk: the picture can outlive the editor; cheapest test is one
built-in level with a picture in the Levels page.

### 7. Sharing a level in a field: a share link that is a file, not a service
Students may want to send their level to a friend or teacher without a
server. A share button that copies an inline file (a short JSON + picture
in a text box) to the clipboard, with an import path already present in
`src/game/my-levels.ts`.
Evidence: `src/game/my-levels.ts` (file import, no share), `src/editor/files.ts`
(export), `src/menu/levels-page.ts` (no share).
Build: `src/editor/share.ts`, a base64 or JSON-in-a-textbox payload, with a
"paste a level file" button on the Levels page that reuses `storeLevelFile`.
Size: M. Risk: file size can blow up with high-res pictures; cheapest test is
one classroom pass: teacher shares, students import, all succeed.

### 8. Foamers that feel like a game, not a roster: one signature move each
Every Foamer has attacks and parts, but no single highlight one can
remember. F01 is fodder, F05 is a charger, F09 is a walker, etc. Add one
dramatic, loudly telegraphed, fun signature move per type that the darts
cannot fully cancel: an F01 "poof" (it pops in half), an F05 shockwave, an
F13 revive. Leave [Paul] for the names.
Evidence: `src/foamers/*.ts` (charge, leap, homing, etc.),
`data/foamers.json` (attacks, `needs`), `src/ai/director.ts` (token pools).
Build: data-only additions to each attack spec plus a new `signature` key, a
small new behavior module, and a test per type.
Size: L. Risk: it can break the boss rhythm the design is chasing; cheapest
test is a single-Foamer sandbox level.

### 9. The blaster wheel: zoom, list, and held-mod in a single gesture
Q slows time and brings a radial wheel; the wheel shows blasters, rounds and
side-view. Missing: a single quick action to zoom the Shrike, to hold the
barrels on a mod, or to pick the exact muzzle, without the wheel.
Evidence: `src/ui/wheel.ts`, `src/ui/wheel-view.ts`, `src/game/zoom.ts`,
`src/core/wheel-time.ts`. Data `data/input.json`.
Build: a wheel item that toggles the Shrike's zoom share, plus a hold mode
for the mod. No new data file.
Size: M. Risk: Q is already a strong gesture; cheapest test is a
"five darts in a row, then zoom, then reload" classroom drill.

### 10. A level goal beyond "clear the arena"
The arenas have waves and locks; there is no finisher goal, no damage gag,
no "finish the boss in under a minute", no "hit all the doors". The
level-complete panel is a clean end but not a goal.
Evidence: `src/game/ui.ts` (level-complete panel), `src/level/triggers.ts`,
`src/level/arena.ts`.
Build: a `goal` field on the arena, a small `src/game/goal.ts` that shows
progress on the HUD (e.g. doors opened, parts popped, time).
Size: M. Risk: a goal can feel bolted on; cheapest test is a single-act
level with a "open 3 doors" goal.

### 11. Finishers should feel like a game mechanic, not a sound
A staggered Foamer wants a finisher, and a melee combo. Today the finisher
is a short squeeze. Make the stagger state visual (a pulsing glow, an
outline, a wobble), and give the finisher its own sound, its own combo and
its own spray.
Evidence: `src/game/finisher.ts`, `src/game/melee.ts`, `src/foamers/foamer.ts`.
Size: S/M. Risk: stagger state must stay readable at 60 fps; cheapest test is
a 20-target drill.

### 12. Performance honesty: a real "low" preset that is visibly different
`data/render.json` has presets, but it is not checked that the low preset
stays at 60 fps on a base laptop with 10 Foamers and 100 pieces.
Evidence: `src/render/quality.ts`, `data/render.json`, HANDOFF notes on
performance QA.
Build: a tiny headless perf harness that reports fps/frame-time at
10-Foamer load, and the numbers shown in the Levels page.
Size: S/M. Risk: it bakes in today's sandbox numbers; cheapest test is one
person on a school laptop with the numbers on screen.

### 13. A "map maker's notebook": a notes page inside the Map Builder
Beginners want to share why they built what they built. A small, local-only
notes panel and a `howto` flag, with the whole history of the editor's
changes per level, saved in the level file.
Evidence: `src/editor/problems.ts`, `src/editor/help.ts`, `src/editor/store.ts`.
Size: S/M. Risk: students may fill it with private names; cheapest test is a
classroom pass, and the answer should be "local only" by default.

### 14. The "level that is not an arena" option
Everything in the editor is an arena (lock, waves, rifts). A student might
want a level where the goal is a collectible, a door, a bridge walk, or a
single long corridor. A `goal` tag and a `noLock` mode on the arena
would make the Map Builder a real level-making tool.
Evidence: `src/editor/arena-formulas.ts`, `src/level/arena.ts`,
`src/level/arena-to-triggers.ts`. HANDOFF: "`noLock` wave 1 delay" and
"startsWithHealthShare" are noted as unsupported.
Build: a `goal` in the arena spec (`collect`, `walk`, `fight`), a `noLock`
flag, a `goalProgress` HUD element, and a settings panel.
Size: M/L. Risk: it can unbalance the boss arena design; cheapest test is
one 5-minute corridor level made by a child.

## 4. My top three

1. The front door (idea 1) plus the level cards (idea 2): these unlock
   everything else, because a game that cannot ship a level has nothing
   to play, nothing to replay and nothing to share. They are both small.
2. Level cards and replay loop (ideas 2 and 3, plus a picture): a game that
   cannot tell the player they beat it feels like an app, not an arena.
3. The onboarding path (idea 4): the game has a Help button and a 3400-line
   Map Builder but no first-time game walkthrough. A 10-year-old who
   finishes the Map Builder wants to know what it is for.

## 5. What I would stop or cut

- The sandbox-as-default in the title menu (idea 1). Stop letting it be
  the first thing a newcomer sees; make it an explicit adult/sandbox option.
- If a level cannot be played once it is exported (broken import), the
  export should fail at the share button, not in the Levels page. That is a
  gate, not a cut.
- The `Math.random` call in `src/voxel/debris.ts` (noted in HANDOFF as
  cosmetic). If the debris is cosmetic, either use the seed or drop the
  random-looking speeds for a deterministic jitter.
- The duplicate "range" docs and any unused range-related UI once the
  Map Builder is the weapon tuning page. Already removed (MENU-01) but the
  title menu still treats the demo as a real door.
- One bold cut: the demo arena shipped as a menu entry before any real
  act. Cut it from the front door, keep it in the sandbox.
