"""The giants and the cannon of the wheat plaza (fourteenth map). MODELS is read by props.py; the soft pieces come from plaza_soft.py:
  python plaza_soft.py $D/blobs;  BLOBS=$D/blobs blender -b --factory-startup -P export.py -- $D/out brawler lancer plazagun
One of them large, from the game's camera or another:  BLOBS=... blender ... -P plaza.py -- out.png brawler|lancer|plazagun [tilt] [yaw] [points per unit]
Joints hang straight down; the game bends them (site/shooter.html: plazaFoe)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
BLOBS = os.environ.get('BLOBS', '/tmp/blobs')
def named(n, par=None, M=None):
    o = bone(n, par); place(o, M or Matrix()); return o
def soft(n, m, par, M=None, keep=.2):
    """a piece of plaza_soft.py, with this share of its triangles"""
    z = np.load('%s/%s.npz' % (BLOBS, n)); o = mesh(z['v'], z['t'], m, par, M, None, n); shade(o)
    if keep < 1: d = o.modifiers.new('thin', 'DECIMATE'); d.ratio = keep
    return o
def brawler():
    """the ogre: bare pink belly, a tan bib between leather straps with a red stone where they meet, navy shorts, a red helmet with a steel brow and a red shield for a face, a spiked mace in his right hand"""
    K = mat('skin', '#e39a86', .50, 0, .4, coat=.12); SH = mat('shorts', '#232a4c', .72, 0, .3); BT = mat('belt', '#11142a', .55, 0, .4, coat=.2); VE = mat('bib', '#b98a5a', .62, 0, .35); LE = mat('strap', '#5d4536', .5, 0, .4, coat=.2); RED = mat('red', '#c20f1c', .28, 0, .6, coat=.8); DR = mat('dred', '#7d0812', .34, 0, .5, coat=.5); ST = steel('steel', '#c9d2e2', .28); SD = steel('steel2', '#8e99ae', .34); BK = mat('black', '#0a0709', .8); GL = mat('glove', '#6d3f2c', .48, 0, .45, coat=.25); NA = mat('nail', '#f2c3ae', .35, 0, .5, coat=.4)
    root = named('root'); hy = .92; hip = named('hip', root, T(0, hy, 0)); q = T(0, -hy, 0); soft('shorts', SH, hip, q, .12)
    ch = named('chest', hip, T(0, .05, 0)); q = T(0, -hy-.05, 0); soft('body', K, ch, q, .16); soft('vest', VE, ch, q, .06); soft('straps', LE, ch, q, .09); soft('belt', BT, hip, T(0, -hy, 0), .07)
    for i, (x, r) in enumerate(((0, .0),)):   # the stone
        g = T(0, 1.00-hy-.05, .575)@R('x', 78); lathe([(.0, -.02), (.125, -.02), (.142, .01), (.138, .035), (.115, .045), (.105, .03), (0, .03)], ST, ch, g, 30, 40); lathe([(.112, .02), (.108, .05), (.085, .078), (.05, .094), (0, .100)], RED, ch, g, 30, 70)
    h = named('head', ch, T(0, 1.965-hy-.05, .17)); soft('skull', BK, h, None, .25); soft('helm', RED, h, None, .06); soft('brow', ST, h, None, .09); soft('visor', RED, h, None, .10); soft('edge', SD, h, None, .09); ball(.05, ST, h, T(0, .505, -.01), 16)
    for k in (1, -1): cyl(.075, .06, .05, SD, h, T(k*.285, .08, .02)@R('z', -k*90), 18, .012); ball(.03, ST, h, T(k*.335, .08, .02), 12)
    for n, k in (('l', 1), ('r', -1)):
        a = named('arm'+n, ch, T(k*.66, 1.68-hy-.05, 0)); soft('upper', K, a, None if k > 0 else S(-1, 1, 1), .16); f = named('fore'+n, a, T(0, -.42, 0)); w = named('hand'+n, f, T(0, -.40, 0))
        if k > 0: soft('fore', K, f, None, .18); soft('fist', K, w, None, .16)
        else: soft('glove', GL, f, None, .15); soft('fist', GL, w, S(-1, 1, 1), .16)
    m = named('mace', w, T(0, -.10, .02)); m = named('club', m, S(1.22))         # along y: the grip at 0, the head above
    cyl(.042, .046, 1.02, LE, m, T(0, -.26, 0), 16, .01); ball(.075, ST, m, T(0, -.28, 0), 16); [torus(.05, .016, GL, m, T(0, -.12+i*.06, 0), 18, 8) for i in range(6)]
    lathe([(.05, .58), (.10, .60), (.14, .64), (.15, .67)], ST, m, None, 30, 40); lathe([(.0, .655), (.17, .66), (.225, .70), (.255, .80), (.262, .92), (.255, 1.04), (.225, 1.14), (.17, 1.18), (0, 1.185)], RED, m, None, 40, 60)
    for y in (.735, 1.105): torus(.238, .026, SD, m, T(0, y, 0), 40, 8)
    lathe([(0, 1.235), (.06, 1.232), (.13, 1.21), (.165, 1.175), (.165, 1.15)], ST, m, None, 30, 50); spike(.06, .17, ST, m, T(0, 1.215, 0), 14)
    for y, n_, o in ((.83, 7, 0), (1.01, 7, 25.7)):
        for i in range(n_): M = R('y', o+i*360/n_)@T(0, y, .245)@R('x', 90); cyl(.070, .060, .028, SD, m, M, 14, .006); spike(.056, .20, ST, m, M@T(0, .02, 0), 12)
    for n, k in (('l', 1), ('r', -1)):
        t = named('leg'+n, hip, T(k*.235, -.16, .02)); soft('thigh', K, t, None, .16); c = named('shin'+n, t, T(0, -.335, .0)); soft('shin', K, c, None if k > 0 else S(-1, 1, 1), .15)
    return root
def lancer():
    """the knight: round red plate, shoulders like half barrels with steel rims and spikes, a steel helmet over a dark face with burning eyes, a striped lance over his left shoulder that he holds low by its grip"""
    RED = mat('red', '#c60d1b', .27, 0, .6, coat=.85); DR = mat('dred', '#8a0714', .34, 0, .5, coat=.5); CL = mat('cloth', '#b20c18', .78, sheen=.4); ST = steel('steel', '#cdd6e6', .26); SD = steel('steel2', '#8792a8', .34); DK = mat('dark', '#1a1c25', .46, .3, .5, coat=.3); BK = mat('black', '#08060a', .8); EY = mat('eye', '#ff8a12', .6); EW = mat('glow', '#ffd23c', .6); WH = mat('white', '#e3e6ee', .34, .2, .5, coat=.5); SL = mat('slate', '#4b5569', .42, .4, .5)
    root = named('root'); hy = 1.06; hip = named('hip', root, T(0, hy, 0))
    lathe([(0, .14), (.36, .14), (.43, .04), (.42, -.12), (.28, -.24), (0, -.26)], DK, hip, S(1.0, 1, .84), 34); cyl(.440, .452, .09, SD, hip, S(1, 1, .86)@T(0, .05, 0), 40, .022)
    for i in range(12):        # the skirt: pointed flaps, two deep
        a = (i+.5)*30; g = bone('hipflap', hip); g.name = 'x'; place(g, R('y', a)@T(0, .07, .425-.07*abs(math.cos(math.radians(a))))@R('x', -20)); slab([(-.135, 0), (.135, 0), (.15, -.19), (.075, -.255), (0, -.315), (-.075, -.255), (-.15, -.19)], .035, RED if i % 2 else DR, hip, g.matrix_basis and (CI@g.matrix_basis@C), .012, 2); bpy.data.objects.remove(g)
    for k in (1, -1):          # steel plates over the thighs
        for j, (y, w_) in enumerate(((.0, .155), (-.13, .14))): slab([(-w_, .05), (w_, .05), (w_*1.05, -.15), (0, -.205), (-w_*1.05, -.15)], .045, ST if j else SD, hip, R('y', k*58)@T(0, -.05+y, .455-j*.005)@R('x', -24), .016, 2)
    cl = named('cloth', hip, T(0, .02, .40)); v = []; f = []; W_, L_ = .34, .74
    for j in range(8):
        for i in range(7): u, w = i/6-.5, j/7; v.append((u*W_*(1+.12*w), -w*L_-(.075*abs(math.sin(u*math.pi*3)) if j == 7 else 0), .03*math.cos(u*7)+.05*w))
    for j in range(7):
        for i in range(6): a = j*7+i; f.append((a, a+1, a+8, a+7))
    solid(sub(mesh(v, f, CL, cl, None, 60), 1), .028); bk = named('cape', hip, T(0, .02, -.40)); o = mesh([(x*1.25, y*1.02, -z-.02*i % .03) for i, (x, y, z) in enumerate(v)], f, CL, bk, None, 60); solid(sub(o, 1), .028)
    ch = named('chest', hip, T(0, .10, 0)); soft('k_chest', RED, ch, None, .10); soft('k_collar', RED, ch, None, .05); torus(.408, .024, ST, ch, T(0, 1.045, .05)@R('x', 5)@S(1, 1, .93), 40, 8)
    for y, r in ((.17, .455), (.30, .515)): torus(r, .013, DR, ch, T(0, y, .015)@S(1, 1, .86), 44, 6)
    for k in (1, -1):
        for x, y, z in ((.235, .60, .385), (.33, .44, .375)): ball(.030, ST, ch, T(k*x, y, z), 12)
        ball(.095, RED, ch, T(k*.40, .80, .24), 20); torus(.088, .014, ST, ch, T(k*.405, .80, .262)@R('x', 62), 22, 6)
    h = named('head', ch, T(0, 1.13, .24)); h = named('helmet', h, S(1.10)); soft('k_face', BK, h, None, .3); soft('k_dome', ST, h, None, .055); soft('k_visor', ST, h, None, .13); soft('k_jaw', WH, h, None, .11)
    for k in (1, -1):          # eyes: two slanting flames
        M = T(k*.094, .004, .212)@R('y', k*18)@R('z', k*15)@S(1.3, 1.45, 1); slab([(-.070, -.030), (-.050, .026), (.075, .034), (.060, -.030), (.0, -.046)], .016, EY, h, M, .004, 1); slab([(-.040, -.018), (-.028, .010), (.045, .018), (.034, -.018)], .024, EW, h, M, .003, 1)
        spike(.060, .22, ST, h, T(k*.285, .10, .0)@R('z', -k*78), 14); cyl(.085, .07, .045, SD, h, T(k*.262, .10, .0)@R('z', -k*82), 18, .012)
    o = [(-.24, .30), (-.10, .415), (.05, .435), (.17, .385), (.235, .29), (.25, .36), (.17, .50), (.03, .575), (-.13, .54), (-.25, .42)]; slab(o, .042, SD, h, R('y', -90), .014, 2)
    for n, k in (('l', 1), ('r', -1)):
        a = named('arm'+n, ch, T(k*.68, .74, 0)); soft('k_upper', DK, a, None, .18); mi = None if k > 0 else S(-1, 1, 1)
        p = named('pad'+n, ch, T(k*.68, .74, 0)); soft('k_pad', RED, p, mi, .055); soft('k_rim', ST, p, mi, .11)
        for (x, y, z), (rx, rz) in (((.16, .355, .06), (8, -22)), ((.40, .20, .16), (22, -62)), ((.46, -.10, .17), (26, -92)), ((.20, .22, .33), (58, -30)), ((.30, -.08, .41), (80, -40)), ((.22, .25, -.26), (-50, -28)), ((.44, .02, -.20), (-32, -78))):
            M = T(k*x, y, z)@R('x', rx)@R('z', k*rz); cyl(.088, .074, .040, SD, p, M@T(0, -.02, 0), 18, .01); spike(.072, .265, ST, p, M@T(0, .012, 0), 16)
        w = named('fore'+n, a, T(0, -.40, 0)); ball(.155, SD, w, None, 18); soft('k_fore', RED, w, mi, .14); torus(.184, .024, ST, w, T(0, -.345, 0), 30, 8); torus(.205, .020, ST, w, T(0, -.075, 0), 30, 8)
        M = T(k*.20, -.20, .02)@R('z', -k*84); cyl(.08, .065, .04, SD, w, M, 16, .01); spike(.062, .22, ST, w, M@T(0, .03, 0), 14); [ball(.024, ST, w, R('y', b)@T(0, -.27, .215), 10) for b in (-40, 20, 200)]
        c = named('hand'+n, w, T(0, -.42, 0)); soft('k_fist', DK, c, None if k < 0 else S(-1, 1, 1), .16); [ball(.030, SL, c, T((-.105+i*.07), -.065, .135), 10) for i in range(4)]; lathe([(.10, .06), (.175, .05), (.155, -.03), (.10, -.04)], DK, c, None, 24, 50)
        if k > 0: L = named('lance', c, T(0, -.10, .03))
    # the lance along y: the hand at 0, a steel arrow for a pommel below, the dish above the hand, a striped cone, a long steel point
    cyl(.045, .05, .62, DK, L, T(0, -.30, 0), 16, .01); cyl(.07, .05, .07, ST, L, T(0, -.34, 0), 16, .012); sub4 = [(0, 0), (.145, .17), (.055, .145), (.05, .24), (-.05, .24), (-.055, .145), (-.145, .17)]
    for a in (0, 90): slab(sub4, .045, ST, L, T(0, -.58, 0)@R('y', a), .012, 2)
    soft('k_guard', ST, L, T(0, .20, 0), .10); ball(.07, SD, L, T(0, .50, 0), 14)
    r = lambda y: .135*(1-(y-.34)/2.9); y0, y1 = .36, 1.56; seg = 20; N = 46; v = []; fa, fb = [], []
    for i in range(N+1):
        for j in range(seg): a = 2*math.pi*(j/seg-i/N*4.6); y = y0+(y1-y0)*i/N; v.append((r(y)*math.sin(a), y, r(y)*math.cos(a)))
    for i in range(N):
        for j in range(seg): (fa if j < seg*.55 else fb).append((i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j))
    for fs, m in ((fa, RED), (fb, WH)): o = mesh(v, fs, m, L, None, 80)
    lathe([(.05, 1.53), (.155, 1.555), (.165, 1.60), (.15, 1.64), (.10, 1.66)], SD, L, None, 24, 40)
    b = [(.0, 1.62), (.135, 1.66), (.150, 1.74), (.105, 2.05), (.05, 2.38), (0, 2.66)]; v = []; f = []
    for rr, y in b: v += [(rr*math.sin(a*math.pi/4), y, rr*math.cos(a*math.pi/4)) for a in range(8)]
    for i in range(len(b)-1): f += [(i*8+j, i*8+(j+1) % 8, i*8+8+(j+1) % 8, i*8+8+j) for j in range(8)]
    o = mesh(v, f, ST, L, None, 24); bb = bmesh.new(); bb.from_mesh(o.data); bmesh.ops.remove_doubles(bb, verts=bb.verts, dist=1e-5); bb.to_mesh(o.data); bb.free(); shade(o, 30)
    for n, k in (('l', 1), ('r', -1)):
        t = named('leg'+n, hip, T(k*.25, -.10, .0)); soft('k_thigh', DK, t, None, .18); lathe([(.13, -.06), (.215, -.05), (.225, .05), (.19, .12), (.12, .13)], SL, t, T(0, -.24, .02), 26)
        c = named('shin'+n, t, T(0, -.42, .0)); ball(.165, RED, c, T(0, .0, .075), 26); torus(.125, .022, DR, c, T(0, .0, .165)@R('x', 86), 26, 8); ball(.05, ST, c, T(0, 0, .235), 12); soft('k_shin', SD, c, None, .16); lathe([(.14, .03), (.195, .0), (.20, -.06), (.17, -.09)], ST, c, T(0, -.10, 0), 26, 45); torus(.150, .020, ST, c, T(0, -.385, 0), 26, 8)
        o = named('foot'+n, c, T(0, -.43, 0)); soft('k_shoe', SD, o, None, .18)
        for z, rr in ((.10, .128), (.20, .098)): torus(rr, .014, ST, o, T(0, -.045, z)@R('x', 90)@S(1, 1, .8), 20, 6)
    return root
def plazagun():
    """the cannon of the plaza: a fat blue-grey barrel, blue rings at the mouth and round the knob, reddish brown carriage with four small wheels. It points away from the player and up"""
    root = named('root'); FE = mat('iron', '#565c6e', .27, .35, .5, coat=.6); BL = mat('ring', '#2f74e6', .30, 0, .5, coat=.6); B2 = mat('ring2', '#5b9cf6', .30, 0, .5, coat=.6); DK = mat('neck', '#3b4158', .3, .35, .5, coat=.5); KN = mat('knob', '#8c93a6', .3, .5, .5); BO = mat('bore', '#121a30', .8)
    W = mat('wood', '#a4562f', .5, 0, .4, coat=.15); W2 = mat('cheek', '#8a4426', .52, 0, .4, coat=.12); WH = mat('wheel', '#a85c36', .46, 0, .4, coat=.2); HU = mat('hub', '#5d5f68', .35, .5, .5)
    g = named('gun', root); place(g, T(0, .42, .02)@R('x', -52))
    lathe([(0, -.40), (.13, -.398), (.178, -.375), (.212, -.31), (.232, -.21), (.238, -.09), (.232, .04), (.216, .16), (.197, .27), (.186, .36)], FE, g, None, 40, 60); torus(.190, .020, DK, g, T(0, .30, 0), 40, 10); lathe([(.186, .35), (.206, .36), (.214, .39), (.214, .45), (.204, .49), (.180, .51), (.160, .49)], BL, g, None, 40, 45); torus(.207, .010, B2, g, T(0, .415, 0), 40, 8); lathe([(.166, .50), (.150, .32), (0, .32)], BO, g, None, 24, 45)
    lathe([(.155, -.382), (.158, -.41), (.145, -.432), (.115, -.440), (.088, -.43), (.082, -.40)], BL, g, None, 36, 60); ball(.066, KN, g, T(0, -.445, 0), 16)
    for k in (1, -1):
        slab([(-.31, .09), (.31, .09), (.32, .19), (.22, .24), (.17, .36), (.05, .42), (-.10, .42), (-.20, .33), (-.31, .26)], .085, W2, root, T(k*.275, 0, 0)@R('y', 90), .022, 2); cyl(.05, .05, .05, HU, root, T(k*.31, .36, .0)@R('z', -k*90), 14, .01); box(.085, .10, .60, W, root, T(k*.325, .16, 0), .02, 2)
        for z in (-.25, .27):
            c = T(k*.37, .125, z)@R('z', -k*90); lathe([(0, -.045), (.105, -.045), (.123, -.03), (.127, 0), (.123, .03), (.105, .045), (.072, .045), (.066, .03), (0, .03)], WH, root, c, 26, 50); lathe([(.0, .062), (.034, .060), (.048, .045), (.05, .02)], HU, root, c, 16, 50)
    for z in (-.25, .27): box(.56, .08, .09, W, root, T(0, .13, z), .02, 2)
    return root
def wheat(out, n=8, w=.46, h=.80, px=190, tilt=34):
    """the tufts of the wheat field: n of them side by side, each in the shade of its neighbours:  ... -P plaza.py -- out.png wheat   then   python sheets.py wheat out.png site/assets/cannon"""
    s = reset(64); studio('#dfe8ff', .85); sun((.54, -1, -.45), 3.4, 6, '#fff1dc'); r = rng(5); MS = []
    for c in ('#a8660f', '#c9851a', '#e0a02a', '#efb845', '#f6cc66'):
        m = mat('wheat'+c, c, .45, 0, .35); MS.append(m)
    soil = mesh([(-40, 0, -5), (40, 0, -5), (40, 0, 5), (-40, 0, 5)], [(0, 3, 2, 1)], mat('earth', '#8a5a18', .95)); soil.visible_camera = False
    def tuft(cx, cz, own):
        V, F, K = [], [], []
        for i in range(44):
            a = r.random()*6.283; d = r.random()**.5*.115; x, z = cx+math.cos(a)*d, cz+math.sin(a)*d; L = r.uniform(.36, .66); b = r.random()*6.283; lean = r.uniform(.05, .34)*L; wd = r.uniform(.008, .016); ear = i % 4 == 0; px_, pz_ = -math.sin(b), math.cos(b); fx = (px_*.35+.94, pz_*.35); q = len(V); N = 6; col = int(np.clip(r.normal(2.1, 1.0), 0, 4))
            for j in range(N+1):
                u = j/N; o = lean*u**2.1; y = L*(u-.16*u**3*(lean/L)*2); ww = wd*(1-.9*u) if not ear else (.0045 if u < .68 else .0135*math.sin(min(1, (u-.62)/.38)*math.pi)**.7+.002); X, Z = x+math.cos(b)*o, z+math.sin(b)*o; V += [(X-fx[0]*ww, y, Z-fx[1]*ww), (X+fx[0]*ww, y, Z+fx[1]*ww)]
                if j: F.append((q+2*j-2, q+2*j-1, q+2*j+1, q+2*j)); K.append(min(4, col+(1 if ear and u > .6 else 0)))
        o = mesh(V, F, None, None, None, 80, 'tuft'); [o.data.materials.append(m) for m in MS]; o.data.polygons.foreach_set('material_index', K); o.visible_camera = own; return o
    for i in range(n):
        x = (i-(n-1)/2)*4
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if (a, b) != (0, 1): tuft(x+a*.17, b*.17, a == b == 0)
    W, H = round(w*px), round(h*px); A = np.zeros((H, W*n, 4), np.float32); t = math.radians(tilt); up = h/2-.10
    for i in range(n):
        c = ortho(tilt, w, h, px, ((i-(n-1)/2)*4, up/math.cos(t), 0)); render(out+'.p.png', transparent=True); q = bpy.data.images.load(out+'.p.png'); v = np.empty(W*H*4, np.float32); q.pixels.foreach_get(v); A[:, i*W:(i+1)*W] = v.reshape(H, W, 4)[::-1]; bpy.data.images.remove(q); bpy.data.objects.remove(c)
    os.remove(out+'.p.png'); im = bpy.data.images.new('sheet', W*n, H, alpha=True); im.pixels.foreach_set(A[::-1].ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('sheet', W*n, H)
MODELS = dict(brawler=brawler, lancer=lancer, plazagun=plazagun)
if __name__ == '__main__':
    out, nm, *r = args()
    if nm == 'wheat': wheat(out); sys.exit()
    tilt = float(r[0]) if r else 36; yaw = float(r[1]) if len(r) > 1 else 0; px = int(r[2]) if len(r) > 2 else 170; s = reset(40); studio(); sun((.54, -1, -.45), 3.1, 9, '#fff1dc'); catcher(0, 60, '#b9bac6'); root = MODELS[nm](); ob = bpy.data.objects
    if nm == 'brawler' and len(r) > 3:
        place(ob['armr'], T(-.66, 1.68-.97, 0)@R('z', -38)@R('x', -72)); place(ob['forer'], T(0, -.42, 0)@R('x', -88)); place(ob['mace'], T(0, -.10, .02)@R('x', 62)@R('z', 26)); place(ob['arml'], T(.66, .71, 0)@R('z', 22)@R('x', -12)); place(ob['forel'], T(0, -.42, 0)@R('x', -34))
    if nm == 'lancer' and len(r) > 3:
        place(ob['arml'], T(.68, .74, 0)@R('z', 24)@R('x', -20)); place(ob['forel'], T(0, -.40, 0)@R('x', -62)); place(ob['lance'], T(0, -.10, .03)@R('x', 20)@R('z', 40)); place(ob['armr'], T(-.68, .74, 0)@R('z', -22)@R('x', -8)); place(ob['forer'], T(0, -.40, 0)@R('x', -36)); place(ob['head'], T(0, 1.15, .27)@R('x', -26)@R('y', 6)); place(ob['chest'], T(0, .1, 0)@R('x', 10)); place(ob['lance'], T(0, -.10, .03)@R('x', 158)@R('z', 30)); place(ob['legr'], T(-.25, -.1, 0)@R('x', -24)); place(ob['shinr'], T(0, -.42, 0)@R('x', 20))
    h = 1.2 if nm == 'plazagun' else 3.6; ortho(tilt, h*1.05, h, px, (0, h*.36, 0), yaw=yaw); render(out, transparent=True)
