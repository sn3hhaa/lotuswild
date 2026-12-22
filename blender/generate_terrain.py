"""World layout + terrain. Units metres. Data is in Three.js axes: x east, z south, y up. Blender shows y=-z.
One watershed: upper stream -> falls -> basin -> cascading stream -> lotus pond -> outlet, plus two hidden pools."""
import numpy as np, json, os
import lwlib as L
from lwlib import fbm, sstep, mix
N = 1025; SIZE = 256.0
ax = np.linspace(-SIZE / 2, SIZE / 2, N); X, Z = np.meshgrid(ax, ax)
FALL = dict(x=14.0, z=-62.0, lip=25.0, base=7.0)
STREAMS = {  # x, z, water level, half width
 'upper':  [(34,-127,29.5,1.8),(26,-108,27.6,2.0),(18,-90,26.4,2.2),(15,-76,25.6,2.6),(14,-66,25.15,3.6),(14,-61.5,25.0,4.6)],
 'main':   [(14,-45,7.0,3.6),(11,-38,6.9,2.7),(4,-32,6.1,2.3),(-5,-27,5.3,2.6),(-12,-20,4.5,2.2),(-14,-11,3.7,2.5),(-9,-3,2.8,2.1),(-1,4,1.8,2.4),(3,12,.8,2.5),(4,21,.05,3.4),(4,27,0,4.5)],
 'outlet': [(25,52,0,3.4),(34,60,-.15,2.4),(46,67,-.9,2.0),(62,78,-2.0,2.2),(84,92,-3.2,2.2),(127,116,-5.0,2.4)],
 'pool_w': [(-33,-6,3.3,2.2),(-29,2,3.0,1.0),(-26,11,2.0,.9),(-22,20,1.0,1.0),(-16,30,.05,1.6),(-12,35,0,2.0)],
 'pool_e': [(39,-30,8.6,2.0),(34,-36,8.3,1.0),(28,-42,7.6,1.0),(22,-47,7.02,1.6)] }
POOLS = [dict(name='lotus', x=4, z=42, rx=28, rz=19, level=0.0, depth=2.3, seed=3), dict(name='basin', x=14, z=-51, rx=10.5, rz=8.5, level=7.0, depth=2.6, seed=9),
 dict(name='west', x=-35, z=-10, rx=6.5, rz=5.0, level=3.3, depth=1.2, seed=14), dict(name='east', x=41, z=-28, rx=5.2, rz=6.0, level=8.6, depth=1.1, seed=21)]
PATH = [(-70,118),(-58,100),(-50,84),(-42,70),(-34,58),(-30,44),(-33,30),(-34,18),(-24,-2),(-22,-18),(-12,-32),(0,-42)]
def catmull(P, step=.4):
    P = np.array(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i-1:i+3]; n = max(2, int(np.hypot(*(c - b)[:2]) / step)); t = np.linspace(0, 1, n, endpoint=False)[:, None]
        out.append(.5 * (2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t*t + (3*b - a - 3*c + d)*t**3))
    return np.vstack(out + [P[-1:]])
def cascade(lv, s, every, drop_frac=.72, seed=0):
    """Turn a smooth fall into gentle runs separated by short drops."""
    rng = np.random.default_rng(seed); out = lv.copy(); S = s[-1]; edges = [0]
    while edges[-1] < S: edges.append(edges[-1] + every * rng.uniform(.7, 1.35))
    for a, b in zip(edges, edges[1:]):
        m = (s >= a) & (s < b)
        if not m.any(): continue
        la, lb = np.interp([a, min(b, S)], s, lv); t = (s[m] - a) / (b - a); out[m] = la + (lb - la) * ((1 - drop_frac) * t + drop_frac * sstep(.80, 1.0 , t))
    return np.minimum.accumulate(out)
def dist_poly(px, pz, S):
    """distance + nearest index for grid points near a polyline, chunked."""
    d = np.full(px.shape, 1e9); idx = np.zeros(px.shape, int)
    for k in range(0, len(S), 24):
        seg = S[k:k + 24]; lo, hi = seg[:, :2].min(0) - 34, seg[:, :2].max(0) + 34; m = (px > lo[0]) & (px < hi[0]) & (pz > lo[1]) & (pz < hi[1])
        if not m.any(): continue
        D = np.hypot(px[m][:, None] - seg[None, :, 0], pz[m][:, None] - seg[None, :, 1]); j = D.argmin(1); v = D[np.arange(len(j)), j]; dm = d[m]; im = idx[m]; b = v < dm; dm[b] = v[b]; im[b] = j[b] + k; d[m] = dm; idx[m] = im
    return d, idx
