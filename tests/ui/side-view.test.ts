import { describe, it, expect } from "vitest";
import * as THREE from "three";
import { sideView, resetSideViews } from "../../src/render/side-view";

// The render module must degrade silently with no WebGL (node env, a
// context that refuses, a broken model): the wheel shows the node without
// an image, never a broken thumbnail. These tests cover the silent fail
// path; a real image can only be drawn with a browser, so that is listed
// in the result rather than asserted here.
describe("side-view: the fail path is silent", () => {
  it("returns null, not a throw, when the renderer cannot be created", () => {
    resetSideViews();
    const group = new THREE.Group();
    group.add(new THREE.Mesh(
      new THREE.BoxGeometry(0.4, 0.1, 0.1),
      new THREE.MeshBasicMaterial({ color: 0xffd23f }),
    ));
    expect(sideView("test", group)).toBeNull();
  });
  it("returns the same cached null on a repeat call", () => {
    resetSideViews();
    const group = new THREE.Group();
    group.add(new THREE.Mesh(new THREE.BoxGeometry(0.4, 0.1, 0.1), new THREE.MeshBasicMaterial()));
    expect(sideView("test", group)).toBeNull();
    expect(sideView("test", group)).toBeNull();
  });
});
