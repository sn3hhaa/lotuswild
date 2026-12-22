import * as THREE from 'three';
import type { Mat } from './Materials';
/** One draw per (geometry, material). range = [min,max] camera distance at which instances of this part are submitted; margin widens the frustum for shadow casters. */
export interface Part { geo: THREE.BufferGeometry; mat: Mat; range: [number, number]; cast?: number; reflect?: boolean }
interface Cell { x: number; y: number; z: number; r: number; n: number; m: Float32Array }
const CELL = 12;
/** Grid-bucketed instancing: whole cells are frustum/distance culled, survivors are LOD-sorted into compact InstancedMesh buffers. */
export class Instancer {
  cells: Cell[] = []; meshes: THREE.InstancedMesh[] = []; count = 0; private tmp = new Map<string, number[][]>();
  constructor(public name: string, public parts: Part[], public radius: number, public margin: number, private group: THREE.Group) {}
  add(m: THREE.Matrix4) { const e = m.elements, k = `${Math.floor(e[12] / CELL)},${Math.floor(e[14] / CELL)}`; let a = this.tmp.get(k); if (!a) this.tmp.set(k, a = []); a.push(e.slice()); this.count++; }
  build() {
    for (const a of this.tmp.values()) { const m = new Float32Array(a.length * 16); let x = 0, y = 0, z = 0; a.forEach((e, i) => { m.set(e, i * 16); x += e[12]; y += e[13]; z += e[14]; }); const n = a.length; x /= n; y /= n; z /= n; let r = 0; for (const e of a) r = Math.max(r, Math.hypot(e[12] - x, e[13] - y, e[14] - z)); this.cells.push({ x, y, z, r: r + this.radius, n, m }); }
    this.tmp.clear();
    for (const p of this.parts) { const im = new THREE.InstancedMesh(p.geo, p.mat.main, Math.max(1, this.count)); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.count = 0; im.name = this.name; im.matrixAutoUpdate = false; im.userData = { mat: p.mat, cast: p.cast ?? 0, reflect: p.reflect !== false }; this.meshes.push(im); this.group.add(im); } return this;
  }
  update(cam: THREE.Vector3, F: THREE.Frustum, F2: THREE.Frustum | null, scale: number) {
    const N = this.parts.length, cnt = new Int32Array(N), sph = S; let maxR = 0; for (const p of this.parts) maxR = Math.max(maxR, p.range[1]); maxR *= scale;
    for (const c of this.cells) {
      const d = Math.hypot(c.x - cam.x, c.y - cam.y, c.z - cam.z); if (d - c.r > maxR) continue; sph.center.set(c.x, c.y, c.z); sph.radius = c.r + this.margin; if (!F.intersectsSphere(sph) && !(F2 && F2.intersectsSphere(sph))) continue;
      for (let k = 0; k < N; k++) { const a = this.parts[k].range[0] * scale, b = this.parts[k].range[1] * scale; if (d + c.r < a || d - c.r > b) continue; const out = this.meshes[k].instanceMatrix.array as Float32Array; if (d - c.r >= a && d + c.r <= b) { out.set(c.m, cnt[k] * 16); cnt[k] += c.n; continue; }
        for (let i = 0, o = 0; i < c.n; i++, o += 16) { const q = Math.hypot(c.m[o + 12] - cam.x, c.m[o + 13] - cam.y, c.m[o + 14] - cam.z); if (q >= a && q <= b) { out.set(c.m.subarray(o, o + 16), cnt[k] * 16); cnt[k]++; } } }
    }
    this.meshes.forEach((im, k) => { im.count = cnt[k]; im.visible = cnt[k] > 0; if (cnt[k]) { im.instanceMatrix.clearUpdateRanges(); im.instanceMatrix.addUpdateRange(0, cnt[k] * 16); im.instanceMatrix.needsUpdate = true; } });
  }
}
const S = new THREE.Sphere();
/** Compose helper: position, yaw, optional tilt toward a normal, scale. */
const q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), UP = new THREE.Vector3(0, 1, 0), P = new THREE.Vector3(), SC = new THREE.Vector3(), NN = new THREE.Vector3();
export function place(x: number, y: number, z: number, yaw: number, s: number | [number, number, number], n?: THREE.Vector3, tilt = 1, out = new THREE.Matrix4()) { q1.setFromAxisAngle(UP, yaw); if (n) { NN.copy(UP).lerp(n, tilt).normalize(); q2.setFromUnitVectors(UP, NN); q1.premultiply(q2); } if (typeof s === 'number') SC.setScalar(s); else SC.set(...s); return out.compose(P.set(x, y, z), q1, SC); }
