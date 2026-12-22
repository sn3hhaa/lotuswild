"""Models real leaf geometry (veins, folds, lobes) into sprays and fronds, then renders them orthographically to
albedo+alpha and normal cards. This is where every leaf texture in the forest comes from."""
import bpy, os, numpy as np, lwlib as L
from lwlib import mix, sstep
rng = np.random.default_rng(12)
PAL = {'oak': [(.055, .115, .018), (.105, .185, .03), (.17, .24, .045)], 'beech': [(.06, .14, .022), (.12, .23, .035), (.20, .30, .055)], 'fine': [(.045, .10, .02), (.09, .165, .03), (.15, .21, .05)],
       'fern': [(.045, .115, .018), (.085, .19, .03), (.14, .26, .05)], 'ivy': [(.018, .055, .014), (.035, .09, .02), (.07, .14, .035)], 'litter': [(.10, .052, .02), (.19, .105, .036), (.27, .17, .06), (.14, .12, .04), (.075, .04, .022)]}
def leaf(b, base, d, up, ln, wd, kind='ovate', col=(.1, .2, .03), fold=.25, curl=.25, nu=8, nv=18, z=0):
    t = np.linspace(0, 1, nv)[:, None]; s = np.linspace(-1, 1, 2 * nu + 1)[None]
    w = np.sin(np.pi * t ** .8) ** .85 * (1 - .25 * t) if kind != 'needle' else np.sin(np.pi * t ** .6) ** .5
    if kind == 'oak': w = w * (.74 + .34 * np.abs(np.sin(t * np.pi * 4.2)) ** .7)
    if kind == 'ivy': w = np.clip(np.interp(t, [0, .06, .2, .34, .45, .6, .8, 1], [.25, .85, 1.0, .62, .70, .40, .2, 0]), 0, 1)
    if kind == 'serr': w = w * (1 + .07 * np.sin(t * 60))
    x = s * w * wd * .5; y = np.broadcast_to(t * ln, x.shape); lat = np.abs(((t * 9 - np.abs(s) * 2.0) % 1) - .5) * 2; vein = np.maximum(sstep(.80, .97, lat) * (1 - np.abs(s) ** 3) * .8, sstep(.12, .03, np.abs(s)) * 1.0) * (w > .02)
    h = np.abs(s) * w * wd * .5 * fold - curl * ln * (t ** 2) * .5 + .012 * ln * (1 - vein) + .03 * ln * np.sin(t * 7 + s * 2) * .3
    d = np.asarray(d, float) / np.linalg.norm(d); up = np.asarray(up, float); sd = np.cross(d, up); sd /= np.linalg.norm(sd); up = np.cross(sd, d); P = np.asarray(base, float) + x[..., None] * sd + y[..., None] * d + h[..., None] * up; P[..., 2] += z
    c = np.asarray(col) * (1 + .30 * (1 - t) * 0 - .10 * np.abs(s)[..., None].squeeze(-1) * 0)[..., None] if False else np.broadcast_to(np.asarray(col), P.shape).copy()
    c = c * (1 + .55 * vein[..., None] * np.array([1.1, .8, .9])) * (1 + .10 * L.vnoise(x / ln * 9 + base[0] * 7, y / ln * 9)[..., None]) * (.82 + .25 * t[..., None]); edge = sstep(.8, 1, np.abs(s)); c = c * (1 - .15 * edge[..., None])
    i, j = np.meshgrid(np.arange(nv - 1), np.arange(2 * nu), indexing='ij'); k = (i * (2 * nu + 1) + j).ravel(); q = 2 * nu + 1
    b.add(P, np.zeros((P.shape[0] * P.shape[1], 2)), np.stack([k, k + 1, k + q + 1, k + q], 1), np.concatenate([c, np.ones_like(c[..., :1])], -1).reshape(-1, 4))
