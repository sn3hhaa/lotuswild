"""Shared helpers for the LOTUSWILD asset pipeline. Pure numpy parts also run outside Blender."""
import numpy as np, zlib, struct, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUB = os.path.join(ROOT, 'public'); ASSETS = os.path.join(ROOT, 'blender', 'assets')

# ---------------------------------------------------------------- noise
_R = np.random.default_rng(77).random(65536).astype(np.float32)
def _hash(ix, iy, iz, seed): return _R[(ix * 7919 + iy * 26407 + iz * 48611 + ((ix * 31) ^ (iy * 1021)) + seed * 9973) & 0xffff]
def vnoise(x, y, z=None, seed=0, per=None):
    """Smooth value noise in [-1,1]; per = integer lattice period for tileable output."""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64); x, y = np.broadcast_arrays(x, y)
    x0 = np.floor(x); y0 = np.floor(y); fx = (x - x0).astype(np.float32); fy = (y - y0).astype(np.float32); x0 = x0.astype(np.int64); y0 = y0.astype(np.int64)
    u = fx * fx * fx * (fx * (fx * 6 - 15) + 10); v = fy * fy * fy * (fy * (fy * 6 - 15) + 10); x1, y1 = x0 + 1, y0 + 1
    if per: x0, x1, y0, y1 = x0 % per, x1 % per, y0 % per, y1 % per
    def plane(k):
        a = _hash(x0, y0, k, seed); b = _hash(x1, y0, k, seed); c = _hash(x0, y1, k, seed); d = _hash(x1, y1, k, seed); a = a + (b - a) * u; return a + (c + (d - c) * u - a) * v
    if z is None: return plane(0) * 2 - 1
    z = np.broadcast_to(np.asarray(z, np.float64), x.shape); z0 = np.floor(z); w = (z - z0).astype(np.float32); z0 = z0.astype(np.int64); w = w * w * (3 - 2 * w); a = plane(z0)
    return (a + (plane(z0 + 1) - a) * w) * 2 - 1
def fbm(x, y, z=None, oct=5, seed=0, gain=.5, lac=2.0, per=None, ridged=False):
    s = 0; a = 1; n = 0; f = 1
    for o in range(oct):
        v = vnoise(np.asarray(x) * f, np.asarray(y) * f, None if z is None else np.asarray(z) * f, seed + o * 17, None if per is None else int(per * f))
        if ridged: v = 1 - 2 * np.abs(v)
        s = s + v * a; n += a; a *= gain; f *= lac
    return s / n
def worley(u, v, cells, seed=0, jitter=1.0):
    """Tileable Worley. u,v in [0,1). cells = (nx,ny). Returns F1, F2, cell id in [0,1]."""
    nx, ny = cells if isinstance(cells, tuple) else (cells, cells)
    x, y = u * nx, v * ny; ix, iy = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    f1 = np.full(x.shape, 9.); f2 = np.full(x.shape, 9.); cid = np.zeros(x.shape)
    for j in (-1, 0, 1):
        for i in (-1, 0, 1):
            cx, cy = ix + i, iy + j; a, b = cx % nx, cy % ny; z = np.zeros_like(a)
            px = cx + .5 + (_hash(a, b, z, seed) - .5) * jitter; py = cy + .5 + (_hash(a, b, z, seed + 7) - .5) * jitter
            d = np.hypot(px - x, py - y); idv = _hash(a, b, z, seed + 13); m = d < f1
            f2 = np.where(m, f1, np.minimum(f2, d)); cid = np.where(m, idv, cid); f1 = np.where(m, d, f1)
    return f1, f2, cid
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t

# ---------------------------------------------------------------- images
def png(path, a):
    a = np.clip(np.asarray(a), 0, 1); a = (a * 255 + .5).astype(np.uint8) if a.dtype != np.uint8 else a
    if a.ndim == 2: a = a[..., None]
    h, w, c = a.shape; raw = np.concatenate([np.zeros((h, 1), np.uint8), a.reshape(h, w * c)], 1).tobytes()
    ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw, 6)) + ch(b'IEND', b''))
def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * .5 + .5
def blur(h, r):
    for _ in range(2):
        for ax in (0, 1): h = sum(np.roll(h, k, ax) for k in range(-r, r + 1)) / (2 * r + 1)
    return h

