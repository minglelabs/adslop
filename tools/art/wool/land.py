"""The ground of the dragon game's three newer boards, lit in Cycles and seen by the game's own camera:
  blender -b --factory-startup -P land.py -- <roads.json> <plots.npz> <what>:<cut>:<out.png>:<picture points per unit>:<samples> ...
what: hill, sea, sand, firs, den; cut: tall, wide, firs, den. knit.py's cloth.png lies beside roads.json. Several pictures come from one run, because this Mac lets only one Blender run at a time.
firs = only the hill's four trees on nothing, in the place they have in the hill's picture, den = the stones the dragon comes out of in the desert; the game lays them over the rope. Axes are the game's: x right, y up, z towards the viewer,
one Blender unit is one unit of the game. A cut is a window [x0, x1, y0, y1] in the ad's 360 x 640 frame; site/wool.html (LAND) has the same numbers."""
import sys, os, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'cannon'), os.path.join(H, '..')]
from kit import *
CUT = dict(tall=(-6, 366, -124, 764), wide=(-560, 920, -20, 660), firs=(20, 340, 145, 305), den=(-134, 0, 60, 194))
def view(cam, cut, px):
    C, s, c = cam; x0, x1, y0, y1 = CUT[cut]; w = x1-x0; d = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', d); S_ = bpy.context.scene; S_.collection.objects.link(o)
    d.sensor_fit = 'HORIZONTAL'; d.angle = 2*math.atan(w/2/C); d.shift_x = ((x0+x1)/2-180)/w; d.shift_y = -((y0+y1)/2-320)/w; d.clip_start = 5; d.clip_end = 9000
    look(o, (0, 0, 0), (0, C*s, C*c)); S_.camera = o; S_.render.resolution_x = round(w*px); S_.render.resolution_y = round((y1-y0)*px); S_.render.resolution_percentage = 100
class Eye:
    def __init__(s, cam): s.C, s.s, s.c = cam
    def ground(s, fx, fy, y=0.): dy = fy-320; z = (dy*(s.C-y*s.s)+s.C*y*s.c)/(s.C*s.s+dy*s.c); return (fx-180)*(s.C-y*s.s-z*s.c)/s.C, z
    def tall(s, z, ty): return (z*s.s*s.C-(ty-320)*(s.C-z*s.c))/(s.c*s.C-(ty-320)*s.s)      # the height that reaches line ty of the frame, standing at z
    def scale(s, z): return s.C/(s.C-z*s.c)
def inside(p, poly):
    x, z = p[:, 0], p[:, 1]; r = np.zeros(len(p), bool); q = np.roll(poly, -1, 0)
    for (ax, az), (bx, bz) in zip(poly, q):
        if az != bz: r ^= ((az > z) != (bz > z)) & (x < (bx-ax)*(z-az)/(bz-az)+ax)
    return r
def flat(poly, y, m, name='flat'):
    from mathutils.geometry import tessellate_polygon
    l = [Vector((x, z, 0)) for x, z in poly]; return up(mesh([(x, y, z) for x, z in poly], tessellate_polygon([l]), m, name=name))
def up(o):
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for f in b.faces:
        if f.normal.z < 0: f.normal_flip()
    b.to_mesh(o.data); b.free(); return o
def curb(poly, prof, m, name='curb'):
    """a profile [(inwards, height)] carried round a closed outline"""
    p = np.asarray(poly, float); a = .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1)-np.roll(p[:, 0], -1)*p[:, 1]); s = 1 if a > 0 else -1; e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1)[:, None]+1e-9; n = np.stack([-e[:, 1], e[:, 0]], 1)*s; k = np.roll(n, 1, 0)+n; k /= np.maximum(np.linalg.norm(k, axis=1)[:, None], .4); k *= (1/np.maximum((k*n).sum(1), .6))[:, None]; N = len(p); v = []
    for d, y in prof: q = p+k*d; v += [(x, y, z) for x, z in q]
    return mesh(v, [(i*N+j, i*N+(j+1) % N, (i+1)*N+(j+1) % N, (i+1)*N+j) for i in range(len(prof)-1) for j in range(N)], m, smooth=60, name=name)
