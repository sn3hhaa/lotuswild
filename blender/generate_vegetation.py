"""Forest-floor plants, vines, fungi, and wildlife bodies."""
import bpy, numpy as np, lwlib as L
from lwlib import mix, sstep
def V3(*a): return np.array(a, float)
def unit(v): return v / (np.linalg.norm(v) + 1e-9)
def strip(b, P, side, w, uv=True, col=None, mat=0):
    """Curved 2-quad-wide card along P. Card texture runs base (v=0) to tip (v=1)."""
    n = len(P); t = np.linspace(0, 1, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.cross(side, T); U /= np.linalg.norm(U, axis=1, keepdims=True); V = np.concatenate([P - side * w / 2 - U * w * .10, P, P + side * w / 2 - U * w * .10]); UV = np.concatenate([np.stack([np.full(n, x), t], 1) for x in (0, .5, 1)]); k = np.arange(n - 1); b.add(V, UV, np.concatenate([np.stack([k, k + n, k + n + 1, k + 1], 1), np.stack([k + n, k + 2 * n, k + 2 * n + 1, k + n + 1], 1)]), np.tile(col, (3, 1)), mat); return np.tile(U, (3, 1))
def fern(name, n, size, seed, seg=6):
    rng = np.random.default_rng(seed); b = L.MB(); N = []
    for i in range(n):
        a = i * 2.4 + rng.normal() * .2; ln = size * rng.uniform(.7, 1.1); inner = i / n; el = np.radians(mix(38, 76, inner) + rng.uniform(-8, 8)); t = np.linspace(0, 1, seg + 1); ang = el - t ** 1.25 * np.radians(rng.uniform(62, 95)); dl = ln / seg; r = np.concatenate([[0], np.cumsum(np.cos(ang[:-1]) * dl)]); z = np.concatenate([[0], np.cumsum(np.sin(ang[:-1]) * dl)]); aa = a + t * rng.uniform(-.3, .3); P = np.stack([np.cos(aa) * r, np.sin(aa) * r, z], 1); sd = V3(-np.sin(a), np.cos(a), rng.uniform(-.25, .25)); c = np.stack([t, np.full(seg + 1, rng.random()), np.clip(.38 + .75 * t, 0, 1), np.full(seg + 1, rng.random())], 1); U = strip(b, P, unit(sd), ln * .78, col=c); N.append(unit_rows(U * .6 + V3(0, 0, .6)))
    return fin(b, name, 'fern', np.concatenate(N))
def unit_rows(a): return a / (np.linalg.norm(a, axis=1, keepdims=True) + 1e-9)
def fin(b, name, tex, N=None, two=None):
    m = [L.mat('M_' + tex, (.1, .2, .03), .6, f'{L.PUB}/textures/{tex}_a.png', alpha=True)] if tex else [L.mat('M_petal', rough=.5, vcol=True)]; return L.put(b.obj(name, m, normals=N), 'Vegetation')
def shrub(name, tex, h, n, seed, size):
    rng = np.random.default_rng(seed); b = L.MB(); N = []
    for i in range(n):
        a = i * 2.4; r = h * .55 * np.sqrt(rng.random()); z = h * rng.uniform(.05, .72) * (1 - .3 * r / h); o = V3(np.cos(a) * r * .5, np.sin(a) * r * .5, z * .75); d = unit(V3(np.cos(a), np.sin(a), rng.uniform(.15, 1.3))); s = size * rng.uniform(.75, 1.2); t = np.linspace(0, 1, 4); P = o + d * (t * s)[:, None] + V3(0, 0, -1) * (.16 * s * t ** 2)[:, None]; sd = unit(np.cross(d, V3(0, 0, 1)) + rng.normal(size=3) * .25); c = np.stack([.2 + .8 * t * .7, np.full(4, rng.random()), np.clip(.30 + .8 * np.linalg.norm(P, axis=1) / h * .8, .25, 1), np.full(4, rng.random())], 1); strip(b, P, sd, s, col=c); N.append(np.tile(unit_rows(P - V3(0, 0, h * .15)), (3, 1)) * .75 + V3(0, 0, .35))
    return fin(b, name, tex, unit_rows(np.concatenate(N)))
def bigleaf(name, n, size, seed, heart=True):
    """Butterbur / hosta-like plant: real leaf blades with veins on arching stalks."""
    rng = np.random.default_rng(seed); b = L.MB()
    for i in range(n):
        a = i * 2.4 + rng.normal() * .3; h = size * rng.uniform(.55, 1.25); reach = size * rng.uniform(.35, 1.0) * (1.1 - .5 * i / n); t = np.linspace(0, 1, 7); S = np.stack([np.cos(a) * reach * t ** 1.3, np.sin(a) * reach * t ** 1.3, h * np.sin(t * np.pi * .5) ** .8], 1); b.tube(S, np.linspace(.011, .006, 7) * size * 1.5, 5, c=np.stack([.10 + 0 * t, .17 + 0 * t, .04 + 0 * t, t * .6], 1))
        nv, nu = 13, 5; tt = np.linspace(0, 1, nv)[:, None]; s = np.linspace(-1, 1, 2 * nu + 1)[None]; ln = size * rng.uniform(.55, .9); w = ln * (.95 if heart else .52) * np.sin(np.pi * tt ** (.62 if heart else .8)) ** .7; x = s * w * .5; back = (.20 * np.abs(s) ** 1.4 * (1 - tt) ** 3 * ln if heart else 0); d = V3(np.cos(a), np.sin(a), 0); sd = V3(-np.sin(a), np.cos(a), 0); y = tt * ln - back; lat = np.abs(((tt * 7 - np.abs(s) * 1.7) % 1) - .5) * 2; vein = np.maximum(sstep(.80, .98, lat), sstep(.13, .03, np.abs(s))); droop = rng.uniform(.25, .7); z = -droop * ln * tt ** 1.8 + np.abs(s) * w * .16 - .014 * ln * vein + .03 * ln * np.sin(tt * 9 + s * 2); P = S[-1] + d * y[..., None] + sd * x[..., None] + V3(0, 0, 1) * z[..., None]
        c0 = np.array([.052, .135, .024]) * rng.uniform(.75, 1.35) * V3(rng.uniform(.9, 1.35), 1, 1); c = c0 * (1 + .7 * vein + .25 * L.vnoise(x / ln * 8 + i, y / ln * 8))[..., None]; c = np.concatenate([c, np.broadcast_to(.6 + .4 * tt, c.shape[:2])[..., None]], -1); q = 2 * nu + 1; ii, jj = np.meshgrid(np.arange(nv - 1), np.arange(2 * nu), indexing='ij'); k = (ii * q + jj).ravel(); b.add(P, np.zeros((nv * q, 2)), np.stack([k, k + 1, k + q + 1, k + q], 1), c.reshape(-1, 4))
    return fin(b, name, None)
def flower(name, n, col, seed, h=.34):
    rng = np.random.default_rng(seed); b = L.MB()
    for i in range(n):
        a = rng.uniform(0, 6.28); r = .16 * np.sqrt(rng.random()); hh = h * rng.uniform(.6, 1.15); t = np.linspace(0, 1, 5); S = np.stack([np.cos(a) * r + .05 * t ** 2 * np.cos(a), np.sin(a) * r + .05 * t ** 2 * np.sin(a), hh * t], 1); b.tube(S, np.full(5, .0028), 4, c=np.stack([.08 + 0 * t, .15 + 0 * t, .03 + 0 * t, t], 1)); o = S[-1]; f = rng.uniform(.013, .02)
        for k in range(5): q = k * 1.2566 + a; d = V3(np.cos(q), np.sin(q), .35); s = V3(-np.sin(q), np.cos(q), 0); c = np.array(col) * rng.uniform(.85, 1.1); b.add([o, o + d * f * .6 - s * f * .42, o + d * f * 1.25, o + d * f * .6 + s * f * .42], np.zeros((4, 2)), [(0, 1, 2, 3)], [(*c * .8, 1), (*c, 1), (*c, 1), (*c, 1)])
        b.add(o + np.array([[f * .25, 0, .003], [0, f * .25, .003], [-f * .25, 0, .003], [0, -f * .25, .003], [0, 0, .007]]), np.zeros((5, 2)), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], (.8, .6, .08, 1))
        for k in range(3): q = a + k * 2.1; p = S[1] ; d = V3(np.cos(q), np.sin(q), .5); s = V3(-np.sin(q), np.cos(q), 0); l = .085; b.add([p, p + d * l * .5 - s * .018, p + d * l + V3(0, 0, -.025), p + d * l * .5 + s * .018], np.zeros((4, 2)), [(0, 1, 2, 3)], (.075, .15, .03, .4))
    return fin(b, name, None)
