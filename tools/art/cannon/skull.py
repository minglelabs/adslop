"""The models of the eighth map: the skeleton that eats gates and its burning cleaver, the giant (a gold statue that turns blue, and a red one), the green dragon, the healer in the red hood, the pirate with his gatling gun, the little man seen from close by,
the big yellow one, the three slabs. Lengths are the game's; everything stands on y 0. export.py finds them through props.MODELS. BLOBS=<folder> says where bones.py has written its soft pieces."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, fork
from fork import named
def soft(name, m, par, M=None, keep=1.): return fork.soft(name, m, par, M, keep*min(1, kit.DETAIL)**2)          # what is good enough for a picture is three times too fine for the game
def B(name, parent, x=0, y=0, z=0, M=None): b = named(name, parent); place(b, T(x, y, z)@(M or Matrix())); return b
def teeth(par, n, rx, rz, z0, y, h, m, up=1, spread=62, w=.150):
    """a row of teeth on a bow: n of them, their roots at height y, h long"""
    for i in range(n):
        a = math.radians(spread*(2*i/(n-1)-1)); k = 1-.18*abs(2*i/(n-1)-1); x, z = rx*math.sin(a), z0+rz*math.cos(a)
        lathe([(0, 0), (.80, .05), (1, .35), (.96, .80), (.70, .97), (0, 1)], m, par, T(x, y, z)@R('y', math.degrees(a)*.9)@S(w*k*.5, h*(1-.12*abs(2*i/(n-1)-1))*up, .078), 10, 60, 'tooth')
def bones():
    """the skeleton, sitting in the road up to its waist, about 9.4 high. Its left side is the picture's right. clawl/clawr = open hands, gripl/gripr = closed ones, put aside by 4: the game moves them back and shows one of the two"""
    root = named('root'); SK = mat('skull', '#ece6db', .58, 0, .4); BO = mat('bone', '#c8bba8', .62, 0, .35); LI = mat('limb', '#e2dcd0', .55, 0, .4); TO = mat('tooth', '#e9dcc0', .4, 0, .5); GU = mat('gum', '#6d5a4c', .7)
    hip = B('hip', root, 0, .30, 0); cage = B('cage', hip, 0, -.30, 0); soft('sk_cage', BO, cage, None, .20)
    neck = B('neck', cage, 0, 4.42, -.30); soft('sk_neck', BO, neck, T(0, 1.18, .30), .5); sk = B('skull', neck, 0, 1.18, .30); wide = S(1.12, 1, 1.05); sk = B('face', sk, M=wide); soft('sk_skull', SK, sk, None, .22)
    teeth(sk, 12, .52, .50, .96, .32, .20, TO, -1, 74); jaw = B('jaw', sk, 0, .62, -.02); soft('sk_jaw', SK, jaw, None, .45); teeth(jaw, 11, .50, .48, .95, -.60, .20, TO, 1, 72)
    for n, k in (('l', 1), ('r', -1)):
        a = B('arm'+n, cage, k*2.16, 4.44, .22, R('z', k*58)@R('x', -10)); soft('sk_hume', LI, a, None, .4); f = B('fore'+n, a, 0, -2.86, 0, R('z', -k*20)@R('x', -30)); soft('sk_fore', LI, f, None, .4); h = B('hand'+n, f, 0, -2.52, 0)
        c = B('claw'+n, h); soft('sk_claw', LI, c, S(k, 1, 1), .42); g = B('grip'+n, h, k*4); soft('sk_grip', LI, g, S(k, 1, 1), .42)       # the closed hand stands aside so that the two do not darken each other
    return root
