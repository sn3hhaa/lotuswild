import * as THREE from 'three';
import type { AssetManager } from '../core/AssetManager'; import type { Uni } from '../core/Materials'; import { waterMat } from './Streams'; import { rng } from '../core/util';
/** Main pond: planar-mirrored calm water with depth absorption, plus ripple rings scheduled as a pure function of time. */
export class LotusPond {
  mesh: THREE.Mesh; seeds: { x: number; z: number; p: number; o: number; a: number }[] = [];
  constructor(A: AssetManager, private U: Uni, S: Uni, scene: THREE.Scene, spots: { x: number; z: number }[]) {
    const p = A.layout.pools[0], V: number[] = [], I: number[] = [], rN = 10, aN = 96; for (let i = 0; i <= rN; i++) for (let k = 0; k < aN; k++) { const q = p.outline[k], f = i / rN * 1.09; V.push(p.x + (q[0] - p.x) * f, 0, p.z + (q[1] - p.z) * f); if (i < rN) { const a = i * aN + k, b = i * aN + (k + 1) % aN; I.push(a, b, a + aN, b, b + aN, a + aN); } }
    const g = new THREE.BufferGeometry(), n = V.length / 3; g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('aFlow', new THREE.BufferAttribute(new Float32Array(n * 4), 4)); g.setAttribute('aUvF', new THREE.BufferAttribute(new Float32Array(n * 3).fill(1), 3)); g.setIndex(I); g.computeBoundingSphere();
    this.mesh = new THREE.Mesh(g, waterMat(U, S, A, true, { absorb: [1.15, .52, .62], scatter: [.012, .036, .026] })); this.mesh.name = 'pond'; scene.add(this.mesh); const R = rng(8); for (let i = 0; i < 10; i++) { const s = spots[R() * spots.length | 0] ?? { x: 4, z: 42 }; this.seeds.push({ x: s.x + .5, z: s.z + .4, p: 7 + R() * 5, o: R() * 9, a: .35 + R() * .6 }); }
  }
  update(t: number) { this.seeds.forEach((s, i) => { const c = Math.floor((t + s.o) / s.p), h = Math.sin(c * 91.7 + i * 13.1) * 43758.5, f = h - Math.floor(h); (this.U.uRings.value as THREE.Vector4[])[i].set(s.x + (f - .5) * 5, s.z + (((f * 17) % 1) - .5) * 4, c * s.p - s.o, s.a); }); }
}
