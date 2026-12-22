"""Hero aquatic plants: lotus blooms at four stages, lily pads, raised lotus leaves, reeds and floating plants. Real petal geometry."""
import bpy, numpy as np, lwlib as L
from lwlib import mix, sstep
PINK, ROSE, WHITE = np.array([.80, .13, .30]), np.array([.62, .045, .17]), np.array([.93, .74, .74])
def petal(b, az, tilt, ln, wd, cup, curl, base_r, z0, tone, rng, nu=5, nv=13, mat=0):
    """Pointed, cupped, longitudinally veined petal. tilt 0 = flat, 90 = upright."""
    t = np.linspace(0, 1, nv)[:, None]; s = np.linspace(-1, 1, 2 * nu + 1)[None]; w = wd * np.sin(np.pi * np.clip(t, 0, 1) ** .80 * .985 + .012) ** .62 * (1 - .18 * t) * (1 - .55 * sstep(.86, 1, t)) + wd * .16 * (1 - t); w[-1] *= .12
    a = np.radians(tilt) + cup * (t - .15) - curl * sstep(.62, 1, t) ; dl = ln / (nv - 1); r = base_r + np.cumsum(np.cos(a), 0) * dl; z = z0 + np.cumsum(np.sin(a), 0) * dl; cr = (np.abs(s) ** 2) * w * .48 + .012 * ln * np.sin(t * 5 + s * 3 + az); x = s * w * .5; nr = -np.sin(a); nz = np.cos(a); R = r + nr * cr; Z = z + nz * cr; P = np.stack([R * np.cos(az) - x * np.sin(az), R * np.sin(az) + x * np.cos(az), np.broadcast_to(Z, R.shape)], -1)
    g = sstep(.10, .95, t) ; vein = .5 + .5 * np.cos(s * 26); c = mix(WHITE, mix(PINK, ROSE, tone), (g * (.62 + .38 * tone))[..., None] * np.ones_like(s)[..., None]); c = mix(np.array([.86, .80, .42]), c, sstep(0, .16, t)[..., None]); c = c * (1 - .13 * vein * (.3 + .7 * t))[..., None] * rng.uniform(.93, 1.05); th = mix(.95, .55, 1 - t) * np.ones_like(s)
    i, j = np.meshgrid(np.arange(nv - 1), np.arange(2 * nu), indexing='ij'); q = 2 * nu + 1; k = (i * q + j).ravel(); b.add(P, np.stack(np.broadcast_arrays(s * .5 + .5, t), -1), np.stack([k, k + 1, k + q + 1, k + q], 1), np.concatenate([c, th[..., None]], -1).reshape(-1, 4), mat)
def heart(b, rad, z, rng, st=1.0):
    """Seed pod with stamens."""
    n = 20; a = np.linspace(0, 2 * np.pi, n + 1); prof = [(.05, 0), (.55, .25), (.92, .75), (1, 1), (.86, 1.06), (.0, 1.02)]; V = np.array([[(np.cos(x) * p * rad, np.sin(x) * p * rad, z + h * rad * 1.05) for x in a] for p, h in prof]); m = n + 1; i, j = np.meshgrid(np.arange(5), np.arange(n), indexing='ij'); k = (i * m + j).ravel(); c = np.repeat(np.array([[.40, .45, .08, .3], [.55, .55, .10, .3], [.70, .62, .12, .3], [.78, .68, .15, .3], [.74, .66, .16, .3], [.62, .60, .16, .3]]), m, 0); b.add(V, np.zeros((6 * m, 2)), np.stack([k, k + 1, k + m + 1, k + m], 1), c)
    for q in range(14):
        aa = q * 2.4; r = rad * .74 * np.sqrt((q + .5) / 14); p = np.array([np.cos(aa) * r, np.sin(aa) * r, z + rad * 1.07]); L_ = rad * .085; V = p + np.array([[L_, 0, 0], [0, L_, 0], [-L_, 0, 0], [0, -L_, 0], [0, 0, L_ * .9]]); b.add(V, np.zeros((5, 2)), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], (.35, .36, .05, .3))
    for q in range(int(64 * st)):
        aa = rng.uniform(0, 6.28); o = np.array([np.cos(aa), np.sin(aa)]) * rad * .9; l = rad * rng.uniform(.9, 1.5); sp = rng.uniform(.35, 1.0); t = np.linspace(0, 1, 4); P = np.stack([o[0] + np.cos(aa) * t * l * sp, o[1] + np.sin(aa) * t * l * sp, z + rad * .25 + t * l * (1.1 - .3 * t * sp)], 1); b.tube(P, np.array([.05, .045, .10, .06]) * rad, 4, c=np.array([[.85, .72, .30, .5], [.9, .72, .2, .5], [.95, .62, .06, .5], [.95, .66, .10, .5]]))