def noise(m, scale, detail=3, rough=.5, squash=(1, 1, 1)):
    n = node(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough; g = node(m, 'ShaderNodeNewGeometry'); v = node(m, 'ShaderNodeVectorMath', operation='MULTIPLY'); v.inputs[1].default_value = squash; link(m, g.outputs['Position'], v.inputs[0]); link(m, v.outputs[0], n.inputs['Vector']); return n.outputs[0]
def ramp(m, v, stops):
    r = node(m, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = lin(c)
    link(m, v, r.inputs[0]); return r.outputs[0]
def mixc(m, a, b, k, mode='MIX'):
    n = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type=mode); q = [i for i in n.inputs if i.enabled]
    if isinstance(k, (int, float)): q[0].default_value = k
    else: link(m, k, q[0])
    for s, v in ((q[1], a), (q[2], b)):
        if isinstance(v, str): s.default_value = lin(v)
        else: link(m, v, s)
    return [o for o in n.outputs if o.enabled][0]
def math_(m, op, a, b=None, c=None):
    n = node(m, 'ShaderNodeMath', operation=op)
    for i, v in enumerate((a, b, c)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: link(m, v, n.inputs[i])
    return n.outputs[0]
def attr(m, name): return node(m, 'ShaderNodeAttribute', attribute_name=name).outputs['Fac']
def paint(o, name, vals): a = o.data.attributes.new(name, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(vals, np.float32)); return o
def clone(o, M):
    q = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(q); q.matrix_world = M; q.visible_shadow = o.visible_shadow; q.visible_diffuse = o.visible_diffuse; return q
def rounded(w, h, r, n=6):
    o = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n+1): a = math.radians(a0+90*i/n); o.append((cx+r*math.cos(a), cz+r*math.sin(a)))
    return o
# ---- the hill
FIRS = [(51, 248.5, 190, 41), (174.5, 204, 153, 36), (250.5, 245, 189, 37), (307, 288.5, 226, 47), (-7, 359, 283, 50)]     # foot x, foot y, tip y, width, all in the frame
ROCKS = [(19, 23, 118, 60), (61, 32, 76, 34), (14, 76, 130, 46), (10, 137, 192, 36), (3, 226, 246, 13), (0, 252, 266, 12), (298, 33, 72, 27), (340, 14, 96, 48), (346, 56, 113, 44), (353, 117, 165, 34), (329, 179, 207, 17), (358, 170, 225, 22), (366, 243, 262, 12)]   # top x, y, foot y, half width at the top
def tuft(r, m, n=15, wide=5.2, k=1.):
    v, f, t = [], [], []
    for _ in range(n):
        x, z = r.normal(0, wide*.5), r.normal(0, wide*.42); h = r.uniform(7.5, 15.5)*k; w = r.uniform(.55, .95)*k; a = r.uniform(0, 2*math.pi); l = r.uniform(.1, .55)*h; dx, dz = math.cos(a)*l, math.sin(a)*l*.7; yaw = r.uniform(-.7, .7); cx, cz = math.cos(yaw)*w, math.sin(yaw)*w; b = len(v)
        for q in (0, .35, .7, 1):
            px, pz, py = x+dx*q*q, z+dz*q*q, h*(q-.12*q*q*l/h); ww = 1-q**1.7
            v += [(px-cx*ww, py, pz-cz*ww), (px+cx*ww, py, pz+cz*ww)] if q < 1 else [(px, py, pz)]; t += [q, q] if q < 1 else [1]
        f += [(b, b+1, b+3, b+2), (b+2, b+3, b+5, b+4), (b+4, b+5, b+6)]
    return paint(mesh(v, f, m, smooth=180, name='tuft'), 't', t)
def rock(x, z, r, h, m, cap, g, seg=44):
    """a brown column that stands on a wide foot, with a flat green top; the edge of the top is broken in a few places"""
    A = np.linspace(0, 2*math.pi, seg, endpoint=False); p1, p2, p3 = g.uniform(0, 6.3, 3); lob = 1+.11*np.sin(A*2+p1)+.075*np.sin(A*3+p2)+.045*np.sin(A*7+p3); rib = np.abs(np.sin(A*4.5+p1))**.8*.060-.03   # rounded pillars with creases between them
    ys = [0, .05, .16, .38, .66, .88, 1.]; wd = [1.42, 1.27, 1.13, 1.04, .99, .97, .985]; v = []; H = min(h, r*4)
    for y, w in zip(ys, wd): j = 1+rib*(.4+.9*(1-abs(y-.45)))+g.normal(0, .008, seg); v += [(x+r*w*l*q*math.cos(a), h*y, z+r*w*l*q*math.sin(a)*.8) for a, l, q in zip(A, lob, j)]
    f = [(i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j) for i in range(len(ys)-1) for j in range(seg)]; mesh(v, f, m, smooth=60, name='rock')
    top = 1.015*lob*(1+g.normal(0, .006, seg)); hang = (.018+.022*np.abs(np.sin(A*5.5+p2))**3+np.where(g.random(seg) < .16, g.uniform(.03, .07, seg), 0))*H*.55; v = [(x, h+r*.03, z)]
    for w, dy in ((.55, r*.03), (.9, r*.02), (.985, r*.004)): v += [(x+r*w*l*math.cos(a), h+dy, z+r*w*l*math.sin(a)*.8) for a, l in zip(A, top)]
    v += [(x+r*1.0*l*math.cos(a), h-q, z+r*1.0*l*math.sin(a)*.8) for a, l, q in zip(A, top, hang)]
    f = [(0, 1+(j+1) % seg, 1+j) for j in range(seg)]+[(1+i*seg+j, 1+i*seg+(j+1) % seg, 1+(i+1)*seg+(j+1) % seg, 1+(i+1)*seg+j) for i in range(3) for j in range(seg)]; fixed(mesh(v, f, cap, smooth=40, name='cap'))
def fixed(o): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def fir(x, z, h, w, ms, g):
    """five skirts of flat fronds with dark gaps between them round a dark cone, and a pale tip"""
    dark, frond, tip = ms; e = [lathe([(w*.36, h*.03), (w*.30, h*.4), (w*.12, h*.8), (0, h*.95)], dark, None, T(x, 0, z), 20)]
    for k in range(5):
        y1 = h*(.315+.152*k); drop = h*(.262-.014*k); R1 = w*(.505-.080*k); R0 = R1*.40; n = 13-k; a0 = g.uniform(0, 1)
        for i in range(n):
            a = (i+a0+g.uniform(-.08, .08))/n*2*math.pi; half = math.pi/n*g.uniform(.86, .96); L = g.uniform(.95, 1.06); v = []; t = []
            for q in (0, .3, .62, .9, 1.):
                rr = R0+(R1*L-R0)*q; yy = y1-drop*(q**1.35)+(.012*h if q == 1 else 0); s = half*(.96 if q < .95 else .80)
                for u in (-1, -.36, .36, 1): b = a+s*u; bulge = .018*h*(1-u*u)*(1-.4*q); v.append((x+rr*math.cos(b), yy+bulge+(0 if q < 1 or abs(u) > .5 else -.012*h), z+rr*math.sin(b))); t.append(q)
            f = [(i_*4+j, i_*4+j+1, i_*4+j+5, i_*4+j+4) for i_ in range(4) for j in range(3)]; o = paint(up(mesh(v, f, frond, smooth=60, name='frond')), 't', t); solid(o, h*.012, -1); o['tone'] = float(g.uniform(0, 1)); e.append(o)
    e.append(lathe([(w*.150, h*.865), (w*.158, h*.875), (w*.095, h*.955), (w*.03, h*1.02), (0, h*1.045)], tip, None, T(x, 0, z), 18, wave=lambda a, t: 1+.10*math.cos(a*7)*(1-t)) if False else lathe([(w*.155, h*.865), (w*.150, h*.885), (w*.085, h*.965), (w*.025, h*1.025), (0, h*1.045)], tip, None, T(x, 0, z), 14)); return e
def firs_ms():
    dark = mat('firdark', '#0d1f10', .9, spec=.1); frond = mat('frond', '#4f9a55', .75, spec=.15); n = node(frond, 'ShaderNodeObjectInfo'); c = ramp(frond, attr(frond, 't'), [(0, '#1c3f1c'), (.4, '#386a31'), (.85, '#54914a'), (1, '#7ab56a')]); link(frond, mixc(frond, c, '#2f6230', math_(frond, 'MULTIPLY', n.outputs['Random'], .45)), bsdf(frond).inputs['Base Color']); return dark, frond, mat('tip', '#6cb455', .7, spec=.15)
def hill(cut, P, only=None):
    E = Eye(B['hill']['cam']); g = np.random.default_rng(12)
    world('#eaf2ff', .95, .4); sun((.30, -1, .46), 2.55, 7, '#fff4e0')
    trees = []
    for fx, fy, ty, w in FIRS+([(-60, 330, 262, 48), (-150, 372, 300, 52), (-235, 300, 238, 45), (425, 352, 284, 50), (500, 296, 234, 46), (590, 372, 300, 53), (680, 318, 254, 48), (-330, 366, 292, 52), (-430, 312, 250, 46), (790, 360, 288, 52), (440, 214, 162, 38), (-120, 222, 168, 38), (560, 200, 150, 36), (-270, 190, 142, 34)]):
        x, z = E.ground(fx, fy, 4.6); r = w/E.scale(z); z -= r*.40; trees.append((x, z, E.tall(z, ty)*.965, r*1.04))
    ms = firs_ms()
    if only == 'firs':
        for q in trees[:4]: fir(*q, ms, g)
        return
    sandm = mat('path', '#c9a86f', .95, spec=.05); link(sandm, ramp(sandm, noise(sandm, .012, 3), [(.3, '#c7a66d'), (.7, '#ccac73')]), bsdf(sandm).inputs['Base Color'])
    o = mesh([(-4000, 0, -6000), (4000, 0, -6000), (4000, 0, 900), (-4000, 0, 900)], [(0, 1, 2, 3)], sandm); up(o)
    pad = mat('pad', '#b68e69', .95, spec=.05)
    for x, z in B['hill']['pads']: flat([(x+a*(1 if True else 0), z+b) for a, b in rounded(42.7, 14.8, 2.4)], .2, pad)
    lawn = mat('lawn', '#86b862', .95, spec=.05); link(lawn, ramp(lawn, noise(lawn, .055, 4, .6, (1, 1, 1)), [(.30, '#4b8733'), (.52, '#6b9f41'), (.72, '#98c06d'), (.88, '#c3de9c')]), bsdf(lawn).inputs['Base Color'])
    lip = mat('lip', '#456f22', .85, spec=.1); grass = []
    for k in PL.files:
        if not k.startswith('hill_grass'): continue
        p = PL[k].copy(); grass.append(p.copy()); p[p[:, 0] < -229] = np.stack([np.full((p[:, 0] < -229).sum(), -3800.), p[p[:, 0] < -229][:, 1]], 1); p[p[:, 0] > 229] = np.stack([np.full((p[:, 0] > 229).sum(), 3800.), p[p[:, 0] > 229][:, 1]], 1); p[p[:, 1] < -2298, 1] = -5800
        curb(p, [(0, 0), (0, 3.0), (.4, 4.1), (1.3, 4.7), (2.2, 4.8)], lip); curb(p, [(2.0, 4.78), (3.5, 4.8)], lawn); flat(p+0, 4.6, lawn)
    # tufts: closer together near the viewer, none on the smooth border along the edges that face him
    gm = mat('blade', '#5b9a42', .7, spec=.18); info = node(gm, 'ShaderNodeObjectInfo'); c1 = ramp(gm, attr(gm, 't'), [(0, '#306324'), (.3, '#54963a'), (.7, '#79bc53'), (1, '#b3e17a')]); c2 = ramp(gm, attr(gm, 't'), [(0, '#295720'), (.3, '#458432'), (.7, '#62a747'), (1, '#91cc67')])
    link(gm, mixc(gm, c1, c2, info.outputs['Random']), bsdf(gm).inputs['Base Color'])
    kinds = [tuft(np.random.default_rng(100+i), gm) for i in range(14)]
    for k in kinds: k.hide_render = True; k.visible_shadow = False; k.visible_diffuse = False
    pts = []; z = 117.; lim = CUT[cut]
    while z > -1420:
        s = E.scale(z); step = 6.4*s**-.72; w0, w1 = -750/s, 750/s; xs = np.arange(w0, w1, step); pts.append(np.stack([xs+g.uniform(-.5, .5, len(xs))*step, z+g.uniform(-.5, .5, len(xs))*step, np.full(len(xs), s)], 1)); z -= step*.8
    pts = np.concatenate(pts); far = np.abs(pts[:, 0]) > 229
    def grassy(q):
        r = np.zeros(len(q), bool)
        for p in grass: r |= inside(q, p)
        return r | ((np.abs(q[:, 0]) >= 229) & (q[:, 1] < 118))
    ok = grassy(pts[:, :2]); ok &= grassy(pts[:, :2]+[0, 6]) & grassy(pts[:, :2]+[2.4, 2]) & grassy(pts[:, :2]+[-2.4, 2]); edge = ~grassy(pts[:, :2]+[0, 10]); back = ~grassy(pts[:, :2]+[0, -9]); keep = ok & (~edge | (g.random(len(pts)) < .55)); print('tufts', keep.sum())
    trunk = np.array([(x, z, w) for x, z, h, w in trees])
    for (x, z, s), ed, bk, dice in zip(pts[keep], edge[keep], back[keep], g.random((keep.sum(), 3))):
        if not lim[0]-12 < 180+x*s < lim[1]+12: continue
        if (np.hypot(trunk[:, 0]-x, trunk[:, 1]-z) < trunk[:, 2]*.2).any(): continue
        k = (.5 if ed else 1.08 if bk else 1.)*(.8+.35*dice[0])*(1+.25*(1-min(s, 1))); clone(kinds[int(dice[1]*14)], C@(T(x, 4.4, z)@R('y', dice[2]*360)@S(k))@CI)
    # rocks at both sides
    rk = mat('rock', '#6b5547', .92, spec=.1); base = ramp(rk, noise(rk, .035, 3, .55, (1, 1, .10)), [(.26, '#5a483c'), (.44, '#846b5a'), (.60, '#a98b77'), (.78, '#c4a894')]); crack = node(rk, 'ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); crack.inputs['Scale'].default_value = .035; gg = node(rk, 'ShaderNodeNewGeometry'); vv = node(rk, 'ShaderNodeVectorMath', operation='MULTIPLY'); vv.inputs[1].default_value = (1, 1, .55); link(rk, gg.outputs['Position'], vv.inputs[0]); link(rk, vv.outputs[0], crack.inputs['Vector'])
    link(rk, mixc(rk, base, ramp(rk, crack.outputs[0], [(0, '#5a4a40'), (.014, '#ffffff')]), .38, 'MULTIPLY'), bsdf(rk).inputs['Base Color'])
    cap = mat('cap', '#84cb45', .9, spec=.08); link(cap, ramp(cap, noise(cap, .03, 3), [(.25, '#6ba23a'), (.5, '#7fb84c'), (.75, '#90c75c')]), bsdf(cap).inputs['Base Color'])
    more = [(-60, 60, 150, 58), (-150, 18, 120, 60), (-120, 150, 215, 40), (-270, 60, 160, 66), (-380, 20, 140, 60), (-470, 110, 210, 58), (-530, 40, 170, 60), (420, 50, 140, 52), (500, 20, 118, 56), (470, 150, 210, 34), (610, 60, 165, 64), (720, 18, 140, 60), (820, 90, 200, 62), (900, 30, 170, 58), (-210, 228, 268, 24), (640, 236, 276, 24), (-500, 250, 300, 28), (860, 240, 292, 28)]
    for tx, ty, by, w in ROCKS+more:
        fx, fz = E.ground(tx, by, 4.6); s = E.scale(fz); r = w/s; z = fz-r*.8; h = E.tall(z, ty); r = w*(E.C-h*E.s-z*E.c)/E.C; x = (tx-180)*(E.C-h*E.s-z*E.c)/E.C; rock(x, z, r, h, rk, cap, g)
    # the wall behind the last row, with the hole the dragon comes out of
    zc = -1395.; dk = mat('hole', '#120d0b', 1., spec=0.); mesh([(-46, 0, zc-22), (46, 0, zc-22), (46, 62, zc-22), (-46, 62, zc-22)], [(0, 1, 2, 3)], dk)
    for i in range(13): a = math.pi*i/12; q = g.uniform(15, 20); o = ball(q, rk, None, T(-54*math.cos(a), 74*math.sin(a)+4, zc+g.uniform(-4, 4))@S(1, 1.05, .8), 12); o.data.polygons.foreach_set('use_smooth', [False]*len(o.data.polygons))
    for i, (x, w, h) in enumerate([(-112, 62, 150), (108, 58, 135), (-4, 86, 168), (-225, 74, 190), (222, 76, 200), (-350, 80, 150), (352, 82, 165), (-60, 60, 260), (84, 62, 275), (-480, 90, 210), (490, 90, 190), (-640, 100, 160), (650, 100, 175), (-820, 110, 220), (830, 110, 200), (-1010, 120, 170), (1020, 120, 190), (-1220, 130, 220), (1230, 130, 200)]):
        z = zc-(40 if abs(x) > 40 and abs(x) < 130 else 95 if abs(x) < 100 else 60); rock(x, z-(70 if h > 205 and abs(x) < 100 else 20 if abs(x) < 20 else 0), w, h, rk, cap, g)
    # trees: only their shadows here, those beside the road are drawn over the rope by the game
    for i, q in enumerate(trees):
        for o in fir(*q, ms, g):
            if i < 4: o.visible_camera = False
    # little white flowers
    wh = mat('petal', '#f2f4f6', .7, spec=.1); yl = mat('heart', '#e9d27a', .7)
    fl = [(123, 196.5), (146, 201.5), (143.5, 236), (228.5, 236.5), (44.5, 328.5), (199.5, 327.5), (140, 338), (122.5, 370.5), (26.5, 387.5)]+[(-40, 380), (-90, 300), (-180, 350), (-300, 330), (-400, 390), (410, 300), (470, 380), (560, 330), (650, 395), (760, 340), (850, 380), (-480, 300)]
    for fx, fy in fl:
        x, z = E.ground(fx, fy, 14)
        for _ in range(5):
            a, b = x+g.normal(0, 3.4), z+g.normal(0, 2.6); q = g.uniform(1.05, 1.6); yw = g.uniform(0, 6)
            for i in range(5): t = yw+i*1.2566; ball(q*.62, wh, None, T(a+q*.8*math.cos(t), 14.5+g.uniform(-1, 1), b+q*.8*math.sin(t))@S(1, .45, 1), 10)
            ball(q*.4, yl, None, T(a, 15.4, b), 8)
# ---- cloth: the sea and the desert
def cord(pts, rad, m, seg=10):
    """a soft bar through any points, with round ends"""
    p = np.asarray(pts, float); r = np.full(len(p), rad) if np.isscalar(rad) else np.asarray(rad, float); a = (p[0]-p[1])/np.linalg.norm(p[0]-p[1]); b = (p[-1]-p[-2])/np.linalg.norm(p[-1]-p[-2]); e = [(1., .02), (.86, .5), (.5, .86)]
    return tube(np.concatenate([[p[0]+a*r[0]*q for q, _ in e], p, [p[-1]+b*r[-1]*q for q, _ in e[::-1]]]), np.concatenate([[r[0]*w for _, w in e], r, [r[-1]*w for _, w in e[::-1]]]), m, seg=seg)
def knitted(name, col, along, across, pale=None, deep=None, turn=True, rough=.95, k=1., strength=1.):
    """a knitted cloth lying flat: chevrons that point right (turn) or down, one stitch along x across units"""
    m = mat(name, col, rough, spec=.05, sheen=.25); g = node(m, 'ShaderNodeNewGeometry'); q = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], q.inputs[0]); X, Y = q.outputs[0], q.outputs[1]
    u = math_(m, 'DIVIDE', Y if turn else X, 4*across); v = math_(m, 'DIVIDE', X if turn else Y, 5*along); v = math_(m, 'MULTIPLY', v, -1) if turn else v; c = node(m, 'ShaderNodeCombineXYZ'); link(m, u, c.inputs[0]); link(m, v, c.inputs[1])
    t = node(m, 'ShaderNodeTexImage'); t.image = bpy.data.images.load(KNIT, check_existing=True); t.image.colorspace_settings.name = 'Non-Color'; t.extension = 'REPEAT'; link(m, c.outputs[0], t.inputs['Vector']); r = node(m, 'ShaderNodeSeparateColor'); link(m, t.outputs[0], r.inputs[0])
    nu = math_(m, 'MULTIPLY', math_(m, 'SUBTRACT', r.outputs[0], .5), 2*strength); nv = math_(m, 'MULTIPLY', math_(m, 'SUBTRACT', r.outputs[1], .5), 2*strength); n = node(m, 'ShaderNodeCombineXYZ'); link(m, nv if turn else nu, n.inputs[0]); link(m, nu if turn else math_(m, 'MULTIPLY', nv, -1), n.inputs[1]); n.inputs[2].default_value = 1.; w = node(m, 'ShaderNodeVectorMath', operation='NORMALIZE'); link(m, n.outputs[0], w.inputs[0]); link(m, w.outputs[0], bsdf(m).inputs['Normal'])
    link(m, ramp(m, r.outputs[2], [(.12, deep or '#8f8f8f'), (.62, col), (.95, pale or col)]), bsdf(m).inputs['Base Color']); return m
