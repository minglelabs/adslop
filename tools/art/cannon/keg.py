"""The figures and things of the bridge with the two barrels: archers, knights, the king, the horned giants, posts. Lengths are the game's; feet stand on y 0 and every one looks towards +z.
export.py and test_keg.py find them through props.MODELS. BLOBS=<folder> says where keg_soft.py has written its soft pieces."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from fork import soft
def named(name, parent=None, M=None):
    b = bone(name, parent)
    if M is not None: place(b, M)
    return b
def boot(par, M, m, sole, r=.052, l=.115, h=.13):
    limb((0, h, -.004), (0, .05, 0), r*.98, r, m, par, M, 12); q = M@T(0, 0, l*.24); ball(1, m, par, q@T(0, r*.86, 0)@S(r*1.12, r*.92, l*.72), 14); lathe([(0, 0), (r*1.0, 0), (r*1.08, r*.16), (r*1.0, r*.34), (0, r*.34)], sole, par, q@S(1.02, 1, l*.70/r), 16, 40)
def archer():
    root = named('root'); A = mat('coat', '#3f86f2', .55, 0, .3); L = mat('skirt', '#6fb0ff', .55, 0, .3); D = mat('seam', '#1b49bb', .7); H = mat('helmet', '#4c9deb', .30, .15, .6, coat=.5); RM = mat('rim', '#a6d2ff', .35, 0, .5, coat=.4); B = mat('boot', '#8d6a56', .7); SO = mat('sole', '#54423a', .8); G = mat('gold', '#e3ae63', .35, .3, .6); W = mat('string', '#dfe6ee', .5); K = mat('skin', '#e9b79c', .6)
    b = named('body', root); soft('archer_top', A, b, None, .16); ball(.070, K, b, T(0, .650, .040), 12)
    wave = lambda a, t, r: r*(1+(.035*math.cos(a*6)*t)); lathe([(.086, .385), (.098, .362), (.118, .31), (.150, .23), (.176, .155), (.182, .130), (.168, .130), (.10, .30)], L, b, S(1, 1, .92), 36, 60, wave=wave)
    for i in range(6):          # the dark seams of the skirt
        a = math.radians(i*60+30); q = [(.100, .362), (.121, .31), (.153, .23), (.179, .155), (.185, .128)]; tube([(math.sin(a)*r*.965, y, math.cos(a)*r*.965*.92) for r, y in q], .0075, D, b, None, 6)
    torus(.092, .013, D, b, T(0, .372, 0)@S(1, 1, .94), 24, 6)
    h = b; HM = T(0, .690, -.004)@R('z', 5)@R('x', -5); lathe([(0, .156), (.009, .153), (.024, .141), (.043, .120), (.062, .090), (.077, .054), (.086, .014), (.087, -.012), (0, -.012)], H, h, HM, 28, 60, wave=lambda a, t, r: r*(1+.03*abs(math.cos(a))**14*(t > .02))); lathe([(.082, .004), (.101, -.005), (.104, -.012), (.099, -.019), (.080, -.014)], RM, h, HM, 28, 60)
    # the bow lies flat before him: a golden grip, blue limbs, a ring at each tip, the string below
    c = named('bow', b); place(c, T(-.105, .600, .155)@R('y', -4)@R('z', -5)); limb((.05, 0, 0), (-.045, 0, 0), .019, .019, G, c, None, 8); box(.045, .046, .040, G, c, T(-.055, 0, 0), .006, 1)
    for k in (1, -1): tube([(-k*.05, 0, 0), (-k*.12, .003, -.006), (-k*.19, .0, -.030)], [.018, .015, .010], H, c, None, 8, 1.4); torus(.016, .0065, G, c, T(-k*.205, 0, -.036)@R('x', 90), 12, 5); limb((-k*.200, -.010, -.040), (0, -.018, -.095), .0045, .0045, W, c, None, 4)
    for n, k in (('l', 1), ('r', -1)): t = named('leg'+n, root, T(k*.078, .15, 0)); boot(t, T(0, -.15, 0), B, SO)
    return root
def knight(split=False):
    """split = his arms are bones of their own (the one who jumps out of the barrel)"""
    root = named('root'); LE = mat('leather', '#8a4a3a', .60, 0, .35); LD = mat('dark', '#5a2c23', .7); C = mat('cape', '#1f74dd', .60, 0, .3); TR = mat('trim', '#8fc6ff', .5); H = mat('helmet', '#f1eef4', .34, .08, .6, coat=.35); HG = mat('guard', '#dcdae6', .42, .05, .5); V_ = mat('slit', '#4a4a5c', .6); WH = mat('sleeve', '#f4e9e6', .55); GL = mat('glove', '#6f4638', .65); B = mat('boot', '#6e5148', .7); SO = mat('sole', '#c9b9b2', .7); SH = mat('shaft', '#a55c41', .55, 0, .4); ST = mat('steel', '#b9b6bd', .34, .55, .6); SD = mat('blade', '#8f8d97', .42, .4, .5); PV = mat('pauldron', '#e9e8f6', .32, .1, .6, coat=.4); Y = mat('beard', '#f3ece6', .7)
    b = named('body', root)
    prof = [(0, .125), (.150, .125), (.182, .150), (.200, .215), (.206, .30), (.202, .39), (.186, .48), (.155, .555), (.105, .60), (0, .61)]; plank = lambda a, t, r: r*(1-.035*max(0, math.cos(a*9))**10)*(1 if r else 1)
    lathe(prof, LE, b, S(1, 1, .92), 54, 60, wave=plank); lathe([(.178, .128), (.193, .134), (.202, .165), (.196, .176), (.185, .15)], TR if split else LD, b, S(1, 1, .92), 36, 60)
    R_ = lambda y: np.interp(y, [q[1] for q in prof[1:]], [q[0] for q in prof[1:]])
    # the cape lies on his shoulders like a bib and hangs down in a round tongue behind
    n, m = 44, 9; v = []; f = []
    for i in range(n):
        a = 2*math.pi*i/n; back = .5-.5*math.cos(a); low = (.592 if split else .55)-.045*math.sin(a)**2-(.20 if split else .165)*back**1.7
        for j in range(m+1): t = j/m; y = .632+(low-.632)*t; r = (.075+.13*math.sin(min(1, t*2.1)*math.pi/2) if y > .53 else 0); r = max(r, R_(max(y, .2))+.020+.012*t); v.append((math.sin(a)*r*(1+.05*abs(math.sin(a))), y+.012*math.cos(a*5)*t, math.cos(a)*r*.95))
    f = [(i*(m+1)+j, ((i+1) % n)*(m+1)+j, ((i+1) % n)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)]; o = mesh(v, f, C, b, None, 60, 'cape'); solid(o, .014, 1)
    # in front: a strip, a buckle, laces, a stiff collar
    slab([(-.012, .14), (.012, .14), (.012, .47), (-.012, .47)], .012, TR, b, T(0, 0, .185), .003, 1); [box(w, h_, .016, WH, b, T(x, .305+y, .197), .004, 1) for x, y, w, h_ in ((0, .026, .082, .014), (0, -.026, .082, .014), (-.034, 0, .014, .064), (.034, 0, .014, .064))]; torus(.198, .017, LD, b, T(0, .305, 0)@S(1, 1.1, .92), 36, 6)
    lathe([(.115, .618), (.178, .572), (.207, .500), (.209, .468), (.198, .462), (.110, .59)], LE if split else LD, b, S(1.02, 1, .96), 24, 60, sweep=150, wave=lambda a, t, r: r); lathe([(.206, .472), (.213, .468), (.213, .456), (.200, .456)], LD, b, S(1.02, 1, .96), 24, 40, sweep=150); [box(.030, .008, .012, WH, b, T(0, .475+i*.026, .196-i*.007), .002, 1) for i in (0, 1)]
    # the helmet: a round dome, a raised band, a guard that flares out over the neck, a visor
    h = named('head', b, T(0, .700, 0)); lathe([(0, .178), (.034, .173), (.068, .154), (.095, .120), (.109, .075), (.112, .035), (.112, 0), (0, 0)], H, h, None, 32, 60); lathe([(.108, .030), (.119, .024), (.122, .010), (.118, -.004), (.106, -.006)], HG, h, None, 32, 60)
    lathe([(.108, .002), (.115, -.026), (.130, -.060), (.146, -.082), (.139, -.088), (.106, -.040)], H, h, R('y', 180), 30, 40, sweep=236, wave=lambda a, t, r: r*(1+.030*abs(math.cos(a*4.5+.4))))
    lathe([(.108, .030), (.128, .018), (.131, -.036), (.120, -.050), (.106, -.03)], HG, h, None, 20, 50, sweep=150); lathe([(.1295, -.004), (.1326, -.005), (.1326, -.012), (.1295, -.013)], V_, h, None, 20, 40, sweep=100)
    slab([(-.075, -.040), (.075, -.040), (.052, -.082), (0, -.118), (-.052, -.082)], .020, H, h, T(0, 0, .106)@R('x', 8), .006, 2); ball(.080, V_, h, T(0, -.03, .008), 12); ball(1, Y, h, T(0, -.098, .070)@S(.055, .060, .040), 10)
    ph = lambda a, M: [ball(1, PV if split else LE, a, M@S(.078, .066, .084), 16), lathe([(.070, 0), (.084, -.012), (.080, -.026), (.066, -.016)], TR if split else LD, a, M@T(0, -.004, 0), 18, 60)]
    def arm_(par, k, up, el, ha, gl=1.):
        limb(up, el, .050, .046, C if split else WH, par, None, 10); limb(el, ha, .048, .050, WH, par, None, 10); d = (np.array(ha, float)-np.array(el, float)); d /= np.linalg.norm(d); a = np.array(ha, float); limb(tuple(a-d*.045), tuple(a+d*.035), .056*gl, .050*gl, GL, par, None, 12); ball(.050*gl, GL, par, T(*(a+d*.060)), 12); q = a-d*.055; limb(tuple(q), tuple(q+d*.012), .060*gl, .060*gl, LD, par, None, 12)
    def spear(par, M):
        limb((0, 0, -.50), (0, 0, .56), .030, .027, SH, par, M, 10); ball(.044, ST, par, M@T(0, 0, -.535), 14); cyl(.036, .036, .05, ST, par, M@T(0, 0, -.50)@R('x', 90)@T(0, 0, 0), 12); cyl(.034, .034, .05, ST, par, M@T(0, 0, .54)@R('x', 90), 12)
        q = M@T(0, 0, .57)@R('x', 90); o = mesh([(-.075, .02, 0), (0, .0, .022), (.075, .02, 0), (0, .0, -.022), (0, .235, 0), (-.058, .085, .008), (.058, .085, .008), (-.058, .085, -.008), (.058, .085, -.008), (0, .09, .026), (0, .09, -.026)], [(0, 1, 9, 5), (1, 2, 6, 9), (5, 9, 4), (9, 6, 4), (2, 3, 10, 8), (3, 0, 7, 10), (8, 10, 4), (10, 7, 4), (0, 5, 7), (2, 8, 6), (5, 4, 7), (6, 8, 4), (0, 3, 2, 1)], SD, par, q)
    if split:
        for n_, k in (('l', 1), ('r', -1)): a = named('arm'+n_, b, T(k*.185, .545, .0)); ph(a, T(k*.012, .030, 0)); arm_(a, k, (0, 0, 0), (k*.075, -.10, .01), (k*.095, -.215, .045), 1.25)
        s = named('spear', b, T(-.30, .36, .12)); spear(s, R('x', -8))
    else:
        a = named('arms', b); ph(a, T(.190, .575, 0)); ph(a, T(-.190, .575, 0)); arm_(a, 1, (.190, .545, 0), (.245, .43, -.015), (.225, .315, .035)); arm_(a, -1, (-.190, .545, 0), (-.245, .43, -.055), (-.205, .37, .075)); spear(a, T(-.215, .385, .09)@R('y', 6)@R('x', -13))
    for n_, k in (('l', 1), ('r', -1)): t = named('leg'+n_, root, T(k*.092, .15, 0)); boot(t, T(0, -.15, 0), B, SO, .060, .125, .13)
    return root
def champion(): return knight(True)
def bent(outline, h, r, m, par, M=None, bev=0., cuts=6):
    """a flat shape (x, y), h thick, bent around an upright pillar of radius r(y) or r: belts, plates"""
    import bmesh as bm_; n = len(outline); b = bm_.new(); vs = [b.verts.new((x, y, 0)) for x, y in outline]; b.faces.new(vs); w = max(abs(x) for x, _ in outline)
    for i in range(1, cuts*2):
        x = -w+w*i/cuts; bm_.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    b.verts.ensure_lookup_table(); b.verts.index_update(); v = []; f = [[q.index for q in g.verts] for g in b.faces]; R_ = r if callable(r) else (lambda y: r)
    for q in b.verts: c = R_(q.co.y); a = q.co.x/c; v.append((math.sin(a)*c, q.co.y, math.cos(a)*c))
    b.free(); o = mesh(v, f, m, par, M, None, 'bent'); solid(o, h, 1); return bevel(o, bev, 2) if bev else (shade(o, 50) or o)
def skin_z(name):
    """how far forward the soft piece `name` lies at x, y"""
    v = np.load('%s/%s.npz' % (os.environ['BLOBS'], name))['v']
    def z(x, y): d = np.hypot(v[:, 0]-x, v[:, 1]-y); k = d < .05; return float(v[k][np.argsort(d[k])[:12], 2].max()) if k.any() else 0.
    return z
def line(pts, w, m, par, z, M=None, off=.004, flat=.45):
    """a painted line that follows a soft piece"""
    p = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]): n = max(1, int(math.hypot(x1-x0, y1-y0)/.05)); p += [(x0+(x1-x0)*i/n, y0+(y1-y0)*i/n) for i in range(n)]
    p.append(pts[-1]); return tube([(x, y, z(x, y)+off) for x, y in p], w, m, par, M, 6, flat)
def king():
    """2.9 high with his crown, facing +z: gold pauldron at his right (-x), a sky-blue shawl over his left shoulder and a cape behind"""
    root = named('root'); K = mat('skin', '#f3c7b2', .55); HA = mat('hair', '#f3e6de', .65); EY = mat('eye', '#3a2a2c', .5); G = mat('gold', '#f0a832', .30, .35, .6, coat=.3); GD = mat('golddark', '#c8781a', .4, .3, .5); JW = mat('jewel', '#e8641e', .25, 0, .6, coat=.6); GR = mat('grey', '#9d988f', .4, .1, .5); C = mat('cape', '#1ea2e6', .62, 0, .3); CD = mat('capedark', '#1567ae', .7); CT = mat('capetrim', '#7fd2f8', .5)
    SI = mat('silver', '#c9c0c6', .36, .35, .6); SD = mat('silverdark', '#8d8590', .45, .3); BR = mat('sleeve', '#7d3b28', .65); NV = mat('navy', '#1b2550', .7); GL = mat('glove', '#a8452f', .6, 0, .3); BE = mat('belt', '#5b2217', .6, 0, .4); TR = mat('trousers', '#4b1f17', .75); BT = mat('boot', '#5c2a1e', .65); ST = mat('steel', '#dfe4ee', .22, .75, .6, coat=.4)
    hy = 1.02; hip = named('hip', root, T(0, hy, 0)); ch = named('chest', hip); q = T(0, -hy, 0); P = [(0, 1.04), (.365, 1.06), (.385, 1.17), (.415, 1.32), (.440, 1.50), (.425, 1.66), (.36, 1.82), (.20, 1.96), (0, 1.99)]; sz = .80; Rr = lambda y: np.interp(y, [b for _, b in P[1:-1]], [a for a, _ in P[1:-1]])
    lathe(P, SI, ch, q@S(1, 1, sz), 40, 60, wave=lambda a, t, r: r*(1+.018*abs(math.sin(a*5)))); zf = lambda x, y: sz*math.sqrt(max(.0, Rr(y)**2-x*x))
    for off, w, m in ((0, .020, G), (-.055, .011, GD)):
        v = [(-.33, 1.70), (-.17, 1.625), (0, 1.485), (.17, 1.625), (.33, 1.70)]; tube([(x, y+off, zf(x, y+off)+.012) for (x0, y0), (x1, y1) in zip(v, v[1:]) for i in range(5) for x, y in [(x0+(x1-x0)*i/5, y0+(y1-y0)*i/5)]]+[(.33, 1.70+off, zf(.33, 1.70)+.012)], w, m, ch, q, 7, .8)
    ball(1, JW, ch, q@T(0, 1.60, zf(0, 1.60)+.015)@S(.062, .055, .030), 14); tube([(-.40, 1.33, zf(-.40, 1.33)+.02), (-.22, 1.22, zf(-.22, 1.22)+.03), (0, 1.175, zf(0, 1.175)+.03), (.22, 1.22, zf(.22, 1.22)+.03), (.40, 1.33, zf(.40, 1.33)+.02)], .018, CT, ch, q, 7)
    soft('king_shawl', C, ch, q, .10); lathe([(.36, 1.0), (.405, 1.03), (.405, 1.17), (.385, 1.21)], C, hip, q@S(1, 1, .84), 32, 50)
    # belt, buckle, studs
    lathe([(.405, .990), (.432, 1.0), (.432, 1.105), (.405, 1.115)], BE, hip, q@S(1, 1, .84), 36, 40); z0 = .432*.84; box(.205, .155, .05, G, hip, q@T(0, 1.05, z0), .022, 2); box(.115, .075, .03, GD, hip, q@T(0, 1.05, z0+.022), .010, 1); [ball(.017, G, hip, q@T(math.sin(a)*.436, 1.052, math.cos(a)*.436*.84), 8) for a in (.52, .78, 1.04, 1.32, -.52, -.78, -1.04, -1.32)]
    # the skirt: five panels with dark slits, a pale chevron on the front one
    lathe([(.39, 1.01), (.425, .86), (.475, .64), (.505, .475), (.482, .465), (.36, .98)], C, hip, q@S(1, 1, .84), 40, 50, wave=lambda a, t, r: r*(1-.10*max(0, math.cos((a-math.radians(36))*5))**24*t)); [tube([(math.sin(a)*r, y, math.cos(a)*r*.84) for r, y in ((.402, .99), (.418, .86), (.462, .64), (.492, .475))], .014, CD, hip, q, 6) for a in [math.radians(36+72*i) for i in range(5)]]
    tube([(-.24, .735, .36), (-.12, .79, .392), (0, .865, .385), (.12, .79, .392), (.24, .735, .36)], .016, CD, hip, q, 6); lathe([(.502, .480), (.516, .476), (.512, .505), (.498, .508)], CT, hip, q@S(1, 1, .84), 40, 50)
    # the cape behind
    n, m = 26, 10; v = []
    for i in range(n+1):
        u = i/n
        for j in range(m+1): t = j/m; x = -.46-.20*t+u*(1.30+.42*t); y = 2.02-.10*(2*u-1)**2-1.64*t; z = -.24-.20*math.sin(math.pi*u)-.10*t+.036*math.cos(u*21)*t+(.30*max(0, u-.80)/.2+.24*max(0, .16-u)/.16)*(1-.4*t); v.append((x, y, z))
    cp = named('cape', ch, T(0, .95, -.25)); o = mesh(v, [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)], C, cp, T(0, -.95, .25)@q, 60, 'cape'); solid(o, .03)
    # the head: face, hair, crown
    h = named('head', ch, T(0, 2.16-hy, .05)); hq = T(0, -2.16, -.05); soft('king_face', K, h, hq, .14); soft('king_hair', HA, h, hq, .10)
    for k in (1, -1): ball(1, EY, h, hq@T(k*.080, 2.448, .272)@R('y', k*20)@S(.034, .013, .014), 8)
    N = 60; top = lambda a: .105+max([w0*max(0, 1-abs((a-c+math.pi) % (2*math.pi)-math.pi)/b)**.85 for c, w0, b in ((0, .215, .34), (.80, .150, .30), (-.80, .150, .30), (1.75, .13, .32), (-1.75, .13, .32), (2.65, .13, .3), (-2.65, .13, .3))]); v = []
    for i in range(N):
        a = 2*math.pi*i/N; dip = -.030*max(0, 1-abs((a+math.pi) % (2*math.pi)-math.pi)/.5)
        for r, y in ((.200, dip), (.213, dip+.012), (.206, .055), (.216+.02*top(a), top(a)-.006), (.200+.02*top(a), top(a)), (.186, .05), (.186, dip)): v.append((math.sin(a)*r, y, math.cos(a)*r*1.04))
    CM = hq@T(0, 2.565, .085)@R('x', -5); mesh(v, [(i*7+j, ((i+1) % N)*7+j, ((i+1) % N)*7+(j+1) % 7, i*7+(j+1) % 7) for i in range(N) for j in range(7)], G, h, CM, 40, 'crown')
    lathe([(.206, .030), (.222, .036), (.222, .062), (.206, .068)], GD, h, CM@S(1, 1, 1.04), 40, 40); ball(1, JW, h, CM@T(0, .125, .222)@S(.030, .044, .018), 12); [ball(.018, JW, h, CM@T(math.sin(a)*.218, .10, math.cos(a)*.227), 8) for a in (.80, -.80)]
    # arms: a dark one under the golden pauldron, a brown one under the shawl; engraved golden bracers, big gloves
    for n_, k in (('l', 1), ('r', -1)):
        a = named('arm'+n_, ch, T(k*.50, 1.96-hy, .0)@R('z', k*19)); limb((0, 0, 0), (0, -.48, 0), .165, .130, BR if k > 0 else NV, a, None, 16); f_ = named('fore'+n_, a, T(0, -.49, 0)@R('z', -k*12)@R('x', -12)); limb((0, .02, 0), (0, -.36, 0), .125, .105, BR if k > 0 else NV, f_, None, 14)
        lathe([(.135, -.02), (.172, -.015), (.180, -.045), (.165, -.075), (.150, -.20), (.138, -.33), (.148, -.355), (.150, -.38), (.115, -.385)], G, f_, None, 28, 45); torus(.176, .018, GD, f_, T(0, -.045, 0), 24, 6); torus(.146, .015, GD, f_, T(0, -.365, 0), 24, 6)
        for s_ in (1, -1): tube([(s_*.02, -.11, .163), (s_*.075, -.14, .140), (s_*.07, -.20, .137), (s_*.02, -.215, .150), (s_*.03, -.27, .142), (s_*.07, -.30, .122)], .010, GD, f_, R('y', k*25), 6)
        hd = named('hand'+n_, f_, T(0, -.40, 0)); soft('fist', GL, hd, S(-k*.74, .74, .74), .16)
    sw = named('sword', [o for o in bpy.data.objects if o.name.split('.')[0] == 'handr'][-1], T(0, -.10, .02)@R('x', 90)); limb((0, -.20, 0), (0, .16, 0), .035, .035, BE, sw, None, 8); ball(.060, G, sw, T(0, -.23, 0), 12); slab([(-.24, .16), (.24, .16), (.20, .235), (.06, .25), (-.06, .25), (-.20, .235)], .09, G, sw, None, .02, 2)
    mesh([(-.115, .24, 0), (0, .24, .034), (.115, .24, 0), (0, .24, -.034), (-.105, 1.36, 0), (0, 1.36, .030), (.105, 1.36, 0), (0, 1.36, -.030), (0, 1.62, 0)], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 8), (5, 6, 8), (6, 7, 8), (7, 4, 8), (0, 3, 2, 1)], ST, sw)
    # the pauldron: a golden flame that rises beside his ear, a grey stone in it, a rosette below
    pl = named('plate', ch, T(-.52, 1.93-hy, .10)@R('y', -16)); F = [(-.22, -.14), (-.27, .10), (-.25, .28), (-.10, .62), (.06, .78), (.25, .80), (.20, .60), (.09, .38), (.07, .14), (.10, -.10), (.0, -.20)]; slab(F, .10, GD, pl, None, .03, 2); slab([(x*.80-.015, y*.86+.03) for x, y in F], .06, G, pl, T(0, 0, .045), .025, 2)
    slab([(-.09, .02), (.05, .22), (.0, .46), (-.16, .27)], .07, GR, pl, T(-.005, .03, .07), .03, 1); torus(.085, .038, G, pl, T(.06, -.10, .10)@R('x', 82), 24, 10); ball(.055, GD, pl, T(.06, -.10, .10), 12); ball(1, GD, ch, q@T(-.53, 1.93, -.02)@S(.23, .19, .24), 18)
    for n_, k in (('l', 1), ('r', -1)):
        t = named('leg'+n_, hip, T(k*.185, .56-hy, 0)); limb((0, .10, 0), (0, -.34, 0), .150, .115, TR, t, None, 14); lathe([(.10, -.55), (.142, -.55), (.135, -.44), (.128, -.30), (.150, -.225), (.142, -.205), (.10, -.21)], BT, t, None, 20, 45); ball(1, BT, t, T(0, -.485, .085)@S(.135, .085, .200), 16); torus(.146, .014, GD, t, T(0, -.222, 0), 20, 6)
    return root
def ogre():
    """the horned giant, 3.7 high (the first one is drawn smaller): steel cap with cream horns, brown beard, a red mantle, a tattooed belly, a steel plate on his belt, baggy red trousers, steel boots with claws, a horned skull on his left shoulder"""
    root = named('root'); K = mat('skin', '#dca796', .55, 0, .3); FI = mat('hand', '#a76452', .55, 0, .3); TT = mat('tattoo', '#7d6256', .8); RD = mat('mantle', '#cf1a1e', .55, 0, .35, sheen=.2); BD = mat('beard', '#6d4238', .8); CA = mat('cap', '#8f9fc4', .26, .55, .6, coat=.4); HO = mat('horn', '#efe4cf', .45, 0, .4, coat=.2); ST = mat('steel', '#a9acb8', .28, .7, .6, coat=.2); SD = mat('steeldark', '#5c5d69', .38, .6, .5); BO = mat('boss', '#26232a', .22, .4, .6, coat=.6); LE = mat('leather', '#5d3427', .7); RT = mat('trousers', '#a3141a', .70, 0, .3); CR = mat('cream', '#e6cdb2', .7); GY = mat('cloth', '#75707a', .75); BN = mat('bone', '#efeae4', .6); EY = mat('eye', '#fbe9d2', .4); PU = mat('pupil', '#2a1512', .4); BT = mat('boot', '#6e6a74', .4, .4, .5)
    hy = 1.30; hip = named('hip', root, T(0, hy, 0)); ch = named('chest', hip); q = T(0, -hy, 0); soft('ogre_skin', K, ch, q, .10); soft('ogre_mantle', RD, ch, q, .09); z = skin_z('ogre_skin')
    for L in ([(0, 2.30), (.085, 2.215), (0, 2.13), (-.085, 2.215), (0, 2.30)], [(0, 2.02), (.095, 1.90), (0, 1.78), (-.095, 1.90), (0, 2.02)]): line(L, .021, TT, ch, z, q)
    for k in (1, -1):
        for L in ([(k*.16, 1.82), (k*.20, 1.95)], [(k*.20, 1.95), (k*.17, 2.06)], [(k*.20, 1.95), (k*.27, 2.02)], [(k*.33, 2.03), (k*.38, 2.11), (k*.44, 2.05)], [(k*.60, 2.06), (k*.50, 1.86), (k*.40, 1.80), (k*.35, 1.90)], [(k*.13, 1.72), (k*.22, 1.66), (k*.30, 1.73)]): line(L, .021, TT, ch, z, q)
    # brooches and the chain between them
    for k in (1, -1):
        M = q@T(k*.40, 2.475, .625)@R('y', k*22)@R('x', -8); a = .135; b = .080; slab([(-a, -a), (0, -b), (a, -a), (b, 0), (a, a), (0, b), (-a, a), (-b, 0)], .05, SD, ch, M, .012, 1); slab([(-a*.82, -a*.82), (0, -b*.86), (a*.82, -a*.82), (b*.86, 0), (a*.82, a*.82), (0, b*.86), (-a*.82, a*.82), (-b*.86, 0)], .03, ST, ch, M@T(0, 0, .024), .010, 1); ball(.044, ST, ch, M@T(0, 0, .035), 12)
    for i in range(9):
        t = (i+.5)/9; x = .30*(2*t-1); y = 2.455-.085*math.sin(math.pi*t); torus(.034, .0125, ST if i % 2 else SD, ch, q@T(x, y, z(x, y)+.030)@R('z', math.degrees(math.atan2(-.085*math.pi*math.cos(math.pi*t), .60)))@R('x', 90 if i % 2 else 35)@S(1.35, 1, .9), 12, 5)
    slab([(-.075, .05), (.075, .05), (0, -.09)], .035, ST, ch, q@T(0, 2.335, z(0, 2.335)+.03), .010, 1)
    # the head
    h = named('head', ch, T(0, 2.86-hy, .30)); hq = T(0, -2.86, -.30); soft('ogre_face', K, h, hq, .15); soft('ogre_beard', BD, h, hq, .13)
    for k in (1, -1): ball(1, EY, h, hq@T(k*.105, 3.045, .690)@R('y', k*18)@R('z', k*8)@S(.044, .020, .020), 10); ball(1, PU, h, hq@T(k*.098, 3.045, .707)@S(.016, .017, .010), 8); limb((k*.030, 3.078, .752), (k*.180, 3.125, .690), .026, .016, BD, h, hq, 8)
    HM = hq@T(0, 3.10, .485)@R('x', 10); lathe([(0, .285), (.055, .278), (.135, .245), (.210, .180), (.258, .095), (.275, 0), (.262, -.012), (.24, .0), (0, .10)], CA, h, HM, 32, 50); lathe([(.262, .045), (.286, .038), (.292, .005), (.282, -.018), (.262, -.012)], ST, h, HM, 32, 50); tube([(0, .292, -.10), (0, .300, 0), (0, .262, .135), (0, .170, .232), (0, .03, .292)], [.030, .036, .036, .034, .036], ST, h, HM, 8); slab([(-.040, .05), (.040, .05), (.050, -.09), (0, -.150), (-.050, -.09)], .035, CA, h, HM@T(0, 0, .295)@R('x', 6), .010, 1)
    for k in (1, -1): tube([(k*.20, .09, .0), (k*.31, .06, .02), (k*.46, .02, .05), (k*.61, .035, .08), (k*.715, .13, .10), (k*.765, .28, .11), (k*.765, .42, .10), (k*.740, .50, .09)], [.105, .118, .118, .104, .082, .056, .028, .004], HO, h, HM, 12); torus(.112, .020, ST, h, HM@T(k*.265, .075, .01)@R('z', 82), 18, 6)
    # arms: bare above, a red cloth and a cream band below the elbow, a spiked steel bracer, big fists
    for n_, k in (('l', 1), ('r', -1)):
        a = named('arm'+n_, ch, T(k*.88, 2.66-hy, .0)@R('z', k*20)); soft('ogre_upper', K, a, None, .10); f_ = named('fore'+n_, a, T(0, -.64, 0)@R('z', -k*8)@R('x', -26)); soft('ogre_fore', K, f_, None, .11)
        lathe([(.16, .06), (.250, .04), (.275, -.06), (.268, -.16), (.235, -.17), (.16, -.12)], RD, f_, None, 22, 50, wave=lambda a_, t, r: r*(1+.04*math.cos(a_*6)*t)); lathe([(.20, -.13), (.262, -.14), (.268, -.18), (.258, -.215), (.20, -.21)], CR, f_, None, 22, 50); lathe([(.20, -.20), (.268, -.205), (.276, -.25), (.250, -.40), (.222, -.52), (.236, -.55), (.236, -.60), (.17, -.61)], ST, f_, None, 24, 45); torus(.236, .018, SD, f_, T(0, -.575, 0), 22, 6)
        for i, y in enumerate((-.27, -.40, -.52)): spike(.052, .15, ST, f_, T(k*(.255-.02*i), y, 0)@R('z', -k*78), 10)
        slab([(-.06, 0), (0, .09), (.06, 0), (0, -.09)], .05, BO, f_, T(0, -.36, .245)@R('x', 8), .018, 1); hd = named('hand'+n_, f_, T(0, -.60, 0)); soft('fist', FI, hd, S(-k*1.45, 1.45, 1.45), .18)
    # belt, plate, loincloth
    lathe([(.66, 1.40), (.735, 1.42), (.750, 1.49), (.735, 1.57), (.66, 1.59)], LE, hip, q@T(0, 0, .06)@S(1, 1, .90), 36, 45); rb = .74
    bent([(-.68, 1.60), (-.46, 1.62), (-.24, 1.70), (-.08, 1.86), (0, 1.93), (.08, 1.86), (.24, 1.70), (.46, 1.62), (.68, 1.60), (.50, 1.44), (.37, 1.26), (.20, 1.05), (0, .95), (-.20, 1.05), (-.37, 1.26), (-.50, 1.44)], .06, rb, ST, hip, q@T(0, 0, .09)@S(1, 1, .92), .016, 8); M = q@T(0, 1.375, .09+rb*.92+.05); lathe([(.325, -.03), (.335, .02), (.308, .065), (.262, .075), (.245, .052)], ST, hip, M@R('x', 90), 30, 45); lathe([(0, .160), (.092, .152), (.178, .118), (.232, .068), (.254, .02), (0, .02)], BO, hip, M@R('x', 90), 28, 60)
    for k in (1, -1): bent([(k*.50, 1.62), (k*.98, 1.86), (k*.92, 1.56), (k*.74, 1.28), (k*.46, 1.36)][::k], .05, rb, LE, hip, q@T(0, 0, .07)@S(1, 1, .92), .012, 8); [ball(.028, ST, hip, q@T(math.sin(x/rb)*(rb+.06), y, .07+math.cos(x/rb)*(rb+.06)*.92), 8) for x, y in ((k*.72, 1.56), (k*.86, 1.70), (k*.74, 1.38))]
    lc = named('cloth', hip, T(0, 1.14-hy, .74)); slab([(-.24, .06), (.24, .06), (.215, -.52), (.10, -.60), (0, -.56), (-.10, -.62), (-.215, -.50)], .045, GY, lc, None, .012, 1); [ball(.028, ST, lc, T(x, y, .028), 8) for x in (-.13, 0, .13) for y in (-.08, -.24, -.40)]
    # legs
    for n_, k in (('l', 1), ('r', -1)):
        t = named('leg'+n_, hip, T(k*.375, 1.22-hy, .02)@R('z', k*5)); soft('ogre_thigh', RT, t, None, .09); c = named('shin'+n_, t, T(0, -.50, .02)@R('z', -k*5)); soft('ogre_shin', BT, c, None, .11); lathe([(.21, .03), (.275, .02), (.288, -.03), (.270, -.08), (.21, -.09)], CR, c, None, 22, 50); lathe([(.20, -.12), (.255, -.13), (.250, -.34), (.235, -.36), (.19, -.35)], ST, c, T(0, 0, .0), 22, 45); [spike(.060, .22, HO, c, T(x, -.615, .47-abs(x)*.35)@R('y', x*110)@R('x', 100), 8) for x in (-.13, 0, .13)]; spike(.055, .15, ST, c, T(0, -.10, .24)@R('x', 70), 8)
    # the skull on his left shoulder
    sk = named('skull', ch, T(.74, 3.24-hy, .02)@R('y', 14)@R('x', 8)@S(1.12)); soft('skull', BN, sk, None, .11); [ball(1, PU, sk, T(x, -.045, .275)@S(.058, .050, .05), 10) for x in (-.122, .122)]; [box(.040, .07, .03, BN, sk, T(x, -.265, .50-abs(x)*.6), .008, 1) for x in (-.09, -.03, .03, .09)]
    for k in (1, -1): tube([(k*.20, .06, -.02), (k*.33, .02, .0), (k*.47, .03, .03), (k*.57, .13, .05), (k*.60, .28, .05), (k*.57, .40, .04)], [.075, .080, .070, .052, .028, .004], HO, sk, None, 10)
    return root
def stake():
    """one post of the gate and of the +1 boards: brown wood, a grey cap and a grey foot; .16 wide, 1.02 high"""
    root = named('root'); W = mat('wood', '#a5744f', .65, 0, .3); G = mat('cap', '#8f878d', .6, 0, .3); box(.135, .86, .135, W, root, T(0, .47, 0), .012, 1); lathe([(.128, .06), (.124, .0), (.10, 0)], G, root, R('y', 45), 4, 30)
    box(.185, .085, .185, G, root, T(0, .0425, 0), .014, 1); box(.178, .070, .178, G, root, T(0, .915, 0), .012, 1); box(.150, .055, .150, G, root, T(0, .970, 0), .014, 1); return root
MODELS = dict(stake=stake, archer=archer, knight=knight, champion=champion, king=king, ogre=ogre)