def bloom(name, stage, seed, tone, lod=0):
    rng = np.random.default_rng(seed); b = L.MB(); q = (5, 13) if lod == 0 else (2, 6)
    #        layers: count, tilt, length, width, cup, curl
    ST = {'open': [(8, 6, .185, .085, .62, .25), (8, 24, .180, .085, .60, .16), (8, 43, .160, .078, .52, .05), (7, 60, .130, .064, .42, 0), (6, 74, .098, .046, .35, 0)], 'half': [(7, 42, .175, .092, .62, .10), (7, 56, .172, .090, .50, 0), (7, 68, .155, .080, .42, 0), (6, 78, .130, .062, .30, 0)],
          'bud': [(4, 82, .135, .085, .36, 0), (4, 85, .130, .080, .34, 0), (3, 87, .12, .070, .30, 0)], 'closing': [(7, 18, .165, .078, .30, .55), (7, 52, .165, .080, .62, 0), (7, 70, .150, .074, .45, 0), (5, 80, .12, .058, .3, 0)]}[stage]
    for li, (n, tilt, ln, wd, cup, curl) in enumerate(ST):
        for i in range(n): az = 2 * np.pi * (i + .5 * (li % 2) + rng.uniform(-.10, .10)) / n; petal(b, az, tilt + rng.uniform(-6, 6), ln * rng.uniform(.93, 1.06), wd * rng.uniform(.94, 1.06), cup, curl * rng.uniform(.6, 1.4), .012 if stage != 'bud' else .008, .004 * li, np.clip(tone + rng.uniform(-.15, .15) - .07 * li, 0, 1), rng, *q)
    if stage == 'open': heart(b, .026, .012, rng, 1 if lod == 0 else .3)
    if stage in ('half', 'closing') and lod == 0: heart(b, .022, .012, rng, .5)
    for i in range(4): petal(b, i * np.pi / 2 + .4, -18 if stage == 'open' else 60, .055, .035, .5, 0, .006, -.006, 0, rng, 2, 6); b.c[-1][:, :3] = np.array([.16, .24, .06]) * (.8 + .4 * rng.random())
    return L.put(b.obj(f'{name}_L{lod}', [L.mat('M_petal', rough=.45, vcol=True)]), 'Lotus')
def stem():
    b = L.MB(); t = np.linspace(0, 1, 12); b.tube(np.stack([.02 * np.sin(t * 3), .012 * np.sin(t * 5), t - 1], 1), np.linspace(.0085, .0062, 12) , 7, c=np.stack([.09 + .05 * t, .16 + .04 * t, .035 + 0 * t, 0 * t + .2], 1)); return L.put(b.obj('stem_L0', [L.mat('M_petal')]), 'Lotus')
