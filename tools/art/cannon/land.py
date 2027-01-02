"""The ground of the cannon game's maps, lit in Cycles and seen by the game's own camera:
  blender -b --factory-startup -P land.py -- <map>[-far] <cut> <out.png> [points per unit of slope] [samples]
-far is only what lies behind and below the road (water, rocks, the chasm): the game shows it where the view has slid past the edge of the road.
The game lays the picture back over a few plain boxes with the same outlines (site/shooter.html, land()), so soldiers can walk behind walls and the view can pan a little.
A cut is a window [x0, x1, y0, y1] in slopes (sideways or up divided by distance) as the camera at EYE sees it while looking at AT. The game's numbers must match CAM below."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
P44 = math.radians(44.8)
CAM = dict(sand=dict(eye=(0, 56.9*math.sin(P44), -9.1+56.9*math.cos(P44)), at=(0, 0, -9.1), tall=(-.172, .172, -.345, .235), wide=(-.50, .50, -.225, .225)),
           cliff=dict(eye=(.08, 20.29, 16.69), at=(.08, 0, -6.72), tall=(-.315, .315, -.70, .55), wide=(-.86, .86, -.52, .45)),
           snow=dict(eye=(0, 17.54, 9.71), at=(0, 0, -3.99), tall=(-.48, .48, -.84, .92), wide=(-1.15, 1.15, -.58, .80)),
           siege=dict(eye=(0, 18.8, 6.66), at=(0, 0, -3.34), tall=(-.39, .39, -.83, .60), wide=(-.95, .95, -.60, .48)),
           fork=dict(eye=(0, 9.54, 8.17), at=(0, 0, -6.41), tall=(-.56, .56, -.66, .46), wide=(-1.26, 1.26, -.46, .46)),
           keg=dict(eye=(0, 7.576, 19.07), at=(0, 0, -6.79), tall=(-.36, .36, -.48, .34), wide=(-.62, .62, -.35, .30)),
           watch=dict(eye=(0, 15.03, 33.42), at=(0, 0, -7.87), tall=(-.20, .20, -.42, .30), wide=(-.19, .19, -.25, .24)),
           burg=dict(eye=(0, 22.75, 19.98), at=(0, 0, -5.464), tall=(-.19, .19, -.315, .315), wide=(-.56, .56, -.246, .305)),
           hedge=dict(eye=(0, 16.53, 20.65), at=(0, 0, -3.77), tall=(-.19, .19, -.315, .315), wide=(-.56, .56, -.246, .285)),
           ring=dict(eye=(0, 16.5, 20.41), at=(0, 0, -4.053), tall=(-.22, .22, -.37, .37), wide=(-.56, .56, -.246, .285)))
def view(c, cut, px):
    s = bpy.context.scene; x0, x1, y0, y1 = c[cut]; d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); s.collection.objects.link(o); w = x1-x0
    d.sensor_fit = 'HORIZONTAL'; d.angle = 2*math.atan(w/2); d.shift_x = (x0+x1)/2/w; d.shift_y = (y0+y1)/2/w; d.clip_end = 900; look(o, c['at'], c['eye']); s.camera = o; s.render.resolution_x = round(w*px); s.render.resolution_y = round((y1-y0)*px); s.render.resolution_percentage = 100
def daylight(): world('#dfe8ff', .72, .5); sun((.62, -1, -.28), 3.1, 5, '#fff1dc')
def winter(): world('#ced1e4', 1., .4); sun((.62, -1, -.62), 1.5, 4, '#fffce1')
def gorge(): world('#e8e6f0', .62, .4); sun((.43, -1, -.13), 1.55, 3.5, '#fffaf2')
def desert(): world('#bcd4ff', .62, .4); sun((.70, -1, -.72), 3.07, 1.8, '#ffeec3')
def dusk(): world('#b4c0fa', .42, .5); sun((-.37, -1, -1.12), 2.98, 1.0, '#fff6dc')
def frost(): world('#b9cce6', 1., .4); sun((.62, -1, -.25), 1.95, 2.2, '#ffe5bb')
def vault(): world('#d2d2f0', .36, .35); sun((-.42, -1, -.75), 3.35, 2.4, '#fff3e6')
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
def edged(m, c, size=.09, k=1.):
    """worn, lighter edges: where a rounded normal and the true one disagree"""
    q = bsdf(m).inputs['Base Color']; was = q.links[0].from_socket; g = node(m, 'ShaderNodeNewGeometry'); b = node(m, 'ShaderNodeBevel'); b.samples = 4; b.inputs[0].default_value = size; d = node(m, 'ShaderNodeVectorMath', operation='DOT_PRODUCT'); link(m, g.outputs['Normal'], d.inputs[0]); link(m, b.outputs[0], d.inputs[1])
    e = node(m, 'ShaderNodeMapRange'); e.inputs[1].default_value = .995; e.inputs[2].default_value = .80; e.inputs[4].default_value = k; link(m, d.outputs['Value'], e.inputs[0]); link(m, mixc(m, was, c, e.outputs[0]), q); return m
def fogged(m, c, y0, y1):
    """sinks into the colour c between the heights y0 (still clear) and y1 (gone)"""
    t = m.node_tree; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); r = node(m, 'ShaderNodeMapRange'); r.inputs[1].default_value = y0; r.inputs[2].default_value = y1; link(m, s.outputs[2], r.inputs[0])
    e = node(m, 'ShaderNodeEmission'); e.inputs[0].default_value = lin(c); x = node(m, 'ShaderNodeMixShader'); link(m, r.outputs[0], x.inputs[0]); link(m, bsdf(m).outputs[0], x.inputs[1]); link(m, e.outputs[0], x.inputs[2]); link(m, x.outputs[0], out.inputs[0]); return m
def glowing(name, stops, scale):
    m = bpy.data.materials.new(name); m.use_nodes = True; e = node(m, 'ShaderNodeEmission'); link(m, ramp(m, noise(m, scale, 2, .5), stops), e.inputs[0]); link(m, e.outputs[0], [n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); return m
def capped(m, side):
    """another colour on its upright faces"""
    q = bsdf(m).inputs['Base Color']; was = q.links[0].from_socket; g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Normal'], s.inputs[0]); e = node(m, 'ShaderNodeMapRange'); e.inputs[1].default_value = .25; e.inputs[2].default_value = .8; link(m, s.outputs[2], e.inputs[0]); link(m, mixc(m, side, was, e.outputs[0]), q); return m
def along(m, axis, stops):
    """a colour by where the point lies on one axis of the game: stops = (x, y or z, colour)"""
    g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); a, b = stops[0][0], stops[-1][0]; e = node(m, 'ShaderNodeMapRange'); k = -1 if axis == 'z' else 1; e.inputs[1].default_value = a*k; e.inputs[2].default_value = b*k
    link(m, s.outputs['xzy'.index(axis)], e.inputs[0]); return ramp(m, e.outputs[0], [((p-a)/(b-a), c) for p, c in stops])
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
def walk(pts):
    """a line of points (x, z) as a function of the way along it, and its length"""
    p = np.asarray(pts, float); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    def at(d): return np.array([np.interp(d, l, p[:, j]) for j in (0, 1)])
    return at, l[-1]
def row(pts, h, t, ms, r, L=.62, y=0., bev=.045):
    """a low wall of single blocks along a bent line"""
    at, l = walk(pts); k = max(1, round(l/L)); cuts = [0]+[l/k*(i+(r.random()-.5)*.22) for i in range(1, k)]+[l]
    for a, b in zip(cuts, cuts[1:]): stones(at(a), at(b), h, t, ms, r, 9, y, bev)
def fray(pts, w, r, amp=.07, step=.10):
    """a bent line with a frayed edge; w = which side the fringe leans to"""
    at, l = walk(pts); k = max(2, int(l/step)); s = noise2(1, k+1, max(1, int(l/1.3)), int(r.integers(1 << 30)))[0]; o = []
    for i in range(k+1): d = l*i/k; p = at(d); t = at(min(l, d+.05))-at(max(0, d-.05)); t /= np.linalg.norm(t); o.append(tuple(p+np.array([-t[1], t[0]])*w*(amp*(r.random()*1.3-.3)+.16*(s[i]-.5))))
    return o
def slabs(pts, side, ms, r, D=16., w=(1.5, 3.2), h=(2.0, 4.6), thick=1.2, out=.17, lean=.05, base=.10, y=-.02, bev=.06, corner=.35):
    """a cliff along a line: upright columns of big blocks, no two equally deep. side: 1 = the open air lies to the left of the way the line runs, seen from above with z down the page"""
    runs = [[pts[0]]]
    for i in range(1, len(pts)):
        runs[-1].append(pts[i])
        if i < len(pts)-1:
            a, b, c = (np.array(pts[j], float) for j in (i-1, i, i+1)); u, v = b-a, c-b
            if abs(math.atan2(u[0]*v[1]-u[1]*v[0], float(u@v))) > corner: runs.append([pts[i]])
    for q in runs:
        at, l = walk(q); d = 0.
        while d < l-.01:
            e = min(l-d, w[0]+(w[1]-w[0])*r.random()); e = l-d if l-d-e < w[0]*.6 else e; a, b = at(d), at(d+e); t = (b-a)/np.linalg.norm(b-a); n = np.array([t[1], -t[0]])*side; yaw = math.degrees(math.atan2(-t[1], t[0])); m = (a+b)/2; top = 0.; o = base+r.random()*out; W = np.linalg.norm(b-a)
            while top < D:
                k = h[0]+(h[1]-h[0])*r.random()*(1+.4*(top > 0)); g = max(base, o+(r.random()-.3)*out*.8*(top > 0)); c = m+n*(g-thick/2+lean*top); f = .5+(r.random()-.5)*.24; split = r.random() < .3 and W > 1.9
                for x, z in (((-W/2+W*f/2, W*f), (W*f/2, W*(1-f))) if split else ((0, W),)): p = c+t*x+n*((r.random()-.5)*.08 if split else 0); box(z-.035, k-.035, thick, ms[int(r.integers(len(ms)))], None, T(p[0], y-top-k/2, p[1])@R('y', yaw+(r.random()-.5)*2.2)@R('x', (r.random()-.5)*2.0), bev, 2)
                top += k
            d += e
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
# the winding path of the second map: its middle line (x, z from the gate) and how wide it is on the way. The same numbers stand in site/shooter.html
WAY = [(0, 0), (.06, -1.4), (.03, -2.75), (-.45, -3.8), (-1.03, -4.62), (-1.84, -5.58), (-2.84, -6.64), (-3.59, -7.47), (-4.12, -8.3), (-4.45, -9.2), (-4.47, -9.95), (-4.26, -10.72), (-3.85, -11.35), (-3.2, -11.98), (-2.45, -12.5), (-1.6, -13.05)]
def smooth(a, b, v): v = min(1, max(0, (v-a)/(b-a))); return v*v*(3-2*v)
def way(zg=-4.5, n=3000):
    P = np.array([(x, z+zg) for x, z in WAY]); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); t = np.linspace(0, len(P)-1, n+1); i = np.minimum(t.astype(int), len(P)-2); k = (t-i)[:, None]; a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]; m0, m1 = .5*(c-a), .5*(d-b)
    p = b+m0*k+(3*(c-b)-2*m0-m1)*k**2+(2*(b-c)+m0+m1)*k**3; f, L = walk(p)
    def at(s, w=0.): u = min(1, max(0, s)); g = f(min(L, u*L+.01))-f(max(0, u*L-.01)); g /= np.linalg.norm(g); q = f(u*L)+g*(s-u)*L; return q[0]+g[1]*w, q[1]-g[0]*w
    return at, L
def half(s): return 1.73-.33*smooth(.12, .4, s)+.1*smooth(.4, .62, s)-.34*smooth(.66, 1, s)
def prism(p, m, y, D):
    """an outline pulled down into a solid block"""
    n = len(p); patch(p, m, y); return mesh([(x, y, z) for x, z in p]+[(x, y-D, z) for x, z in p], [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], m)
def cliff(far=False):
    """a sand terrace, a path winding up from it and the plateau behind, all on slate cliffs over a dark chasm. Lengths as in the second map of site/shooter.html"""
    DEEP = '#293a48'; r = rng(5); at, L = way(); SX0, SX1, PZ, PB, GR, CW = -4.2, 5.0, 30, -7.25, .26, .2; OX0, OX1 = SX0-GR-CW, SX1+GR+CW
    ground(-160, 160, -260, 60, glowing('chasm', [(.30, '#253441'), (.52, DEEP), (.75, '#2f4150')], .035), -30)
    if far: return
    def edge(k, extra, s0, s1, n=120): return [at(s0+(s1-s0)*i/n, k*(half(s0+(s1-s0)*i/n)+extra)) for i in range(n+1)]
    ms = [stony('slate%d' % i, *q) for i, q in enumerate((('#717787', '#5f6573', '#818795'), ('#787e8e', '#666c7b', '#888e9c'), ('#6b7181', '#5a606e', '#7b818f')))]
    lit = [edged(fogged(stony('lit%d' % i, c, d, l, .55, 1), DEEP, -1.6, -12.5), '#c4c2c6', .10, .7) for i, (c, d, l) in enumerate((('#a19e9f', '#959294', '#aba8a8'), ('#aeabab', '#a19e9f', '#b9b6b5'), ('#959294', '#898689', '#a09d9e'), ('#a6a3a4', '#989597', '#b1aead')))]
    dim = [edged(fogged(stony('dim%d' % i, c, d, l, .5, 1), DEEP, -2.0, -14.), '#7d8c98', .08, .75) for i, (c, d, l) in enumerate((('#38444f', '#2a343e', '#46535f'), ('#414d58', '#303b45', '#4e5b67'), ('#313c46', '#262f38', '#3d4853')))]
    SAND = sandy(); GR_ = mat('grass', '#8f9160', .9, 0, .15); link(GR_, ramp(GR_, noise(GR_, 5, 4, .6), [(.3, '#717d47'), (.5, '#8d9058'), (.72, '#a6a06c')]), bsdf(GR_).inputs['Base Color']); bumpy(GR_, (noise(GR_, 22, 3, .6), .03)); BL = mat('blades', '#87904c', .8, 0, .2)
    body = fogged(mat('body', '#22303c', .95), DEEP, -2, -10)
    # the terrace: grass right up to the kerb, sand frayed into it, and two low walls that part its back into three bays
    ground(SX0-GR-.1, SX1+GR+.1, PB-.1, PZ, GR_, -.004); D = 2.07; a = fray([(SX0, PZ), (SX0, -4.4)], 1, r); b = fray([(SX1, -4.4), (SX1, PZ)], 1, r); patch(a+b, SAND, 0); e = a+b
    for x0, x1 in ((SX0, -D-.30), (D+.30, SX1)): c = fray([(x0, -4.0), (x0, PB+.42), (x1, PB+.42), (x1, -4.0)], 1, r, .06); patch(c, SAND, .001); e += c
    # the path
    s0 = -.045; l, q = fray(edge(1, 0, s0, 1.03), 1, r, .05), fray(edge(-1, 0, s0, 1.03)[::-1], 1, r, .05); patch(edge(1, GR+.1, -.02, 1.0)+edge(-1, GR+.1, -.02, 1.0)[::-1], GR_, -.002); patch(l+q, SAND, .002); e += l+q
    tufts([(x+(r.random()-.5)*.08, z+(r.random()-.5)*.1) for x, z in e if r.random() < .55 and z < 14], BL, r, .04, .10)
    tufts([(s, z) for z in np.arange(PB, 14, .05) for s in (SX0-r.random()*GR, SX1+r.random()*GR) if r.random() < .35], BL, r, .04, .10, 5); tufts([at(s, k*(half(s)+r.random()*GR)) for s in np.arange(.02, 1, .004) for k in (1, -1) if r.random() < .5], BL, r, .04, .10, 5)
    peb = [mat('peb%d' % i, c, .9) for i, c in enumerate(('#8d7a66', '#75685c', '#a3907a'))]
    for _ in range(9): x, z = SX0+.4+r.random()*(SX1-SX0-.8), r.random()*18-3.6; k = .025+.03*r.random(); shard((x, k*.35, z), (k*1.3, k*.8, k), (r.random()*40, r.random()*360, 0), peb[int(r.integers(3))], r, 12)
    # kerbs: round the terrace, along the path, between the bays
    H = .20; SB = next(s for s in np.arange(0, 1, .002) if at(s)[1] <= PB); zb = PB-CW/2; x0, x1 = sorted((at(SB, half(SB)+GR+CW)[0], at(SB, -half(SB)-GR-CW)[0]))
    for x in (OX0+CW/2, OX1-CW/2): stones((x, PZ), (x, zb), H, CW, ms, r, 1.1)
    stones((OX0+CW, zb), (x0+CW*.5, zb), H, CW, ms, r, 1.1); stones((x1-CW*.5, zb), (OX1-CW, zb), H, CW, ms, r, 1.1)
    for k in (1, -1): row(edge(k, GR+CW/2, SB-.01, .995), H, CW, ms, r, .85); stones((k*D, -4.36), (k*D, PB+.1), .40, .20, ms, r, .9); box(.32, .72, .32, ms[2], None, T(k*(D+.02), .36, -4.42), .05)
    # what it all stands on. Seen from above with z down the page, w > 0 is the left side of the path when you walk up it
    slabs(edge(1, GR+CW, SB, 1.0), 1, lit, r, 14, (1.1, 2.2), (2.4, 5.0)); slabs(edge(-1, GR+CW, SB, 1.0), -1, dim, r, 15, (1.0, 2.0), (2.6, 5.4)); slabs([(OX0, zb), (OX0, PZ)], -1, lit, r, 9, (1.6, 3.0), (2, 4), 1.2, .02, 0, .01); slabs([(OX1, zb), (OX1, PZ)], 1, dim, r, 9, (1.6, 3.0), (2, 4), 1.2, .02, 0, .01)
    box(OX1-OX0-.3, 12, PZ-PB, body, None, T((OX0+OX1)/2, -6.03, (PZ+PB)/2)); prism(edge(1, GR, SB-.02, 1.02)+edge(-1, GR, SB-.02, 1.02)[::-1], body, -.03, 16)
    # the plateau, which the red horde covers from edge to edge
    L1, R1 = at(1, half(1)+GR+CW), at(1, -half(1)-GR-CW)
    PL = [(-62, -38.15), (-14.3, -28.36), (-10.01, -27.48), (-7.7, -26.63), (-5.45, -25.79), (-3.9, -25.52), (-3.38, -24.98), (-2.57, -22.92), (-2.05, -19.98), L1]; PR = [R1, (1.2, -17.3), (3.31, -18.88), (3.69, -20.54), (4.61, -25.25), (5.03, -26.63), (7.76, -28.66), (11.95, -32.32), (16.3, -35.87), (62, -74.2)]
    top = PL+PR+[(110, -330), (-110, -330)]; patch(top, mat('trod', '#2c0a0b', .95), .003); prism(top, body, -.03, 24)
    slabs(PL, -1, lit, r, 20, (1.9, 4.6), (2.8, 6.6), 1.4, .24); slabs(PR, -1, dim, r, 22, (.8, 2.3), (4.0, 9.0), 1.4, .34); lip = stony('lip', '#8b9098', '#747982', '#a0a5ac', .6, 1)
    for q, m in ((PL[1:], lip), (PR, lip)): row(q, .05, .16, [m], r, 1.6, 0, .02)
    tufts([p for p in fray(PR, -1, r, .1, .06) if r.random() < .3], mat('dry', '#6d7450', .8, 0, .2), r, .05, .13, 5)
def firs(at, m, r):
    """small bare firs under snow, all in one mesh: at = (x, z, size)"""
    v = []; f = []
    for x, z, s in at:
        k = len(v); v += [(x-.025*s, 0, z), (x+.02*s, 0, z+.02*s), (x+.02*s, 0, z-.02*s), (x, 1.15*s, z)]; f += [(k, k+1, k+3), (k+1, k+2, k+3), (k+2, k, k+3)]
        for t in range(5):
            h, q, n = s*(.30+.17*t), s*(.40-.068*t), 8-t
            for i in range(n):
                a = (i+r.random()*.6+t*.4)/n*2*math.pi; c, d = math.cos(a), math.sin(a); q_ = q*(.8+.4*r.random()); w = .045*s*(1-.1*t); k = len(v)
                v += [(x, h+.05*s, z), (x+c*q_*.5-d*w, h-.03*s, z+d*q_*.5+c*w), (x+c*q_, h-.13*s, z+d*q_), (x+c*q_*.5+d*w, h-.03*s, z+d*q_*.5-c*w), (x+c*q_*.45, h+.035*s, z+d*q_*.45)]; f += [(k, k+1, k+4), (k+1, k+2, k+4), (k+2, k+3, k+4), (k+3, k, k+4)]
    return mesh(v, f, m)
def snow(far=False):
    """a stone road between battlemented walls with two rooms and a corridor at its end, the wide yard beyond, and snow all round. The rooms are swept clean here: the game lays the snow into them. Lengths as in the third map of site/shooter.html"""
    r = rng(9); K = 1.6; FAR = 130; SOUTH = 26; IN, OUT = 4.22, 4.46; CWL, CWR = -1.45, 1.12
    SNOW = mat('snow', '#f7f8f9', .95, 0, .1); bumpy(SNOW, (noise(SNOW, .55, 2, .5), .22), (noise(SNOW, 3.2, 3, .55), .018))
    ground(-150, 150, -230, 60, SNOW, -.012)
    # the road and the yard: mauve stone, frosted along the walls
    ROAD = mat('road', '#9f9299', .8, 0, .25); g = along(ROAD, 'z', [(-40, '#82777b'), (-11, '#918489'), (-8.2, '#9c8e94'), (-5, '#a29499'), (-1.5, '#aa9ca1'), (2, '#a3959a'), (4.6, '#8b7d83'), (9, '#81747a'), (26, '#7c7076')])
    g = mixc(ROAD, g, ramp(ROAD, noise(ROAD, .55, 4, .55), [(.3, '#adadad'), (.5, '#bcbcbc'), (.7, '#cacaca')]), .6, 'OVERLAY'); frost = along(ROAD, 'x', [(-4.3, '#e7e7e7'), (-3.4, '#ececec'), (-2.6, '#b3b3b3'), (-1.75, '#454545'), (-1.2, '#000000'), (1.6, '#000000'), (2.3, '#6a6a6a'), (3.3, '#e7e7e7'), (4.3, '#f9f9f9')])
    fz = along(ROAD, 'z', [(-7.8, '#303030'), (-6.4, '#bcbcbc'), (-3, '#ffffff'), (2, '#ffffff'), (5, '#dcdcdc'), (12, '#c4c4c4'), (26, '#b0b0b0')]); link(ROAD, mixc(ROAD, g, '#efebf0', mixc(ROAD, frost, fz, 1., 'MULTIPLY')), bsdf(ROAD).inputs['Base Color']); bumpy(ROAD, (noise(ROAD, 26, 3, .6), .006), (noise(ROAD, 1.8, 3, .55), .03))
    ground(-IN-.05, IN+.05, -7.6, SOUTH, ROAD, 0)
    def yard(z): return OUT+K*(-8.95-z)
    patch([(-IN-.05, -7.55), (IN+.05, -7.55), (IN+.05, -9.0), (yard(-FAR), -FAR), (-yard(-FAR), -FAR), (-IN-.05, -9.0)], ROAD, .001)
    # walls: pale worn tops, darker sides
    def wall(name, side, tone=0):
        m = stony(name, '#97969f', '#8b8992', '#a4a3ac', .8, 1); q = bsdf(m).inputs['Base Color']; link(m, mixc(m, q.links[0].from_socket, along(m, 'z', [(-14, '#bcbcbc'), (-1, '#bcbcbc'), (3, '#a6a4a3'), (7, '#9c9998'), (26, '#989594')]), 1., 'OVERLAY'), q); return capped(edged(m, '#a9a8b1', .05, .35), side)
    ms = [wall('wall%d' % i, c) for i, c in enumerate(('#676168', '#6c666d', '#625c63'))]; sunny, shady = wall('sunny', '#867f83'), wall('shady', '#57535a')
    def bricked(name, top):
        m = stony(name, top, '#77757b', '#929197', .9, 1); g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); c = node(m, 'ShaderNodeCombineXYZ'); link(m, s.outputs[0], c.inputs[0]); link(m, s.outputs[2], c.inputs[1]); b = node(m, 'ShaderNodeTexBrick'); link(m, c.outputs[0], b.inputs['Vector'])
        for k, v in (('Scale', 1.), ('Mortar Size', .012), ('Mortar Smooth', .6), ('Brick Width', .62), ('Row Height', .21)): b.inputs[k].default_value = v
        for k, v in (('Color1', '#5f5a5b'), ('Color2', '#676263'), ('Mortar', '#4d494a')): b.inputs[k].default_value = lin(v)
        return capped(edged(m, '#a5a4aa', .04, .6), b.outputs[0])
    pl = [bricked('plank%d' % i, c) for i, c in enumerate(('#85848a', '#8b8a90'))]
    def run(a, b, h, t, m, bev=.03):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); d = (b-a)/l; p = (a+b)/2; box(l, h+.3, t, m, None, T(p[0], (h-.3)/2, p[1])@R('y', math.degrees(math.atan2(-d[1], d[0]))), bev, 3)
    def merlons(a, b, h, t, first, pitch, L, m, k=.16):
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); d = (b-a)/l; yaw = math.degrees(math.atan2(-d[1], d[0])); q = first
        while q+L < l: p = a+d*(q+L/2); box(L, k+.1, t, m[int(r.integers(len(m)))], None, T(p[0], h+(k-.1)/2, p[1])@R('y', yaw), .035, 3); q += pitch
    for s in (-1, 1):
        x = s*(IN+OUT)/2; run((x, 25.9), (x, -8.9), 1.0, OUT-IN, ms[0]); merlons((x, 25.9), (x, -8.9), 1.0, OUT-IN+.01, 0., 2.0, .98, ms[:1])
        a = np.array((s*(OUT-.05), -8.98)); b = a+np.array((s*K, -1.))*46; m = [sunny if s < 0 else shady]; run(a, b, 1.05, .34, m[0], .04); merlons(a, b, 1.05, .36, 1.1, 2.4, 1.2, m); box(.40, 1.24, .42, shady, None, T(x+s*.02, .62, -9.0), .05)
    for x in (CWL, CWR):
        run((x, -2.2), (x, -7.52), .66, .22, ms[1], .025); box(.29, .95, .30, ms[0], None, T(x, .475, -2.22), .035); box(.27, .80, .24, ms[1], None, T(x, .40, -3.44), .03); box(.27, .86, .26, ms[2], None, T(x, .43, -7.55), .035)
    # the rooms: a wall of two courses across the front, and thin walls the way in winds around, each with a thicker end
    def barrier(x0, x1, z, d, h, end, w=.36, up=.09):
        run((x0, z-d/2), (x1, z-d/2), h, d, pl[0], .022)
        e = x1-w/2 if end > 0 else x0+w/2; box(w, h+up, d+.08, pl[1], None, T(e, (h+up)/2, z-d/2), .03)
    barrier(-IN, -2.58, -3.47, .25, .80, 1); barrier(2.47, IN, -2.43, .25, .80, -1); barrier(-3.3, CWL, -5.2, .18, .74, -1, .40)
    barrier(CWR, 3.2, -3.44, .18, .74, 1, .40); barrier(2.45, IN, -4.61, .18, .74, -1, .40); barrier(CWR, 3.15, -5.84, .18, .74, 1, .40)
    # outside: bare little firs and stones in the snow
    FIR = mat('fir', '#d3d7e6', .9); at = [(-7.35, -6.3, 1.), (-7.75, -6.0, .75), (-7.05, -6.05, .7), (8.35, -10.9, 1.), (8.75, -10.6, .7), (7.75, -5.9, .8), (-8.6, 3.2, 1.), (8.9, 2.2, .9), (9.3, 2.7, 1.1), (-7.2, 9.6, .9), (7.7, 11.6, 1.), (8.2, 12.1, .7), (-9.2, -1.5, .8)]
    for _ in range(46):
        x, z = (1 if r.random() < .5 else -1)*(10+22*r.random()), 16-34*r.random()
        if abs(x) < yard(z)+2.2 and z < -8: continue
        for k in range(int(r.integers(1, 4))): at.append((x+(r.random()-.5)*1.6, z+(r.random()-.5)*1.4, .65+.6*r.random()))
    firs(at, FIR, r); RK = stony('rock', '#8f9097', '#7d7e86', '#a3a4aa', .8, 1)
    for x, z, q in [(-7.75, -.45, .34), (9.6, -6.5, .3), (-9.9, 7, .35), (7.3, 6.3, .3)]+[((1 if r.random() < .5 else -1)*(9+20*r.random()), 14-20*r.random(), .2+.3*r.random()) for _ in range(12)]:
        if abs(x) < yard(z)+1.4 and z < -8: continue
        shard((x, q*.22, z), (q*1.25, q*.62, q), (r.random()*20-10, r.random()*360, 0), RK, r, 14)
# half the width of the fourth map's field at each z, from the gates to the far end. The same numbers stand in site/shooter.html (SIEGE: HW)
FIELD = [(1.22, -3.95), (1.24, -4.75), (1.45, -5.05), (1.80, -5.30), (2.35, -5.55), (3.3, -5.70), (4.8, -5.87), (5.75, -6.15), (6.2, -6.5), (6.5, -7.1), (6.98, -8.0), (7.46, -9.1), (8.0, -10.5), (8.7, -12.6), (8.9, -14.5), (8.98, -18), (9.03, -26), (9.3, -40)]
ROADSIDE = [(44, -2.22), (3.52, -2.22), (3.24, -2.13), (3.07, -1.90), (3.02, -1.55), (3.04, .4), (3.18, 3.0), (3.30, 6.0), (3.5, 12), (3.9, 30)]
def along_line(pts, step=.07):
    """a smooth line through the points, one point every step, with the direction to its left (seen from above with z down the page)"""
    p = np.asarray(pts, float); q = [p[0]]
    for a, b in zip(p, p[1:]):
        n = max(1, int(np.linalg.norm(b-a)/.5)); q += [a+(b-a)*(i+1)/n for i in range(n)]
    f, L = walk(spline(np.array(q), 6)); n = int(L/step); P = np.array([f(L*i/n) for i in range(n+1)]); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; return P, np.stack([t[:, 1], -t[:, 0]], 1), np.linspace(0, L, n+1)
def wavy(s, r, *w):
    """a value that wanders along a line: w = (length of a wave, how far it goes)"""
    o = np.zeros(len(s))
    for l, a in w: q = r.random(int(s[-1]/l)+3)*2-1; i = (s/l).astype(int); f = s/l-i; f = f*f*(3-2*f); o += a*(q[i]+(q[i+1]-q[i])*f)
    return o
def outline_field(lines, rect, k, reach=1.6):
    """for every point of rect (k points per unit): how far the nearest of the lines is, and which way (x) that line's own side points"""
    x0, x1, z0, z1 = rect; w, h = int((x1-x0)*k), int((z1-z0)*k); X, Z = np.meshgrid(x0+(np.arange(w)+.5)/k, z0+(np.arange(h)+.5)/k); D = np.full((h, w), 9., np.float32); S = np.zeros((h, w), np.float32)
    for P, N in lines:
        q = abs(P[:, 0]) < x1+1; N = N[q][::3]; P = P[q][::3]
        for a, b, c in zip(P, P[1:], N):
            lo, hi = np.minimum(a, b)-reach, np.maximum(a, b)+reach; i0, i1 = [int(np.clip((v-z0)*k, 0, h)) for v in (lo[1], hi[1])]; j0, j1 = [int(np.clip((v-x0)*k, 0, w)) for v in (lo[0], hi[0])]
            if i1 <= i0 or j1 <= j0: continue
            u, v = X[i0:i1, j0:j1]-a[0], Z[i0:i1, j0:j1]-a[1]; d = b-a; t = np.clip((u*d[0]+v*d[1])/max(1e-9, d@d), 0, 1); l = np.hypot(u-t*d[0], v-t*d[1]); m = l < D[i0:i1, j0:j1]; D[i0:i1, j0:j1][m] = l[m]; S[i0:i1, j0:j1][m] = c[0]
    return X, Z, D, S
