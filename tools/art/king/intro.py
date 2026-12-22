"""The opening as a film, camera and acting after the ad: blender -P intro.py -- <folder with king.npz, head.npz, stones.json, board.png> <out folder> A|B <from to [step] | f,f,f>
Two shots with a dissolve between them: A (frames 0-124: the pipe, the lid) and B (109-281: the slide, the floor, the steel arm). The last frame of B is the first picture of the game."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from king import *
import intro_keys as keys, serpent, pebbles, json
CAM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intro_cam.json')))
REG = (-510, -250, 1160, 1030)            # what is filmed, in units of the puzzle's view: more than the ad's 0..650 x 0..813, for wide screens and tall phones
DA = 137.                                 # the first shot's rooms are only half as deep
sm = lambda t: float(np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)))
def view(shot, f):
    """units per ad pixel, the corner, the point the camera looks straight at, its distance"""
    L = CAM[shot]; i = int(np.clip(math.floor(f), 0, len(L)-2)); a, b = np.array(L[i]), np.array(L[i+1]); k, ox, oy = a+(b-a)*(f-i); q = k*720/650
    if shot == 'B': return q, ox, oy, ox+q*CX, oy+q*CY, DIST*q
    return q, ox, oy, ox+360*k, float(np.interp(f, [0, 22, 101, 113, 121], [450, 484, 484, 580, 676])), DIST*q
PXU, SPP = float(os.environ.get('PXU', 1.3)), int(os.environ.get('SPP', 48))
def shoot(cam, shot, f, box=None, px=PXU):
    """box: only that part of the wall's plane, px points a unit"""
    s = bpy.context.scene; q, ox, oy, vx, vy, d = view(shot, f); x0, y0, x1, y1 = box or (ox+q*REG[0], oy+q*REG[1], ox+q*REG[2], oy+q*REG[3]); w, h = x1-x0, y1-y0; cam.location = P(vx, vy, -d); c = cam.data; c.angle = 2*math.atan(h/2/d); c.shift_x = ((x0+x1)/2-vx)/h; c.shift_y = -((y0+y1)/2-vy)/h
    n = px if box else px/q; s.render.resolution_x = round(w*n/2)*2; s.render.resolution_y = round(h*n/2)*2
def out_at(shot, f, x, y, z): _, _, _, vx, vy, d = view(shot, f); k = 1+z/d; return vx+(x-vx)*k, vy+(y-vy)*k
def act(g, shot, f, tr):
    p = tr[shot](f); x, y = out_at(shot, f, p.pop('x'), p.pop('y'), p['z']); g.pose(x=x, y=y, **p)

# ---- the lid: a steel plate with a step and a post, turning on a little ball at its right
def lid(M, x, y, z, k=1.):
    e = bpy.data.objects.new('lid', None); bpy.context.scene.collection.objects.link(e); m = mat('lidsteel', '#8f949a', rough=.34, metal=.35, spec=.6); cx, R, r = x-65*k, 67*k, 52*k
    o = [lathe([(0, y-30*k), (r-4, y-30*k), (r-1, y-29*k), (r, y-26*k), (r, y-13*k), (r+1, y-11.5*k), (R-4, y-11.5*k), (R-1, y-10.5*k), (R, y-7.5*k), (R, y+4*k), (R-1.5, y+7*k), (R-5, y+8*k), (0, y+8*k)], m, 96, (cx, 0, z), 'y', 30, 'lid'), box(cx-7*k, y-57*k, z-7*k, cx+7*k, y-28*k, z+7*k, m, 1.2), ball(x+3, y-1, z, 9.5*k, m, 32)]
    e.location = P(x+3, y-1, z); bpy.context.view_layer.update()
    for q in o: q.parent = e; q.matrix_parent_inverse = e.matrix_world.inverted()
    return e
LID = ([0, 34, 37, 40, 44, 47, 50, 53, 86, 88, 91, 94, 97, 98.5, 100, 130], [0, 0, 6, 29, 63.6, 86, 97, 95.5, 95.5, 94, 84, 38, 0, 2.5, 0, 0])

