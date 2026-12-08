import * as THREE from "three";
import type RAPIER from "@dimforge/rapier3d-compat";
import {
  Blaster, resolveSpec,
  type BlasterControls, type DartFiring,
} from "./blaster";
import { updateAim } from "./aim";
import type { DartTypeName } from "./dart-model";
import { Viewmodel } from "./viewmodel";
import blastersJson from "../../data/blasters.json";

// The wheel's read path: what the wheel shows, read per open. The page owns
// the melee ring; this file owns only the blasters.
export interface WheelRead {
  id: string;
  name: string;
  dartType: string;
  mag: number;
  reserve: number;
  magSize: number;
  reserveMax: number;
}

// The blaster ids in the order they appear in data/blasters.json. The
// switch time and each blaster's mod entry live in the same file; the
// page and the range panel read them from here rather than parsing the
// data twice.
const ORDER = (blastersJson as { order: string[] }).order;
const SWITCH_TIME = (blastersJson as { switchTime: number }).switchTime;

/** The mod ids a blaster can take, in data order. */
export function modIds(blasterId: string): string[] {
  const entry = (blastersJson as Record<string, { mods?: Record<string, unknown> }>)[blasterId];
  const m = entry?.mods;
  return m ? Object.keys(m) : [];
}

// What the Loadout calls on a viewmodel: show/hide, mod node lists, the
// camera point of a muzzle, and the per-shot hook. The page and the test
// both provide something that has this shape; the real Viewmodel does, so
// the type below is only exposed for the test to fake.
export interface LoadoutViewmodel {
  setVisible(on: boolean): void;
  setMods(show: string[], hide: string[]): void;
  muzzleCameraPoint(i: number, out: THREE.Vector3): THREE.Vector3;
  onShot: (muzzleIndex: number) => void;
  /** LVL-05: the loaded model's root, when the viewmodel has one. The
   *  blaster pickup shows a copy of it rather than loading the glb again. */
  readonly model?: THREE.Object3D | null;
}

// One blaster and its fire-facing viewmodel, pre-built by the caller. The
// blaster's muzzle is the viewmodel's muzzle camera point: the page feeds
// it to updateAim, which pulls it through the camera into the world (a
// muzzle stuck against a wall comes back clear). The dart system is
// shared; every blaster fires into it.
export interface LoadoutPart {
  id: string;
  blaster: Blaster;
  viewmodel: LoadoutViewmodel;
}

/** R4-03: the pose the renderer draws the player from for this step: its
 *  eye (the near side of the render interpolation, player.eye(0)), and the
 *  view's yaw and pitch. The page's camera holds the drawn pose of a render
 *  frame ago, so the aim is read from this instead. The dart's own step
 *  then carries its start to the far side of the same interpolation, so the
 *  dart and the muzzle stay together on screen. */
export interface AimPose {
  eye: THREE.Vector3;
  yaw: number;
  pitch: number;
}

// The player's blaster set: one Blaster and one Viewmodel per blaster in
// data order, each with its own magazine and reserve. The active index
// moves with select/next/prev; while a switch is running nothing fires,
// the old viewmodel hides and the new one shows at the halfway point.
// update passes the step to the active Blaster and allocates nothing.
export class Loadout {
  /** The ids of the blasters this loadout holds, in its own order (it was
   *  always the full data order, so a loadout built with only some of them
   *  named the wrong blaster for an index). */
  readonly ids: string[];
  readonly blasters: Blaster[] = [];
  readonly viewmodels: LoadoutViewmodel[] = [];
  readonly switchTime: number;
  private darts: DartFiring;
  private mods: string[][] = [];
  private idx = 0;
  private switchTimer = -1;
  private switchFrom = 0;
  private switchTo = 0;
  /** LVL-05: the blasters the player owns. Every blaster by default (the
   *  test pages and the range); a campaign names the ones it starts with. */
  private owned = new Set<string>();

