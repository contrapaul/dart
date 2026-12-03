import * as THREE from "three";
import meleeJson from "../../data/melee.json";
import { Arm, ARMS } from "../weapons/arms";

// GAME-06 / MEL-01 / R4-12: the placeholder look for the hand weapons (M01
// the sword, M02 the two-handed): code-built foam models (toy colours, no
// art files, no metal: every part is matte foam). The sword sweeps across
// the view for each combo hit; the two-handed weapon slows down and swings
// low and heavy, two arms on its long grip. The shield bash has no weapon;
// its shove is the camera kick in game.ts. The names and the looks are
// [Paul]'s; this is a stand-in until he draws them.
//
// Every size, colour and the camera placement are in data/melee.json
// `weapons.<id>.look`. The pickup (a level's `melee` entry) shows the same
// model at world size via `buildWeapon`, so the two can never drift.

interface SwordLook {
  position: [number, number, number];
  rest: { pitch: number; yaw: number; roll: number };
  pommel: { length: number; radius: number; color: string };
  grip: { length: number; radius: number; color: string };
  guard: { width: number; height: number; depth: number; color: string };
  blade: { length: number; width: number; thickness: number; tipRadius: number; color: string };
  dip: number;
}

interface WeaponView {
  swingTime: number;
  look: SwordLook;
}

const T = meleeJson as unknown as { weapons: Record<string, WeaponView> };

function weapon(id: string): WeaponView | undefined {
  return T.weapons[id] ?? T.weapons["M01"];
}

const DEG = Math.PI / 180;

function foam(color: string) {
  return new THREE.MeshStandardMaterial({ color, roughness: 0.95 });
}

/** A foam part stack: pommel at the bottom, grip, guard at the top of the
 *  grip, then the blade and its rounded tip. The origin is the middle of
 *  the grip, the same convention for every weapon. */
function stack(L: SwordLook): THREE.Group {
  const weapon = new THREE.Group();
  const orange = foam(L.guard.color);
  const bladeMat = foam(L.blade.color);

  const guard = new THREE.Mesh(
    new THREE.BoxGeometry(L.guard.width, L.guard.height, L.guard.depth), orange,
  );
  weapon.add(guard);

  const grip = new THREE.Mesh(
    new THREE.CylinderGeometry(L.grip.radius, L.grip.radius, L.grip.length, 12),
    foam(L.grip.color),
  );
  grip.position.y = -L.guard.height / 2 - L.grip.length / 2;
  weapon.add(grip);

  const pommel = new THREE.Mesh(
    new THREE.SphereGeometry(L.pommel.radius, 12, 8), orange,
  );
  pommel.scale.y = L.pommel.length / (2 * L.pommel.radius);
  pommel.position.y = -L.guard.height / 2 - L.grip.length - L.pommel.length / 2;
  weapon.add(pommel);

  const base = L.guard.height / 2;
  const blade = new THREE.Mesh(
    new THREE.BoxGeometry(L.blade.width, L.blade.length, L.blade.thickness), bladeMat,
  );
  blade.position.y = base + L.blade.length / 2;
  weapon.add(blade);

  // A half cylinder: its flat face sits on the blade's end, its round side
  // carries the tip. Rotated so the curve runs across the blade's width.
  const tip = new THREE.Mesh(
    new THREE.CylinderGeometry(
      L.blade.tipRadius, L.blade.tipRadius, L.blade.thickness, 12, 1, false, Math.PI / 2, Math.PI,
    ),
    bladeMat,
  );
  tip.rotation.x = Math.PI / 2;
  tip.position.y = base + L.blade.length;
  weapon.add(tip);

  weapon.traverse((o) => { o.castShadow = true; });
  return weapon;
}

/** The foam sword at world size: the grip's middle is the origin, the
 *  pommel below, the blade up +Y, the flat facing +Z. */
export function buildSword(): THREE.Group {
  const L = weapon("M01")?.look ?? weapon("M01")!.look;
  return stack(L);
}

/** The two-handed weapon at world size: a long grip, a pommel at the
 *  bottom, a wide foam head on top. Same conventions as the sword. */
export function buildTwoHanded(): THREE.Group {
  const L = weapon("M02")?.look ?? weapon("M01")!.look;
  return stack(L);
}

/** The world-size model for one weapon id, for the pickup and the view. */
export function buildWeapon(id: string): THREE.Group {
  return id === "M02" ? buildTwoHanded() : buildSword();
}

/** The swing's path for one hit kind. Angles in degrees, about the camera's
 *  axes (the hand is the pivot): Z sweeps the blade across the view, X
 *  carries the tip away and back, Y turns the flat of the blade. */
interface Stroke {
  axis: "x" | "z";
  from: number;
  to: number;
  yaw: number;
}