def pad(name, seed, kind='pad', nr=11, na=72, lod=0):
    """Water-lily pad (cleft, rippled rim, radial forked veins) or raised, funnel-shaped lotus leaf. Unit radius."""
    rng = np.random.default_rng(seed); 
    if lod: nr, na = 3, 22
    gap = .16 if kind == 'pad' else 0; a = np.linspace(gap, 2 * np.pi - gap, na + 1); r = np.linspace(0, 1, nr + 1)[1:] ** .85; ph = rng.uniform(0, 6.28, 4); rim = 1 + .035 * np.sin(a * 3 + ph[0]) + .022 * np.sin(a * 7 + ph[1]) + .012 * np.sin(a * 17 + ph[2]); 
    if kind == 'pad': rim = rim * (1 - .13 * np.exp(-((a - gap) / .16) ** 2) - .13 * np.exp(-((2 * np.pi - gap - a) / .16) ** 2))
    R = r[:, None] * rim[None]; nv = 11 if kind == 'pad' else 19; x = (a / (2 * np.pi) * nv + .5) % 1 - .5; vw = .030 + .05 * (1 - r[:, None]); vein = np.exp(-(x[None] / vw) ** 2); fork = np.exp(-(((np.abs(x)[None] - .34 * sstep(.45, 1, r[:, None])) / .035) ** 2)) * sstep(.48, .62, r[:, None]); vein = np.maximum(vein, .7 * fork)
    if kind == 'pad': Z = .010 * np.sin(a * 5 + ph[3])[None] * r[:, None] ** 2 + .030 * sstep(.88, 1, r[:, None]) * (1 + .8 * np.sin(a * 4 + ph[1]))[None] - .010 * vein + .008 * np.sin(R * 14 + a * 3)
    else: Z = .34 * r[:, None] ** 1.5 * (1 + .30 * np.sin(a * 2 + ph[0]))[None] + .075 * r[:, None] ** 2 * np.sin(a * 7 + ph[1])[None] - .16 * sstep(.75, 1, r[:, None]) - .018 * vein
    base = np.array([.055, .135, .022]) if kind == 'pad' else np.array([.060, .150, .045]); tint = rng.uniform(.8, 1.25) * np.array([1 + rng.uniform(-.1, .35), 1, 1]); mott = L.fbm(R * np.cos(a) * 2.6 + seed, R * np.sin(a) * 2.6, oct=4, seed=seed); c = base * tint * (1 + .38 * mott + .75 * vein * (1 - .5 * r[:, None]))[..., None]; red = sstep(.90, 1.0, r[:, None]) * (.55 + .45 * np.sin(a * 2 + ph[2]))[None]; c = mix(c, np.array([.20, .055, .035]), (red * (.65 if kind == 'pad' else .15))[..., None]); yel = sstep(.35, .7, mott) * .4 * rng.random(); c = mix(c, np.array([.28, .26, .05]), yel[..., None])
    P = np.stack([R * np.cos(a), R * np.sin(a), Z], -1); m = na + 1; b = L.MB(); ctr = np.array([[0, 0, 0 if kind == 'pad' else -.01]]); V = np.concatenate([ctr, P.reshape(-1, 3)]); C = np.concatenate([[[*(base * 1.8), .5]], np.concatenate([c, np.full(c.shape[:2] + (1,), .5)], -1).reshape(-1, 4)]); b.add(V, V[:, :2] * .5 + .5, [(0, 1 + j, 2 + j) for j in range(na)], C); i, j = np.meshgrid(np.arange(nr - 1), np.arange(na), indexing='ij'); k = 1 + (i * m + j).ravel(); b.s = None; n0 = b.n; b.f.append(np.stack([k, k + m, k + m + 1, k + 1], 1)); b.m.append((len(k), 0))
    return L.put(b.obj(f'{name}_L{lod}', [L.mat('M_petal')]), 'Lotus')