def pick(p): c = PAL[p]; i = rng.random() * (len(c) - 1); k = int(i); return mix(np.array(c[k]), np.array(c[min(k + 1, len(c) - 1)]), i - k) * rng.uniform(.8, 1.2)
def twig(b, P, r, col=(.07, .05, .03)): b.tube(P, np.linspace(r, r * .3, len(P)), 6, c=(*col, 1))
def spray(kind, pal, n_side=5, seed=0, leafL=.17, asp=.55, subs=7, per=6):
    """Flat-ish branch spray filling a 1x1 card, attached at bottom centre."""
    global rng; rng = np.random.default_rng(seed); b = L.MB(); t = np.linspace(0, 1, 12); main = np.stack([.05 * np.sin(t * 3 + seed), -.49 + .86 * t, .0 * t], 1); twig(b, main, .008)
    ends = []
    for i in range(subs):
        f = .10 + .82 * i / (subs - 1); side = 1 if i % 2 else -1; o = main[int(f * 11)]; ln = (.44 - .24 * abs(f - .4)) * rng.uniform(.85, 1.1) * (1 - .35 * f); a = np.radians(rng.uniform(42, 62) - 22 * f) * side; tt = np.linspace(0, 1, 8)
        S = o + np.stack([np.sin(a) * tt * ln, np.cos(a) * tt * ln + .05 * tt ** 2, -.05 * tt ** 2 + rng.uniform(-.03, .03) * tt], 1); twig(b, S, .0045); ends.append(S)
    ends.append(main[5:])
    for S in ends:
        T = S[-1] - S[0]; T /= np.linalg.norm(T); N = np.array([-T[1], T[0], 0])
        for k in range(per + 1):
            f = k / per; p = S[int(f * (len(S) - 1))]; sd = 1 if k % 2 else -1; a = 0 if k == per else np.radians(rng.uniform(38, 70)) * sd; d = T * np.cos(a) + N * np.sin(a) + np.array([0, 0, rng.uniform(-.35, .25)]); sc = leafL * rng.uniform(.75, 1.15)
            leaf(b, p, d, (rng.uniform(-.35, .35), rng.uniform(-.35, .35), 1), sc, sc * asp, kind, pick(pal), rng.uniform(.1, .5), rng.uniform(0, .5), z=rng.uniform(-.03, .05))
    return b
def fern():
    b = L.MB(); t = np.linspace(0, 1, 40); R = np.stack([.0 * t, -.495 + .98 * t, 0 * t], 1); twig(b, R, .006, (.09, .10, .03)); n = 30
    for i in range(n):
        f = .10 + .89 * i / n; ln = .30 * np.sin(np.pi * min(1, (f * .93 + .10)) ** .75) ** .9 * (1 - .22 * f) + .012; 
        for sd in (-1, 1):
            a = np.radians(76 - 26 * f); d = np.array([np.sin(a) * sd, np.cos(a), 0]); o = np.array([0, -.495 + .98 * f, 0]); m = max(4, int(ln / .0165)); col = pick('fern'); tt = np.linspace(0, 1, 6)[:, None]; twig(b, o + d * tt * ln + np.array([0, .03, 0]) * tt ** 2 * ln * 4, .002, (.08, .12, .03))
            for j in range(m):
                g = (j + .5) / m; p = o + d * g * ln + np.array([0, .03, 0]) * g ** 2 * ln * 4; pl = (.034 * (1 - g) ** .7 + .006) * (.55 + ln * 1.3); nn = np.array([-d[1], d[0], 0])
                for q in (-1, 1): leaf(b, p, nn * q + d * .45, (0, 0, 1), pl, pl * .55, 'ovate', col * rng.uniform(.9, 1.1), .3, .3, 3, 6)
    return b
def ivy():
    b = L.MB(); global rng; rng = np.random.default_rng(4)
    for x0 in (-.24, .0, .25):
        t = np.linspace(0, 1, 26); P = np.stack([x0 + .05 * np.sin(t * 7 + x0 * 20), .5 - t * (1 - abs(x0) * .8), .02 * np.sin(t * 9)], 1); twig(b, P, .005, (.06, .045, .03))
        for k in range(1, 26):
            sd = 1 if k % 2 else -1; d = np.array([sd * rng.uniform(.5, 1), rng.uniform(-.9, .1), rng.uniform(0, .4)]); s = rng.uniform(.075, .125); leaf(b, P[k], d, (rng.uniform(-.4, .4), .3, 1), s, s * .95, 'ivy', pick('ivy'), .15, .3, z=rng.uniform(0, .05))
    return b
def litter():
    b = L.MB(); global rng; rng = np.random.default_rng(8)
    for k in range(1150):
        p = np.array([*rng.uniform(-.5, .5, 2), 0]); a = rng.uniform(0, 6.28); s = rng.uniform(.045, .085); kind = ('oak', 'ovate', 'serr')[k % 3]; col = pick('litter') * (.45 + .75 * k / 1150); d = (np.cos(a), np.sin(a), rng.uniform(-.2, .2)); up = (rng.uniform(-.4, .4), rng.uniform(-.4, .4), 1); f, c = rng.uniform(0, .5), rng.uniform(-.3, .6); st = rng.bit_generator.state
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                q = p + [ox, oy, k * .00009]
                if abs(q[0]) < .6 and abs(q[1]) < .6: leaf(b, q, d, up, s, s * .55, kind, col, f, c, 4, 9)
    return b
