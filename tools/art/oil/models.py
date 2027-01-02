"""The oil yard: everything that stands, rolls or is carried in site/oil.html. python3 tools/art/oil/models.py site/assets/oil [name ...]   (needs pip install bpy scikit-image; about 20 seconds)
Sizes come from the ad: fence 1.41 high with a log every .45, counters 2 wide, the pallet 2 x 2, a can .84 x .235 x .62."""
from kit import *
import people
from people import SKINC
M = {}; R = np.random.default_rng(7); pi = math.pi
def keep(k, c, floor=True, reach=1.2, n=40, low=0., **extra): M[k] = (c, floor, reach, n, low, extra)
def ring(c, x, y, z, r, t, col, n=28, m=8, f=MATT, sq=1., tilt=None):
    """a hoop lying flat: r to the middle of it, t its thickness, sq how tall against wide"""
    V = []; Q = []
    for i in range(n):
        a = 2*pi*i/n
        for j in range(m): b = 2*pi*j/m; q = r+t*math.cos(b); V.append((x+math.sin(a)*q, y+t*sq*math.sin(b), z+math.cos(a)*q))
    for i in range(n):
        for j in range(m): k = (i+1) % n; l = (j+1) % m; Q.append((i*m+j, k*m+j, k*m+l, i*m+l))
    c.faces(V, Q, col, f, 80)
def prism(c, pts, d, col, f=MATT, b=0., smooth=30):
    """a flat outline (x, y), counter-clockwise, given a depth along z round z = 0; b: soft edge"""
    k = len(pts); P = np.array(pts, float); mid = P.mean(0); I = mid+(P-mid)*(1-b) if b else P; h = d/2; e = h*.35 if b else 0
    L = [[(x, y, h) for x, y in I]] + ([[(x, y, h-e) for x, y in P]] if b else []) + ([[(x, y, -h+e) for x, y in P]] if b else []) + [[(x, y, -h) for x, y in I]]
    V = [p for r in L for p in r]; Q = [list(range(k)), [(len(L)-1)*k+j for j in range(k)][::-1]]
    for i in range(len(L)-1):
        for j in range(k): a, q = i*k+j, i*k+(j+1) % k; Q.append((a, a+k, q+k, q))
    c.faces(V, Q, col, f, smooth)
def flat(c, pts, y, col, f=MATT):
    """a patch that looks up, its corners (x, z) either way round"""
    a = sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(pts, pts[1:]+pts[:1])); c.quad([(x, y, z) for x, z in (pts if a < 0 else pts[::-1])], col, f)
def cog(n, r0, r1, duty=.5, k=3):
    o = []
    for i in range(n):
        a = 2*pi*i/n; w = 2*pi/n*duty/2; g = 2*pi/n-2*w
        for t in np.linspace(-w, w, k): o.append((math.cos(a+t)*r1, math.sin(a+t)*r1))
        for t in np.linspace(.18, .82, k): o.append((math.cos(a+w+g*t)*r0, math.sin(a+w+g*t)*r0))
    return o
def rock(seed, r, sq=1., n=16, cuts=9, deep=.82, col=('#8d8c98', '#b3b4c4'), flat=True, base=True):
    """a lump cut by planes"""
    q = np.random.default_rng(seed); g = (1+5**.5)/2; D = np.array([(math.cos(2*pi*i/g)*math.sqrt(1-(1-2*(i+.5)/240)**2), 1-2*(i+.5)/240, math.sin(2*pi*i/g)*math.sqrt(1-(1-2*(i+.5)/240)**2)) for i in range(240)])
    N = q.normal(size=(cuts, 3)); N /= np.linalg.norm(N, axis=1, keepdims=True); o = q.uniform(deep*.8, 1, cuts); from scipy.spatial import ConvexHull, HalfspaceIntersection
    H_ = np.r_[np.c_[N, -o], np.c_[np.eye(3), -np.ones(3)*.98], np.c_[-np.eye(3), -np.ones(3)*.98]]; P = HalfspaceIntersection(H_, np.zeros(3)).intersections; P = P*r*np.array([1, sq, 1]); return P
