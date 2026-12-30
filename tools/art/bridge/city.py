"""The view from the bridge: a city of towers deep in haze, seen all round the way ahead (52 degrees to each side, from 12 up to 50 down).
  blender -b --factory-startup -P city.py -- <out.png> [samples]
How much haze lies before a wall is kept as transparency; ground.py puts sky and haze behind it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
a = args(); s = reset(int(a[1]) if len(a) > 1 else 64); r = np.random.default_rng(12); world('#c8dcff', .55); sun((-.72, -.62, -.40), 2.6, 3)
V_, F_, UVS, COL, MI = [], [], [], [], []
def quad(p, uv, c, m): n = len(V_); V_.extend(p); F_.append((n, n+1, n+2, n+3)); UVS.extend(uv); COL.append(c); MI.append(m)
def block(x, z, w, d, y0, y1, c, m=0, roof=True):
    """a box from y0 to y1; the walls carry windows in true size, the roof is plain"""
    X = ((x-w/2, z+d/2), (x+w/2, z+d/2), (x+w/2, z-d/2), (x-w/2, z-d/2)); o = r.random()*50
    for i in range(4):
        p, q = X[i], X[(i+1) % 4]; l = math.hypot(q[0]-p[0], q[1]-p[1]); quad([(p[0], -p[1], y0), (q[0], -q[1], y0), (q[0], -q[1], y1), (p[0], -p[1], y1)], [(o, y0), (o+l, y0), (o+l, y1), (o, y1)], c, m)
    if roof: quad([(X[i][0], -X[i][1], y1) for i in range(4)], [(0, 0)]*4, tuple(v*1.12 for v in c), 2)
def tower(x, z, w, top):
    d = w*r.uniform(.75, 1.25); t = r.random(); g = r.uniform(.42, .72); c = (g*r.uniform(.84, .98), g*r.uniform(.92, 1.0), g*r.uniform(1.0, 1.10)); m = int(r.random() < .38); bottom = -190
    if t < .34:                      # steps back twice toward the top, sometimes with a spire
        h = top-bottom; block(x, z, w, d, bottom, top-h*.16, c, m); block(x, z, w*.80, d*.80, top-h*.16, top-h*.05, c, m); block(x, z, w*.55, d*.55, top-h*.05, top, c, m); block(x, z, w*1.03, d*1.03, top-h*.16-1.4, top-h*.16, c, 2)
        if r.random() < .5: block(x, z, w*.10, d*.10, top, top+w*.9, c, 2, False); block(x, z, w*.24, d*.24, top, top+w*.22, c, 2)
    elif t < .72:                    # a slab with a parapet and plant rooms on the roof
        block(x, z, w, d, bottom, top, c, m); e = 1.1
        for sx, sz, ww, dd in ((0, d/2-e/2, w, e), (0, -d/2+e/2, w, e), (w/2-e/2, 0, e, d), (-w/2+e/2, 0, e, d)): block(x+sx, z+sz, ww, dd, top, top+1.5, c, 2)
        for _ in range(int(r.integers(2, 6))): block(x+r.uniform(-.3, .3)*w, z+r.uniform(-.3, .3)*d, w*r.uniform(.08, .28), d*r.uniform(.08, .28), top, top+r.uniform(1.5, 5), tuple(v*r.uniform(.8, 1.1) for v in c), 2)
    else:                            # two boxes that lean on each other
        block(x, z, w*.62, d, bottom, top, c, m); block(x+w*.42, z+d*.1, w*.5, d*.8, bottom, top-r.uniform(6, 26), tuple(v*.94 for v in c), m)
        for _ in range(3): block(x+r.uniform(-.2, .2)*w, z+r.uniform(-.3, .3)*d, w*.14, d*.18, top, top+r.uniform(1, 4), c, 2)
for i in range(-15, 16):
    for k in range(0, 34):
        x = i*46+r.uniform(-9, 9); z = 30-k*46+r.uniform(-9, 9); w = r.uniform(20, 34)
        if abs(x) < 20+w/2 or r.random() < .10: continue
        far = min(1, max(0, (-z-120)/420)); tall = r.random()**2.2; tower(x, z, w, -122+34*r.random()+tall*(26+56*min(1, max(0, (-z-60)/160)))+far*(24+tall*104)*(r.random() < .74))
for i in range(-26, 27):            # low roofs between them
    for k in range(0, 40):
        x = i*27+r.uniform(-6, 6); z = 40-k*27+r.uniform(-6, 6)
        if abs(x) < 24: continue
        g = r.uniform(.4, .62); block(x, z, r.uniform(14, 22), r.uniform(14, 22), -190, -158+r.uniform(0, 26), (g*.92, g*.96, g*1.04), int(r.random() < .3))
me = bpy.data.meshes.new('city'); me.from_pydata(V_, [], F_); uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', np.array(UVS, np.float32).ravel()); me.polygons.foreach_set('material_index', np.array(MI, np.int32)); at = me.attributes.new('col', 'FLOAT_COLOR', 'FACE'); at.data.foreach_set('color', np.c_[np.array(COL, np.float32), np.ones(len(COL), np.float32)].ravel()); me.update(); o = bpy.data.objects.new('city', me); s.collection.objects.link(o)
# windows: one storey is 3.6 high, one window 2.4 wide; the second kind has long bands of glass
def windows(kind):
    h, w = 128, 128; yy, xx = np.mgrid[:h, :w]; n = np.random.default_rng(kind).random((8, 8)); cell = n[yy//16, xx//16]; u, v = (xx % 16)/16, (yy % 16)/16
    win = ((u > .22)*(u < .80)*(v > .24)*(v < .80) if kind == 0 else (v > .30)*(v < .86)*(u > .05)).astype(float); return 1-win*(.52+.30*cell)
def walls(m, k):
    m = mat('wall%d' % k, '#ffffff', .75, 0, .25); c = node(m, 'ShaderNodeAttribute', attribute_name='col').outputs['Color']
    if k < 2:
        u = node(m, 'ShaderNodeUVMap', uv_map='uv'); g = node(m, 'ShaderNodeMapping'); g.inputs['Scale'].default_value = (1/19.2, 1/28.8, 1); link(m, u.outputs[0], g.inputs[0]); t = node(m, 'ShaderNodeTexImage'); t.image = image('win%d' % k, windows(k), False); link(m, g.outputs[0], t.inputs[0]); q = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); q.inputs[0].default_value = 1; link(m, c, q.inputs[6]); link(m, t.outputs[0], q.inputs[7]); c = q.outputs[2]
    link(m, c, bsdf(m).inputs['Base Color'])
    # haze: thicker with the distance and toward the ground
    cam = node(m, 'ShaderNodeCameraData'); pos = node(m, 'ShaderNodeNewGeometry'); sp = node(m, 'ShaderNodeSeparateXYZ'); link(m, pos.outputs['Position'], sp.inputs[0])
    def op(kind, x, y): n = node(m, 'ShaderNodeMath', operation=kind); [link(m, v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((x, y))]; return n.outputs[0]
    low = op('POWER', 2.718, op('MULTIPLY', op('ADD', sp.outputs[2], 40.), -.0132)); depth = op('MULTIPLY', op('MULTIPLY', cam.outputs['View Distance'], .00190), op('ADD', low, .10)); keep = op('POWER', 2.718, op('MULTIPLY', depth, -1.)); hold = node(m, 'ShaderNodeHoldout'); mix = node(m, 'ShaderNodeMixShader'); out = [n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0]; link(m, keep, mix.inputs[0]); link(m, hold.outputs[0], mix.inputs[1]); link(m, bsdf(m).outputs[0], mix.inputs[2]); link(m, mix.outputs[0], out.inputs[0]); return m
for k in range(3): me.materials.append(walls(None, k))
c = bpy.data.cameras.new('cam'); q = bpy.data.objects.new('cam', c); s.collection.objects.link(q); s.camera = q; q.location = (0, -30, 24); q.rotation_euler = (math.pi/2, 0, 0); c.type = 'PANO'; c.clip_end = 5000
P_ = c if hasattr(c, 'panorama_type') else c.cycles; P_.panorama_type = 'EQUIRECTANGULAR'; P_.longitude_min, P_.longitude_max, P_.latitude_min, P_.latitude_max = [math.radians(v) for v in (-52, 52, -50, 12)]
s.render.resolution_x, s.render.resolution_y = 2560, 1526; render(a[0], transparent=True)
