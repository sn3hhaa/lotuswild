import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
export interface Layout {
  streams: Record<string, { pts: number[][] }>; path: number[][]; size: number; n: number;
  pools: { name: string; x: number; z: number; rx: number; rz: number; level: number; depth: number; outline: number[][] }[]; fall: { x: number; z: number; lip: number; base: number };
}
const SURF = ['floor', 'soil', 'moss', 'rock', 'riverbed', 'bark_oak', 'bark_beech'];
/** Loads every generated asset: GLB meshes from Blender, texture sets, and the terrain data that both tools share. */
export class AssetManager {
  geo = new Map<string, THREE.BufferGeometry>(); tex: Record<string, THREE.Texture> = {}; surfA!: THREE.DataArrayTexture; surfN!: THREE.DataArrayTexture;
  height!: Float32Array; level!: Float32Array; wdist!: Float32Array; layout!: Layout; progress: (f: number) => void = () => {};
  async load() {
    const jobs: Promise<unknown>[] = []; let done = 0; const J = <T>(p: Promise<T>) => { jobs.push(p.then(r => { this.progress(++done / jobs.length); return r; })); };
    const bin = async (n: string) => new Float32Array(await (await fetch(`/data/${n}.bin`)).arrayBuffer());
    J(bin('height').then(a => { this.height = a; })); J(bin('level').then(a => { this.level = a; })); J(bin('waterdist').then(a => { this.wdist = a; })); J(fetch('/data/layout.json').then(r => r.json()).then(l => { this.layout = l; }));
    const draco = new DRACOLoader().setDecoderPath('/draco/'), gl = new GLTFLoader().setDRACOLoader(draco);
    for (const m of ['trees', 'rocks', 'lotus', 'vegetation', 'wildlife', 'waterfall']) J(gl.loadAsync(`/models/${m}.glb`).then(g => { g.scene.updateMatrixWorld(true); g.scene.traverse(o => { const q = o as THREE.Mesh; if (q.isMesh) this.geo.set(q.name, this.clean(q.geometry)); }); }));
    const tl = new THREE.TextureLoader(); const T = (n: string, srgb: boolean, rep = true) => J(tl.loadAsync(`/textures/${n}.png`).then(t => { t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = 8; t.flipY = false; if (rep) t.wrapS = t.wrapT = THREE.RepeatWrapping; this.tex[n] = t; }));
    for (const c of ['leaf_oak', 'leaf_beech', 'leaf_fine', 'fern', 'ivy']) { T(c + '_a', true, c === 'ivy'); T(c + '_n', false, c === 'ivy'); } T('noise', false); T('water_n', false); T('fall', false);
    J(tl.loadAsync('/data/mask.png').then(t => { t.flipY = false; this.tex.mask = t; }));
    J(this.array(SURF.map(s => s + '_a'), true).then(t => { this.surfA = t; })); J(this.array(SURF.map(s => s + '_n'), false).then(t => { this.surfN = t; }));
    await Promise.all(jobs); draco.dispose(); this.buildCanopy([]);
  }
  private clean(g: THREE.BufferGeometry) { g.deleteAttribute('tangent'); const c = g.getAttribute('color') ?? g.getAttribute('color_1'); if (c) g.setAttribute('color', c); g.computeBoundingSphere(); g.computeBoundingBox(); return g; }
  private async array(names: string[], srgb: boolean) {
    const S = 1024, data = new Uint8Array(S * S * 4 * names.length), cv = new OffscreenCanvas(S, S), cx = cv.getContext('2d', { willReadFrequently: true })!;
    await Promise.all(names.map(async n => createImageBitmap(await (await fetch(`/textures/${n}.png`)).blob(), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }))).then(b => b.forEach((im, i) => { cx.drawImage(im, 0, 0, S, S); data.set(cx.getImageData(0, 0, S, S).data, i * S * S * 4); }));
    const t = new THREE.DataArrayTexture(data, S, S, names.length); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
  }
  /** Bilinear terrain height. */
  heightAt(x: number, z: number) { return this.sample(this.height, this.layout.n, x, z); }
  waterDist(x: number, z: number) { return this.sample(this.wdist, 513, x, z); }
  levelAt(x: number, z: number) { const n = 513, S = this.layout.size, i = Math.min(n - 1, Math.max(0, Math.round((x / S + .5) * (n - 1)))), j = Math.min(n - 1, Math.max(0, Math.round((z / S + .5) * (n - 1)))); return this.level[j * n + i]; }
  private sample(a: Float32Array, n: number, x: number, z: number) { const S = this.layout.size, u = Math.min(n - 1.001, Math.max(0, (x / S + .5) * (n - 1))), v = Math.min(n - 1.001, Math.max(0, (z / S + .5) * (n - 1))), i = u | 0, j = v | 0, f = u - i, g = v - j, k = j * n + i; return (a[k] * (1 - f) + a[k + 1] * f) * (1 - g) + (a[k + n] * (1 - f) + a[k + n + 1] * f) * g; }
  normalAt(x: number, z: number, e = .5, o = new THREE.Vector3()) { return o.set(this.heightAt(x - e, z) - this.heightAt(x + e, z), 2 * e, this.heightAt(x, z - e) - this.heightAt(x, z + e)).normalize(); }
  /** Level of the nearest water (searching outward), used by the camera rig. */
  waterLevel(x: number, z: number) { for (let r = 0; r < 26; r += .5) for (let k = 0; k < (r ? 12 : 1); k++) { const l = this.levelAt(x + Math.cos(k * .5236) * r, z + Math.sin(k * .5236) * r); if (l > -50) return l; } return this.heightAt(x, z); }
  track: { x: number; y: number; z: number }[] = []; private tg = new Map<string, { x: number; y: number; z: number }[]>();
  setTrack(t: { x: number; y: number; z: number }[]) { this.track = t; for (const p of t) { const k = `${Math.floor(p.x / 8)},${Math.floor(p.z / 8)}`; (this.tg.get(k) ?? this.tg.set(k, []).get(k)!).push(p); } }
  /** True if something of radius r and height h standing here would obstruct the camera. */
  blocks(x: number, z: number, r: number, h: number) { const g = this.heightAt(x, z), a = Math.floor(x / 8), b = Math.floor(z / 8); for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) for (const p of this.tg.get(`${a + i},${b + j}`) ?? []) if (Math.hypot(p.x - x, p.z - z) < r && p.y < g + h) return true; return false; }
  sight: { ax: number; az: number; ay: number; bx: number; bz: number; by: number; k: number }[] = [];
  /** True if a crown of radius r and height h standing here would cover the subject of a wide shot. */
  hides(x: number, z: number, r: number, h: number) { const g = this.heightAt(x, z); return this.sight.some(s => { const dx = s.bx - s.ax, dz = s.bz - s.az, l2 = dx * dx + dz * dz, u = ((x - s.ax) * dx + (z - s.az) * dz) / l2; if (u < 0 || u > .97) return false; const d = Math.hypot(s.ax + dx * u - x, s.az + dz * u - z); return d < r * .85 + s.k * Math.sqrt(l2) * u && g + h > s.ay + (s.by - s.ay) * u - 2.5; }); }
  canopy!: THREE.DataTexture; canopyF!: Float32Array;
  /** Crown density splatted top-down, used for ambient occlusion, distant shade and light-loving plant placement. */
  buildCanopy(crowns: { x: number; z: number; r: number; d: number }[]) {
    const n = 512, S = this.layout.size, F = new Float32Array(n * n); for (const c of crowns) { const R = c.r * 1.25 / S * n, cx = (c.x / S + .5) * n, cz = (c.z / S + .5) * n; for (let j = Math.max(0, cz - R | 0); j <= Math.min(n - 1, cz + R); j++) for (let i = Math.max(0, cx - R | 0); i <= Math.min(n - 1, cx + R); i++) { const q = Math.hypot(i - cx, j - cz) / R; if (q < 1) F[j * n + i] += (1 - q * q) * c.d; } }
    for (let i = 0; i < F.length; i++) F[i] = 1 - Math.exp(-F[i] * 1.25); this.canopyF = F; const D = new Uint8Array(n * n * 4); for (let i = 0; i < F.length; i++) D[i * 4] = F[i] * 255; this.canopy ??= new THREE.DataTexture(D, n, n); this.canopy.image.data = D as any; this.canopy.minFilter = this.canopy.magFilter = THREE.LinearFilter; this.canopy.needsUpdate = true;
  }
  canopyAt(x: number, z: number) { const n = 512, S = this.layout.size, i = Math.min(n - 1, Math.max(0, (x / S + .5) * n | 0)), j = Math.min(n - 1, Math.max(0, (z / S + .5) * n | 0)); return this.canopyF[j * n + i]; }
}
