"""The ground of the cannon game's maps, lit in Cycles and seen by the game's own camera:
  blender -b --factory-startup -P land.py -- <map>[-far] <cut> <out.png> [points per unit of slope] [samples]
-far is only what lies behind and below the road (water, rocks, the chasm): the game shows it where the view has slid past the edge of the road.
The game lays the picture back over a few plain boxes with the same outlines (site/shooter.html, land()), so soldiers can walk behind walls and the view can pan a little.
A cut is a window [x0, x1, y0, y1] in slopes (sideways or up divided by distance) as the camera at EYE sees it while looking at AT. The game's numbers must match CAM below."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
P44 = math.radians(44.8)
CAM = dict(sand=dict(eye=(0, 56.9*math.sin(P44), -9.1+56.9*math.cos(P44)), at=(0, 0, -9.1), tall=(-.172, .172, -.345, .235), wide=(-.50, .50, -.225, .225)))
def view(c, cut, px):
    s = bpy.context.scene; x0, x1, y0, y1 = c[cut]; d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); s.collection.objects.link(o); w = x1-x0
    d.sensor_fit = 'HORIZONTAL'; d.angle = 2*math.atan(w/2); d.shift_x = (x0+x1)/2/w; d.shift_y = (y0+y1)/2/w; d.clip_end = 900; look(o, c['at'], c['eye']); s.camera = o; s.render.resolution_x = round(w*px); s.render.resolution_y = round((y1-y0)*px); s.render.resolution_percentage = 100
def daylight(): world('#dfe8ff', .72, .5); sun((.62, -1, -.28), 3.1, 5, '#fff1dc')
# ---- surfaces
def noise(m, scale, detail=3, rough=.5, coord=None):
    n = node(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; g = node(m, 'ShaderNodeNewGeometry'); link(m, g.outputs['Position'], n.inputs['Vector']); return n.outputs[0]
def ramp(m, v, stops):
    r = node(m, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = lin(c)
    link(m, v, r.inputs[0]); return r.outputs[0]
def mixc(m, a, b, k, mode='MIX'):
    n = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type=mode); q = [i for i in n.inputs if i.enabled]
    if hasattr(k, 'is_output') or not isinstance(k, (int, float)): link(m, k, q[0])
    else: q[0].default_value = k
    for s, v in ((q[1], a), (q[2], b)):
        if isinstance(v, str): s.default_value = lin(v)
        else: link(m, v, s)
    return [o for o in n.outputs if o.enabled][0]
def bumpy(m, *hs):
    """hs: (height output, how deep in units)"""
    last = None
    for h, d in hs:
        b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = d; link(m, h, b.inputs['Height'])
        if last: link(m, last, b.inputs['Normal'])
        last = b.outputs[0]
    link(m, last, bsdf(m).inputs['Normal'])
def sandy(name='sand', a='#b09a7f', b='#bba489', spot='#a99175'):
    m = mat(name, a, .95, 0, .2); c = ramp(m, noise(m, .42, 4, .55), [(.34, a), (.66, b)]); c = mixc(m, c, spot, ramp(m, noise(m, 3.1, 3, .6), [(.60, '#000000'), (.80, '#4a4a4a')])); link(m, c, bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, 1.4, 4, .5), .05), (noise(m, 26, 2, .5), .004)); return m
def stony(name, c, d, l, k=1., side=.42):
    """slate: c its colour, d and l what it varies between; its upright faces are darker by side, the way the ad paints its walls"""
    m = mat(name, c, .82, 0, .3); q = ramp(m, noise(m, 2.3*k, 5, .62), [(.30, d), (.5, c), (.74, l)])
    if side < 1: g = node(m, 'ShaderNodeNewGeometry'); z = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Normal'], z.inputs[0]); q = mixc(m, q, ramp(m, z.outputs[2], [(.25, '#%02x%02x%02x' % ((round(255*side**(1/2.2)),)*3)), (.8, '#ffffff')]), 1., 'MULTIPLY')
    link(m, q, bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, 5*k, 5, .6), .02), (noise(m, 38*k, 2, .5), .003)); return m
def fogged(m, c, y0, y1):
    """sinks into the colour c between the heights y0 (still clear) and y1 (gone)"""
    t = m.node_tree; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); r = node(m, 'ShaderNodeMapRange'); r.inputs[1].default_value = y0; r.inputs[2].default_value = y1; link(m, s.outputs[2], r.inputs[0])
    e = node(m, 'ShaderNodeEmission'); e.inputs[0].default_value = lin(c); x = node(m, 'ShaderNodeMixShader'); link(m, r.outputs[0], x.inputs[0]); link(m, bsdf(m).outputs[0], x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], out.inputs[0]); return m
def glowing(name, stops, scale):
    m = bpy.data.materials.new(name); m.use_nodes = True; e = node(m, 'ShaderNodeEmission'); link(m, ramp(m, noise(m, scale, 2, .5), stops), e.inputs[0]); link(m, e.outputs[0], [n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); return m
# ---- shapes
def ground(x0, x1, z0, z1, m, y=0., n=1): return mesh([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], [(0, 1, 2, 3)], m)
def patch(p, m, y):
    """a flat piece of ground from its outline (x, z)"""
    from mathutils.geometry import tessellate_polygon
    return mesh([(x, y, z) for x, z in p], tessellate_polygon([[Vector((x, z, 0)) for x, z in p]]), m)
def ragged(a, b, w, r, amp=.07, step=.10):
    """the line from a to b, frayed sideways: points every step, w = which side the fringe leans to"""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); t = (b-a)/l; n = np.array([-t[1], t[0]])*w; k = max(2, int(l/step)); s = noise2(1, k+1, max(1, int(l/1.3)), int(r.integers(1 << 30)))[0]
    return [tuple(a+t*l*i/k+n*(amp*(r.random()*1.3-.3)+.16*(s[i]-.5))) for i in range(k+1)]
def tufts(pts, m, r, lo=.07, hi=.17, n=6):
    """little tufts of grass, all in one mesh"""
    v = []; f = []
    for x, z in pts:
        for _ in range(n):
            a = r.random()*2*math.pi; d = r.random()*.06; h = lo+(hi-lo)*r.random(); w = .012+.012*r.random(); lx, lz = math.cos(a)*h*.55, math.sin(a)*h*.55; bx, bz = x+math.cos(a)*d, z+math.sin(a)*d; px, pz = -math.sin(a)*w, math.cos(a)*w; k = len(v)
            v += [(bx-px, 0, bz-pz), (bx+px, 0, bz+pz), (bx+lx*.5+px*.8, h*.62, bz+lz*.5+pz*.8), (bx+lx*.5-px*.8, h*.62, bz+lz*.5-pz*.8), (bx+lx, h, bz+lz)]; f += [(k, k+1, k+2, k+3), (k+3, k+2, k+4)]
    return mesh(v, f, m)
def stones(a, b, h, t, ms, r, L=1.05, y=0., bev=.045, cap=0.):
    """a wall of single blocks from a to b (x, z on its middle line), h high and t thick"""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); d = (b-a)/l; yaw = math.degrees(math.atan2(-d[1], d[0])); k = max(1, round(l/L)); w = l/k; cuts = [0]+[w*(i+(r.random()-.5)*.22) for i in range(1, k)]+[l]
    for i in range(k):
        c = (cuts[i]+cuts[i+1])/2; g = cuts[i+1]-cuts[i]-.022; p = a+d*c; H = h+(r.random()-.5)*.045; box(g, H+.3, t*(1+(r.random()-.5)*.05), ms[int(r.integers(len(ms)))], None, T(p[0], y+(H-.3)/2, p[1])@R('y', yaw+(r.random()-.5)*1.4)@R('x', (r.random()-.5)*1.6), bev, 3)
def shard(at, size, tilt, m, r, n=16):
    """a big faceted rock"""
    q = rng(int(r.integers(1 << 30))).normal(size=(n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; b = bmesh.new()
    for p in q: b.verts.new(V(p))
    bmesh.ops.convex_hull(b, input=b.verts); me = bpy.data.meshes.new('shard'); b.to_mesh(me); b.free(); o = bpy.data.objects.new('shard', me); bpy.context.scene.collection.objects.link(o); me.materials.append(m); place(o, T(*at)@R('y', tilt[1])@R('z', tilt[2])@R('x', tilt[0])@S(*size)); return o
# ---- the maps
def sand(far=False):
    """a sand road between grass and slate walls, standing in deep dark water. Lengths as in MODES.cannon"""
    r = rng(7); Z1, Z2, Z99, FAR, BOT = -4.6, -9.4, -19.6, -64, 26; SW, CW, WALL, CWALL, PW, IN = 5.72, 2.6, 6.34, 3.12, 2.68, .25; WATER = '#22323f'
    if not far: sand_road(r, Z1, Z2, Z99, FAR, BOT, SW, CW, WALL, CWALL, PW, IN, WATER)
    RK = fogged(stony('rock', '#4c5a66', '#424f5a', '#586672', .4, 1), WATER, -1.4, -6.0); r = rng(11)
    for at, size, tilt in (((4.6, -3.6, Z99-7.5), (1.2, 2.6, 4.6), (12, 14, -20)), ((6.4, -5.2, Z99-3.5), (1.4, 3.0, 3.6), (-8, -18, -26)), ((4.6, -4.4, Z99-20), (1.2, 2.8, 5.0), (6, 8, -18)), ((8.4, -6.0, Z99+5), (1.3, 3.0, 3.4), (0, 24, -30)), ((-4.6, -4.8, Z99-13), (1.0, 2.8, 2.0), (12, -30, 24)), ((-8.0, -5.6, Z99+2), (1.1, 2.6, 1.6), (0, 20, 30)), ((8.6, -6.2, Z99-30), (2.0, 3.2, 6), (4, 14, -24)), ((-11, -6.6, 4), (1.6, 2.6, 3), (0, 20, 24)), ((11, -6.6, -6), (1.6, 2.6, 4), (0, -12, -24))): shard(at, size, tilt, RK, r, 14)
    ground(-130, 130, -170, 60, glowing('water', [(.30, '#1b2a37'), (.52, WATER), (.75, '#293c4b')], .045), -10.5)
def sand_road(r, Z1, Z2, Z99, FAR, BOT, SW, CW, WALL, CWALL, PW, IN, WATER):
    ms = [stony('slate%d' % i, *q) for i, q in enumerate((('#717787', '#5f6573', '#818795'), ('#787e8e', '#666c7b', '#888e9c'), ('#6b7181', '#5a606e', '#7b818f')))]; under = fogged(stony('under', '#4a505c', '#3c424e', '#575d69', .7, 1), WATER, -.9, -5.5)
    SAND = sandy(); GR = mat('grass', '#5f7a34', .85, 0, .2, sheen=.2); link(GR, ramp(GR, noise(GR, 5, 4, .6), [(.3, '#42562a'), (.5, '#536a31'), (.72, '#6a7d3c')]), bsdf(GR).inputs['Base Color']); bumpy(GR, (noise(GR, 22, 3, .6), .03)); BL = mat('blades', '#657d3a', .7, 0, .3)
    ground(-WALL, WALL, Z99, Z2, GR, -.004); ground(-WALL+IN, WALL-IN, Z2, BOT, GR, -.004); ground(-CWALL, CWALL, FAR, Z99+.02, GR, -.004)
    # the sand, frayed where the grass begins
    t = .25; S2 = SW-IN; L = ragged((-S2, BOT), (-S2, Z2+.52), 1, r); R_ = ragged((S2, Z2+.52), (S2, BOT), 1, r); patch(L+ragged((-S2+.05, Z2+.60), (-PW-.28, Z2+.60), 1, r)+[(-PW, Z2+.3), (-PW, Z2-.1), (PW, Z2-.1), (PW, Z2+.3)]+ragged((PW+.28, Z2+.60), (S2-.05, Z2+.60), 1, r)+R_, SAND, 0)
    l2 = ragged((-SW, Z2-.62), (-SW, Z99+.1), 1, r); r2 = ragged((SW, Z99+.1), (SW, Z2-.62), 1, r); b2 = ragged((SW-.05, Z2-.70), (PW+.2, Z2-.64), 1, r)+[(PW-.1, Z2-.05), (-PW+.1, Z2-.05)]+ragged((-PW-.2, Z2-.64), (-SW+.05, Z2-.70), 1, r); patch(l2+r2+b2, SAND, .001)
    l3 = ragged((-CW, Z99+.2), (-CW, FAR), 1, r); r3 = ragged((CW, FAR), (CW, Z99+.2), 1, r); patch(l3+r3, SAND, .002)
    e = [p for q in (L, R_, l2, r2, b2, l3[:160], r3[-160:]) for p in q]; tufts([(x+(r.random()-.5)*.08, z+(r.random()-.5)*.1) for x, z in e if r.random() < .8 and abs(x) > PW-.3], BL, r)
    tufts([(s*(SW+.05+r.random()*.32), z) for s in (-1, 1) for z in np.arange(Z99, BOT, .05) if r.random() < .3], BL, r, .04, .10, 5)
    peb = [mat('peb%d' % i, c, .9) for i, c in enumerate(('#8d7a66', '#75685c', '#a3907a'))]
    for _ in range(34):
        x, z = (r.random()*2-1)*(SW-.4), r.random()*(BOT-6-Z99)+Z99
        if abs(z-Z2) < 1.0: continue
        for k in range(int(r.integers(1, 3))): q = .035+.05*r.random(); shard((x+k*.12, q*.35, z+k*.05), (q*1.3, q*.8, q), (r.random()*40, r.random()*360, 0), peb[int(r.integers(3))], r, 12)
    H = .46; w = .50
    for s in (-1, 1): stones((s*WALL, Z2+.27), (s*WALL, Z99-.1), H, w, ms, r, .72); stones((s*(WALL-IN), BOT), (s*(WALL-IN), Z2+.28), H, w, ms, r, .72); stones((s*CWALL, Z99+.1), (s*CWALL, FAR), H, w, ms, r, .72); stones((s*PW, Z1-.02), (s*PW, Z2+.27), H, .36, ms, r, .72); stones((s*(WALL-.26), Z2), (s*(PW-.18), Z2), H, .54, ms, r, .72)
    # what the road stands on, and the rocks around it, sinking into the dark
    for x0, x1, z0, z1 in ((-WALL-.24, WALL+.24, Z99-.1, BOT), (-CWALL-.24, CWALL+.24, FAR, Z99)): box(x1-x0, 7, z1-z0, under, None, T((x0+x1)/2, -3.62, (z0+z1)/2))
MAPS = dict(sand=sand)
if __name__ == '__main__':
    name, cut, out, *r = args(); name, _, far = name.partition('-'); px = float(r[0]) if r else 1000; s = reset(int(r[1]) if len(r) > 1 else 40); daylight(); MAPS[name](*([far] if far else [])); view(CAM[name], cut, px); render(out)
