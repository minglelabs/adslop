"""The king game's castle: walls, tunnels, the king's room, the steel arm, the board's frame. Numbers are measured on the ad's frame."""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from lib import *

PX = 1/2.2154                       # one point of the ad's 1440 x 1800 frame in units
CX, CY, DIST, D = 325.5, 409.4, 1128., 282.
FLOOR, BOARD = 958*PX, dict(x=114.2, y=448.2, c=12, r=8, t=35.25)
px = lambda l: [(x*PX, y*PX) for x, y in l]

# the way of the stones and the serpent, then the king's room, traced on the ad
LEFT = px([[243,993],[243,620],[247,570],[253,530],[265,490],[285,455],[313,420],[350,387],[400,353],[450,329],[500,309],[550,293],[600,280],[650,268],[700,258],[750,250.5],[800,247],[843,245.5],[851,242],[853,236],[850,229],[842,226],[800,222],[750,217],[700,210.5],[650,201],[600,187],[550,168.5],[500,148],[450,124],[400,93],[350,49],[305,0],[281,-45],[270,-100],[267,-170],[267,-3100]])
RIGHT = px([[507,-3100],[507,-290],[518,-222],[552,-160],[618,-112],[700,-78],[800,-47],[880,-24],[950,-3],[1000,17],[1050,45],[1100,82],[1140,126],[1165,172],[1176,220],[1177,260],[1171,302],[1155,344],[1125,381],[1090,405],[1050,421],[1000,437],[950,450],[900,463],[850,477],[800,490],[750,502],[700,513],[650,525],[600,536.5],[550,547],[519,553],[507,557],[503,562],[506,570],[519,582],[538,590],[560,592],[800,592]])
TOP = -3100*PX

def smooth(p, n=3):
    """rounds a traced line a little without moving its corners much"""
    q = spline(p, n); return [tuple(v) for v in q]
CEIL = [(746, 216), (1000, 52), (1255, -113), (1361, -171), (2300, -745)]          # the chute at the upper right: its ceiling, its floor
CHUTE = [(882, 299), (1311, 17), (1397, -40), (2300, -638)]
def hollow():
    """the outline of all the air inside the wall"""
    b = BOARD; x1 = b['x']+b['c']*b['t']; r = smooth(RIGHT[1:30])
    return ([(LEFT[0][0], 1400)] + [(LEFT[0][0], LEFT[0][1])] + smooth(LEFT[1:-2]) + [(LEFT[-1][0], TOP), (RIGHT[0][0], TOP)] + r + RIGHT[30:-1] +
        [(800*PX, 592*PX), (800*PX, 530*PX), (1340*PX, 530*PX), (1340*PX, TOP), (746, TOP)] + CEIL + CHUTE[::-1] +
        [(2300, 299), (2300, FLOOR), (487*PX, FLOOR), (487*PX, BOARD['y']), (x1, BOARD['y']), (x1, 1400)])

# ---- painted pictures
def bricks(kind, ppu=5, cols=8, rows=16, w=88*PX, h=44.1*PX, seed=3, tone=(1, 1, 1), soft=0.):
    r = rng(seed); W, H = round(cols*w*ppu), round(rows*h*ppu); y, x = np.mgrid[0:H, 0:W].astype(float); x = (x+.5)/ppu; y = (y+.5)/ppu
    row = np.floor(y/h).astype(int); sx = x+(row % 2)*w/2; col = np.floor(sx/w).astype(int) % cols
    dx = np.abs((sx % w)-w/2); dy = np.abs((y % h)-h/2); e = np.minimum(w/2-dx, h/2-dy)       # distance to the brick's edge
    v = r.random((rows, cols)); u = r.random((rows, cols)); q = r.random((rows, cols))
    if kind == 'front':
        base = np.array([216, 130, 24.]); dark = np.array([168, 103, 28.]); warm = np.array([221, 132, 20.]); line = np.array([104, 52, 8.])
    else:
        base = np.array([57, 38, 26.]); dark = np.array([44, 29, 20.]); warm = np.array([62, 41, 26.]); line = np.array([13, 7, 4.])
    base, dark, warm, line = (c*np.array(tone) for c in (base, dark, warm, line)); line = line+(base-line)*soft; streak = noise2(H, W, (4, 26), seed+1, 2); patch = noise2(H, W, (9, 9), seed+2, 2); fine = noise2(H, W, (30, 60), seed+4, 2)
    k = np.clip((streak-.5)*2.6+(patch-.45)*1.6+(v[row, col]-.72)*1.3, 0, 1)[..., None]*.75
    c = base+(warm-base)*u[row, col][..., None]; c = c+(dark-c)*k; c = c*(1+(fine-.5)*.05)[..., None]*(1+(q[row, col]-.5)*.07)[..., None]
    lw = .62; m = np.clip((e-lw)/.35, 0, 1)[..., None]; edge = np.clip(1-(e-lw)/1.6, 0, 1)[..., None]
    c = c*(1-edge*.10); c = line+(c-line)*m
    height = np.clip((e-lw*.4)/1.5, 0, 1)**.6*.9+fine*.05+patch*.05
    return np.clip(c/255, 0, 1), height, cols*w, rows*h
