// The arena page (LVL-01 stage 3): plays the level `?level=` names (GAME-10b)
// with the whole game around it. The game (renderer, blasters, darts, carving,
// debris, falling pieces, Foamers on the level AI, health, HUD, pause menu,
// settings, sounds, the loop) lives in src/game/
// (ENG-13); this page is its level file, the arena's own extras in
// src/arena/extras.ts, and nothing else.
// First import on purpose: a boot that fails says so on the overlay.
import "../core/boot-errors";
import { validateLevel } from "../level/validate";
import { createGame } from "../game/game";
import type { ArenaBuilt } from "./extras";
import type { Level } from "../level/format";
import { chosenLevel, loadLocalLevel } from "./levels";
import { campaignMode, entryState, readSave, type CampaignState } from "../game/campaign";
import { showLoading } from "../menu/loading";
import { drawControls } from "../ui/controls";
import { parseStart } from "../editor/play";

const status = document.querySelector<HTMLParagraphElement>("#status")!;

// ED-01: `?level=local:<key>` reads the level the player saved in this
// browser before anything else looks at it, so the campaign's own entry
// state and the level itself both come from it. A store that refuses, or a
// key holding nothing, is the page's error: the message goes on the status
// line and no level starts, the same as a level the validator refuses.
const loadError = await loadLocalLevel(location.search);
// GAME-10b and MENU-01: the level `?level=` names. None, or one the page
// does not have, is the page's error: no level starts.
const chosen = chosenLevel();
if (loadError) {
  status.textContent = `Cannot play ${new URLSearchParams(location.search).get("level")}: ${loadError}`;
} else if (!chosen) {
  const asked = new URLSearchParams(location.search).get("level");
  status.textContent = asked ? `No level called ${asked}.` : "No level chosen.";
} else {
  showLoading(chosen.level);
  drawControls();
  // A level with errors does not load: the page shows the list (BLOCKOUT 5).
  const report = validateLevel(chosen.level);
  if (report.errors.length) status.textContent = "This level has errors: " + report.errors.join("; ");
  else await run(chosen);
}

async function run(chosen: { level: Level; name: string }) {
  // extras.ts picks its level when it is evaluated, so it is imported only
  // now that the stored level is in place (a static import ran first and
  // played the Pit; found in the ED-02 review).
  const { arenaExtras, buildArena, setStartOverride } = await import("./extras");
  // ED-09: a run started from the editor may name where it begins (Shift+P).
  // It is set before the level is built, and it changes nothing in the file.
  setStartOverride(parseStart(location.search));
  const LEVEL = chosen.level;
  // LVL-05: `&campaign` plays the level in the campaign, so the loadout owns
  // only what the campaign gives by the level's start. Without it a level's
  // own `start` block decides what the player owns.
  const campaign = campaignMode(location.search);
  // LVL-05 stage 2: the state the level begins with. A save that names this
  // level is what the player carried in; anything else begins the level from
  // the order's own start set.
  const entry: CampaignState | null = campaign ? entryState(chosen.name, readSave()) : null;
  const startBlasters = entry
    ? entry.blasters.map((b) => b.id)
    : LEVEL.start?.blasters;

  let runner: ReturnType<typeof arenaExtras>["runner"] | undefined;
  const game = await createGame<ArenaBuilt>({
    // The Pit is 34 m across with a 26 m corridor: the test course's fog and
    // shadow box would hide its far end, so both are pushed out here only.
    scene: { fog: [40, 130], shadowRadius: 40, shadowMap: 2048 },

    build: buildArena,

    // LVL-05: the campaign's start set (undefined on the test page).
    startBlasters,

    configure(g) {
      const extras = arenaExtras(g, { campaign, entry });
      runner = extras.runner;
      return extras.hooks;
    },
  });

  // Dev-only hook for the automated checks in the browser pane.
  if (import.meta.env.DEV) Object.assign(window, {
    __arena: {
      camera: game.camera, player: game.player, voxels: game.voxels,
      voxelMesh: game.voxelMesh, debris: game.debris, pieces: game.pieces,
      darts: game.darts, loadout: game.loadout, impacts: game.impacts,
      foamers: game.foamers, health: game.health, loop: game.loop, renderer: game.renderer,
      runner, built: game.built.level,
    },
  });
}