def laid(m, name, a, rect):
    """a picture of values laid over the ground, x to the right and z down the page"""
    x0, x1, z0, z1 = rect; g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); c = node(m, 'ShaderNodeCombineXYZ')
    for i, lo, hi in ((0, x0, x1), (1, -z1, -z0)): r = node(m, 'ShaderNodeMapRange'); r.inputs[1].default_value = lo; r.inputs[2].default_value = hi; link(m, s.outputs[i], r.inputs[0]); link(m, r.outputs[0], c.inputs[i])
    t = node(m, 'ShaderNodeTexImage', image=image(name, a, False), extension='EXTEND'); link(m, c.outputs[0], t.inputs[0]); return t.outputs[0]
def siege(far=False):
    """a sand road between low snow banks, a gate through the bank across it, and a field that widens behind. Lengths as in the fourth map of site/shooter.html"""
    r = rng(21); H = .95; R = (-18, 18, -42, 32); mir = lambda l: [(-x, z) for x, z in l]; smooth = lambda v: v*v*(3-2*v)
    F = [(44, -3.95), (1.72, -3.95), (1.50, -3.99), (1.34, -4.09), (1.25, -4.26), (1.22, -4.48)]+FIELD[1:]
    banks = [along_line(l)+(k, c) for l, k, c in ((F, -1, [(44, -40)]), (mir(F), 1, [(-44, -40)]), (ROADSIDE, 1, [(44, 30)]), (mir(ROADSIDE), -1, [(-44, 30)]))]
    X, Z, D, S = outline_field([(P, N*k) for P, N, s, k, c in banks], R, 20); wv = noise2(*D.shape, (74, 36), 5, 3)-.5
    # snow: white along its rounded edge, a shade greyer on top
    SNOW = mat('snow', '#f3f3f7', .95, 0, .1); c = ramp(SNOW, noise(SNOW, .42, 3, .5), [(.30, '#d9d9e3'), (.55, '#e2e2ec'), (.8, '#e7e7f0')]); c = mixc(SNOW, c, '#fafafd', laid(SNOW, 'rim', smooth(np.clip(1-D/(.85+.8*wv), 0, 1))*np.where(Z > -3, .55, .9), R)); link(SNOW, c, bsdf(SNOW).inputs['Base Color']); bumpy(SNOW, (noise(SNOW, .55, 2, .45), .13), (noise(SNOW, 2.6, 2, .4), .008))
    ICE = mat('ice', '#6d7cb4', .55, 0, .35); c = along(ICE, 'y', [(0, '#e4e8f6'), (.10, '#b6bfe6'), (.30, '#8090cf'), (.58, '#5a6bb4'), (.85, '#43539b')]); c = mixc(ICE, c, ramp(ICE, noise(ICE, 1.5, 3, .6), [(.3, '#8e8e8e'), (.5, '#bcbcbc'), (.7, '#e0e0e0')]), .7, 'OVERLAY'); link(ICE, c, bsdf(ICE).inputs['Base Color']); bumpy(ICE, (noise(ICE, 2.6, 4, .55), .05), (noise(ICE, 14, 3, .6), .008))
    for P, N, s, k, close in banks:
        N = N*k; n = len(P); lip = wavy(s, r, (.95, .055), (.33, .022)); out = wavy(s, r, (1.3, .055), (.42, .022)); hump = wavy(s, r, (2.6, .035)); v = []
        for i, (o, y, l, h) in enumerate([(.06, H-.02, 1, 0), (-.03, H-.08, 1, 0), (-.075, H-.04, .8, 0), (-.085, H+.01, .3, .3), (-.055, H+.055, 0, .7), (.02, H+.09, 0, 1), (.13, H+.118, 0, .6), (.30, H+.13, 0, 0)]): q = P+N*(o+out*(i < 6))[:, None]; v += list(zip(q[:, 0], y+lip*l+hump*h, q[:, 1]))
        mesh(v, [(a*n+i, a*n+i+1, (a+1)*n+i+1, (a+1)*n+i) for a in range(7) for i in range(n-1)], SNOW, smooth=70); patch([tuple(q) for q in P+N*.30]+close, SNOW, H+.13)
        i = 0   # the wall under it: blocks of blue ice, none quite in line with the next
        while i < n-1:
            e = min(n-1, i+int((1.5+1.5*r.random())/.07)); e = n-1 if n-1-e < 10 else e; m = e-i+1; d = .02+(r.random()-.5)*.03; w = np.minimum(1, np.minimum(np.arange(m), m-1-np.arange(m))*1.4); f = d+.045*(1-np.sqrt(np.maximum(0, 1-(1-w)**2))); v = []
            for y, b in ((-.05, -.035), (.12, -.01), (.5, 0), (H, .01)): q = P[i:e+1]+N[i:e+1]*(f+b)[:, None]; v += [(x, y, z) for x, z in q]
            mesh(v, [(a*m+j, a*m+j+1, (a+1)*m+j+1, (a+1)*m+j) for a in range(3) for j in range(m-1)], ICE, smooth=50); i = e
    # sand, and the snow that has drifted onto it: thin where the sun falls on it, thicker at the foot of the wall by the gate and in the shade of a bank
    K = np.clip(1-D/(.60+.40*wv), 0, 1)**1.5*.95; foot = np.clip((abs(X)-1.3)/.5, 0, 1)*(abs(Z+3.6) < .8); K = np.maximum(K, foot*smooth(np.clip(1-(D-.12)/(.42+.3*wv), 0, 1))*.95)
    e = np.clip((-S-.25)/.5, 0, 1); K = np.maximum(K, np.clip((.50+.14*wv-D)/.14, 0, 1)*.9*e*np.where(Z < -5, .45, 1))
    SAND = mat('sand', '#f2d3b2', .95, 0, .15); c = along(SAND, 'z', [(-40, '#ebccaf'), (-14, '#eccdb0'), (-4, '#efd1b3'), (0, '#ecccac'), (3, '#e2bf9e'), (6, '#d8b391'), (10, '#cfa885'), (30, '#c49d7a')]); c = mixc(SAND, c, ramp(SAND, noise(SAND, .35, 3, .5), [(.3, '#b4b4b4'), (.5, '#bcbcbc'), (.7, '#c4c4c4')]), .4, 'OVERLAY')
    link(SAND, mixc(SAND, c, '#eeeef5', laid(SAND, 'dust', K, R)), bsdf(SAND).inputs['Base Color']); bumpy(SAND, (noise(SAND, .9, 3, .5), .04), (noise(SAND, 24, 2, .5), .003)); ground(-60, 60, -60, 60, SAND, 0)