def felt(name, col, rough=.95): m = mat(name, col, rough, spec=.04, sheen=.3); link(m, mixc(m, col, ramp(m, noise(m, .5, 4, .7), [(.35, '#d9d9d9'), (.65, '#ffffff')]), .5, 'MULTIPLY'), bsdf(m).inputs['Base Color']); return m
def floor(m, x=1500, z0=-700, z1=700, y=0.): return up(mesh([(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)], [(0, 1, 2, 3)], m, name='floor'))
def seams(line, dash, gap, w, m, y, ok=lambda x, z: True):
    """dashes along a closed line"""
    p = np.concatenate([line, line[:1]]); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; n = max(1, round(l[-1]/(dash+gap))); step = l[-1]/n
    for i in range(n):
        q = np.linspace(i*step, i*step+dash, 5); x, z = np.interp(q, l, p[:, 0]), np.interp(q, l, p[:, 1])
        if ok(x.mean(), z.mean()): cord([(a, y, b) for a, b in zip(x, z)], w*.5, m, 8)
def holes(x0, x1, z0, z1, h, cuts, m, floor_m, y0=0.):
    """a board with the holders cut into it"""
    from mathutils.geometry import tessellate_polygon
    ls = [[(x0, z0), (x1, z0), (x1, z1), (x0, z1)]]+cuts; al = [q for l in ls for q in l]; up(mesh([(x, y0+h, z) for x, z in al], tessellate_polygon([[Vector((x, z, 0)) for x, z in l] for l in ls]), m, name='board'))
    curb(ls[0], [(0, y0-1), (0, y0+h)], m)
    for c in cuts: curb(c, [(.6, y0), (.25, y0+h*.3), (0, y0+h*.8), (0, y0+h)], m); flat(c, y0+.02, floor_m)