# ---------------------------------------------------------------- Blender side
try: import bpy
except ImportError: bpy = None
class MB:
    """Mesh accumulator: verts, uvs, colours, quads/tris in numpy, one pass to a bpy mesh."""
    def __init__(s): s.v = []; s.uv = []; s.c = []; s.f = []; s.m = []; s.n = 0
    def add(s, v, uv, f, c=(1, 1, 1, 1), mat=0):
        v = np.asarray(v, float).reshape(-1, 3); k = len(v); c = np.asarray(c, float); c = np.broadcast_to(c, (k, 4)) if c.ndim == 1 else c
        s.v.append(v); s.uv.append(np.asarray(uv, float).reshape(-1, 2)); s.c.append(c)
        f = np.asarray(f, int); s.f.append(f + s.n); s.m.append((len(f), mat)); s.n += k
    def tube(s, P, R, sides=8, uvs=(1, 1), c=(1, 1, 1, 1), mat=0, wob=None, v0=0.0):
        """Tube along points P with radii R. wob(t_index_array, angle) -> radius multiplier."""
        P = np.asarray(P, float); R = np.asarray(R, float); n = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9
        a = np.array([0, 0, 1.]) if abs(T[0][2]) < .9 else np.array([1., 0, 0]); N = np.zeros_like(P); u = np.cross(T[0], a); u /= np.linalg.norm(u)
        for i in range(n): u = u - T[i] * u.dot(T[i]); u /= np.linalg.norm(u) + 1e-9; N[i] = u
        B = np.cross(T, N); ang = np.linspace(0, 2 * np.pi, sides + 1); r = R[:, None] * (np.ones((n, sides + 1)) if wob is None else wob(np.arange(n)[:, None], ang[None]))
        V = P[:, None] + (N[:, None] * np.cos(ang)[None, :, None] + B[:, None] * np.sin(ang)[None, :, None]) * r[..., None]
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) + v0
        rep = max(1, round(R[0] * 2 * np.pi * uvs[0])); UV = np.stack(np.broadcast_arrays(ang[None] / (2 * np.pi) * rep, L[:, None] * uvs[1]), -1)
        i, j = np.meshgrid(np.arange(n - 1), np.arange(sides), indexing='ij'); k = (i * (sides + 1) + j).ravel(); q = np.stack([k, k + 1, k + sides + 2, k + sides + 1], 1)
        if np.ndim(c) == 2 and len(c) == n: c = np.repeat(np.asarray(c), sides + 1, 0)
        s.add(V, UV, q, c, mat); return V
    def obj(s, name, mats=(), smooth=True, normals=None):
        me = bpy.data.meshes.new(name); V = np.concatenate(s.v); UV = np.concatenate(s.uv); C = np.concatenate(s.c)
        nv = np.concatenate([np.full(len(f), f.shape[1]) for f in s.f if len(f)]); li = np.concatenate([f.ravel() for f in s.f if len(f)]); mi = np.concatenate([np.full(k, m) for k, m in s.m if k])
        me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li.astype(np.int32)); me.polygons.add(len(nv)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(nv)[:-1]]).astype(np.int32)); me.update(calc_edges=True)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv', UV[li].ravel())
        ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', C.ravel())
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', np.full(len(nv), smooth)); me.update()
        if normals is not None: me.normals_split_custom_set_from_vertices(np.asarray(normals).tolist())
        o = bpy.data.objects.new(name, me); return o
def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if not c: c = bpy.data.collections.new(name); (parent or bpy.context.scene.collection).children.link(c)
    return c
def put(o, cname, loc=(0, 0, 0)): coll(cname).objects.link(o); o.location = loc; return o
def clear(cname):
    c = bpy.data.collections.get(cname)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o)
def mat(name, col=(.5, .5, .5), rough=.8, img=None, nrm=None, alpha=False, vcol=False):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Base Color'].default_value = (*col, 1)
    if img:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(img, check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color'])
        if alpha: nt.links.new(t.outputs[1], b.inputs['Alpha'])
    elif vcol:
        t = nt.nodes.new('ShaderNodeVertexColor'); t.layer_name = 'Color'; nt.links.new(t.outputs[0], b.inputs['Base Color'])
    if nrm:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(nrm, check_existing=True); t.image.colorspace_settings.name = 'Non-Color'
        k = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(t.outputs[0], k.inputs[1]); nt.links.new(k.outputs[0], b.inputs['Normal'])
    m.diffuse_color = (*col, 1); return m
def look(center=(0, 0, 0), dist=30, pitch=62, yaw=30):
    """Frame the live viewport."""
    from mathutils import Euler, Vector
    for w in bpy.context.window_manager.windows:
        for a in w.screen.areas:
            if a.type == 'VIEW_3D':
                r = a.spaces.active.region_3d; r.view_perspective = 'PERSP'; r.view_rotation = Euler((math.radians(pitch), 0, math.radians(yaw))).to_quaternion(); r.view_location = Vector(center); r.view_distance = dist; a.tag_redraw()
def redraw():
    try:
        w = bpy.context.window_manager.windows[0]; [a.tag_redraw() for a in w.screen.areas]; ar = next(a for a in w.screen.areas if a.type == 'VIEW_3D')
        import io, contextlib
        with bpy.context.temp_override(window=w, area=ar, region=ar.regions[-1]): bpy.ops.wm.redraw_timer(type='DRAW_WIN_SWAP', iterations=1)
        import time; time.sleep(.35)
    except Exception as e: print('redraw', e)
def export(objs, fn, draco=True):
    """Export objects as GLB without their real materials (the Three.js side owns materials)."""
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; saved = [(o, o.location.copy()) for o in objs]
    for o in objs:
        if o.parent is None: o.location = (0, 0, 0)
    p = os.path.join(PUB, 'models', fn)
    bpy.ops.export_scene.gltf(filepath=p, export_format='GLB', use_selection=True, export_apply=True, export_materials='PLACEHOLDER', export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_animations=False, export_yup=True, export_tangents=False,
        export_draco_mesh_compression_enable=draco, export_draco_mesh_compression_level=6, export_draco_position_quantization=14, export_draco_normal_quantization=10, export_draco_texcoord_quantization=12)
    for o, l in saved: o.location = l
    bpy.ops.object.select_all(action='DESELECT'); redraw()
    tri = sum(sum(len(q.vertices) - 2 for q in o.data.polygons) for o in objs if o.type == 'MESH'); print(f'{fn}: {len(objs)} meshes {tri} tris {os.path.getsize(p)//1024} KB')
