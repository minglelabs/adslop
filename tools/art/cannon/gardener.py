"""The gardener of the twelfth map's opening: a small stout knight in a blue mantle with a big pair of shears. His soft parts come from garden_soft.py, his cloth is laid anew over every pose.
His own axes: x to his left, y up, z forward; he is 100 tall and stands on y 0. garden_film.py lets him act."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
RX = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
RY = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
RZ = lambda a: np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def euler(p=0, y=0, r=0): p, y, r = map(math.radians, (p, y, r)); return RY(y)@RX(p)@RZ(r)              # bow forward, turn to his left, tip to his right
def nrm(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-9)
def ease(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
def soft(t, x, y):
    """a smooth curve through the points (x, y)"""
    x, y = np.asarray(x, float), np.asarray(y, float); t = np.clip(t, x[0], x[-1]); i = np.clip(np.searchsorted(x, t, side='right')-1, 0, len(x)-2); m = np.gradient(y, x); h = x[i+1]-x[i]; k = (t-x[i])/h
    return (2*k**3-3*k**2+1)*y[i]+(k**3-2*k**2+k)*h*m[i]+(-2*k**3+3*k**2)*y[i+1]+(k**3-k**2)*h*m[i+1]
def unlin(h): c = np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255 if isinstance(h, str) else np.asarray(h, float); return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def painted(name, rough=.6, spec=.3, sss=0., bump=0., scale=60.):
    """a material that takes its colour from the points of the mesh"""
    m = mat(name, '#808080', rough, 0, spec, sss=sss); a = node(m, 'ShaderNodeVertexColor', layer_name='col'); link(m, a.outputs[0], bsdf(m).inputs['Base Color'])
    if sss: link(m, a.outputs[0], bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value = .09
    if bump: grainy(m, scale, bump)
    return m
def grainy(m, scale, k, detail=4):
    x = node(m, 'ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = detail; g = node(m, 'ShaderNodeTexCoord'); link(m, g.outputs['Object'], x.inputs['Vector']); b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = k; b.inputs['Distance'].default_value = .004; link(m, x.outputs['Fac'], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal']); return m
BLUE = dict(dome='#6b7eb0', band='#a9b4c8', mail='#b9bdc8', under='#343943', cape='#4a84dc', coat='#2c2d34', seam='#3e3f46')
RED = dict(dome='#b3262a', band='#c23a37', mail='#8d1f22', under='#5a1214', cape='#a51f24', coat='#7d191d', seam='#8d1f22')
class Man:
    def __init__(self, npz, dress=BLUE):
        self.Z = np.load(npz); self.live = []; self.cache = {}; d = dress; self.m = dict(skin=painted('skin', .42, .35, sss=.12), leather=painted('leather', .55, .35, bump=.25, scale=45), eye=mat('eye', '#f6f7fa', .12, 0, .6), iris=mat('iris', '#4a94c6', .15, 0, .6), rim=mat('iris rim', '#1f4566', .2, 0, .5), pupil=mat('pupil', '#0c0d12', .1, 0, .6), spark=mat('spark', '#ffffff', .2, emit='#ffffff'), lid=mat('lid', '#efb4a0', .45, 0, .3, sss=.1), lash=mat('lash', '#3b1f17', .6, 0, .2), brow=mat('brow', '#7a4527', .7, 0, .2),
            dome=mat('dome', d['dome'], .34, .30, .5, coat=.35), band=mat('band', d['band'], .30, .45, .5, coat=.3), mail=mat('mail', d['mail'], .36, .60, .5, coat=.15), small=mat('small', d['mail'], .52, .55, .4), under=mat('under', d['under'], .8, 0, .1), cape=mat('cape', d['cape'], .72, 0, .2, sheen=.25), coat=mat('coat', d['coat'], .85, 0, .15, sheen=.15), seam=mat('seam', d['seam'], .8, 0, .15), belt=mat('belt', '#70503f', .5, 0, .35), hood=mat('hood', '#54231d', .6, 0, .25), silver=mat('silver', '#c3c7cf', .28, .55, .5, coat=.3), teeth=mat('teeth', '#f4efe6', .3, 0, .4), tongue=mat('tongue', '#c4574f', .4, 0, .3),
            blade=mat('blade', '#a9aaae', .26, .75, .5), edge=mat('edge', '#d4d6da', .2, .7, .5), wood=mat('wood', '#94623f', .5, 0, .35, coat=.1)); grainy(self.m['cape'], 90, .10); grainy(self.m['coat'], 110, .18); grainy(self.m['wood'], 26, .3)
    # ---- building
    def world(self, v): return v@self.root[0].T+self.root[1]
    def clear(self):
        for o in self.live:
            me = o.data; bpy.data.objects.remove(o)
            if me is not None and me.users == 0 and me not in self.cache.values(): bpy.data.meshes.remove(me)
        self.live = []
    def add(self, me, A=None, t=None):
        """a stiff piece: its own axes turned by A and moved to t, both in the man's axes"""
        o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); self.live.append(o)
        if A is not None: W = self.root[0]@A; q = self.world(np.asarray(t, float)[None])[0]; C_ = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float); M = np.eye(4); M[:3, :3] = C_@W; M[:3, 3] = C_@q; o.matrix_world = Matrix(M.tolist())
        return o
    def rigid(self, name, m, mir=False):
        k = name+('_m' if mir else '')
        if k not in self.cache:
            v = self.Z[name+'_v'].astype(float).copy(); f = self.Z[name+'_f']
            if mir: v[:, 2] *= -1; f = f[:, ::-1]
            me = bpy.data.meshes.new(k); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); me.materials.append(self.m[m]); a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(v), 4), np.float32); q[:, :3] = unlin(self.Z[name+'_c']); a.data.foreach_set('color', q.ravel()); me.polygons.foreach_set('use_smooth', [True]*len(f)); self.cache[k] = me
        return self.cache[k]
    def surf(self, name, V_, m, closed=True, sub=0, caps=False, flip=False, sharp=None):
        """V_: rows x columns x 3 in his axes. closed joins the last column to the first, caps closes the two ends"""
        n, k = V_.shape[:2]; j = np.arange(k if closed else k-1); a = (np.arange(n-1)[:, None]*k+j).ravel(); b = (np.arange(n-1)[:, None]*k+(j+1) % k).ravel(); F = np.stack([a, b, b+k, a+k], 1); F = F[:, ::-1] if flip else F; F = F.tolist()
        if caps: F += [list(range(k))[::-1 if not flip else 1], [(n-1)*k+i for i in range(k)][::1 if not flip else -1]]
        q = self.world(V_.reshape(-1, 3)); me = bpy.data.meshes.new(name); me.from_pydata(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1).tolist(), [], F); me.update(); me.materials.append(self.m[m]); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); o = self.add(me)
        if sharp:
            bm = bmesh.new(); bm.from_mesh(me)
            for e in bm.edges:
                if len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(sharp): e.smooth = False
            bm.to_mesh(me); bm.free()
        if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
        return o
    def many(self, name, base, faces, A, t, m):
        """one small shape many times over: A = its axes (n x 3 x 3), t = its places"""
        n, k = len(A), len(base); v = np.einsum('nij,kj->nki', A, base)+t[:, None]; q = self.world(v.reshape(-1, 3)); F = (np.asarray(faces)[None]+np.arange(n)[:, None, None]*k).reshape(-1, len(faces[0])); me = bpy.data.meshes.new(name); me.from_pydata(np.stack([q[:, 0], -q[:, 2], q[:, 1]], 1).tolist(), [], F.tolist()); me.update(); me.materials.append(self.m[m]); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); return self.add(me)
    def limb(self, name, pts, rad, m, seg=28, up=(0, 0, 1), caps=False, sub=0, flat=1.):
        p = np.asarray(pts, float); n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9; u = np.array(up, float); V_ = np.empty((n, seg, 3)); a = np.arange(seg)/seg*2*math.pi
        for i in range(n): x = nrm(np.cross(t[i], u)); y = np.cross(x, t[i]); u = y; r = rad(i/(n-1), a) if callable(rad) else rad[i]; V_[i] = p[i]+np.outer(np.cos(a)*r, x)+np.outer(np.sin(a)*r*flat, y)
        return self.surf(name, V_, m, True, sub, caps)
    def bend(self, a, e, w, n=24, k=.36):
        """from a over the joint e to w with the corner rounded"""
        a, e, w = (np.asarray(q, float) for q in (a, e, w)); p1, p2 = e+(a-e)*k, e+(w-e)*k; t = np.linspace(0, 1, n)[:, None]; o = np.concatenate([a+(p1-a)*t[:-1], (1-t)**2*p1+2*(1-t)*t*e+t*t*p2, (p2+(w-p2)*t)[1:]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]; q = np.linspace(0, d[-1], n*2); return np.stack([np.interp(q, d, o[:, i]) for i in range(3)], 1)
    @staticmethod
    def ik(a, w, l1, l2, pole):
        d = w-a; L = min(np.linalg.norm(d), (l1+l2)*.995); u = nrm(d); x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(l1*l1-x*x, 0)); q = np.asarray(pole, float); q = nrm(q-u*(q@u)); return a+u*x+q*h, a+u*L
    # ---- the head: helmet, face, eyes
    def helmet(self, H, hp):
        P_ = lambda v: v@H.T+hp; N = 72; a = np.arange(N)/N*2*math.pi; sx, cz = np.sin(a), np.cos(a); w = (a+math.pi) % (2*math.pi)-math.pi; peak = np.exp(-np.abs(w)/.42); low = -.6+4.9*(.5+.5*np.cos(w))**1.2+2.3*peak; up = low+4.7+.5*peak; R_ = lambda k, y: np.stack([sx*13.2*k, y, cz*13.8*k*(1+.045*peak)+.2], 1)
        self.surf('band', np.array([P_(R_(k, low+(up-low)*t)) for t, k in ((.10, .955), (0, .99), (.0, 1.03), (.10, 1.085), (.5, 1.085), (.88, 1.065), (1.0, 1.02), (1.02, .97))]), 'band')
        top = 18.2; rows = []
        for t in np.linspace(0, 1, 16): s = math.sin(t*math.pi/2); c = math.cos(t*math.pi/2)**.86; rows.append(P_(R_(max(c, .003), (up-.6)+(top-(up-.6))*s**1.04)))
        self.surf('dome', np.array(rows), 'dome')
        # the ridge from the peak in front over the crown to the back
        L = []; 
        for q in np.linspace(0, 1, 40):
            t = 1-abs(q*2-1); f = 1 if q < .5 else -1; s = math.sin(t*math.pi/2); c = math.cos(t*math.pi/2)**.86; i = 0 if f > 0 else N//2; y0 = up[i]-.9; L.append(np.array([0, y0+(top-y0)*s**1.04, f*13.8*c*(1.045 if f > 0 else 1)+.2]))
        L = np.array(L); T_ = np.gradient(L, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]; O = np.stack([np.zeros(40), -T_[:, 2], T_[:, 1]], 1); O = np.where((O[:, 1:2]*(L[:, 1:2]-2)+O[:, 2:]*L[:, 2:]) < 0, -O, O); sec = [(-1.45, -.8), (-1.3, .25), (-.85, .70), (0, .88), (.85, .70), (1.3, .25), (1.45, -.8)]; k = np.interp(np.linspace(0, 1, 40), [0, .5, 1], [1.15, .85, 1.0]); self.surf('ridge', np.array([[P_(L[i]+np.array([x*k[i], 0, 0])+O[i]*y) for x, y in sec] for i in range(40)]), 'band', False)
        self.surf('inside', np.array([P_(R_(.96, low+.8)), P_(R_(.90, low+3)), P_(R_(.5, low+6))]), 'under', flip=True)
    def cap(self, H, hp, c0, r, ax, part, m, sc=(1, 1, 1), n=28, rows=12):
        ax = nrm(ax); u = nrm(np.cross(ax, (.3, 1, .2))); v = np.cross(ax, u); return self.surf('cap', np.array([[hp+H@(np.array(c0)+r*(ax*math.cos(t)+math.sin(t)*(u*math.cos(a)+v*math.sin(a)))*np.array(sc)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)] for t in np.linspace(.002, math.pi*part, rows)]), m)
    def eyes(self, H, hp, wide, look, brows, low=.13, sly=0., size=1., c=(4.15, 1.75, 7.0), iris=1.):
        """wide: how far the upper lid is open, 0 shut .. 1 staring; low: the lower lid; look: to his left and up, degrees; brows: height, slope (inner ends up), curve"""
        for sd in (1, -1) if wide is not None else ():
            r = 3.15*size; c0 = np.array((sd*c[0], c[1], c[2]+(3.15-r)*.92)); g = iris/size**.6; self.cap(H, hp, c0, r, (0, 0, 1), .62, 'eye'); d = np.array((math.tan(math.radians(look[0])), math.tan(math.radians(look[1])), 1.)); self.cap(H, hp, c0, r+.05, d, .155*g, 'rim', n=24, rows=5); self.cap(H, hp, c0, r+.09, d, .135*g, 'iris', n=24, rows=5); self.cap(H, hp, c0, r+.13, d, .068*g, 'pupil', n=20, rows=4);
            # the lids are bowls round the eyeball whose edge comes down: 0 shut
            lo, hi = -24., 58.; e = math.radians(lo+(hi-lo)*wide); sy = min(.17, math.tan(e)-d[1]-.10)
            if sy > -.02: self.cap(H, hp, c0+nrm(nrm(d)+np.array((.16, sy, 0)))*(r+.05), .42*size, (0, 0, 1), .6, 'spark', n=8, rows=4)
            ax = nrm((sd*(.10+sly), math.sin(e+math.pi/2), math.cos(e+math.pi/2))); self.cap(H, hp, c0, r+.32, ax, .5, 'lid', rows=14)
            u = nrm(np.cross(ax, (1, 0, 0))); v = np.cross(ax, u); L = [c0+(r+.42)*(u*math.cos(a)+v*math.sin(a)) for a in np.linspace(0, 2*math.pi, 60, endpoint=False)]; L = [p for p in L if p[2] > c0[2]+.6*size]; L.sort(key=lambda p: p[0]); L = np.array(L)@H.T+hp; n = len(L); self.limb('lash', L, lambda t, a: .34*math.sin(math.pi*np.clip(t, .06, .94))**.5+.02, 'lash', 8, caps=True)
            q = math.radians(-90+70*low+18); self.cap(H, hp, c0, r+.26, (0, math.sin(q-math.pi/2+.0), math.cos(q-math.pi/2)), .5, 'lid', rows=14) if low > 0 else None
        for sd in (1, -1) if brows else ():
            y, s, c = brows; B = [np.array((sd*(1.5+6.6*t), 7.0+y+s*(.5-t)*2.4+c*math.sin(math.pi*t), 10.6-3.1*t**1.9)) for t in np.linspace(0, 1, 14)]; self.limb('brow', np.array(B)@H.T+hp, lambda t, a: (.35+.62*math.sin(math.pi*np.clip(.12+.86*t, 0, 1))**.7), 'brow', 10, caps=True, flat=.8)
    # ---- the mail over his neck: small round plates in rows, the upper ones go with the head, the lower ones with the chest
    PLATE = None
    def mail(self, H, hp, Rc, cp, collar=1., fine=False):
        if Man.PLATE is None:
            pr = [(0, .36), (1.56, .35), (1.80, .24), (1.88, .02), (1.88, -.2)]; k = 18; pr.insert(2, pr[1]); v = [(0, pr[0][1], 0)]+[(r*math.cos(b/k*2*math.pi), y, r*math.sin(b/k*2*math.pi)) for r, y in pr[1:] for b in range(k)]; f = [(0, 1+(b+1) % k, 1+b, 0) for b in range(k)]+[(1+i*k+b, 1+i*k+(b+1) % k, 1+(i+1)*k+(b+1) % k, 1+(i+1)*k+b) for i in range(1, 4) for b in range(k)]; Man.PLATE = np.array(v), [q if q[0] != q[3] else (q[0], q[1], q[2], q[2]) for q in f]
        ys = np.array([4.0, 1.3, -1.4, -4.1, -6.8, -9.4, -11.8, -14.2]); rx = np.array([11.5, 11.5, 11.6, 11.8, 12.2, 13.1, 14.6, 16.4]); rz = np.array([11.9, 11.8, 11.7, 11.7, 11.9, 12.4, 13.4, 14.8]); zc = np.array([-.8, -.6, -.4, 0, .3, .6, .8, .8]); hole = np.radians([41, 42, 43, 42, 38, 25, -20, -20]); step = 3.75
        if fine:                                                                         # smaller plates that close right under the chin
            q = np.arange(4.0, -14.3, -2.05); rx, rz, zc = (np.interp(-q, -ys, v) for v in (rx, rz, zc)); hole = np.radians(np.interp(-q, [-4, 1.4, 5, 6.8, 8.4, 9.4], [41, 43, 41, 34, 17, -20])); ys = q; step = 2.95
        go = ease((-ys-3.5)/10); rx = rx*(1-(1-collar)*ease((-ys-1)/9)); rz = rz*(1-(1-collar)*.6*ease((-ys-1)/9))
        def at(y, a):
            """a point of the mail (head's axes), y may lie between two rows"""
            f = lambda q: np.interp(-y, -ys, q); s = np.sin(a); c = np.cos(a); drop = np.interp(-y, [0, 8, 18], [0, .2, 1.])*(1.6*c-1.3*np.abs(s)); p = np.stack([f(rx)*s, y-drop, f(zc)+f(rz)*c], -1); g = f(go); return (p@H.T+hp)*(1-g[..., None])+(p@Rc.T+cp)*g[..., None]
        A, t = [], []; r = np.random.default_rng(5)
        for i, y in enumerate(ys):
            n = int(round(2*math.pi*(rx[i]+rz[i])/2/step)); size = np.interp(-ys[i], [-4, 6.8, 14.2], [.92, .96, 1.04])*step/3.75
            for j in range(n):
                a = (j+.5*(i % 2))/n*2*math.pi; w = (a+math.pi) % (2*math.pi)-math.pi
                if abs(w) < hole[i]: continue
                y_, a_ = np.array([y]), np.array([a]); p = at(y_, a_)[0]; dy = at(y_-.5, a_)[0]-at(y_+.5, a_)[0]; da = at(y_, a_+.05)[0]-at(y_, a_-.05)[0]; nn = nrm(np.cross(dy, da)); nn = nn if nn@(p-hp*(1-go[i])-cp*go[i]-(H@np.array([0, y, zc[i]]))) > 0 else -nn
                nn = nrm(nn+nrm(dy)*-.14+r.normal(size=3)*.10); x = nrm(np.cross(nn, dy)); A.append(np.stack([x, nn, np.cross(x, nn)], 1)*size); t.append(p+nn*.35)
        self.many('mail', *Man.PLATE, np.array(A), np.array(t), 'small' if fine else 'mail'); a = np.linspace(0, 2*math.pi, 64, endpoint=False); Y = np.linspace(4.5, -14.4, 22)
        V_ = []
        for y in Y: h = max(np.interp(-y, -ys, hole)+.05*(y > -10), 0); V_.append(at(np.full(64, y), h+(2*math.pi-2*h)*np.linspace(0, 1, 64)))
        V_ = np.array(V_); mid = V_[:, 16:48:31].mean(1, keepdims=True); self.surf('under mail', mid+(V_-mid)*.968, 'under', False)
        if fine:                                                                         # the leather edge of the hood round his face
            y = np.r_[np.linspace(3.2, -9.0, 26), np.linspace(-9.0, 3.2, 26)[1:]]; w = np.interp(-y, [-4, 1.4, 5, 6.8, 8.4, 9.05], np.radians([40, 42, 40, 32.5, 15, 0])); w[26:] *= -1; self.limb('edge', at(y, w), lambda t, a: .62, 'hood', 10, caps=True)
    # ---- the whole man in a pose
    def pose(self, at=(0, 0, 0), yaw=0, scale=.01, lean=0, pelvis=(0, 40, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), feet=None, knees=None, hands=None, elbows=None, face='smug', eyes=(.5, .13), look=(0, 0), brows=(0, 0, .5), skirt=(0, 0), tab=(0, 0), shears=None, lift=(0, 0), sly=0., shrug=0., squash=1., hem=1., sink=0., reach=1., collar=1., slim=1., leg=1., fine=False):
        """angles in degrees, places in his own axes. hands: his left then his right: (wrist, axes, kind) or ('shears', how far down the handle, where its back looks, which way the thumb). shears: (pivot, axes, opening)"""
        self.clear(); self.root = (RY(math.radians(yaw))@RX(math.radians(lean))*scale*np.array([[slim, squash, slim]]), np.array(at, float)); g = self; Pp = np.array(pelvis, float); Rp = euler(*hips); Rc = Rp@euler(*chest); up0, up1 = Rp[:, 1], Rc[:, 1]; H = 28.; Pc = Pp+(up0+up1)/2*H; m0, m1 = up0*H, up1*H
        def center(h): h = np.asarray(h, float)[..., None]; o = (2*h**3-3*h**2+1)*Pp+(h**3-2*h**2+h)*m0+(-2*h**3+3*h**2)*Pc+(h**3-h**2)*m1; return np.where(h < 0, Pp+m0*np.minimum(h, 0), np.where(h > 1, Pc+m1*np.maximum(h-1, 0), o))
        def axes(h): k = ease(np.asarray(h, float))[..., None, None]; A = Rp*(1-k)+Rc*k; x = A[..., :, 0]; x = x/np.linalg.norm(x, axis=-1, keepdims=True); z = A[..., :, 2]; z = z-x*(z*x).sum(-1, keepdims=True); return x, z/np.linalg.norm(z, axis=-1, keepdims=True)
        hs = [-.2, .1, .27, .45, .62, .8, .92, 1.0]; rx = [15.6, 14.4, 13.7, 13.9, 14.3, 14.0, 11.5, 8.5]; rz = [13.8, 12.6, 11.9, 12.0, 12.2, 11.4, 9.6, 8.0]
        def tor(h, a, e=0.):
            """a point on the trunk at height h (0 hips, 1 neck), a = the way from the front towards his left"""
            h = np.asarray(h, float); X, Z = axes(h); return center(h)+X*((soft(h, hs, rx)+e)*np.sin(a))[..., None]+Z*((soft(h, hs, rz)+e)*np.cos(a)+.6)[..., None]
        N = 64; ph = np.linspace(0, 2*math.pi, N, endpoint=False); one = lambda n: np.ones((n, 1)); h = np.linspace(.12, 1.0, 22); g.surf('trunk', tor(h[:, None]*np.ones(N), ph*one(22)), 'coat')
        # legs first: the skirt lies over them
        feet = feet or [((7.5, 0, 1), (0, 14, 0)), ((-7.5, 0, 1), (0, -14, 0))]; legs = []
        for i, sd in enumerate((1, -1)):
            f = np.asarray(feet[i][0], float); A = feet[i][1] if isinstance(feet[i][1], np.ndarray) else euler(*feet[i][1]); g.add(g.rigid('boot', 'leather'), A, f); an = f+A@np.array((0, 13.5, -1.4)); a = Pp+Rp@np.array((sd*7.0, -2, 0.)); kn, _ = g.ik(a, an, 14.5*leg, 14.5*leg, np.array(knees[i] if knees else (sd*.15, .1, 1.), float)); p = g.bend(a, kn, an, 20, .4); legs.append(p); g.limb('leg', p, lambda t, q: np.interp(t, [0, .5, 1], [7.4, 6.6, 6.2]), 'boots' if 'boots' in g.m else 'belt', 28)
        # the skirt hangs from the belt, wider and wider, and is pushed out by the legs
        n = 30; c = np.linspace(0, 1, n); down = nrm(-up0*.35+np.array((0, -.65, 0))); L = 32.*hem; sway = np.array((skirt[0], 0, skirt[1]), float); w = np.r_[ph]; ax = center(np.full(n, .27))+(down*L)*c[:, None]+sway*ease(c)[:, None]; X, Z = axes(np.zeros(1)); ex = soft(c, [0, .12, .5, 1], [13.7, 14.6, 17.8, 21.6]); ez = soft(c, [0, .12, .5, 1], [11.9, 12.8, 15.8, 19.4]); fold = ease((c-.3)/.7)[:, None]*(.55*np.sin(w*5+.7)+.35*np.sin(w*8+2))
        Xh = nrm(X[0]*np.array((1, .3, 1))); Zh = nrm(np.cross(Xh, (0, 1, 0))); S_ = ax[:, None]+Xh*((ex[:, None]+fold)*np.sin(w))[..., None]+Zh*((ez[:, None]+fold)*np.cos(w)+.6*(1-c[:, None]))[..., None]; o = S_-ax[:, None]; o[..., 1] = 0; o /= np.maximum(np.linalg.norm(o, axis=-1, keepdims=True), 1e-6); need = np.zeros((n, N))
        for p in legs:
            r = np.interp(np.arange(len(p))/(len(p)-1), [0, .5, 1], [7.4, 6.6, 6.2])+1.6
            for j in range(3, len(p), 2): v = S_-p[j]; b = (v*o).sum(-1); q = b*b-((v*v).sum(-1)-r[j]**2); need = np.maximum(need, np.where((q > 0) & (b > -14), -b+np.sqrt(np.maximum(q, 0)), 0))
        need = np.clip(need*ease((c-.1)/.25)[:, None], 0, 16)
        for _ in range(4): q = np.pad(need, ((1, 1), (0, 0)), mode='edge'); need = np.maximum(need*.94, (q[:-2]+q[2:]+np.roll(need, 1, 1)+np.roll(need, -1, 1)+2*need)/6)
        S_ = S_+o*need[..., None]; floor_ = np.minimum(S_[..., 1]-1.2, 0); S_[..., 1] -= floor_; hem = S_[-1]; inn = S_-o*1.0; g.surf('skirt', np.concatenate([S_, (hem*.5+inn[-1]*.5+np.array((0, -.5, 0)))[None], inn[::-1]]), 'coat'); q = hem+o[-1]*.12+(S_[-2]-hem)*1.35; g.surf('seam', np.array([q+(S_[-2]-hem)*.28*s+o[-1]*e for s, e in ((-1, -.1), (-.7, .28), (.7, .28), (1, -.1))]), 'seam')
        # belt and ring
        q = np.array([.165, .175, .205, .335, .365, .375]); e = np.array([-.2, .75, 1.1, 1.1, .75, -.2]); g.surf('belt', tor(q[:, None]*np.ones(N), ph*one(6), e[:, None]), 'belt', sub=1)
        X, Z = axes(np.array([.27])); X, Z = X[0], Z[0]
        # the strip of blue cloth down his front
        k = 34; t = np.linspace(0, 1, k); line = []; 
        for u in t:
            if u < .42: hh = .86-(u/.42)*.59; p = tor(np.array([hh]), np.array([0.]), np.interp(hh, [.12, .19, .35, .44], [.9, -.55, -.55, .9]))[0]; line.append((p, X, Z))
            else: v = (u-.42)/.58; i = v*(n-1.001)*.965; j = int(i); f = i-j; p = (S_[j, 0]*(1-f)+S_[j+1, 0]*f)+Zh*.9+(Xh*tab[0]+Zh*tab[1])*ease(v)**1.2; line.append((p, Xh, Zh))
        L_ = np.array([q[0] for q in line]); wd = np.interp(t, [0, .42, 1], [6.6, 6.0, 7.4]); sec = [(-1, -.5), (-1.02, 0), (-.96, .45), (0, .6), (.96, .45), (1.02, 0), (1, -.5)]; V_ = np.empty((k, 14, 3))
        for i in range(k):
            x, z = line[i][1], line[i][2]
            for j, s in enumerate(np.linspace(-1, 1, 9)): V_[i, j] = L_[i]+x*wd[i]*s+z*(.62*(1-abs(s)**6))-z*(wd[i]*s)**2/(2*16.)*np.interp(t[i], [0, .42, 1], [1, 1, .55])
            for j, s in enumerate(np.linspace(.98, -.98, 5)): V_[i, 9+j] = L_[i]+x*wd[i]*s-z*.55-z*(wd[i]*s)**2/(2*16.)*np.interp(t[i], [0, .42, 1], [1, 1, .55])
        g.surf('strip', V_, 'cape', True, 1, True)
        i = int(np.searchsorted(t, .42)); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L_[i:], axis=0), axis=1))]; low = np.array([np.interp(4.9, d, L_[i:, q]) for q in range(3)])+Zh*1.0; mid = tor(np.array([.27]), np.array([0.]), 1.1)[0]; top = tor(np.array([.44]), np.array([0.]), .9)[0]; X = axes(np.array([.27]))[0][0]; Y = nrm(top-low); Z = nrm(np.cross(X, Y)); p0 = (top+low)/2; p0 = p0+Z*max(.75-(p0-mid)@Z, 0); b = np.linspace(0, 2*math.pi, 48, endpoint=False); prof = [(2.55, -.6), (2.6, .55), (2.95, 1.05), (3.75, 1.25), (4.6, 1.05), (4.95, .5), (5.0, -.6)]; g.surf('ring', np.array([p0+np.outer(np.cos(b)*r_, X)+np.outer(np.sin(b)*r_, Y)+Z*z for r_, z in prof]), 'silver', flip=True); g.surf('plug', np.array([p0+np.outer(np.cos(b)*r_, X)+np.outer(np.sin(b)*r_, Y)+Z*z for r_, z in ((3.2, .35), (1.6, .55), (.02, .6))]), 'belt', flip=True)
        # the mantle over his shoulders
        X, Z = axes(np.array([.95])); X, Z = X[0], Z[0]; Y = up1; base = center(np.array([1.0]))[0]; m_ = 80; a = np.linspace(0, 2*math.pi, m_, endpoint=False); s, c_ = np.sin(a), np.cos(a); raise_ = np.where(s > 0, lift[0], lift[1])*np.abs(s)**1.5+shrug; y1 = -9.6*np.where(c_ > 0, c_**2, 0)-9.0*np.where(c_ < 0, c_**2, 0)-5.2*s**2+raise_; rows = []
        def ringed(rx_, rz_, y): return base+np.outer(s*rx_, X)+np.outer(c_*rz_+.8, Z)+np.outer(y, Y)
        for u in np.linspace(0, 1, 14): q = math.sin(u*math.pi/2); w_ = math.cos(u*math.pi/2); rows.append(ringed(9.+(23.0-9.)*q, 8.6+(17.0-8.6)*q, y1*(1-w_)-1.2*w_))
        for dr, dy in ((.35, -.75), (.1, -1.6), (-.8, -2.1), (-1.9, -1.9), (-3.4, -.6)): rows.append(ringed(23.0+dr, 17.0+dr, y1+dy))
        rows.append(ringed(12, 10.5, y1*.4+.5)); g.surf('mantle', np.array(rows), 'cape')
        # head
        Rh = Rc@euler(*head); neck = Pc+Rc@np.array((0, 1.5-sink, .6-sink*.25)); hp = neck+Rh@np.array((0, 12.5, 1.2)); g.add(g.rigid('face_'+face, 'skin'), Rh*.97, hp+Rh@np.array((0, .9, .4))); g.helmet(Rh, hp); g.eyes(Rh*.97, hp+Rh@np.array((0, .9, .4)), eyes[0], look, brows, eyes[1], sly, 1. if face in ('puck', 'gasp', 'yell') else .74); cp = Pc+Rc@np.array((0, 14.0, 1.8)); g.mail(Rh, hp, Rc, cp, collar, fine)
        if face == 'yell':
            b = np.linspace(-1, 1, 9); T_ = np.array([[hp+Rh@np.array((x*2.2, -3.6-.72*v-.25*x*x, 9.9-.9*x*x-.25*v)) for x in b] for v in (0, .5, 1)]); g.surf('teeth', T_, 'teeth', False); T_ = np.array([[hp+Rh@np.array((1.75*math.sin(t)*math.cos(p), -6.5+.75*math.cos(t), 8.4+1.9*math.sin(t)*math.sin(p))) for p in np.linspace(0, 2*math.pi, 20, endpoint=False)] for t in np.linspace(.01, 1.6, 8)]); g.surf('tongue', T_, 'tongue')
        # the shears, then the arms that hold them
        if shears: pv, A, op = shears; self.shear(np.asarray(pv, float), A, op)
        X, Z = axes(np.array([.84])); sh = center(np.array([.84]))[0]
        for i, sd in enumerate((1, -1)):
            a = sh+X[0]*sd*12.6-Z[0]*.4; spec = hands[i]
            if isinstance(spec[0], str):
                _, far, back, side = spec; h_ = np.asarray(pv)+A@np.array((*self.handle(op, 0 if side == 'a' else 1)*far, 0)); d = A@np.array((*self.handle(op, 0 if side == 'a' else 1), 0)); hz = -d*sd; hy = np.asarray(back, float); hy = nrm(hy-hz*(hy@hz)); hx = np.cross(hy, hz); B = np.stack([hx, hy, hz], 1); wr = h_-hx*5.5+hy*3.6; kind = 'grip'
            else: wr, B, kind = spec; wr = np.asarray(wr, float)
            el, w2 = g.ik(a, wr, 13.*reach, 12.5*reach, np.array(elbows[i] if elbows else (sd*.6, -.7, -.5), float)); p = g.bend(a, el, w2, 20, .42); g.limb('sleeve', np.concatenate([[a-nrm(el-a)*2.5], p]), lambda t, q: np.interp(t, [0, .12, .5, 1], [4.6, 6.3, 5.6, 4.7]), 'coat', 32); M = len(p); fd = nrm(p[-1]-p[-4]); hd = B[:, 0]; ax2 = nrm(fd*.75+hd*.25); q0 = p[-1]-fd*3.4
            g.limb('cuff', [q0+ax2*u for u in (0, -.05, .4, 3.0, 5.4, 6.0, 6.0, 5.4, 3)], [4.6, 5.3, 5.55, 5.7, 5.95, 5.75, 5.0, 4.8, 4.6], 'silver', 36); g.add(g.rigid('glove_'+kind, 'leather', sd < 0), B, w2+hd*1.4)
        return self
    # ---- the shears: two halves that cross at the pivot, blades towards +y, handles towards -y, flat in their x-y plane. Half a goes from the right blade to the left handle
    BEND = 11.
    def handle(self, op, k): a = math.radians(op/2+self.BEND)*(-1 if k == 0 else 1); return np.array((math.sin(a), -math.cos(a)))
    def shear(self, pv, A, op):
        g = self
        for k in (0, 1):
            s = 1 if k == 0 else -1; t = math.radians(op/2)*s; Q = np.array([[math.cos(t), math.sin(t), 0], [-math.sin(t), math.cos(t), 0], [0, 0, 1]]); z0 = .75*(1 if k == 0 else -1)
            # the blade: straight cutting edge inside, curved back outside, thinner towards the edge
            u = np.linspace(0, 1, 26); y = -2.5+34.5*u; in_ = np.interp(u, [0, .08, .16, 1], [-1.6, -1.7, -2.3, -2.3]); out = np.interp(u, [0, .08, .16, .35, .6, .8, .92, 1], [2.0, 2.2, 3.0, 3.5, 3.2, 1.9, .0, -2.2]); V_ = np.array([[(s*a, yy, z0+z) for a, z in ((i_, 0.), (i_+(o_-i_)*.24, .40), (i_+(o_-i_)*.86, .62), (o_, .30), (o_, -.30), (i_+(o_-i_)*.86, -.62), (i_+(o_-i_)*.24, -.40))] for yy, o_, i_ in zip(y, out, in_)]); g.surf('blade', pv+(V_@Q.T)@A.T, 'blade', True, 0, True, sharp=32, flip=s < 0)
            d2 = self.handle(op, k); d = np.array((*d2, 0.)); n = np.array((-d2[1], d2[0], 0)); P_ = lambda r: pv+A@(d*r+np.array((0, 0, z0)))
            g.limb('arm', [P_(r) for r in (-1, 2, 5, 9)], [2.2, 2.0, 1.7, 1.8], 'blade', 18, up=A[:, 2], flat=.6, caps=True); g.limb('ferrule', [P_(r) for r in (8.2, 8.21, 8.6, 11.8, 12.4, 12.41, 12.8, 13.8, 14.2, 14.2)], [1.6, 2.0, 2.15, 2.25, 2.25, 2.5, 2.62, 2.62, 2.5, 2.0], 'silver', 28, up=A[:, 2], caps=True)
            r = np.r_[np.linspace(13.6, 40, 14), 41.2, 42, 42.5, 42.7]; q = np.r_[soft(np.linspace(0, 1, 14), [0, .25, .7, 1], [2.45, 2.35, 2.5, 2.75]), 2.65, 2.3, 1.6, .4]; g.limb('grip', [P_(v) for v in r], q, 'wood', 28, up=A[:, 2], caps=True)
        z = A[:, 2]; b = np.linspace(0, 2*math.pi, 28, endpoint=False); g.surf('bolt', np.array([pv+np.outer(np.cos(b)*r, A[:, 0])+np.outer(np.sin(b)*r, A[:, 1])+z*h for r, h in ((1.7, .8), (1.7, 1.6), (1.45, 1.95), (.8, 2.05), (.01, 2.05))]), 'silver', flip=False)
