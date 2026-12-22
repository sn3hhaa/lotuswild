"""Tileable PBR source textures, synthesised from noise. <name>_a.png = albedo, <name>_n.png = normal.xy + height."""
import numpy as np, sys, os
from lwlib import *
n = 1024; g = (np.arange(n) + .5) / n; U, V = np.meshgrid(g, g); T = os.path.join(PUB, 'textures')
F = lambda f, seed, o=5, sx=1, sy=1, **k: fbm(U * f * sx, V * f * sy, oct=o, seed=seed, per=None, **k)
def tf(f, seed, o=5, **k): return fbm(U * f, V * f, oct=o, seed=seed, per=f, **k)
def warp(amt, f, seed): return (U + amt * tf(f, seed, 3)) % 1, (V + amt * tf(f, seed + 5, 3)) % 1
def norm01(h): return (h - h.min()) / (h.max() - h.min())
def ramp(t, stops):
    ks = [s[0] for s in stops]; cs = np.array([s[1] for s in stops], float); return np.stack([np.interp(t, ks, cs[:, i]) for i in range(3)], -1)
def save(name, alb, h, strength, ao=None):
    N = normal_from_height(h, strength); hh = norm01(h); png(f'{T}/{name}_a.png', np.clip(alb, 0, 1) ** (1 / 2.2)); png(f'{T}/{name}_n.png', np.stack([N[..., 0], N[..., 1], hh], -1)); print(name, 'ok', alb.mean((0, 1)).round(3))
def rock():
    # layered ridged noise with sparse, broken fractures (no closed cells)
    u, v = warp(.09, 3, 3); r1 = fbm(u * 5, v * 5, oct=7, seed=2, per=5, ridged=True, gain=.55); u2, v2 = warp(.05, 7, 9); r2 = fbm(u2 * 13, v2 * 13, oct=5, seed=4, per=13, ridged=True)
    f1, f2, cid = worley(u2, v2, 4, 11); crack = 1 - (1 - sstep(0, .055, f2 - f1)) * sstep(.0, .35, tf(5, 71, 3)); facet = tf(3, 1, 3) + .5 * cid
    h = .55 * r1 + .28 * r2 + .30 * facet + .20 * (crack - 1) + .13 * tf(40, 6, 5) + .07 * tf(150, 16, 2); pits, _, _ = worley(U, V, 70, 5); h -= .10 * (1 - sstep(.05, .28, pits)) * sstep(-.1, .3, tf(6, 8, 3))
    t = norm01(h) * .5 + .5 * norm01(tf(6, 21, 7)); c = ramp(t, [(0, (.07, .073, .068)), (.35, (.19, .195, .18)), (.6, (.30, .30, .275)), (1, (.47, .46, .42))]); c = c * (1 + .30 * tf(64, 23, 4) + .16 * tf(200, 24, 2))[..., None]; c = c * (1 + .14 * tf(3, 22, 5)[..., None] * np.array([1.2, .5, -.8]))
    lich = sstep(.18, .42, tf(11, 30, 6) + .35 * tf(3, 31, 3)); c = mix(c, np.array([.46, .50, .38]), lich[..., None] * .5); c = mix(c, np.array([.09, .12, .05]), (sstep(.15, .5, tf(5, 37, 6)) * .5)[..., None]); save('rock', c * mix(.55, 1, crack)[..., None], h, 8)