# the road that forks: the middle lines of its curbs (x, z), left side; the right side is the mirror image. The same numbers stand in site/shooter.html (FORK: LW, RW and forkRoad)
CURB = [(-1.50, -3.3), (-1.52, -5.5), (-1.65, -6.5), (-1.80, -7), (-2.15, -8), (-2.60, -9), (-3.05, -10), (-3.40, -11), (-3.65, -12), (-3.82, -13), (-3.95, -14), (-4.0, -16), (-4.0, -90)]
WEDGE = [(0, -10.72), (-.35, -11.3), (-.60, -11.8), (-.85, -12.6), (-1.0, -13.4), (-1.10, -15), (-1.10, -90)]
def curb(line, h, w, m, end=None, teeth=None, out=1, z0=-6.3, z1=-15, gap=.125, size=.050):
    """a low wall of one piece along a line, with a flat top; teeth = short dark posts along its outer side (out = 1: to the left of the way the line runs)"""
    P, N, s = along_line(line, .12); n = len(P); v = []
    for o, y in ((-w/2, -.02), (-w/2, h-.018), (-w/2+.018, h), (w/2-.018, h), (w/2, h-.018), (w/2, -.02)): q = P+N*o; v += [(x, y, z) for x, z in q]
    mesh(v, [(a*n+i, a*n+i+1, (a+1)*n+i+1, (a+1)*n+i) for a in range(5) for i in range(n-1)], m, smooth=30)
    if end: x, z = line[0]; box(w+.02, h+.005, .03, end, None, T(x, h/2, z+.012), .006, 1)
    if teeth:
        d = gap
        while d < s[-1]:
            i = min(n-1, int(d/.12)); (x, z), q = P[i], N[i]*out; d += gap
            if z1 < z < z0: box(size, h*.62, size*1.15, teeth, None, T(x+q[0]*(w/2+.012), h*.52, z+q[1]*(w/2+.012))@R('y', math.degrees(math.atan2(-q[1], q[0]))), .006, 1)