# ---- the first shot's walls
SLOPE = .69; BRICK_A, TONE_A = .73, ((.92, 1.03, 1.2), (2.25, 2.4, 2.25), (.38, .42), ('#dba616', '#d3a412'))
def set_a(M):
    x0, x1, y0, y1 = -1000, 1900, -760, 1300; w = 62.; c = spline([(568, -900), (568, -420), (567, -107), (554, 30), (522, 112), (460, 186), (390, 240), (343, 291), (325, 336), (323, 372)], 10); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([t[:, 1], -t[:, 0]], 1)
    keep = c[:, 1] > -800; Lf, Rt = c-n*w, c+n*w
    if Lf[0][0] > Rt[0][0]: Lf, Rt = Rt, Lf
    cut = lambda q: [tuple(v) for v in q[keep] if v[1] < 333]; Lf, Rt = cut(Lf), cut(Rt); Lf.append((Lf[-1][0], 333)); Rt.append((Rt[-1][0], 333)); lx, rx = Lf[-1][0], Rt[-1][0]; F, C, G = 552.5, 893., 1026.
    hole = [(x0+60, 333)]+Lf[::-1]+Rt+[(512, 333), (512, F), (374, F), (374, C), (x1-60, C), (x1-60, G), (x0+60, G)]
    island = [(231, F), (246, F), (246, C), (231-(C-F)/SLOPE, C)]; ledge = [(x0+30, F), (80, F), (80-(C-10-F)/SLOPE, C-10), (x0+30, C-10)]
    e = 3.4; sheet([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [hole], 0, M['brick'], 'faceA')
    rim = [(e+.5, .5), (e+.3, -.6), (e-.6, -1.4), (.8, -1.4), (0, -.6), (0, 6)]
    for o in (island, ledge): sheet(offset(o, -e), [], 0, M['brick'], 'islandA'); sweep(o, rim, M['rim'], False, 50, 'rimA'); sweep(o, [(0, 5), (0, DA+2)], M['side'], False, 30, 'sideA')
    def strip(p):
        """a gold edge and side along an open line; the air is on its right hand"""
        p = np.asarray(p, float); d = np.diff(p, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; m = np.stack([d[:, 1], -d[:, 0]], 1); q = np.concatenate([m[:1], (m[1:]+m[:-1])/np.maximum(((m[1:]+m[:-1])*m[1:]).sum(1), .3)[:, None], m[-1:]])
        for prof, mt in ((rim, 'rim'), ([(0, 5), (0, DA+2)], 'side')):
            v = [(*(p[i]+q[i]*a), z) for a, z in prof for i in range(len(p))]; k = len(p); o = mesh('strip', v, [(i*k+j, i*k+j+1, (i+1)*k+j+1, (i+1)*k+j) for i in range(len(prof)-1) for j in range(k-1)], M[mt]); shade(o, 40)
    strip([(rx+14, 333), (512, 333), (512, F), (374, F), (374, C), (x1, C)]); strip([(x1, G), (x0, G)]); strip([(x0, 333), (lx-14, 333)])
    # the ceiling around the pipe's mouth: a gold slab with a round hole, and the pipe's own lip
    from mathutils.geometry import tessellate_polygon
    cx, cz, r = (lx+rx)/2, 66., (rx-lx)/2; a = np.linspace(math.pi, 0, 40); H = [(cx+math.cos(q)*r, cz+math.sin(q)*min(r, DA-cz)) for q in a]; O = [(lx, -1), (lx-14, -1), (lx-14, DA+2), (rx+14, DA+2), (rx+14, -1), (rx, -1)]+H[::-1]; tri = tessellate_polygon([[Vector((x, z, 0)) for x, z in O]]); mesh('mouth', [(x, 333, z) for x, z in O], tri, M['side'])
    for x_ in ((lx-14, lx), (rx, rx+14)): box(x_[0], 330, -1.4, x_[1], 333.6, 5, M['rim'], .5)
    # the pipe: its far half, with bricks that follow its bends
    m = mat('pipe', rough=.8, spec=.15); a_, h_, W, T = bricks('back', seed=8, tone=[v*.98 for v in TONE_A[1]], soft=.5, w=88*PX*BRICK_A, h=44.1*PX*BRICK_A, ppu=5/BRICK_A); im = node(m, 'ShaderNodeTexImage', image=image('pipe', np.clip(a_*1.0, 0, 1)), interpolation='Cubic'); link(m, im.outputs[0], bsdf(m).inputs['Base Color']); hi = node(m, 'ShaderNodeTexImage', image=image('pipeh', h_, False), interpolation='Cubic'); b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = 1.4*U; link(m, hi.outputs[0], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal'])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); V, uv = [], []; ang = np.linspace(-.5*math.pi, .5*math.pi, 40); R = w+1.; sec = [(-R, z) for z in (-.5, 12, 30, 48)]+[(math.sin(q)*R, cz+math.cos(q)*R) for q in ang]+[(R, z) for z in (48, 30, 12, -.5)]; N = len(sec); al = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(sec), axis=0).T))])
    for i in range(len(c)):
        for (a_, z_), l_ in zip(sec, al): y_ = c[i][1]+n[i][1]*a_; V.append((c[i][0]+n[i][0]*a_, min(y_, 334) if c[i][1] > 250 else y_, z_)); uv.append((l_/W, s[i]/T))
    k = len(c); o = mesh('pipe', V, [(i*N+j, i*N+j+1, (i+1)*N+j+1, (i+1)*N+j) for i in range(k-1) for j in range(N-1)], m, uv=uv); shade(o)
    o = mesh('backA', [(x0, y0, DA), (x1, y0, DA), (x1, y1, DA), (x0, y1, DA)], [(0, 1, 2, 3)], M['dark']); fix(o)
    for q in o.data.polygons:
        if q.normal.y > 0: q.flip()
    return c
# the serpent in the first shot: down the pipe, through the shaft, gone. Where its nose is, by frame
NOSE_A = [(0, 564, -78), (12, 562, 9), (19, 543, 80), (22, 534, 105), (25, 519, 144), (28, 499, 171), (31, 474, 195), (34, 454, 221), (37, 417, 247), (40, 381, 273), (44, 343, 319), (50, 316, 438), (60, 312, 753)]
TAIL_A = [(85, 409, 221), (88, 370, 262), (91, 314, 441), (94, 312, 566), (97, 312, 662), (100, 312, 734), (102, 312, 860), (104, 312, 1100)]
def snake_a(c):
    p = [tuple(v) for v in c if v[1] < 330]+[(316, 372), (312, 430), (311, 520), (311, 700), (311, 1000), (311, 5000)]; q = spline(p[:-1], 6); q = np.concatenate([q, [p[-1]]]); pts = np.concatenate([q, np.full((len(q), 1), 70.)], 1); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
    def s_of(x, y): i = int(np.argmin(np.hypot(q[:, 0]-x, q[:, 1]-y))); return d[i] if y < 900 else np.interp(y, q[-30:, 1], d[-30:])
    L = 1430.; fr = [f for f, _, _ in NOSE_A]+[f for f, _, _ in TAIL_A]; sv = [s_of(x, y) for _, x, y in NOSE_A]+[s_of(x, y)+L for _, x, y in TAIL_A]; Y = np.array(sv)[:, None]
    return serpent.frames(pts), lambda f: float(keys.pchip(fr, Y, f)[0]) if f <= fr[-1] else sv[-1]+(f-fr[-1])*150, L
def slither(at0, s, L, skin, head, R=38., k=.80, gap=112., turn=None, jaw=0., lift=0., neck=.80):
    """one body and its head with the nose at s; the last stretch thins out to a point. turn: looks (this much towards the viewer, this much up) and leans its top at the viewer; gap: how far behind the nose the plates begin; lift: the head and neck are held this much above the floor"""
    def at(l):
        p, t, u = at0(l)
        if lift: q = np.clip((np.asarray(l, float)-(s-270*k))/(190*k), 0, 1); p = p-np.array((0, lift*.22, -30*(turn is not None)))*(q*q*(3-2*q))[:, None]
        return p, t, u
    end = s-L; o = serpent.body(at, s-gap*k, int((L-gap*k)/serpent.PITCH/.94)+1, skin, R, taper=lambda l: np.clip((l-end)/190., .14, 1)**.75*(neck+(1-neck)*np.clip((s-gap*k-l)/(130 if turn else 75), 0, 1))); p, _, u = at(np.array([s-64*k])); a, b = at0(np.array([s-105*k]))[0][0], at0(np.array([s-12*k]))[0][0]; f = nrm(b-a); u = u[0]
    if turn: w, up_, lean = turn; f = nrm(f+np.array((0, -up_, -w))); u = np.array((0, -1., -lean))
    serpent.place(head, p[0]-np.array((0, lift*.78, 30*(turn is not None))), f, u, k)
    for c in head.children:
        if c.name.startswith('jaw') or c.name.startswith('under'): c.rotation_euler = (0, 0, -jaw)
    return o

# ---- the second shot: the game's own castle
def set_b(M, arm_, D):
    w = mat('plank', rough=.62, spec=.25); r, H, W = rng(4), 400, 2000; g = noise2(H, W, (24, 3), 5, 3)*.6+noise2(H, W, (90, 5), 6, 2)*.4; k = np.clip(g*.8+.1, 0, 1)[..., None]; a = np.array((92, 62, 44.))*(1-k)+np.array((136, 98, 74.))*k; tiled(w, image('wood', a.transpose(1, 0, 2)/255), 80, 400, 0, 0, 'zy', image('woodh', k[..., 0].T, False), .5)
    box(239.5, ROOM_T+1, -1, 254.5, FLOOR-.3, 160, w, 1.2)
    b = BOARD; flat(D+'/board.png', b['x'], b['y'], b['x']+b['c']*b['t'], b['y']+b['r']*b['t'], -.6)
    z, (x0, y0, x1, y1) = pebbles.ZS, json.load(open(D+'/pile.json')); k = 1+z/DIST; flat(D+'/pile.png', CX+(x0-CX)*k, CY+(y0-CY)*k, CX+(x1-CX)*k, CY+(y1-CY)*k, z, True)
def flat(path, x0, y0, x1, y1, z, clear=False):
    """a picture standing in the scene just as it is (the board and the stones come from face.py, the way the game draws them)"""
    im = bpy.data.images.load(path); m = mat('flat', '#000000', rough=1, spec=0); t = node(m, 'ShaderNodeTexImage', image=im, interpolation='Cubic'); link(m, t.outputs[0], bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value = 1.
    if clear: link(m, t.outputs[1], bsdf(m).inputs['Alpha'])
    o = mesh('flat', [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [(0, 1, 2, 3)], m, uv=[(0, 1), (1, 1), (1, 0), (0, 0)]); fix(o)
    for q in o.data.polygons:
        if q.normal.y > 0: q.flip()
ROOM_T = 592*PX
NOSE_X = lambda f, px: CAM['B'][f][1]+CAM['B'][f][0]*px
WAY_B = [(2900, 388), (1700, 388), (1200, 388), (900, 388), (800, 386), (742, 372), (700, 338), (681, 292), (677, 240), (677, 0), (677, -700), (677, -1390)]
_w = spline(WAY_B, 8); _d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(_w, axis=0), axis=1))]); Z_B = 72.
# where the nose is seen, by frame: its x along the floor, its y once it climbs
NOSE_B = [(109, 'x', 1310), (118, 'x', 1197), (125, 'x', 1098), (133, 'x', 1012), (141, 'x', 930), (150, 'x', 893), (168, 'x', 862), (186, 'x', 820), (204, 'x', 790), (218, 'x', 762), (231, 'x', 736), (236, 'x', 720), (240, 'x', 712), (244, 'x', NOSE_X(244, 600)), (247, 'x', NOSE_X(247, 630)-2), (250, 'x', NOSE_X(250, 659)-4), (256, 'y', 246), (260, 'y', 199.5), (264, 'y', 148), (268, 'y', 97), (272, 'y', 45), (281, 'y', -69), (290, 'y', -184)]
def _s(f, kind, v):
    x, y = out_at('B', f, v if kind == 'x' else 677, v if kind == 'y' else 380, Z_B); return float(np.interp(-x, -_w[:, 0], _d)) if kind == 'x' else float(np.interp(-y, -_w[-60:, 1], _d[-60:]))
_S = np.array([_s(*n) for n in NOSE_B])[:, None]
def snake_b(f, skin, head):
    at = serpent.frames(np.concatenate([_w, np.full((len(_w), 1), Z_B)], 1), (0, -1, -.45)); s = float(keys.pchip([n[0] for n in NOSE_B], _S, f)[0]); w = lambda *a: float(np.interp(f, a[0], a[1]))
    return slither(at, s, 2400, skin, head, w([110, 236, 262], [51, 51, 43]), 1.03, gap=112, neck=w([110, 236, 262], [.60, .60, .72]), turn=(w([118, 150, 240, 262], [.34, .38, .38, .15]), w([118, 200, 236, 244, 262], [-.06, 0, .06, .12, .3]), .40), jaw=w([118, 180, 204, 230, 237, 242, 247, 253], [-.21, -.20, -.08, .02, .25, .22, .04, -.16]), lift=w([118, 140, 190, 236, 246, 256, 262], [3, 5, 16, 27, 24, 8, 0]))
SHUT = ([0, 236, 239, 241, 243, 245, 247, 249, 300], [0, 0, 6.4, 10.4, 36, 61, 85, 90, 90])
def shut(f):
    """how far the steel arm has swung shut, 0..1"""
    return float(keys.pchip(SHUT[0], np.array(SHUT[1], float)[:, None], f)[0])/90

def run():
    D, out, shot, *r = args(); L = [int(v) for v in r[0].split(',')] if ',' in r[0] else list(range(int(r[0]), int(r[1])+1, int(r[2]) if len(r) > 2 else 1)); s = reset(SPP); M = materials() if shot == 'B' else materials(BRICK_A, *TONE_A, sink=False); skin = serpent.skin('snake', shaft=0. if shot == 'A' else .30); cam = camera(CX, CY, 650, 813, DIST, 1.3); g = King(D+'/king.npz'); tr = dict(A=keys.track(keys.A), B=keys.track(keys.B)); head = serpent.head(D+('/head.npz' if shot == 'A' else '/head2.npz'), skin)
    if shot == 'A':
        c = set_a(M); lights(); world('#fff3e2', .62); top = lid(M, 375, 552.5, 68); at, nose, LN = snake_a(c); way2 = serpent.frames([(2600, 961), (-3000, 961)][:2], (0, -1, -.35))
    else: wall(M); frame(M); arm_ = arm(M); gate(M); lights(); set_b(M, arm_, D)
    for f in L:
        act(g, shot, f, tr); L_ = []
        if shot == 'A':
            top.rotation_euler = (0, math.radians(float(keys.pchip(LID[0], np.array(LID[1], float)[:, None], f)[0])+(.5*math.sin(f*2.1) if 54 < f < 86 else 0)), 0)
            if f < 104: L_.append(slither(at, nose(f), LN, skin, head))
            else: L_.append(slither(way2, 2600-(-65+(114-f)*64), 1400, skin, head, 40, .86))
        else:
            e = 1-shut(f); arm_.rotation_euler = (0, -e*math.pi/2+(.012*math.sin(f*2.4)*math.exp(-(f-246)/5) if f > 246 else 0), 0); L_.append(snake_b(f, skin, head))
        shoot(cam, shot, f); render('%s/%s%03d.png' % (out, shot, f))
        for o in L_: me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
if __name__ == '__main__': run()