def hull(c, P, col, f=MATT, bev=.06, smooth=20, tint=None):
    """the skin round some points, every face drawn in a little and its edges cut, as on hewn stone"""
    from scipy.spatial import ConvexHull
    h = ConvexHull(P); eq = {}
    for s, e in zip(h.simplices, h.equations): eq.setdefault(tuple(np.round(e, 3)), set()).update(s.tolist())
    V = []; Q = []; at = {}; cen = P[h.vertices].mean(0)
    for e, ids in eq.items():
        n = np.array(e[:3]); ids = list(ids); m = P[ids].mean(0); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); ids.sort(key=lambda i: math.atan2((P[i]-m)@v, (P[i]-m)@u)); q = []
        for i in ids: w = m+(P[i]-m)*(1-bev); at[(e, i)] = len(V); q.append(len(V)); V.append(w)
        if np.cross(np.array(V[q[1]])-V[q[0]], np.array(V[q[2]])-V[q[1]])@n < 0: q = q[::-1]
        Q.append(q)
    for e1, a in eq.items():
        for e2, b in eq.items():
            if e1 < e2:
                s = list(a & b)
                if len(s) == 2:
                    q = [at[(e1, s[0])], at[(e1, s[1])], at[(e2, s[1])], at[(e2, s[0])]]; n = np.cross(np.array(V[q[1]])-V[q[0]], np.array(V[q[2]])-V[q[0]]); Q.append(q if n@(np.array(e1[:3])+e2[:3]) > 0 else q[::-1])
    for i in range(len(P)):
        w = [e for e, a in eq.items() if i in a]
        if len(w) >= 3:
            n = sum(np.array(e[:3]) for e in w); n /= np.linalg.norm(n); u = np.cross(n, (0, 1, 0) if abs(n[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(n, u); w.sort(key=lambda e: math.atan2((np.array(V[at[(e, i)]])-P[i])@v, (np.array(V[at[(e, i)]])-P[i])@u)); Q.append([at[(e, i)] for e in w])
    if tint: c.tinted(V, Q, np.array([tint(np.array(v)) for v in V]), f, smooth)
    else: c.faces(V, Q, col, f, smooth)
# ---- fence
def log(k, r, h, side, top, rim, n=12):
    c = Clay(); c.lathe(0, 0, 0, [(r*1.02, 0), (r, h*.3), (r, h-.05)], [mix(side, '#7c3a22', .42), side, mix(side, '#ffb070', .12)], n, cap=False); c.lathe(0, 0, 0, [(r, h-.05), (r*.96, h-.012), (r*.86, h), (.0001, h)], [rim, rim, top, mix(top, '#ffffff', .12)], n, smooth=40, cap=False); keep(k, c, reach=.7, r=r, h=h)
log('log', .222, 1.36, '#d9793f', '#fbd79b', '#f0bb78'); log('post', .262, 1.78, '#c9703c', '#f3c68a', '#e3a869', 14); log('pale', .222, 1.3, '#d9793f', '#fbd79b', '#f0bb78', 8)
# ---- a counter and its till
def counter():
    c = Clay(); o, d = '#f58443', '#a84a35'
    for x in (-.86, .86):
        for z in (-.3, .3): c.box(x, 0, z, .17, .66, .17, d, .025, shade=('#8c3a2c', '#b85640'), skip=('y-', 'y+'))
    c.box(0, .56, 0, 1.86, .12, .74, '#b9543a', .02, skip=()); c.box(0, .66, 0, 2.02, .15, .92, o, .045, skip=(), shade=('#dd6a34', '#ff9450')); keep('counter', c, low=.35, h=.81)
    c = Clay(); k, l = '#39445e', '#566483'
    c.loft([[(x, y, z) for x, y, z in ((-.27, 0, .26), (.27, 0, .26), (.27, 0, -.25), (-.27, 0, -.25))][::1], [(-.27, .11, .27), (.27, .11, .27), (.27, .2, -.25), (-.27, .2, -.25)], [(-.25, .17, .2), (.25, .17, .2), (.25, .44, -.13), (-.25, .44, -.13)], [(-.23, .2, .14), (.23, .2, .14), (.24, .5, -.18), (-.24, .5, -.18)]], k, SHINE, 25)
    c.box(0, .0, .0, .56, .09, .55, '#2c364d', .02, skip=('y-',)); u = np.array((0, .27, -.33)); u = u/np.linalg.norm(u); nrm = np.array((0, .33, .27)); nrm /= np.linalg.norm(nrm); o0 = np.array((0, .17, .2))
    def key(x, t, w, h, col, up=.022):
        p = o0+u*t+np.array((x, 0, 0))+nrm*.004; c.push(p[0], p[1], p[2], rx=math.atan2(nrm[2], nrm[1])); c.box(0, 0, 0, w, up+.02, h, col, .012, skip=('y-',)); c.pop()
    key(-.105, .085, .17, .12, '#dfe8f4'); key(.105, .085, .17, .12, '#dfe8f4'); key(-.105, .215, .15, .075, '#1d2435'); key(.105, .215, .15, .075, '#1d2435'); key(0, .335, .34, .06, '#9fb0cc', .012)
    c.box(0, .41, -.2, .5, .17, .16, l, .03, skip=('y-',)); c.box(0, .47, -.113, .36, .075, .02, '#8fd0ea', .004, f=GLOW, skip=()); keep('till', c, reach=.35, h=.58)
    c = Clay(); g, hi = '#b9bcc4', '#d5d8df'
    c.loft([[(math.cos(a)*(.40 if abs(math.cos(a)) > .2 else .40)*w, y+math.sin(a)*0, math.sin(a)*.15*w) for a in np.linspace(0, 2*pi, 20, endpoint=False)[::-1]] for y, w in ((0, .84), (.05, .97), (.3, 1.02), (.56, .98), (.62, .82))], g, MATT, 60)
    pts = [(-.2, .58, 0), (-.2, .8, 0), (-.17, .9, 0), (-.09, .975, 0), (0, 1., 0), (.09, .975, 0), (.17, .9, 0), (.2, .8, 0), (.2, .58, 0)]; c.tube(pts, .066, hi, 10); prism_ = [(math.cos(a)*.06, .37+math.sin(a)*.06) for a in np.linspace(-.9, pi+.9, 12)]; c.push(0, 0, .155); prism(c, prism_+[(-.05, .17), (.05, .17)], .02, '#4c4f58'); c.pop(); keep('lock', c, reach=.5, h=1.06)
counter()
# ---- the can: lying flat, its handle and cap to the right
def can(k, body, lid, dark, line):
    c = Clay(); w, h, d = .84, .235, .62; c.box(-.035, .0, 0, w-.07, h*.93, d, body, .035, skip=('y-',), shade=(mix(body, dark, .5), body)); c.box(-.035, h*.5, 0, w-.09, h*.5-.0, d-.02, lid, .03, skip=('y-',), shade=(body, lid))
    y = h+.002
    for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):                    # the pressed cross on the lid
        a = np.array((sx*.3-.035, sz*.215)); b = np.array((sx*.11-.035, sz*.075)); u = (b-a)/np.linalg.norm(b-a); v = np.array((-u[1], u[0]))*.018; flat(c, [(a[0]-v[0], a[1]-v[1]), (b[0]-v[0], b[1]-v[1]), (b[0]+v[0], b[1]+v[1]), (a[0]+v[0], a[1]+v[1])], y, line)
    for (x0, z0), (x1, z1) in (((-.11, -.075), (.11, -.075)), ((.11, -.075), (.11, .075)), ((.11, .075), (-.11, .075)), ((-.11, .075), (-.11, -.075))):
        t = .013; a = (min(x0, x1)-t-.035, min(z0, z1)-t); b = (max(x0, x1)+t-.035, max(z0, z1)+t); flat(c, [(a[0], a[1]), (a[0], b[1]), (b[0], b[1]), (b[0], a[1])], y, line)
    X = w/2-.07
    for z in (-.02, .1, .22): c.box(X+.04, .05, z, .085, h*.62, .05, mix(body, dark, .35), .015, skip=())          # the three bars of the handle
    c.box(X+.065, .07, .1, .04, h*.45, .3, mix(body, dark, .6), .012, skip=()); c.push(X+.03, .115, -.2, rz=-pi/2); c.lathe(0, 0, 0, [(.085, 0), (.085, .05), (.07, .065)], mix(body, '#ffffff', .08), 12); c.lathe(0, .05, 0, [(.045, 0), (.045, .03)], dark, 10); c.pop(); return c
keep('can', can('can', '#ee2230', '#ff6a70', '#8a0d1a', '#c2202c'), reach=.3, h=.235)
def far():                                                       # a can down in the tower: a box with its cap and the bars of its handle
    c = Clay(); c.box(-.035, 0, 0, .77, .235, .62, '#ee2230', .03, skip=('y-',), shade=('#a81420', '#f5343f'))
    for z in (-.02, .1, .22): c.box(.39, .05, z, .085, .145, .05, '#b51624', 0, skip=('y-', 'x-'))
    c.push(.38, .115, -.2, rz=-pi/2); c.lathe(0, 0, 0, [(.085, 0), (.085, .05), (.0001, .051)], '#f0323f', 7); c.pop(); keep('can1', c, reach=.3)
far()
def bar(k, a, b, hi):                                            # metal bars of the second and third yard
    c = Clay(); w, h, d = .84, .235, .5; V = [(x*w/2*s, y, z*d/2*q) for y, s, q in ((0, 1, 1), (h*.86, .84, .78), (h, .78, .7)) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; Q = [(8, 9, 10, 11)]+[(i*4+j, i*4+(j+1) % 4, i*4+4+(j+1) % 4, i*4+4+j) for i in (0, 1) for j in range(4)]; c.faces(V, Q, a, METAL, 20)
    flat(c, [(x*w/2*.55, z*d/2*.38) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))], h+.003, b, METAL); keep(k, c, reach=.3, h=h)
bar('silver', '#c9d8ea', '#e9f3ff', '#ffffff'); bar('gold', '#ffb81c', '#ffe27a', '#ffffff')
def bill():
    c = Clay(); g, l, dk = '#2fae3c', '#8be07a', '#17762b'; w, h, d = .56, .115, .3; c.box(0, 0, 0, w, h, d, g, .012, skip=('y-',), shade=('#1f8f33', '#36b945'))
    y = h+.003; e = lambda rx, rz, x=0, n=14: [(x+math.cos(a)*rx, -math.sin(a)*rz) for a in np.linspace(0, 2*pi, n, endpoint=False)]
    for s in (-1, 1): flat(c, e(.075, .095, s*.155), y, l); flat(c, e(.035, .05, s*.155, 10), y+.002, dk)
    c.box(0, -.002, 0, .1, h+.01, d+.012, '#ffe45c', .008, skip=('y-',), shade=('#e0b93a', '#ffec7a')); keep('bill', c, reach=.25, h=h)
    c = Clay(); c.box(0, 0, 0, w, h, d, g, 0.008, skip=('y-',), shade=('#1f8f33', '#44c552')); c.box(0, -.002, 0, .1, h+.01, d+.012, '#ffe45c', .004, skip=('y-',)); keep('bill1', c, reach=.25)
bill()
# ---- the machine, small and big
def jar():
    c = Clay(); c.lathe(0, 0, 0, [(.9, 0), (.92, .05), (.92, .13), (.87, .19), (.74, .2), (.72, .17), (.0001, .17)], ['#5d80ab', '#6a90bd', '#7fa8d4', '#a9cbee', '#a9cbee', '#8fb7de', '#a8d4f3'], 40, smooth=60, cap=False); keep('jarfoot', c, reach=.8)
    c = Clay(); b, l = '#28a6ec', '#7fd4ff'
    c.lathe(0, 1.02, 0, [(.0001, .0), (.3, .04), (.44, .16), (.5, .32), (.47, .44), (.36, .52)], [mix(b, '#ffffff', .45), mix(b, '#ffffff', .5), mix(b, '#ffffff', .4), mix(b, '#ffffff', .25), b, b], 28, SHINE, 60, cap=False)
    c.push(0, 1.5, 0, rx=-pi/2); prism(c, cog(6, .36, .5, .42), .13, b, SHINE, .05); c.pop(); c.lathe(0, 1.55, 0, [(.33, 0), (.33, .06), (.28, .09), (.0001, .09)], ['#1c6fb2', '#1c6fb2', '#8793ad', '#8793ad'], 24, smooth=40, cap=False); ring(c, 0, 1.6, 0, .3, .05, '#3a4564', 28, 8, SHINE)
    keep('jarhead', c, False, .5)
    c = Clay(); c.push(0, 0, 0, rz=pi/2); c.lathe(0, 0, 0, [(.13, 0), (.13, .08), (.1, .1), (.1, .14), (.13, .16), (.13, .2), (.1, .22), (.1, .26), (.125, .28), (.12, .34)], ['#1b86cf', '#1b86cf', '#d5e6f5', '#d5e6f5', '#35b0f2', '#35b0f2', '#d5e6f5', '#d5e6f5', '#35b0f2', '#1b86cf'], 16, smooth=40); c.pop(); keep('plug', c, False, .3)
    c = Clay(); c.lathe(0, 0, 0, [(.1, -.14), (.1, 0), (.12, .03), (.25, .26), (.265, .3), (.24, .31), (.2, .27), (.07, .05), (.0001, .04)], ['#1b86cf', '#2aa2ea', '#35c0fa', '#45d0ff', '#7fe2ff', '#7fe2ff', '#1878b8', '#123f66', '#123f66'], 20, SHINE, 60, cap=False); keep('nozzle', c, False, .3)
    c = Clay(); c.push(.56, .5, 0, rz=-pi/2+.2); c.lathe(0, 0, 0, [(.12, 0), (.12, .05), (.085, .07), (.085, .22)], ['#35a0ea', '#35a0ea', '#8e8ba6', '#8e8ba6'], 14, METAL, 40); c.pop(); c.tube([(.76, .47, 0), (.86, .46, 0), (.93, .41, 0), (.95, .3, 0)], [.085, .09, .09, .095], '#8e8ba6', 12, METAL); keep('tap', c, False, .4)
def ball():
    c = Clay(); b, d, y = '#22a4f5', '#0d62cf', '#ffe02e'
    for i in range(3): a = 2*pi*i/3+.5; c.push(math.sin(a)*.72, 0, math.cos(a)*.72, ry=a); prismP = [(-.27, 0), (.27, 0), (.31, .2), (.2, .55), (-.2, .55), (-.31, .2)]; prism(c, prismP, .42, '#36bdf9', MATT, .1); c.pop()
    y0 = .98; ring(c, 0, y0, 0, 1.275, .085, '#47c3fb', 48, 8, SHINE, 1.0); ring(c, 0, y0-.1, 0, 1.2, .1, d, 48, 8, MATT, 1.2)
    c.lathe(0, 0, 0, [(.0001, .36), (.5, .4), (.85, .56), (1.1, .8), (1.19, .92)], [d, d, '#1577e0', '#1f8ff0', '#2aa2f6'], 40, smooth=70, cap=False)
    for i in range(6): a = 2*pi*i/6+.12; c.push(math.sin(a)*1.3, y0-.1, math.cos(a)*1.3, ry=a); c.box(0, 0, 0, .2, .22, .14, y, .035, skip=(), shade=('#e0a81c', '#fff05a')); c.pop()
    keep('ballfoot', c, reach=.9)
    c = Clay(); c.push(0, 2.52, 0, rx=-pi/2); pts = cog(8, .4, .53, .42); k = len(pts); inn = [(math.cos(math.atan2(y_, x))*.3, math.sin(math.atan2(y_, x))*.3) for x, y_ in pts]; V = [(x, y_, .05) for x, y_ in pts]+[(x, y_, .05) for x, y_ in inn]+[(x, y_, -.05) for x, y_ in pts]+[(x, y_, -.05) for x, y_ in inn]; Q = []
    for j in range(k): q = (j+1) % k; Q += [(j, q, k+q, k+j), (2*k+j, 2*k+q, q, j), (k+j, k+q, 3*k+q, 3*k+j)]
    c.faces(V, Q, '#4fd0ff', SHINE, 30); c.pop(); keep('ballcap', c, False, .3)
    bolt_ = [(.05, .42), (-.17, -.06), (-.03, -.05), (-.09, -.42), (.17, .08), (.03, .06)]; c = Clay(); prism(c, bolt_[::1] if sum(a[0]*b_[1]-b_[0]*a[1] for a, b_ in zip(bolt_, bolt_[1:]+bolt_[:1])) > 0 else bolt_[::-1], .12, '#ffe21f', GLOW, .08); keep('bolt', c, False, .3)
jar(); ball()
# ---- the furnace
def furnace():
    c = Clay(); b, l, o, y = '#3f93f2', '#8cc4ff', '#ff6a3a', '#ffcf3a'
    c.lathe(0, 0, 0, [(1.28, 0), (1.3, .06), (1.28, .13), (1.14, .17), (1.05, .16)], [mix(b, '#1a4fa8', .5), b, l, l, b], 48, smooth=60, cap=False); ring(c, 0, .17, 0, 1.02, .07, y, 48, 8)
    c.lathe(0, 0, 0, [(1.0, .14), (.9, .55), (.78, 1.05), (.7, 1.5), (.68, 1.6)], [mix(o, '#d83820', .5), o, mix(o, '#ff9a50', .25), mix(o, '#ff9a50', .5), '#ff9a50'], 44, smooth=70, cap=False); ring(c, 0, 1.6, 0, .7, .075, y, 44, 8)
    c.lathe(0, 0, 0, [(.7, 1.62), (.8, 1.68), (.88, 1.8)], [mix(b, '#1a4fa8', .4), b, b], 44, smooth=70, cap=False); ring(c, 0, 1.98, 0, .86, .2, b, 48, 12, MATT, .95); ring(c, 0, 2.0, 0, .86, .155, l, 48, 8, MATT, 1.25); c.lathe(0, 0, 0, [(.72, 2.0), (.68, 1.86), (.0001, 1.84)][::1], ['#e2521c', '#ff8a1e', '#ffb02a'], 40, GLOW, 70, cap=False)
    for a, r_ in ((-pi/2, .97),): c.push(math.sin(a)*r_, .62, math.cos(a)*r_, ry=a, rx=pi/2); c.lathe(0, -.1, 0, [(.2, 0), (.2, .14), (.17, .2), (.0001, .21)], ['#ffb9a0', '#ffb9a0', '#ffe0d0', '#ffe0d0'], 18, smooth=50, cap=False); c.pop()
    c.push(0, .55, .88, rx=pi/2-.15); c.lathe(0, -.05, 0, [(.24, 0), (.24, .1), (.2, .15), (.0001, .15)], ['#ffb48a', '#ffb48a', '#ff8f66', '#ff8f66'], 20, smooth=40, cap=False); c.pop(); c.push(0, .55, 1.03, rx=-.15); prism(c, [(math.cos(t)*.13, math.sin(t)*.13) for t in np.linspace(0, 2*pi, 14, endpoint=False)], .05, '#ffd9c4'); c.pop()
    c.tube([(0, .52, 1.0), (0, .5, 1.18), (0, .43, 1.32), (0, .3, 1.4), (0, .14, 1.42), (0, .05, 1.42)], [.13, .135, .135, .13, .14, .17], '#c9cfe0', 14, METAL); bp = [(.06, .46), (-.2, -.05), (-.04, -.05), (-.1, -.46), (.2, .1), (.04, .08)]; area = sum(a[0]*q[1]-q[0]*a[1] for a, q in zip(bp, bp[1:]+bp[:1])); bp = bp if area > 0 else bp[::-1]
    a = .75; c.push(math.sin(a)*.84, .88, math.cos(a)*.84, ry=a, rx=-.26); prism(c, bp, .1, '#ffe04a', GLOW, .06); c.pop(); keep('furnace', c, reach=1.0, n=56)
furnace()
# ---- the film's roll, and the pipe of the pump (from the film at x = 0 to the plug at x = 3.5)
def pipes():
    c = Clay(); c.lathe(0, 0, 0, [(.3, 0), (.34, .03), (.34, 1.3), (.3, 1.33), (.15, 1.33), (.15, 1.2)], ['#e8ead8', '#f2f4e6', '#e2e2c6', '#ffffff', '#c9ccc4', '#70767c'], 24, smooth=40, cap=False); c.lathe(0, 1.18, 0, [(.15, 0), (.0001, .0)], '#5c6268', 16, cap=False); keep('roll', c, reach=.5)
    c = Clay(); k, l = '#4b5874', '#8fa0c4'; c.push(.0, .42, 0, rz=-pi/2); c.lathe(0, -.06, 0, [(.25, 0), (.27, .03), (.27, .1), (.22, .14), (.2, .24), (.15, .28)], ['#1262c9', '#1f86f0', '#1f86f0', '#4fb0ff', '#1262c9', '#0f4ea6'], 24, SHINE, 50); c.pop()
    c.tube([(.15, .42, 0), (.6, .41, 0), (1.2, .38, 0), (1.9, .35, 0), (2.5, .33, 0), (3.0, .34, 0), (3.2, .38, 0)], [.1, .1, .105, .15, .15, .11, .1], k, 14, METAL); c.push(3.14, .37, 0, rz=-pi/2+.1); c.lathe(0, 0, 0, [(.15, 0), (.17, .03), (.17, .1), (.14, .13), (.14, .3)], ['#232a3a', '#39435c', '#39435c', '#232a3a', '#232a3a'], 18, SHINE, 50); c.pop(); keep('pipe', c, reach=.5)
pipes()
# ---- crates in the corner
def crates():
    c = Clay(); a, b, d = '#a9763e', '#c58f50', '#6e4523'
    def crate(x, y, z, s, ry):
        c.push(x, y, z, ry=ry); c.box(0, .03*s, 0, .9*s, .94*s, .9*s, a, .01, skip=('y-',), shade=('#7d5229', '#a9763e')); t = .1*s; e = .5*s-t/2
        for u in (-1, 1):
            for v in (-1, 1): c.box(u*e, 0, v*e, t, s, t, b, .012, skip=('y-',)); c.box(u*e, 0, 0, t, t, s, b, .012, skip=('y-',)); c.box(u*e, s-t, 0, t, t, s, b, .012, skip=()); c.box(0, 0, u*e, s, t, t, b, .012, skip=('y-',)); c.box(0, s-t, u*e, s, t, t, b, .012, skip=())
        for f in range(5):
            if f < 4: c.push(0, .5*s, 0, ry=f*pi/2)
            else: c.push(0, .5*s, 0, rx=-pi/2)
            for q in (-1, 1): c.push(0, 0, .46*s, rz=q*pi/4); c.box(0, -.55*s, 0, .1*s, 1.1*s, .05*s, b, .008, skip=()); c.pop()
            c.pop()
        c.pop()
    crate(-.62, 0, .18, .92, .5); crate(.38, 0, -.2, .95, -.2); crate(.22, 0, .78, .72, -.35); crate(.0, .93, .05, .9, .22)
    for x, z, h, r in ((.95, -.5, .9, .3), (1.05, -.1, .7, -.2), (.8, -.75, .7, .1), (-.2, -.62, .7, .2), (1.1, .3, .55, .1)): c.push(x, 0, z, rz=-r*.4, ry=r); prism(c, [(-.06, 0), (.06, 0), (.05, h*.8), (0, h), (-.05, h*.8)], .07, d); c.pop()
    keep('crates', c, reach=.8, n=32, low=.55)
crates()
# ---- outside
def tree():
    for k, n in (('tree', 30),):
        c = Clay(); c.lathe(0, 0, 0, [(.17, 0), (.14, .5)], ['#8a4a2c', '#a85c34'], 10, cap=False)
        for i, (y, r, h) in enumerate(((.28, .86, .95), (.78, .74, .95), (1.25, .58, 1.2))):
            V = []; Q = []; rings = [(.55, .1), (1.0, 0), (1.03, .07), (.86, .24), (.58, .5), (.28, .8), (.1, .97), (.0001, 1.0)]; m = len(rings); cols = []
            base = ['#4fa35c', '#62b86e', '#7ccb84'][i]; top = ['#6cc078', '#84d18a', '#a8e6a4'][i]
            for j in range(n):
                a = 2*pi*j/n; w = .5+.5*math.cos(a*7+i*1.3)
                for q, (rr, hh) in enumerate(rings):
                    s = max(0, 1-hh*2.2); k2 = 1+.07*(w-.5)*s*2; dy = -.085*w*s*(0 if q == 0 else 1); V.append((math.sin(a)*rr*r*k2, y+hh*h+dy, math.cos(a)*rr*r*k2)); cols.append(mix(mix(base, '#2f7a48', .45) if q < 2 else base, top, min(1, max(0, hh*1.25-.05))))
            for j in range(n):
                l = (j+1) % n
                for q in range(m-1): Q.append((j*m+q, l*m+q, l*m+q+1, j*m+q+1))
            c.tinted(V, Q, np.array(cols), MATT, 75)
        keep(k, c, reach=.7, low=.18, h=2.45)
    c = Clay()
    for i, (x, z, h) in enumerate(((-.3, .1, .3), (-.12, -.02, .42), (.06, .08, .34), (.22, -.05, .44), (.38, .05, .3))): c.lathe(x, 0, z, [(.055, 0), (.045, h*.4), (.0001, h)], ['#2c7a4c', '#37935a', '#55b070'], 5, smooth=70, cap=False)
    keep('tuft', c, False)
    c = Clay()
    for i in range(6): a = i*1.05; c.push(math.sin(a)*.16, .02, math.cos(a)*.16, ry=a, rx=-.35); flat(c, [(-.07, -.02), (0, .2), (.07, -.02), (0, -.12)], 0, '#4d8a55'); c.pop()
    keep('sprig', c, False)
    for k, s, r, sq in (('rocka', 5, .8, .85), ('rockb', 9, .62, .55), ('rockc', 12, .36, .6)):
        c = Clay(); P = rock(s, r, sq, cuts=11, deep=.75); P[:, 1] = np.maximum(P[:, 1]+r*sq*.45, 0); hull(c, P, None, bev=.045, smooth=16, tint=lambda v: mix('#85849a', '#b9b9cc', np.clip(v[1]/(r*sq*1.4), 0, 1))); keep(k, c, reach=.6)
    c = Clay()
    for x, z, r in ((0, 0, .2), (.24, -.22, .16)): c.lathe(x, 0, z, [(r*.4, 0), (r*.4, .1)], '#f3dcc0', 8, cap=False); c.ball(x, .12, z, r, '#f2553f', 14, 8, sy=.8, lo=.38)
    keep('shroom', c, reach=.4)
tree()
# ---- ore: grey lumps with a pale cut top in rows, gold in heaps
def ore():
    for i, s in enumerate((3, 8)):
        c = Clay(); q = np.random.default_rng(s)
        def prism8(y0, y1, r0, r1, a0, n=8, j=.06):
            P = []
            for y, r in ((y0, r0), (y1, r1)):
                for t in range(n): a = a0+2*pi*(t+q.uniform(-.1, .1))/n; P.append((math.sin(a)*r*(1+q.uniform(-j, j)), y+q.uniform(-.03, .03), math.cos(a)*r*(1+q.uniform(-j, j))))
            return np.array(P)
        sid = lambda y0, y1, lo, hi: (lambda v: mix(lo, hi, np.clip((v[1]-y0)/(y1-y0), 0, 1)))
        hull(c, prism8(0, .62, .6, .66, .2), None, METAL, .05, 14, sid(0, .6, '#4b5564', '#77828f')); hull(c, prism8(.42, .86, .64, .55, .6), None, METAL, .05, 14, sid(.4, .9, '#66717f', '#98a4b2'))
        P = np.r_[prism8(.72, .98, .6, .55, .3, 7), prism8(1.12, 1.16, .36, .34, .5, 7)]; hull(c, P, None, METAL, .035, 14, sid(.72, 1.16, '#8b98a8', '#e6f0fb')); c.push(0, 1.19, 0, ry=.5); c.box(0, -.01, 0, .3, .02, .025, '#4a5563', .004, skip=('y-',)); c.box(.12, -.01, -.04, .025, .02, .1, '#4a5563', .004, skip=('y-',)); c.pop(); keep('ore%d' % i, c, reach=.7, n=32)
    for i, s in enumerate((21, 22, 25)):
        c = Clay(); P = rock(s, .62, .8, cuts=12, deep=.72); hull(c, P, None, METAL, .05, 14, lambda v: mix('#f08a08', '#ffd02e', np.clip(v[1]/.9+.5, 0, 1))); keep('nug%d' % i, c, False, .6, 24)
ore()
def puff():                                                      # a cloud of smoke
    f = lambda p: __import__('functools').reduce(lambda a, b: sdf.smin(a, b, .12), [sdf.ell(p, q, (r, r*.92, r)) for q, r in (((0, .05, 0), .34), ((.3, .0, .06), .24), ((-.3, -.02, .02), .25), ((.08, .22, -.02), .27), ((-.14, .18, .1), .22), ((.14, -.06, .24), .22), ((-.1, -.1, .22), .2))])
    b = Body(); b.part(f, (-.7, -.6, -.5), (.7, .7, .6), 360, lambda V: mix_('#bfcbe0', '#ffffff', np.clip((V[:, 1]+.25)/.5, 0, 1)), people.one(0), step=.03); P, N, C, F, *_ = b.mesh(); c = Clay(); c.P, c.N, c.C, c.F = [P], [N], [C], [F]; keep('puff', c, False, .4)
def mix_(a, b, t): return rgb(a)+(rgb(b)-rgb(a))*t[:, None]
puff()
if __name__ == '__main__':
    import time; t0 = time.time(); out = sys.argv[1]; only = set(sys.argv[2:]); done = {}
    for k, (c, floor, reach, n, low, extra) in M.items():
        if only and k not in only: continue
        P, N, C, F = c.mesh(); A = bake(P, N, floor=floor, reach=reach, n=n); A = low+(1-low)*A; z = np.zeros(len(P)); done[k] = (P, N, C, F, A, z, z, z, extra)
    if not only or 'people' in only: done.update(people.make())
    pack(done, out); print('%.0f s' % (time.time()-t0))