def cleaver():
    """a slab of cooling lava on a thick stick, 3.6 long: the grip at 0, the blade up along y, its edge towards +x"""
    root = named('root'); RK = mat('rock', '#4b4a52', .85, .1, .3); LV = mat('lava', '#ff8a1c', 2., 0, 0); WD = mat('wood', '#5a3a26', .75, 0, .3); WD2 = mat('band', '#3c2618', .8)
    lathe([(0, -.62), (.12, -.62), (.150, -.56), (.140, -.2), (.128, .5), (.150, 1.2), (.165, 1.62), (0, 1.62)], WD, root, None, 12, 30); [lathe([(.10, -.05), (.168, -.05), (.176, 0), (.168, .05), (.10, .05)], WD2, root, T(0, y, 0), 12, 30) for y in (-.50, .62, 1.30)]
    out = [(-.18, 1.42), (.05, 1.30), (.42, 1.36), (.86, 1.24), (1.02, 1.62), (.92, 2.05), (1.06, 2.5), (.82, 2.95), (.60, 3.42), (.28, 3.14), (.04, 3.26), (-.16, 2.84), (-.10, 2.3), (-.26, 1.9)]; r = rng(5); n = len(out); c = np.mean(out, 0)
    # two plates of rock around a glowing core, cracks of light running over them, splinters standing up from them
    rim = [tuple(c+(np.array(q)-c)*1.05) for q in out]; slab(rim, .10, LV, root, None, .02, 1); up = lambda o: (lambda b: (b.from_mesh(o.data), bmesh.ops.recalc_face_normals(b, faces=b.faces), b.to_mesh(o.data), b.free()))(bmesh.new())
    for s in (1, -1):
        mid = [tuple(c+(np.array(q)-c)*.72+r.uniform(-.05, .05, 2)) for q in out]; v = [(x, y, 0) for x, y in out]+[(x, y, s*.085) for x, y in mid]+[(c[0], c[1], s*(.125))]; f = [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]+[(n+i, n+(i+1) % n, 2*n) for i in range(n)]; up(mesh(v, f, RK, root, T(0, 0, s*.04)))
        crack = lambda pts, w: tube([(x, y, s*(.128 if k else .100)) for k, (x, y) in enumerate(pts)], [w]*(len(pts)-1)+[w*.2], LV, root, None, 5, .5)
        for a in range(n): p0 = np.array(out[a]); p1 = c+(p0-c)*r.uniform(.20, .55)+r.uniform(-.12, .12, 2); crack([p0+(p1-p0)*t+(r.uniform(-.075, .075, 2) if 0 < t < 1 else 0) for t in (0, .28, .52, .78, 1)], .024)
        for i in range(9): a = r.uniform(0, 2*math.pi); q = c+np.array([math.cos(a)*.42, math.sin(a)*.95])*r.uniform(.2, .8); k = r.uniform(.07, .14); w = [q+k*np.array([math.cos(b), math.sin(b)*1.4])*r.uniform(.7, 1.2) for b in (0, 1.5, 3.0, 4.6)]; up(mesh([(x, y, s*.10) for x, y in w]+[(q[0], q[1], s*(.17+.04*r.random()))], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (0, 1, 2, 3)], RK, root))
    return root