def mushroom(name, n, col, seed, bracket=False):
    rng = np.random.default_rng(seed); b = L.MB()
    for i in range(n):
        s = rng.uniform(.5, 1.2) * (.075 if not bracket else .13); a = rng.uniform(0, 6.28); r = .13 * np.sqrt(i / n); o = V3(np.cos(a) * r, np.sin(a) * r, 0) if not bracket else V3(rng.uniform(-.2, .2), 0, i * .085)
        q = np.linspace(0, 2 * np.pi if not bracket else np.pi, 19); prof = [(.12, -.05), (.75, .0), (1, .08), (.92, .25), (.62, .43), (.28, .52), (.0, .54)] if not bracket else [(.0, -.06), (.8, -.03), (1, .03), (.9, .12), (.5, .2), (0, .24)]; H = 0 if bracket else s * rng.uniform(1.0, 1.7)
        V = np.array([[o + V3(np.cos(x) * p, np.sin(x) * p, h) * s + V3(0, 0, H) for x in q] for p, h in prof]); m = 19; ii, jj = np.meshgrid(np.arange(len(prof) - 1), np.arange(m - 1), indexing='ij'); k = (ii * m + jj).ravel(); hh = np.linspace(0, 1, len(prof))[:, None]; c = np.where(hh < .2, .52, 1)[..., None] * (np.array(col) * (.75 + .5 * hh[..., None]) + .07 * np.sin(np.linspace(0, 40, m))[None, :, None] * bracket); b.add(V, np.zeros((len(prof) * m, 2)), np.stack([k, k + 1, k + m + 1, k + m], 1), np.concatenate([np.broadcast_to(c, V.shape), np.zeros(V.shape[:2] + (1,))], -1).reshape(-1, 4))
        if not bracket: t = np.linspace(0, 1, 5); b.tube(o + np.stack([.01 * np.sin(t * 3), 0 * t, H * t - .01], 1), s * np.array([.24, .17, .14, .14, .16]), 8, c=(.52, .47, .36, 0))
    return fin(b, name, None)
