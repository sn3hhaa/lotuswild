"""Fresh Blender footage for the three-side video, rendered by Cycles on the processor (no graphics card). Existing frames are skipped.
blender -b blender/lotuswild.blend --factory-startup --python tools/social/blender_side.py -- shot outdir samples step [first [last]]   (30 fps, 660x1080)"""
import bpy, sys, os, math, time
from mathutils import Vector as V
shot, out, smp, step, *rng = sys.argv[sys.argv.index('--') + 1:]; smp, step = int(smp), int(step); os.makedirs(out, exist_ok=True)
S = {'valley': (10, 2.5), 'trees': (9, 3), 'lotus': (10, 2.5), 'falls': (11, 3), 'forest': (10, 0)}; DUR, WIRE = S[shot]; n = round(DUR * 30); a, b = (int(rng[0]) if rng else 0), (int(rng[1]) if len(rng) > 1 else n)
s = bpy.context.scene; ob = bpy.data.objects; C = bpy.data.collections; ease = lambda t: t * t * (3 - 2 * t); mix = lambda p, q, t: p + (q - p) * t
def box(L): P = [o.matrix_world @ V(c) for o in L for c in o.bound_box]; return (V(min(p[i] for p in P) for i in range(3)), V(max(p[i] for p in P) for i in range(3)))
land = [ob['Terrain'], *C['Water'].objects, *C['Waterfall'].objects]
if shot == 'lotus': keep = [ob['lotus_open1_L0']]
elif shot == 'trees': keep = [ob['oak1_L0_wood'], ob['oak1_L0_leaf']]
elif shot == 'forest': keep = land + list(C['Ecosystem (Geometry Nodes)'].objects)
else: keep = land
def orbit(c, d, ang, el): return c + V((math.sin(ang) * math.cos(el), -math.cos(ang) * math.cos(el), math.sin(el))) * d
if shot in ('lotus', 'trees'): lo, hi = box(keep); mid = (lo + hi) / 2; R = max((hi - lo).x, (hi - lo).y) if shot == 'lotus' else max((hi - lo).z, (hi - lo).xy.length * 1.35)
def view(t):  # t 0..1 -> eye, look, lens
    if shot == 'lotus': return orbit(mid, R * mix(3.9, 3.0, ease(t)), mix(-.55, .75, t), mix(.72, .42, ease(t))), mid, 62
    if shot == 'trees': return orbit(mid, R * mix(1.95, 1.62, ease(t)), mix(-.3, .75, t), mix(.02, .16, t)), mid, 50
    if shot == 'falls': return V((mix(7, 17, t), mix(2, 9, ease(t)), mix(28, 26.5, t))), V((13.8, 58, 16.9)), 46
    if shot == 'valley': return V((mix(34, -6, t), mix(-168, -140, ease(t)), mix(112, 92, t))), V((mix(6, 5, t), -4, 0)), 40
    return V((mix(-2.2, 4, t), mix(-67.5, -56, t), mix(22.6, 19, t))), V((6, mix(-5, 0, t), 2.4)), 42
if shot in ('lotus', 'trees', 'falls', 'valley'):
    for lc in bpy.context.view_layer.layer_collection.children_recursive if hasattr(bpy.context.view_layer.layer_collection, 'children_recursive') else []: lc.exclude = False
    def show(lc):
        lc.exclude = False; [show(k) for k in lc.children]
    show(bpy.context.view_layer.layer_collection)
    for c in C: c.hide_render = False
    for o in ob: o.hide_render = o.type != 'LIGHT' and o not in keep
else:
    libs = {o for c in C if c.name.startswith('lib_') or c.name == 'Scatter Library' for o in c.all_objects}
    for o in ob:
        if o.type != 'LIGHT' and o not in keep and o not in libs: o.hide_render = True
    for o in keep: o.hide_render = False
cam = ob.new('side', bpy.data.cameras.new('side')); s.collection.objects.link(cam); cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_end = 3000; s.camera = cam
if shot == 'forest': s.view_settings.exposure = .55
w = bpy.data.worlds.new('side'); s.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; N.clear()
lp, e1, e2, mx, o = (N.new('ShaderNode' + k) for k in ('LightPath', 'Background', 'Background', 'MixShader', 'OutputWorld'))
e1.inputs[0].default_value = (.85, .92, 1, 1); e1.inputs[1].default_value = 2.6 if shot == 'forest' else .9; e2.inputs[0].default_value = (.045, .045, .045, 1); K.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); K.new(e1.outputs[0], mx.inputs[1]); K.new(e2.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0])
m = bpy.data.materials.new('wire'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.clear(); wf, em, tr, mm, oo = (N.new('ShaderNode' + k) for k in ('Wireframe', 'Emission', 'BsdfTransparent', 'MixShader', 'OutputMaterial'))
wf.use_pixel_size = True; wf.inputs[0].default_value = 1.1; em.inputs[0].default_value = (.26, .30, .28, 1); K.new(wf.outputs[0], mm.inputs[0]); fill = N.new('ShaderNodeEmission'); fill.inputs[0].default_value = (.045, .045, .045, 1); K.new(fill.outputs[0], mm.inputs[1]); K.new(em.outputs[0], mm.inputs[2]); K.new(mm.outputs[0], oo.inputs[0])
c = s.cycles; s.render.engine = 'CYCLES'; c.device = 'CPU'; c.use_adaptive_sampling = False; c.seed = 7; c.denoising_quality = 'FAST'; c.denoising_prefilter = 'NONE'; c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 12; s.render.use_persistent_data = True; s.render.threads_mode = 'FIXED'; s.render.threads = 7
s.render.use_compositing = s.render.use_sequencer = False; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 660, 1080, 100; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 97; dec = None
for f in range(a, b, step):
    p = os.path.join(out, f'{f:04d}.jpg')
    if os.path.exists(p): continue
    t0 = time.time(); wire = f < WIRE * 30; bpy.context.view_layer.material_override = m if wire else None; c.samples = 12 if wire else smp; c.use_denoising = not wire
    if shot in ('valley', 'falls'):
        if wire and not dec: dec = ob['Terrain'].modifiers.new('wire', 'DECIMATE'); dec.decimate_type = 'UNSUBDIV'; dec.iterations = 4 if shot == 'valley' else 2
        if dec: dec.show_render = wire
    eye, look, lens = view(f / (n - 1)); cam.location = eye; cam.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
    s.render.filepath = p; bpy.ops.render.render(write_still=True); print('CHK', shot, f, f'{time.time() - t0:.1f}s', flush=True)