def patch(poly, x, z, k, m, y=0., h=1.6, r=1.1, rim=None, a=0.):
    """a stuffed piece of cloth sewn on: an outline (x right, y down, any size) given height and round edges"""
    from mathutils.geometry import tessellate_polygon
    c, s_ = math.cos(a), math.sin(a); p = np.array([(x+(u*c-v*s_)*k, z+(u*s_+v*c)*k) for u, v in poly]); prof = [(0, y), (0, y+h-r)]+[(r*(1-math.cos(t)), y+h-r+r*math.sin(t)) for t in (.4, .8, 1.2, math.pi/2)]; curb(p, prof, rim or m, 'patch'); q = p.copy(); ar = .5*np.sum(q[:, 0]*np.roll(q[:, 1], -1)-np.roll(q[:, 0], -1)*q[:, 1]); s = 1 if ar > 0 else -1; e = np.roll(q, -1, 0)-q; e /= np.linalg.norm(e, axis=1)[:, None]+1e-9; n = np.stack([-e[:, 1], e[:, 0]], 1)*s; g = np.roll(n, 1, 0)+n; g /= np.maximum(np.linalg.norm(g, axis=1)[:, None], .4); g *= (1/np.maximum((g*n).sum(1), .6))[:, None]; return flat(q+g*(r-.02), y+h, m)
