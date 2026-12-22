"""The white cannon on wheels and the spinning key of the cup-and-cannon game, shaded in flat steps like a cartoon.
   blender -b --factory-startup -P tools/art/cart/cannon.py -- <folder>
   writes gun.png (the barrel), wheel.png (one wheel, the page turns it) and key_00..23.png. One Blender unit is one unit of the field; sheet.py puts them together."""
import sys, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [H, os.path.join(H, 'cannon')]
from kit import *
OUT = args()[0]; PX = 6


def toon(name, light, stops, soft=False):
    """colour from how squarely a face looks into the light; stops: (0..1, colour), the steps stay hard unless soft"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; n = t.nodes; n.clear()
    g = n.new('ShaderNodeNewGeometry'); d = n.new('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; r = n.new('ShaderNodeMapRange'); c = n.new('ShaderNodeValToRGB'); e = n.new('ShaderNodeEmission'); o = n.new('ShaderNodeOutputMaterial')
    d.inputs[1].default_value = V(light).normalized(); r.inputs[1].default_value = -1; r.inputs[2].default_value = 1
    L = t.links.new; L(g.outputs['Normal'], d.inputs[0]); L(d.outputs['Value'], r.inputs[0]); L(r.outputs[0], c.inputs[0]); L(c.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0])
    k = c.color_ramp; k.interpolation = 'EASE' if soft else 'CONSTANT'
    while len(k.elements) > 1: k.elements.remove(k.elements[0])
    k.elements[0].position = stops[0][0]; k.elements[0].color = lin(stops[0][1])
    for p, q in stops[1:]: x = k.elements.new(p); x.color = lin(q)
    return m


def flat(c): return toon('flat', (0, 0, 1), [(0, c), (1, c)])


def cam(w, h, pitch, at=(0, 0, 0)):
    s = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w
    p = math.radians(pitch); o.location = V(at)+V((0, math.sin(p)*200, math.cos(p)*200)); o.rotation_euler = (math.pi/2-p, 0, 0); c.clip_end = 600; s.camera = o
    s.render.resolution_x = round(w*PX); s.render.resolution_y = round(h*PX); s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'


def shoot(name):
    s = bpy.context.scene; s.render.filepath = os.path.join(OUT, name); bpy.ops.render.render(write_still=True)


def fresh():
    s = reset(128); s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.cycles.max_bounces = 0; s.cycles.filter_width = 1.1; s.render.image_settings.file_format = 'PNG'


# ---------------------------------------------------------------- the barrel. Heights are taken from the ad: field y -> 560 - y
fresh(); Y = lambda y: (560-y)/math.cos(math.radians(11))
L = (-.235, .30, .925)
white = toon('white', L, [(0, '#62626a'), (.44, '#686870'), (.54, '#6e6e79'), (.62, '#737381'), (.69, '#787888'), (.75, '#7c7d90'), (.80, '#808197'), (.835, '#ffffff')])
gold = toon('gold', (-.16, .55, .82), [(0, '#4a2e10'), (.50, '#6d4617'), (.66, '#b9782a'), (.775, '#e9a646'), (.965, '#f4c367')])
lathe([(8.7, Y(491)), (9.2, Y(495)), (10, Y(500)), (11.6, Y(509.4))], white, seg=96, smooth=60)
lathe([(14.2, Y(509.5)), (15.2, Y(513)), (17, Y(518)), (19.6, Y(526))], white, seg=96, smooth=60)
lathe([(18.6, Y(526)), (18.9, Y(533)), (18.2, Y(539)), (16.2, Y(545)), (12.6, Y(549.6)), (7, Y(552)), (0, Y(552.6))], white, seg=96, smooth=70)
# the rings lie tight on the cones, so only their front shows: a crescent with turned-up tips and a dark line under it
for r, y, hh, top in ((8.4, 490.6, 1.5, 0), (13.3, 509.6, 1.42, 1), (20.6, 526.8, 2.35, 1)):
    if not top: lathe([(r+1.3*math.cos(a), Y(y)+hh*.8*math.sin(a)) for a in np.linspace(-math.pi, math.pi, 25)], gold, seg=96, smooth=180); lathe([(0, Y(y)+.5), (r, Y(y)+.5)], flat('#2c1a0c'), seg=64)
    for dy, dr, k, m in ((-hh*.55, -.35, .98, flat('#46300f')), (0, 0, 1, gold)):
        A = np.radians(np.linspace(-97, 97, 61)); w = np.sqrt(np.clip(1-(np.abs(A)/math.radians(98))**3.2, 0, 1)); tube([((r+dr+w_*.5)*math.sin(a), Y(y)+dy+(1-w_)*hh*.7, (r+dr+w_*.5)*math.cos(a)) for a, w_ in zip(A, w)], hh*k*(.12+.88*w), m, seg=28)
cam(56, 80, 11, (0, Y(524), 0)); shoot('gun.png')

# ---------------------------------------------------------------- a wheel, seen from the front: a thick rim, eight wedges with slits between them, a hub
fresh(); F = (0, .0, 1)
rim = toon('rim', (-.05, .10, 1), [(0, '#7a4514'), (.62, '#c67c2c'), (.80, '#eda24a'), (.985, '#f3ae58')]); sp = toon('spoke', F, [(0, '#8a4122'), (.6, '#b8643c'), (.86, '#da8a58'), (.99, '#e4996a')]); hub = toon('hub', F, [(0, '#8a4d16'), (.7, '#d98c34'), (.9, '#f4ab4b')])
torus(11.45, 1.75, rim, None, R('x', 90), seg=96, k=20)
torus(9.75, .32, flat('#7d3d18'), None, R('x', 90)@T(0, .9, 0), seg=96, k=8)
lathe([(0, 0), (10.2, 0)], flat('#5f2511'), None, T(0, 0, -2.4)@R('x', 90), seg=64)
for i in range(8):
    a0, a1 = -19, 19; p = []
    for r_, da in ((2.4, 13), (6, 18.2), (10.2, 19.9)): p.append((r_, da))
    v = []; f = []
    for z, k in ((-1, 1.), (.55, 1.), (1.15, .86)):
        for r_, da in p: v += [(r_*math.sin(math.radians(-da*k)), r_*math.cos(math.radians(da*k)), z), (r_*math.sin(math.radians(da*k)), r_*math.cos(math.radians(da*k)), z)]
    for z in range(2):
        b = z*6
        for s in ((0, 2), (2, 4)): f += [(b+s[0], b+s[1], b+s[1]+6, b+s[0]+6), (b+s[0]+1, b+s[0]+7, b+s[1]+7, b+s[1]+1)]
        f += [(b, b+6, b+7, b+1), (b+4, b+5, b+11, b+10)]
    f += [(12, 13, 15, 14), (14, 15, 17, 16)]
    mesh(v, f, sp, None, R('z', i*45+8)@T(0, 0, (i % 2)*-.25))
    # a lighter chip on some of the planks
    if i % 3 != 1: mesh([(-.9, 6.2, 1.3), (1.2, 7.1, 1.3), (.9, 9, 1.3), (-1.4, 8.6, 1.3)], [(0, 1, 2, 3)], flat('#efb27c'), None, R('z', i*45+8+(i % 2)*5))
lathe([(0, 2.6), (1.9, 2.5), (2.6, 1.7), (2.8, 0)], hub, None, R('x', 90), seg=48, smooth=60); lathe([(2.8, .9), (3.5, .7)], flat('#7d3d18'), None, R('x', 90), seg=48)
cam(28, 28, 0); shoot('wheel.png')

# ---------------------------------------------------------------- the key turns about its upright axis
fresh()
yel = toon('key', (-.38, .62, .68), [(0, '#6f5507'), (.30, '#a98412'), (.52, '#d3ad20'), (.70, '#edcf33'), (.86, '#f7e04a'), (.955, '#fdf08a'), (1, '#fffbd0')], True)
parts = [torus(10.6, 4.5, None, None, T(-17.4, 3.6, 0)@R('x', 90), 64, 24), tube([(-7.5, 3.6, 0), (4, 3.6, 0), (27.6, 3.6, 0)], 4.5, None, seg=24), ball(4.5, None, None, T(27.6, 3.6, 0))]
for x in (8.2, 22.4): parts += [tube([(x, 3.6, 0), (x, -4, 0), (x, -10.4, 0)], [4.6, 4.7, 4.7], None, seg=24), ball(4.7, None, None, T(x, -10.4, 0))]
bpy.ops.object.select_all(action='DESELECT')
for o in parts: o.select_set(True)
bpy.context.view_layer.objects.active = parts[0]
for o in parts:
    bpy.context.view_layer.objects.active = o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join(); k = bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
m = k.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .45; m = k.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = 9
for m in list(k.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
k.data.materials.clear(); k.data.materials.append(yel); bpy.ops.object.shade_smooth()
cam(72, 46, 6)
for i in range(24):
    k.rotation_mode = 'XYZ'; k.rotation_euler = (0, 0, math.radians(i*15)); shoot('key_%02d.png' % i)