  /** The parts go in data order. The constructor takes already-built
   *  parts so the test can skip the GLTF load. `owned` is the campaign's
   *  set: all of them when it is left out. */
  constructor(
    parts: LoadoutPart[],
    darts: DartFiring,
    switchTime: number,
    owned?: readonly string[],
  ) {
    this.darts = darts;
    this.ids = parts.map((p) => p.id);
    this.switchTime = switchTime;
    for (const p of parts) {
      this.blasters.push(p.blaster);
      this.viewmodels.push(p.viewmodel);
      this.mods.push([]);
      // Every blaster reports its shots to its own viewmodel's hook.
      p.blaster.onShot = (n) => { p.viewmodel.onShot(n); };
    }
    for (const id of owned ?? this.ids) if (this.ids.includes(id)) this.owned.add(id);
    // A loadout with nothing owned cannot run: give it the first.
    if (this.owned.size === 0) this.owned.add(this.ids[0]);
    // LVL-05: the first owned blaster is active at the start.
    this.idx = this.ids.findIndex((id) => this.owned.has(id));
    if (this.idx < 0) this.idx = 0;
    this.viewmodels[this.idx].setVisible(true);
  }

  /** Load all three in data order, attach every viewmodel to the camera,
   *  and wire the blasters. The page awaits this before start. The dart
   *  system is shared across all three. */
  static async load(
    camera: THREE.Camera,
    darts: DartFiring,
    onLoaded?: (id: string, done: number, total: number) => void,
    owned?: readonly string[],
  ): Promise<Loadout> {
    // R5 load time: every model is fetched at once (they came one after
    // another, a round trip and a download each in turn). The parts still
    // go in data order.
    const specs = ORDER.map((id) => resolveSpec(id));
    let done = 0;
    const viewmodels = await Promise.all(specs.map((spec, k) =>
      Viewmodel.load(spec).then((vm) => {
        // PT-10: the boot report counts the models as they arrive.
        onLoaded?.(ORDER[k]!, ++done, ORDER.length);
        return vm;
      })));
    const parts: LoadoutPart[] = viewmodels.map((viewmodel, k) => {
      viewmodel.attach(camera);
      const blaster = new Blaster(specs[k]!, darts, (i) =>
        Loadout.muzzleToWorld(viewmodel.muzzleCameraPoint(i, Loadout._scratch), Loadout._world));
      return { id: ORDER[k]!, blaster, viewmodel };
    });
    return new Loadout(parts, darts, SWITCH_TIME, owned);
  }

  private static _scratch = new THREE.Vector3();
  private static _world = new THREE.Vector3();
  /** Turns a muzzle's camera-space point into the world point a dart
   *  leaves from. The pages set it to run updateAim (which also pulls a
   *  muzzle inside a wall back out); the identity default suits tests. */
  static muzzleToWorld: (camPoint: THREE.Vector3, out: THREE.Vector3) => THREE.Vector3 =
    (camPoint, out) => out.copy(camPoint);

  // R4-03: the fixed step reads its aim from the player's own pose, not from
  // the drawn camera. Nothing at rest; written per call.
  private static _camMuzzle = new THREE.Vector3();
  /** One step's aim, as the page runs it: read the muzzle of viewmodel `i`
   *  in camera space and resolve it through updateAim to the world point
   *  and direction a dart leaves on (a muzzle against a wall pulled back
   *  out). `pose` is the player's own pose for this step. */
  static aim(
    camera: THREE.Camera,
    world: RAPIER.World,
    playerCollider: RAPIER.Collider,
    pose: AimPose,
    viewmodel: LoadoutViewmodel,
    i: number,
    muzzle: THREE.Vector3,
    dir: THREE.Vector3,
  ): void {
    // R4-03: the camera is put on the step's pose first, so a strafing
    // player's muzzle is where the drawn blaster is, not where it was a
    // render frame ago.
    camera.position.copy(pose.eye);
    camera.rotation.set(pose.pitch, pose.yaw, 0);
    viewmodel.muzzleCameraPoint(i, Loadout._camMuzzle);
    updateAim(camera, world, playerCollider, Loadout._camMuzzle, muzzle, dir);
  }

  get activeIndex(): number { return this.idx; }
  get active(): Blaster { return this.blasters[this.idx]; }
  get activeViewmodel(): LoadoutViewmodel { return this.viewmodels[this.idx]; }
  /** GAME-08: an extra dip on the active blaster, in local Y, added to
   *  the switch's own (the vacuum's lock sets it while it runs). */
  lowered = 0;
  get switching(): boolean { return this.switchTimer >= 0; }

