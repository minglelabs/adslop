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
def toy():
    """the cannon of the bridge with the pillars: smooth tyres, the ball high up at the back, a level barrel, and a mouth like the thick end of a light bulb, which swells before a shot (its own joint, horn)"""
    root = named('root'); A, L, K, H, D, G, IN = paints(); g = named('gun', root); place(g, T(0, .487, .215)@R('x', -87)); h = named('horn', g); place(h, T(0, .30, 0))      # y = along the barrel, away from the player
    lathe([(0, -.176), (.060, -.166), (.118, -.131), (.156, -.082), (.175, -.020), (.174, .032), (.158, .080), (.150, .110)], A, g, None, 30, 60, 'ball'); lathe([(.146, .085), (.163, .105), (.166, .20), (.166, .30), (.160, .335)], L, g, None, 30, 50, 'ring')
    lathe([(.150, .005), (.168, .022), (.200, .075), (.236, .150), (.258, .230), (.264, .300), (.256, .365), (.236, .410), (.214, .424), (.200, .418)], A, h, None, 34, 60, 'bell'); lathe([(.202, .419), (.195, .36), (.160, .26), (.12, .18), (0, .16)], IN, h, None, 24, 50, 'throat')
    limb((.118, .50, .235), (.128, .800, .225), .017, .014, D, root, None, 8)
    for k in (1, -1):
        for z in (-.245, .305):
            M = T(k*.217, .142, z)@R('x', 90 if z > 0 else -90)
            lathe([(.050, -.052), (.096, -.066), (.124, -.056), (.140, -.030), (.144, 0), (.140, .030), (.124, .056), (.096, .066), (.068, .060)], K, root, M, 26, 60, 'tyre'); lathe([(0, .040), (.022, .042), (.026, .056), (.056, .060), (.070, .066), (.072, .052)], H, root, M, 20, 40, 'hub'); cyl(.021, .021, .010, D, root, M@T(0, .046, 0), 10)
        limb((k*.205, .150, .225), (k*.190, .185, -.170), .040, .040, G, root, None, 10); limb((k*.217, .142, -.235), (k*.150, .240, -.030), .028, .028, G, root, None, 8); limb((k*.205, .150, .230), (k*.120, .300, .150), .034, .034, G, root, None, 8)
    box(.250, .110, .420, A, root, T(0, .225, .02), .040, 3); limb((0, .230, .16), (0, .38, .20), .075, .085, A, root, None, 14)
    return root
def bud():
    """the same cannon for the rows that come with a +99: some 600 triangles instead of 6000"""
    root = named('root'); A, L, K, H, D, G, IN = paints(); g = named('gun', root); place(g, T(0, .487, .215)@R('x', -87)); h = named('horn', g); place(h, T(0, .30, 0))
    lathe([(0, -.176), (.095, -.150), (.155, -.085), (.176, 0), (.150, .110)], A, g, None, 14, 80, 'ball'); lathe([(.150, .085), (.166, .16), (.160, .335)], L, g, None, 14, 80, 'ring')
    lathe([(.150, .005), (.205, .080), (.258, .220), (.256, .355), (.205, .424)], A, h, None, 15, 80, 'bell'); lathe([(.205, .423), (.14, .22), (0, .18)], IN, h, None, 12, 70, 'throat'); limb((.118, .50, .235), (.128, .80, .225), .019, .017, D, root, None, 4)
    for k in (1, -1):
        for z in (-.245, .305): M = T(k*.217, .142, z)@R('x', 90 if z > 0 else -90); lathe([(0, -.060), (.118, -.062), (.144, -.02), (.140, .035), (.110, .064), (.070, .062)], K, root, M, 12, 60, 'tyre'); lathe([(.070, .060), (.048, .066), (0, .050)], H, root, M, 9, 50, 'hub')
    return root
