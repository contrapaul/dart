# DART ideas review (GPU0)

## 1. What I read

Read: AGENTS.md, CLAUDE.md, PLAN.md lines 18-149, 151-189, 250-275, 631-711;
HANDOFF.md lines 1-100 and the `### ` headings; docs/plan/WISHLIST.md and
WISHLIST-R4.md; data/blasters.json, data/melee.json, data/pickups.json,
data/difficulty.json, data/campaign.json, data/spawn.json, parts of
data/foamers.json (base and F01/F02/F05/F03/F04/F09 etc., lines ~3-340),
data/sounds.json only at the header and the note lines. Source: src/menu/title.ts,
src/menu/levels-page.ts, src/game/campaign.ts, src/game/game.ts (grep), src/arena/extras.ts (grep and lines 680-760),
src/level/format.ts, src/level/keys.ts, src/editor/files.ts, src/editor/help.ts (grep), src/core/settings.ts (grep),
src/ui/menus.ts (grep), src/audio/audio.ts (grep), src/weapons/darts.ts (grep).

Skipped: data/sounds.json whole, data/foamer-rigs.json, any file over 60 KB
(editor/main.ts, editor/view.ts, foamers.json whole, PLAN.md and HANDOFF.md whole).
Docs and code disagree in one visible place: HANDOFF says "The range, the
sandbox and the test course are gone" (MENU-01, 2026-11-29) but PLAN.md section 14
and the GAME-10 notes still talk about tuning "on the range". Code wins: the range is gone.

## 2. Where the game stands

Strong: the combat core is real and deep. 8 blasters with mods, a Foamer roster
to F14 with part-by-part damage, physics destruction, spawn portals, timed
hazards, a shield/melee kit, a level format, a level editor with quick playtest,
and a campaign save system. Sessions by many agents have kept it merging.
Biggest holdback: there is no story, no locked-in player loop, and no reason to
come back. The campaign is `ready: false` (data/campaign.json), Act 1 levels are
test fixtures (1-1 is "just the Pit"), the menu greys New game out, difficulty is
settable but barely wired into play, and nothing measures or shows time, score,
or finish info beyond a timer on the complete screen. Mechanics outrun the game.

## 3. Ideas

### 1. A finish screen with a score and a reason to replay
The complete screen shows level name and time (src/arena/extras.ts lines ~695-710,
formatTime in src/game/campaign.ts line 408). There is no score, no finisher/
close-kill count, no darts-left or walls-broken, no best time kept anywhere.
A kid who clears a level learns nothing about how they did.
Build: a small stats module in src/game/ that collects time, pops, finishers,
kills and health left per run, stored in localStorage per level id (pure,
headless, like campaign.ts), shown on the complete panel, with "New best!" when
beaten. Reuse the complete panel, do not add a new screen.
Size: M. Risk: scope creep into a leaderboard; keep it local and per-browser.
Check: play one level, see the panel, restart, see best time.

### 2. Finisher and pop feedback is big but unreadable on the score-less page
src/game/finisher.ts and data/pickups.json (the health blob spray) are the
satisfying moments, but nothing else marks them: no "Pop!", no counter, no
combo feedback. On a school laptop with small audio the player misses the rhythm.
Build: a small toast/counter in src/game/ui.ts (HUD) that flashes finishers fast
("Pop x3"), plus one voice bark per solo finisher. Sound id already exists in
sounds.json for the pop.
Size: S. Risk: HUD clutter; keep it one line, fading.
Check: finisher a Foamer, read the toast, then a normal kill, see no toast.

### 3. Wire the missing sounds and the missing loops
data/sounds.json notes that B06-spin loops and the per-dart whistler have no
code (its header says "wiring belongs to the review"); src/audio/game-sounds.ts
loops only B04-rev-loop today (header, AUD-01, game-sounds.ts line ~85). The
sound design is outrunning the wiring.
Build: add two cases to the loop table in src/audio/game-sounds.ts, read the
loop ids from data/sounds.json, and make the whistler a short jittered voice
graph per dart in src/weapons/darts.ts on spawn.
Size: S. Risk: audio clutter; keep the whistler capped (maxVoices already exists).
Check: fire B06 and B05, hear the loop and the whistler, then quit the tab.