def titan():
    """the giant, 2.4 high, in his own colours: blue, a crest of pale hair, torn golden trousers. The statue on the slab is the same one in gold (the game paints him), with round bolts all over him: the bones named stud... The red one of the road has more hair: the game makes the bone 'mane' bigger"""
    root = named('root'); SK = mat('skin', '#2f86ea', .42, 0, .45, coat=.18); HA = mat('hair', '#f4e8d2', .6, 0, .3); PA = mat('pants', '#c98d22', .40, .35, .5, coat=.2); BL = mat('belt', '#8a5a12', .45, .3, .5); EY = mat('eye', '#f6fbff', .3); DK = mat('dark', '#12234a', .6); ST = mat('stud', '#e2a024', .28, .55, .5, coat=.4)
    hip = B('hip', root, 0, .92, 0); soft('gi_pants', PA, hip, T(0, -.92, 0), .40); torus(.225, .030, BL, hip, T(0, .085, .0)@S(1.05, 1, .82), 26, 8)
    ch = B('chest', hip, 0, .16, 0); soft('gi_torso', SK, ch, T(0, -1.08, 0), .24); hd = B('head', ch, 0, .70, .06, S(1.12)); soft('gi_head', SK, hd, None, .40); m = B('mane', hd, 0, .05, .0, S(.80)); soft('gi_mane', HA, m, None, .42)
    for k in (1, -1): ball(1, EY, hd, T(k*.058, .128, .196)@S(.026, .015, .014), 10); ball(1, DK, hd, T(k*.055, .127, .207)@S(.009, .011, .006), 8); limb((k*.020, .150, .218), (k*.098, .176, .186), .013, .010, DK, hd, None, 8)
    tube([(-.05, .034, .207), (0, .026, .222), (.05, .034, .207)], .008, DK, hd, None, 6)
    def stud(par, x, y, z, r=.052, ax=None):
        s = B('stud', par); M = T(x, y, z)@Vector((x*.4 if ax is None else ax[0], .05 if ax is None else ax[1], z if ax is None else ax[2])).to_track_quat('Y', 'Z').to_matrix().to_4x4(); lathe([(0, .026), (r*.42, .024), (r*.55, .006), (r*.74, .010), (r, .004), (r*1.05, -.02)], ST, s, M, 14, 40, 'stud')
    for k in (1, -1):
        stud(ch, k*.20, .435, .272); stud(ch, k*.40, .575, .105, .046); stud(ch, k*.29, .20, .150, .042)
        a = B('arml' if k > 0 else 'armr', ch, k*.525, .54, -.035, R('z', k*30)@R('x', -8)@S(1.20)); soft('gi_arm', SK, a, S(k, 1, 1), .36); stud(a, k*.150, -.02, .085, .046, (k*.8, .1, .5)); stud(a, k*.075, -.26, .135, .036, (k*.35, 0, .9))
        f = B('forel' if k > 0 else 'forer', a, 0, -.44, 0, R('z', -k*30)@R('x', -34)@S(1.06)); soft('gi_fore', SK, f, S(k, 1, 1), .36); stud(f, k*.112, -.10, .055, .036, (k*.8, 0, .5)); h = B('handl' if k > 0 else 'handr', f, 0, -.40, 0, S(1.16)); soft('gi_fist', SK, h, S(k, 1, 1), .36)
        l = B('legl' if k > 0 else 'legr', hip, k*.135, -.10, 0, R('z', k*9)); soft('gi_thigh', PA, l, None, .36); s = B('shinl' if k > 0 else 'shinr', l, 0, -.33, 0, R('z', -k*7)); soft('gi_shin', SK, s, None, .36); stud(s, 0, -.03, .088, .036, (0, 0, 1))
        for i in range(5): t = math.radians(-60+i*48+(k > 0)*12); spike(.036, .085+.03*(i % 2), PA, l, T(.098*math.sin(t), -.285, .098*math.cos(t))@R('x', 180), 6)         # the torn hem
    for i in range(7): t = math.radians(-78+i*26); spike(.05, .13+.05*(i % 2), PA, hip, T(.215*math.sin(t), -.09, .165*math.cos(t))@R('x', 180), 6)
    return root
