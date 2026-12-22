"""Procedural trees. One skeleton per variant, meshed at 3 LODs. Vertex colour: R wind sway, G branch phase, B occlusion, A leaf tint/moss."""
import bpy, numpy as np, math, lwlib as L
from lwlib import mix, sstep
V3 = lambda *a: np.array(a, float)
def unit(v): return v / (np.linalg.norm(v) + 1e-9)
def perp(d, rng): r = rng.normal(size=3); return unit(r - d * r.dot(d))
def rot(v, k, a): return v * math.cos(a) + np.cross(k, v) * math.sin(a) + k * k.dot(v) * (1 - math.cos(a))
SPECIES = {
 # H height, R trunk radius, clear = first branch fraction, spread, twist = curvature noise, trop = upward pull
 'oak1':    dict(H=19, R=.95, clear=.24, n=(11, 7, 6), ln=(.60, .52, .44), ang=(68, 50, 46), twist=.34, trop=.10, roots=9, flare=1.15, card='leaf_oak', size=1.55, bark='oak', dens=1.0),
 'oak2':    dict(H=22, R=1.15, clear=.28, n=(12, 7, 6), ln=(.55, .50, .44), ang=(62, 52, 46), twist=.42, trop=.12, roots=10, flare=1.3, card='leaf_oak', size=1.6, bark='oak', dens=1.0),
 'oak3':    dict(H=16, R=.80, clear=.20, n=(10, 7, 6), ln=(.70, .52, .44), ang=(76, 50, 46), twist=.46, trop=.08, roots=8, flare=1.0, card='leaf_oak', size=1.45, bark='oak', dens=.95),
 'beech1':  dict(H=25, R=.52, clear=.42, n=(16, 6, 5), ln=(.30, .52, .46), ang=(58, 46, 44), twist=.13, trop=.16, roots=6, flare=.7, card='leaf_beech', size=1.35, bark='beech', dens=1.0),
 'beech2':  dict(H=28, R=.62, clear=.50, n=(15, 6, 5), ln=(.27, .52, .46), ang=(54, 46, 44), twist=.10, trop=.18, roots=7, flare=.8, card='leaf_beech', size=1.4, bark='beech', dens=1.0),
 'beech3':  dict(H=21, R=.38, clear=.36, n=(15, 6, 4), ln=(.29, .50, .46), ang=(62, 46, 44), twist=.16, trop=.14, roots=5, flare=.6, card='leaf_beech', size=1.25, bark='beech', dens=1.0),
 'twisted1':dict(H=9.5, R=.46, clear=.17, n=(8, 6, 6), ln=(.86, .55, .42), ang=(66, 58, 50), twist=1.05, trop=.10, roots=8, flare=1.1, card='leaf_oak', size=1.0, bark='oak', dens=.72, lean=.42),
 'twisted2':dict(H=8.0, R=.40, clear=.14, n=(7, 6, 6), ln=(1.0, .55, .42), ang=(72, 58, 50), twist=1.25, trop=.12, roots=7, flare=1.2, card='leaf_oak', size=.95, bark='oak', dens=.66, lean=-.55),
 'water1':  dict(H=12, R=.62, clear=.22, n=(10, 7, 6), ln=(.72, .56, .44), ang=(74, 50, 46), twist=.55, trop=-.03, roots=12, flare=1.7, card='leaf_beech', size=1.15, bark='oak', dens=.9, lean=.55, vines=16),
 'hollow':  dict(H=13, R=1.25, clear=.42, n=(6, 6, 5), ln=(.50, .52, .44), ang=(60, 50, 46), twist=.55, trop=.12, roots=10, flare=1.4, card='leaf_oak', size=1.3, bark='oak', dens=.62, hollow=True),
 'sapling1':dict(H=4.6, R=.045, clear=.18, n=(13, 4, 0), ln=(.36, .5, .4), ang=(58, 46, 40), twist=.22, trop=.12, roots=0, flare=.1, card='leaf_beech', size=.62, bark='beech', dens=1.2),
 'sapling2':dict(H=3.0, R=.032, clear=.12, n=(11, 4, 0), ln=(.42, .5, .4), ang=(62, 46, 40), twist=.30, trop=.08, roots=0, flare=.1, card='leaf_fine', size=.52, bark='beech', dens=1.2) }
def path(o, d, ln, seg, twist, trop, rng):
    P = [np.array(o, float)]; d = unit(d); k = perp(d, rng); step = ln / seg; w = twist / math.sqrt(seg) * 1.7
    for i in range(seg):
        k = unit(k + rng.normal(size=3) * .55); d = unit(rot(d, unit(k - d * k.dot(d)), rng.normal() * w * .55 + w * .35) + V3(0, 0, trop * (1.2 if d[2] < .3 else .5))); P.append(P[-1] + d * step)
    return np.array(P)
