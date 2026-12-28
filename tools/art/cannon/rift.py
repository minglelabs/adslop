"""The models of the tenth map: the boy of fire and his bomb, the boy of slime and his pot, the boy of lightning and his golden box, the octopus with the sunglasses, the skeleton's axe, a bush of the desert. Lengths are the game's; everything stands on y 0.
export.py finds them through props.MODELS. BLOBS=<folder> says where rift_soft.py has written its soft pieces."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit, fork
from fork import named
def soft(name, m, par, M=None, keep=1.): return fork.soft(name, m, par, M, keep*min(1, kit.DETAIL)**2)
def fine(pts, n):
    """n + 1 points on a smooth line through the given ones"""
    P = np.array([pts[0]]+list(pts)+[pts[-1]], float); o = []
    for i in range(n+1):
        t = i/n*(len(pts)-1); k = min(int(t), len(pts)-2); u = t-k; a, b, c, d = P[k:k+4]; o.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
    return o
def B(name, parent, x=0, y=0, z=0, M=None): b = named(name, parent); place(b, T(x, y, z)@(M or Matrix())); return b
def boy(arm, skin, eye, limb=None, tall=False):
    """1 high. The bones: body, head (turns on the neck), arml/armr, legl/legr"""
    root = named('root'); body = B('body', root, 0, .24, 0); soft('im_body', skin, body, T(0, -.24, 0), .5); head = B('head', body, 0, .23, 0); soft('im_head', skin, head, T(0, -.47, 0), .42)
    for n, k in (('l', 1), ('r', -1)):
        if tall: ball(1, eye, head, T(k*.080, .172, .186)@R('y', k*22)@S(.027, .050, .022), 16)
        else: ball(1, eye, head, T(k*.086, .170, .182)@R('y', k*24)@R('z', k*22)@S(.046, .027, .022), 16)
        a = B('arm'+n, body, k*.100, .175, 0); soft(arm, skin, a, S(k, 1, 1), .5); l = B('leg'+n, root, k*.062, .225, 0); soft('im_leg', limb or skin, l, S(k, 1, 1), .5)
    return root
def ember(): return boy('im_box', mat('skin', '#1c1212', .38, 0, .5, coat=.3), mat('eye', '#ffb23c', 1., 0, 0), mat('limb', '#e8531a', .7, 0, .2), True)
def ooze(): return boy('im_hang', mat('skin', '#4bd32c', .30, 0, .5, coat=.5), mat('eye', '#f2ffb4', 1., 0, 0))
def bolt(): return boy('im_wide', mat('skin', '#f7b01c', .34, 0, .5, coat=.4), mat('eye', '#8fa3b8', .35, 0, .5))
def bomb():
    """a black ball .76 in radius, its cap to the right, a fuse whose end (the bone 'tip') burns"""
    root = named('root'); SH = mat('shell', '#16141a', .16, .1, .6, coat=.6); CA = mat('cap', '#241d1e', .4, .2, .5); FU = mat('fuse', '#4a3428', .9)
    ball(.76, SH, root, T(0, .75, 0), 44); M = T(0, .75, 0)@R('z', -68)@R('x', 8); cyl(.26, .25, .17, CA, root, M@T(0, .69, 0), 26, .03); q = [(.86, 1.05, .10), (1.02, 1.10, .08), (1.14, 1.24, .05), (1.15, 1.42, .02), (1.09, 1.55, 0)]; tube(fine(q, 14), [.034-.008*i/14 for i in range(15)], FU, root, None, 8); B('tip', root, 1.08, 1.60, 0)
    return root
def pot():
    """a green barrel with thick rings and a wide rim, full to the brim, in a pool of what has run over; 1.2 high"""
    root = named('root'); PO = mat('pot', '#a8d42c', .30, 0, .5, coat=.45); RI = mat('ring', '#c3e63c', .28, 0, .5, coat=.5); LI = mat('slime', '#6fd83a', .14, 0, .6, coat=.6); DK = mat('mark', '#3c5a1c', .6)
    lathe([(0, 0), (.44, 0), (.50, .03), (.51, .10), (.485, .17), (.452, .22), (.435, .30), (.445, .40), (.470, .47), (.478, .53), (.460, .60), (.432, .66), (.425, .74), (.440, .84), (.475, .92), (.470, 1.10), (.0, 1.10)], PO, root, None, 40, 60)
    torus(.475, .085, RI, root, T(0, 1.10, 0)@S(1, 1.15, 1), 44, 14); torus(.452, .046, RI, root, T(0, .52, 0), 40, 10); torus(.470, .050, RI, root, T(0, .085, 0), 40, 10)
    lathe([(0, 1.125), (.20, 1.13), (.38, 1.12), (.42, 1.10)], LI, root, None, 32, 70); M = T(0, .79, .432); mesh([(-.075, .03, 0), (0, .055, .008), (.075, .03, 0), (.02, -.05, .004), (-.02, -.05, .004)], [(0, 1, 2, 3, 4)][::1], DK, root, M)
    r = rng(4); n = 72; f = lambda a: 1.0+.20*math.sin(3*a+.8)+.13*math.sin(5*a+2.1)+.07*math.sin(9*a+.5); prof = [(0, .030), (.70, .032), (.90, .028), (.97, .016), (1.0, .0)]; v = []; F = []
    for i in range(n):
        a = i/n*2*math.pi; k = f(a)*.94
        for q, h in prof: v.append((math.sin(a)*q*k, h, math.cos(a)*q*k+.10*q))
    m = len(prof)
    for i in range(n):
        for j in range(m-1): F.append((i*m+j, ((i+1) % n)*m+j, ((i+1) % n)*m+j+1, i*m+j+1)[::-1])
    p = B('pool', root); mesh(v, F, LI, p, None, 60, 'pool'); return root
def coffer():
    """the golden box: 1.74 wide, its front at z 0, a steel plate on it with a red knob and a blue ring; the boy stands on y 1.05"""
    root = named('root'); BX = mat('box', '#efae1c', .34, .1, .5, coat=.3); FR = mat('frame', '#ffd545', .30, .1, .5, coat=.4); PL = mat('plate', '#a3a6ac', .34, .55, .5, coat=.2); RE = mat('red', '#d8342c', .3, 0, .5, coat=.5); BL = mat('ring', '#3558e0', .3, 0, .5, coat=.5)
    box(1.66, .90, 1.66, BX, root, T(0, .45, -.88), .05)
    for x in (-.80, .80): box(.14, .90, .14, FR, root, T(x, .45, -.08), .035); box(.14, .90, .14, FR, root, T(x, .45, -1.68), .035)
    box(1.74, .13, .14, FR, root, T(0, .065, -.08), .035); box(1.92, .17, 1.90, PL, root, T(0, .96, -.88), .045); box(1.62, .02, 1.60, mat('steel', '#b4b8be', .30, .6, .5), root, T(0, 1.05, -.88), .008)
    cyl(.15, .13, .07, RE, root, T(-.56, 1.05, -.38), 24, .02); torus(.15, .035, BL, root, T(.56, 1.075, -.34), 28, 10); cyl(.12, .12, .03, mat('hub', '#6f86ea', .3, 0, .5), root, T(.56, 1.05, -.34), 24, .01); return root
def octo():
    """2.3 high. The bones: head (hood and face), arm0..arm5"""
    H0 = .20; root = named('root'); HO = mat('hood', '#cc4a38', .30, 0, .5, coat=.45); FA = mat('face', '#a5173a', .30, 0, .5, coat=.45); SP = mat('spot', '#ee9a84', .4, 0, .4, coat=.3); GL = mat('glass', '#100e12', .10, 0, .6, coat=.8); WH = mat('white', '#ecebea', .45, 0, .4); YE = mat('eye', '#ffe11e', .3, 0, .4, coat=.4); DK = mat('dark', '#17060c', .7); LI = mat('lip', '#c02350', .28, 0, .5, coat=.5); AR = mat('arm', '#b8204a', .30, 0, .5, coat=.45); SU = mat('sucker', '#f0a0b4', .4, 0, .4)
    h = B('head', root); soft('oc_hood', HO, h, T(0, H0, 0), .30); soft('oc_face', FA, h, None, .34); soft('oc_lip', LI, h, T(-.12, .20, .80)@R('y', -8)@S(1.05), .5); ball(1, DK, h, T(-.13, .16, .92)@S(.10, .10, .05), 16)
    # how far out the hood is at a height, and what lies flat on it
    def on(a, y, lift=0.):
        r = np.interp(y, [.70, .80, .92, 1.10, 1.32, 1.56, 1.80, 2.02, 2.18], [1.045, 1.040, .975, .865, .735, .610, .495, .385, .275])+lift; a = math.radians(a); s = .60; return T(r*math.sin(a), y+H0, r*math.cos(a))@R('y', math.degrees(a))@R('x', -math.degrees(math.atan(s)))
    def disc(a, y, rx, ry, m, rz=0, d=.028): ball(1, m, h, on(a, y, -.012)@R('z', rz)@S(rx, ry, d), 24)
    def strip(a, y, w, l, rz): box(w, l, .05, WH, h, on(a, y, .018)@R('z', rz), .014, 2)
    disc(16, 1.52, .235, .235, SP); strip(16, 1.52, .12, .50, 6); strip(16, 1.52, .12, .46, 94); disc(30, 1.20, .085, .125, SP, 12); disc(20, 1.10, .078, .105, SP, 6); disc(38, .98, .125, .205, SP, 14); strip(-34, 1.02, .13, .46, 30); strip(-34, 1.02, .13, .34, -58); strip(-40, .84, .12, .34, 4)
    # the glasses: two drops of black glass that slide down his nose, the yellow of an eye beside each
    def lens(k, x, y, rz):
        o = [(math.cos(t)*.33*(1+.10*math.cos(t)), math.sin(t)*.24*(1-.18*math.cos(t))+(.05 if math.sin(t) > 0 else 0)*math.cos(t)) for t in np.linspace(0, 2*math.pi, 28, endpoint=False)]; slab([(k*u, v) for u, v in (o if k > 0 else o[::-1])], .07, GL, h, T(x, y, .885-.30*x*x)@R('y', x*46)@R('x', -4)@R('z', rz), .025, 2)
    lens(1, .34, .60, -16); lens(-1, -.42, .66, 14); limb((-.16, .70, .90), (.08, .68, .91), .035, .035, GL, h, None, 10)
    for x, y, z, a, r in ((.56, .66, .63, 40, .235), (-.66, .74, .50, -52, .17)): ball(1, YE, h, T(x, y, z)@R('y', a)@R('z', -20 if x > 0 else 24)@S(r, r, .10), 22)
    [box(.22, .19, .05, WH, h, T(.835*math.sin(a), .24+.10*q, .03+.775*math.cos(a))@R('y', math.degrees(a))@R('z', 9)@R('x', 12), .02, 2) for q, a in enumerate((.34, .58, .82))]
    # the arms: they come out of the water, turn over and end in a leaf
    def arm(i, pts, r0, leaf, side=1):
        b = B('arm%d' % i, root, *pts[0]); c = [np.array(v) for v in fine([np.array(p)-np.array(pts[0]) for p in pts], 22)]; n = len(c); tube(c, [r0*(1-.62*(k/(n-1))**1.2) for k in range(n)], AR, b, None, 14)
        for k in range(3, n-2, 2):
            t = c[k+1]-c[k-1]; t = t/np.linalg.norm(t); s = np.cross(t, [0, 1, 0]); s = s/(np.linalg.norm(s)+1e-9)*side; r = r0*(1-.62*(k/(n-1))**1.2); p = c[k]+s*r*.86; ball(1, SU, b, Matrix.Translation(Vector(p))@Vector(s).to_track_quat('Z', 'Y').to_matrix().to_4x4()@S(r*.62, r*.62, r*.30), 12)
        if leaf: ball(1, AR, b, Matrix.Translation(Vector(c[-1]))@Vector(c[-1]-c[-3]).to_track_quat('Y', 'Z').to_matrix().to_4x4()@S(leaf*.72, leaf, leaf*.42), 18)
    arm(0, [(1.02, -.15, .55), (1.42, .15, .80), (1.72, .40, .95), (1.86, .72, .98)], .17, .30); arm(1, [(-1.0, -.15, .60), (-1.42, .30, 1.05), (-1.55, .95, 1.35), (-1.42, 1.45, 1.45), (-1.20, 1.60, 1.30)], .22, 0, -1); arm(2, [(-.62, -.10, .80), (-.86, .06, 1.05), (-1.06, .02, 1.30), (-1.20, -.15, 1.45)], .20, 0); arm(3, [(.55, -.12, .85), (.66, .05, 1.12), (.62, -.02, 1.42), (.50, -.20, 1.6)], .19, 0); arm(4, [(1.0, -.15, -.5), (1.45, .25, -.72), (1.75, .60, -.80), (1.80, 1.0, -.72)], .17, .26, -1); arm(5, [(-1.0, -.15, -.5), (-1.40, .20, -.75), (-1.75, .30, -.85), (-2.0, .05, -.90)], .18, 0)
    return root
def axe():
    """the skeleton's axe, the grip at 0, the stick along y, the edge towards +x. The bone 'blade' is at (0, 1.05) like the sword's of the eighth map"""
    root = named('root'); RK = mat('rock', '#70747c', .50, .35, .4); WD = mat('wood', '#4a3630', .74, 0, .25); RU = mat('vein', '#8a4030', .8, 0, 0); ED = mat('edge', '#a4a8ae', .42, .5, .4)
    lathe([(0, -.62), (.20, -.62), (.245, -.52), (.225, -.1), (.215, .6), (.225, 1.5), (.250, 2.4), (.255, 2.95), (.21, 3.08), (0, 3.10)], WD, root, None, 16, 30); [torus(.232, .030, RU, root, T(0, y, 0), 18, 8) for y in (1.62, 2.78)]
    up = B('blade', root, 0, 1.05, 0); soft('ax_blade', RK, up, T(0, -1.05, 0), .5); r = rng(9)
    for s in (1, -1):
        for x, y, a, l in ((.10, 2.62, 20, .5), (.45, 2.20, 100, .5), (.72, 1.60, 70, .55), (1.05, 1.30, 118, .46), (.30, 1.90, 30, .44)):
            q = [np.array([x, y-1.05])]; b = math.radians(a)
            for i in range(4): b += r.uniform(-.6, .6); q.append(q[-1]+l/4*np.array([math.cos(b), math.sin(b)]))
            tube([(u, v, s*(.250-.205*max(0, min(1, (u+.05)/1.41))**1.1)) for u, v in q], [.012, .026, .022, .016, .006], RU, up, None, 6, .4)
    return root
def gorge():
    """the canyon of the broken road (rift_land.py cut it out of the grid), thinned out. Its one material is painted by the game: the picture of the ground on what looks up, layered stone on what does not"""
    root = named('root'); o = soft('gorge', mat('stone', '#8a5f3b', .95), root); o.data.flip_normals(); shade(o); k = o.modifiers.new('few', 'DECIMATE'); k.ratio = 28000/max(28000, len(o.data.polygons)); w = o.modifiers.new('edge', 'EDGE_SPLIT'); w.split_angle = math.radians(52); return root
def hips():
    """what the skeleton of the eighth map lacks below his ribs: the pelvis (it stands on the road) and, the bone 'loin' at (0, .96, -.46), five vertebrae"""
    root = named('root'); BO = mat('bone', '#c8bba8', .62, 0, .35); soft('sk_hips', BO, root, None, .6); soft('sk_loin', BO, B('loin', root, 0, .96, -.46), None, .5); return root
def agave():
    """a bush of the desert: a tuft of stiff pointed leaves, .55 across"""
    root = named('root'); LE = mat('leaf', '#4a5140', .7, 0, .3); TI = mat('tip', '#767a5c', .7, 0, .3); r = rng(3); n = 17
    for i in range(n):
        a = i*2.39996+r.uniform(-.2, .2); up = 82-62*(i/(n-1))**.8; l = r.uniform(.26, .36)*(1 if i > 3 else .9); w = r.uniform(.026, .036); k = 5; v = []; f = []
        for j in range(k+1):
            t = j/k; e = math.radians(up-34*t*t*(i/(n-1))); wd = w*(1-t)**.7*(1+.5*t) if j < k else .001; d = l*t; c = (0, d*math.sin(e), d*math.cos(e)); v += [(-wd, c[1]+.012*(1-t), c[2]), (0, c[1]-.010*(1-t), c[2]), (wd, c[1]+.012*(1-t), c[2])]
        for j in range(k): f += [(j*3, j*3+1, j*3+4, j*3+3), (j*3+1, j*3+2, j*3+5, j*3+4)]
        o = mesh(v, f, LE if i % 3 else TI, root, R('y', math.degrees(a)), 40, 'leaf'); solid(o, .010)
    return root
def trike():
    """the cannon of the first road, in the lengths of the game: a blue hood that grows paler towards its mouth (the game paints that), a thick ring behind with a crank in it, a pale plate on top, a short second barrel, a red bar, and three wheels in a row on either side"""
    root = named('root'); A = mat('body', '#2a63e8', .36, 0, .5, coat=.4); L = mat('light', '#6fc9f5', .34, 0, .5, coat=.35); TA = mat('tan', '#dde2f0', .45, 0, .4); K = mat('tyre', '#171415', .62, 0, .4); H = mat('hub', '#f2ebe4', .45); D = mat('hole', '#16255e', .7); G = mat('metal', '#dcdaf2', .4, 0, .4); RED = mat('red', '#d9303a', .35, 0, .5, coat=.4); E = mat('line', '#8ecbfa', .4)
    g = B('gun', root, 0, .355, .115, R('x', -71)); soft('tr_hull', A, g, None, .5)
    for x, y, r in ((-.045, .480, .101), (.172, .312, .070)): lathe([(r*.60, -.03), (r*1.02, -.012), (r*1.10, .012), (r*1.05, .046), (r*.90, .062), (r*.62, .062), (r*.55, .045), (r*.5, -.02), (0, -.02)], TA, g, T(x, y, .030 if x < 0 else -.010), 26, 60, 'mouth')
    M = T(-.045, .235, .156)@R('x', -7); box(.108, .290, .050, L, g, M, .014, 2); box(.014, .270, .056, D, g, M@T(.061, .004, 0), .004, 1); box(.112, .022, .060, mat('deep', '#2450d6', .4, 0, .4), g, M@T(0, -.150, 0), .008, 2)
    torus(.088, .041, A, g, T(-.045, -.080, .030), 30, 12); ball(1, D, g, T(-.045, -.068, .030)@S(.062, .02, .062), 18)
    c = B('crank', g, -.045, -.10, .020, R('x', 71)); limb((0, .005, .01), (0, -.150, .045), .034, .032, G, c, None, 8); box(.098, .082, .085, mat('grip', '#2455dc', .36, 0, .5), c, T(0, -.175, .052)@R('x', 10), .026, 3)
    tube(fine([(-.238, .186, .070), (-.232, .200, .170), (-.150, .206, .216), (-.02, .200, .232), (.10, .184, .232), (.190, .182, .202), (.232, .190, .120)], 18), .028, RED, root, None, 12, 1.5)
    limb((.222, .205, .150), (.232, .190, -.02), .0075, .0075, E, root, None, 6); limb((.232, .190, -.02), (.232, .285, -.230), .0075, .0075, E, root, None, 6)
    for k in (1, -1): box(.052, .080, .205, L, root, T(k*.205, .130, -.055)@R('x', -10), .014, 2)
    box(.36, .10, .40, mat('hole', '#16255e', .7), root, T(0, .125, -.02), .03, 2)
    for z in (.200, -.265):
        for x in (-.150, 0, .150): wheel(root, x, z, .084, .085, K, H, K)
    return root
def wheel(par, x, z, r, w, RUB, HUB, DK):
    """a round smooth tyre with a white cap, its axle along z: this cannon only ever rolls sideways"""
    g = T(x, r, z)@R('x', 90 if z > 0 else -90); h = w/2; lathe([(r*.40, -h*.8), (r*.66, -h), (r*.88, -h*.80), (r, -h*.35), (r, h*.35), (r*.88, h*.80), (r*.62, h), (r*.44, h*.92), (r*.40, h*.7)], RUB, par, g, 26, 50, 'tyre'); lathe([(r*.44, h*.70), (r*.40, h*.96), (r*.28, h*1.06), (r*.13, h*1.08), (0, h*1.08)], HUB, par, g, 20, 40, 'hub')
def dino():
    """the green dragon of the flight, 1.9 high, made to be seen from close by. The bones: body, head, jaw, arml, armr, legl, legr"""
    root = named('root'); G = mat('green', '#45cc34', .32, 0, .5, coat=.5); BE = mat('belly', '#f3dcb8', .5, 0, .4, coat=.1); TA = mat('jaw', '#d9a24e', .42, 0, .45, coat=.3); Y = mat('fin', '#ffcf2a', .36, 0, .5, coat=.35); W = mat('claw', '#fff3c4', .4, 0, .4); TE = mat('tooth', '#f6f3f2', .35, 0, .5, coat=.3); TO = mat('tongue', '#e9c3c9', .4, 0, .5, coat=.3); E = mat('eye', '#0c0a0e', .10, 0, .6, coat=.9); WH = mat('glint', '#ffffff', 2., 0, 0); M_ = mat('mouth', '#6a1a2c', .6)
    b = B('body', root); soft('di_body', G, b, None, .34); soft('di_belly', BE, b, None, .4); soft('di_back', Y, b, None, .45); h = B('head', b, 0, 1.0, .02); soft('di_head', G, h, None, .42); soft('di_crest', Y, h, None, .45); ball(1, M_, h, T(0, .185, .28)@S(.37, .045, .35), 20)
    j = B('jaw', h, 0, .12, -.10); soft('di_jaw', TA, j, T(0, -.12, .10), .42); ball(1, TO, j, T(0, -.035, .46)@S(.225, .070, .235), 40)
    for a in (-60, -36, -12, 12, 36, 60): r = math.radians(a); ball(1, TE, h, T(.365*math.sin(r), .118, .335+.315*math.cos(r))@R('y', a)@S(.086, .080, .040), 32)
    for k in (1, -1):
        ball(1, E, h, T(k*.400, .425, .296)@R('y', k*49)@R('x', -2)@S(.112, .134, .058), 56); ball(1, WH, h, T(k*.419, .470, .353)@R('y', k*49)@S(.034, .038, .013), 28)
        a = B('arml' if k > 0 else 'armr', b, k*.315, .80, .06, R('z', k*40)@R('x', -34)); soft('di_arm', G, a, None, .45); soft('di_claw', W, a, T(0, -.40, .125)@R('x', 40)@S(.95), .6)
        l = B('legl' if k > 0 else 'legr', b, k*.29, .285, .05, R('y', k*14)); soft('di_leg', G, l, None, .45); soft('di_claw', W, l, T(0, -.215, .285)@S(1.3), .6)
    return root
MODELS = dict(trike=trike, ember=ember, ooze=ooze, bolt=bolt, bomb=bomb, pot=pot, coffer=coffer, octo=octo, dino=dino, axe=axe, agave=agave, gorge=gorge, hips=hips)