def vine(name, ln, seed):
    rng = np.random.default_rng(seed); b = L.MB(); N = []; t = np.linspace(0, 1, 9)
    for k in range(3): a = k * 1.05 + rng.uniform(-.2, .2); P = np.stack([.10 * np.sin(t * 5 + k * 2) * t, .10 * np.cos(t * 4 + k) * t, -t * ln * rng.uniform(.75, 1)], 1); sd = V3(np.cos(a), np.sin(a), 0); U = strip(b, P[::-1], sd, .62, col=np.stack([t, np.full(9, rng.random()), np.full(9, .8), np.full(9, rng.random())], 1)[::-1]); N.append(np.tile(V3(np.sin(a), -np.cos(a), .5), (27, 1)))
    b.uv = [np.stack([u[:, 0], u[:, 1] * ln / 1.0], 1) for u in b.uv]; return fin(b, name, 'ivy', unit_rows(np.concatenate(N)))
# ------------------------------------------------------------------ wildlife
def body(b, sec, sides=16, axis_y=True):
    """Loft: sections (y, z, half-width, half-height, colour)."""
    n = len(sec); f = np.linspace(0, n - 1, (n - 1) * 4 + 1); A = np.array([[*s[:4], *s[4]] for s in sec], float); from_ = np.arange(n); S = np.stack([smooth(f, from_, A[:, i]) for i in range(7)], 1); a = np.linspace(0, 2 * np.pi, sides + 1); m = sides + 1; P = np.stack([np.cos(a)[None] * S[:, 2:3], np.broadcast_to(S[:, 0:1], (len(S), m)), S[:, 1:2] + np.sin(a)[None] * S[:, 3:4]], -1); i, j = np.meshgrid(np.arange(len(S) - 1), np.arange(sides), indexing='ij'); k = (i * m + j).ravel(); belly = np.clip(-np.sin(a), 0, 1)[None, :, None]; c = np.clip(S[:, None, 4:7] * (1 + 1.1 * belly * 1.0), 0, 1); b.add(P, np.zeros((len(S) * m, 2)), np.stack([k, k + m, k + m + 1, k + 1], 1), np.concatenate([np.broadcast_to(c, P.shape), np.zeros(P.shape[:2] + (1,))], -1).reshape(-1, 4))