### 4. The onboarding story: a first level that teaches with danger
Paul's own rule: Act 1 hazards must be able to kill the player (PLAN.md Q19 and
ENV-04). Today Act 1 is "just the Pit" and there is no tutorial, no hint, no
instruction that darts, shield and melee exist. src/menu/title.ts shows a greyed
New game until the campaign is ready, so a new player meets a dead menu.
Build: keep the greyed-out slot but add a "Try the Pit" button that starts
level 1-1-pit with a one-screen hint card (plain short sentences, [Paul: words])
showing the keys: mouse look, 1-8 blasters, E melee, Q wheel, shield. Reuse the
editor's Help panel style (src/editor/help.ts) as the pattern.
Size: M (mostly copy). Risk: [Paul] owns words; do not invent story text.
Check: open the Pit from the menu, read the card, close it, play.

### 5. The campaign save exists but is not playable end to end
src/game/campaign.ts tracks blasters found per level (found, startBlasters) and
src/menu/title.ts greys New game until ready. data/campaign.json ready is false.
The loop is built but never exercised: no finished Act 1, no save test in a real
session, no Continue flow seen.
Build: Paul flips ready once Act 1 ships; then write one headless test that plays
1-1-pit to the exit, writes the save, and Continues it back. [Paul] owns the
level order.
Size: M. Risk: premature; do after Act 1 levels exist.
Check: play to exit, reload the title, Continue resumes.

### 6. Level sharing: export exists, but there is no shareable unit
src/editor/files.ts exports `<name>.dart.json` and imports a file; src/menu/levels-page.ts
imports a user file via a file input. There is no link, no "copy code", no QR.
Students will export a file and cannot send it to a friend or a colleague except
by drip-feeding a file by email.
Build: add a "Copy level link" button that encodes the level JSON into a URL
fragment (no server, localStorage-free), with a "Import link" path in the Levels
page. Reuse readLevelFile for validation. Cap fragment length; fall back to
download when too long.
Size: M. Risk: URL length limits (~8 KB in some browsers); test the cap.
Check: export a small level, paste the link into a fresh tab, validate and play.

### 7. A level editor help and example gallery beyond Help
src/editor/help.ts holds the keys and placing text. There is no "try one we made"
gallery of good student levels in the game, no sample-of-a-good-level, no
example built with the intended techniques (shell, crate, rift wave, hazard).
Build: 3-5 example levels (new data/levels/ files, [Paul: names and story]),
wired into the Levels page as "Examples" above the shipped list, reusing the
existing levelEntries list.
Size: M. Risk: needs Paul's level names and story; do not invent.
Check: Levels page lists examples, Play opens one, no server fetch.

### 8. Foamer count is capped but the editor has no per-level enemy budget
HANDOFF R4-02: placed Foamers past the spawner max never spawn, and one waits
for a trigger the sight-woken never gets (src/level/placed.ts). data/editor.json
limits prims and Foamers, but there is no warning in the editor when a level
asks for 40 Foamers and the cap is 12.
Build: a Problems-list check in the editor (src/editor/problems.ts) that flags
"N placed Foamers, cap is M" with the level-wide warning, and an editor canvas
marker that tints over-cap markers. Reuse the existing Problems list UI.
Size: S. Risk: false positives for legit delayed spawning.
Check: place 13 Foamers, see the red line, place 5, see it clear.

### 9. Blaster wheel and melee are wired but hidden in one model
src/ui/wheel.ts (radial weapon wheel), src/game/zoom.ts, src/game/melee.ts
all exist but are scattered across UI and game modules. There is no test that
holds the whole interaction in the loop the way the R4-11 wheel item suggests,
and the melee view (src/game/meleeView.ts) quietly shows the [Paul] placeholder
look with no second-hand weapon yet.
Build: one shared src/game/loadout-flow test that fires, zooms, melee-swings and
blocks the wheel in sequence, with the slow-time (Q) path from WISHLIST-R4 item 11.
Size: M. Risk: Q slow-time is a new feature, not in the code yet.
Check: hold Q, wheel shows blasters, pick one, slow time ends, shot fires.

