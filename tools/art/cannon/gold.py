"""The thirteenth map, the golden bars: the bolt a bar turns on, the two mouths where the ledges begin. And the bar itself, of which the game only takes the shape: its colours are painted there (site/shooter.html, goldRoad).
Lengths are the game's; export.py finds the models through props.MODELS."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from fork import named
import skull
def screw():
    """a countersunk screw that hangs down from y 0 (the top of its head): 0.375 wide at the head, 0.245 at the thread"""
    root = named('root'); ST = mat('steel', '#7c8494', .34, .35, .5, coat=.25); TH = mat('thread', '#8b8f99', .42, .3, .5); DK = mat('slot', '#2c313c', .7, 0, .3); LI = mat('lip', '#e6edf5', .5, 0, .3)
    h = lathe([(0, 0), (.350, 0), (.368, -.006), (.375, -.022), (.374, -.055), (.350, -.090), (.300, -.140), (.258, -.190), (.245, -.215), (0, -.215)], ST, root, None, 56, 34, 'head')
    k = box(.86, .12, .070, DK, root, T(0, 0, 0), 0); m = h.modifiers.new('slot', 'BOOLEAN'); m.operation = 'DIFFERENCE'; m.object = k; m.solver = 'EXACT'; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(h.evaluated_get(dg)); h.modifiers.clear(); h.data = me; bpy.data.objects.remove(k); shade(h, 30)
    box(.72, .012, .068, DK, root, T(0, -.064, 0), 0)                                  # the bottom of the slot
    for z in (-.047, .047): box(.735, .006, .024, LI, root, T(0, .001, z), 0)          # its worn, shining edges
    p = [(0, -.21)]; y = -.21
    while y > -2.42: p += [(.216, y), (.232, y-.018), (.245, y-.038), (.245, y-.058), (.228, y-.078)]; y -= .092
    p += [(.21, y), (0, y)]; lathe(p, TH, root, None, 40, 38, 'thread'); return root
def mouth(x0, x1, top, cap, j0, j1):
    """where a ledge begins: a slab on two narrow walls, and night between them. x0, x1 = the slab, j0, j1 = how thick the walls are; the front stands at z 0"""
    root = named('root'); ST = mat('stone', '#a08d82', .9, 0, .15); NI = mat('night', '#2a211b', 1., 0, 0.); w = x1-x0; c = (x0+x1)/2; d = 1.5
    box(w+.05, cap, d+.06, ST, root, T(c, top-cap/2, -d/2+.05), .045, 3)
    for a, b in ((x0+.012, x0+j0), (x1-j1, x1-.012)): box(b-a, top-cap, d, ST, root, T((a+b)/2, (top-cap)/2, -d/2), .022, 2)
    n = 7
    for i in range(n):                                                               # the darkness gets deeper step by step
        z = -.10-.20*i; mesh([(x0+j0-.02, 0, z), (x1-j1+.02, 0, z), (x1-j1+.02, 0, z-.21), (x0+j0-.02, 0, z-.21)], [(0, 1, 2, 3)], NI, root)
    mesh([(x0+j0-.02, 0, -d+.06), (x1-j1+.02, 0, -d+.06), (x1-j1+.02, top-cap, -d+.06), (x0+j0-.02, top-cap, -d+.06)], [(0, 1, 2, 3)], NI, root); return root
def hewn(P, m, par=None, bev=.03, seg=3, name='hewn'):
    """a block cut out by flat cuts: P = [(direction, how far from the middle), ...]; every edge is a little rounded"""
    import bmesh
    N = [(Vector(n).normalized(), d) for n, d in P]; pts = []; k = len(N)
    for a in range(k):
        for b in range(a+1, k):
            for c in range(b+1, k):
                M = Matrix((N[a][0], N[b][0], N[c][0]))
                if abs(M.determinant()) < 1e-5: continue
                p = M.inverted()@Vector((N[a][1], N[b][1], N[c][1]))
                if all(n.dot(p) <= d+1e-4 for n, d in N): pts.append((p.x, -p.z, p.y))
    bm = bmesh.new(); [bm.verts.new(p) for p in pts]; bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.004); r = bmesh.ops.convex_hull(bm, input=bm.verts); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=.02, verts=bm.verts, edges=bm.edges); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if par: o.parent = par
    b = o.modifiers.new('round', 'BEVEL'); b.width = bev; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = .06; b.harden_normals = False; shade(o, 180); w = o.modifiers.new('even', 'WEIGHTED_NORMAL'); w.keep_sharp = False; w.weight = 90; return o
def ingot():
    """a golden bar as it lies across the road: 4 long, 1.6 high, 1.57 deep, its foot at y 0. Its top falls off gently towards the edges, and a big slanting cut runs down each front corner"""
    root = named('root'); GO = mat('gold', '#f2d589', .5, 0, .4); a, h, b = 2., 1.6, .785
    P = [((0, 1, 0), h), ((0, -1, 0), 0.), ((1, 0, 0), a), ((-1, 0, 0), a), ((0, 0, 1), b), ((0, 0, -1), b)]
    def cut(n, at): n = Vector(n).normalized(); P.append((n, n.dot(Vector(at))))
    def through(p, q, r, out): p, q, r = Vector(p), Vector(q), Vector(r); n = (q-p).cross(r-p); n = n if n.dot(Vector(out)) > 0 else -n; cut(n, p)
    # the top: gentle slopes along all four edges, none quite even
    cut((.012, 1., .40), (-.7, h, b-.42)); cut((-.020, 1., .62), (.6, h-.045, b-.21)); cut((-.015, 1., -.34), (.5, h, -b+.24)); cut((.02, 1., -.8), (-.9, h-.05, -b+.10))
    for s, e in ((1, .03), (-1, -.02)):
        cut((s*.33, 1., e), (s*(a-.42), h, 0)); cut((s*.75, 1., -e), (s*(a-.14), h-.08, 0))
        # the upright edges, then the big slanting cuts that begin above them
        cut((s, 0, 1.), (s*(a-.15), .7, b)); cut((s, -.02, -1.), (s*(a-.13), .7, -b))
        through((s*(a-(.62 if s < 0 else .40)), h-.17, b), (s*(a-.15), h-(.66 if s < 0 else .52), b), (s*a, h-.22, b-.40), (s, .4, 1)); through((s*(a-.34), h-.15, -b), (s*(a-.12), h-.42, -b), (s*a, h-.2, -b+.3), (s, .4, -1))
    for n, p in (((0, -1., 1.), (0, .05, b)), ((0, -1, -1), (0, .05, -b)), ((1, -1, 0), (a, .05, 0)), ((-1, -1, 0), (-a, .05, 0))): cut(n, p)
    hewn(P, GO, root, .060, 4); return root
def catmull(P, k):
    """k points between every two of P, on a smooth curve through all of them"""
    P = [np.array(q, float) for q in [P[0], *P, P[-1]]]; return [.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3) for a, b, c, d in zip(P, P[1:], P[2:], P[3:]) for t in np.arange(k)/k]+[P[-1]]
def demon():
    """the third gorilla of this road: the yellow one's bones and round pieces (bones.py, go_*), but black as cooled lava, with horns, a ridge of spikes, spiked irons on his wrists and fists that glow.
    The game lets lava run in the cracks of "hide" and "fist"; "glow" is painted without light (rough 2)"""
    soft = skull.soft; B = skull.B; root = named('root'); H = mat('hide', '#231d2e', .46, 0, .4, coat=.35); F = mat('fist', '#3a1c22', .5, 0, .4, coat=.3); I = mat('iron', '#3d3850', .32, .55, .5, coat=.3); P = mat('cloth', '#7a0b1c', .5, 0, .4, coat=.2); N = mat('horn', '#4a3f4d', .34, 0, .5, coat=.5); G = mat('glow', '#ff7a1e', 1., 0, .4); Y = mat('eye', '#ffe65a', 1., 0, .4); K = mat('dark', '#0c070c', .5); W = mat('fang', '#fff1da', .3, 0, .5, coat=.4)
    def thorn(par, at, d, r, h, M=None):
        """a thick bent spike whose upper part glows"""
        q = (M or Matrix())@T(*at)@Vector((0, 1, 0)).rotation_difference(Vector(d).normalized()).to_matrix().to_4x4()
        lathe([(0, -.05), (r*1.12, -.05), (r*1.0, h*.10), (r*.86, h*.30), (r*.62, h*.55)], N, par, q, 9, 40, 'thorn'); lathe([(r*.62, h*.55), (r*.40, h*.76), (r*.14, h*.96), (0, h)], G, par, q, 9, 40, 'tip')
    hip = B('hip', root, 0, .66, -.40); soft('go_pants', P, hip, T(0, -.66, .40), .34); torus(.300, .034, I, hip, T(0, .12, .02)@S(1.02, 1, .92), 26, 8)
    ch = B('chest', hip, 0, .30, .10); D = T(0, -.96, .30); soft('go_body', H, ch, D, .30)
    for at, d, r, h in (((0, 1.76, -.10), (0, 1, .10), .092, .46), ((0, 1.72, -.32), (0, .85, -.45), .100, .50), ((0, 1.48, -.48), (0, .45, -.9), .088, .40)): thorn(ch, at, d, r, h, D)
    for k in (1, -1):
        for at, d, r, h in (((.27, 1.70, -.16), (.34, 1, -.10), .085, .42), ((.56, 1.60, -.06), (.80, .85, .05), .095, .46), ((.34, 1.55, -.38), (.45, .7, -.7), .078, .34)): thorn(ch, (k*at[0], *at[1:]), (k*d[0], *d[1:]), r, h, D)
    hd = B('head', ch, 0, .24, .50, S(1.10)); soft('go_head', H, hd, None, .36)
    # two horns that sweep out, up and forward, ringed at the root, white hot at the end
    for k in (1, -1):
        q = catmull([(.13, .15, .13), (.27, .22, .09), (.41, .34, .09), (.475, .52, .16), (.44, .70, .27), (.36, .82, .36)], 5); n = len(q); r = [.088*(1-i/(n-1))**.75+.006+(.010 if i % 3 == 1 and i < n*.55 else 0) for i in range(n)]; c = int(n*.62)
        tube([(k*x, y, z) for x, y, z in q[:c+1]], r[:c+1], N, hd, None, 11); tube([(k*x, y, z) for x, y, z in q[c:]], r[c:], G, hd, None, 11)
        ball(1, K, hd, T(k*.086, .036, .335)@R('y', k*16)@R('z', k*20)@S(.066, .046, .024), 14); ball(1, Y, hd, T(k*.084, .032, .352)@R('y', k*16)@R('z', k*20)@S(.048, .026, .014), 14)
        limb((k*.018, .060, .392), (k*.165, .135, .318), .030, .020, I, hd, None, 8); spike(.020, .085, W, hd, T(k*.082, -.150, .385)@R('x', 8)@R('z', -k*8), 8)
    ball(1, G, hd, T(0, -.122, .372)@S(.112, .030, .040), 16)
    for x in (-.034, .034): spike(.013, .046, W, hd, T(x, -.140, .412), 7)
    # an iron plate on his forehead with one spike
    ball(1, I, hd, T(0, .185, .20)@S(.125, .070, .155), 18); thorn(hd, (0, .22, .27), (0, .75, .62), .050, .24)
    for n, k in (('l', 1), ('r', -1)):
        a = B('arm'+n, ch, k*.60, .40, .22, R('z', k*36)); soft('go_arm', H, a, S(k, 1, 1), .30); thorn(a, (k*.24, .02, -.02), (k*1, .35, 0), .075, .34); thorn(a, (k*.24, -.24, -.02), (k*1, .15, -.1), .060, .26)
        f = B('fore'+n, a, k*.02, -.60, 0, R('z', -k*36)); soft('go_fore', H, f, S(k, 1, 1), .34); q = T(-k*.02, -.24, .015)@R('z', -k*4); soft('go_band', I, f, q, .26)
        for i in range(7): t = i/7*2*math.pi+.3; thorn(f, (.236*math.sin(t), 0, .236*math.cos(t)), (math.sin(t), .10, math.cos(t)), .046, .17, q)
        for y in (.128, -.128): torus(.240, .015, G, f, q@T(0, y, 0), 24, 5)
        h = B('hand'+n, f, -k*.045, -.44, .03); soft('go_fist', F, h, S(k, 1, 1), .38)
        l = B('leg'+n, hip, k*.185, -.32, .01); soft('go_leg', H, l, None, .42)
    return root
MODELS = dict(screw=screw, ingot=ingot, mouthl=lambda: mouth(-3.72, -2.05, 1.58, .20, .14, .16), mouthr=lambda: mouth(2.06, 3.98, 2.27, .19, .20, .19), demon=demon)