def bake(b, name, res=1024, solid=False):
    sc = bpy.data.scenes.get('Bake') or bpy.data.scenes.new('Bake'); 
    for o in list(sc.collection.objects): bpy.data.objects.remove(o)
    o = b.obj('card_' + name); sc.collection.objects.link(o); z = np.concatenate(b.v)[:, 2]; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.type = 'ORTHO'; cam.data.ortho_scale = 1; cam.location = (0, 0, 3); sc.collection.objects.link(cam); sc.camera = cam
    sc.render.engine = 'BLENDER_EEVEE'; sc.eevee.taa_render_samples = 24; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.dither_intensity = 0
    out = []
    for mode in ('a', 'n'):
        m = bpy.data.materials.new('bk'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); mo = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], mo.inputs[0])
        if mode == 'a':
            v = nt.nodes.new('ShaderNodeVertexColor'); v.layer_name = 'Color'; g = nt.nodes.new('ShaderNodeGamma'); g.inputs[1].default_value = 1 / 2.2; ge = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = float(np.percentile(z, 3)); mr.inputs[2].default_value = float(np.percentile(z, 85)); mr.inputs[3].default_value = .42; mr.inputs[4].default_value = 1
            mu = nt.nodes.new('ShaderNodeVectorMath'); mu.operation = 'SCALE'; nt.links.new(ge.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs[2], mr.inputs[0]); nt.links.new(v.outputs[0], mu.inputs[0]); nt.links.new(mr.outputs[0], mu.inputs['Scale']); nt.links.new(mu.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], e.inputs[0])
        else:
            ge = nt.nodes.new('ShaderNodeNewGeometry'); a = nt.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = (.5,) * 3; a.inputs[2].default_value = (.5,) * 3; nt.links.new(ge.outputs['Normal'], a.inputs[0]); nt.links.new(a.outputs[0], e.inputs[0])
        o.data.materials.clear(); o.data.materials.append(m); p = os.path.join(L.ROOT, '.cache', f'bk_{name}_{mode}.png'); sc.render.filepath = p; bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(p); im.colorspace_settings.name = 'Non-Color'; A = np.array(im.pixels[:], np.float32).reshape(res, res, 4)[::-1]; bpy.data.images.remove(im); out.append(A)
    A, N = out; al = A[..., 3:4]; rgb = A[..., :3].copy(); nr = N[..., :3].copy()
    if not solid:   # bleed colour outwards so mip-mapped edges never go dark
        w = (al > .5).astype(np.float32); acc = rgb * w; nac = nr * w; 
        for r in (1, 2, 4, 8, 16, 32): 
            bw, bc, bn = L.blur(w, r), L.blur(acc, r), L.blur(nac, r); hole = w < .5; fill = hole & (bw > 1e-3); acc = np.where(fill, bc / np.maximum(bw, 1e-3), acc); nac = np.where(fill, bn / np.maximum(bw, 1e-3), nac); w = np.where(fill, 1, w)
        rgb = np.where(w > 0, acc, acc.sum((0, 1)) / max(1, w.sum())); nr = np.where(w > 0, nac, .5)
    T = os.path.join(L.PUB, 'textures'); L.png(f'{T}/{name}_a.png', rgb if solid else np.concatenate([rgb, al], -1)); L.png(f'{T}/{name}_n.png', nr); print(name, 'coverage %.2f' % al.mean())
def show(b, name, i):
    o = L.put(b.obj('Cards_' + name, [L.mat('M_vcol', rough=.6, vcol=True)]), 'FoliageCards', (300 + i * 1.15, 0, 0)); L.look((300 + i * .575, 0, 0), 2 + i * .9, 25, 0); L.redraw()
def run():
    L.clear('FoliageCards'); S = [('leaf_oak', spray('oak', 'oak', seed=1, leafL=.19, asp=.60, subs=7, per=5)), ('leaf_beech', spray('ovate', 'beech', seed=2, leafL=.155, asp=.58, subs=8, per=7)), ('leaf_fine', spray('serr', 'fine', seed=3, leafL=.115, asp=.42, subs=9, per=9)), ('fern', fern()), ('ivy', ivy())]
    for i, (n, b) in enumerate(S): show(b, n, i)
    for n, b in S: bake(b, n)
    b = litter(); show(b, 'litter', 5); bake(b, 'litter', 1024)
def rerun_fern_litter():
    global rng; rng = np.random.default_rng(77); b = fern(); show(b, 'fern', 3); bake(b, 'fern'); b = litter(); show(b, 'litter', 5); bake(b, 'litter')
