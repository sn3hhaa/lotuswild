import type { AssetManager } from '../core/AssetManager'; import { clamp } from '../core/util';
type Stem = { src: AudioBufferSourceNode; g: GainNode };
const N = ['forest', 'pond', 'stream', 'waterfall', 'music'] as const; type Name = typeof N[number];
/** Original synthesised stems, mixed live from the listener's distance to each body of water. */
export class AudioManager {
  private cx?: AudioContext; private bufs: Partial<Record<Name, AudioBuffer>> = {}; private st: Partial<Record<Name, Stem>> = {}; private master!: GainNode; on = false; private banks: { x: number; z: number; y: number }[] = [];
  constructor(private A: AssetManager) { for (const k in A.layout.streams) A.layout.streams[k].pts.forEach((p, i) => { if (i % 4 === 0) this.banks.push({ x: p[0], z: p[1], y: p[2] }); }); }
  /** Browsers only start audio after a gesture, so this is called from a button. */
  async start() {
    if (!this.cx) { const c = this.cx = new AudioContext(); this.master = c.createGain(); this.master.gain.value = 0; this.master.connect(c.destination); await Promise.all(N.map(async k => { this.bufs[k] = await c.decodeAudioData(await (await fetch(`/audio/${k}.ogg`)).arrayBuffer()); })); for (const k of N) if (k !== 'music') this.play(k, 0, true); this.music(0, true); }
    await this.cx.resume(); this.on = true; this.master.gain.setTargetAtTime(.9, this.cx.currentTime, .6);
  }
  mute() { if (this.cx) this.master?.gain.setTargetAtTime(0, this.cx.currentTime, .2); this.on = false; }
  private play(k: Name, at: number, loop: boolean) { const c = this.cx!, src = c.createBufferSource(), g = c.createGain(); src.buffer = this.bufs[k]!; src.loop = loop; g.gain.value = 0; src.connect(g).connect(this.master); src.start(0, at % src.buffer!.duration); this.st[k] = { src, g }; }
  /** Restart the score, aligned to film time while the film plays. */
  music(at = 0, loop = false) { if (!this.cx || !this.bufs.music) return; const o = this.st.music; if (o) { o.g.gain.setTargetAtTime(0, this.cx.currentTime, .3); o.src.stop(this.cx.currentTime + 1.5); } this.play('music', at, loop); }
  update(x: number, y: number, z: number, film: boolean) {
    if (!this.cx || !this.on) return; const L = this.A.layout, t = this.cx.currentTime, set = (k: Name, v: number) => this.st[k]?.g.gain.setTargetAtTime(v, t, .5), near = (d: number, r: number) => 1 / (1 + (d / r) ** 2); let sd = 1e3; for (const b of this.banks) sd = Math.min(sd, Math.hypot(b.x - x, b.z - z, b.y - y));
    const pd = Math.max(0, Math.hypot(x - L.pools[0].x, z - L.pools[0].z) - 18), fd = Math.hypot(x - L.fall.x, y - 10, z - L.fall.z), w = near(fd, 13); set('waterfall', .95 * w); set('stream', .75 * near(sd, 4.5) * (1 - .6 * w)); set('pond', .55 * near(pd, 9)); set('forest', .75 * clamp(1 - .65 * w, .2, 1)); set('music', film ? .62 : .30);
  }
}