def smooth(x, xp, fp):   # catmull interpolation
    i = np.clip(np.floor(x).astype(int), 0, len(fp) - 2); t = x - i; g = lambda k: fp[np.clip(k, 0, len(fp) - 1)]; a, b_, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b_ + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3)
def ball(b, c, r, col, n=8): a = np.linspace(0, np.pi, n); q = np.linspace(0, 2 * np.pi, n * 2 + 1); P = np.stack([np.sin(a)[:, None] * np.cos(q)[None], np.sin(a)[:, None] * np.sin(q)[None], np.broadcast_to(np.cos(a)[:, None], (n, n * 2 + 1))], -1) * r + np.asarray(c); m = 2 * n + 1; i, j = np.meshgrid(np.arange(n - 1), np.arange(2 * n), indexing='ij'); k = (i * m + j).ravel(); b.add(P, np.zeros((n * m, 2)), np.stack([k, k + m, k + m + 1, k + 1], 1), (*col, 0))
def sheet(b, pts, cols, fan=True): b.add(pts, np.zeros((len(pts), 2)), [(0, i, i + 1) for i in range(1, len(pts) - 1)], np.concatenate([np.asarray(cols, float), np.ones((len(pts), 1))], 1))
def wild(b, n): o = L.put(b.obj(n, [L.mat('M_petal')]), 'Wildlife'); return o
def bird(n, back, breast, wing):
    b = L.MB(); body(b, [(-.075, .008, .003, .003, back), (-.05, .006, .014, .013, back), (-.01, 0, .027, .027, breast), (.025, .006, .026, .027, breast), (.05, .024, .018, .019, back), (.068, .030, .015, .015, back), (.083, .027, .004, .004, (.05, .04, .03)), (.096, .024, .0008, .0008, (.05, .04, .03))]); [ball(b, (s * .0125, .071, .035), .0032, (.004, .004, .004), 6) for s in (-1, 1)]; sheet(b, [(0, -.055, .010), (-.016, -.135, .012), (0, -.125, .014), (.016, -.135, .012)], [wing] * 4); [b.tube([(s * .009, -.004, -.022), (s * .010, .004, -.043)], [.0016, .0013], 4, c=(.10, .06, .03, 0)) for s in (-1, 1)]; O = [wild(b, n + '_body')]
    for s, t in ((-1, 'L'), (1, 'R')):
        b = L.MB(); F = 9; P = [(0, .022, 0)]; C = [back]
        lead = [(s * .035, .034, .004), (s * .075, .030, .006), (s * .125, .004, .004)]; P += lead; C += [back, wing, wing]
        for k in range(F): f = k / (F - 1); P += [(s * mix(.120, .008, f), mix(-.012, -.045, f) - .012 * np.sin(f * 3.1), .003), (s * (mix(.120, .008, f) - .005), mix(-.012, -.045, f) - .012 * np.sin(f * 3.1) + .010, .002)]; C += [np.array(wing) * .55, wing]
        sheet(b, P, C); O.append(wild(b, f'{n}_wing{t}'))
    return O
def flutter(n, c1, c2):
    b = L.MB(); body(b, [(-.014, 0, .0006, .0006, (.03, .02, .015)), (-.006, 0, .0014, .0014, (.05, .035, .02)), (.004, 0, .0022, .0022, (.05, .035, .02)), (.010, .001, .0015, .0015, (.04, .03, .02)), (.0125, .001, .0004, .0004, (.03, .02, .01))], 8); O = [wild(b, n + '_body')]
    for s, t in ((-1, 'L'), (1, 'R')):
        b = L.MB(); q = np.linspace(-.35, 1.25, 11); fw = [(0, .003, 0)] + [(s * np.cos(x) * .031 * (1 + .12 * np.sin(x * 5)), .004 + np.sin(x) * .026, 0) for x in q]; sheet(b, fw, [np.array(c1) * .6] + [np.array(c1) if 1 < i < 9 else np.array(c2) for i in range(11)]); hw = [(0, -.001, 0)] + [(s * np.cos(x) * .022, -.004 + np.sin(x) * .022, -.0006) for x in np.linspace(-1.35, .35, 9)]; sheet(b, hw, [np.array(c1) * .5] + [np.array(c1) * .85] * 9); O.append(wild(b, f'{n}_wing{t}'))
    return O
