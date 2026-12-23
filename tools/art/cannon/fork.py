"""The models of the forked road: two cannons on fat black wheels, the big yellow rubber man, a navy container, a golden jet, the door and one post of the boards. Lengths are the game's; everything stands on y 0.
export.py and test_props.py find them through props.MODELS. BLOBS=<folder> says where blobs.py has written its soft bodies."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
def named(name, parent=None): return bone(name, parent)
def soft(name, m, par, M=None, keep=1.):
    d = np.load('%s/%s.npz' % (os.environ['BLOBS'], name)); o = mesh(d['v'], d['t'], m, par, M, None, name); shade(o)
    if keep < 1: k = o.modifiers.new('less', 'DECIMATE'); k.ratio = keep
    return o
def wheel(par, x, z, r, w, RUB, HUB, DK, lugs=12):
    """a monster truck's wheel, its axle along z because the cannon only ever rolls sideways: a round tyre with thick lugs, a white ring and a dark hole on the outer side"""
    g = T(x, r, z)@R('x', 90 if z > 0 else -90); h = w/2
    lathe([(r*.42, -h*.8), (r*.62, -h), (r*.86, -h*.92), (r*.95, -h*.6), (r*.95, h*.6), (r*.86, h*.92), (r*.62, h), (r*.42, h*.8)], RUB, par, g, 24, 50, 'tyre')
    for i in range(lugs): a = i*360/lugs; [box(r*.27, w*.40, r*.17, RUB, par, g@R('y', a+q*180/lugs)@T(0, (q-.5)*w*.52, r*.93), r*.03, 1) for q in (0, 1)]
    lathe([(0, h*.62), (r*.18, h*.62), (r*.20, h*.72), (r*.46, h*.72), (r*.50, h*.95), (r*.44, h*1.02), (r*.26, h*.92), (r*.17, h*.98), (0, h*.98)], HUB, par, g, 20, 40, 'hub'); cyl(r*.13, r*.13, h*.06, DK, par, g@T(0, h*.97, 0), 12)
def paints(): return mat('body', '#3f86f3', .38, 0, .5, coat=.35), mat('light', '#8fe9fb', .35, 0, .5, coat=.35), mat('tyre', '#171415', .62, 0, .4), mat('hub', '#ece6e2', .45), mat('hole', '#2a2426', .7), mat('metal', '#a9a7ae', .5), mat('inside', '#1c4ba6', .7)
def bell():
    """the first cannon: a blue ball with a pale ring and a wide bell for a mouth, on four big wheels, a black stick standing up on its right. It points away from the player."""
    root = named('root'); A, L, K, H, D, G, IN = paints(); g = named('gun', root); place(g, T(0, .335, .075)@R('x', -62))      # y = along the barrel, away from the player and up
    lathe([(0, -.225), (.075, -.212), (.145, -.170), (.196, -.105), (.218, -.02), (.212, .06), (.192, .125)], A, g, None, 32, 60, 'ball'); lathe([(.192, .118), (.200, .130), (.197, .20), (.182, .265), (.170, .275)], L, g, None, 32, 50, 'ring')
    lathe([(.165, .262), (.168, .31), (.182, .37), (.214, .44), (.252, .505), (.268, .555), (.268, .590), (.255, .606), (.238, .600)], A, g, None, 36, 50, 'bell'); lathe([(.240, .602), (.222, .54), (.185, .45), (.15, .36), (0, .34)], IN, g, None, 28, 50, 'throat')
    limb((.128, .45, .045), (.136, .705, .02), .017, .013, D, root, None, 8); ball(.030, D, root, T(.127, .455, .045), 10)
    for k in (1, -1):
        for z in (-.215, .275): wheel(root, k*(.212 if z > 0 else .235), z, .134, .135, K, H, D)
        box(.058, .15, .07, G, root, T(k*.218, .215, .135), .015, 2); limb((k*.212, .134, .275), (k*.17, .17, .10), .03, .03, D, root, None, 8); limb((k*.235, .134, -.215), (k*.17, .17, -.05), .03, .03, D, root, None, 8)
        limb((k*.192, .235, .165), (k*.185, .225, -.16), .040, .040, A, root, None, 10)
    return root