def branch(x, z, yaw, L, m, r):
    """a dead branch lying in the sand"""
    a = math.radians(yaw); c, d = math.cos(a), math.sin(a); f = lambda u, v, y: (x+c*u-d*v, y, z+d*u+c*v)
    def twig(u, v, t, l, w, y):
        q = [(u, v, y)]
        for i in range(4): t += (r.random()-.5)*.6; u += math.cos(t)*l/4; v += math.sin(t)*l/4; q.append((u, v, y+.02+.05*r.random()))
        tube([f(*k) for k in q], [w, w*.85, w*.65, w*.45, w*.2], m, seg=6); return q
    q = twig(0, 0, 0, L, .030*L, .03)
    for i in range(6): k = q[1+i % 3]; twig(k[0]+(r.random()-.5)*L*.12, k[1], (1 if i % 2 else -1)*(.6+.6*r.random()), L*(.28+.30*r.random()), .017*L, k[2])
def shrub(x, z, h, m, r):
    """a dead shrub that still stands: a stem that forks again and again"""
    def twig(p, a, t, l, w, n):
        q = [p]
        for _ in range(3): a += (r.random()-.5)*.5; t += (r.random()-.5)*.35; p = p+np.array([math.sin(t)*math.cos(a), math.cos(t), math.sin(t)*math.sin(a)])*l/3; q.append(p)
        tube(q, [w, w*.8, w*.6, w*.4], m, seg=5)
        if n:
            for k in range(3 if n > 1 else 2): twig(q[1+k % 3], a+(k*2.2+r.random()*1.2), t*.6+.55+.3*r.random(), l*(.55+.25*r.random()), w*.6, n-1)
    twig(np.array([x, 0., z]), r.random()*6.28, .12, h*.62, .030*h, 2)
def fork(far=False):
    """a street of three lanes that becomes one corridor and splits in two, low grey-violet curbs all along, in bright desert sand. Lengths as in the fifth map of site/shooter.html"""
    r = rng(31); mir = lambda l: [(-x, z) for x, z in l]; NEAR = 40; XL, XR = -3.31, 4.11
    def dune(name, a, b, k):
        m = mat(name, a, .95, 0, .12); c = ramp(m, noise(m, .30, 4, .55), [(.33, a), (.66, b)]); c = mixc(m, c, k, ramp(m, noise(m, 1.5, 4, .62), [(.62, '#000000'), (.80, '#3c3c3c')])); link(m, c, bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, .8, 3, .5), .045), (noise(m, 22, 2, .5), .0035)); return m
    SAND = dune('sand', '#e2bd94', '#ebc9a2', '#d2aa82'); DIM = dune('dim', '#b2a694', '#c2b7a3', '#a59a89')
    link(SAND, mixc(SAND, bsdf(SAND).inputs['Base Color'].links[0].from_socket, along(SAND, 'z', [(-90, '#cbc6c6'), (-40, '#c5c1c1'), (-16, '#bfbdbd'), (-6, '#bcbcbc'), (40, '#b8b8b8')]), .9, 'OVERLAY'), bsdf(SAND).inputs['Base Color']); ground(-160, 160, -240, 60, SAND, -.006)
    # wide soft shades of things that stand outside the picture, painted as the ad has them
    def shade_(p, y=-.004): f, L = walk(spline(np.array(p+p[:1], float), 5)); n = int(L/.25); patch([tuple(f(L*i/n)) for i in range(n)], DIM, y)
    patch([(4.05, -90), (4.95, -90), (4.9, -50), (4.9, -30), (5.0, -20), (5.15, -16.4), (5.5, -14.4), (5.86, -12.6), (6.0, -10.6), (5.95, -8.4), (5.72, -6.4), (5.40, -4.9), (4.86, -3.7), (4.80, -2.9), (5.6, -2.75), (6.7, -3.1), (8.6, -4.6), (11.5, -6.2), (15, -6.6), (19, -5.2), (22, -1), (23, 6), (22, 40), (1.4, 40), (1.4, -8.2), (3.2, -11.6)], DIM, -.004)
    patch([(1.86, -5.1), (2.14, -5.75), (2.60, -6.9), (2.86, -8.1), (2.72, -9.2), (2.3, -9.75), (1.75, -8.4), (1.70, -6.6)], SAND, -.002)
    for p in ([(13, -26), (17, -29), (24, -29.5), (30, -26), (31, -21), (25, -18.5), (17, -20)], [(-15, -13), (-19, -16), (-27, -16.5), (-33, -13), (-31, -8), (-24, -6), (-17, -8.5)], [(-20, -44), (-29, -48), (-41, -46), (-43, -39), (-32, -35), (-22, -37)], [(27, -52), (38, -56), (50, -52), (48, -44), (36, -42)]): shade_(p)
    # the road
    ROAD = mat('road', '#bba59a', .9, 0, .2); c = along(ROAD, 'z', [(-90, '#c1aba0'), (-30, '#bda79c'), (-14, '#b8a397'), (-8.5, '#b29d94'), (-4.5, '#b7a197'), (-2.5, '#bba59a'), (6, '#baa499'), (40, '#b39d92')]); c = mixc(ROAD, c, ramp(ROAD, noise(ROAD, .42, 3, .5), [(.3, '#b6b4b4'), (.5, '#bcbcbc'), (.7, '#c3c1c0')]), .5, 'OVERLAY'); link(ROAD, c, bsdf(ROAD).inputs['Base Color']); bumpy(ROAD, (noise(ROAD, 30, 2, .5), .0022)); WARM = mat('warm', '#c2a899', .9, 0, .2)
    patch(CURB+mir(CURB)[::-1], ROAD, 0); patch(WEDGE[::-1]+mir(WEDGE)[1:], SAND, .003); patch([(-.62, -12.0), (-.30, -12.9), (.02, -14.2), (.12, -20), (.15, -90), (1.1, -90), (1.1, -15), (1.0, -13.4), (.85, -12.6), (.60, -11.8), (.35, -11.3), (.0, -10.75), (-.35, -11.3)], DIM, .005); ground(XL, XR, -3.30, NEAR, ROAD, .001)
    patch([(.30, -10.5), (.72, -9.5), (1.05, -8.2), (1.25, -6.9), (1.36, -5.8), (1.42, -4.9), (1.46, -4.4), (1.52, -5.5), (1.65, -6.5), (1.80, -7), (2.15, -8), (2.6, -9), (3.05, -10), (3.35, -10.9), (2.0, -10.6), (.9, -11.0)], WARM, .0015)
    LINE = mat('line', '#e2cdc3', .8); [ground(k*1.5-.045, k*1.5+.045, -3.26, NEAR, LINE, .003) for k in (-1, 1)]
    # the curbs
    LAV = mat('curb', '#a49aa9', .8, 0, .25); link(LAV, mixc(LAV, along(LAV, 'z', [(-60, '#d9cdd0'), (-26, '#cbbfc5'), (-15, '#b6abb7'), (-9, '#a69cab'), (-3, '#9f95a4'), (40, '#978d9c')]), ramp(LAV, noise(LAV, 1.6, 4, .55), [(.3, '#b2b2b2'), (.5, '#bcbcbc'), (.7, '#c8c8c8')]), .8, 'OVERLAY'), bsdf(LAV).inputs['Base Color']); K = mat('teeth', '#1d1a22', .8); END = mat('end', '#7d6b5e', .85)
    curb(CURB, .28, .125, LAV, END, K, 1); curb(mir(CURB), .28, .125, LAV, END, K, -1); curb(WEDGE, .28, .125, LAV, None, None); curb(mir(WEDGE), .28, .125, LAV, None, None)
    curb([(XL, -3.36), (XL, NEAR)], .24, .085, LAV, None, K, 1, 60, -4, .09, .030); curb([(XR, -3.36), (XR, NEAR)], .24, .085, LAV, None, K, -1, 60, -4, .09, .030)
    # what little grows here
    T1 = mat('dry', '#96805c', .9); T2 = mat('dry2', '#a38c66', .9); W = mat('wood', '#6b5136', .85); q = rng(8)
    road = lambda x, z: (XL-.5 < x < XR+.5 and z > -4) or (abs(x) < 4.5 and z <= -10.5 and not (abs(x) < .8 and z < -13)) or (-10.5 < z <= -3 and abs(x) < 2.0+max(0, -z-6)*.62)
    def bush(x, z, k): tufts([(x+(q.random()-.5)*.13*k, z+(q.random()-.5)*.13*k) for _ in range(3)], T1 if q.random() < .6 else T2, q, .072*k, .21*k, 9)
    at = [(-3.32, -5.32, 1), (-2.92, -5.62, .8), (-2.86, -5.30, .55), (-3.05, -6.6, .8), (-3.95, -3.75, .9), (-4.95, -4.7, 1), (-6.8, -13.1, 1), (-6.3, -13.0, .8), (-7.4, -11.4, .9), (-7.2, -11.0, 1.1), (-5.6, -11.3, .8), (-6.5, -7.5, 1), (-5.7, -2.6, 1.1), (6.7, -9.3, 1), (7.3, -9.2, .8), (6.4, -5.8, .9), (5.4, -1.2, .9), (6.8, -15.6, 1.1), (8.1, -17.4, 1.2)]
    for z in np.arange(-88, 12, 1.6):       # thicker up the road than beside the player
        w = 9+(8-z)*.95; d = .87 if z < -12 else .24 if z < -6 else .10
        for _ in range(int(2*w*1.6*d*.5+q.random())):
            x = (q.random()*2-1)*w; y = z+q.random()*1.6
            for _ in range(1+int(q.random()*2.6)): at.append((x+(q.random()-.5)*1.3, y+(q.random()-.5)*1.0, .70+.65*q.random()))
    for z in np.arange(-60, -13.5, .95): at.append(((q.random()*2-1)*.78, z+q.random(), .6+.5*q.random()))
    for x, z, k in at: road(x, z) or bush(x, z, k)
    for x, z, a, L in ((-5.75, -8.1, 200, 1.0), (-5.35, -1.35, 160, .85), (5.15, -.55, 20, .8), (6.9, .9, -30, 1.1), (-6.6, 1.6, 215, 1.2), (9.2, -12.4, 35, 1.2), (-13.5, -24, 190, 1.6)): branch(x, z, a, L, W, q)
    for x, z, h in ((.05, -17.2, 1.0), (.42, -16.6, .7), (-.2, -30.5, 1.1), (7.6, -20.5, .9), (-8.6, -19.5, 1.0), (-12.4, -9.4, .9), (13.6, -8.8, 1.0), (12.4, -27, 1.2), (-19, -29, 1.3), (21, -34, 1.4), (-6.9, -33, 1.0), (17.5, -17.5, 1.0)): shrub(x, z, h, W, q)