def band(ppu=8):
    """the painted strip over the board: red points on teal, a gold line above and below"""
    n = 8; w = n*24.9*PX; h = 35*PX; W, H = round(w*ppu), round(h*ppu); y, x = np.mgrid[0:H, 0:W].astype(float); x = (x+.5)/ppu; y = (y+.5)/ppu/h
    teal, red, gold, dk = (np.array(c, float) for c in ((72, 104, 98), (128, 38, 14), (221, 145, 30), (92, 46, 12)))
    p = (x/(24.9*PX)) % 1; wave = .49+.17*np.cos(p*2*math.pi)+.03*np.cos(p*4*math.pi); c = np.where((y < wave)[..., None], red, teal)
    line = np.abs(y-wave) < .02; c = np.where(line[..., None], c*.72, c)
    for a, b in ((0, .2), (.86, 1)): c = np.where(((y >= a) & (y < b))[..., None], gold, c)
    for a in (.2, .86): c = np.where((np.abs(y-a) < .025)[..., None], dk, c)
    c = c*(1+(noise2(H, W, (3, 40), 5, 2)-.5)*.14)[..., None]; return np.clip(c/255, 0, 1), w, h

def sinking(m, stops, room='#c98a0c', low='#ffb40a'):
    """the inner sides. In the stones' channel they darken the deeper they lie: stops are (how deep, 0 to 1, colour); down in the king's room and on the right they are gold, and brighter still under the board"""
    g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); a = node(m, 'ShaderNodeMath', operation='DIVIDE'); a.inputs[1].default_value = D*U; link(m, s.outputs['Y'], a.inputs[0])
    c = node(m, 'ShaderNodeValToRGB'); link(m, a.outputs[0], c.inputs[0]); e = c.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (at, col) in zip(e, stops): q.position = at; q.color = lin(col)
    def between(axis, a0, a1): r = node(m, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); r.inputs['From Min'].default_value = a0*U; r.inputs['From Max'].default_value = a1*U; link(m, s.outputs[axis], r.inputs[0]); return r.outputs[0]
    def mixed(f, c0, col): x = node(m, 'ShaderNodeMix', data_type='RGBA'); link(m, f, x.inputs[0]); link(m, c0, x.inputs[6]); x.inputs[7].default_value = lin(col); return x.outputs[2]
    k = node(m, 'ShaderNodeMath', operation='MAXIMUM'); link(m, between('Z', -225, -300), k.inputs[0]); link(m, between('X', 600, 680), k.inputs[1])
    link(m, mixed(between('Z', -FLOOR+4, -FLOOR-4), mixed(k.outputs[0], c.outputs[0], room), low), bsdf(m).inputs['Base Color']); return m