// The sword's strokes: low right to high left, back across, then overhead.
const STROKES: Stroke[] = [
  { axis: "z", from: -45, to: 65, yaw: 10 },
  { axis: "z", from: 65, to: -40, yaw: -10 },
  { axis: "x", from: 35, to: -75, yaw: -18 },
];
// The two-handed weapon's strokes: slower, heavier arcs (R4-12).
const STROKES_TWOHAND: Stroke[] = [
  { axis: "z", from: -55, to: 55, yaw: 14 },
  { axis: "x", from: 50, to: -55, yaw: -12 },
];

/** Where the two hands sit along the grip (a fraction of the grip length,
 *  0 at the guard end, 1 near the pommel). */
const TWO_HAND_ANCHORS = [0.15, 0.7];

export class MeleeView {
  /** The hand: the rest placement and the weapon's held attitude. Public so
   *  a test can watch it come and go. */
  readonly group = new THREE.Group();
  private swingGroup = new THREE.Group();
  private restGroup = new THREE.Group();
  private arms: Arm[] = [];
  private stroke: Stroke | null = null;
  private strokes: Stroke[] = STROKES;
  private t = 0;
  private swingTime = 0.25;
  private dipAmount = 0.28;
  private weaponId: string;
  constructor(camera: THREE.PerspectiveCamera, weaponId = "M01") {
    this.weaponId = weaponId;
    this.build(weaponId);
    camera.add(this.group);
  }

  /** Put the view on a weapon (a pickup, a level's first, a restart's
   *  carried set). Rebuilds the model and the arm layout from the
   *  weapon's own look and switches the strokes with it. A no-op for the
   *  weapon already in hand. */
  setWeapon(id: string): void {
    if (id === this.weaponId) return;
    this.weaponId = id;
    this.build(id);
  }

  private build(id: string): void {
    const data = weapon(id);
    if (!data) return;
    const L = data.look;
    this.strokes = id === "M02" ? STROKES_TWOHAND : STROKES;
    this.swingTime = data.swingTime;
    this.dipAmount = L.dip;

    // Arms and their groups come out of the group first; the rest is
    // rebuilt from the weapon's own look.
    for (const arm of this.arms) arm.group.parent?.remove(arm.group);
    this.arms = [];
    this.restGroup.clear();
    this.swingGroup.clear();

    this.group.position.set(L.position[0], L.position[1], L.position[2]);
    this.restGroup.rotation.set(L.rest.pitch * DEG, L.rest.yaw * DEG, L.rest.roll * DEG);
    this.restGroup.add(this.buildFor(id));
    const twoHanded = id === "M02";
    const anchors = twoHanded ? TWO_HAND_ANCHORS : [0.5];
    const sides: (1 | -1)[] = twoHanded ? [-1, 1] : [1];
    const gripTop = -L.guard.height / 2;
    this.swingGroup.add(this.restGroup);
    this.group.add(this.swingGroup); // the swing is the first child
    anchors.forEach((f, i) => {
      const grip = new THREE.Object3D();
      grip.position.y = gripTop - f * L.grip.length;
      this.restGroup.add(grip);
      const arm = new Arm(sides[i]!);
      this.group.add(arm.group);
      arm.hold(grip, ARMS.sword.elbow);
      this.arms.push(arm);
    });
    this.group.visible = false;
    this.stroke = null;
  }

  private buildFor(id: string): THREE.Group {
    return buildWeapon(id);
  }

  /** Start the sweep for one combo hit (0 to hits-1). The page calls it
   *  from the melee block when a charged hit swings. */
  swing(hit: number): void {
    const s = this.strokes;
    this.stroke = s[hit % s.length] ?? null;
    this.t = 0;
    this.group.visible = true;
  }

  /** How far the blaster dips out of the way this render frame (local Y):
   *  the page applies it after loadout.render while the swing runs. */
  get dip(): number {
    if (!this.stroke) return 0;
    const p = Math.min(1, this.t / this.swingTime);
    return -this.dipAmount * Math.sin(p * Math.PI);
  }

  /** The number of arms the view holds (2 for the two-handed weapon). */
  get armCount(): number { return this.arms.length; }

  /** Called once per render frame from the page's renderFrame. */
  render(dt: number): void {
    const s = this.stroke;
    if (!s) return;
    this.t += dt;
    const p = Math.min(1, this.t / this.swingTime);
    // Ease out: the weapon leaves fast and lands slow.
    const u = 1 - (1 - p) * (1 - p);
    const a = (s.from + (s.to - s.from) * u) * DEG;
    this.swingGroup.rotation.set(
      s.axis === "x" ? a : 0,
      s.yaw * DEG,
      s.axis === "z" ? a : 0,
    );
    for (const arm of this.arms) arm.update();
    if (p >= 1) {
      this.stroke = null;
      this.group.visible = false;
    }
  }

  /** Hide it now (a restart or a pause, like the page's other resets). */
  reset(): void {
    this.stroke = null;
    this.group.visible = false;
  }
}