# ---- the bridge with the two barrels (KEG and barrelBridge in site/shooter.html): everything hangs in the dark. Lengths were measured on the ad's frames
GATE, POST = -5.95, 3.36       # where the lanes begin; from one rail post to the next
def parapet(a, b, ms, r, first=0., face=1, posts=True, post0=None):
    """a low stone wall from a to b (x, z): a light coping, a sunk side with a dark groove under the coping, a foot, and square posts with caps. face = which side the sunk side is on (seen along the way from a to b: 1 = right)"""
    a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b-a); d = (b-a)/l; yaw = math.degrees(math.atan2(-d[1], d[0])); G = T(a[0], 0, a[1])@R('y', yaw); L, M, D = ms; n = max(1, round(l/1.68)); w = l/n
    for i in range(n):
        x = (i+.5)*w; box(w-.006, .058, .165, L, None, G@T(x, .271, 0), .010, 2)
    box(l, .022, .100, D, None, G@T(l/2, .236, 0), .002, 1); box(l, .19, .118, M, None, G@T(l/2, .135, 0), .004, 1); box(l, .050, .166, L, None, G@T(l/2, .025, 0), .010, 2)
    if posts:
        k = first if post0 is None else post0
        while k <= l+.01: post_(G@T(k, 0, 0), ms); k += POST
def post_(M, ms):
    L, S, D = ms; box(.185, .27, .185, L, None, M@T(0, .135, 0), .010, 2); box(.215, .055, .215, L, None, M@T(0, .0275, 0), .010, 2); box(.255, .090, .255, L, None, M@T(0, .318, 0), .026, 3)
def keg(far=False):
    r = rng(18); FARZ = -150.
    def stone(name, c, k=.035, rough=.8):
        m = mat(name, c, rough, 0, .25); q = ramp(m, noise(m, 1.1, 4, .55), [(.3, '#b4b3b3'), (.5, '#bcbcbc'), (.7, '#c3c3c4')]); link(m, mixc(m, c, q, .8, 'OVERLAY'), bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, 3.2, 4, .55), k*.10), (noise(m, 34, 2, .5), k*.03)); return m
    # the void: a floor and a wall that give no light, a little warmer to the right and below
    V = bpy.data.materials.new('void'); V.use_nodes = True; e = node(V, 'ShaderNodeEmission'); g = node(V, 'ShaderNodeNewGeometry'); q = node(V, 'ShaderNodeSeparateXYZ'); link(V, g.outputs['Position'], q.inputs[0]); m = node(V, 'ShaderNodeMapRange'); m.inputs[1].default_value = -34; m.inputs[2].default_value = 40; link(V, q.outputs[0], m.inputs[0])
    link(V, ramp(V, m.outputs[0], [(0, '#150e0b'), (.42, '#1c110c'), (1, '#24140f')]), e.inputs[0]); link(V, e.outputs[0], [n for n in V.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); ground(-900, 900, -900, 60, V, -26.); mesh([(-900, -30, -890), (900, -30, -890), (900, 400, -890), (-900, 400, -890)], [(0, 1, 2, 3)], V)
    # the square: slabs 1.03 by .82, laid like bricks, hardly two of the same grey; here and there a joint is filled
    SL = [stone('slab%d' % i, c) for i, c in enumerate(('#c3bfbd', '#c5c1bf', '#bfbbb9', '#c2bdbb', '#bcb8b6', '#c4c0bd', '#b9b5b3'))]; BED = mat('bed', '#a39c9a', .95); LANE = [stone('lane%d' % i, c) for i, c in enumerate(('#c6bfcb', '#c2bbc8', '#beb7c5'))]
    def floor_(x0, x1, z0, z1, ms, shift=0., p=None):
        ground(x0, x1, z0, z1, BED, -.012); z = z1; j = 0
        while z > z0+.01:
            d = min(.875, z-z0); x = x0-r.random()*1.03 if j % 2 else x0-.515+(r.random()-.5)*.3; x -= shift
            while x < x1:
                w = 1.03; m = ms[int(min(len(ms)-1, abs(r.normal())*len(ms)*.5))]
                while r.random() < .10: w += 1.03
                a, b = max(x, x0), min(x+w, x1)
                if b-a > .02: g = .004+.009*r.random()**2; box(b-a-g, .06, d-.004-.008*r.random()**2, m, None, T((a+b)/2, -.030+(r.random()-.5)*.003, z-d/2), .004, 1)
                x += w
            z -= d; j += 1
    floor_(-4.10, 3.43, GATE, 16, SL); floor_(1.74, 3.43, -60, GATE, SL); ground(1.74, 3.43, FARZ, -60, SL[2]); floor_(-1.72, 1.72, -48, GATE, LANE); ground(-1.72, 1.72, FARZ, -48, LANE[1])
    # the left lane: boards laid across it
    for i, z in enumerate(np.arange(GATE-.10, -19.45, -.5)):
        c = ('#a87c56', '#a27650', '#ad825d', '#9d714b', '#a67a55')[int(r.integers(5))]; w = mat('board%d' % i, c, .62, 0, .35); s_ = node(w, 'ShaderNodeTexNoise'); s_.inputs['Scale'].default_value = 1; s_.inputs['Detail'].default_value = 4; gm = node(w, 'ShaderNodeNewGeometry'); vm = node(w, 'ShaderNodeVectorMath', operation='MULTIPLY'); vm.inputs[1].default_value = (.7, 9, 9); link(w, gm.outputs['Position'], vm.inputs[0]); link(w, vm.outputs[0], s_.inputs['Vector'])
        link(w, mixc(w, c, ramp(w, s_.outputs[0], [(.30, '#aaaaaa'), (.5, '#bcbcbc'), (.72, '#cacaca')]), .8, 'OVERLAY'), bsdf(w).inputs['Base Color']); bumpy(w, (s_.outputs[0], .006)); x = -4.05; cut_ = x+.8+r.random()*1.2 if r.random() < .35 else -1.76
        for a, b in ((x, cut_), (cut_, -1.76))[:1 if cut_ == -1.76 else 2]: box(b-a-.008, .05, .487, w, None, T((a+b)/2, -.025+(r.random()-.5)*.006, z-.25), .008, 1)
    ground(-4.05, -1.76, -19.6, GATE, mat('under', '#3a2617', .9), -.03)
    # the walls
    L = stone('coping', '#c1bcba', .02); M = stone('wall', '#a9a1a5', .02); D = mat('groove', '#4a4346', .9); ms = (L, M, D); P0 = -5.97
    parapet((-4.10, 12+POST*1.0), (-4.10, -19.5), ms, r, post0=(12+POST-P0) % POST); parapet((3.43, 12+POST), (3.43, FARZ), ms, r, post0=(12+POST-1.5) % POST)
    parapet((-1.725, P0), (-1.725, FARZ), ms, r, post0=0); parapet((1.755, P0), (1.755, FARZ), ms, r, post0=0)
    parapet((-4.0, GATE-.083), (-1.82, GATE-.083), ms, r, posts=False); box(2.2, .10, .14, L, None, T(-2.92, .0, -19.52), .012, 2)
    # the buttress outside the corner
    B = stone('dark', '#77707b', .02); box(.62, .17, .90, B, None, T(-4.36, .02, -6.44), .020, 2); W = stone('darker', '#4b4038', .02); fogged(W, '#1c110c', -.2, -2.6); box(.50, 3.4, .74, W, None, T(-4.36, -1.75, -6.44), .015, 2)
    for y in (-.22, -.62, -1.02): box(.53, .03, .77, B if y > -.3 else W, None, T(-4.36, y, -6.44), .006, 1)
def rampart(xi, xo, z0, z1, h, ms, r, first, up=.15, side=1, courses=4, curb=True, L=.65, pitch=2.12, slant=.03):
    """a wall along the road from z0 (far) to z1: a pale top in slabs, battlements (first = where the far end of one of them lies), a side in courses towards the road and a curb at its foot. xi = its face towards the road, xo = its other face, side = 1 if the road is on its left"""
    T_, I, D, C_ = ms; w = abs(xo-xi); xm = (xi+xo)/2; l = z1-z0; box(w-.05, h-.07, l, D, None, T(xm, (h-.07)/2, (z0+z1)/2)); z = first-math.floor((first-z0)/pitch)*pitch-pitch
    while z < z1:
        for k in (0, 1):
            a, b = max(z0, z+k*pitch/2), min(z1, z+(k+1)*pitch/2)
            if b-a > .05: box(w, .10, b-a-.012, T_, None, T(xm, h-.05+(r.random()-.5)*.006, (a+b)/2), .012, 2)
        if up and z >= z0 and z+L <= z1:
            o = (xo-xi)/2; v = [(xm+sx*(o+.022*(1 if o > 0 else -1)), y+(slant*sx if y > h else 0), zz) for y in (h-.02, h+up) for sx in (-1, 1) for zz in (z, z+L)]; bevel(mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], T_), .022, 2)
        z += pitch
    c = (h-.10)/courses
    for j in range(courses):
        z = z0-r.random()*1.2
        while z < z1:
            d = r.uniform(1.15, 1.9); a, b = max(z, z0), min(z+d, z1)
            if b-a > .05: box(.05, c-.013, b-a-.012, I, None, T(xi+side*.022+side*r.random()*.005, c*(j+.5), (a+b)/2), .007, 1)
            z += d
    if curb:
        z = first-pitch*math.ceil((first-z0)/pitch)+.9
        while z < z1:
            a, b = max(z, z0), min(z+pitch, z1); k = r.random()*.012
            if b-a > .05: box(.115+k, .070+k, b-a-.014, C_, None, T(xi-side*(.057+k/2), .035+k/2, (a+b)/2), .010, 2)
            z += pitch