def grow(name, s, seed):
    rng = np.random.default_rng(seed); H, R = s['H'], s['R']; lean = s.get('lean', 0); br = []      # (level, P, Rr, phase)
    seg = 26; T = path((0, 0, -.35), (lean * .55, .05, 1), H * (.98 if s['clear'] > .3 else .80), seg, s['twist'] * .55, .035 if lean else .05, rng); t = np.linspace(0, 1, seg + 1); Rt = R * (1 - .86 * t ** (.85 if s['bark'] == 'beech' else 1.05)); br.append((0, T, Rt, 0.0))
    if s.get('hollow'): T[int(seg * .62):] = T[int(seg * .62)] + (T[int(seg * .62):] - T[int(seg * .62)]) * .30; Rt[int(seg * .5):] *= np.linspace(1, .55, seg + 1 - int(seg * .5))
    tips = []; g = rng.uniform(0, 6.28)
    def kids(lv, P, Rr, ph):
        if lv >= 3 or s['n'][lv] == 0: tips.append((P, Rr, ph)); return
        n = s['n'][lv]; Ln = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); nonlocal g
        for i in range(n):
            f = (s['clear'] if lv == 0 else .22) + (1 - (s['clear'] if lv == 0 else .22)) * ((i + rng.uniform(.1, .9)) / n) * .97; x = f * (len(P) - 1); a = min(int(x), len(P) - 2); o = mix(P[a], P[a + 1], x - a); d = unit(P[a + 1] - P[a]); g += 2.39996 + rng.normal() * .35; side = rot(perp(d, np.random.default_rng(5)), d, g)
            an = math.radians(s['ang'][lv] * rng.uniform(.8, 1.2) * (1 - .35 * f if lv == 0 else 1)); dd = unit(d * math.cos(an) + side * math.sin(an)); shape = (1 - .55 * f) if lv == 0 else (1 - .45 * f); l = (H if lv == 0 else Ln) * s['ln'][lv] * shape * rng.uniform(.78, 1.18) * (1 if lv else (.75 + .5 * math.sin(math.pi * min(1, (f - s['clear']) / (1 - s['clear']) + .25))))
            r0 = min(np.interp(x, np.arange(len(P)), Rr) * (.62 if lv == 0 else .66), l * .045 + .004); sg = (14, 8, 5)[lv]; Q = path(o, dd, l, sg, s['twist'] * (1.0, .8, .7)[lv], s['trop'] * (1.0, .5, .3)[lv] * (.6 if lv else 1), rng); q = np.linspace(0, 1, sg + 1); rr = r0 * (1 - .80 * q ** .9); p2 = ph if lv else rng.random(); br.append((lv + 1, Q, rr, p2)); kids(lv + 1, Q, rr, p2)
        tips.append((P[int(len(P) * .72):], Rr[-3:], ph))
    kids(0, T, Rt, .5); return br, tips, rng
def trunk_wob(s, seed, seg, H):
    fl, n = s['flare'], max(5, s['roots']); rng = np.random.default_rng(seed + 9); ph = rng.uniform(0, 6.28, 4)
    def w(i, a):
        z = i / seg * H; near = np.exp(-np.maximum(z, 0) / (.55 + s['R'] * .9)); lob = .5 + .5 * np.cos(a * n + ph[0] + np.sin(a * 2 + ph[1]) * 1.1); flut = np.cos(a * 5 + ph[2] + z * .35) * .055 + np.cos(a * 3 + ph[3] - z * .22) * .05 + .045 * L.vnoise(np.cos(a) * 2.3 + 9, z * 1.1 + np.sin(a) * 2.3, seed=seed) + .03 * L.vnoise(np.cos(a) * 5 + 9, z * 2.6 + np.sin(a) * 5, seed=seed + 3)
        r = 1 + fl * near * (.30 + .95 * lob ** 1.6) + flut
        if s.get('hollow'): da = np.abs(((a - 4.7 + np.pi) % (2 * np.pi)) - np.pi); op = (1 - sstep(.28, .62, da + .16 * L.vnoise(z * 1.7, 0 * z, seed=4))) * sstep(.05, .5, z) * (1 - sstep(2.5, 4.1, z)); r = mix(r, .16, op)
        return r
    return w
