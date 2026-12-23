import * as THREE from 'three'; import { World } from './core/World'; import { AudioManager } from './audio/AudioManager'; import { DURATION } from './cinematic/ShotManager';
const q = new URLSearchParams(location.search), $ = (s: string) => document.getElementById(s)!, canvas = document.querySelector('canvas')!, W = new World(), hi = q.has('render'), dev = q.has('fps');
const Q = hi ? { shadow: 4096, msaa: 4, lod: 1.35 } : dev ? { shadow: 4096, msaa: 4, lod: 1 } : { shadow: 2048, msaa: 2, lod: .62 }; let res = dev ? Math.min(devicePixelRatio, 1.25) : Math.min(devicePixelRatio, 1);
const size = () => W.sm.setSize(Math.round(+(q.get('w') ?? innerWidth * res)), Math.round(+(q.get('h') ?? innerHeight * res)));
await W.build(canvas, Q, (f, s) => { $('status').textContent = s; $('bar').style.transform = `scaleX(${f})`; }); if (!hi && !dev) W.sm.steps = 16; size(); addEventListener('resize', size);
const cam = W.sm.cam, V = (a: number[]) => new THREE.Vector3(...a), audio = new AudioManager(W.A), body = document.body;
const api = { W, THREE, cam, ready: true, paused: hi, t: 0, at(p: number[], l: number[], fov = 45, look = {}) { cam.position.copy(V(p)); cam.up.set(0, 1, 0); cam.lookAt(V(l)); cam.fov = fov; cam.updateProjectionMatrix(); Object.assign(W.sm.look, look); }, frame(t: number, n = 1) { for (let j = 0; j < n; j++) W.frame(t, 1 / 60, j, n); return W.sm.r.info.render; }, shot: (t: number, n = 4) => W.shot(t, n) }; (window as any).lw = api;
// plays the 82 second film the frames are rendered from
let ft = 0;
const sync = () => { $('snd').textContent = audio.on ? 'Sound on' : 'Sound off'; $('snd').setAttribute('aria-pressed', String(audio.on)); }, sound = async () => { try { await audio.start(); audio.music(ft); } catch { audio.mute(); } sync(); };
$('film').onclick = () => { body.classList.add('in'); ft = 0; void sound(); }; $('snd').onclick = () => { if (audio.on) { audio.mute(); sync(); } else void sound(); };
let idle = 0; for (const n of ['pointermove', 'keydown', 'pointerdown']) addEventListener(n, () => { idle = 0; body.classList.remove('idle'); }); setInterval(() => { if (++idle > 3) body.classList.add('idle'); }, 1000);
body.classList.add('ready'); console.log(W.info); if (dev || hi) body.classList.add('dev'); api.at([-6, 2.4, 66], [6, .6, 38]); let last = performance.now(), avg = 30, cool = 0;
const loop = (n: number) => {
  requestAnimationFrame(loop); const fps = +(q.get('fps') ?? 60); if (n - last < 1000 / fps - 2) return; const ms = n - last, dt = Math.min(.1, ms / 1000); last = n; if (api.paused || document.hidden) return; api.t += dt;
  if (dev || hi) { W.shot((api.t * 1) % DURATION, 1); return; }
  // steer resolution toward a steady frame rate
  avg += (Math.min(ms, 200) - avg) * .05; if (++cool > 50) { if (avg > 38 && res > .5) { res = Math.max(.5, res * .86); size(); cool = 0; } else if (avg < 19 && res < Math.min(devicePixelRatio, 1.5)) { res *= 1.1; size(); cool = 0; } }
  const inside = body.classList.contains('in'); ft = inside ? ft + dt : 24 + (api.t * .5) % 8; if (ft >= DURATION) { ft = 0; audio.music(0); } W.shot(ft, 1);
  audio.update(cam.position.x, cam.position.y, cam.position.z);
};
requestAnimationFrame(loop);