def watch(far=False):
    r = rng(21); FARZ, NEAR = -104., 20.
    def stone(name, c, k=.03, rough=.82, v=.10):
        m = mat(name, c, rough, 0, .25); g = round(188*(1-v)); h = round(188*(1+v)); q = ramp(m, noise(m, .75, 4, .55), [(.28, '#%02x%02x%02x' % (g, g, g)), (.5, '#bcbcbc'), (.74, '#%02x%02x%02x' % (h, h, h))]); link(m, mixc(m, c, q, .55, 'OVERLAY'), bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, 2.4, 4, .55), k*.10), (noise(m, 30, 2, .5), k*.03)); return m
    V = bpy.data.materials.new('void'); V.use_nodes = True; e = node(V, 'ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); link(V, e.outputs[0], [n for n in V.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); ground(-900, 900, -900, 60, V, -9.); mesh([(-900, -30, -890), (900, -30, -890), (900, 400, -890), (-900, 400, -890)], [(0, 1, 2, 3)], V)
    # the road: large smooth flags whose joints one hardly sees, a little darker towards the player
    SL = [stone('flag%d' % i, c, .012, .82, .07) for i, c in enumerate(('#c7c5c7', '#c8c6c8', '#c5c3c6', '#c7c5c6', '#c5c3c6', '#c8c6c7'))]; [link(m, mixc(m, bsdf(m).inputs['Base Color'].links[0].from_socket, along(m, 'z', [(-14, '#ffffff'), (-2, '#fcfcfc'), (4, '#eeeeef'), (9, '#d9d9db'), (14, '#cacacd'), (20, '#bebec2')]), 1., 'MULTIPLY'), bsdf(m).inputs['Base Color']) for m in SL]
    BED = mat('bed', '#a5a2a6', .95); ground(-3.48, 4.05, -7.95, NEAR, BED, -.004); ground(-3.48, 2.26, FARZ, -7.95, BED, -.004); z = NEAR; j = 0
    while z > FARZ:
        d = .53 if r.random() < .6 else 1.06; x = -3.52-(1.04*.5 if j % 2 else 0)-r.random()*.06; X1 = 4.02 if z > -7.8 else 2.24
        while x < X1:
            w = 1.04
            while r.random() < .5: w += 1.04
            a, b = max(x, -3.48), min(x+w, X1); g = .0016+.003*r.random()**3
            if b-a > .03: box(b-a-g, .06, d-.0012-.003*r.random()**3, SL[int(r.integers(len(SL)))], None, T((a+b)/2, -.030+(r.random()-.5)*.0010, z-d/2), .002, 1)
            x += w
        z -= d; j += 1
    TOP = capped(stone('top', '#9a9899', .02, .8, .06), '#7b7c7b'); INL = stone('inl', '#64635f', .03, .85, .12); INR = stone('inr', '#3a4a4f', .03, .85, .12); DK = mat('gap', '#2c2a2c', .95); CB = stone('curb', '#9e9d9a', .02, .8, .05); CR = stone('curb2', '#5d636b', .02, .8, .05); BK = stone('back', '#8b8b89', .03, .85, .12)
    # the outer walls, the two low walls between the lanes (the right one is the edge of the world beyond the tower's nook), the back of the nook
    rampart(-3.44, -3.62, FARZ, NEAR, .75, (TOP, INL, DK, CB), r, -4.42, side=-1); rampart(3.97, 4.16, -8.06, NEAR, .75, (TOP, INR, DK, CR), r, -4.80, side=1)
    LOW = (TOP, INR, DK, CB); rampart(-2.04, -2.24, FARZ, -3.83, .40, LOW, r, -6.62, up=.085, side=-1, courses=3, curb=False, slant=.004); rampart(2.05, 2.21, -7.80, -3.83, .40, LOW, r, -99, up=0, side=1, courses=3, curb=False); rampart(2.09, 2.31, FARZ, -7.80, .44, LOW, r, -11.16, up=.12, side=1, courses=3, curb=False, slant=.015)
    for s_ in (-1, 1):          # their ends towards the player, four courses, and the side that faces away from the middle
        for j in range(4): box(.185 if j < 3 else .195, .094, .20, TOP, None, T(s_*2.13, .049+j*.1, -3.90), .010, 2)
        for j in range(3):
            z = FARZ if s_ < 0 else -7.8
            while z < -4.05: d = r.uniform(.9, 1.6); a, b = z, min(z+d, -4.02); box(.05, .092, b-a-.012, INL if s_ < 0 else BK, None, T(s_*2.195, .05+j*.1, (a+b)/2), .006, 1); z += d
    box(1.94, .10, .27, TOP, None, T(3.09, .525, -7.925), .014, 2); box(1.88, .48, .20, DK, None, T(3.09, .24, -7.93)); [box(w-.012, .222, .05, BK, None, T(x, .118+j*.235, -7.812), .008, 1) for j in (0, 1) for x, w in (((2.65, .90), (3.54, .88)) if j else ((2.41, .44), (3.07, .88), (3.74, .46)))]
def paving(rect, k, r):
    """the ground of the castle wall, painted in light as it falls on it (linear colours, k points per unit, x to the right and z down the page): square stones in rows on the square and in the field, small ones in the chutes, snow swept against the walls"""
    from burg import EDGE, LOW
    x0, x1, z0, z1 = rect; w, h = int((x1-x0)*k), int((z1-z0)*k); X = x0+(np.arange(w)+.5)/k; Z = z0+(np.arange(h)+.5)/k; col = lambda c: np.array(lin(c)[:3], np.float32); out = np.ones((h, w), np.float32)
    def stone(a, b, c, d, tone, joint, light, wob):
        """one stone from a to b and from c to d: its edges a little crooked, a dark joint round it and a light line along the inside"""
        i0, i1, j0, j1 = max(0, int((c-z0-.03)*k)), min(h, int((d-z0+.03)*k)+1), max(0, int((a-x0-.03)*k)), min(w, int((b-x0+.03)*k)+1)
        if i1 <= i0 or j1 <= j0: return
        x = X[None, j0:j1]; z = Z[i0:i1, None]; q = (r.random(4)*2-1)*wob; m = (z-(c+d)/2)/(d-c); n = (x-(a+b)/2)/(b-a); L, R_, U, D = x-(a+q[0]*m), (b+q[1]*m)-x, z-(c+q[2]*n), (d+q[3]*n)-z; e = np.minimum(np.minimum(L, R_), np.minimum(U, D)); t = np.minimum(L, U)
        v = tone*(1-joint*np.exp(-(np.maximum(e, 0)/.011)**2))*(1+light*np.exp(-((t-.026)/.011)**2)); inside = e > -.004; out[i0:i1, j0:j1] = np.where(inside, v, out[i0:i1, j0:j1])
    z = -.955+.932*math.floor((z0+.955)/.932)
    while z < z1:                                                      # the big ones: a whole row deep, or two of half the depth
        x = x0-r.random()
        while x < x1:
            if r.random() < .46: b = x+r.uniform(.56, .70); stone(x, b, z, z+.932, 1+r.normal()*.020, .15, .055, .035); x = b
            else:
                for _ in range(int(r.integers(1, 3))): b = x+r.uniform(.47, .60); m = z+.466+r.uniform(-.03, .03); stone(x, b, z, m, 1+r.normal()*.024, .13, .055, .03); stone(x, b, m, z+.932, 1+r.normal()*.024, .13, .055, .03); x = b
        z += .932
    n1 = noise2(h, w, (12, 10), 3, 3).astype(np.float32)-.5; n2 = noise2(h, w, (90, 75), 5, 2).astype(np.float32)-.5; XX, ZZ = X[None, :], Z[:, None]
    tone = out*(1+.10*n1); step = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((v-a)/(b-a), 0, 1))
    # brightest in front of the chutes, a shade darker towards the player, the sides and the far field
    dim = np.where(ZZ > EDGE, 1.03-.10*step(0, 5.5, ZZ)-.085*step(1.6, 4.6, abs(XX)), .97-.10*step(10.5, 14, -ZZ)-.10*step(14, 26, -ZZ)); A = (tone*dim)[..., None]*col('#c6c4d2')
    small = np.ones_like(out); keep = out; out = small; z = EDGE
    while z > -9.9:                                                    # the small ones
        x = -3.6-r.random()*.7
        while x < 4.5: b = x+r.uniform(.56, .80); stone(x, b, z-.372, z, 1+r.normal()*.026, .17, .03, .05); x = b
        z -= .372
    a, b = LOW[0][0], LOW[3][1]; road = (XX > a)*(XX < b)*(ZZ < EDGE)*(1-step(9.0, 9.7, -ZZ+.25*n2)); C = (out*(1+.12*n1+.05*n2))[..., None]*col('#a4a3b5'); A = A+(C-A)*road[..., None]
    # snow at the foot of the low walls: wider on their right side, where the wall keeps the sun away
    S = np.zeros_like(tone); f = 1+.9*n1
    for l, q in LOW: d = XX-q; S = np.maximum(S, np.where(d > 0, np.clip(1-d/(.60*f+.16*n2), 0, 1)**1.15, 0)*.95); d = l-XX; S = np.maximum(S, np.where(d > 0, np.clip(1-d/(.47*f+.16*n2), 0, 1)**1.25, 0)*.9)
    S = S*road; out_ = (XX < a)+(XX > b); d = ZZ-EDGE; S = np.maximum(S, np.where(d > 0, np.clip(1-d/(1.1+1.4*n1), 0, 1)**2*.30, 0)*out_); S = np.maximum(S, np.where((d > 0) & (d < .12+.10*n2), .9, 0)*out_)
    # drifts far out on both sides, for wide screens; behind the wall a little
    S = np.maximum(S, step(8.2, 12.6, abs(XX)+4.2*n1+1.2*n2-.18*np.maximum(ZZ, 0))*.96*(ZZ > EDGE)); S = np.maximum(S, np.clip(1-(-9.6-ZZ)/(1.6+2*n1), 0, 1)**1.6*.5*(ZZ < -9.6)*((XX < -.7)+(XX > .8))); S = np.clip(S, 0, 1)[..., None]
    A = A+(col('#e9edfa')*(1+.05*n1[..., None])-A)*S; seam = np.exp(-((ZZ-EDGE)/.012)**2)*(XX > a)*(XX < b); return (A*(1-.22*seam[..., None])).astype(np.float32)