def trio():
    """the better cannon: one fat barrel with a pale stripe and a tan mouth between two thin ones, a pale ring and a tan plunger behind, a red bar around the back and six small wheels"""
    root = named('root'); A, L, K, H, D, G, IN = paints(); RED = mat('red', '#e0232c', .35, 0, .5, coat=.4); TAN = mat('tan', '#cda588', .55, 0, .4); g = named('gun', root); place(g, T(0, .345, .14)@R('x', -64))
    def tube_(M, r, L_, lip):
        lathe([(0, -.075), (r*.55, -.06), (r*.90, -.015), (r, .05), (r, L_*.62), (r*.93, L_*.72), (r*.86, L_-lip)], A, g, M, 30, 50, 'barrel'); lathe([(r*.80, L_-lip-.01), (r*.94, L_-lip), (r*.96, L_-.02), (r*.90, L_), (r*.66, L_), (r*.62, L_-.02), (r*.60, L_-lip*1.6), (0, L_-lip*1.6)], TAN, g, M, 28, 40, 'mouth')
    tube_(None, .205, .70, .10)
    for k in (1, -1): tube_(T(k*.235, .02, -.055)@R('z', -k*3), .118, .47, .075)
    b = .205; slab([(-.032, .07), (.032, .07), (.032, .50), (-.032, .50)], .03, L, g, T(0, 0, b-.004), .010, 2)
    torus(.098, .036, L, g, T(0, -.075, .02), 26, 10); limb((0, -.04, .02), (0, -.20, .03), .036, .034, TAN, g, None, 14); ball(.052, A, g, T(0, -.235, .032), 16)
    tube([(-.33, .19, -.16), (-.345, .19, .12), (-.30, .19, .29), (-.16, .19, .335), (0, .19, .345), (.16, .19, .335), (.30, .19, .29), (.345, .19, .12), (.33, .19, -.16)], .042, RED, root, None, 12, 1.5); box(.56, .09, .50, D, root, T(0, .165, .05), .03, 2)
    for k in (1, -1): limb((k*.315, .22, .14), (k*.315, .43, .14), .013, .012, D, root, None, 8)
    for z in (.335, -.23):
        for x in (-.235, 0, .235): wheel(root, x, z, .094, .095, K, H, D, lugs=8)
    return root
def crate():
    """a navy container 2.4 wide, 1.76 high and 1.1 deep: ribs on every side, a smooth frame, black dashes along the seams of its roof. Its middle stands on 0, 0"""
    root = named('root'); N = mat('navy', '#1f4a88', .62, 0, .35); F = mat('frame', '#24528f', .55, 0, .4); K = mat('dash', '#0b1424', .8); w, h, d = 2.4, 1.76, 1.1; box(w-.08, h-.06, d-.08, N, root, T(0, h/2, 0))
    def ribs(n, pitch, L_, M):
        p = pitch; o = [(0, 0), (p*.16, .013), (p*.52, .013), (p*.68, 0)]
        for i in range(n): x = (i-n/2)*p+p*.08; v = [(x+a, y, b) for y in (-L_/2, L_/2) for a, b in o]; mesh(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], N, root, M)
    ribs(14, .16, h-.16, T(0, h/2, d/2-.04)); ribs(14, .16, h-.16, T(0, h/2, -d/2+.04)@R('y', 180)); [ribs(6, .16, h-.16, T(k*(w/2-.04), h/2, 0)@R('y', k*90)) for k in (1, -1)]; ribs(14, .16, d-.14, T(0, h-.03, 0)@R('x', -90))
    e = .075
    for sx in (-1, 1):
        for sz in (-1, 1): box(e, h, e, F, root, T(sx*(w/2-e/2), h/2, sz*(d/2-e/2)), .012, 2)
        for y in (e/2, h-e/2): box(e, e, d-e, F, root, T(sx*(w/2-e/2), y, 0), .012, 2)
    for sz in (-1, 1):
        for y in (e/2, h-e/2): box(w-e, e, e, F, root, T(0, y, sz*(d/2-e/2)), .012, 2)
    for i in range(7): box(.20, .012, .030, K, root, T((i-3)*.325, h+.002, -d/2+.03))
    return root
