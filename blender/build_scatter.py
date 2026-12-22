"""Geometry Nodes ecosystem: one reusable scatter group drives every layer (trees, saplings, ferns, shrubs, grass, rocks, reeds, lily pads, lotus).
Each layer is an object with a modifier, so density, slope, moisture band, noise patches and scale stay editable in the modifier panel."""
import bpy, os, json, numpy as np, lwlib as L
GN = 'LW_Scatter'
def group():
    old = bpy.data.node_groups.get(GN)
    if old: bpy.data.node_groups.remove(old)
    g = bpy.data.node_groups.new(GN, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface; N, K = g.nodes, g.links
    def sock(n, t, d=None, lo=None, hi=None):
        s = I.new_socket(name=n, in_out='INPUT', socket_type=t)
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
    I.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    sock('Surface', 'NodeSocketObject'); sock('Plants', 'NodeSocketCollection'); sock('Spacing', 'NodeSocketFloat', 1., .02); sock('Density', 'NodeSocketFloat', .1, 0.); sock('Seed', 'NodeSocketInt', 1)
    sock('Water Min', 'NodeSocketFloat', 1.); sock('Water Max', 'NodeSocketFloat', 500.); sock('Min Up', 'NodeSocketFloat', .75, 0., 1.); sock('Patch Size', 'NodeSocketFloat', 12., .1); sock('Patch Cover', 'NodeSocketFloat', .5, 0., 1.); sock('Scale Min', 'NodeSocketFloat', .8); sock('Scale Max', 'NodeSocketFloat', 1.2); sock('Follow Slope', 'NodeSocketFloat', .3, 0., 1.); sock('Sink', 'NodeSocketFloat', 0.); sock('Path Clear', 'NodeSocketFloat', 0., 0.)
    def nd(t, x, y, **p):
        n = N.new(t); n.location = (x, y)
        for k, v in p.items(): setattr(n, k, v)
        return n
    i = nd('NodeGroupInput', -1400, 0); o = nd('NodeGroupOutput', 1300, 0); J = lambda a, b: K.new(a, b)
    surf = nd('GeometryNodeObjectInfo', -1150, 260, transform_space='RELATIVE'); J(i.outputs['Surface'], surf.inputs['Object'])
    def m(op, a, b, x, y):
        n = nd('ShaderNodeMath', x, y, operation=op)
        for k, v in enumerate((a, b)):
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: J(v, n.inputs[k])
        return n.outputs[0]
    # selection mask: moisture band x slope x patch noise
    wd = nd('GeometryNodeInputNamedAttribute', -1150, -120, data_type='FLOAT'); wd.inputs['Name'].default_value = 'water_dist'; w = wd.outputs['Attribute']
    nrm = nd('GeometryNodeInputNormal', -1150, -330); sp = nd('ShaderNodeSeparateXYZ', -950, -330); J(nrm.outputs[0], sp.inputs[0])
    pos = nd('GeometryNodeInputPosition', -1150, -500); sc = m('DIVIDE', 1., i.outputs['Patch Size'], -1150, -640); nz = nd('ShaderNodeTexNoise', -900, -520, noise_dimensions='4D'); J(pos.outputs[0], nz.inputs['Vector']); J(sc, nz.inputs['Scale']); J(i.outputs['Seed'], nz.inputs['W']); nz.inputs['Detail'].default_value = 3
    thr = m('SUBTRACT', 1., i.outputs['Patch Cover'], -900, -760); thr = m('MULTIPLY_ADD', thr, .44, -720, -760); thr.node.inputs[2].default_value = .28
    pat = nd('ShaderNodeMapRange', -520, -560, interpolation_type='SMOOTHSTEP'); J(nz.outputs[0], pat.inputs['Value']); J(thr, pat.inputs['From Min']); hi = m('ADD', thr, .12, -700, -900); J(hi, pat.inputs['From Max'])
    mask = m('MULTIPLY', m('GREATER_THAN', w, i.outputs['Water Min'], -900, -60), m('LESS_THAN', w, i.outputs['Water Max'], -900, -200), -700, -120); mask = m('MULTIPLY', mask, m('GREATER_THAN', sp.outputs[2], i.outputs['Min Up'], -720, -330), -520, -200); mask = m('MULTIPLY', mask, pat.outputs[0], -340, -300)
    pd = nd('GeometryNodeInputNamedAttribute', -720, 120, data_type='FLOAT'); pd.inputs['Name'].default_value = 'path_dist'; mask = m('MULTIPLY', mask, m('GREATER_THAN', pd.outputs['Attribute'], i.outputs['Path Clear'], -520, 60), -240, -120)
    d = nd('GeometryNodeDistributePointsOnFaces', -120, 200)
    try: d.distribute_method = 'POISSON'
    except Exception: d.inputs['Distribution Method'].default_value = 'Poisson Disk'
    J(surf.outputs['Geometry'], d.inputs['Mesh']); J(i.outputs['Spacing'], d.inputs['Distance Min']); J(i.outputs['Density'], d.inputs['Density Max']); J(mask, d.inputs['Density Factor']); J(i.outputs['Seed'], d.inputs['Seed'])
    col = nd('GeometryNodeCollectionInfo', 150, -60, transform_space='ORIGINAL'); J(i.outputs['Plants'], col.inputs['Collection']); col.inputs['Separate Children'].default_value = True; col.inputs['Reset Children'].default_value = True
    up = nd('ShaderNodeCombineXYZ', 60, -330); up.inputs[2].default_value = 1; mx = nd('ShaderNodeMix', 240, -330, data_type='VECTOR'); fac = [s for s in mx.inputs if s.name == 'Factor' and s.enabled][0]; va, vb = [s for s in mx.inputs if s.name in 'AB' and s.enabled]; J(i.outputs['Follow Slope'], fac); J(up.outputs[0], va); J(d.outputs['Normal'], vb)
    al = nd('FunctionNodeAlignRotationToVector', 420, -330, axis='Z'); J([s for s in mx.outputs if s.enabled][0], al.inputs['Vector'])
    yaw = nd('FunctionNodeRandomValue', 240, -560, data_type='FLOAT'); f = [s for s in yaw.inputs if s.enabled]; f[0].default_value = 0; f[1].default_value = 6.2832; J(i.outputs['Seed'], f[-1]); cz = nd('ShaderNodeCombineXYZ', 420, -560); J([s for s in yaw.outputs if s.enabled][0], cz.inputs[2])
    e2 = nd('FunctionNodeEulerToRotation', 580, -560); J(cz.outputs[0], e2.inputs[0]); rot = nd('FunctionNodeRotateRotation', 760, -400, rotation_space='LOCAL'); J(al.outputs[0], rot.inputs[0]); J(e2.outputs[0], rot.inputs[1])
    rs = nd('FunctionNodeRandomValue', 420, -760, data_type='FLOAT'); f = [s for s in rs.inputs if s.enabled]; J(i.outputs['Scale Min'], f[0]); J(i.outputs['Scale Max'], f[1]); f[-1].default_value = 7
    ins = nd('GeometryNodeInstanceOnPoints', 940, 100); J(d.outputs['Points'], ins.inputs['Points']); J(col.outputs[0], ins.inputs['Instance']); ins.inputs['Pick Instance'].default_value = True; J(rot.outputs[0], ins.inputs['Rotation']); J([s for s in rs.outputs if s.enabled][0], ins.inputs['Scale'])
    tr = nd('GeometryNodeTranslateInstances', 1120, 60); J(ins.outputs[0], tr.inputs[0]); ne = m('MULTIPLY', i.outputs['Sink'], -1., 940, -260); cs = nd('ShaderNodeCombineXYZ', 1000, -160); J(ne, cs.inputs[2]); J(cs.outputs[0], tr.inputs['Translation']); J(tr.outputs[0], o.inputs[0]); return g
def attr(o, vals, nm='water_dist'):
    a = o.data.attributes.get(nm) or o.data.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(vals, np.float32))