def burg(far=False):
    """a square before a castle wall: three chutes between low walls run over a dark pit to two gates and to the open mouth between them; behind the wall the wide field. Snow lies on every wall. Lengths as in the eleventh map of site/shooter.html"""
    from burg import EDGE, LOW, cushion
    r = rng(5); AREA = (-27, 27, -34, 9); ZF, ZB, PZ0, PZ1 = -8.72, -9.62, -8.47, -2.06; F = mat('floor', '#c6c4d2', .95, 0, .08); link(F, laid(F, 'paving', paving(AREA, 100, r), AREA), bsdf(F).inputs['Base Color']); bumpy(F, (noise(F, 30, 2, .5), .003))
    ground(-60, 60, EDGE, 40, F, 0); ground(LOW[0][0]-.01, LOW[3][1]+.01, -9.9, EDGE, F, 0); ground(-60, 60, -90, -9.0, F, -.001)
    SN = mat('snow', '#e8ecfa', .95, 0, .08); bumpy(SN, (noise(SN, 5, 3, .5), .010), (noise(SN, 26, 2, .5), .002))
    def stone(name, c, k=.10): m = mat(name, c, .9, 0, .15); q = ramp(m, noise(m, 2.1, 4, .6), [(.3, '#%02x%02x%02x' % tuple(int(255*max(0, 1-k*1.2)) for _ in range(3))), (.7, '#ffffff')]); link(m, mixc(m, c, q, 1., 'MULTIPLY'), bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, 7, 4, .55), .010), (noise(m, 34, 2, .5), .003)); return m
    BR = [stone('brick%d' % i, c) for i, c in enumerate(('#9a9cba', '#a1a3c0', '#9395b2', '#8d90aa'))]; LO = [stone('low%d' % i, c) for i, c in enumerate(('#8a8ca3', '#83869c'))]; JO = stone('joint', '#8083a0'); PI = stone('pillar', '#9d9fbe', .06); CO = stone('cornice', '#a7a9c7', .06)
    def block(x0, x1, y0, y1, z0, z1, m, bev=.018): box(x1-x0, y1-y0, z1-z0, m, None, T((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)@R('y', (r.random()-.5)*.5), bev, 2)
    def snow(x0, x1, y, z0, z1, h, k, **q): cushion(x1-x0, z1-z0, h, SN, None, T((x0+x1)/2, y, (z0+z1)/2), seed=k, **q)
    # the pit: its far side goes down into the dark
    D = bpy.data.materials.new('deep'); D.use_nodes = True; e = node(D, 'ShaderNodeEmission'); c = along(D, 'y', [(-9, '#2b2d3c'), (-5.5, '#292b39'), (-3.9, '#282736'), (-2.6, '#313242'), (-1.9, '#3c3d4f'), (-1.0, '#4b4d61'), (-.45, '#595b72'), (-.12, '#6d7089'), (0, '#7a7d96')])
    link(D, mixc(D, c, ramp(D, noise(D, .8, 4, .6), [(.3, '#e2e2e6'), (.7, '#ffffff')]), 1., 'MULTIPLY'), e.inputs[0]); link(D, e.outputs[0], [n for n in D.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0]); [mesh([(a, -9, PZ0-.03), (b, -9, PZ0-.03), (b, .0, PZ0-.03), (a, .0, PZ0-.03)], [(0, 1, 2, 3)], D) for a, b in ((-60, LOW[0][0]), (LOW[3][1], 60))]
    # the low walls: blocks of about a unit, each under snow of its own; two courses show at their front ends
    for a, b in LOW:
        z = EDGE; box(b-a-.03, .30, EDGE-ZF, BR[0], None, T((a+b)/2, .135, (EDGE+ZF)/2-.02), .01, 1)
        while z > ZF+.02:
            q = max(ZF-.04, z-r.uniform(.86, .98)); q = ZF-.04 if q-ZF < .3 else q; k = int(r.integers(1 << 20)); block(a+.008, b-.008, 0, .145, q+.008, z-.008, BR[k % 3]); block(a, b, .15, .29, q+.008, z-.004, BR[(k+1) % 3]); snow(a+.004, b-.004, .275+r.uniform(-.006, .008), q+.012, z-.006, .115, k, r=.045, over=.012, drip=(.012, .022), wave=.24, soft=.055, lump=.006, step=.045); z = q
        snow(a-.02, b+.02, -.01, EDGE-.05, EDGE+.075, .05, 7, r=.03, over=.01, drip=(0, 0), soft=.04, step=.05)
    # the wall along the front of the pit, and the ledge at its far side
    for a, b in ((-26, LOW[0][0]), (LOW[3][1], 26)):
        for y0, y1, L in ((0, .145, 1.25), (.15, .295, 1.05)):
            x = b if a < 0 else a; s = -1 if a < 0 else 1
            while a <= x <= b and abs(x) < 25.9: q = x+s*L*r.uniform(.75, 1.2); block(min(x, q)+.007, max(x, q)-.007, y0, y1, PZ1+.02, EDGE-(.012 if y0 else 0), BR[int(r.integers(3))]); x = q
        x = b if a < 0 else a
        while a <= x <= b and abs(x) < 25.9: q = x+s*r.uniform(1.0, 1.7); k = int(r.integers(1 << 20)); snow(min(x, q)+.005, max(x, q)-.005, .28+r.uniform(-.008, .012), PZ1, EDGE-.006, .115, k, r=.05, over=.014, drip=(.012, .026), wave=.30, soft=.06, lump=.007, step=.05); x = q
        box(b-a, .4, .08, BR[3], None, T((a+b)/2, -.2, ZF+.04)); x = b if a < 0 else a
        while a <= x <= b and abs(x) < 25.9: q = x+s*r.uniform(1.4, 2.6); k = int(r.integers(1 << 20)); snow(min(x, q)-.01, max(x, q)+.01, -.03, ZF-.02, PZ0-.02, .10+r.uniform(-.01, .02), k, r=.05, over=.02, drip=(.03, .06), wave=.42, soft=.08, lump=.01, step=.05); x = q
    D2 = bpy.data.materials.new('deep2'); D2.use_nodes = True; e = node(D2, 'ShaderNodeEmission'); link(D2, along(D2, 'y', [(-9, '#2d2f3f'), (-5.5, '#2d2f3f'), (-3.9, '#2e2e3f'), (-1.9, '#494b60'), (-1.0, '#5c5f76'), (-.30, '#74778f'), (0, '#8a8da8')]), e.inputs[0]); link(D2, e.outputs[0], [n for n in D2.node_tree.nodes if n.type == 'OUTPUT_MATERIAL'][0].inputs[0])
    for k in range(1, 7):
        for x in (-3.36-3.35*k, 4.18+3.35*k): mesh([(x-.24, -9, PZ0+.04), (x+.24, -9, PZ0+.04), (x+.24, -.02, PZ0+.04), (x-.24, -.02, PZ0+.04)], [(0, 1, 2, 3)], D2); snow(x-.27, x+.27, -.05, PZ0-.10, PZ0+.10, .16, k*7+(x > 0), r=.05, over=.02, drip=(.03, .04), wave=.2, soft=.08, lump=.01, step=.05)
    for k in range(34):
        s = -1 if r.random() < .5 else 1; x = s*(10.2+13*r.random()**1.3); z = -1.2+9.5*r.random(); q = r.uniform(.7, 1.9); w = q*r.uniform(1., 1.7); snow(x-w/2, x+w/2, -.04, z-q/2, z+q/2, r.uniform(.12, .30), k, r=q*.42, over=0., drip=(0, 0), soft=.30, lump=.03, step=.12)
    # the pillars at the ends of the low walls and further out, and what stands between them: bricks outside, over the gates only a beam (the game hangs the boards under it)
    mids = [(a+b)/2+(.01 if a < 0 else -.005) for a, b in LOW]; pil = sorted(mids+[mids[0]-3.35*k for k in range(1, 7)]+[mids[3]+3.35*k for k in range(1, 7)])
    for x in pil: k = int(r.integers(1 << 20)); block(x-.19, x+.19, 0, 1.17, ZB, ZF, PI, .015); block(x-.23, x+.23, 1.17, 1.50, -9.0, ZF+.03, CO, .02); snow(x-.235, x+.235, 1.49, -8.985, ZF+.035, .19, k, r=.07, over=.018, drip=(.03, .045), wave=.2, soft=.09, lump=.012, step=.04)
    for a, b in zip(pil, pil[1:]):
        if mids[1]-.01 < a < mids[1]+.01: continue
        gate = abs(a-mids[0]) < .01 or abs(a-mids[2]) < .01; k = int(r.integers(1 << 20))
        if gate: block(a+.18, b-.18, 1.05, 1.32, -9.25, -8.95, CO, .012); snow(a+.17, b-.17, 1.30, -9.26, -8.93, .13, k, r=.05, over=.02, drip=(.02, .045), wave=.55, soft=.08, lump=.010, step=.05); continue
        for j in range(4):
            x = a+.1-r.random()*.8; y0, y1 = j*.293+.004, (j+1)*.293-.004
            while x < b-.15: q = x+r.uniform(.62, 1.05); l, h = max(x, a+.15), min(q, b-.15); l < h-.05 and block(l+.005, h-.005, y0, y1, ZB, ZF-.02-r.random()*.02, (LO if j == 0 else BR)[int(r.integers(2 if j == 0 else 3))], .016); x = q
        x = a+.15
        while x < b-.2:
            q = min(b-.15, x+r.uniform(.9, 1.7)); q = b-.15 if b-.15-q < .5 else q; up = r.choice([0, 0, .09, -.07]); block(x+.004, q-.004, 1.175, 1.45+up, -9.02, ZF-.01, BR[int(r.integers(3))], .02); snow(x+.002, q-.002, 1.44+up, -9.03, ZF+.005, .14, int(r.integers(1 << 20)), r=.06, over=.02, drip=(.03, .05), wave=.34, soft=.085, lump=.012, step=.05); x = q
        box(b-a, 1.3, .3, JO, None, T((a+b)/2, .65, ZF-.048-.15))
def hedge(far=False):
    """a garden: pale paving between stone railings, two fences that part it into three lanes, the pond on both sides and the dark garden behind it. The hedges themselves are not in the picture, the game draws them bite by bite. Lengths as in the twelfth map of site/shooter.html"""
    import hedge as G
    r = rng(8); AREA = (-10.6, 10.6, -46, 9.6); F = mat('floor', '#c6c4d2', .9, 0, .12); v, up = G.paving(AREA, 92, joint=.075, light=.05); h, w = v.shape; n1 = noise2(h, w, (30, 12), 3, 3).astype(np.float32)-.5; n2 = noise2(h, w, (260, 100), 5, 2).astype(np.float32)-.5; v = v*(1+.10*n1+.05*n2); link(F, laid(F, 'paving', v[..., None]*np.float32(lin('#bbb9c0')[:3]), AREA), bsdf(F).inputs['Base Color']); bumpy(F, (laid(F, 'joints', up, AREA), .0035), (noise(F, 34, 2, .5), .002))
    S, T_, L, W = G.SIDE, G.TURN, G.LEAN, G.WIDE; zw = T_-(W-S)/L; rim = [(S, 9.6), (S, T_), (W, zw), (W, -46)]; inner = [(x+.02, z) for x, z in rim]
    mesh([(k*x, 0, z) for k in (-1, 1) for x, z in inner], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], F, None, None, None, 'floor')
    ST = [G.stone('stone%d' % i, c) for i, c in enumerate(('#959399', '#8d8b92', '#9b999d'))]; EDGE = G.stone('edge', '#77757a')
    for k in (-1, 1):
        G.railing([(k*x, z) for x, z in rim], .49, .165, ST, r, first=.155, cap=.225, post=.165); G.railing([(k*G.FENCE, -1.24), (k*G.FENCE, -5.56)], .50, .135, ST, r, pitch=1.44, first=0, cap=.21, post=.15)
        for a, b in zip(rim, rim[1:]): mesh([(k*(a[0]+.10), -.02, a[1]), (k*(b[0]+.10), -.02, b[1]), (k*(b[0]+.10), -2.4, b[1]), (k*(a[0]+.10), -2.4, a[1])], [(0, 1, 2, 3)], EDGE)
    # the pond, and the garden on its far side: a clipped hedge along the bank, paths and lawns, all in the dark
    PO = mat('pond', '#1b2f33', .16, 0, .30); bumpy(PO, (noise(PO, 1.7, 3, .5), .010)); ground(-60, 60, -6.6, 40, PO, -.62); PA = mat('path', '#2b2a30', .9, 0, .1); q = ramp(PA, noise(PA, .9, 4, .6), [(.3, '#25242a'), (.7, '#323138')]); link(PA, q, bsdf(PA).inputs['Base Color']); ground(-70, 70, -90, -6.5, PA, -.08); CU = G.stone('curb', '#3a393f'); GR = G.foliage('grass', '#16210a', '#26380f', '#3a4d16', .8, .05); SO = mat('soil', '#18220b', .95, 0, .02); LE = G.foliage('dark', '#141f0c', '#22350f', '#394f1b', .7, .1); DK = mat('dark core', '#0d1508', .95, 0, .02); LI = mat('lily', '#4c6a2c', .55, 0, .3); LI2 = mat('lily2', '#3a5626', .55, 0, .3); BL = mat('blossom', '#c9a9b4', .6, 0, .2)
    def bed(x0, x1, z0, z1, y, h_, m, n, size):
        b = (x0, x1, y, y+h_, z0, z1); box(x1-x0-.04, h_-.05, z1-z0-.04, SO if m is GR else DK, None, T((x0+x1)/2, y+(h_-.05)/2, (z0+z1)/2)); p, o = G.skin_of(n, r, b, 1., 'tflr' if h_ > .2 else 't'); d, u = G.dress(p, o, r, .9 if m is GR else .5, .5); G.leaves(p, d, u, r.uniform(*size, n), np.clip(r.normal(.45, .25, n), 0, 1), m, 'bed')
    for k in (-1, 1):
        x0 = 3.72; bed(min(k*x0, k*24), max(k*x0, k*24), -7.25, -6.55, -.62, .92, LE, 26000, (.05, .11))
        for i in range(4):
            for j in range(4):
                z1 = -8.6-j*7.4; z0 = z1-5.6; a = 5.6+(max(0, T_-z0)*L if j < 2 else max(0, W-S)+.2)+i*7.6; b = a+6.0
                if a > 34: continue
                x_ = sorted((k*a, k*b)); bed(x_[0], x_[1], z0, z1, -.08, .10, GR, 7000, (.05, .10))
                for q0, q1, y0, y1 in ((x_[0]-.12, x_[1]+.12, z1, z1+.12), (x_[0]-.12, x_[1]+.12, z0-.12, z0), (x_[0]-.12, x_[0], z0, z1), (x_[1], x_[1]+.12, z0, z1)): box(q1-q0, .14, y1-y0, CU, None, T((q0+q1)/2, -.01, (y0+y1)/2), .015, 2)
                bed(x_[0]+.5, x_[1]-.5, z1-1.0, z1-.5, .0, .42, LE, 5000, (.05, .10)); c = ((x_[0]+x_[1])/2, z0+2.3); n = 2600; t, u = r.random(n)*6.283, r.random(n)**.8; R0 = .75; p = np.stack([c[0]+np.cos(t)*R0*(1-u), 2.0*u, c[1]+np.sin(t)*R0*(1-u)], 1); o = np.stack([np.cos(t), np.full(n, .4), np.sin(t)], 1); o /= np.linalg.norm(o, axis=1)[:, None]; cyl(R0*.96, .02, 1.95, DK, None, T(c[0], 0, c[1]), 20); d, u_ = G.dress(p, o, r, .5, .5); G.leaves(p, d, u_, r.uniform(.06, .11, n), np.clip(r.normal(.45, .25, n), 0, 1), LE, 'cone')
        for i in range(46):
            u = r.random(); x = k*(4.0+18*r.random()**1.25); z = -6.2+(1.8 if u < .62 else 12.)*r.random()**1.5; s = r.uniform(.09, .24)
            if u >= .62 and abs(x) < 6.5: continue
            for _ in range(int(r.integers(1, 4))): G.lily(x+r.normal()*.30, z+r.normal()*.22, s*r.uniform(.6, 1.1), LI if r.random() < .6 else LI2, r, -.62)
            if r.random() < .22: a = np.linspace(0, 6.283, 9)[:-1]; p = np.stack([np.full(8, x), np.full(8, -.59), np.full(8, z)], 1); G.leaves(p, np.stack([np.cos(a), np.full(8, .7), np.sin(a)], 1), np.stack([-np.cos(a), np.full(8, .5), -np.sin(a)], 1), .10, np.full(8, .9), BL, 'blossom')
