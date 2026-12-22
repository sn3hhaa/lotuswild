"""Waterfall sheets. Every column is a ballistic trajectory that collides with the real cliff heightfield, so water breaks on the ledges.
UV = (metres across, fall time) so a constant scroll reads as accelerating water. Colour: R edge fade, G turbulence, B layer, A impact."""
import bpy, os, json, numpy as np, lwlib as L
from lwlib import sstep
FALLS = [('main', 14.0, 25.0, 6.4, 1.9, 44), ('main_core', 14.4, 25.0, 3.6, 2.5, 26), ('left', 6.4, 22.5, 2.6, 1.1, 22), ('left2', 3.6, 17.0, 1.5, .9, 16), ('right', 21.6, 23.0, 2.1, 1.1, 20), ('right2', 24.6, 18.0, 1.2, .8, 14)]
# rock ledges in the path of each fall: x, height, half width. The simulation throws water outward off them; Rocks.ts seats a boulder under every one.
LEDGES = {'main': [(12.3, 18.6, 1.0), (15.9, 16.0, 1.15), (13.6, 12.6, 1.25), (16.3, 10.2, .9)], 'main_core': [(13.6, 12.6, 1.25)], 'left': [(7.1, 18.2, .75), (8.1, 13.4, .95), (9.0, 9.9, .7)], 'left2': [(4.9, 13.2, .6), (6.0, 10.0, .65)], 'right': [(20.6, 18.4, .7), (19.6, 14.0, .8)], 'right2': [(22.6, 14.0, .6)]}
def run():
    L.clear('Waterfall'); n = 1025; S = 256.; H = np.fromfile(os.path.join(L.PUB, 'data', 'height.bin'), '<f4').reshape(n, n); O = []; info = []
    def h(x, z): u = np.clip((x/S+.5)*(n-1), 0, n-1.001); v = np.clip((z/S+.5)*(n-1), 0, n-1.001); i, j = u.astype(int), v.astype(int); f, g = u-i, v-j; return (H[j, i]*(1-f)+H[j, i+1]*f)*(1-g)+(H[j+1, i]*(1-f)+H[j+1, i+1]*f)*g
    C = np.array([14., -47.])
    for name, x0, y0, W, sp, nc in FALLS:
        for lay in range(2 if name != 'main_core' else 1):
            zz = np.linspace(-72, -50, 400); hh = h(np.full(400, x0), zz); k = np.argmax((hh[:-1] >= y0 - .45) & (hh[1:] < y0 - .45)) if not name.startswith('main') else np.argmin(abs(zz + 61.4)); p0 = np.array([x0, zz[k]]); d = C - p0; d /= np.linalg.norm(d); d = d * [.35, 1] if name.startswith('main') else d; d /= np.linalg.norm(d); s = np.array([-d[1], d[0]])
            u = np.linspace(-.5, .5, nc) * W; rng = np.random.default_rng(len(name) + lay); nz = L.fbm(u * .9 + 5 * lay, u * 0 + 3 * x0, oct=3, seed=4); nz = nz + .8 * L.fbm(u * 3.1 + 9 * lay, u * 0 + 7 + x0, oct=2, seed=8); LG = LEDGES.get(name, []); seen = [np.zeros(nc, bool) for _ in LG]; HP = [[] for _ in LG]; X = p0[0] + s[0] * u; Z = p0[1] + s[1] * u; Y = np.maximum(h(X, Z) + .10, y0 + .03 if name.startswith('main') else -99) - .0; vf = sp * (1 + .35 * nz) + .35 * lay; vy = np.zeros(nc); turb = np.zeros(nc); T = 118; dt = .034; P = []; TB = []
            for t in range(T):
                P.append(np.stack([X, Y, Z], 1)); TB.append(turb.copy()); vy -= 9.81 * dt * .82; vy = np.maximum(vy, -13); X = X + d[0] * vf * dt; Z = Z + d[1] * vf * dt; Y = Y + vy * dt; g = h(X, Z) + .12 + .10 * lay; hit = (Y < g) & (Y > 7.3); Y = np.where(hit, g, Y); turb = np.where(hit, np.minimum(1, turb + .5), turb * .985); vf = np.where(hit, np.minimum(vf * 1.05 + .35, 2.7), vf * .995); vy = np.where(hit, vy * .34, vy)
                for li, (lx, ly_, lw) in enumerate(LG):
                    k_ = (~seen[li]) & (Y < ly_ + .25 * np.cos(np.clip((X - lx) / lw, -1, 1) * 1.5)) & (np.abs(X - lx) < lw); q_ = 1 - ((X - lx) / lw) ** 2
                    if k_.any(): HP[li].append(np.array([X[k_].mean(), Y[k_].mean(), Z[k_].mean()])); turb = np.where(k_, 1, turb); vf = np.where(k_, np.minimum(vf + .55 * q_ + .15, 3.2), vf); vy = np.where(k_, vy * (.42 - .24 * q_), vy); X = np.where(k_, X + .10 * np.sign(X - lx) * (1 - q_ * .5), X); seen[li] |= k_
            P = np.array(P); TB = np.array(TB)
            for _ in range(2): P[:, 1:-1] = P[:, 1:-1] * .5 + (P[:, 2:] + P[:, :-2]) * .25
            below = P[..., 1] < 6.85; first = np.where(below.any(0), below.argmax(0), T - 1); end = int(first.max()) + 1; P = P[:end]; TB = TB[:end]; m = P.shape[0]; P[..., 1] = np.maximum(P[..., 1], 6.8)
            e = 1 - np.abs(np.linspace(-1, 1, nc)); edge = sstep(0, .30, e)[None] * np.ones((m, 1)); imp = sstep(2.6, 0, P[..., 1] - 7); V = np.stack([P[..., 0], -P[..., 2], P[..., 1]], -1); UV = np.stack(np.broadcast_arrays(u[None], (np.arange(m) * dt)[:, None]), -1); i, j = np.meshgrid(np.arange(m-1), np.arange(nc-1), indexing='ij'); q = (i*nc+j).ravel()
            b = L.MB(); b.add(V, UV, np.stack([q, q+nc, q+nc+1, q+1], 1), np.stack([edge, TB, np.full_like(TB, lay * .5 + (.25 if name == 'main_core' else 0)), imp], -1).reshape(-1, 4)); O.append(L.put(b.obj(f'fall_{name}_{lay}', [L.mat('M_fall', (.75, .85, .88), .25)]), 'Waterfall'))
            if lay == 0: info.append(dict(name=name, w=W, foot=P[-1].mean(0).round(2).tolist(), top=P[0].mean(0).round(2).tolist(), hits=[[*np.mean(q, 0).round(2).tolist(), LG[i][2]] for i, q in enumerate(HP) if q]))
    json.dump(info, open(os.path.join(L.PUB, 'data', 'falls.json'), 'w')); [print(f['name'], 'foot', f['foot'], 'top', f['top'], 'ledge hits', len(f['hits'])) for f in info]; L.look((14, 55, 14), 34, 78, 6); L.redraw(); L.export(O, 'waterfall.glb')
