"""Sharp portrait stills of a model for the three-side images, rendered by Cycles on the processor (no graphics card).
blender -b blender/lotuswild.blend --python tools/social/blender_still.py -- lotus|tree|waterfall out.png [samples] [scale%]"""
import bpy, sys
from mathutils import Vector
what, out, *r = sys.argv[sys.argv.index('--') + 1:]; samples = int(r[0]) if r else 48; pct = int(r[1]) if len(r) > 1 else 100
s = bpy.context.scene; ob = bpy.data.objects
if what == 'lotus':
    f = ob['lotus_open1_L0']; keep = [f]; P = [f.matrix_world @ Vector(b) for b in f.bound_box]; c = sum(P, Vector()) / 8; size = max((p - c).length for p in P)
    eye, look, lens = c + Vector((.35, -1, .62)).normalized() * size * 6.3, c, 62
elif what == 'tree':
    keep = [ob['oak1_L0_wood'], ob['oak1_L0_leaf']]; P = [o.matrix_world @ Vector(b) for o in keep for b in o.bound_box]; lo, hi = (Vector(f(p[i] for p in P) for i in range(3)) for f in (min, max)); c = (lo + hi) / 2; h = max(hi.z - lo.z, (hi - lo).xy.length * 1.35)
    eye, look, lens = c + Vector((.3, -1, .12)).normalized() * h * 1.62, c, 50
else:
    keep = [o for o in bpy.data.collections['Waterfall'].objects] + [ob['Terrain']] + list(bpy.data.collections['Water'].objects); eye, look, lens = Vector((13, 6, 27)), Vector((13.8, 58, 16.9)), 46
for o in ob:
    if o.type != 'LIGHT': o.hide_render = o not in keep
for c in bpy.data.collections: c.hide_render = False
def show(lc):
    lc.exclude = False; lc.holdout = lc.indirect_only = False
    for k in lc.children: show(k)
show(bpy.context.view_layer.layer_collection)
cam = ob.new('still', bpy.data.cameras.new('still')); s.collection.objects.link(cam); cam.location = eye; cam.rotation_euler = (look - eye).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens; cam.data.sensor_fit = 'VERTICAL'; cam.data.clip_end = 2000; s.camera = cam
w = bpy.data.worlds.new('still'); s.world = w; w.use_nodes = True; N, K = w.node_tree.nodes, w.node_tree.links; N.clear()
lp, a, b, mx, o = N.new('ShaderNodeLightPath'), N.new('ShaderNodeBackground'), N.new('ShaderNodeBackground'), N.new('ShaderNodeMixShader'), N.new('ShaderNodeOutputWorld')
a.inputs[0].default_value = (.85, .92, 1, 1); a.inputs[1].default_value = .9; b.inputs[0].default_value = (.045, .045, .045, 1); K.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); K.new(a.outputs[0], mx.inputs[1]); K.new(b.outputs[0], mx.inputs[2]); K.new(mx.outputs[0], o.inputs[0])
s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.cycles.max_bounces = 6; s.cycles.transparent_max_bounces = 16; s.render.threads_mode = 'FIXED'; s.render.threads = 6
s.render.use_compositing = s.render.use_sequencer = False; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 990, 1620, pct; s.render.image_settings.file_format = 'PNG'; s.render.filepath = out; bpy.ops.render.render(write_still=True); print('CHK done', what)