def bark_oak():
    # long interlocking ridges: warped anisotropic ridged noise + short cross breaks
    w = .5 * tf(3, 1, 4); u = U * 13 + .9 * w * 2 + .35 * tf(9, 2, 4); v = V * 3 + .5 * tf(4, 3, 4)
    def an(x, y, px, py, sd): return _tile2(x, y, px, py, sd)
    a = 1 - np.abs(an(u, v, 13, 3, 5)); b = 1 - np.abs(an(u * 2, v * 2, 26, 6, 6)); c1 = 1 - np.abs(an(u * 4, v * 3, 52, 9, 7)); fib = an(u * 9, v * 5, 117, 15, 8)
    groove = sstep(.55, .99, a); h = 1 - .75 * groove ** 1.3 - .30 * sstep(.6, 1, b) - .12 * sstep(.6, 1, c1) + .07 * fib + .16 * tf(6, 9, 5) - .22 * sstep(.8, 1, 1 - np.abs(an(U * 9, V * 11 + tf(7, 12, 3), 9, 11, 15))) * (1 - groove)
    t = norm01(h); c = ramp(t, [(0, (.022, .017, .013)), (.35, (.075, .06, .046)), (.7, (.185, .155, .122)), (1, (.31, .275, .23))]); c = c * (1 + .22 * tf(4, 12, 6))[..., None]; gm = sstep(0, .5, tf(5, 14, 6)); c = mix(c, c * np.array([.78, 1.0, .6]), gm[..., None] * .8); save('bark_oak', c, h, 9)
def bark_beech():
    h = .35 * tf(5, 1, 6) + .12 * tf(24, 2, 4); f1, _, cid = worley((U + .02 * tf(5, 6, 3)) % 1, V, (9, 30), 5); len_ = (1 - sstep(.06, .3, f1)) * (cid > .62); h -= .30 * len_; wr = tf(8, 7, 5, ridged=True); h += .10 * wr
    t = norm01(.6 * h + .4 * tf(3, 9, 5)); c = ramp(t, [(0, (.09, .088, .078)), (.45, (.24, .235, .21)), (1, (.42, .42, .38))]); c = mix(c, np.array([.20, .26, .15]), (sstep(0, .5, tf(3, 13, 5)) * .5)[..., None]); c *= (1 - .5 * len_)[..., None]
    save('bark_beech', c, h, 6)
def moss():
    f1, f2, cid = worley(*warp(.02, 8, 2), 40, 3); a1, _, c2 = worley(*warp(.01, 16, 4), 96, 5); h = .55 * (1 - sstep(0, .75, f1)) * (.6 + .4 * cid) + .35 * (1 - a1) * (.5 + .5 * c2) + .5 * tf(5, 6, 5) + .1 * tf(64, 8, 3)
    t = norm01(h); c = ramp(t, [(0, (.018, .03, .008)), (.35, (.06, .10, .02)), (.65, (.14, .21, .04)), (1, (.29, .37, .09))]); k = tf(4, 9, 5)[..., None]; c = c * (1 + .25 * k * np.array([1.4, .3, -.6])); save('moss', c, h, 8)
def soil():
    h = .5 * tf(5, 1, 7) + .1 * tf(50, 2, 4); f1, _, cid = worley(U, V, 26, 3); r = .10 + .26 * cid; peb = np.clip(1 - ((f1 + .10 * tf(30, 44, 3)) / r) ** 2, 0, 1) ** .5 * (cid > .84) * sstep(.0, .35, tf(4, 5, 4)); h = h + .34 * peb
    c = ramp(norm01(tf(7, 7, 6)), [(0, (.045, .032, .02)), (.5, (.115, .085, .055)), (1, (.20, .155, .105))]); c = mix(c, np.array([.085, .078, .062]) * (.5 + .7 * cid)[..., None], sstep(.1, .3, peb)[..., None]); save('soil', c, h, 9)
def riverbed():
    lay = np.zeros((n, n)); c = np.full((n, n, 3), .06); 
    for k, (cells, s) in enumerate([(34, 1), (20, 2), (11, 3)]):
        f1, f2, cid = worley(*warp(.012, 10, 60 + k), cells, s, .8); r = .30 + .20 * cid; peb = np.sqrt(np.clip(1 - (f1 / r) ** 2, 0, 1)) / cells * 12; on = (cid * 7.7 % 1 > (.1, .35, .55)[k]) * (peb > 0); hh = peb * (.35 + .2 * k) + .1 * k; m = on & (hh > lay); lay = np.where(m, hh, lay)
        tint = np.stack([.22 + .16 * (cid * 5.3 % 1), .21 + .13 * (cid * 5.3 % 1), .17 + .09 * (cid * 3.1 % 1)], -1) * (1 + .2 * tf(24, 9 + k, 4))[..., None]; c = np.where(m[..., None], tint, c)
    save('riverbed', c * (.45 + .55 * norm01(lay))[..., None], lay + .03 * tf(40, 3, 3), 7)