def curve(pts, n=8):
    """a closed smooth outline through a few points"""
    p = np.asarray(pts, float); o = []
    for i in range(len(p)):
        a, b, c, d = p[i-1], p[i], p[(i+1) % len(p)], p[(i+2) % len(p)]
        for t in np.arange(n)/n: o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return o
def boat(x, z, k, M):
    hull = [(-16, 3), (16, 3), (15, 7), (11, 11.5), (-11, 11.5), (-15, 7)]; wave = curve([(-19, 10.5), (-14, 9.5), (-10, 11), (-5, 9.5), (0, 11), (5, 9.5), (10, 11), (14, 9.5), (19, 10.5), (14, 14), (8, 13), (3, 14.5), (-3, 13), (-9, 14.5), (-14, 13)], 4)
    patch(hull, x, z, k, M['tan2'], h=2.2); patch([(-13.5, 4.6), (13.5, 4.6), (12, 7.2), (9.6, 9.6), (-9.6, 9.6), (-12, 7.2)], x, z, k, M['tan'], y=1.6, h=1.3, r=.6); patch(wave, x, z, k, M['navy'], h=2.6)
    patch([(-1.4, -20), (1.4, -20), (1.4, 3), (-1.4, 3)], x, z, k, M['mast'], h=2.8, r=.8); patch(curve([(-1.6, -17.5), (-1.6, 1.4), (-14.8, 1.4), (-12.6, -4), (-8, -11)], 5), x, z, k, M['sail'], h=2.); patch(curve([(1.6, -17), (8, -11), (12, -4.6), (13.8, 1.4), (1.6, 1.4)], 5), x, z, k, M['sail'], h=2.); patch([(1.2, -19.6), (8.4, -17), (6, -15.2), (7.4, -13), (1.2, -14.2)], x, z, k, M['flag'], h=2.2)