def leaf_cards(b, tips, s, rng, center, crown, k, scale, seed):
    r = np.random.default_rng(seed); Pv = []; N = []
    for P, Rr, ph in tips:
        ln = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(1, int(round(ln / s['size'] * 3.2 * s['dens'] * k + r.random() * .8)))
        if k < .25 and r.random() > k * 4.4: continue
        for j in range(n):
            f = 1 if j == 0 else r.uniform(.15, 1); x = f * (len(P) - 1); a = min(int(x), len(P) - 2); o = mix(P[a], P[a + 1], x - a); d = unit(P[a + 1] - P[a]); d = unit(d + perp(d, r) * r.uniform(.2, .9) * (0 if j == 0 else 1) + V3(0, 0, -.12)); out = unit(o - center + V3(0, 0, crown * .25)); up = unit(out * .35 + V3(0, 0, 1) + r.normal(size=3) * .34); sd = unit(np.cross(d, up)); up = np.cross(sd, d); sz = s['size'] * scale * r.uniform(.72, 1.2)
            h = np.array([0, .5, 1.0]); bend = -.16 * h ** 2 * sz; rows = [(o - d * .02 * sz) + d * hh * sz + up * bb for hh, bb in zip(h, bend)]; V = []; UV = []
            for hh, c in zip(h, rows):
                for sx in (-.5, 0, .5): V.append(c + sd * sx * sz + up * (-.10 * abs(sx) * 2 * sz)); UV.append((sx + .5, 1 - hh))
            V = np.array(V); e = np.linalg.norm((V - center) / crown, axis=1); ao = np.clip(.30 + .72 * sstep(.25, 1.0, e) + .10 * (V[:, 2] - center[2]) / crown, .22, 1); sway = np.clip(.25 + .75 * (np.linalg.norm(V[:, :2] - center[:2], axis=1) / crown), 0, 1); tint = r.random()
            b.add(V, [(u, 1 - v) for u, v in UV], [(0, 1, 4, 3), (1, 2, 5, 4), (3, 4, 7, 6), (4, 5, 8, 7)], np.stack([sway, np.full(9, ph), ao, np.full(9, tint)], 1)); nn = V - center; nn[:, 2] += crown * .12; nn /= np.linalg.norm(nn, axis=1, keepdims=True); N.append(nn * .62 + up * .38)
    N = np.concatenate(N); return N / np.linalg.norm(N, axis=1, keepdims=True)
def wood_cols(P, lv, ph, H, ao=1.0): h = np.clip(P[:, 2] / H, 0, 1); return np.stack([h ** 1.5 * (.25 + .25 * lv), np.full(len(P), ph), np.full(len(P), ao) * (.70 + .30 * np.clip(P[:, 2] / 1.5, 0, 1)), 1 - sstep(.05, .75, h)], 1)
def build(name, seed=1):
    s = SPECIES[name]; br, tips, rng = grow(name, s, seed); H = s['H']; pts = np.concatenate([p for p, _, _ in tips]); center = pts.mean(0); center[2] = np.percentile(pts[:, 2], 42); crown = np.percentile(np.linalg.norm(pts - center, axis=1), 90) + .5; out = []; big = s['R'] > .2
    for lod in range(3):
        b = L.MB(); sides = ((36, 22, 10) if big else (8, 6, 4))[lod]
        for lv, P, Rr, ph in br:
            if lod == 2 and lv > 1 or lod == 1 and lv > 2 and big: continue
            if lv == 0:
                m = (70, 34, 10)[lod] if big else 10; x = np.linspace(0, 1, m + 1) ** 1.55 * (len(P) - 1); Q = np.stack([np.interp(x, np.arange(len(P)), P[:, i]) for i in range(3)], 1); rr = np.interp(x, np.arange(len(P)), Rr); zz = Q[:, 2]; fw = trunk_wob(s, seed, 1, 1); w = lambda i, a, zz=zz: fw(zz[np.asarray(i)], a); vc = wood_cols(Q, 0, ph, H)
                b.tube(Q, rr, sides, (.95 if big else 2, .42 if big else 1), vc, wob=w)
            else:
                st = (1, 2, 3)[lod] if lv < 3 else 2; idx = np.unique(np.r_[np.arange(0, len(P), st), len(P) - 1]); sd = {1: (12, 7, 4), 2: (6, 4, 3), 3: (4, 3, 3)}[lv][lod]; b.tube(P[idx], Rr[idx], sd, (1.1, .5), wood_cols(P[idx], lv, ph, H, .8))
        if s['roots'] and lod < 2 and big:
            rr = np.random.default_rng(seed + 40)
            for k in range(s['roots']):
                a = 2 * np.pi * (k + rr.uniform(-.3, .3)) / s['roots']; ln = s['R'] * rr.uniform(3.2, 6.8); n = 15; t = np.linspace(0, 1, n); aa = a + np.cumsum(rr.normal(size=n)) * .10; r = s['R'] * .75 + t * ln; z = s['R'] * .85 * (1 - t) ** 3.2 + .07 * np.sin(t * 9 + k) * (1 - t) + .05 - .55 * t ** 1.7; Q = np.stack([np.cos(aa) * r, np.sin(aa) * r, z], 1); b.tube(Q, s['R'] * .30 * (1 - .86 * t ** .7) * rr.uniform(.7, 1.15), (9, 5)[lod], (1.1, .5), np.stack([0 * t, 0 * t, .62 + .2 * t, np.ones(n)], 1))
        if s.get('vines') and lod < 2:
            rr = np.random.default_rng(seed + 70)
            for k in range(s['vines']):
                P, _, ph = tips[rr.integers(len(tips))]; o = P[-1]; ln = min(o[2] - .5, rr.uniform(2, 5.5)); t = np.linspace(0, 1, 9)
                if ln < 1: continue
                Q = o + np.stack([.12 * np.sin(t * 6 + k), .12 * np.cos(t * 5 + k), -t * ln], 1); b.tube(Q, np.full(9, .013), 4, (1, 1), np.stack([.35 + .6 * t, np.full(9, ph), np.full(9, .7), np.full(9, .6)], 1))
        w = L.put(b.obj(f'{name}_L{lod}_wood', [L.mat('M_bark_' + s['bark'], rough=.9, img=f'{L.PUB}/textures/bark_{s["bark"]}_a.png', nrm=f'{L.PUB}/textures/bark_{s["bark"]}_n.png')]), 'Trees'); out.append(w)
        b = L.MB(); N = leaf_cards(b, tips, s, rng, center, crown, (1, .42, .10)[lod], (1, 1.45, 2.7)[lod], seed + 5); o = L.put(b.obj(f'{name}_L{lod}_leaf', [L.mat('M_' + s['card'], (.1, .2, .03), .6, f'{L.PUB}/textures/{s["card"]}_a.png', alpha=True)], normals=N), 'Trees'); out.append(o)
    tr = [sum(len(p.vertices) - 2 for p in o.data.polygons) for o in out]; print(name, 'tris wood/leaf per LOD', tr, 'crown %.1f' % crown, 'h %.1f' % pts[:, 2].max()); return out