def trio():
    """the better cannon: one fat barrel with a pale stripe, two short thin ones at its shoulders, all in one blue body; tan mouths, a thick pale ring and a tan plunger behind, a red bar around the back and six small wheels"""
    root = named('root'); A, L, K, H, D, G, IN = paints(); RED = mat('red', '#e0232c', .35, 0, .5, coat=.4); TAN = mat('tan', '#cda588', .55, 0, .4); g = named('gun', root); place(g, T(0, .345, .14)@R('x', -64))
    def tube_(M, r, r1, L_, lip):
        lathe([(0, -.075), (r*.55, -.06), (r*.90, -.015), (r, .06), (r*.98, L_*.34), (r1*1.02, L_*.80), (r1*.90, L_-lip)], A, g, M, 30, 50, 'barrel'); lathe([(r1*.84, L_-lip-.01), (r1*.98, L_-lip), (r1, L_-.02), (r1*.94, L_), (r1*.66, L_), (r1*.62, L_-.02), (r1*.60, L_-lip*1.6), (0, L_-lip*1.6)], TAN, g, M, 28, 40, 'mouth')
    tube_(None, .188, .142, .70, .075)
    for k in (1, -1): tube_(T(k*.215, .0, -.075)@R('z', -k*2), .112, .082, .43, .055)
    ball(1, A, g, T(0, .10, -.055)@S(.285, .20, .145), 28); ball(1, A, g, T(0, -.03, -.09)@S(.27, .13, .13), 24)
    slab([(-.032, .10), (.032, .10), (.030, .47), (-.030, .47)], .03, L, g, T(0, 0, .176)@R('x', -4.5), .010, 2)
    torus(.122, .046, L, g, T(0, -.085, .03), 28, 12); limb((0, -.04, .03), (0, -.235, .04), .044, .041, TAN, g, None, 14); ball(.060, A, g, T(0, -.27, .042), 18)
    tube([(-.31, .165, -.16), (-.325, .165, .12), (-.285, .165, .27), (-.15, .165, .315), (0, .165, .325), (.15, .165, .315), (.285, .165, .27), (.325, .165, .12), (.31, .165, -.16)], .036, RED, root, None, 12, 1.5); box(.52, .09, .48, D, root, T(0, .145, .04), .03, 2)
    for z in (.335, -.23):
        for x in (-.225, 0, .225): wheel(root, x, z, .090, .095, K, H, D, lugs=8)
    return root
def crate():
    """a navy container 2.4 wide, 1.11 high and 1.1 deep: hardly any ribs, black dashes along the seams of its roof. Its middle stands on 0, 0; the game lays its front and its number over the front side"""
    root = named('root'); N = mat('navy', '#1f4a88', .62, 0, .35); F = mat('frame', '#24528f', .55, 0, .4); K = mat('dash', '#0b1424', .8); w, h, d = 2.4, 1.11, 1.1; box(w, h, d, N, root, T(0, h/2, 0), .012, 2)
    def ribs(n, pitch, L_, M):
        p = pitch; o = [(0, 0), (p*.16, .004), (p*.52, .004), (p*.68, 0)]
        for i in range(n): x = (i-n/2)*p+p*.08; v = [(x+a, y, b) for y in (-L_/2, L_/2) for a, b in o]; mesh(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6)], N, root, M)
    ribs(14, .16, d*.62, T(0, h, .06)@R('x', -90)); [ribs(6, .16, h-.10, T(k*w/2, h/2, 0)@R('y', k*90)) for k in (1, -1)]
    for sx in (-1, 1): box(.035, .035, d, F, root, T(sx*(w/2-.012), h-.012, 0), .008, 2); box(.035, h, .035, F, root, T(sx*(w/2-.012), h/2, -d/2+.02), .008, 2)
    box(w, .006, .010, K, root, T(0, h+.001, -d/2+.10)); [box(.20, .010, .034, K, root, T((i-3)*.325, h+.001, -d/2+.04)) for i in range(7)]
    return root
