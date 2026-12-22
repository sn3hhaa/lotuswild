"""Rocks: displaced, planar-cut and stratified meshes. Vertex colour: R cavity occlusion, G height fraction, B edge wear, A variant."""
import bpy, numpy as np, lwlib as L
from lwlib import fbm, sstep, mix
def ico(sub):
    import bmesh; bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1); me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); F = np.empty(len(me.polygons) * 3, int); me.polygons.foreach_get('vertices', F); bpy.data.meshes.remove(me); return V.reshape(-1, 3), F.reshape(-1, 3)
def n3(p, f, s, o=5, **k): return fbm(p[:, 0] * f + 50, p[:, 1] * f + 50, p[:, 2] * f + 50, oct=o, seed=s, **k)
def shape(V, seed, kind, size):
    r = np.random.default_rng(seed); D = V / np.linalg.norm(V, axis=1, keepdims=True); sc = np.array(size, float); P = D * 1.0
    if kind == 'river': P *= (1 + .16 * n3(D, .9, seed, 3) + .025 * n3(D, 4, seed + 1, 3))[:, None]; P[:, 2] = np.sign(P[:, 2]) * np.abs(P[:, 2]) ** 1.1
    else:
        P *= (1 + .42 * n3(D, 1.05, seed, 3))[:, None]; cuts = {'boulder': 9, 'crag': 15, 'cliff': 13}[kind]
        for k in range(cuts):   # irregular planar fractures
            n = r.normal(size=3); n[2] *= .7; n /= np.linalg.norm(n); d = r.uniform(.60, .88); x = P @ n + .05 * n3(P, 2.4, seed + k, 3); over = np.maximum(x - d, 0); P -= n[None] * (over * (.90 if kind != 'boulder' else .74))[:, None]
        if kind in ('cliff', 'crag'):
            z = P[:, 2] * (5.2 if kind == 'cliff' else 3.4) + .55 * n3(P, 1.1, seed + 31, 3); st = z - np.floor(z); lay = L._hash(np.floor(z).astype(np.int64), 0 * np.floor(z).astype(np.int64), 0, seed) - .5; h = np.linalg.norm(P[:, :2], axis=1, keepdims=True) + 1e-6; prof = lay * .17 - .085 * (1 - sstep(0, .16, st)) - .04 * sstep(.86, 1, st); P[:, :2] += P[:, :2] / h * prof[:, None]
            v = 1 - np.abs(n3(P * [1, 1, .22], 2.1, seed + 37, 3)); P[:, :2] -= P[:, :2] / h * (.16 * sstep(.86, 1, v))[:, None]
        P += D * (.07 * n3(P, 3.2, seed + 40, 5, ridged=True) + .022 * n3(P, 11, seed + 41, 4))[:, None]
    return P * sc
def finish(P, F, name, coln, loc):
    N = np.zeros_like(P); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); [np.add.at(N, F[:, i], fn) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    lap = np.zeros_like(P); cnt = np.zeros(len(P)); [(np.add.at(lap, F[:, i], P[F[:, j]]), np.add.at(cnt, F[:, i], 1)) for i in range(3) for j in range(3) if i != j]; cur = ((lap / cnt[:, None] - P) * N).sum(1); 
    for _ in range(3): a = np.zeros(len(P)); [np.add.at(a, F[:, i], cur[F[:, j]]) for i in range(3) for j in range(3) if i != j]; cur = .5 * cur + .5 * a / cnt
    q = cur / (np.std(cur) + 1e-9); ao = np.clip(1 - .22 * np.clip(q, 0, 3), .3, 1); wear = np.clip(-q * .35, 0, 1); hf = (P[:, 2] - P[:, 2].min()) / np.ptp(P[:, 2]); b = L.MB(); b.add(P, np.stack([P[:, 0], P[:, 1]], 1) * .3, F, np.stack([ao, hf, wear, np.full(len(P), .5)], 1))
    return L.put(b.obj(name, [L.mat('M_rock', rough=.85, img=f'{L.PUB}/textures/rock_a.png', nrm=f'{L.PUB}/textures/rock_n.png')]), coln, loc)
SPEC = [('boulder1', 'boulder', 3, (1.5, 1.15, .95)), ('boulder2', 'boulder', 17, (1.2, 1.3, 1.05)), ('boulder3', 'boulder', 29, (1.75, 1.1, .8)), ('boulder4', 'crag', 5, (1.3, 1.1, 1.25)), ('river1', 'river', 41, (.62, .5, .30)), ('river2', 'river', 52, (.5, .55, .34)), ('river3', 'river', 63, (.72, .46, .26)),
        ('ledge1', 'cliff', 71, (2.6, 1.7, .75)), ('ledge2', 'cliff', 82, (2.2, 1.9, .9)), ('cliff1', 'cliff', 93, (3.4, 2.6, 4.4)), ('cliff2', 'cliff', 104, (3.0, 2.4, 5.2)), ('cliff3', 'cliff', 115, (4.2, 2.8, 3.6)), ('cliff4', 'crag', 126, (3.2, 2.7, 4.0))]
def arch():
    """Natural arch: elliptical sweep with a rocky, stratified section."""
    out = []
    for lod, (n, m) in enumerate(((150, 80), (54, 28))):
        t = np.linspace(-.10, 1.10, n)[:, None] * np.pi; a = np.linspace(0, 2 * np.pi, m, endpoint=False)[None]; r = .95 + .34 * np.abs(np.cos(t)) ** 2; c = np.stack([np.cos(t) * 3.1, 0 * t, np.sin(t) * 2.9], -1); e1 = np.stack([np.cos(t), 0 * t, np.sin(t)], -1); e2 = np.array([0, 1.25, 0]); P = c + (e1 * np.cos(a)[..., None] + e2 * np.sin(a)[..., None]) * r[..., None]; P = P.reshape(-1, 3); d = P - np.broadcast_to(c, (n, m, 3)).reshape(-1, 3); u = d / np.linalg.norm(d, axis=1, keepdims=True); z = P[:, 2] * 2.6 + .5 * n3(P, .6, 5, 3); st = z - np.floor(z)
        P = P + u * (.34 * n3(P, .5, 7, 4) + .16 * n3(P, 1.6, 8, 5, ridged=True) - .12 * (1 - sstep(0, .2, st)))[:, None]; i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); k = (i * m + j).ravel(); k2 = (i * m + (j + 1) % m).ravel(); F = np.concatenate([np.stack([k, k + m, k2], 1), np.stack([k2, k + m, k2 + m], 1)]); out.append(finish(P, F, f'arch_L{lod}', 'Rocks', (60, 190 + lod * 12, 0)))
    return out
def run():
    L.clear('Rocks'); objs = []; IC = {k: ico(k) for k in (6, 5, 4, 3)}
    for i, (n, kind, seed, size) in enumerate(SPEC):
        big = n.startswith(('cliff', 'ledge', 'boulder'))
        for lod, sub in enumerate((6, 4) if big else (4, 3)): V, F = IC[sub]; objs.append(finish(shape(V, seed, kind, size), F, f'{n}_L{lod}', 'Rocks', (i * 8 - 48, 260 + lod * 14, 0)))
        L.look((i * 8 - 48, 260, 0), 15, 72, 20); L.redraw()
    objs += arch(); L.look((0, 262, 0), 62, 66, 12); L.redraw(); L.export(objs, 'rocks.glb')