  /** GAME-08: the foam vacuum's reward. The active blaster takes
   *  ceil(reserveMax * activeShare) darts, every other blaster in the
   *  loadout ceil(reserveMax * otherShare), each capped at its own
   *  reserveMax (the board's cap, as the ammo box's is). No pickups are
   *  spawned (CONTENT-PLAN D08). Returns the darts actually added. */
  refillReserves(activeShare: number, otherShare: number): number {
    let given = 0;
    for (let i = 0; i < this.blasters.length; i++) {
      const b = this.blasters[i];
      // GAME-09c: the B02's reserve never empties, so it is never topped up.
      if (b.spec.reserveInfinite) continue;
      const share = i === this.idx ? activeShare : otherShare;
      const want = Math.ceil(b.spec.reserveMax * share);
      const space = Math.max(0, b.spec.reserveMax - b.reserve);
      const take = Math.min(space, want);
      b.reserve += take;
      given += take;
    }
    return given;
  }

  /** LVL-05: the owned set. A fresh loadout owns every blaster; a campaign
   *  owns the ones it starts with and gains the rest through pickups. */
  owns(id: string): boolean { return this.owned.has(id); }
  /** LVL-05 stage 2: make the owned set exactly `ids` again. A level's
   *  restart puts the campaign's entry state back, so a blaster found and
   *  then lost to a death is not owned by the retry until it is found
   *  again. One blaster always stays owned, and if the active one is no
   *  longer owned the first owned one is active at once (a respawn, not a
   *  switch). */
  setOwned(ids: readonly string[]): void {
    this.owned = new Set(ids.filter((id) => this.ids.includes(id)));
    if (this.owned.size === 0) this.owned.add(this.ids[this.idx]);
    if (this.owned.has(this.ids[this.idx])) return;
    const first = this.ids.findIndex((id) => this.owned.has(id));
    this.viewmodels[this.idx].setVisible(false);
    this.idx = first < 0 ? 0 : first;
    this.switchTimer = -1;
    this.viewmodels[this.idx].setVisible(true);
  }
  /** Take a blaster into the owned set (a pickup). Nothing else changes:
   *  the caller selects it and fills it. */
  own(id: string): void { if (this.ids.includes(id)) this.owned.add(id); }

  select(i: number): void {
    if (this.switchTimer >= 0 || i === this.idx) return;
    if (i < 0 || i >= this.blasters.length) return;
    // LVL-05: an unowned blaster cannot be selected (the number keys still
    // name every blaster, so a key for one the player has not found does
    // nothing).
    if (!this.owned.has(this.ids[i])) return;
    this.switchFrom = this.idx;
    this.switchTo = i;
    this.switchTimer = 0;
  }
  /** The next or previous owned blaster, the switch order skipping the
   *  ones the player does not own. */
  next(): void { this.stepOwned(1); }
  prev(): void { this.stepOwned(-1); }
  private stepOwned(dir: number): void {
    const n = this.ids.length;
    for (let k = 1; k <= n; k++) {
      const i = ((this.idx + dir * k) % n + n) % n;
      if (this.owned.has(this.ids[i])) { this.select(i); return; }
    }
  }

  /** Turn a mod on or off on blaster i. Re-resolve the spec, rebuild that
   *  Blaster with a full magazine and the same reserve, and apply the
   *  viewmodel's show and hide lists. */
  setMod(i: number, mod: string, on: boolean): void {
    const list = this.mods[i];
    const k = list.indexOf(mod);
    if (on && k < 0) list.push(mod);
    if (!on && k >= 0) list.splice(k, 1);
    const spec = resolveSpec(this.ids[i], list);
    const old = this.blasters[i];
    const fresh = new Blaster(
      spec,
      this.darts,
      (j) => Loadout.muzzleToWorld(this.viewmodels[i].muzzleCameraPoint(j, Loadout._scratch), Loadout._world),
    );
    fresh.reserve = old.reserve; // same reserve as before the rebuild
    fresh.onShot = (n) => { this.viewmodels[i].onShot(n); };
    this.blasters[i] = fresh;
    this.viewmodels[i].setMods(spec.show, spec.hide);
  }

  /** R3-14: re-resolve one blaster after a tuning change, keeping as much
   *  ammo as the new spec allows (reserve and magazine). */
  rebuild(i: number): void {
    const spec = resolveSpec(this.ids[i], this.mods[i]);
    const old = this.blasters[i];
    const fresh = new Blaster(
      spec,
      this.darts,
      (j) => Loadout.muzzleToWorld(this.viewmodels[i].muzzleCameraPoint(j, Loadout._scratch), Loadout._world),
    );
    fresh.reserve = Math.min(old.reserve, spec.reserveMax);
    fresh.mag = Math.min(old.mag, spec.magSize);
    fresh.dartType = old.dartType;
    fresh.fireType = old.fireType;
    fresh.shots = old.shots;
    fresh.onShot = (n) => { this.viewmodels[i].onShot(n); };
    this.blasters[i] = fresh;
    this.viewmodels[i].setMods(spec.show, spec.hide);
  }