def drake():
    """the soft green dragon, 1.8 high"""
    root = named('root'); G = mat('green', '#35c64a', .34, 0, .5, coat=.45); BE = mat('belly', '#efd9a4', .5, 0, .4, coat=.1); Y = mat('fin', '#ffb81e', .42, 0, .5, coat=.2); W = mat('claw', '#fff6e4', .4); E = mat('eye', '#231338', .15, 0, .6, coat=.9); I = mat('iris', '#6a3fc0', .2, 0, .6, coat=.8); M_ = mat('mouth', '#7d2440', .6)
    b = B('body', root); soft('dr_body', G, b, None, .34); soft('dr_belly', BE, b, None, .4); f = soft('dr_fin', Y, b, None, .5); h = B('head', b, 0, 1.0, .02); soft('dr_head', G, h, None, .32); j = B('jaw', h, 0, .02, -.02); soft('dr_jaw', BE, j, None, .4); ball(1, M_, j, T(0, .11, .24)@S(.27, .035, .36), 16)
    for i, (y, z, r, l) in enumerate(((.78, -.10, .155, .32), (.56, -.36, .14, .28))): lathe([(r*(1-t)**.8, l*t) for t in np.linspace(0, 1, 7)], Y, h, T(0, y, z)@R('x', -28-34*i)@S(.42, 1, 1), 12, 60)
    for k in (1, -1):
        ball(1, E, h, T(k*.345, .46, .285)@R('y', k*50)@R('x', -4)@S(.108, .150, .055), 20); ball(1, I, h, T(k*.360, .425, .298)@R('y', k*50)@S(.078, .088, .052), 16); ball(.030, W, h, T(k*.362, .53, .338), 10); ball(.014, W, h, T(k*.392, .42, .335), 8)
        a = B('arml' if k > 0 else 'armr', b, k*.285, .78, .08, R('z', k*38)@R('x', -34)); soft('dr_arm', G, a, None, .4); soft('dr_claw', W, a, T(0, -.36, .10)@R('x', 40), .6)
        l = B('legl' if k > 0 else 'legr', b, k*.27, .29, .05, R('y', k*14)); soft('dr_leg', G, l, None, .4); soft('dr_claw', W, l, T(0, -.225, .265)@S(1.35), .6)
        for i in range(2): ball(1, W, h, T(k*(.155+.09*i), .125, .70-.07*i)@S(.030, .055, .026), 8)
    return root
def healer():
    """the healer: a red hood like a mushroom with white crosses and pale dots, a dark little body in it with two eyes, a banner in one hand, bottles on the ring of water around it"""
    root = named('root'); RD = mat('hood', '#b3202c', .42, 0, .45, coat=.3); DR = mat('hood2', '#7d1420', .55); W = mat('cross', '#f6f3f0', .4); DO = mat('dot', '#e9b7a4', .5); K = mat('body', '#2b1b2c', .7); E = mat('eye', '#ffe27a', 2., 0, 0); P = mat('potion', '#ff4d86', .2, 0, .6, coat=.9); GL = mat('glass', '#ffd9e4', .15, 0, .6, coat=.9); WD = mat('stick', '#6d4028', .6)
    h = B('hood', root); soft('he_hood', RD, h, None, .22); b = B('body', root); soft('he_body', K, b, None, .3)
    def cross(par, M, s, d=.05):
        for a in (0, 90): box(s*.36, s, d, W, par, M@R('z', a), d*.4, 2)
    cross(h, T(0, 1.335, .455)@R('x', -40), .30); cross(h, T(-.44, .62, .26)@R('y', -62)@R('x', -6), .26); cross(h, T(.44, .62, .26)@R('y', 62)@R('x', -6), .26)
    for x, y, z, r, a, c in ((.30, 1.22, .40, .085, 32, -30), (.42, 1.02, .34, .060, 48, -14), (-.33, 1.22, .38, .070, -34, -30), (-.46, 1.02, .30, .050, -52, -12), (.14, 1.55, .16, .055, 30, -46), (-.12, 1.58, .14, .045, -30, -46)): ball(1, DO, h, T(x, y, z)@R('y', a)@R('x', c)@S(r, r, .035), 14)
    for k in (1, -1): ball(1, E, b, T(k*.10, .90, .325)@S(.038, .055, .02), 10)
    s = B('staff', root, -.86, 0, .22); limb((0, .02, 0), (0, 1.62, 0), .035, .035, WD, s, None, 8); slab([(-.27, 0), (.27, 0), (.31, .30), (.22, .66), (0, .78), (-.22, .66), (-.31, .30)], .10, RD, s, T(0, .98, 0), .03, 2); cross(s, T(0, 1.36, .055), .34, .06)
    for x, z, k in ((.88, .42, 1), (-.52, .84, .8), (.40, .92, .9), (1.02, -.10, .7)):
        q = T(x, 0, z)@S(k); lathe([(0, 0), (.10, 0), (.130, .03), (.135, .11), (.10, .19), (.045, .23), (0, .23)], P, root, q, 14, 60); lathe([(.042, .22), (.042, .32), (.058, .335), (.058, .36), (0, .36)], GL, root, q, 12, 50); cyl(.036, .036, .05, WD, root, q@T(0, .355, 0), 8)
    return root