def build():
    wx = X + 7 * fbm(X / 38, Z / 38, oct=3, seed=5); wz = Z + 7 * fbm(X / 38, Z / 38, oct=3, seed=6)
    H = 5.5 + 7.5 * fbm(wx / 62, wz / 62, oct=4, seed=1) + 1.5 * fbm(X / 14, Z / 14, oct=4, seed=2)
    H += 13 * sstep(48, 122, np.abs(X - 2)) ** 1.2 + 9 * sstep(70, 120, Z) * sstep(-20, 10, X) - .9 * 0            # valley walls, viewpoint ridge
    H += -4.5 * sstep(20, 90, Z) * sstep(30, 80, X) + 5 * sstep(-10, -60, Z)
    # amphitheatre cliff around the basin
    cx, cz = 14, -47; th = np.arctan2(Z - cz, X - cx); r = np.hypot(X - cx, (Z - cz)); nr = r + 2.4 * fbm(X / 7, Z / 7, oct=4, seed=31) - 1.2
    north = sstep(-.05, .75, -np.sin(th)) ; edge = 13.2 + 5.5 * (1 - north) + 1.6 * np.sin(th * 5 + 1)
    c = np.clip((nr - edge) / 5.0, 0, 1); steps = 4; q = c * steps; c = (np.floor(q) + sstep(.38, .86, q - np.floor(q))) / steps     # ledges
    top = 24.6 + 1.7 * fbm(X / 18, Z / 18, oct=4, seed=33) + .055 * np.clip(-Z - 62, 0, 99)
    wn = north * (1 - sstep(44, 74, np.abs(X - 14))) ; H = mix(H, mix(np.minimum(H, 9.2), np.maximum(top, H), c), wn)
    lev = np.full(X.shape, -1000.0); water = np.full(X.shape, 99.0); meta = {'streams': {}, 'pools': []}
    # streams
    for k, (name, P) in enumerate(STREAMS.items()):
        S = catmull(P); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(S[:, :2], axis=0).T))])
        if name != 'upper': S[:, 2] = cascade(S[:, 2], s, 6.2 if name == 'main' else 4.2, seed=k + 2)
        S[:, 3] *= 1 + .22 * fbm(s / 3.1, s * 0, oct=2, seed=60 + k)
        d, i = dist_poly(X, Z, S); lv = S[i, 2]; w = S[i, 3] * (1 + .25 * fbm(X / 2.2, Z / 2.2, oct=2, seed=70 + k)); t = d / w
        bed = lv - (.62 if name != 'main' else .72) * np.clip(1 - t ** 2, 0, 1) + .10 * fbm(X / .9, Z / .9, oct=3, seed=80)
        bank = lv + .10 + (d - w) * .30 + .5 * fbm(X / 3, Z / 3, oct=3, seed=81) * sstep(0, 3, d - w)
        reach = {'main': 11, 'outlet': 20}.get(name, 6); b = sstep(w + 1, w + reach, d); ground = mix(bank, H, b)
        if name == 'upper': ground = mix(np.minimum(bank, H + 1), H, b)
        m = d < w + reach; H = np.where(m, np.where(d < w, np.minimum(bed, ground), ground), H); near = d < w + 3.0; closer = near & (d - w < water); lev = np.where(closer, lv, lev); water = np.where(d - w < water, np.minimum(water, d - w), water)
        meta['streams'][name] = dict(pts=np.round(S, 3).tolist())
    # pools
    for p in POOLS:
        a = np.arctan2(Z - p['z'], X - p['x']); e = np.hypot((X - p['x']) / p['rx'], (Z - p['z']) / p['rz']); ca, sa = np.cos(a) * 1.7, np.sin(a) * 1.7
        lob = 1 + .34 * fbm(ca, sa, oct=3, seed=p['seed']) + .05 * fbm(X / 2.6, Z / 2.6, oct=3, seed=p['seed'] + 1); t = e / lob; sc = min(p['rx'], p['rz']); d = (t - 1) * sc
        bed = p['level'] - p['depth'] * sstep(0, 1, np.clip(1 - t, 0, 1) * 1.9) ** .8 + .12 * fbm(X / 1.6, Z / 1.6, oct=3, seed=90) * sstep(0, 1.5, -d)
        bank = p['level'] + np.clip(d, 0, 99) * .16 + .55 * np.clip(fbm(X / 4, Z / 4, oct=3, seed=91), -.2, 1) * sstep(.4, 3, d); reach = 13 if p['name'] == 'lotus' else 5
        g = mix(bank, H, sstep(.5, reach, d));
        if p['name'] == 'basin': g = np.where(H > p['level'] + 1.5, H, g)
        openm = water < 0; g = np.where(openm & (d > 0), np.minimum(H, g), g); H = np.where(d < 0, np.minimum(bed, np.where(openm, H, 99)), np.where(d < reach, g, H))
        cl = (d < 3) & (d < water + .5); lev = np.where(cl, p['level'], lev); water = np.minimum(water, d)
        ang = np.linspace(-np.pi, np.pi, 96, endpoint=False); lo = 1 + .34 * fbm(np.cos(ang) * 1.7, np.sin(ang) * 1.7, oct=3, seed=p['seed'])
        meta['pools'].append({**p, 'outline': np.round(np.stack([p['x'] + np.cos(ang) * p['rx'] * lo, p['z'] + np.sin(ang) * p['rz'] * lo], 1), 3).tolist()})
    # path
    S = catmull([(a, b, 0, 0) for a, b in PATH]); d, _ = dist_poly(X, Z, S); pm = 1 - sstep(.7, 2.0, d + .7 * fbm(X / 2, Z / 2, oct=3, seed=95)); pm *= sstep(.6, 2, water)
    H = H - .10 * pm + (.09 * fbm(X / 1.1, Z / 1.1, oct=4, seed=96) + .22 * np.clip(fbm(X / 3.2, Z / 3.2, oct=3, seed=97), 0, 1)) * (1 - pm) * sstep(.1, 1.5, water)
    meta['path'] = np.round(S[:, :2], 3).tolist(); meta['fall'] = FALL; meta['size'] = SIZE; meta['n'] = N
    gx, gz = np.gradient(H, SIZE / (N - 1)); slope = np.hypot(gx, gz)
    return H, lev, water, pm, slope, meta