def jet():
    """a toy fighter in gold, 2.7 across and 2.3 long, its nose towards +z; the wheels stay inside"""
    root = named('root'); G = mat('gold', '#ffcf1f', .30, .25, .6, coat=.5); G2 = mat('gold2', '#f0b010', .34, .3, .6, coat=.4); W = mat('glass', '#ffe680', .15, .2, .8, coat=.9); D = mat('deep', '#a86f08', .5, .3)
    v = []; f = []; n = 20; S_ = [(1.22, .012, .012, .20), (1.10, .055, .045, .20), (.90, .105, .085, .205), (.62, .15, .125, .22), (.30, .20, .15, .235), (-.10, .25, .155, .235), (-.55, .25, .15, .23), (-.90, .21, .135, .23), (-1.02, .18, .12, .23)]
    for z, a, b, y in S_:
        for i in range(n): t = i/n*2*math.pi; c, s = math.cos(t), math.sin(t); e = .72; v.append((a*abs(c)**e*math.copysign(1, c), y+b*abs(s)**e*math.copysign(1, s), z))
    for k in range(len(S_)-1): f += [(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for i in range(n)]
    f += [tuple(range(n)), tuple((len(S_)-1)*n+i for i in range(n))[::-1]]; mesh(v, f, G, root, None, 50, 'hull')
    o = ball(1, W, root, T(0, .355, .42)@S(.098, .105, .30), 20); torus(.10, .014, G2, root, T(0, .36, .42)@S(1, .5, 3.0), 28, 6); limb((0, .385, .10), (0, .30, -.80), .062, .03, G2, root, None, 12)
    def wing(p, th, M, m=G): return slab(p, th, m, root, M@R('x', 90), .022, 2)
    for k in (1, -1):
        X = lambda *p: [(k*x, z) for x, z in p]
        wing(X((.18, .50), (.36, .34), (1.26, -.44), (1.30, -.84), (1.02, -.72), (.62, -.80), (.20, -.86)), .055, T(0, .205, 0)); wing(X((.12, .92), (.44, .68), (.46, .56), (.16, .62)), .035, T(0, .235, 0), G2)
        limb((k*1.30, .205, -.28), (k*1.30, .205, -1.0), .045, .030, G2, root, None, 12); spike(.045, .20, G2, root, T(k*1.30, .205, -.30)@R('x', 90), 12)
        box(.15, .17, .70, G2, root, T(k*.235, .17, -.02)@R('y', k*2), .035, 2); box(.105, .115, .02, D, root, T(k*.236, .17, .336), .004, 1)
        slab([(-.52, 0), (.12, 0), (-.30, .50), (-.62, .54)], .042, G, root, T(k*.215, .30, -.52)@R('z', -k*17)@R('y', -90), .014, 2); wing(X((.20, -.80), (.60, -1.06), (.60, -1.20), (.16, -1.06)), .035, T(0, .21, 0), G2)
        lathe([(.095, 0), (.10, -.10), (.080, -.19), (.068, -.18), (.072, -.05), (0, -.05)], D, root, T(k*.105, .235, -1.0)@R('x', 90), 18, 40)
    return root
def fence():
    """the door between the two branches: 3.6 long from its hinge (0, 0) along +x, two round posts, a rail on top and one below; the wire is drawn by the game"""
    root = named('root'); P = mat('post', '#9b95a3', .5, .1, .5); L = 3.6; h = 1.80
    for x, r in ((0, .062), (L, .072)): cyl(r, r, h+.02, P, root, T(x, 0, 0), 18, .01); lathe([(0, .05), (r*.7, .038), (r*1.25, .0), (r*1.25, -.05), (r, -.06)], P, root, T(x, h+.02, 0), 18, 50)
    limb((0, h-.02, 0), (L, h-.02, 0), .050, .050, P, root, None, 14); limb((0, .07, 0), (L, .07, 0), .026, .026, P, root, None, 10); return root
def post():
    """one end post of a board, for its right side (the left one is its mirror image), and a unit of its upper and lower rim"""
    root = named('root'); a = named('post', root); P = mat('post', '#c21fa6', .4, 0, .5, coat=.3); L = mat('rim', '#d48af0', .4, 0, .5, coat=.3)
    slab([(-.040, 0), (.040, 0), (.034, .94), (.026, .985), (-.026, .985), (-.034, .94)], .085, P, a, None, .012, 2); mesh([(-.26, .0, -.075), (.05, 0, -.10), (.05, 0, .10), (-.26, 0, .075), (-.23, .055, -.05), (.045, .17, -.07), (.045, .17, .07), (-.23, .055, .05)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], P, a, None, None, 'foot')
    b = named('rim', root); limb((-.5, .915, 0), (.5, .915, 0), .024, .024, L, b, None, 10); limb((-.5, .125, 0), (.5, .125, 0), .017, .017, L, b, None, 8); return root
def brute():
    """the big one: yellow down to his elbows, red arms and legs, yellow fists, a red tuft on his forehead. The joints are the game's (see brute() in site/shooter.html)"""
    root = named('root'); Y = mat('yellow', '#f8dc1e', .50, 0, .4, coat=.12); Rr = mat('red', '#e22c22', .50, 0, .4, coat=.12); K = mat('eye', '#3a1a10', .4)
    hip = named('hip', root); place(hip, T(0, .52, 0)); q = T(0, -.52, 0); soft('big_pants', Rr, hip, q, .30); ch = named('chest', hip); soft('big_torso', Y, ch, q, .26); soft('big_tuft', Rr, ch, q, .35)
    for k in (1, -1): ball(1, K, ch, q@T(k*.072, 1.145, .533)@R('x', -8)@R('y', k*16)@S(.024, .036, .016), 12)
    for n, k in (('l', 1), ('r', -1)):
        a = named('arm'+n, ch); place(a, T(k*.50, .545, -.01)@R('z', k*50)@R('x', -10)); soft('big_sleeve', Y, a, None, .24); f_ = named('fore'+n, a); place(f_, T(0, -.47, 0)@R('z', -k*30)@R('x', -16)); soft('big_forearm', Rr, f_, None, .26); h = named('hand'+n, f_); place(h, T(0, -.45, .0)@R('z', -k*16)); soft('big_hand', Y, h, S(-k, 1, 1), .40)
        t = named('leg'+n, hip); place(t, T(k*.18, -.20, 0)); soft('big_thigh', Rr, t, None, .3); c = named('shin'+n, t); place(c, T(0, -.20, 0)); soft('big_shin', Rr, c, None, .35)
    return root
MODELS = dict(bell=bell, trio=trio, crate=crate, jet=jet, fence=fence, post=post, brute=brute)