def corsair():
    """the skull pirate with his gatling gun, .78 high. He looks up the road, away from the player: the game turns him"""
    root = named('root'); HT = mat('hat', '#3d3f9e', .30, 0, .5, coat=.55); TR = mat('trim', '#f0c43a', .35, .3, .5, coat=.3); SK = mat('skull', '#f1ede4', .5, 0, .4); EY = mat('eye', '#1f7a3c', .5); CO = mat('coat', '#6b4226', .62, 0, .35); PA = mat('pants', '#2f8a3a', .6); BO = mat('boot', '#7a4bb0', .5, 0, .4, coat=.2); GN = mat('gun', '#35d043', .25, .1, .6, coat=.7); BK = mat('barrel', '#1b1c22', .35, .4, .5, coat=.3)
    b = B('body', root); soft('pi_coat', CO, b, None, .16); torus(.113, .016, TR, b, T(0, .270, 0), 16, 6); box(.06, .05, .02, TR, b, T(0, .270, .118), .006, 1)
    h = B('head', b, 0, .43, .01); soft('pi_head', SK, h, None, .20); [ball(1, EY, h, T(k*.055, .084, .098)@S(.032, .034, .018), 8) for k in (1, -1)]
    for i in range(5): box(.020, .030, .014, SK, h, T((i-2)*.025, -.018, .118-.006*abs(i-2)), .003, 1)
    ht = B('hat', h, 0, .160, -.012, R('x', -7)@S(1.16)); soft('pi_hat', HT, ht, None, .07); soft('pi_dome', HT, ht, T(0, .012, 0), .20)
    edge = []
    for i in range(48): a = i/48*2*math.pi; r = .285+.050*math.cos(3*a)+.012*math.cos(a); edge.append((r*math.sin(a), .045+.085*(1-math.cos(3*a))*.5*1.35, r*math.cos(a)))
    tube(edge, .017, TR, ht, None, 6, closed=True)
    for k in (1, -1):
        a = B('arml' if k > 0 else 'armr', b, k*.140, .365, .02); soft('pi_arm', CO, a, S(k, 1, 1), .22)
        l = B('legl' if k > 0 else 'legr', b, k*.070, .200, 0); soft('pi_leg', PA, l, None, .3); s = B('bootl' if k > 0 else 'bootr', l, 0, -.135, .0); soft('pi_boot', BO, s, None, .34)
    g = B('gun', b, 0, .225, .16, R('x', 82)); lathe([(0, -.13), (.062, -.13), (.082, -.10), (.086, .06), (.078, .13), (.060, .15), (0, .15)], GN, g, None, 14, 50); lathe([(.060, .13), (.088, .135), (.088, .165), (.06, .17)], BK, g, None, 14, 40); spin = B('spin', g)
    for i in range(6): a = i*math.pi/3; cyl(.0215, .0215, .24, BK, spin, T(.050*math.cos(a), .15, .050*math.sin(a)), 7)
    lathe([(.040, .33), (.078, .33), (.078, .355), (.04, .355)], BK, spin, None, 12, 40); limb((-.10, .02, .05), (.10, .02, .05), .016, .016, BK, g, None, 6); return root
def pal():
    """the little man who pushes the gate in the first picture, 1 high"""
    root = named('root'); A = mat('blue', '#2f8bf2', .42, 0, .5, coat=.25); W = mat('white', '#ffffff', .25, 0, .5, coat=.5); K = mat('pupil', '#0a0a12', .2, 0, .6, coat=.8); H = mat('palm', '#7db9fa', .45, 0, .45, coat=.2)
    b = B('body', root); soft('pal_body', A, b, None, .3)
    for k in (1, -1):
        ball(1, W, b, T(k*.083, .735, .160)@R('y', k*22)@S(.072, .078, .042), 18); ball(1, K, b, T(k*.076, .728, .197)@R('y', k*20)@S(.027, .031, .014), 12)
        a = B('arml' if k > 0 else 'armr', b, k*.115, .490, 0); soft('pal_arm', A, a, None, .4); f = B('forel' if k > 0 else 'forer', a, 0, -.20, 0); soft('pal_fore', A, f, None, .4); h = B('handl' if k > 0 else 'handr', f, 0, -.175, 0); soft('pal_hand', H, h, S(k, 1, 1), .4)
        l = B('legl' if k > 0 else 'legr', b, k*.066, .285, 0); soft('pal_leg', A, l, None, .4); s = B('shinl' if k > 0 else 'shinr', l, 0, -.120, 0); soft('pal_shin', A, s, None, .4)
    return root
