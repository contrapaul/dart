// R4-10b: the flat shockwave ring of a blast. A ring in the world's XZ plane,
// expanding from the blast point and fading to 0 at its duration, sized by
// the profile's fxRadius. The pure curve math lives in blast-curve.ts.
import * as THREE from "three";

export interface BlastRing {
  readonly mesh: THREE.Mesh<THREE.RingGeometry, THREE.MeshBasicMaterial>;
}

export function buildBlastRing(color: string): BlastRing {
  // RingGeometry in the XY plane; rotate flat onto the XZ plane.
  const geometry = new THREE.RingGeometry(0.7, 1.0, 40);
  const material = new THREE.MeshBasicMaterial({
    color,
    transparent: true,
    opacity: 0,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  const mesh = new THREE.Mesh(geometry, material);
  mesh.rotation.x = -Math.PI / 2;
  mesh.castShadow = false;
  mesh.receiveShadow = false;
  mesh.visible = false;
  return { mesh };
}
