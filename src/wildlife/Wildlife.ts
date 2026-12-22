import * as THREE from 'three';
import type { AssetManager } from '../core/AssetManager'; import { plantMat, type Mat, type Uni } from '../core/Materials';
export interface Animal { root: THREE.Group; update(t: number, dt: number): void }
export const TAU = Math.PI * 2;
/** Builds jointed animals out of the Blender parts. Every pose is a pure function of time so offline renders are repeatable. */
export class Zoo {
  mat: Mat; animals: Animal[] = []; constructor(public A: AssetManager, U: Uni, public group: THREE.Group) { this.mat = plantMat(U, { kind: 'solid', sway: 0, gloss: .55, trans: .5, vary: 0 }); }
  mesh(n: string) { const m = new THREE.Mesh(this.A.geo.get(n)!, this.mat.main); m.userData = { mat: this.mat, cast: 1, reflect: true }; return m; }
  winged(n: string, s: number) { const g = new THREE.Group(), b = this.mesh(n + '_body'), l = this.mesh(n + '_wingL'), r = this.mesh(n + '_wingR'); g.add(b, l, r); g.scale.setScalar(s); this.group.add(g); return { g, l, r, b }; }
  add(root: THREE.Group, update: Animal['update']) { this.animals.push({ root, update }); }
  update(t: number, dt: number) { for (const a of this.animals) a.update(t, dt); }
}
/** Orient a model whose nose is local -Z (Blender +Y) along a velocity, with banking. */
const m4 = new THREE.Matrix4(), O = new THREE.Vector3(), Up = new THREE.Vector3(0, 1, 0); export function aim(o: THREE.Object3D, d: THREE.Vector3, bank = 0) { m4.lookAt(O, d, Up); o.quaternion.setFromRotationMatrix(m4); if (bank) o.rotateZ(bank); }
