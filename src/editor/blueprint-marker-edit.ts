// BP-14 (docs/plan/PLAN-BLUEPRINTS.md section 6): markers placed in the
// plan. One tool (M) with a kind picker: the start, the exit, a spawn point,
// a Foamer, a pickup or a zone, on the active floor, from the same factories
// the 3D palette uses. A drag from the click sets the facing of the start and
// a Foamer. Moving and deleting markers is the tab's own select tool.
import editorData from "../../data/editor.json";
import type { Pickup, Vec3 } from "../level/format";
import type { P2 } from "./blueprint-camera";
import type { PlanTool, ToolEnv } from "./blueprint-tab";
import { AMMO_TYPES, MARKERS, RIGS, makeFoamer, makePickup, makeSpawn, makeZone } from "./parts";

export type MarkerKind = "start" | "exit" | "spawnPoints" | "foamers" | "pickups" | "zones";

const KINDS: { kind: MarkerKind; label: string }[] = [
  { kind: "start", label: "Start" },
  { kind: "exit", label: "Exit" },
  { kind: "spawnPoints", label: "Spawn point" },
  { kind: "foamers", label: "Foamer" },
  { kind: "pickups", label: "Pickup" },
  { kind: "zones", label: "Zone" },
];

const PICKUPS: { type: Pickup["type"]; label: string }[] = [
  ...AMMO_TYPES.map((a) => ({ type: a.type, label: a.label })),
  { type: "health", label: "Health" },
  { type: "blaster", label: "Blaster" },
  { type: "melee", label: "Hand weapon" },
  { type: "key", label: "Key" },
];

/** The yaw (radians, 0 faces -z) of a drag from a to b, turned to the angle
 *  step (degrees, 0: free). Null for a drag shorter than half a metre. */
export function yawFrom(a: P2, b: P2, stepDeg: number): number | null {
  const dx = b[0] - a[0];
  const dz = b[1] - a[1];
  if (Math.hypot(dx, dz) < 0.5) return null;
  const yaw = Math.atan2(-dx, -dz);
  if (!stepDeg) return yaw;
  const step = (stepDeg * Math.PI) / 180;
  return Math.round(yaw / step) * step;
}

export function markerTool(env: ToolEnv): PlanTool & { setKind(kind: MarkerKind): void } {
  const { host } = env;
  let kind: MarkerKind = "foamers";
  let pickup: Pickup["type"] = "darts-standard";
  let rig = RIGS[0]?.id ?? "F01";
  let at: P2 | null = null;
  let anchor: P2 | null = null;
  let free = false;

  const spot = (p: P2): P2 => (free ? p : env.snap(p));
  const yaw = (b: P2) => (anchor ? yawFrom(anchor, b, free ? 0 : host.angleStep()) : null);

  const place = (to: P2) => {
    const { doc } = host;
    const y = env.floor().y;
    const [x, z] = anchor!;
    const turn = yaw(to);
    if (kind === "start") {
      doc.setStart({ pos: [x, y, z], ...(turn === null ? {} : { yaw: turn }) }, "place the start");
      host.say("Start placed. Ctrl+Z takes it back.");
      return;
    }
    if (kind === "exit") {
      doc.setExit({ pos: [x, y + doc.level.exit.size[1] / 2, z] }, "place the exit");
      host.say("Exit placed. Ctrl+Z takes it back.");
      return;
    }
    if (kind === "foamers" && doc.entries("foamers").length >= editorData.limits.foamers) {
      host.say(`Foamer cap: ${editorData.limits.foamers}.`);
      return;
    }
    const foot: Vec3 = [x, y, z];
    const prefix = kind === "foamers" ? "foamer" : kind === "spawnPoints" ? "spawn" : kind === "zones" ? "zone"
      : pickup === "key" ? "key" : "pickup";
    const id = doc.nextId(prefix);
    const entry = kind === "foamers" ? { ...makeFoamer(id, foot, rig), ...(turn === null ? {} : { yaw: turn }) }
      : kind === "pickups" ? makePickup(id, pickup, foot)
      : kind === "spawnPoints" ? makeSpawn(id, foot)
      : makeZone(id, foot);
    doc.addMixed([{ kind, entry }], `place ${id}`);
    host.selectMany([id], false);
    host.say(`Placed ${id}. Ctrl+Z takes it back.`);
  };

  return {
    id: "marker", label: "Marker", key: "KeyM",
    hint: "Marker: pick what to place, then click. For the start and a Foamer, drag from the spot to face it. Shift: no snap.",
    setKind(k) { kind = k; },
    down(p, e) {
      free = e.shiftKey;
      anchor = spot(p);
      at = anchor;
    },
    move(p, e) {
      if (!anchor) {
        free = e.shiftKey;
        at = spot(p);
      }
    },
    up(p) {
      if (!anchor) return;
      place(p);
      anchor = null;
      at = spot(p);
    },
    ghost() {
      if (!at) return [];
      const r = kind === "zones" ? 2 : kind === "exit" ? host.doc.level.exit.size[0] / 2 : MARKERS.ringRadius;
      const y = env.floor().y;
      return [{ pos: [at[0], y + 0.5, at[1]], size: [r * 2, 1, r * 2], rot: [0, 0, 0] }];
    },
    cancel() { at = anchor = null; },
    options() {
      const d = document.createElement("div");
      d.className = "bp-tool-options";
      const pick = (label: string, values: { v: string; t: string }[], value: string, change: (v: string) => void) => {
        const sel = document.createElement("select");
        for (const { v, t } of values) sel.append(new Option(t, v));
        sel.value = value;
        sel.addEventListener("change", () => change(sel.value));
        const l = document.createElement("label");
        l.className = "bp-tick";
        l.append(`${label} `, sel);
        return l;
      };
      const extra = document.createElement("span");
      const showExtra = () => {
        extra.replaceChildren();
        if (kind === "pickups") {
          extra.append(pick("type", PICKUPS.map((p) => ({ v: p.type, t: p.label })), pickup, (v) => { pickup = v as Pickup["type"]; }));
        }
        if (kind === "foamers") {
          extra.append(pick("type", RIGS.map((r) => ({ v: r.id, t: `${r.id} ${r.label}` })), rig, (v) => { rig = v; }));
        }
      };
      d.append(pick("place", KINDS.map((k) => ({ v: k.kind, t: k.label })), kind, (v) => {
        kind = v as MarkerKind;
        showExtra();
      }), extra);
      showExtra();
      return d;
    },
  };
}