def noise():
    png(f'{T}/noise.png', np.stack([norm01(tf(6, 1, 6)), norm01(tf(16, 2, 5)), norm01(1 - worley(U, V, 12, 3)[0]), norm01(1 - worley(U, V, 30, 4)[0])], -1)); print('noise ok')
    # water: sum of tileable directional waves + fine noise
    rng = np.random.default_rng(4); h = np.zeros((n, n))
    for _ in range(90): k = rng.integers(-22, 23, 2); m = np.hypot(*k) + .01; h += np.sin(2 * np.pi * (U * k[0] + V * k[1]) + rng.uniform(0, 6.28)) / m ** 1.15 * (m > 2)
    h = h / h.std() * .2 + .12 * tf(12, 5, 5); N = normal_from_height(h, 5); png(f'{T}/water_n.png', np.stack([N[..., 0], N[..., 1], norm01(h)], -1)); print('water ok')
    # falling water strands (tile in both axes): R strands, G breakup, B droplets
    w = (U + .02 * tf(3, 31, 3)) % 1; s = fbm(w * 48, V * 3, oct=1, seed=33, per=None) * 0
    def aniso(fx, fy, sd): 
        x0 = w * fx; return vnoise(x0 + 0, V * fy, seed=sd, per=None) if False else _tile2(x0, V * fy, fx, fy, sd)
    st = sum(aniso(24 * 2 ** o, 2 * 2 ** o, 40 + o) * .6 ** o for o in range(4)); d1, _, _ = worley(w, V, (70, 16), 8)
    png(f'{T}/fall.png', np.stack([norm01(st), norm01(tf(8, 50, 5) + .6 * aniso(16, 3, 55)), 1 - sstep(.05, .5, d1)], -1)); print('fall ok')
def _tile2(x, y, px, py, seed):
    x0 = np.floor(x).astype(np.int64); y0 = np.floor(y).astype(np.int64); u, v = x - x0, y - y0; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); H = lambda i, j: _hash((x0 + i) % px, (y0 + j) % py, 0, seed)
    return mix(mix(H(0, 0), H(1, 0), u), mix(H(0, 1), H(1, 1), u), v) * 2 - 1
from lwlib import _hash
def floor():
    """Leaf litter (modelled + rendered in Blender) composited over soil."""
    import zlib
    A, N = readpng(f'{T}/litter_a.png'), readpng(f'{T}/litter_n.png'); S, SN = readpng(f'{T}/soil_a.png'), readpng(f'{T}/soil_n.png'); a = A[..., 3:4]; sh = blur(a[..., 0], 5)[..., None]
    rgb = mix((S[..., :3] ** 2.2) * (1 - .55 * sh), (A[..., :3] ** 2.2) * .62, a) ** (1 / 2.2); png(f'{T}/floor_a.png', rgb); h = mix(SN[..., 2:3] * .45, .55 + .45 * A[..., :1], a); png(f'{T}/floor_n.png', np.concatenate([mix(SN[..., :2], N[..., :2], a), h], -1)); print('floor ok')
def readpng(p):
    b = open(p, 'rb').read(); i = 8; d = b''
    while i < len(b):
        l = struct.unpack('>I', b[i:i+4])[0]; t = b[i+4:i+8]
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', b[i+8:i+18])
        if t == b'IDAT': d += b[i+8:i+8+l]
        i += 12 + l
    c = {2: 3, 6: 4}[ct]; r = np.frombuffer(zlib.decompress(d), np.uint8).reshape(h, w * c + 1); assert not r[:, 0].any(); return r[:, 1:].reshape(h, w, c) / 255.
import struct, zlib
if __name__ == '__main__':
    for a in sys.argv[1:]: globals()[a]()