### 10. Hazards damage the player but the player feedback is weak
ENV-04 added a crushing toy press that kills (PLAN Q19), but it reads the damage
through the same health bar as everything; no distinct "hazard" hit flash, no
sound distinct from Foamer hits, and the player cannot tell a vent from a Foamer
itself. src/level/presses.ts and src/level/hazards.ts.
Build: a distinct hazard-hit flash/sound in src/game/game.ts (tinted vignette +
one hazard sfx id), capped per press. [Paul] owns the look.
Size: S. Risk: clutter; keep the flash small and short.
Check: step into the press, feel distinct flash and sound.

### 11. Settings panel: three presets exist but nothing is written back
data/difficulty.json has four presets; src/core/settings.ts reads them and
src/ui/menus.ts draws them; src/game/game.ts line 213 reads parryWindowScale
from the chosen preset but the damage-taken half (story 0.5, normal 1.0, hard
1.5, fury 2.0) is never wired, only parry window.
Build: read damageTaken in src/game/game.ts where the Foamer damage lands, and
add a line to the settings panel showing the active damage.
Size: S. Risk: parry-only wiring may be intentional; ask Paul first.
Check: switch to Hard, take one shot, health drops the hard amount.

### 12. Editor tuning: the reset button is a layout bug (already R4-01)
WISHLIST-R4 item 1: the reset button pops up and pushes the number box left in
all tuning panels. src/editor/tuning-panel.ts and src/editor/tuning-fields.ts.
Build already planned (R4-01); the real gap is that tuning can be exported and
committed (src/editor/main.ts export) but there is no tool to apply that file
into data/ (build-time import). There is a tuning.json under src/core/tuning.ts
and a browser override, but the browser-side export (WISHLIST item 14) builds a
file Paul has to commit by hand.
Build: a small apply script in tools/ that merges tuning.json into data/*.json and
rejects unknown keys, with a check that fails if data/ drifts from shipped defaults.
Size: M. Risk: drift between the browser override and the repo; keep localStorage
overrides on top.
Check: Paul tunes a number in the editor, exports, runs the tool, see the data/
change, rebuild, play, feel the new number.

### 13. Big bold: an opt-in local "gallery of levels", not a server
Students export a level file. Today there is nowhere for them to see other
student levels and nowhere to publish one into the repo. A small in-browser
gallery over localStorage with a "copy as link" is rich enough; a server would
be overreach at this stage.
Build: src/menu/levels-page.ts already lists shipped and made-here levels. Add a
third group "From links" that parses the copied link (reuse idea 6), sorts by
recent, and offers Play + Open in the Map Builder. Show the author name, capped
at 6 ms, with a clear "trust the level?" prompt before playing.
Size: L. Risk: running untrusted JSON that might try to load remote images, so
the import path must be locked to what already validates.
Check: load three links, two of which are bad files, confirm rejection.

### 14. Small: remove the `[Paul]` placeholders in copy and leave them in place
Paul's story and names are still placeholders everywhere: campaign.json ("Act 1
only for now"), melee.json ("[Paul]"), level names in data/levels/ (r5-ring etc.),
and the camera help panel names. Game feels like a stub. The fix is not to
invent the names but to keep the placeholders visible to Paul as a checklist.
Build: a docs/paul-checklist.md listing every [Paul] in the repo (grep), so one
session can pass Paul's words through the codebase in one pass.
Size: S. Risk: none.
Check: grep -rn "\[Paul\]" ., counts, all in the checklist.

## 4. My top three

1. Finish screen with stats and best time (idea 1). Everything else stacks on
   feedback. A scoreless arena is the single biggest reason a kid plays once.
2. Onboarding path to a playable Pit (idea 4). Today a new kid meets a greyed
   New game. One button, one hint card, one level, the player is in the game.
3. Wire the missing sounds (idea 3) and finishers toast (idea 2). Both are
   day's work and the sound and the feedback are the fun.

## 5. What I would stop or cut

- The README and docs/build documentation carry stale "range" references;
  the range is gone. Cleaning these up is a doc task, not code.
- data/difficulty.json presets are under-wired: wiring damageTaken is a day's
  work but the partial wiring is a landmine if anyone tunes parry and assumes
  damage is also tuned. Paul should either tune both ends or remove the preset.
- The campaign save is built and untested; shipping a ready:false menu that
  shows the loop is not a bug, but shipping ready:true before Act 1 exists
  would be. Do not flip the flag early.