def dragonfly():
    b = L.MB(); T = (.02, .20, .22); body(b, [(-.050, 0, .0010, .0010, T), (-.046, 0, .0016, .0016, (.03, .30, .32)), (-.02, 0, .0011, .0011, T), (0, 0, .0024, .0026, T), (.008, .001, .0038, .0042, (.03, .16, .12)), (.015, .001, .0022, .0025, T), (.019, .001, .0040, .0032, (.10, .05, .03)), (.0225, 0, .0008, .0008, T)], 10); O = [wild(b, 'dragonfly_body')]
    for s, t in ((-1, 'L'), (1, 'R')):
        b = L.MB()
        for y, l, r in ((.010, .040, .12), (.004, .037, -.22)): q = np.linspace(0, 1, 9); w = .0052 * np.sin(np.pi * (q * .86 + .10)) ** .6 * (1.2 if r < 0 else 1); P = [(s * .002, y, .003)] + [(s * (.002 + l * x), y + r * l * x + ww * .4, .003) for x, ww in zip(q[1:], w[1:])] + [(s * (.002 + l * x), y + r * l * x - ww, .003) for x, ww in zip(q[::-1][:-1], w[::-1][:-1])]; sheet(b, P, [(.42, .50, .48)] * len(P))
        O.append(wild(b, f'dragonfly_wing{t}'))
    return O
def fish(n, c, c2):
    b = L.MB(); body(b, [(-.10, 0, .002, .010, c), (-.07, 0, .007, .014, c), (-.02, 0, .018, .029, c), (.03, 0, .021, .031, c2), (.07, 0, .016, .022, c), (.10, 0, .004, .006, c)], 12); [ball(b, (s * .0145, .078, .006), .0042, (.01, .01, .01), 6) for s in (-1, 1)]; f = np.array(c) * 1.15; sheet(b, [(0, -.095, 0), (0, -.155, .036), (0, -.135, 0), (0, -.155, -.036)], [f] * 4); sheet(b, [(0, .02, .029), (0, -.01, .052), (0, -.04, .040), (0, -.045, .022)], [f] * 4); [sheet(b, [(s * .017, .04, -.012), (s * .045, .015, -.022), (s * .035, .005, -.016)], [f] * 3) for s in (-1, 1)]; return [wild(b, n + '_body')]
def tadpole(): b = L.MB(); c = (.025, .022, .015); body(b, [(-.034, 0, .0003, .003, c), (-.018, 0, .0009, .0045, c), (-.004, 0, .003, .004, c), (.006, 0, .0062, .0055, c), (.014, 0, .003, .003, c)], 8); return [wild(b, 'tadpole_body')]
def limb(b, P, R, c): t = np.linspace(0, len(P) - 1, (len(P) - 1) * 4 + 1); Q = np.stack([smooth(t, None, np.array(P, float)[:, i]) for i in range(3)], 1); b.tube(Q, smooth(t, None, np.array(R, float)), 7, c=(*c, 0))
def frog():
    b = L.MB(); c = (.10, .19, .035); body(b, [(-.045, .018, .004, .004, c), (-.03, .022, .024, .016, c), (0, .029, .029, .021, c), (.026, .037, .025, .019, c), (.045, .036, .017, .012, c), (.056, .032, .004, .005, c)], 14)
    for s in (-1, 1): ball(b, (s * .0155, .033, .054), .0072, c, 7); ball(b, (s * .0195, .035, .056), .0054, (.02, .015, .005), 7); limb(b, [(s * .02, -.028, .022), (s * .045, .008, .024), (s * .042, -.034, .010), (s * .052, -.004, .003), (s * .066, .012, .002)], [.013, .011, .007, .0045, .003], c); limb(b, [(s * .020, .022, .028), (s * .034, .018, .016), (s * .034, .032, .002), (s * .040, .044, .001)], [.008, .006, .004, .003], c)
    return [wild(b, 'frog_body')]