def ring(x, z, r, M, a=.5):
    for i in range(8):
        t = np.linspace(a+i*math.pi/4, a+(i+1)*math.pi/4, 9); cord([(x+r*math.cos(q), 2.2, z+r*math.sin(q)) for q in t], r*.27, M['white' if i % 2 else 'amber'], 16)
def dolphin(x, z, k, M, flip=1):
    b = curve([(-22, 5), (-20, -4), (-12, -11), (-2, -14.5), (9, -14), (15, -15.5), (19, -11.5), (17.5, -5), (17, 1), (18, 5), (22.5, 8), (20, 17), (13, 13.5), (3, 11.5), (8, 7.5), (11, 5.5), (10.5, 0), (7, -4), (0, -5.5), (-8, -3), (-13, 3), (-17, 8.5)], 5); q = [(u*flip, v) for u, v in b]; patch(q, x, z, k, M['aqua'], h=2.2, r=1.3, rim=M['deep'])
    patch([(u*flip, v) for u, v in curve([(-19, 5.5), (-13, -.5), (-6, -5), (2, -6.6), (8.6, -4.4), (11.8, .6), (11.6, 5), (9.6, .5), (4.5, -2.6), (-3, -2.4), (-9, 1), (-14, 6.6)], 5)], x, z, k, M['white'], y=1.6, h=1.2, r=.7); patch([(u*flip, v) for u, v in curve([(-4, -2), (2, -2.6), (4, 1), (1.6, 6), (-2, 3)], 5)], x, z, k, M['deep'], y=1.2, h=1.6, r=.7); patch([(u*flip, v) for u, v in curve([(4, -12.5), (10, -12.8), (13.5, -9), (9, -8.2)], 5)], x, z, k, M['deep'], y=1.7, h=1., r=.5)