def materials(k=1., front=(1, 1, 1), back=(1, 1, 1), soft=(0., 0.), gold=('#e79a14', '#c98a0c'), sink=True):
    """k: how large the bricks are; front, back, soft, gold: how the ad's other shot tints them, their joints and the edges"""
    M = {}; size = dict(ppu=5/k, w=88*PX*k, h=44.1*PX*k)
    a, h, w, t = bricks('front', tone=front, soft=soft[0], **size); ia, ih = image('brick', a), image('brickh', h, False)
    M['brick'] = mat('brick', rough=.62, spec=.25); tiled(M['brick'], ia, w, t, 21.8, 259.5, 'xy', ih, 1.1)
    a, h, w, t = bricks('back', seed=8, tone=back, soft=soft[1], **size); ia, ih = image('dark', a), image('darkh', h, False)
    M['dark'] = mat('dark', rough=.75, spec=.2); tiled(M['dark'], ia, w, t, 6, 3, 'xy', ih, 1.4)
    M['rim'] = mat('rim', gold[0], rough=.42, spec=.4)
    M['side'] = mat('side', gold[1], rough=.55, spec=.3)
    if sink: sinking(M['side'], [(0, '#d0960f'), (.11, '#cc920f'), (.19, '#8a5d07'), (.4, '#583803'), (.7, '#301d02'), (1, '#1a0f01')])
    M['yellow'] = mat('yellow', '#f4b80c', rough=.34, spec=.5, coat=.2)
    M['groove'] = mat('groove', '#6b3a08', rough=.9, spec=.1)
    b, w, h = band(); M['band'] = mat('band', rough=.5, spec=.3); tiled(M['band'], image('band', b), w, h, 487*PX, FLOOR, 'xy')
    M['steel'] = mat('steel', '#dfe8f4', rough=.3, metal=.25, spec=.6)
    M['shade'] = mat('shade', '#2b2723', rough=.6, spec=.3)
    M['spike'] = mat('spike', '#e6e2de', rough=.26, metal=.45, spec=.6)
    M['chrome'] = mat('chrome', '#c4c9ce', rough=.24, metal=.3, spec=.7)
    M['copper'] = mat('copper', '#c98a1c', rough=.36, metal=.25, coat=.3)
    M['wood'] = mat('wood', '#6b4a36', rough=.7, spec=.2)
    M['gate'] = mat('gate', '#a8641c', rough=.5, spec=.3); M['bar'] = mat('bar', '#8a4c1e', rough=.5, spec=.3); M['void'] = mat('void', '#050302', rough=1, spec=0)
    M['iron'] = mat('iron', '#8f979c', rough=.34, metal=.6)
    return M

def tag(o, layer): o['layer'] = layer; return o

def wall(M, x0=-1500, x1=2400, y0=TOP-40, y1=1420):
    """the whole wall with its hollow: a brick face, a raised gold rim, deep sides and a dark back"""
    h = hollow(); edge = 4.3; face = offset(clean(h), edge)
    outer = [(x0, y0+30), (x1, y0+30), (x1, y1-60), (x0, y1-60)]
    # the hollow runs past the picture at the top and the bottom, so the face is cut where it does
    f = [(x, min(max(y, y0+31), y1-61)) for x, y in face]
    tag(sheet(outer, [clean(f)], 0, M['brick'], 'face'), 'front')
    rim = [(edge+.5, .6), (edge+.4, -.7), (edge-.1, -1.5), (edge-.9, -1.8), (1., -1.8), (.3, -1.5), (0, -.8), (0, 7)]
    groove = [(edge+1.0, -.05), (edge-.5, -.05)]
    for o, air in ((h, True),):
        tag(sweep(o, rim, M['rim'], air, 50, 'rim'), 'front'); tag(sweep(o, groove, M['groove'], air, 35, 'groove'), 'front')
        tag(sweep(o, [(0, 6), (0, D+2)], M['side'], air, 30, 'side'), 'back')
    b = mesh('back', [(x0, y0, D), (x1, y0, D), (x1, y1, D), (x0, y1, D)], [(0, 1, 2, 3)], M['dark']); tag(fix(b), 'back')
    for q in b.data.polygons:
        if q.normal.y > 0: q.flip()

def frame(M):
    """the strip over the board and the four yellow corners"""
    b = BOARD; x0, x1 = 487*PX, 2300; y0, y1 = FLOOR, b['y']; bx = b['x']+b['c']*b['t']
    tag(sheet([(x0+2.4, y0+1), (x1, y0+1), (x1, y1-.4), (x0+2.4, y1-.4)], [], -2.2, M['band'], 'band'), 'front')
    tag(box(x0-.2, y0-.8, -3.6, x1, y0+2.7, 6, M['rim'], .9), 'front'); tag(box(x0-.2, y1-2.2, -3.2, x1, y1+.4, 5, M['rim'], .7), 'front'); tag(box(x0-.4, y0-.8, -3.6, x0+3, y1+.4, 6, M['rim'], .9), 'front')
    sx, sy, r = 876*PX, 977*PX, 15*PX                                   # the little sun
    tag(lathe([(0, -4.6), (r*.93, -4.6), (r, -3.8), (r, -2)], M['gate'], 40, (sx, sy, 0)), 'front')
    tag(lathe([(r*.84, -4.4), (r*.88, -5.6), (r*1.02, -5.6), (r*1.06, -4.4), (r*1.06, -2)], M['copper'], 48, (sx, sy, 0)), 'front')
    n = 8; p = []
    for i in range(n*2): a = (i+.5)*math.pi/n; q = r*(.72 if i % 2 else .3); p.append((sx+math.cos(a)*q, sy+math.sin(a)*q))
    o = sheet(p, [], -4.9, M['yellow'], 'star'); tag(o, 'front'); tag(ball(sx, sy, -4.6, r*.3, M['yellow'], 24, 1, .5), 'front')
    t, l, z0, z1 = 13.2, 28, -15, 4
    for cx, cy, a, c in ((b['x']-1.6, y1, 1, 1), (bx+1.6, y1, -1, 1), (b['x']-1.6, y1+b['r']*b['t'], 1, -1), (bx+1.6, y1+b['r']*b['t'], -1, -1)):
        o = [(cx-a*t, cy-c*t), (cx+a*(l-t), cy-c*t), (cx+a*(l-t), cy), (cx, cy), (cx, cy+c*(l-t)), (cx-a*t, cy+c*(l-t))]
        v = [(x, y, z) for z in (z0, z1) for x, y in o]; n = 6
        k = mesh('corner', v, [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], M['yellow']); fix(k); tag(bevel(k, 1.5, 3), 'front')

