import { describe, expect, it } from "vitest";
import * as THREE from "three";
import { PlacedFoamers } from "../../src/level/placed";
import type { PlacedFoamer } from "../../src/level/format";

// R4-02: a level of sight woken placed Foamers must all come in. A level
// past the live cap queues the ones that do not fit and spawns them, in
// placed order, as live ones are removed.

function makePlaced(count: number): PlacedFoamer[] {
  return Array.from({ length: count }, (_, i) => ({
    id: `p${String(i).padStart(2, "0")}`,
    foamer: "F01",
    pos: [i * 0.5 - 7, 0, 2] as [number, number, number],
    yaw: 0,
  }));
}

/** A spawner with a live cap: it returns null past the cap, like the
 *  system at spawnCap. */
function fake(cap: number) {
  const made: string[] = [];
  let live = 0;
  const spawner = {
    spawnState: "alert" as "idle" | "alert",
    spawn(_feet: THREE.Vector3, _facing?: THREE.Vector3, type = "F01") {
      if (live >= cap) return null;
      live++;
      made.push(type);
      return { yaw: 0 };
    },
  };
  return {
    made,
    spawner,
    // A live Foamer went out of the world: a slot is free.
    removeOne() {
      if (live > 0) live--;
    },
    get live() {
      return live;
    },
    set live(n: number) {
      live = n;
    },
  };
}

describe("placed cap (R4-02)", () => {
  it("spawns 30 sight woken Foamers under levelMax", () => {
    const f = fake(40);
    const p = new PlacedFoamers(makePlaced(30), f.spawner);
    p.spawnAll();
    expect(f.made.length).toBe(30);
    expect(p.spawned).toBe(30);
    expect(p.queuedIds).toEqual([]);
  });

  it("queues the ones past the cap and spawns them one by one as live ones are removed", () => {
    const f = fake(10);
    const placed = makePlaced(30);
    const p = new PlacedFoamers(placed, f.spawner);
    p.spawnAll();
    expect(f.made.length).toBe(10);
    expect(p.queuedIds).toEqual(placed.slice(10).map((x) => x.id));
    // Removing a live Foamer frees one slot: the oldest queued one spawns.
    for (let i = 10; i < 30; i++) {
      f.removeOne();
      p.retryQueue();
      expect(f.made.length).toBe(i + 1);
      expect(p.queuedIds.length).toBe(30 - i - 1);
    }
    expect(p.spawned).toBe(30);
    expect(p.queuedIds).toEqual([]);
  });

  it("spawns the queued ones in placed order, not the removal order", () => {
    const f = fake(5);
    const placed = makePlaced(8);
    const p = new PlacedFoamers(placed, f.spawner);
    p.spawnAll();
    // Fail once with a removal, then again, and check the next one out is
    // the next in placed order.
    f.removeOne();
    p.retryQueue();
    expect(f.made.length).toBe(6);
    f.removeOne();
    p.retryQueue();
    expect(f.made.length).toBe(7);
    // The fake does not track ids; the queue order is what is under test:
    // the last two queued ids still waiting for their slot are p05, p06.
    expect(p.queuedIds).toEqual(["p07"]);
  });

  it("a restart puts the same set back", () => {
    const f = fake(40);
    const placed = makePlaced(30);
    const p = new PlacedFoamers(placed, f.spawner);
    p.spawnAll();
    // Simulate a restart: the board is gone, a fresh spawnAll runs.
    f.live = 0;
    p.spawnAll();
    expect(f.made.length).toBe(60);
    expect(p.spawned).toBe(30);
    expect(p.queuedIds).toEqual([]);
  });

  it("queues a trigger woken Foamer whose wake finds the level full", () => {
    const f = fake(1);
    const placed: PlacedFoamer[] = [
      { id: "triggered", foamer: "F01", pos: [0, 0, 0], yaw: 0, wake: "trigger" },
      { id: "sight", foamer: "F01", pos: [1, 0, 1], yaw: 0 },
    ];
    const p = new PlacedFoamers(placed, f.spawner);
    p.spawnAll(); // the sight one spawns; the cap is now 1
    expect(f.made.length).toBe(1);
    expect(p.waitingIds).toEqual(["triggered"]);
    p.wake(["triggered"]); // level is full: the trigger wake queues it
    expect(f.made.length).toBe(1);
    expect(p.queuedIds).toEqual(["triggered"]);
    f.removeOne(); // the sight one is removed: room comes
    p.retryQueue();
    expect(f.made.length).toBe(2);
    expect(p.queuedIds).toEqual([]);
  });
});
