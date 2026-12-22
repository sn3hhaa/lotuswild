import * as THREE from 'three'; import { SHOTS, FADE, DURATION, type Shot, type Key } from './ShotManager'; import { clamp, sstep } from '../core/util';
export interface Pose { p: THREE.Vector3; l: THREE.Vector3; fov: number; focus: number; ap: number; shot: Shot }
type Ground = { heightAt(x: number, z: number): number; waterLevel(x: number, z: number): number };
/** Monotone-time Catmull-Rom over keyframes with a slight handheld breath. Cross-dissolves happen between overlapping shots. */
export class CameraSequence {
  duration = DURATION; constructor(private G: Ground) {}
  private y(rel: string, x: number, y: number, z: number) { return rel === 'a' ? y : rel === 'g' ? this.G.heightAt(x, z) + y : this.G.waterLevel(x, z) + y; }
  private key(s: Shot, k: Key, w: 'p' | 'l') { const v = k[w]; return [v[0], this.y(w === 'p' ? s.rel : s.lrel, v[0], v[1], v[2]), v[2]]; }
  private spl(K: { t: number; v: number[] }[], t: number) { let i = 0; while (i < K.length - 2 && t > K[i + 1].t) i++; const a = K[Math.max(0, i - 1)], b = K[i], c = K[i + 1], d = K[Math.min(K.length - 1, i + 2)], h = c.t - b.t, u = clamp((t - b.t) / h); return b.v.map((_, j) => { const m0 = a === b ? (c.v[j] - b.v[j]) : (c.v[j] - a.v[j]) / (c.t - a.t) * h, m1 = d === c ? (c.v[j] - b.v[j]) : (d.v[j] - b.v[j]) / (d.t - b.t) * h, u2 = u * u, u3 = u2 * u; return (2 * u3 - 3 * u2 + 1) * b.v[j] + (u3 - 2 * u2 + u) * m0 + (-2 * u3 + 3 * u2) * c.v[j] + (u3 - u2) * m1; }); }
  pose(s: Shot, t: number): Pose { const V = (a: number[]) => new THREE.Vector3(a[0], a[1], a[2]), K = (f: (k: Key) => number[]) => s.keys.map(k => ({ t: k.t, v: f(k) })); const p = V(this.spl(K(k => this.key(s, k, 'p')), t)), l = V(this.spl(K(k => this.key(s, k, 'l')), t)), [fov, focus, ap] = this.spl(K(k => [k.fov, k.focus ?? 20, k.ap ?? 0]), t); const b = Math.min(1, p.distanceTo(l) / 12); p.x += Math.sin(t * .83) * .018 * b; p.y += Math.sin(t * 1.21 + 1) * .014 * b; l.x += Math.sin(t * .57) * .05 * b; l.y += Math.sin(t * .71 + 2) * .04 * b; return { p, l, fov, focus: Math.max(.5, focus), ap: Math.max(0, ap), shot: s }; }
  /** One or two weighted poses; two only inside a dissolve. */
  at(t: number): { pose: Pose; w: number }[] { const A = SHOTS.filter(s => t >= s.t0 && t < s.t1 + 1e-6); if (A.length < 2) return [{ pose: this.pose(A[0] ?? SHOTS[SHOTS.length - 1], t), w: 1 }]; const w = sstep(A[1].t0, A[1].t0 + FADE, t); return [{ pose: this.pose(A[0], t), w: 1 - w }, { pose: this.pose(A[1], t), w }].filter(q => q.w > .002); }
  fade(t: number) { return sstep(0, 1.6, t) * (1 - sstep(DURATION - 2.2, DURATION - .15, t)); }
  /** Sight-lines (camera to subject) that crowns must not cross in the wide shots. */
  sights() { const o: { ax: number; az: number; ay: number; bx: number; bz: number; by: number; k: number }[] = []; for (const s of SHOTS) { const fall = s.name.startsWith("Waterfall"), pan = s.name === "Panorama"; if (!fall && !pan) continue; for (let t = s.t0; t <= s.t1; t += .5) { const p = this.pose(s, t).p; o.push({ ax: p.x, az: p.z, ay: p.y, bx: 14, bz: -60, by: fall ? 9 : 12, k: fall ? .20 : .045 }); if (pan) o.push({ ax: p.x, az: p.z, ay: p.y, bx: 5, bz: 24, by: 0, k: .28 }); } } return o; }
  /** Points the planting modules must keep clear. */
  track() { const out: { x: number; y: number; z: number }[] = []; for (const s of SHOTS) for (let t = s.t0; t <= s.t1; t += .12) { const p = this.pose(s, t).p; out.push({ x: p.x, y: p.y, z: p.z }); } return out; }
}
