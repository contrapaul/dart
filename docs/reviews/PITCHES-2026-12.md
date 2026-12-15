# Pitches: how to improve the game (2026-12-16)

Two V100s (Inkling-2-Mini on each) reviewed the repo separately on the same
brief: `IDEAS-GPU0.md` and `IDEAS-GPU1.md`, 14 ideas each. Claude Opus 5.5
checked their claims against the code and wrote these. Nothing here is
decided. Sizes: S about a day, M about a week, L more.

Both reached the same view: the fighting and the Map Builder are strong,
but a player has no way in, no measure of how they did and no reason to
come back.

## 1. The result card (S to M). Both V100s; GPU0's first choice

Finish a level and see your time against the maker's target, your best time,
and a few counts worth chasing: finishers, parries, health left. "New best"
when you beat it. The Levels page shows your best beside each level.

- Today: the time shows in the campaign only, and the campaign is off. A
  sample or student level ends with "Level complete" and Play again
  (`src/arena/extras.ts` showComplete). No best time is kept anywhere.
- Build: one pure stats module, a record per level in the browser, the
  panel that exists. A changed level must not keep its old best time.
- Cheapest test: time and best time only. Do players press Play again?

## 2. Level links (M). Both V100s

A Copy link button. A friend opens it and plays the level: no file, account
or server. The level is packed inside the link itself.

- Today: sharing means exporting a `.dart.json` file and importing it.
- Measured: the three sample levels pack into 2,280 to 2,564 characters.
- Limits: levels with imported models, textures or sky pictures will not
  fit and stay as files. Some chat apps cut long links. The packed level goes
  after the `#`, so it is not sent to the site's server.
- Every link goes through the level checker before it plays.
- Cheapest test: send a packed sample through the apps the students use.

## 3. The first five minutes (S, then M). Both V100s; GPU0's second choice

S: a controls card on the loading screen and in the pause menu. M: a short
training level that teaches one thing at a time: shoot, dash, block, parry,
finish.

- Today: the player pages list no controls at all. The only key list is in
  the Map Builder's Help. New game is greyed out, so Levels is the way in.
- Build: the card from `data/input.json`. The level in the Map Builder, with
  zones, doors and messages that exist; "has parried" needs a new trigger
  condition. Words are Paul's.
- Cheapest test: the card alone, with someone who has never played.

## 4. Beat my level (M, after 1 and 2). Claude's combination

The link also carries the maker's own time. Open it and the card says what to
beat. Students making levels for each other becomes the reason to return.

- The maker must finish the level before sharing a time, which also proves
  it can be finished.
- Times can be faked by editing a link. Fine between friends; not a
  leaderboard.

## 5. Levels with other goals (M). GPU1, reworked

Goals a maker can choose: survive for a time, collect things, reach the exit
before the clock runs out. Shown on the HUD.

- Today: GPU1 said every level must be an arena. Not so: triggers already
  allow others. What is missing is a goal the player can see, and a timer
  or count that can win or lose.
- Survive is the best first one: it gives 14 Foamers and 9 blasters
  somewhere to be used without new content. The live Foamer cap holds.
- Cheapest test: a survive level in the Yard.

## 6. Small fixes to the feel (S). GPU0

- The precision dart's whistle and the spin-up sounds are in
  `data/sounds.json`, but their notes say nothing plays them.
- A different flash and sound when a hazard hurts you, so it is not
  mistaken for a Foamer's hit.
- Not from either V100: there is no music at all, only an empty channel for
  it. Paul's direction is pop-punk and metal lite (Q7).

## Suggested order

1, the controls card from 3, 2, 4. Then choose between 5 and the training
level. The campaign stays Paul's call: the four old Act 1 levels, now test
fixtures, add up to 44.5 minutes at their own target times and could be
reopened as raw material.

## Left out, and why

| Idea | From | Why |
|---|---|---|
| Wire up damage taken | GPU0 | Already works: `src/game/game.ts` line 210 |
| Slow time on Q | GPU0 | Already built: `src/core/wheel-time.ts` |
| Tool to apply tuning | GPU0 | Committing `data/tuning.json` already does it |
| Level list is empty, demo in the menu | GPU1 | Three samples ship; the menu has no demo |
| Stagger glow and wobble | GPU1 | Already built (GAME-07) |
| Level picture | GPU1 | Saved levels have one already; exports do not |
| Signature move per Foamer | GPU1 | Large, and most already have one |
| Zoom and mods on the wheel | GPU1 | Zoom has its own key; adds load to Q |
| Maker's notebook | GPU1 | Little gain, and invites names into files |
| Gallery of shared levels | GPU0 | Wait to see if links get used |
