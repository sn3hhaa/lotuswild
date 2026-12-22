import * as THREE from 'three';
import type { AssetManager } from '../core/AssetManager'; import type { Mat } from '../core/Materials';
/** 16x16 chunks over the 1025x1025 heightfield with three index densities and skirts, plus a coarse ring of distant hills. */
export class Terrain {
  chunks: { mesh: THREE.Mesh; c: THREE.Vector3; r: number }[] = []; idx: THREE.BufferAttribute[] = [];
  constructor(A: AssetManager, mat: Mat, group: THREE.Group) {
    const n = 1025, C = 16, Q = 64, S = A.layout.size, st = S / (n - 1), W = Q + 1, H = A.height, at = (i: number, j: number) => H[Math.min(n - 1, Math.max(0, j)) * n + Math.min(n - 1, Math.max(0, i))];
    for (const step of [1, 2, 4]) { const I: number[] = []; for (let j = 0; j < Q; j += step) for (let i = 0; i < Q; i += step) { const a = j * W + i, b = a + step, c = a + step * W, d = c + step; I.push(a, c, b, b, c, d); } const K = W * W; for (let e = 0; e < 4; e++) for (let i = 0; i < Q; i += step) { const v = (k: number) => e === 0 ? k : e === 1 ? Q * W + k : e === 2 ? k * W : k * W + Q, a = v(i), b = v(i + step), sa = K + e * W + i, sb = sa + step; if (e === 0 || e === 3) I.push(a, b, sa, b, sb, sa); else I.push(a, sa, b, b, sa, sb); } this.idx.push(new THREE.BufferAttribute(new Uint16Array(I), 1)); }
    for (let cj = 0; cj < C; cj++) for (let ci = 0; ci < C; ci++) {
      const N = W * W + 4 * W, P = new Float32Array(N * 3), Nn = new Int8Array(N * 4); const put = (k: number, i: number, j: number, dy: number) => { const gi = ci * Q + i, gj = cj * Q + j, x = gi * st - S / 2, z = gj * st - S / 2; P[k * 3] = x; P[k * 3 + 1] = at(gi, gj) - dy; P[k * 3 + 2] = z; const nx = at(gi - 1, gj) - at(gi + 1, gj), nz = at(gi, gj - 1) - at(gi, gj + 1), ny = 2 * st, l = 127 / Math.hypot(nx, ny, nz); Nn[k * 4] = nx * l; Nn[k * 4 + 1] = ny * l; Nn[k * 4 + 2] = nz * l; };
      for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) put(j * W + i, i, j, 0); for (let i = 0; i < W; i++) { put(W * W + i, i, 0, .8); put(W * W + W + i, i, Q, .8); put(W * W + 2 * W + i, 0, i, .8); put(W * W + 3 * W + i, Q, i, .8); }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Nn, 4, true)); g.setIndex(this.idx[0]); g.computeBoundingSphere(); const m = new THREE.Mesh(g, mat.main); m.userData = { mat, cast: 1, reflect: true }; m.matrixAutoUpdate = false; group.add(m); this.chunks.push({ mesh: m, c: g.boundingSphere!.center, r: g.boundingSphere!.radius });
    }
  }
  update(cam: THREE.Vector3, k: number) { for (const c of this.chunks) { const d = (c.c.distanceTo(cam) - c.r) / k; c.mesh.geometry.setIndex(this.idx[d < 14 ? 0 : d < 55 ? 1 : 2]); } }
}
/** Hills beyond the simulated valley: same height logic, extended by noise, carrying billboard forest. */
export function farHeight(A: AssetManager, x: number, z: number, noise: (x: number, y: number, s: number) => number) { const h = A.layout.size / 2 - 1, cx = Math.max(-h, Math.min(h, x)), cz = Math.max(-h, Math.min(h, z)), d = Math.hypot(x - cx, z - cz), e = A.heightAt(cx, cz), t = Math.min(1, d / 90); return e * (1 - t) + t * (14 + 34 * noise(x / 95, z / 95, 7) + 22 * Math.min(1, d / 260) + (z < -100 ? 16 * Math.min(1, d / 160) : 0)) - (d > 0 ? 0 : .0); }
export function farRing(A: AssetManager, mat: Mat, group: THREE.Group, noise: (x: number, y: number, s: number) => number) {
  const n = 121, S = 920, P = new Float32Array(n * n * 3), I: number[] = []; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const x = (i / (n - 1) - .5) * S, z = (j / (n - 1) - .5) * S, k = (j * n + i) * 3; P[k] = x; P[k + 1] = farHeight(A, x, z, noise) - (Math.max(Math.abs(x), Math.abs(z)) < 129 ? 7 : .4); P[k + 2] = z; if (i < n - 1 && j < n - 1 && !(Math.abs(x + 4) < 118 && Math.abs(z + 4) < 118)) { const a = j * n + i; I.push(a, a + n, a + 1, a + 1, a + n, a + n + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat.main); m.frustumCulled = false; m.userData = { mat, cast: 0, reflect: false }; group.add(m);
}