HUB = (1207*PX, 560*PX)
def arm(M, spikes=8):
    """the steel arm: a bar in the ceiling, a bar with spikes down to the floor, both around one ball. Returns its parent"""
    e = bpy.data.objects.new('arm', None); bpy.context.scene.collection.objects.link(e); hx, hy = HUB; L = []
    def add(o): L.append(tag(o, 'front')); return o
    add(box(812*PX, 543*PX, 1, 1190*PX, 592*PX, 26, M['steel'], .8)); add(box(1172*PX, 590*PX, 1, 1225*PX, 956.5*PX, 26, M['steel'], .8))
    for o in (box(813*PX, 544*PX, 22, 1190*PX, 591*PX, D-20, M['shade'], .8), box(1173*PX, 590*PX, 22, 1224*PX, 956*PX, D-20, M['shade'], .8)): add(o); tag(o, 'back')
    for i in range(spikes):
        y = (643+39*i)*PX
        for z in (30,):
            add(lathe([(0, 1074*PX), (.35, 1074.6*PX), (5.6, 1159*PX), (5.6, 1160*PX)], M['spike'], 40, (0, y, z), 'x'))
            add(lathe([(0, 1158*PX), (5.9, 1158*PX), (6.2, 1159*PX), (6.2, 1164*PX), (5.7, 1165*PX), (4.2, 1165*PX), (4.2, 1174*PX)], M['yellow'], 40, (0, y, z), 'x'))
    r = 45*PX
    add(lathe([(r*.72, 4), (r*.72, -7), (r*.77, -9.6), (r*.93, -9.6), (r, -7.6), (r, 8)], M['copper'], 72, (hx, hy, 0)))
    add(lathe([(0, 2), (r*.75, 2)], M['groove'], 48, (hx, hy, 0))); add(ball(hx, hy, -3, r*.56, M['chrome'], 64))
    e.location = P(hx, hy, 0); bpy.context.view_layer.update()
    for o in L: o.parent = e; o.matrix_parent_inverse = e.matrix_world.inverted()
    return e

def gate(M):
    """a barred gate on the back wall of the king's room: a copper arch around a black hole, thin bars"""
    x0, x1, y0, y1 = 567*PX, 713*PX, 604*PX, 952*PX; r = (x1-x0)/2; cx = (x0+x1)/2; z = D-5
    a = [(x0, y1)]+[(cx-r*math.cos(t), y0+r-r*math.sin(t)) for t in np.linspace(0, math.pi, 28)]+[(x1, y1)]
    tag(tube([(x, y, z) for x, y in a], 3.2, M['gate'], 12), 'back'); tag(tube([(cx+(x-cx)*.90, y1-(y1-y)*.975, z+1) for x, y in a], 1.1, M['gate'], 10), 'back'); tag(sheet(a, [], D-1.5, M['void'], 'hole'), 'back')
    for i in range(1, 7):
        x = x0+(x1-x0)*i/7; h = math.sqrt(max(0, r*r-(x-cx)**2)); tag(tube([(x, y0+r-h, z), (x, y1, z)], .95, M['bar'], 8), 'back')
    tag(tube([(x0, y1-3, z-1), (x1, y1-3, z-1)], 2.2, M['gate'], 10), 'back')

def lights(k=1.):
    world('#fff3e2', .50*k)
    sun(-.20, .62, .95, 1.75*k, 50, '#fff6ea')
    # a little light of its own in the king's room, where the wall above keeps the rest out
    area(385, 335, 4, 130, 90, 5*k, '#ffe9cc', (345, 360, D))

def build(intro=False):
    M = materials(); wall(M); frame(M); a = arm(M); gate(M); lights(); return M, a
