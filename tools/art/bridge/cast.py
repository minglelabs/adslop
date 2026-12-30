"""What the scripts of this folder share inside Blender: the bodies of flesh.py posed by their bones, materials, light and camera. film.py renders the pictures. Axes as in kit.py: x right, y up, z towards the player; a figure looks along +z until it is turned."""
import sys, os; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(os.path.dirname(H), 'cannon')]
from kit import *
import bmesh
N3 = np.array
def nrm(v): v = N3(v, float); return v/np.linalg.norm(v)
def rx(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return N3([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return N3([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rz(a): a = math.radians(a); c, s = math.cos(a), math.sin(a); return N3([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def eul(x=0, y=0, z=0): return ry(y)@rx(x)@rz(z)
def aim(a, b):
    """the shortest turn that takes direction a to direction b"""
    a, b = nrm(a), nrm(b); v = np.cross(a, b); c = a@b; K = N3([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c) if c > -.999 else rx(180)
def two(a, c, l0, l1, pole):
    """where the elbow goes when a limb of two bones reaches from a to c"""
    d = N3(c)-a; L = np.linalg.norm(d); L2 = min(L, (l0+l1)*.999); d = d/max(L, 1e-6); x = (l0*l0-l1*l1+L2*L2)/(2*L2); h = math.sqrt(max(l0*l0-x*x, 0)); p = N3(pole, float); p = p-d*(p@d); return a+d*x+nrm(p)*h, a+d*L2
class Body:
    """a body with bones. After pose() the matrix of every bone is in s.M (rest place -> posed place)"""
    def __init__(s, path, scale=1.):
        z = np.load(path, allow_pickle=False); s.z = {k: z[k] for k in z.files}; s.names = [str(n) for n in z['bones']]; s.J = z['joints'].astype(float); s.par = z['parents']; s.v = z['v'].astype(float); s.w = z['w']; s.scale = scale; s.i = {n: k for k, n in enumerate(s.names)}; s.kits = []
        me = bpy.data.meshes.new('body'); f = z['f'].astype(np.int32); me.vertices.add(len(s.v)); me.loops.add(f.size); me.polygons.add(len(f)); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3)); me.vertices.foreach_set('co', (s.v[:, [0, 2, 1]]*(1, -1, 1)).ravel()); me.update(); me.validate()
        me.polygons.foreach_set('use_smooth', [True]*len(f)); c = z['col']; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); r = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); r.data.foreach_set('vector', s.v.astype(np.float32).ravel())
        m = z['mat'][f]; me.polygons.foreach_set('material_index', np.where(m[:, 1] == m[:, 2], m[:, 1], m[:, 0]).astype(np.int32)); s.me = me; s.o = bpy.data.objects.new('body', me); bpy.context.scene.collection.objects.link(s.o); s.root = bone(); s.o.parent = s.root; s.layers = [str(n) for n in z['layers']]; s.fur = None
    def dress(s, **mats):
        for n in s.layers: s.me.materials.append(mats.get(n) or mats['cloth'])
    def joint(s, n): return s.J[s.i[n]]
    def pose(s, root=(0, 0, 0), turn=0, pelvis=(0, 0, 0), spine=(0, 0, 0), chest=(0, 0, 0), neck=(0, 0, 0), head=(0, 0, 0), arms=None, legs=None, extra=None):
        """root: how the hips are moved. pelvis..head: turns (forward, round, sideways) in degrees. arms, legs: for L and R a tuple
        ('to', hand, pole) reaches with the wrist or the ankle for a place in the figure's own space, ('dir', upper, lower) points the two bones; then the turn of the hand or foot"""
        A = [None]*len(s.names); G = {}
        def put(n, Rg, at=None):
            i = s.i[n]; j = s.J[i]; p = s.par[i]; o = (A[p][0]@j+A[p][1]) if at is None else N3(at, float); A[i] = (Rg, o-Rg@j); G[n] = Rg; return o
        t = ry(turn); put('pelvis', t@eul(*pelvis), t@N3(root, float)+s.joint('pelvis')); put('spine', G['pelvis']@eul(*spine)); put('chest', G['spine']@eul(*chest)); put('neck', G['chest']@eul(*neck)); put('head', G['neck']@eul(*head))
        for kind, q, (u, l, e) in (('arm', arms, ('up', 'lo', 'hand')), ('leg', legs, ('thigh', 'shin', 'foot'))):
            for n in 'LR':
                if u+n not in s.i: continue
                a, b, c = s.joint(u+n), s.joint(l+n), s.joint(e+n); base = G['chest' if kind == 'arm' else 'pelvis']; d0 = nrm(b-a); d1 = nrm(c-b); r = (q or {}).get(n) or ('dir', None, None); P = A[s.par[s.i[u+n]]]; o = P[0]@a+P[1]
                if r[0] == 'to': k, w = two(o, t@N3(r[1], float), np.linalg.norm(b-a), np.linalg.norm(c-b), t@N3(r[2], float)); du, dl = k-o, w-k
                else: du = base@nrm(r[1]) if r[1] is not None else base@d0; dl = base@nrm(r[2]) if r[2] is not None else base@d1
                Ru = aim(base@d0, du)@base; put(u+n, Ru); Rl = aim(Ru@d1, dl)@Ru; put(l+n, Rl); h = r[3] if len(r) > 3 else None
                put(e+n, (Rl if kind == 'arm' else t@ry(0))@eul(*(h or (0, 0, 0))) if kind == 'arm' or h is None or len(h) < 4 else Rl@eul(*h[:3]))
        for n, (p, turnby) in (extra or {}).items(): put(n, G[p]@eul(*turnby))
        s.A = A; R_ = np.stack([a[0] for a in A]); T_ = np.stack([a[1] for a in A]); s.R, s.T = R_, T_
        s.P = np.einsum('vb,bij,vj->vi', s.w, R_, s.v)+s.w@T_; s.me.vertices.foreach_set('co', (s.P[:, [0, 2, 1]]*(1, -1, 1)).astype(np.float32).ravel()); s.me.update()
        for b, o, M in s.kits: i = s.i[b]; m = np.eye(4); m[:3, :3] = R_[i]; m[:3, 3] = T_[i]; place(o, Matrix(m.tolist())@M)
        if s.fur: s.fur.pose(s)
        return s
    def at(s, n, off=(0, 0, 0)): i = s.i[n]; return s.R[i]@(s.J[i]+N3(off, float))+s.T[i]
    def carry(s, b, o, M=None): o.parent = s.root; s.kits.append((b, o, M or Matrix.Identity(4))); return o
def rested(m, scale=30., detail=4., bump=.3, dist=.004, mixin=None, amt=.0, squash=(1, 1, 1)):
    """a grain that stays on the skin when the body moves"""
    a = node(m, 'ShaderNodeAttribute', attribute_name='rest'); g = node(m, 'ShaderNodeMapping'); g.inputs['Scale'].default_value = squash; link(m, a.outputs['Vector'], g.inputs[0]); n = node(m, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; link(m, g.outputs[0], n.inputs['Vector']); b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = dist; link(m, n.outputs[0], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal']); return n
def painted(name, rough=.6, spec=.3, sss=0., sheen=0., gain=1., **k):
    m = mat(name, '#808080', rough, 0, spec, sheen=sheen, sss=sss); a = node(m, 'ShaderNodeAttribute', attribute_name='col'); out = a.outputs['Color']
    if gain != 1: h = node(m, 'ShaderNodeVectorMath', operation='SCALE'); link(m, out, h.inputs[0]); h.inputs['Scale'].default_value = gain; out = h.outputs[0]
    link(m, out, bsdf(m).inputs['Base Color'])
    if k: rested(m, **k)
    return m
def lights(warm='#fff3e2', key=3.9, sky=.44, d=(-.78, -.86, -.34), back=1.2):
    world('#cfdcff', sky, .5); sun(d, key, 7, warm); sun((.5, -.45, .8), back, 25, '#bcd0ff'); g = mesh([(-9, 0, -9), (9, 0, -9), (9, 0, 9), (-9, 0, 9)], [(0, 3, 2, 1)], mat('deck', '#a59d97', .9)); g.visible_camera = False; return g
def shot(path, tilt, w, h, px, at, yaw=0): ortho(tilt, w, h, px, at, 60, yaw); render(path, transparent=True)
