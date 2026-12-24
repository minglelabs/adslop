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
    wave = lambda a, t, r: r*(1+(.035*math.cos(a*6)*t)); lathe([(.080, .392), (.094, .370), (.126, .325), (.155, .260), (.174, .195), (.182, .140), (.182, .130), (.168, .130), (.10, .30)], L, b, S(1, 1, .92), 36, 60, wave=wave)
    for i in range(6):          # the dark seams of the skirt
        a = math.radians(i*60+30); q = [(.096, .368), (.129, .323), (.158, .258), (.177, .193), (.185, .140), (.185, .128)]; tube([(math.sin(a)*r*.965, y, math.cos(a)*r*.965*.92) for r, y in q], .0085, D, b, None, 6)
    torus(.086, .009, D, b, T(0, .382, 0)@S(1, 1, .94), 24, 6)
    h = b; HM = T(0, .682, -.004)@R('z', 13)@R('x', -5)@S(.90, 1, .90); lathe([(0, .168), (.009, .165), (.024, .156), (.044, .138), (.064, .110), (.079, .076), (.087, .040), (.090, .004), (.090, -.012), (0, -.012)], H, h, HM, 28, 60, wave=lambda a, t, r: r*(1+.035*abs(math.cos(a))**14*(t > .02))); lathe([(.086, .006), (.103, -.004), (.107, -.013), (.101, -.022), (.084, -.016)], RM, h, HM, 28, 60)
    # the bow lies flat before him: a golden grip, blue limbs, a ring at each tip, the string below
    c = named('bow', b); place(c, T(-.105, .600, .155)@R('y', -4)@R('z', -5)); limb((.05, 0, 0), (-.045, 0, 0), .019, .019, G, c, None, 8); box(.045, .046, .040, G, c, T(-.055, 0, 0), .006, 1)
    for k in (1, -1): tube([(-k*.05, 0, 0), (-k*.12, .003, -.006), (-k*.19, .0, -.030)], [.018, .015, .010], H, c, None, 8, 1.4); torus(.016, .0065, G, c, T(-k*.205, 0, -.036)@R('x', 90), 12, 5); limb((-k*.200, -.010, -.040), (0, -.018, -.095), .0045, .0045, W, c, None, 4)
    for n, k in (('l', 1), ('r', -1)): t = named('leg'+n, root, T(k*.100, .15, 0)); boot(t, T(0, -.15, 0), B, SO, .062, .125, .13)
    return root
