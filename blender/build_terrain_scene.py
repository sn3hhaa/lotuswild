"""Load the generated terrain into the Blender project as an editable mesh with water surfaces."""
import bpy, json, os, numpy as np, lwlib as L
def run(step=3):
    L.clear('Terrain'); D = os.path.join(L.PUB, 'data'); meta = json.load(open(os.path.join(D, 'layout.json'))); n = meta['n']; S = meta['size']
    H = np.fromfile(os.path.join(D, 'height.bin'), '<f4').reshape(n, n)[::step, ::step]; m = H.shape[0]; ax = np.linspace(-S/2, S/2, n)[::step]; X, Z = np.meshgrid(ax, ax)
    lev = np.fromfile(os.path.join(D, 'waterdist.bin'), '<f4').reshape((n+1)//2, -1); wi = np.clip((np.arange(m) * step) // 2, 0, lev.shape[0]-1); wd = lev[np.ix_(wi, wi)]
    gx, gz = np.gradient(H, S / (n-1) * step); sl = L.sstep(.7, 1.5, np.hypot(gx, gz))[..., None]; k = L.fbm(X/6, Z/6, oct=4)[..., None] * .5 + .5
    c = L.mix(np.array([.05, .085, .022]), np.array([.10, .085, .04]), k); c = L.mix(c, np.array([.16, .16, .15]), sl); c = L.mix(np.array([.05, .04, .028]), c, L.sstep(-1, 1.6, wd)[..., None])
    i, j = np.meshgrid(np.arange(m-1), np.arange(m-1), indexing='ij'); a = (i*m+j).ravel(); b = L.MB(); b.add(np.stack([X, -Z, H], -1), np.stack([X, Z], -1) / 4, np.stack([a, a+m, a+m+1, a+1], 1), np.concatenate([c, np.ones_like(sl)], -1).reshape(-1, 4))
    o = L.put(b.obj('Terrain', [L.mat('M_terrain', rough=.95, vcol=True)]), 'Terrain'); w = L.mat('M_water', (.02, .10, .09), .06)
    for p in meta['pools']:
        P = np.array(p['outline']); q = L.MB(); ctr = P.mean(0); V = np.vstack([ctr, ctr + (P-ctr) * 1.06]); K = len(P); q.add(np.stack([V[:, 0], -V[:, 1], np.full(K+1, p['level'])], 1), V/4, [(0, 1+(t+1) % K, 1+t) for t in range(K)]); L.put(q.obj('Water_'+p['name'], [w]), 'Terrain')
    for name, s in meta['streams'].items():
        P = np.array(s['pts']); T = np.gradient(P[:, :2], axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); N = np.stack([-T[:, 1], T[:, 0]], 1); A = P[:, :2] + N*P[:, 3:4]*1.15; B = P[:, :2] - N*P[:, 3:4]*1.15; K = len(P); q = L.MB()
        q.add(np.concatenate([np.stack([A[:, 0], -A[:, 1], P[:, 2]], 1), np.stack([B[:, 0], -B[:, 1], P[:, 2]], 1)]), np.zeros((2*K, 2)), [(t, t+1, K+t+1, K+t) for t in range(K-1)]); L.put(q.obj('Stream_'+name, [w]), 'Terrain')
    if not bpy.data.objects.get('Sun'):
        s = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN')); s.data.energy = 4; s.rotation_euler = (.8, .25, .6); bpy.context.scene.collection.objects.link(s)
    print('terrain mesh', m*m, 'verts')
