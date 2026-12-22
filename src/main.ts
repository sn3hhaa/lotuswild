import * as THREE from 'three'; import { World } from './core/World'; import { AudioManager } from './audio/AudioManager'; import { DURATION } from './cinematic/ShotManager'; import { clamp } from './core/util';
const q = new URLSearchParams(location.search), $ = (s: string) => document.getElementById(s)!, canvas = document.querySelector('canvas')!, W = new World(), hi = q.has('render'), dev = q.has('fps');
const Q = hi ? { shadow: 4096, msaa: 4, lod: 1.35 } : dev ? { shadow: 4096, msaa: 4, lod: 1 } : { shadow: 2048, msaa: 2, lod: .62 }; let res = dev ? Math.min(devicePixelRatio, 1.25) : Math.min(devicePixelRatio, 1);
const size = () => W.sm.setSize(Math.round(+(q.get('w') ?? innerWidth * res)), Math.round(+(q.get('h') ?? innerHeight * res)));
await W.build(canvas, Q, (f, s) => { $('status').textContent = s; $('bar').style.transform = `scaleX(${f})`; }); if (!hi && !dev) W.sm.steps = 16; size(); addEventListener('resize', size);
const cam = W.sm.cam, V = (a: number[]) => new THREE.Vector3(...a), audio = new AudioManager(W.A), body = document.body;
const api = { W, THREE, cam, ready: true, paused: hi, t: 0, at(p: number[], l: number[], fov = 45, look = {}) { cam.position.copy(V(p)); cam.up.set(0, 1, 0); cam.lookAt(V(l)); cam.fov = fov; cam.updateProjectionMatrix(); Object.assign(W.sm.look, look); }, frame(t: number, n = 1) { for (let j = 0; j < n; j++) W.frame(t, 1 / 60, j, n); return W.sm.r.info.render; }, shot: (t: number, n = 4) => W.shot(t, n) }; (window as any).lw = api;
// two ways to visit: the 82 second film, or walking freely
let mode: 'film' | 'explore' = 'film', ft = 0, yaw = 0, pitch = 0; const keys = new Set<string>(), vel = new THREE.Vector3(), eye = new THREE.Vector3();
const setMode = (m: typeof mode) => { mode = m; body.dataset.mode = m; if (m === 'explore') { eye.copy(cam.position); const d = cam.getWorldDirection(new THREE.Vector3()); yaw = Math.atan2(-d.x, -d.z); pitch = Math.asin(clamp(d.y, -1, 1)); Object.assign(W.sm.look, { aperture: 0, fade: 1, exposure: .8, fog: .7 }); W.U.uSunDir.value.set(.5, .72, -.42).normalize(); } else { ft = 0; audio.music(0); } };
const sync = () => { $('snd').textContent = audio.on ? 'Sound on' : 'Sound off'; $('snd').setAttribute('aria-pressed', String(audio.on)); }, sound = async () => { try { await audio.start(); if (mode === 'film') audio.music(ft); } catch { audio.mute(); } sync(); }, go = (m: typeof mode) => { body.classList.add('in'); setMode(m); void sound(); };
$('film').onclick = () => go('film'); $('walk').onclick = () => go('explore'); $('mFilm').onclick = () => setMode('film'); $('mWalk').onclick = () => setMode('explore'); $('snd').onclick = () => { if (audio.on) { audio.mute(); sync(); } else void sound(); };
addEventListener('keydown', e => { if ((e.target as HTMLElement).tagName === 'BUTTON' && (e.key === ' ' || e.key === 'Enter')) return; keys.add(e.code); if (mode === 'film' && body.classList.contains('in') && /^(Key[WASDQE]|Arrow)/.test(e.code)) setMode('explore'); if (e.code === 'KeyH') body.classList.toggle('bare'); }); addEventListener('keyup', e => keys.delete(e.code)); addEventListener('blur', () => keys.clear());
let drag = false; canvas.addEventListener('pointerdown', e => { drag = true; canvas.setPointerCapture(e.pointerId); }); canvas.addEventListener('pointerup', () => { drag = false; }); canvas.addEventListener('pointercancel', () => { drag = false; }); canvas.addEventListener('pointermove', e => { if (!drag || mode !== 'explore') return; yaw -= e.movementX * .0032; pitch = clamp(pitch - e.movementY * .0028, -1.35, 1.35); });
let idle = 0; for (const n of ['pointermove', 'keydown', 'pointerdown']) addEventListener(n, () => { idle = 0; body.classList.remove('idle'); }); setInterval(() => { if (++idle > 3) body.classList.add('idle'); }, 1000);
const explore = (dt: number) => {
  const k = (...c: string[]) => c.some(x => keys.has(x)) ? 1 : 0, f = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown'), s = k('KeyD', 'ArrowRight') - k('KeyA', 'ArrowLeft'), u = k('KeyE', 'Space') - k('KeyQ', 'KeyC'), sp = k('ShiftLeft', 'ShiftRight') ? 9 : 3.4, sn = Math.sin(yaw), cs = Math.cos(yaw);
  vel.lerp(new THREE.Vector3((-sn * f + cs * s) * sp, u * sp * .7, (-cs * f - sn * s) * sp), 1 - Math.exp(-dt * 5)); eye.addScaledVector(vel, dt); eye.x = clamp(eye.x, -108, 108); eye.z = clamp(eye.z, -100, 118); const lv = W.A.levelAt(eye.x, eye.z), g = Math.max(W.A.heightAt(eye.x, eye.z) + 1.5, lv > -50 ? lv + .7 : -99); if (eye.y < g) eye.y += (g - eye.y) * (1 - Math.exp(-dt * 9)); eye.y = Math.min(eye.y, 46);
  // eyes adjust: brighter under the canopy, calmer over open water
  const L = W.A.layout, open = Math.max(clamp(1 - (Math.hypot(eye.x - L.pools[0].x, eye.z - L.pools[0].z) - 24) / 22, 0, 1), clamp(1 - (Math.hypot(eye.x - L.fall.x, eye.z - L.fall.z) - 16) / 20, 0, 1)), lk = W.sm.look; lk.exposure += (1.75 - open * .95 - lk.exposure) * (1 - Math.exp(-dt * 1.6));
  cam.position.copy(eye); cam.rotation.set(pitch, yaw, 0, 'YXZ'); cam.fov = 50; cam.updateProjectionMatrix();
};
body.classList.add('ready'); console.log(W.info); if (dev || hi) body.classList.add('dev'); api.at([-6, 2.4, 66], [6, .6, 38]); let last = performance.now(), avg = 30, cool = 0;
const loop = (n: number) => {
  requestAnimationFrame(loop); const fps = +(q.get('fps') ?? 60); if (n - last < 1000 / fps - 2) return; const ms = n - last, dt = Math.min(.1, ms / 1000); last = n; if (api.paused || document.hidden) return; api.t += dt;
  if (dev || hi) { W.shot((api.t * 1) % DURATION, 1); return; }
  // steer resolution toward a steady frame rate
  avg += (Math.min(ms, 200) - avg) * .05; if (++cool > 50) { if (avg > 38 && res > .5) { res = Math.max(.5, res * .86); size(); cool = 0; } else if (avg < 19 && res < Math.min(devicePixelRatio, 1.5)) { res *= 1.1; size(); cool = 0; } }
  const inside = body.classList.contains('in'); if (mode === 'film') { ft = inside ? ft + dt : 24 + (api.t * .5) % 8; if (ft >= DURATION) { ft = 0; audio.music(0); } W.shot(ft, 1); } else { explore(dt); W.frame(api.t, dt); }
  audio.update(cam.position.x, cam.position.y, cam.position.z, mode === 'film');
};
requestAnimationFrame(loop);
