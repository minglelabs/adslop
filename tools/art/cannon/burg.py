"""The eleventh map, the castle wall in the snow: the iron cannon, the slabs it stands frozen on, a lump of snow and a piece of stone. The ground picture (land.py: burg) takes its cushions of snow from here.
Lengths are the game's; everything stands on y 0. export.py finds the models through props.MODELS."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from fork import named
# where things stand: the same numbers are in site/shooter.html (BURG and its scene)
EDGE, WALL, SLAB = -1.76, -9.23, 1.2425                               # the front of the chutes, the foot of the gates, the room of one slab
GATE = ((-3.245, -1.015), (1.113, 4.02))                              # the two chutes that end at a board
LOW = ((-3.50, -3.245), (-1.015, -.78), (.82, 1.113), (4.02, 4.34))   # the four low walls between them
def outline(w, d, r, step):
    """points along a rectangle with round corners, one every step, and for each the way out"""
    r = min(r, w/2-.002, d/2-.002); a, b = w/2-r, d/2-r; P = []; N = []
    side = (((a+r, b), (a+r, -b), (1, 0)), ((a, -b-r), (-a, -b-r), (0, -1)), ((-a-r, -b), (-a-r, b), (-1, 0)), ((-a, b+r), (a, b+r), (0, 1))); mid = ((a, -b), (-a, -b), (-a, b), (a, b))
    for k in range(4):
        (x0, z0), (x1, z1), o = side[k]; n = max(1, int(round(math.hypot(x1-x0, z1-z0)/step)))
        for i in range(n): P.append((x0+(x1-x0)*i/n, z0+(z1-z0)*i/n)); N.append(o)
        m = max(3, int(round(r*math.pi/2/step)))
        for i in range(m): t = math.radians(90*k+90*i/m); c = (math.cos(t), -math.sin(t)); P.append((mid[k][0]+r*c[0], mid[k][1]+r*c[1])); N.append(c)
    return np.array(P), np.array(N, float)
def cushion(w, d, h, m, par=None, M=None, r=.10, over=.03, drip=(.03, .04), wave=.30, seed=1, step=.05, lump=.012, soft=.14):
    """snow lying on something w wide and d deep, h thick; it hangs a little over the edge. drip = how far its hem hangs down and how much that varies, wave = how long one hanging piece is, lump = how uneven its top is, soft = how round its edge is"""
    g = np.random.default_rng(seed); P, N = outline(w+2*over, d+2*over, r+over, step/min(1., kit.DETAIL**.5)); n = len(P); L = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([P, P[:1]]), axis=0).T))]; whole = L[-1]; L = L[:-1]
    def wander(l, a):
        k = max(3, int(round(whole/l))); q = g.random(k)*2-1; u = L/whole*k; i = u.astype(int) % k; f = u-np.floor(u); f = f*f*(3-2*f); return a*(q[i]*(1-f)+q[(i+1) % k]*f)
    hem = drip[0]+drip[1]*np.clip(wander(wave, .8)+wander(wave*.45, .5), -1, 1.4); side = wander(wave*1.3, .012); R_ = min(h*.95, soft); core = P-N*R_; rings = []
    dome = lambda p: lump*(np.sin(p[:, 0]*7.3+seed)*np.sin(p[:, 1]*6.1+seed*2)+.6*np.sin(p[:, 0]*13.1+1.7*seed)*np.sin(p[:, 1]*11.7))
    for k in (.3, .65): p = core*k; rings.append(np.c_[p[:, 0], h+dome(p), p[:, 1]])
    for a, b in ((0, 1.), (.38, .925), (.71, .705), (.925, .38), (1., 0.)): p = P-N*(R_*(1-a))+N*(side*a)[:, None]; rings.append(np.c_[p[:, 0], h-R_+R_*b+dome(p)*b, p[:, 1]])
    for off, y in ((side, (h-R_-hem)/2), (side-.010, -hem), (side-.045, -hem+.012), (-.0*side-over-.02, 0*hem)): p = P+N*off[:, None]; rings.append(np.c_[p[:, 0], y, p[:, 1]])
    f = [tuple(range(n))]+[(k*n+i, k*n+(i+1) % n, (k+1)*n+(i+1) % n, (k+1)*n+i) for k in range(len(rings)-1) for i in range(n)]+[tuple(range((len(rings)-1)*n, len(rings)*n))[::-1]]
    o = mesh(np.vstack(rings), f, m, par, M, 75, 'snow'); me = o.data; me.update()
    if me.polygons[0].normal.z < 0: me.flip_normals()                      # its top has to look up
    return o
# ---- the models of the game
def iron():
    """the cannon: a round-bellied iron barrel with a blue muzzle, a blue band and a blue cap behind, low between two wooden beams that end in fat rollers. 1 long, 0.79 wide; it points away from the player and a little up"""
    root = named('root'); FE = mat('iron', '#87858c', .30, .30, .5, coat=.45); BL = mat('ring', '#5a9df5', .3, 0, .5, coat=.6); KN = mat('knob', '#3b62ea', .3, 0, .5, coat=.5); BO = mat('bore', '#1b1f2e', .8)
    W = mat('wood', '#b27a45', .6, 0, .4, coat=.1); W2 = mat('wood2', '#8a5a30', .65, 0, .3); HB = mat('hub', '#5b3a20', .65, 0, .3)
    g = named('gun', root); place(g, T(0, .35, 0)@R('x', -84)); B = lambda q: [(x*.95, y) for x, y in q]
    lathe(B([(0, -.43), (.105, -.427), (.150, -.40), (.181, -.34), (.201, -.25), (.209, -.14), (.205, -.02), (.193, .11), (.176, .23), (.163, .31)]), FE, g, None, 40, 60); lathe(B([(.150, .285), (.168, .29), (.174, .302), (.168, .314), (.150, .318)]), BL, g, None, 40, 50); lathe(B([(.157, .31), (.151, .35), (.153, .40)]), FE, g, None, 40, 60)
    lathe(B([(.140, .375), (.158, .38), (.176, .41), (.190, .455), (.194, .50), (.186, .53), (.162, .54), (.138, .53)]), BL, g, None, 40, 45); lathe(B([(.141, .528), (.130, .32), (0, .32)]), BO, g, None, 24, 45)
    lathe(B([(0, -.473), (.045, -.471), (.088, -.461), (.123, -.440), (.144, -.408), (.140, -.385), (0, -.385)]), KN, g, None, 36, 60); ball(.020, BL, g, T(0, -.473, 0), 12)
    for k in (1, -1):
        slab([(-.33, .10), (.33, .10), (.355, .145), (.33, .20), (.13, .225), (-.13, .225), (-.33, .20), (-.355, .145)], .135, W, root, T(k*.318, 0, 0)@R('y', 90), .036, 3)
        for z in (-.12, .12): box(.016, .022, .11, HB, root, T(k*.386, .150, z), .004, 1)
        slab([(-.13, .19), (.13, .19), (.075, .33), (.045, .395), (-.045, .395), (-.075, .33)], .07, W, root, T(k*.226, 0, 0)@R('y', 90), .02, 2); cyl(.042, .042, .03, W2, root, T(k*.27+.015, .345, 0)@R('z', 90), 20, .008)
        for z, r_ in ((-.30, .098), (.30, .112)): cyl(r_, r_, .25, W2, root, T(k*.265+.125, r_, z)@R('z', 90), 28, .04); cyl(.052, .052, .014, HB, root, T(k*.392+.007, r_, z)@R('z', 90), 18, .005)
    box(.40, .07, .40, W2, root, T(0, .13, 0), .02); return root
def bed(w, seed):
    """one slab: dark stone on a paler step, under a cushion of snow with a ragged hem. Its front stands at z 0"""
    root = named('root'); ST = mat('stone', '#5d5d67', .85, 0, .2); SP = mat('step', '#9c9ba3', .85, 0, .2); SN = mat('snow', '#dfe2ee', .95, 0, .1); d = SLAB-.03
    box(w-.10, .26, d-.10, ST, root, T(0, .18, -d/2-.02), .012, 1); box(w-.02, .085, d-.02, SP, root, T(0, .0425, -d/2), .015, 2)
    cushion(w-.07, d-.05, .125, SN, root, T(0, .295, -d/2-.012), r=.15, over=.03, drip=(.028, .075), wave=.36, seed=seed, step=.04, lump=.007, soft=.105); return root
def lumpy(seed, square, amp, n=8, k=12):
    """a round lump, square = how much of a cube there is in it, amp = how uneven it is"""
    g = np.random.default_rng(seed); W = g.normal(size=(4, 3))*1.7; H = g.random(4)*6; v = []
    for i in range(n+1):
        for j in range(k): a, b = math.pi*i/n, 2*math.pi*j/k; p = np.array([math.sin(a)*math.cos(b), math.cos(a), math.sin(a)*math.sin(b)]); q = p/(abs(p)**4).sum()**.25; v.append(tuple((p+(q-p)*square)*(1+amp*float(np.sin(W@p+H).sum())/2)*.5))
    return v, [(i*k+j, i*k+(j+1) % k, (i+1)*k+(j+1) % k, (i+1)*k+j) for i in range(n) for j in range(k)]
def clod(): root = named('root'); v, f = lumpy(3, .7, .16); mesh(v, f, mat('snow', '#dfe2ee', .95, 0, .1), root, None, 80); return root
def hewn(seed, w, h, d, cut=.24, amp=.07):
    """a block of stone with straight edges, broken at two corners"""
    q = rng(seed); v = [[sx*w/2*(1-.10*(sy > 0))+q.uniform(-amp, amp), sy*h/2+q.uniform(-amp, amp)*.7, sz*d/2*(1-.10*(sy > 0))+q.uniform(-amp, amp)] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    me = bpy.data.meshes.new('hewn'); b = bmesh.new(); [b.verts.new(V(p)) for p in v]; bmesh.ops.convex_hull(b, input=b.verts)
    for p, n in (((w*.5-cut*w, h*.5, d*.5), (.8, .35, .5)), ((-w*.5, -h*.1, -d*.5+cut*d), (-.7, .5, -.6))): r = bmesh.ops.bisect_plane(b, geom=b.verts[:]+b.edges[:]+b.faces[:], plane_co=V(p), plane_no=V(n), clear_outer=True); bmesh.ops.convex_hull(b, input=b.verts)
    bmesh.ops.dissolve_limit(b, angle_limit=.02, verts=b.verts, edges=b.edges); bmesh.ops.triangulate(b, faces=b.faces); bmesh.ops.recalc_face_normals(b, faces=b.faces); P = [C.inverted()@p.co for p in b.verts]; b.verts.index_update(); F = [[k.index for k in f.verts] for f in b.faces]; b.free(); return [tuple(p) for p in P], F
def chunk(): root = named('root'); v, f = hewn(8, 1.05, .40, .72); mesh(v, f, mat('stone', '#94939c', .85, 0, .2), root, None, 20); return root
def brick(): root = named('root'); v, f = hewn(5, .78, .62, .60, .30); mesh(v, f, mat('stone', '#94939c', .85, 0, .2), root, None, 20); return root
MODELS = dict(iron=iron, bed99=lambda: bed(GATE[0][1]-GATE[0][0], 3), bed999=lambda: bed(GATE[1][1]-GATE[1][0], 11), clod=clod, chunk=chunk, brick=brick)