def knight():
    """a squat man under a big helmet: a blue tongue of a cape down his back, brown arms with a pale cuff, and a long spear that every man holds in his own way"""
    root = named('root'); LE = mat('leather', '#7c4132', .62, 0, .3); LD = mat('dark', '#47201a', .7); C = mat('cape', '#1b62c4', .58, 0, .3); CL = mat('fold', '#5da2ee', .55, 0, .3); H = mat('helmet', '#c9cbd8', .32, .20, .6, coat=.35); HG = mat('guard', '#a3a7bb', .42, .15, .5); WH = mat('band', '#e9d6cb', .55); GL = mat('glove', '#6d4030', .65); B = mat('boot', '#4c3a35', .7); SO = mat('sole', '#b5a59f', .7); SH = mat('shaft', '#a9583c', .55, 0, .4); ST = mat('steel', '#b9b6bd', .34, .55, .6); SD = mat('blade', '#8f8d97', .42, .4, .5)
    LC = mat('hem', '#0c3376', .6)
    b = named('body', root); prof = [(0, .100), (.150, .100), (.192, .116), (.198, .16), (.194, .24), (.196, .34), (.193, .42), (.168, .475), (.110, .515), (.05, .530), (0, .532)]
    ys = [q[1] for q in prof[1:]]; rs = [q[0] for q in prof[1:]]; R_ = lambda y: float(np.interp(y, ys, rs))
    lathe(prof, LE, b, S(1, 1, .88), 46, 60); [torus(R_(y)+.002, .0075, LD, b, T(0, y, 0)@S(1, 1.1, .88), 38, 5) for y in (.128, .205, .268)]
    sheet(88, lambda a: .538, lambda a: .345+.10*(abs(a)/1.54)**2.2+.006*math.sin(a*9), lambda a, y: R_(y)+.012, C, b, R('y', 180), .016, 34, 8, .88, (LC, .010)); sheet(80, lambda a: .542, lambda a: .455+.05*(abs(a)/1.4)**2, lambda a, y: R_(y)+.040, CL, b, R('y', 180), .012, 28, 5, .88)
    # the helmet: a dome, a crease round it, and a guard that flares over the neck in flat pieces
    h = named('head', b, T(0, .582, .030)); lathe([(0, .124), (.028, .121), (.056, .108), (.078, .084), (.091, .050), (.094, .018), (.094, -.012), (0, -.012)], H, h, None, 28, 60); lathe([(.091, .022), (.102, .014), (.102, 0), (.093, -.008)], HG, h, None, 28, 50)
    v = []; n = 10
    for y, r in ((.002, .097), (-.032, .103), (-.072, .122), (-.081, .120), (-.036, .092)): v += [(math.sin(math.radians(180-128+256*i/n))*r*(1.05 if i % 2 == 0 else .98), y-.011*(i % 2), math.cos(math.radians(180-128+256*i/n))*r*(1.05 if i % 2 == 0 else .98)) for i in range(n+1)]
    m = n+1; f = [(e*m+i, e*m+i+1, (e+1)*m+i+1, (e+1)*m+i) for e in range(4) for i in range(n)]; mesh(v, f, H, h, None, 24)
    sheet(54, lambda a: .004, lambda a: -.045-.040*max(0, 1-abs(a)/.9), lambda a, y: .101, HG, h, None, .010, 14, 3, 1); ball(.078, LD, h, T(0, -.03, .004), 12)
    a = named('arms', b)
    for k, up, el, ha in ((1, (.160, .425, .0), (.228, .305, -.020), (.190, .232, .078)), (-1, (-.160, .425, .0), (-.232, .310, -.020), (-.200, .230, .075))):
        ball(1, LE, a, T(up[0], up[1]+.014, up[2])@S(.072, .066, .082), 16); limb(up, el, .062, .052, LE, a, None, 12); d = np.array(ha, float)-np.array(el, float); d /= np.linalg.norm(d); e = np.array(el, float); limb(el, ha, .046, .046, GL, a, None, 12); cyl(.070, .076, .058, WH, a, T(*(e+d*.022))@Matrix_to(d), 14, .012); ball(.058, GL, a, T(*ha), 12)
    p = named('spear', a, T(-.205, .222, .080)); limb((0, 0, -.42), (0, 0, .46), .026, .023, SH, p, None, 10); ball(.039, ST, p, T(0, 0, -.45), 14); cyl(.032, .032, .055, ST, p, T(0, 0, -.415)@R('x', 90), 12); cyl(.030, .030, .060, ST, p, T(0, 0, .43)@R('x', 90), 12)
    q = T(0, 0, .47)@R('x', 90); mesh([(-.085, .02, 0), (0, .0, .022), (.085, .02, 0), (0, .0, -.022), (0, .235, 0), (-.066, .085, .008), (.066, .085, .008), (-.066, .085, -.008), (.066, .085, -.008), (0, .09, .026), (0, .09, -.026)], [(0, 1, 9, 5), (1, 2, 6, 9), (5, 9, 4), (9, 6, 4), (2, 3, 10, 8), (3, 0, 7, 10), (8, 10, 4), (10, 7, 4), (0, 5, 7), (2, 8, 6), (5, 4, 7), (6, 8, 4), (0, 3, 2, 1)], SD, p, q)
    for n_, k in (('l', 1), ('r', -1)): t = named('leg'+n_, root, T(k*.080, .130, 0)); boot(t, T(0, -.130, 0), B, SO, .058, .125, .12)
    return root
def Matrix_to(d):
    """turns the y axis into the direction d"""
    y = Vector(d).normalized(); x = y.orthogonal().normalized(); z = x.cross(y); return Matrix(((x[0], y[0], z[0], 0), (x[1], y[1], z[1], 0), (x[2], y[2], z[2], 0), (0, 0, 0, 1)))
def sheet(amax, top, low, rad, m, par, M=None, th=.012, n=30, k=6, flat=.88, rim=None):
    """a bent plate round the front of somebody: from top(a) down to low(a), rad(a, y) away from his middle"""
    v = []; f = []; e = []
    for i in range(n+1):
        a = math.radians(-amax+2*amax*i/n)
        for j in range(k+1): y = top(a)+(low(a)-top(a))*j/k; r = rad(a, y); v.append((math.sin(a)*r, y, math.cos(a)*r*flat))
        e.append(v[-1])
    f = [(i*(k+1)+j, (i+1)*(k+1)+j, (i+1)*(k+1)+j+1, i*(k+1)+j+1) for i in range(n) for j in range(k)]; o = mesh(v, f, m, par, M, 60); solid(o, th, 1)
    if rim: tube([(x*1.02, y, z*1.02) for x, y, z in e], rim[1], rim[0], par, M, 6)