def squirrel():
    b = L.MB(); c = (.24, .095, .03); w = (.24, .10, .035); body(b, [(-.075, .055, .006, .008, c), (-.055, .062, .036, .042, w), (-.01, .078, .040, .045, w), (.035, .108, .029, .034, w), (.062, .142, .022, .024, c), (.085, .158, .025, .025, c), (.108, .152, .015, .015, c), (.124, .146, .004, .005, (.03, .02, .02))], 16)
    t = np.linspace(0, 1, 14); b.tube(np.stack([0 * t, -.07 - .075 * np.sin(t * 2.6), .055 + .20 * t + .02 * np.sin(t * 4)], 1), .010 + .036 * np.sin(np.pi * t ** .7) ** .8, 12, c=np.stack([.27 + .05 * t, .11 + .03 * t, .035 + 0 * t, 0 * t], 1))
    for s in (-1, 1): ball(b, (s * .0215, .092, .165), .0052, (.004, .004, .004), 7); limb(b, [(s * .015, .072, .175), (s * .020, .068, .192), (s * .021, .066, .208)], [.009, .007, .001], c); limb(b, [(s * .028, -.045, .055), (s * .046, .0, .040), (s * .040, -.026, .010), (s * .042, .022, .005)], [.028, .018, .009, .006], c); limb(b, [(s * .022, .036, .098), (s * .032, .060, .075), (s * .016, .088, .088), (s * .008, .098, .096)], [.013, .009, .006, .005], c)
    return [wild(b, 'squirrel_body')]
def run():
    for c in ('Vegetation', 'Wildlife'): L.clear(c)
    P = [fern('fern1', 15, .95, 1), fern('fern2', 11, .70, 2), fern('fern3', 20, 1.25, 3), fern('fern4_small', 7, .40, 4, 4), shrub('shrub1', 'leaf_fine', 1.1, 26, 5, .62), shrub('shrub2', 'leaf_beech', 1.5, 30, 6, .75), shrub('groundcover', 'leaf_fine', .22, 9, 7, .30), bigleaf('bigleaf1', 13, .62, 8), bigleaf('bigleaf2', 9, .42, 9), bigleaf('strap1', 14, .50, 10, False), flower('flower_white', 9, (.86, .84, .78), 11), flower('flower_violet', 8, (.36, .16, .62), 12, .26), flower('flower_yellow', 8, (.85, .60, .06), 13, .30), mushroom('mushroom1', 6, (.40, .20, .09), 14), mushroom('mushroom2', 9, (.56, .47, .34), 15), mushroom('bracket1', 5, (.38, .25, .13), 16, True), vine('vine1', 2.6, 17), vine('vine2', 3.8, 18)]
    for i, o in enumerate(P): o.location = (i * 2.2 - 18, 330, 0); L.look((i * 2.2 - 18, 330, .4), 4.5, 66, 14); L.redraw()
    L.look((0, 330, .4), 24, 60, 12); L.redraw(); L.export(P, 'vegetation.glb')
    W = [bird('robin', (.13, .085, .045), (.42, .13, .03), (.10, .065, .035)), bird('tit', (.12, .17, .10), (.50, .42, .08), (.09, .13, .20)), bird('blackbird', (.022, .020, .020), (.026, .023, .022), (.016, .015, .015)), flutter('butterfly1', (.72, .30, .03), (.03, .02, .015)), flutter('butterfly2', (.80, .78, .66), (.12, .11, .09)), flutter('butterfly3', (.10, .28, .62), (.02, .025, .05)), dragonfly(), fish('fish1', (.50, .16, .03), (.62, .30, .10)), fish('fish2', (.10, .12, .055), (.17, .17, .08)), tadpole(), frog(), squirrel()]
    for i, g in enumerate(W):
        for o in g: o.location = (i * .34 - 2, 340, .2)
        L.look((i * .34 - 2, 340, .22), .75, 62, 28); L.redraw()
    L.look((0, 340, .2), 4, 58, 18); L.redraw(); L.export([o for g in W for o in g], 'wildlife.glb', draco=False)