def star(x, z, k, m, a=0.): patch(curve([(math.cos(i*math.pi/5+a)*(10 if i % 2 == 0 else 5.4), math.sin(i*math.pi/5+a)*(10 if i % 2 == 0 else 5.4)) for i in range(10)], 5), x, z, k, m, h=2.6, r=1.6)
def sea(cut):
    E = Eye(B['sea']['cam']); world('#eef5ff', .98, .4); sun((.42, -1, .34), 2.0, 5, '#fffaf0')
    cloth = knitted('cloth', '#a9c7e5', 4.9, 3.45, '#b2d0ec', '#8dacd2', strength=.62); floor(cloth, z1=E.ground(180, 309)[1])
    # the lane, the band with the holders, the tray
    m = felt('lane', '#79a7da'); l = [PL[k] for k in PL.files if k.startswith('sea_road')]; yb = E.ground(180, 309)[1]; o = [p for p in l if len(p) > 200 or True]; big, hole = o[0], o[1:]
    from mathutils.geometry import tessellate_polygon
    ls = [[Vector((x, z, 0)) for x, z in q] for q in o]; al = np.concatenate(o); up(mesh([(x, .9, z) for x, z in al], tessellate_polygon(ls), m, name='lane'))
    for q in o: curb(q, [(-.9, 0), (-.7, .45), (-.2, .8), (.5, .92)] if q is big else [(-.9, 0), (-.7, .45), (-.2, .8), (.5, .92)], m)
    band = mat('band', '#c9d6d9', .9, spec=.05); tray = mat('trayfloor', '#b1c4dc', .95, spec=.05); zb, zt = E.ground(180, 309)[1], E.ground(180, 375.5)[1]
    pad = mat('padblue', '#678eba', .9, spec=.05); wh = mat('stitch', '#eef4fa', .9, sheen=.3); cuts = [[(x+a, z+b) for a, b in rounded(68.5, 21.6, 3.)] for x, z in B['sea']['pads']]
    for x0, x1 in ((-1500, E.ground(156.5, 340)[0]), (E.ground(205, 340)[0], 1500)): holes(x0, x1, zb, zt, .9, [c for c in cuts if x0 < c[0][0] < x1], band, pad)
    up(mesh([(-1500, -.3, zb+2), (1500, -.3, zb+2), (1500, -.3, 900), (-1500, -.3, 900)], [(0, 1, 2, 3)], tray))
    for k in PL.files:
        if k.startswith('sea_seam'): seams(PL[k], 5.4, 4.8, 2.5, wh, 1.15, lambda x, z: z < zb-3)
    M = dict(tan=felt('tan', '#d9ac74'), tan2=felt('tan2', '#c99258'), sail=felt('sail', '#dcbf86'), mast=felt('mast', '#7d5b45'), flag=felt('flag', '#b8704f'), navy=felt('navy', '#3f6b93'), white=felt('white', '#dcdcd4'), amber=felt('amber', '#cf9434'), aqua=felt('aqua', '#5fb0dc'), deep=felt('deep', '#3d86c0'), coral=felt('coral', '#d97b62'))
    G = lambda x, y: E.ground(x, y); boat(*G(155, 97), 1.02, M); ring(*G(313, 270), 14.2, M, math.pi/8+math.pi/4); dolphin(*G(2, 224), 1.0, M)
    for x, y, k, f in ((-150, 90, 1.15, 0), (-420, 210, 1.1, 0), (520, 200, 1.15, 0), (800, 70, 1.2, 0)): boat(*G(x, y), k, M)
    for x, y, f in ((-240, 200, 1), (-500, 70, -1), (640, 90, 1), (470, 60, -1), (860, 230, -1)): dolphin(*G(x, y), 1.05, M, f)
    for x, y in ((-90, 240), (-330, 120), (430, 260), (740, 240), (560, 40)): ring(*G(x, y), 14.5, M, .3)
    for x, y, a in ((-60, 150, .3), (-300, 270, .9), (-560, 150, .1), (420, 150, .6), (690, 170, .2), (900, 140, .8), (300, -104, .4), (40, -96, .9)): star(*G(x, y), 1.1, M['coral'], a)
