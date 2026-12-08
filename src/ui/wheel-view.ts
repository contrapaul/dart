// The DOM overlay for the radial weapon wheel. Owns the show/hide
// lifecycle, the node build (image + name + live rounds + active mark)
// and the highlight. No game rules: the pick math lives in wheel.ts and
// the images in side-view.ts; this file only maps decisions to pixels.
// The wheel is a look, not a pause menu: it never blocks input, it sits
// above the canvas with pointer-events off.

import { pickNode, nodeAngle, wheelCentre, type WheelNode } from "./wheel";

/** The look constants (DOM module, the plan allows either; kept here so no
 *  extra data file exists). Tuning knobs are paul's call later. */
export const WHEEL_LOOK = {
  outerRadiusPx: 130,   // where the blaster nodes sit
  outerBand: { innerRadiusPx: 85, outerRadiusPx: 165 },
  innerRadiusPx: 50,    // where the hand weapon nodes sit
  innerBand: { innerRadiusPx: 16, outerRadiusPx: 70 },
  nodeSizePx: 96,
  /** How far the wheel spreads from its hub (outer ring plus half a node
   *  plus a margin), to keep it on screen in the upper right. */
  reachXPx: 130 + 48 + 16,
  reachYPx: 130 + 62 + 16,
} as const;

export interface WheelViewInput {
  id: string;
  label: string;
  mag: number;
  reserve: number;
  magSize: number;
  type: string;
  /** The side view for this node (canvas data URL, or null when the
   *  offscreen render failed: the node shows without an image). */
  image: string | null;
  /** Marks the active blaster / the active hand weapon. */
  active: boolean;
  /** True for hand weapon nodes (inner ring, smaller). */
  melee?: boolean;
}

/** Where the pick landed: the ring and the index inside it. */
export interface WheelPick {
  ring: "blasters" | "melee";
  index: number;
}

export class WheelView {
  private root: HTMLElement;
  private nodes: HTMLDivElement[] = [];
  private blasterIds: string[] = [];
  private meleeIds: string[] = [];
  private center = { x: 0, y: 0 };
  private blasters: WheelViewInput[] = [];
  private melee: WheelViewInput[] = [];
  private pointer = { x: 0, y: 0 };

  constructor(root: HTMLElement) {
    this.root = root;
    root.innerHTML = "";
    root.classList.add("wheel");
    this.hide();
  }

  /** Rebuild the nodes from the live read. Called once at show time. */
  show(blasters: WheelViewInput[], melee: WheelViewInput[]): void {
    this.blasters = blasters;
    this.melee = melee;
    this.blasterIds = blasters.map((b) => b.id);
    this.meleeIds = melee.map((m) => m.id);
    this.root.innerHTML = "";
    // Shown before measuring: a hidden root reads 0 by 0, which put the
    // wheel's centre at the top left corner, mostly off screen.
    this.root.hidden = false;
    const w = this.root.clientWidth || window.innerWidth;
    const h = this.root.clientHeight || window.innerHeight;
    this.center = wheelCentre(w, h, WHEEL_LOOK.reachXPx, WHEEL_LOOK.reachYPx);
    this.pointer = { x: 0, y: 0 };
    const hub = document.createElement("div");
    hub.className = "wheel-hub";
    hub.style.left = `${this.center.x}px`;
    hub.style.top = `${this.center.y}px`;
    this.root.appendChild(hub);
    blasters.forEach((b, i) => {
      const a = nodeAngle(i, blasters.length);
      this.nodes.push(this.buildNode(b, this.center.x + WHEEL_LOOK.outerRadiusPx * Math.cos(a), this.center.y + WHEEL_LOOK.outerRadiusPx * Math.sin(a), false));
    });
    melee.forEach((m, i) => {
      const a = nodeAngle(i, melee.length);
      this.nodes.push(this.buildNode(m, this.center.x + WHEEL_LOOK.innerRadiusPx * Math.cos(a), this.center.y + WHEEL_LOOK.innerRadiusPx * Math.sin(a), true));
    });
    this.root.hidden = false;
  }

  hide(): void {
    this.root.hidden = true;
    this.nodes = [];
    this.root.innerHTML = "";
  }

  /** Drive the highlight from the pointer offset (pixels from the hub). */
  setPointer(dx: number, dy: number): void {
    this.pointer = { x: dx, y: dy };
    const pick = this.currentPick();
    for (const n of this.nodes) n.classList.remove("is-hot");
    if (pick) {
      const idx = pick.ring === "blasters"
        ? pick.index
        : this.blasters.length + pick.index;
      const node = this.nodes[idx];
      if (node) node.classList.add("is-hot");
    }
  }

  /** The node the pointer is on right now (null when outside the rings). */
  currentPick(): WheelPick | null {
    const dx = this.pointer.x;
    const dy = this.pointer.y;
    const dist = Math.hypot(dx, dy);
    const angle = Math.atan2(dy, dx);
    const pick = pickNode(
      dist, angle,
      this.blasters.length, this.melee.length,
      WHEEL_LOOK.outerBand, WHEEL_LOOK.innerBand,
    );
    if (!pick) return null;
    return pick;
  }

  /** The id of the node the pointer is on (null outside the rings). */
  selectedId(): { ring: "blasters" | "melee"; index: number; id: string } | null {
    const pick = this.currentPick();
    if (!pick) return null;
    const ids = pick.ring === "blasters" ? this.blasterIds : this.meleeIds;
    const id = ids[pick.index];
    return id === undefined ? null : { ring: pick.ring, index: pick.index, id };
  }

  private buildNode(input: WheelViewInput, x: number, y: number, melee: boolean): HTMLDivElement {
    const node = document.createElement("div");
    node.className = melee ? "wheel-node wheel-node--melee" : "wheel-node";
    node.style.left = `${x}px`;
    node.style.top = `${y}px`;
    if (input.image) {
      const img = document.createElement("img");
      img.className = "wheel-image";
      img.alt = "";
      img.src = input.image;
      node.appendChild(img);
    }
    const name = document.createElement("div");
    name.className = "wheel-name";
    name.textContent = input.label;
    node.appendChild(name);
    const rounds = document.createElement("div");
    rounds.className = "wheel-rounds";
    rounds.textContent = melee
      ? input.type
      : `${input.type} ${input.mag}/${input.reserve}`;
    node.appendChild(rounds);
    if (input.active) {
      const mark = document.createElement("div");
      mark.className = "wheel-active";
      mark.textContent = "active";
      node.appendChild(mark);
    }
    this.root.appendChild(node);
    return node;
  }
}



export type { WheelNode };