def save():
    H, lev, water, pm, slope, meta = build(); D = os.path.join(L.PUB, 'data'); os.makedirs(D, exist_ok=True)
    H.astype('<f4').tofile(os.path.join(D, 'height.bin')); lev[::2, ::2].astype('<f4').tofile(os.path.join(D, 'level.bin')); np.clip(water, -40, 40)[::2, ::2].astype('<f4').tofile(os.path.join(D, 'waterdist.bin'))
    wet = 1 - sstep(-.2, 2.6, water); L.png(os.path.join(D, 'mask.png'), np.stack([wet, pm, sstep(.75, 1.5, slope), sstep(.15, .5, L.fbm(X / 9, Z / 9, oct=4, seed=101) * .5 + .5)], -1)[:-1, :-1][::2, ::2][:, :, :3])
    json.dump(meta, open(os.path.join(D, 'layout.json'), 'w')); return H, lev, water, pm, slope, meta
if __name__ == '__main__':
    import time; t = time.time(); H, lev, water, pm, slope, meta = save(); print(f'terrain {time.time()-t:.1f}s  h {H.min():.1f}..{H.max():.1f}')
    g = np.clip(slope * .6, 0, 1); sh = np.clip(.5 + .5 * np.gradient(H, axis=1) * 3 + .2 * np.gradient(H, axis=0) * 3, 0, 1); el = (H - H.min()) / (H.max() - H.min())
    im = np.stack([sh * (.4 + .5 * el), sh * (.5 + .35 * el), sh * (.35 + .3 * el)], -1); im[(water < 0)] = [.1, .35, .6]; im[pm > .5] *= [1.5, 1.2, .8]
    L.png(os.path.join(L.ROOT, '.cache', 'terrain_preview.png'), im)
    for n, s in meta['streams'].items(): a = np.array(s['pts']); print(n, len(a), 'level', a[0, 2], '->', a[-1, 2])