def water_attr():
    D = os.path.join(L.PUB, 'data'); wd = np.fromfile(os.path.join(D, 'waterdist.bin'), '<f4').reshape(513, 513); S = json.load(open(os.path.join(D, 'layout.json')))['size']
    for n in ('Terrain', 'Water_lotus'):
        o = bpy.data.objects[n]; k = len(o.data.vertices); c = np.empty(k * 3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); i = np.clip(((c[:, 0] / S + .5) * 512).round().astype(int), 0, 512); j = np.clip(((-c[:, 1] / S + .5) * 512).round().astype(int), 0, 512); attr(o, -wd[j, i] if n != 'Terrain' else wd[j, i]); K = np.array(json.load(open(os.path.join(D, 'camera.json')))); W = K[K[:, 0] > 54]; pts = np.concatenate([K[:, [1, 3]]] + [W[:, [1, 3]] + (np.array([13., -58.]) - W[:, [1, 3]]) * u for u in np.linspace(0, 1, 14)]); q = np.stack([c[:, 0], -c[:, 1]], 1); m_ = np.full(k, 99., np.float32)
        for a in range(0, len(pts), 40): m_ = np.minimum(m_, np.sqrt(((q[:, None] - pts[None, a:a + 40]) ** 2).sum(-1)).min(1))
        attr(o, m_, 'path_dist')
def source(name, parts):
    """Hidden library collection of single-object, origin-centred copies used as instances."""
    root = L.coll('Scatter Library'); c = bpy.data.collections.get(name)
    if c:
        for o in list(c.objects): bpy.data.objects.remove(o)
    else: c = bpy.data.collections.new(name); root.children.link(c)
    for p in parts:
        os_ = []
        for q in p:
            s = bpy.data.objects.get(q)
            if s: k = s.copy(); k.data = s.data.copy(); k.location = (0, 0, 0); c.objects.link(k); os_.append(k)
        if len(os_) > 1:
            with bpy.context.temp_override(active_object=os_[0], object=os_[0], selected_objects=os_, selected_editable_objects=os_): bpy.ops.object.join()
        if os_: os_[0].name = 'src_' + p[0]
    return c
def layer(name, surf, src, **kw):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old)
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); L.coll('Ecosystem (Geometry Nodes)').objects.link(o); md = o.modifiers.new('Scatter', 'NODES'); md.node_group = bpy.data.node_groups[GN]; ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    kw.update(Surface=bpy.data.objects[surf], Plants=src)
    for k, v in kw.items():
        key = ids[k.replace('_', ' ')]
        try: md[key] = v
        except Exception: getattr(md.properties.inputs, key).value = v
    o.update_tag(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n = sum(1 for i in dg.object_instances if i.is_instance and i.parent and i.parent.original == o); print(f'{name}: {n} instances'); return n