def ring(far=False):
    """a round garden plaza at night: a narrow road comes in from the top, the cannon's lane leaves at the bottom, clipped hedges and stone railings all round, dark water. Wheat stands on its left half (the game draws it). Lengths as in the fourteenth map of site/shooter.html"""
    import hedge as G
    r = rng(14); CZ, R0, TW, BW = -5.3, 3.66, 1.42, 2.12
    AREA = (-4.2, 4.2, -46, 9.6); F = mat('floor', '#b9bac6', .9, 0, .12); v, up = G.paving(AREA, 110, joint=.07, light=.05); h, w = v.shape; n1 = noise2(h, w, (30, 12), 3, 3).astype(np.float32)-.5; v = v*(1+.10*n1); link(F, laid(F, 'paving', v[..., None]*np.float32(lin('#b7b8c2')[:3]), AREA), bsdf(F).inputs['Base Color']); bumpy(F, (laid(F, 'joints', up, AREA), .0035), (noise(F, 34, 2, .5), .002))
    a0 = math.asin(BW/R0); a1 = math.asin(TW/R0)   # angles from "down the page" / "up the page"
    arc = [(R0*math.sin(t), CZ+R0*math.cos(t)) for t in np.linspace(a0, math.pi-a1, 40)]
    right = [(BW, 9.6)]+arc+[(TW, -46)]
    outline = right+[(-x, z) for x, z in right[::-1]]
    patch(outline, F, 0.)
    ST = [G.stone('stone%d' % i, c) for i, c in enumerate(('#8b8788', '#827e80', '#949092'))]; EDGE = mat('edge', '#020509', 1., 0, 0)
    LE = G.foliage('hedge', '#0f5a22', '#2b9040', '#74c86c', .5, .2); LB = G.foliage('bush', '#1a6a1e', '#4cab3a', '#a2dc6c', .5, .2); DK = mat('dark core', '#06200e', .95, 0, .02); PY = mat('pyramid', '#9b9697', .85, 0, .2)
    def tip(x, z, y, s, h): mesh([(x-s, y, z-s), (x+s, y, z-s), (x+s, y, z+s), (x-s, y, z+s), (x, y+h, z)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], PY)   # a little roof on a post
    def green(line, off, wide, high, per=1500, size=(.050, .095), y=0.):
        at, L = walk(line); n = int(per*L); s = r.random(n)*L
        p = np.array([at(t) for t in s]); d = np.array([at(min(L, t+.05))-at(max(0, t-.05)) for t in s]); d /= np.linalg.norm(d, axis=1)[:, None]; nx = np.stack([d[:, 1], -d[:, 0]], 1)*off
        q = r.random(n)*(2*high+wide); up = np.minimum(q, high); ac = np.clip(q-high, 0, wide); up = np.where(q > high+wide, 2*high+wide-q, up)      # up one side, over the top, down the other
        sd = np.clip((ac/wide-.5)*2, -1, 1); P = np.stack([p[:, 0]+nx[:, 0]*ac, y+up-.25*high*np.abs(sd)**6*(up > high*.99), p[:, 1]+nx[:, 1]*ac], 1)
        flat = (up > high*.99)*(1-.7*np.abs(sd)**4); N = np.stack([nx[:, 0]*sd*(1-flat), flat+.12, nx[:, 1]*sd*(1-flat)], 1); N /= np.linalg.norm(N, axis=1)[:, None]
        dd, uu = G.dress(P, N, r, .6, .55); G.leaves(P, dd, uu, r.uniform(*size, n), np.clip(r.normal(.5, .24, n), 0, 1), LE, 'hedge')
        m = int(L/.12)+1
        for i in range(m):
            t = L*(i+.5)/m; a = at(t); b = at(min(L, t+.05))-at(max(0, t-.05)); b /= np.linalg.norm(b); o = np.array([b[1], -b[0]])*off*wide*.5; box(wide*.55, high*.7, .16, DK, None, T(a[0]+o[0], y+high*.35, a[1]+o[1])@R('y', math.degrees(math.atan2(b[0], b[1]))), .04, 2)
    for k in (-1, 1):
        rim = [(k*x, z) for x, z in right]
        inner = [(k*(x+.09*(1 if abs(x) > 0 else 0)), z) for x, z in right]
        # which side of the line is outside: to the right of the way it runs on the right half
        G.railing(inner, .42, .10, ST, r, pitch=1.1, first=.2, cap=.17, post=.12)
        off = 1 if k > 0 else -1
        e = [(x+k*.17, z) for x, z in rim]; probe = np.array([e[0][1], 0])
        d0 = np.array(e[1])-np.array(e[0]); n0 = np.array([d0[1], -d0[0]]); off = 1 if n0[0]*k > 0 else -1
        green(e, off, .40, .52)
        at, L = walk(inner)
        for i in range(int(L/1.1)+1): x, z = at(.2+i*1.1); tip(x, z, .515, .085, .085)
        for a, b in zip(e, e[1:]): mesh([(a[0]+k*.40, .0, a[1]), (b[0]+k*.40, .0, b[1]), (b[0]+k*.40, -2.4, b[1]), (a[0]+k*.40, -2.4, a[1])], [(0, 1, 2, 3)], EDGE)
        for z in (-2.36,): box(.24, .58, .24, ST[0], None, T(k*(BW+.02), .29, z), .03, 3); box(.32, .08, .32, ST[1], None, T(k*(BW+.02), .61, z), .02, 2); tip(k*(BW+.02), z, .65, .135, .11)
    # the middle: a clipped round bush in a stone ring, a low hedge round that
    circle = lambda rr: [(rr*math.cos(t), -5.0+rr*math.sin(t)) for t in np.linspace(0, 2*math.pi, 60)]
    G.railing(circle(.70), .22, .11, ST, r, pitch=9, first=0, cap=.12, post=.09)
    green(circle(.86), 1, .30, .28, 2000, (.045, .085))
    n = 5200; u = r.random(n)*2*math.pi; c = r.random(n)*1.25-.25; s = np.sqrt(np.maximum(0, 1-c*c)); N = np.stack([s*np.cos(u), c, s*np.sin(u)], 1); P = N*np.array([.53, .58, .53])+np.array([0, .25, -5.0]); ball(.46, DK, None, T(0, .25, -5.0)); d, u_ = G.dress(P, N, r, .45, .45); G.leaves(P, d, u_, r.uniform(.085, .145, n), np.clip(r.normal(.55, .22, n), 0, 1), LB, 'bush', 1.25)
    G.railing([(0, -3.86), (0, -1.75)], .30, .10, ST, r, pitch=2.1, first=0, cap=.18, post=.13)
    # the water is nearly black before us and a deep blue far away, with faint ripples
    PO = mat('pond', '#000000', 1., 0, .0); w = along(PO, 'z', [(-46, '#0c3c68'), (-22, '#0a3056'), (-10, '#07223f'), (-2, '#03122a'), (6, '#00040f')]); k = ramp(PO, noise(PO, .22, 4, .6), [(.35, '#5a5a5a'), (.65, '#ffffff')]); g = node(PO, 'ShaderNodeNewGeometry'); v = node(PO, 'ShaderNodeMapping'); v.inputs['Scale'].default_value = (1.1, 4.2, 1); link(PO, g.outputs['Position'], v.inputs[0]); n = node(PO, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.0; n.inputs['Detail'].default_value = 4; link(PO, v.outputs[0], n.inputs['Vector']); q = ramp(PO, n.outputs[0], [(.40, '#a8a8a8'), (.56, '#c4c4c4'), (.70, '#ffffff')])
    link(PO, mixc(PO, mixc(PO, w, k, 1., 'MULTIPLY'), q, 1., 'MULTIPLY'), bsdf(PO).inputs['Emission Color']); bsdf(PO).inputs['Emission Strength'].default_value = 1.; ground(-60, 60, -90, 40, PO, -.9)
def nightfall(): world('#b4c2f0', .55, .45); sun((.54, -1, -.45), 2.5, 4, '#fff1dc')
def noon(): world('#cdd8f2', .78, .4); sun((.54, -1, -.45), 2.78, 4, '#fff3df')
MAPS = dict(sand=sand, cliff=cliff, snow=snow, siege=siege, fork=fork, keg=keg, watch=watch, burg=burg, hedge=hedge, ring=ring); LIGHT = dict(ring=nightfall, hedge=noon, burg=frost, snow=winter, siege=gorge, fork=desert, keg=vault, watch=dusk)
if __name__ == '__main__':
    name, cut, out, *r = args(); name, _, far = name.partition('-'); px = float(r[0]) if r else 1000; s = reset(int(r[1]) if len(r) > 1 else 40); LIGHT.get(name, daylight)(); MAPS[name](*([far] if far else [])); view(CAM[name], cut, px); render(out)