def champion():
    """the one who jumps out of the first barrel: a bucket of a helmet, a leather coat in folds with a bib, a light strip and a big white buckle; arms with elbows"""
    root = named('root'); LE = mat('leather', '#b98370', .58, 0, .35); LD = mat('dark', '#4a251d', .7); BI = mat('bib', '#8a5646', .78, 0, .18); TR = mat('trim', '#86b4f2', .5); H = mat('helmet', '#c0c8ea', .30, .40, .6, coat=.3); HG = mat('guard', '#959dc6', .36, .40, .5); VI = mat('visor', '#dcdcf0', .30, .20, .6, coat=.4); V_ = mat('slit', '#33344a', .6); WH = mat('buckle', '#fff8ee', .45); C = mat('sleeve', '#2c62b8', .6); CI = mat('inner', '#a9cbe8', .55); GL = mat('glove', '#7a4837', .75); B = mat('boot', '#6a4236', .7); SH = mat('shoe', '#a87a69', .6); SO = mat('sole', '#efe6e0', .6); PV = mat('pauldron', '#dedcee', .30, .25, .6, coat=.4); PD = mat('edge', '#8f8fb2', .4, .3, .5)
    b = named('body', root); prof = [(0, .150), (.150, .150), (.174, .160), (.178, .22), (.182, .30), (.210, .42), (.236, .50), (.238, .55), (.190, .600), (.10, .630), (0, .632)]
    ys = [q[1] for q in prof[1:]]; rs = [q[0] for q in prof[1:]]; R_ = lambda y: float(np.interp(y, ys, rs))
    lathe(prof, LE, b, S(1, 1, .86), 54, 60)
    for d in (17, 34, 52, 72, 98, 128, 158, 188, 218, 248, 272, 290, 308, 326, 343):          # the folds of the coat
        a = math.radians(d); tube([(math.sin(a)*(R_(y)-.0005), y, math.cos(a)*(R_(y)-.0005)*.86) for y in (.18, .24, .30, .36, .42, .47, .52, .56)], .0042, LD, b, None, 5)
    lathe([(.154, .142), (.183, .148), (.188, .165), (.183, .186), (.165, .188)], TR, b, S(1, 1, .87), 44, 50)
    sheet(4.6, lambda a: .46, lambda a: .185, lambda a, y: R_(y)+.007, TR, b, None, .008, 4, 12, .87)
    for x, y, w, h_ in ((0, .030, .088, .018), (0, -.030, .088, .018), (-.036, 0, .018, .074), (.036, 0, .018, .074)): box(w, h_, .020, WH, b, T(x, .305+y, .170), .005, 2)
    box(.052, .040, .008, V_, b, T(0, .305, .163), .002, 1)
    sheet(62, lambda a: .622, lambda a: .428+.105*(abs(a)/1.08)**2.2, lambda a, y: R_(y)+.010, BI, b, None, .012, 34, 7, .87, (LD, .0085))
    for y in (.508, .478): box(.050, .014, .012, WH, b, T(0, y, R_(y)*.87+.018)@R('x', -4), .003, 1)
    # the plates that stand up beside his helmet
    for k in (1, -1):
        M = T(k*.150, .655, .010)@R('z', -k*18)@R('y', k*90); slab([(-.074, -.055), (.074, -.055), (.082, .030), (.058, .062), (-.058, .062), (-.082, .030)], .020, PV, b, M, .007, 2); slab([(-.060, -.050), (.060, -.050), (.066, .024), (.046, .046), (-.046, .046), (-.066, .024)], .008, PD, b, M@T(0, 0, .010 if k > 0 else -.010), .002, 1)
    # helmet: a round-topped bucket, a band, a visor that ends in a point
    h = named('head', b, T(0, .735, .012)); lathe([(0, .152), (.030, .149), (.062, .136), (.086, .112), (.098, .076), (.101, .035), (.102, -.030), (.098, -.075), (0, -.075)], H, h, S(1, 1, .98), 36, 60); lathe([(.098, .034), (.113, .026), (.118, .004), (.114, -.016), (.098, -.018)], HG, h, S(1, 1, .98), 36, 50)
    sheet(74, lambda a: -.002, lambda a: -.052-.064*max(0, 1-abs(a)/1.05)**1.15, lambda a, y: .112+.010*math.exp(-(a/.10)**2)+.05*max(0, -.02-y)*(1-abs(a)), VI, h, None, .010, 34, 5, .98); sheet(66, lambda a: .0065, lambda a: -.004, lambda a, y: .1195, V_, h, None, .004, 26, 1, .98); ball(.086, V_, h, T(0, -.055, .004), 14)
    for n_, k in (('l', 1), ('r', -1)):
        a = named('arm'+n_, b, T(k*.222, .572, 0)); lathe([(0, .062), (.040, .057), (.072, .036), (.088, .002), (.090, -.022), (.080, -.024), (0, .0)], PV, a, T(k*.012, 0, 0)@R('z', -k*20)@S(1, 1, 1.06), 26, 50); torus(.087, .008, PD, a, T(k*.006, -.021, 0)@R('z', -k*20)@S(1, 1, 1.06), 26, 6)
        limb((0, -.01, 0), (0, -.135, 0), .056, .058, C, a, None, 14); ball(1, CI, a, T(-k*.018, -.085, .022)@S(.050, .052, .046), 14)
        f_ = named('fore'+n_, a, T(0, -.135, 0)); ball(.058, C, f_, None, 14); lathe([(.030, -.004), (.074, -.020), (.084, -.036), (.080, -.050), (.069, -.062), (.071, -.110), (.064, -.135), (.030, -.150)], GL, f_, None, 20, 60, wave=lambda a_, t, r: r*(1+.045*math.cos(a_*7+t*9))); torus(.069, .010, LD, f_, T(0, -.112, 0), 20, 6); ball(1, GL, f_, T(0, -.172, .004)@S(.080, .064, .072), 16); ball(1, GL, f_, T(-k*.030, -.150, .046)@S(.026, .030, .026), 10); [ball(.022, GL, f_, T(x, -.196, .040), 8) for x in (-.036, -.012, .012, .036)]
    for n_, k in (('l', 1), ('r', -1)): t = named('leg'+n_, root, T(k*.076, .165, 0)); limb((0, .02, 0), (0, -.11, 0), .058, .052, B, t, None, 14); boot(t, T(0, -.165, .004)@S(1, .9, 1), SH, SO, .058, .135, .06)
    return root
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
    # the cape behind: it comes out from under the shawl and falls in deep folds; a pale band and a gold line at the hem
    def fold(u, t):
        w = 2*math.pi*(6.5*u+.10*math.sin(t*2.6)); e = max(0, 1-t/.24)**2; d = .008+.056*t**.75
        return (-.46-.22*t+u*(1.29+.40*t)+.012*math.sin(w)*t, 2.06-.12*(2*u-1)**2-1.66*t-.022*math.cos(w)*t, -.22-(.19-.13*e)*math.sin(math.pi*u)-.13*t-d*math.cos(w)+(.30*max(0, u-.82)/.18+.24*max(0, .14-u)/.14)*(1-.4*t))
    def sheetc(t0, t1, n, m, M_, th, nm): o = mesh([fold(i/n, t0+(t1-t0)*j/m) for i in range(n+1) for j in range(m+1)], [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(n) for j in range(m)], M_, cp, T(0, -.95, .25)@q, 60, nm); solid(o, th)
    cp = named('cape', ch, T(0, .95, -.25)); sheetc(0, 1, 66, 10, C, .03, 'cape'); sheetc(.885, .955, 66, 1, CT, .044, 'band'); tube([fold(i/66, 1.0) for i in range(67)], .020, G, cp, T(0, -.95, .25)@q, 6)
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
    root = named('root'); K = mat('skin', '#dca796', .55, 0, .3); FI = mat('hand', '#cf9785', .55, 0, .3); WR = mat('wrap', '#8b7769', .85); CL = mat('claw', '#c3c8d4', .30, .6, .5); TT = mat('tattoo', '#7d6256', .8); RD = mat('mantle', '#cf1a1e', .55, 0, .35, sheen=.2); BD = mat('beard', '#6d4238', .8); CA = mat('cap', '#8f9fc4', .26, .55, .6, coat=.4); HO = mat('horn', '#efe4cf', .45, 0, .4, coat=.2); ST = mat('steel', '#a9acb8', .28, .7, .6, coat=.2); SD = mat('steeldark', '#5c5d69', .38, .6, .5); BO = mat('boss', '#26232a', .22, .4, .6, coat=.6); LE = mat('leather', '#5d3427', .7); RT = mat('trousers', '#a3141a', .70, 0, .3); CR = mat('cream', '#e6cdb2', .7); GY = mat('cloth', '#75707a', .75); BN = mat('bone', '#efeae4', .6); EY = mat('eye', '#fbe9d2', .4); PU = mat('pupil', '#2a1512', .4); BT = mat('boot', '#8d95a8', .32, .55, .5, coat=.2)
    hy = 1.30; hip = named('hip', root, T(0, hy, 0)); ch = named('chest', hip); q = T(0, -hy, 0); soft('ogre_skin', K, ch, q, .10); soft('ogre_mantle', RD, ch, q, .16); z = skin_z('ogre_skin')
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
    for k in (1, -1): tube([(k*.20, .11, .0), (k*.31, .115, .03), (k*.42, .10, .06), (k*.52, .075, .09), (k*.60, .085, .11), (k*.655, .135, .115), (k*.675, .19, .11)], [.112, .122, .114, .094, .066, .034, .005], HO, h, HM, 12); torus(.112, .020, ST, h, HM@T(k*.265, .075, .01)@R('z', 82), 18, 6)
    # arms: bare above, a red cloth and a cream band below the elbow, a spiked steel bracer, big fists
    for n_, k in (('l', 1), ('r', -1)):
        a = named('arm'+n_, ch, T(k*.84, 2.64-hy, .0)@R('z', k*16)); soft('ogre_upper', K, a, None, .10); f_ = named('fore'+n_, a, T(0, -.64, 0)@R('z', -k*8)@R('x', -26)); soft('ogre_fore', K, f_, None, .11)
        [torus(.206-.010*i, .034, WR, a, T(0, -.335-.062*i, .045-.008*i)@R('x', 6-5*i)@R('z', 4*(-1)**i)@S(1.06, 1, 1.02), 22, 8) for i in range(4)]
        lathe([(.16, .02), (.262, .035), (.278, -.02), (.262, -.09), (.16, -.08)], RD, f_, None, 30, 50, wave=lambda a_, t, r: r*(1+.07*math.cos(a_*9)*(1-t))); lathe([(.20, -.055), (.272, -.06), (.282, -.10), (.262, -.30), (.232, -.47), (.246, -.50), (.246, -.555), (.17, -.56)], ST, f_, None, 26, 45); torus(.246, .020, SD, f_, T(0, -.525, 0), 22, 6); torus(.276, .017, SD, f_, T(0, -.095, 0), 24, 6); lathe([(.17, -.55), (.236, -.555), (.246, -.60), (.205, -.655), (.15, -.63)], RD, f_, None, 26, 50, wave=lambda a_, t, r: r*(1+.06*math.cos(a_*8)*t))
        spike(.066, .20, HO, f_, T(k*.262, -.25, .02)@R('z', -k*74), 12)
        torus(.058, .016, SD, f_, T(k*.02, -.27, .262)@R('x', 98), 16, 6); ball(1, BO, f_, T(k*.02, -.27, .252)@S(.055, .055, .022), 12); hd = named('hand'+n_, f_, T(0, -.60, 0)); soft('fist', FI, hd, S(-k*1.45, 1.45, 1.45), .18)
    # belt, plate, loincloth
    lathe([(.66, 1.40), (.735, 1.42), (.750, 1.49), (.735, 1.57), (.66, 1.59)], LE, hip, q@T(0, 0, .06)@S(1, 1, .90), 36, 45); rb = .74
    ball(1, RT, hip, q@T(0, 1.40, .06)@S(.705, .32, .63), 30)   # the seat of his trousers: it fills the belt when he bows
    bent([(-.68, 1.60), (-.46, 1.62), (-.24, 1.70), (-.08, 1.86), (0, 1.93), (.08, 1.86), (.24, 1.70), (.46, 1.62), (.68, 1.60), (.50, 1.44), (.37, 1.26), (.20, 1.05), (0, .95), (-.20, 1.05), (-.37, 1.26), (-.50, 1.44)], .06, rb, ST, hip, q@T(0, 0, .09)@S(1, 1, .92), .016, 8); M = q@T(0, 1.375, .09+rb*.92+.05); lathe([(.325, -.03), (.335, .02), (.308, .065), (.262, .075), (.245, .052)], ST, hip, M@R('x', 90), 30, 45); lathe([(0, .160), (.092, .152), (.178, .118), (.232, .068), (.254, .02), (0, .02)], BO, hip, M@R('x', 90), 28, 60)
    for k in (1, -1): bent([(k*.10, 1.94), (k*.28, 1.74), (k*.50, 1.66), (k*.74, 1.72), (k*.98, 1.93), (k*1.02, 1.80), (k*.74, 1.56), (k*.40, 1.54), (k*.10, 1.80)][::k], .05, rb, RD, hip, q@T(0, 0, .075)@S(1, 1, .92), .014, 8)
    for k in (1, -1): bent([(k*.50, 1.62), (k*.98, 1.86), (k*.92, 1.56), (k*.74, 1.28), (k*.46, 1.36)][::k], .05, rb, LE, hip, q@T(0, 0, .07)@S(1, 1, .92), .012, 8); [ball(.028, ST, hip, q@T(math.sin(x/rb)*(rb+.06), y, .07+math.cos(x/rb)*(rb+.06)*.92), 8) for x, y in ((k*.72, 1.56), (k*.86, 1.70), (k*.74, 1.38))]
    lc = named('cloth', hip, T(0, 1.14-hy, .74)); slab([(-.24, .06), (.24, .06), (.215, -.52), (.10, -.60), (0, -.56), (-.10, -.62), (-.215, -.50)], .045, GY, lc, None, .012, 1); [ball(.028, ST, lc, T(x, y, .028), 8) for x in (-.13, 0, .13) for y in (-.08, -.24, -.40)]
    # legs
    for n_, k in (('l', 1), ('r', -1)):
        t = named('leg'+n_, hip, T(k*.375, 1.22-hy, .02)@R('z', k*5)); soft('ogre_thigh', RT, t, None, .09); c = named('shin'+n_, t, T(0, -.50, .02)@R('z', -k*5)); soft('ogre_shin', BT, c, None, .11); lathe([(.21, .03), (.275, .02), (.288, -.03), (.270, -.08), (.21, -.09)], CR, c, None, 22, 50); lathe([(.20, -.12), (.255, -.13), (.250, -.34), (.235, -.36), (.19, -.35)], ST, c, T(0, 0, .0), 22, 45); [spike(.060, .17, CL, c, T(x, -.615, .47-abs(x)*.35)@R('y', x*110)@R('x', 100), 8) for x in (-.13, 0, .13)]; spike(.055, .15, ST, c, T(0, -.10, .24)@R('x', 70), 8)
    # the skull on his left shoulder
    sk = named('skull', ch, T(.80, 3.18-hy, -.02)@R('y', 14)@R('x', 8)@R('z', -10)@S(.86)); soft('skull', BN, sk, None, .11); [ball(1, PU, sk, T(x, -.045, .275)@S(.058, .050, .05), 10) for x in (-.122, .122)]; [box(.040, .07, .03, BN, sk, T(x, -.265, .50-abs(x)*.6), .008, 1) for x in (-.09, -.03, .03, .09)]
    for k in (1, -1): tube([(k*.20, .06, -.02), (k*.31, .03, .0), (k*.43, .03, .03), (k*.52, .11, .05), (k*.55, .22, .05), (k*.53, .31, .04)], [.078, .082, .070, .052, .028, .004], HO, sk, None, 10)
    return root
def stake():
    """one post of the gate and of the +1 boards: brown wood, a grey cap and a grey foot; .16 wide, 1.02 high"""
    root = named('root'); W = mat('wood', '#b57c55', .65, 0, .3); G = mat('cap', '#857a7c', .65, 0, .25); box(.150, .90, .140, W, root, T(0, .49, 0), .012, 1)
    box(.178, .070, .172, G, root, T(0, .035, 0), .014, 1); box(.172, .062, .162, G, root, T(0, .955, 0), .012, 1); box(.146, .040, .138, G, root, T(0, 1.000, 0), .014, 1); return root
MODELS = dict(stake=stake, archer=archer, knight=knight, champion=champion, king=king, ogre=ogre)