  /** The mods turned on for a blaster, in the order added. */
  modsOf(i: number): string[] { return this.mods[i]; }

  /** Set the dart type on a blaster (the range panel's dart buttons). */
  setDartType(i: number, t: DartTypeName): void {
    // R5-09: the range's choice is what fires, and it renames the ammo too,
    // so a blaster whose round differs from its ammo (B09) follows the pick.
    this.blasters[i].dartType = t;
    this.blasters[i].fireType = t;
  }
  dartType(i: number): DartTypeName { return this.blasters[i].dartType; }
  /** The mods that are on for the active blaster. */
  activeMods(): string[] { return this.mods[this.idx]; }

  /** The id of the active blaster. */
  activeId(): string { return this.ids[this.idx]; }

  /** The wheel's read path: one owned blaster's live state. Undefined for
   *  an index the player does not own. */
  wheelNode(i: number): WheelRead | undefined {
    if (i < 0 || i >= this.ids.length) return undefined;
    if (!this.owned.has(this.ids[i])) return undefined;
    const b = this.blasters[i];
    return {
      id: this.ids[i],
      name: b.spec.name,
      dartType: b.dartType,
      mag: b.mag,
      reserve: b.reserve,
      magSize: b.spec.magSize,
      reserveMax: b.spec.reserveMax,
    };
  }

  /** The wheel's read path over every owned blaster, in data order, as
   *  (loadoutIndex, node) pairs. */
  wheelNodes(): { index: number; node: WheelRead }[] {
    const out: { index: number; node: WheelRead }[] = [];
    for (let i = 0; i < this.ids.length; i++) {
      const node = this.wheelNode(i);
      if (node) out.push({ index: i, node });
    }
    return out;
  }

  /** Advance one step: the active blaster, or the running switch (the
   *  viewmodel swap happens at the halfway point). No shot fires while a
   *  switch is running. */
  update(dt: number, controls: BlasterControls, aimDir: THREE.Vector3): void {
    if (this.switchTimer >= 0) {
      this.switchTimer += dt;
      if (this.switchTimer >= this.switchTime / 2) {
        this.viewmodels[this.switchFrom].setVisible(false);
        this.idx = this.switchTo;
        this.viewmodels[this.idx].setVisible(true);
      }
      if (this.switchTimer >= this.switchTime) this.switchTimer = -1;
      return;
    }
    this.blasters[this.idx].update(dt, controls, aimDir);
  }

  /** Called once per render frame (from the loop's render hook): animate
   *  the active viewmodel and apply the switch dip. The dip moves the
   *  whole viewmodel group down out of view for the falling blaster and
   *  uses the Loadout's switch progress: the old blaster dips down over
   *  the first half of the switch, the new one rises in over the second
   *  half. Only the active viewmodel animates; the others sit at rest.
   *  The Loadout's render dep applies the dip to every viewmodel so the
   *  switch is visible from the moment it starts. */
  render(dt: number, fireHeld: boolean): void {
    const t = this.switchTimer >= 0 ? this.switchTimer / this.switchTime : -1;
    for (let i = 0; i < this.viewmodels.length; i++) {
      const vm = this.viewmodels[i];
      let dip = 0;
      if (t >= 0) {
        if (i === this.switchFrom) {
          // falling: 0 to -0.3 over the first half of the switch
          dip = -0.3 * Math.sin(Math.min(1, t / 0.5) * Math.PI / 2);
        } else if (i === this.switchTo) {
          // rising: starts at -0.3 and goes to 0 over the second half
          const u = Math.min(1, Math.max(0, (t - 0.5) / 0.5));
          dip = -0.3 * (1 - Math.sin(u * Math.PI / 2));
        }
      }
      // GAME-08: the vacuum's lock lowers the active blaster too.
      if (i === this.idx) dip += this.lowered;
      const withDip = vm as Partial<typeof vm> & { setDip?(y: number): void };
      if (withDip.setDip) withDip.setDip(dip);
      if (i === this.idx) {
        const withAnim = vm as typeof vm & { animate?(dt: number, b: Blaster, fh: boolean): void };
        if (withAnim.animate) withAnim.animate(dt, this.blasters[i], fireHeld);
      }
    }
  }
}