def blades(name, n, h, w, spread, lean, col, seed, seg=6, head=False):
    rng = np.random.default_rng(seed); b = L.MB()
    for i in range(n):
        a = rng.uniform(0, 6.28); r = spread * np.sqrt(rng.random()); o = np.array([np.cos(a) * r, np.sin(a) * r, 0]); hh = h * rng.uniform(.55, 1.1); ln = lean * rng.uniform(.3, 1.4); d = a + rng.normal() * .9; t = np.linspace(0, 1, seg + 1)[:, None]; ww = w * rng.uniform(.7, 1.2) * (1 - t ** 2.2) * (.6 + .6 * np.sqrt(t)); c = o + np.stack([np.cos(d) * ln * hh * t[:, 0] ** 2.1, np.sin(d) * ln * hh * t[:, 0] ** 2.1, hh * (t[:, 0] - .28 * ln * t[:, 0] ** 3)], 1); sd = np.array([-np.sin(d + .3), np.cos(d + .3), 0]); V = np.concatenate([c - sd * ww / 2, c + np.array([0, 0, -.1]) * ww * .0, c + sd * ww / 2]); V[seg + 1:2 * seg + 2] += np.array([np.cos(d), np.sin(d), 0]) * ww * .22; m = seg + 1; k = np.arange(seg); F = np.concatenate([np.stack([k, k + m, k + m + 1, k + 1], 1), np.stack([k + m, k + 2 * m, k + 2 * m + 1, k + m + 1], 1)]); cc = np.asarray(col) * rng.uniform(.7, 1.3) * np.array([rng.uniform(.9, 1.35), 1, 1]); C = np.concatenate([cc * (.35 + .85 * t) + np.array([.05, .03, 0]) * t ** 4, t], 1); b.add(V, np.zeros((3 * m, 2)), F, np.tile(C, (3, 1)))
        if head and i % 4 == 0: P = c[-1] + np.stack([0 * np.arange(5), 0 * np.arange(5), np.linspace(-.02, .17, 5)], 1); b.tube(P, np.array([.004, .013, .014, .012, .003]), 6, c=(.10, .055, .022, 1))
    return L.put(b.obj(f'{name}_L0', [L.mat('M_petal')]), 'Lotus')
def duckweed():
    rng = np.random.default_rng(3); b = L.MB()
    for i in range(150):
        a = rng.uniform(0, 6.28); r = .5 * np.sqrt(rng.random()) * (1 + .3 * np.sin(a * 3)); s = rng.uniform(.008, .021); q = np.linspace(0, 6.28, 7)[:-1] + a; o = np.array([np.cos(a) * r, np.sin(a) * r, 0]); V = np.concatenate([[o + [0, 0, .004]], o + np.stack([np.cos(q) * s, np.sin(q) * s * .75, 0 * q + .002], 1)]); b.add(V, np.zeros((7, 2)), [(0, 1 + k, 1 + (k + 1) % 6) for k in range(6)], (*(np.array([.12, .23, .035]) * rng.uniform(.6, 1.3)), .5))
    return L.put(b.obj('duckweed_L0', [L.mat('M_petal')]), 'Lotus')
def run():
    L.clear('Lotus'); O = []; y = 300
    B = [('lotus_open1', 'open', 1, .35), ('lotus_open2', 'open', 2, .62), ('lotus_open3', 'open', 3, .12), ('lotus_half1', 'half', 4, .55), ('lotus_half2', 'half', 5, .3), ('lotus_bud1', 'bud', 6, .7), ('lotus_closing1', 'closing', 7, .45)]
    for i, (n, st, sd, tn) in enumerate(B):
        for l in (0, 1): o = bloom(n, st, sd, tn, l); O.append(o); o.location = (i * .5, y + l * .6, .2)
        L.look((i * .5, y, .25), 1.15, 58, 20); L.redraw()
    for i in range(5):
        for l in (0, 1): o = pad(f'pad{i+1}', 20 + i, 'pad', lod=l); O.append(o); o.location = (i * 2.3 - 1, y - 3 - l * 2.3, 0)
    for i in range(3):
        for l in (0, 1): o = pad(f'leaf{i+1}', 40 + i, 'leaf', lod=l); O.append(o); o.location = (i * 2.3 + 10.5, y - 3 - l * 2.3, 0)
    L.look((4, y - 3, 0), 11, 48, 12); L.redraw()
    G = [stem(), blades('reed', 26, 1.75, .020, .24, .32, (.085, .15, .03), 5, 7, True), blades('sedge', 60, .62, .010, .16, .75, (.10, .18, .03), 6, 5), blades('grass1', 54, .30, .0085, .17, .85, (.095, .19, .028), 7, 4), blades('grass2', 34, .52, .010, .15, 1.0, (.12, .20, .035), 8, 5), blades('waterweed', 30, 1.0, .022, .22, .5, (.045, .09, .02), 9, 8), duckweed()]
    for i, o in enumerate(G): o.location = (i * 1.6, y + 3, 1 if i == 0 else 0)
    O += G; L.look((5, y + 3, .6), 7, 74, 10); L.redraw(); L.look((3, y, .3), 6.5, 60, 14); L.redraw(); L.export(O, 'lotus.glb')