def log(name, ln, R, seed):
    out = []
    for lod in range(2):
        b = L.MB(); rng = np.random.default_rng(seed); n = (44, 16)[lod]; t = np.linspace(0, 1, n); P = np.stack([(t - .5) * ln, .10 * np.sin(t * 5 + seed), R * .72 + .06 * np.sin(t * 8)], 1); rr = R * (1 - .35 * t) * (1 + .05 * np.sin(t * 23)); rr[0] *= .55; rr[-1] *= .4
        w = lambda i, a: 1 + .06 * np.cos(a * 5 + i * .1) + .10 * L.vnoise(np.cos(a) * 2 + 4, np.asarray(i) * 6 / n + np.sin(a) * 2, seed=seed) - .35 * (np.asarray(i) < 1) * (.5 + .5 * np.cos(a * 7)); b.tube(P, rr, (26, 12)[lod], (.9, .4), np.stack([0 * t, 0 * t, np.full(n, .85), np.ones(n)], 1), wob=w)
        for k in range(5): f = rng.uniform(.2, .9); a = rng.uniform(.3, 2.8); o = P[int(f * (n - 1))]; d = V3(.3, math.cos(a), math.sin(a)); q = np.linspace(0, 1, 5)[:, None]; b.tube(o + d * q * rng.uniform(.4, 1.3) * R * 2.4, R * .20 * (1 - .75 * q[:, 0]), 7, (1, .5), (0, 0, .8, .8))
        out.append(L.put(b.obj(f'{name}_L{lod}_wood', [L.mat('M_bark_oak')]), 'Trees'))
    return out
SEEDS = dict(oak1=11, oak2=23, oak3=37, beech1=41, beech2=53, beech3=67, twisted1=71, twisted2=88, water1=97, hollow=103, sapling1=5, sapling2=8)
def run(names=None, export=True):
    if names is None: L.clear('Trees')
    x = 0; objs = []
    for n in (names or SPECIES):
        o = build(n, SEEDS[n]); objs += o; k = list(SPECIES).index(n)
        for q in o: lod = int(q.name.split('_L')[1][0]); q.location = (k * 19 - 100, 190 + lod * 34, 0)
        L.look((k * 19 - 100, 190, 8), 34, 78, 14); L.redraw()
    if names is None:
        for i, (n, l, r) in enumerate([('log1', 7.5, .46, ), ('log2', 5.0, .30), ('log3', 9.5, .62)]):
            o = log(n, l, r, 3 + i); objs += o; [setattr(q, 'location', (i * 12 - 100, 170, 0)) for q in o]
        L.look((0, 190, 8), 130, 76, 10); L.redraw()
        if export: L.export(objs, 'trees.glb')
    return objs