def kong():
    """the big yellow one, 1.8 high on his fists: red bands around his wrists, a red star of a hood, red trousers"""
    root = named('root'); Y = mat('yellow', '#fbd51c', .42, 0, .45, coat=.22); Rr = mat('red', '#e3231f', .45, 0, .45, coat=.2); K = mat('eye', '#3a1408', .4)
    hip = B('hip', root, 0, .66, -.40); soft('go_pants', Rr, hip, T(0, -.66, .40), .34); ch = B('chest', hip, 0, .30, .10); soft('go_body', Y, ch, T(0, -.96, .30), .26); hd = B('head', ch, 0, .24, .50, S(1.10)); soft('go_head', Y, hd, None, .32); soft('go_crest', Rr, hd, T(0, -.02, .0)@S(1.30, 1.22, 1.08), .34)
    for k in (1, -1): ball(1, K, hd, T(k*.078, .038, .348)@R('y', k*14)@S(.038, .030, .018), 12); limb((k*.030, .078, .378), (k*.140, .118, .330), .017, .013, K, hd, None, 8)
    tube([(-.09, -.128, .375), (0, -.142, .408), (.09, -.128, .375)], .011, K, hd, None, 6)
    for n, k in (('l', 1), ('r', -1)):
        a = B('arm'+n, ch, k*.60, .40, .22, R('z', k*36)); soft('go_arm', Y, a, S(k, 1, 1), .28); f = B('fore'+n, a, k*.02, -.60, 0, R('z', -k*36)); soft('go_fore', Y, f, S(k, 1, 1), .32); soft('go_band', Rr, f, T(-k*.02, -.24, .015)@R('z', -k*4), .24); h = B('hand'+n, f, -k*.045, -.44, .03); soft('go_fist', Y, h, S(k, 1, 1), .34)
        l = B('leg'+n, hip, k*.185, -.32, .01); soft('go_leg', Y, l, None, .4)
    return root
def plinth(w, d, h, slope, top, side, step):
    """a slab one breaks: a step, a body with a broad sloping rim, a flat top. It stands with its middle on 0, 0"""
    root = named('root'); A = mat('top', top, .55, .1, .45); C_ = mat('side', side, .5, .15, .45, coat=.1); D = mat('step', step, .6, .1, .4); u = h*.30
    def tier(x0, z0, y0, x1, z1, y1, m, bev): v = [(sx*x, y, sz*z) for x, y, z in ((x0/2, y0, z0/2), (x1/2, y1, z1/2)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = mesh(v, [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, root); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); bevel(o, bev, 2)
    tier(w, d, 0, w, d, u*.55, D, .012); tier(w-.05, d-.05, u*.55, w-.05, d-.05, u, C_, .012); tier(w-.09, d-.09, u, w-.09-2*slope, d-.09-2*slope, h, C_, .016); tier(w-.12-2*slope, d-.12-2*slope, h-.01, w-.14-2*slope, d-.14-2*slope, h+.022, A, .010); return root
def slab5(): return plinth(2.02, 1.76, .40, .30, '#b08254', '#8d5c37', '#6d4226')
def slab99(): return plinth(2.02, 1.70, .46, .26, '#d4d6de', '#b4b7c4', '#8d90a0')
def slab599(): return plinth(2.06, 1.70, .92, .20, '#f0a81e', '#e2900f', '#a8620a')
MODELS = dict(bones=bones, cleaver=cleaver, titan=titan, drake=drake, healer=healer, corsair=corsair, pal=pal, kong=kong, slab5=slab5, slab99=slab99, slab599=slab599)