def jet():
    """a toy fighter in gold, 2 across and 1.9 long, its nose towards +z: a broad nose that hangs down, two long boxes of air intakes along a short hull, a canopy like cut glass, broad wings with a rocket on each tip, small fins and two spikes for a tail"""
    root = named('root'); G = mat('gold', '#ffd21a', .30, .25, .6, coat=.5); G2 = mat('gold2', '#eda712', .34, .3, .6, coat=.4); W = mat('glass', '#ffe75a', .22, .2, .8, coat=.8); D = mat('deep', '#a8640a', .5, .3)
    def loft(S_, M, bev=.014, L=None):
        """sections across z: (z, half width below, half width above, bottom, top)"""
        v = []; f = []; n = len(S_)
        for z, a, b, y0, y1 in S_: v += [(-a, y0, z), (a, y0, z), (b, y1, z), (-b, y1, z)]
        for i in range(n-1): f += [tuple(i*4+q for q in (j, (j+1) % 4))+tuple((i+1)*4+q for q in ((j+1) % 4, j)) for j in range(4)]
        o = mesh(v, f+[(0, 1, 2, 3), tuple((n-1)*4+q for q in (3, 2, 1, 0))], M, root, L); return bevel(o, bev, 2, 18)
    loft([(.95, .060, .040, .035, .085), (.86, .095, .062, .015, .120), (.50, .205, .150, .040, .235), (.20, .260, .190, .070, .300)], G2)                       # the nose
    loft([(.36, .210, .155, .070, .275), (.10, .245, .185, .070, .335), (-.40, .245, .185, .075, .325), (-.68, .200, .140, .095, .270)], G)                        # the hull
    loft([(.34, .100, .012, .265, .275), (.10, .118, .060, .320, .432), (-.10, .112, .060, .330, .440), (-.42, .070, .020, .300, .345)], W, .008)                  # the canopy
    for z, y0, y1 in ((.075, .325, .436), (-.13, .325, .440)):
        for k in (1, -1): limb((k*.122, y0, z), (k*.058, y1, z), .011, .011, G2, root, None, 8)
        limb((-.060, y1, z), (.060, y1, z), .011, .011, G2, root, None, 8)
    for k in (1, -1): limb((k*.118, .312, .27), (k*.122, .328, -.30), .012, .010, G2, root, None, 8)
    for k in (1, -1):
        X = lambda *p: [(k*x, z) for x, z in p]; B = T(k*.292, 0, 0)
        loft([(.40, .080, .060, .030, .075), (.27, .092, .080, .025, .300), (-.30, .092, .080, .045, .310), (-.62, .070, .055, .095, .265)], G, .014, B); box(.125, .016, .13, D, root, B@T(0, .185, .345)@R('x', 60), .003, 1)      # an intake: a long box whose mouth is cut off slantwise
        slab(X((.34, .14), (.88, -.15), (.92, -.56), (.34, -.54)), .050, G, root, T(0, .165, 0)@R('x', 90), .018, 2)                                              # a wing
        slab(X((.36, .02), (.60, -.12), (.60, -.44), (.36, -.46)), .072, G, root, T(0, .168, 0)@R('x', 90), .026, 2)
        loft([(.16, .010, .008, .150, .162), (-.02, .062, .046, .118, .210), (-.44, .062, .046, .118, .210), (-.56, .038, .026, .134, .196)], G2, .012, T(k*.955, 0, 0))   # the rocket at its tip
        slab([(-.40, 0), (-.13, 0), (-.40, .24), (-.52, .25)], .036, G, root, T(k*.165, .285, -.14)@R('z', -k*24)@R('y', -90), .010, 2)                            # a fin
        slab(X((.10, -.60), (.26, -.62), (.215, -.98), (.165, -.99)), .040, G2, root, T(0, .20, 0)@R('x', 90), .012, 2)                                          # a spike of the tail
        lathe([(.075, 0), (.080, -.06), (.066, -.12), (.056, -.11), (.060, -.04), (0, -.04)], D, root, T(k*.085, .185, -.66)@R('x', 90), 16, 40)
    return root
def fence():
    """the door between the two branches: 3.6 long from its hinge (0, 0) along +x, two round posts, a rail on top and one below; the wire is drawn by the game"""
    root = named('root'); P = mat('post', '#9b95a3', .5, .1, .5); L = 3.6; h = 1.80
    for x, r in ((0, .062), (L, .072)): cyl(r, r, h+.02, P, root, T(x, 0, 0), 18, .01); lathe([(0, .05), (r*.7, .038), (r*1.25, .0), (r*1.25, -.05), (r, -.06)], P, root, T(x, h+.02, 0), 18, 50)
    limb((0, h-.02, 0), (L, h-.02, 0), .050, .050, P, root, None, 14); limb((0, .07, 0), (L, .07, 0), .026, .026, P, root, None, 10); return root
def post():
    """one end post of a board, for its right side (the left one is its mirror image), and a unit of its upper and lower rim"""
    root = named('root'); a = named('post', root); P = mat('post', '#c21fa6', .4, 0, .5, coat=.3); L = mat('rim', '#d48af0', .4, 0, .5, coat=.3)
    slab([(-.040, 0), (.040, 0), (.034, .94), (.026, .985), (-.026, .985), (-.034, .94)], .085, P, a, None, .012, 2); mesh([(-.17, .0, -.070), (.05, 0, -.085), (.05, 0, .085), (-.17, 0, .070), (-.14, .045, -.045), (.045, .15, -.060), (.045, .15, .060), (-.14, .045, .045)], [(0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], P, a, None, None, 'foot')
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
MODELS = dict(bell=bell, toy=toy, bud=bud, trio=trio, crate=crate, jet=jet, fence=fence, post=post, brute=brute)