def sand(cut, only=None):
    E = Eye(B['sand']['cam']); world('#fff6e6', .98, .4); sun((.42, -1, .34), 2.0, 5, '#fff6e2'); zb, zt = E.ground(180, 357.5)[1], E.ground(180, 412)[1]
    floor(knitted('cloth', '#c6a26b', 5.5, 4.4, '#cdab75', '#a68352', strength=.62), z1=zb)
    m = felt('track', '#a0694b'); l = [PL[k] for k in PL.files if k.startswith('sand_road')]; al = l[0]; edge = E.ground(-40, 130)
    H_ = 3.; prof = [(-.2, 0), (0, H_*.35), (.5, H_*.62), (1.5, H_*.83), (3.0, H_*.94), (4.6, H_*.9)]; curb(al, prof, m); flat(al, H_*.9, m)
    st = felt('stitch', '#cf9a75')
    for k in PL.files:
        if k.startswith('sand_seam'): seams(PL[k], 5.6, 10.2, 1.5, st, H_*.93, lambda x, z: x > -700)
    band = mat('band', '#b78d60', .95, spec=.04); tray = mat('trayfloor', '#d8a76a', .95, spec=.04); pit = mat('pit', '#7d6048', .95, spec=.04)
    holes(-1500, 1500, zb, zt, 2.4, [[(x+a, z+b) for a, b in rounded(82., 27.6, 4.)] for x, z in B['sand']['pads']], band, pit); up(mesh([(-1500, .1, zt-1), (1500, .1, zt-1), (1500, .1, 900), (-1500, .1, 900)], [(0, 1, 2, 3)], tray))
    if only:
        for o in bpy.data.objects:
            if o.type == 'MESH': o.visible_camera = False
    # the den the dragon comes out of, seen only in windows wider than the ad: stuffed stones, drawn over the rope by the game
    st1, st2 = felt('stone', '#a5794f'), felt('stone2', '#8c6442'); sew = felt('sew', '#d9b384')
    for x, y, r, h, m_ in ((-60, 156, 43, 50, st1), (-29, 167, 17, 17, st2), (-108, 160, 25, 26, st2), (-88, 172, 17, 14, st1), (-72, 120, 34, 58, st2)):
        X, Z = E.ground(x, y); ball(1, m_, None, T(X, h*.36, Z)@S(r, h*.64, r*.72), 48).visible_camera = bool(only)
        if only and r > 24:   # two rows of stitches over the top
            for t0 in (-.35, .4):
                for q in np.arange(-1.15, 1.2, .23): cord([(X+r*1.004*math.sin(t0)*math.cos(v)+0*v, h*.36+h*.643*math.cos(t0)*math.cos(v), Z+r*.723*math.sin(v)) for v in (q, q+.06, q+.12)], .8, sew, 6)
    if only: return
    c = felt('cactus', '#5f8f4a'); c2 = felt('cactus2', '#4b7a3c'); f = felt('bloom', '#d8607a')
    def cactus(x, y, k):
        X, Z = E.ground(x, y); arm = lambda pts, r: cord([(X+a*k, 2.*k, Z+b*k) for a, b in pts], r*k, c, 16); arm([(0, 12), (0, 4), (0, -6), (0, -15)], 4.6); arm([(0, 3), (-7, 2.4), (-10.5, -1), (-10.8, -7)], 3.); arm([(0, 6), (7, 5), (10.2, 1), (10.4, -9)], 3.); ball(2.2*k, f, None, T(X, 5.6*k, Z-17*k), 12)
        for q in (-1.6, 1.6): cord([(X+q*k, 6.3*k, Z+11*k), (X+q*k, 6.3*k, Z-14*k)], .4*k, c2, 6)
    for x, y, k in ((-150, 90, 1.5), (-330, 230, 1.7), (-470, 90, 1.4), (470, 120, 1.6), (600, 250, 1.6), (760, 90, 1.5), (880, 260, 1.6), (90, -80, 1.4), (300, -60, 1.5)): cactus(x, y, k)
if __name__ == '__main__':
    A = args(); B = json.load(open(A[0])); PL = np.load(A[1]); KNIT = os.path.join(os.path.dirname(A[0]), 'cloth.png')   # from knit.py <folder> floor
    for job in A[2:]:
        what, cut, out, px, n = job.split(':'); n = int(n); reset(n); bpy.context.view_layer.update()
        if what in ('hill', 'firs'): hill(cut, float(px), 'firs' if what == 'firs' else None)
        elif what == 'den': sand(cut, True)
        else: dict(sea=sea, sand=sand)[what](cut)
        view(B[dict(firs='hill', den='sand').get(what, what)]['cam'], cut, float(px)); render(out, n, transparent=what in ('firs', 'den')); print('done', job, flush=True)
