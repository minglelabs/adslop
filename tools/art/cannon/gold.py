"""The thirteenth map, the golden bars: the bolt a bar turns on, the two mouths where the ledges begin. And the bar itself, of which the game only takes the shape: its colours are painted there (site/shooter.html, goldRoad).
Lengths are the game's; export.py finds the models through props.MODELS."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from fork import named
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
MODELS = dict(screw=screw, ingot=ingot, mouthl=lambda: mouth(-3.72, -2.05, 1.58, .20, .14, .16), mouthr=lambda: mouth(2.06, 3.98, 2.27, .19, .20, .19))
