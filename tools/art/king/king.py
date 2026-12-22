"""The king, put together from king_parts.py and cloth surfaces that follow a pose.
His own axes: x to his left, y up, z forward, feet on y 0, 150 units tall with the crown. yaw 0 faces the viewer, -90 faces left."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
RX = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
RY = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
RZ = lambda a: np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def euler(p=0, y=0, r=0): p, y, r = map(math.radians, (p, y, r)); return RY(y) @ RX(p) @ RZ(r)     # pitch forward, turn to his left, tip to his right
nrm = lambda v: np.asarray(v, float)/max(np.linalg.norm(v), 1e-9)
S = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
def soft(t, x, y):
    """a smooth curve through the points (x, y)"""
    x, y = np.asarray(x, float), np.asarray(y, float); t = np.clip(t, x[0], x[-1]); i = np.clip(np.searchsorted(x, t, side='right')-1, 0, len(x)-2); m = np.gradient(y, x); h = x[i+1]-x[i]; k = (t-x[i])/h
    return (2*k**3-3*k**2+1)*y[i]+(k**3-2*k**2+k)*h*m[i]+(-2*k**3+3*k**2)*y[i+1]+(k**3-k**2)*h*m[i+1]
def unlin(c): c = np.asarray(c, float); return np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4)
def hx(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255
def vmat(name, rough=.6, spec=.3, sheen=0., sss=0., bump=0., scale=6., metal=0.):
    m = mat(name, rough=rough, spec=spec, sheen=sheen, sss=sss, metal=metal); a = node(m, 'ShaderNodeVertexColor', layer_name='col'); link(m, a.outputs[0], bsdf(m).inputs['Base Color'])
    if bump:
        x = node(m, 'ShaderNodeTexNoise'); x.inputs['Scale'].default_value = scale; x.inputs['Detail'].default_value = 4; g = node(m, 'ShaderNodeTexCoord'); link(m, g.outputs['Object'], x.inputs['Vector'])
        b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .01; link(m, x.outputs['Fac'], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal'])
    return m

class King:
    def __init__(self, npz):
        self.Z = np.load(npz); self.m = dict(skin=vmat('skin_', .46, .3, sss=.18), hair=vmat('hair_', .55, .25, bump=.35, scale=30), cloth=vmat('cloth_', .82, .12, sheen=.25, bump=.12, scale=40), fur=vmat('fur_', .95, .05, sheen=.3, bump=.9, scale=26),
            gold=vmat('gold_', .30, .5), leather=vmat('leather_', .42, .35), eye=vmat('eye_', .12, .6)); self.live = []; self.cache = {}
    def rigid(self, name, m, mir=False):
        k = name+('_m' if mir else '')
        if k not in self.cache:
            v = self.Z[name+'_v'].copy().astype(float); f = self.Z[name+'_f']; 
            if mir: v[:, 2 if name.startswith('hand') else 0] *= -1; f = f[:, ::-1]
            me = bpy.data.meshes.new(k); me.from_pydata(v.tolist(), [], f.tolist()); me.update(); me.materials.append(self.m[m]); self.col(me, self.Z[name+'_c']); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); self.cache[k] = me
        return self.cache[k]
    def col(self, me, c):
        a = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(me.vertices), 4), np.float32); q[:, :3] = unlin(np.clip(c, 0, 1)); a.data.foreach_set('color', q.ravel())
    def add(self, me, R=None, T=None):
        o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o['layer'] = 'king'; self.live.append(o)
        if R is not None: W = self.root[0] @ R; t = self.world(np.asarray(T)[None])[0]; A = np.eye(4); C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])*U; A[:3, :3] = C @ W; A[:3, 3] = P(*t); o.matrix_world = Matrix(A.tolist())
        return o
    def world(self, v): return v @ self.root[0].T+self.root[1]
    def surf(self, name, V, C, m, closed=True, sub=0, flip=False):
        """V: rows x columns x 3 in his axes; closed joins the last column to the first"""
        n, k = V.shape[:2]; j = np.arange(k if closed else k-1); a = (np.arange(n-1)[:, None]*k+j).ravel(); b = (np.arange(n-1)[:, None]*k+(j+1) % k).ravel(); F = np.stack([a, b, b+k, a+k], 1)
        if flip: F = F[:, ::-1]
        me = bpy.data.meshes.new(name); me.from_pydata(PA(self.world(V.reshape(-1, 3))).tolist(), [], F.tolist()); me.update(); me.materials.append(self.m[m]); self.col(me, np.broadcast_to(C, V.shape).reshape(-1, 3)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
        o = self.add(me); 
        if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
        return o
    def clear(self):
        for o in self.live:
            me = o.data; bpy.data.objects.remove(o)
            if me.users == 0 and me not in self.cache.values(): bpy.data.meshes.remove(me)
        self.live = []
    # ---- a round limb along a smooth line
    def limb(self, name, pts, rad, col, m, seg=28, flat=1., up=(0, 0, 1), sub=0, ends=(False, False)):
        p = np.asarray(pts, float); n = len(p); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9; u = np.array(up, float); V = np.empty((n, seg, 3)); a = np.arange(seg)/seg*2*math.pi
        for i in range(n):
            x = nrm(np.cross(t[i], u)); y = np.cross(x, t[i]); u = y; r = rad(i/(n-1), a) if callable(rad) else rad[i]; V[i] = p[i]+np.outer(np.cos(a)*r, x)+np.outer(np.sin(a)*r*flat, y)
        C = col if not callable(col) else np.stack([col(i/(n-1), a) for i in range(n)]); return self.surf(name, V, C, m, True, sub)
    def bend(self, a, e, w, n=26, k=.34):
        """from a over the joint e to w with the corner rounded"""
        a, e, w = (np.asarray(q, float) for q in (a, e, w)); p1, p2 = e+(a-e)*k, e+(w-e)*k; t = np.linspace(0, 1, n)[:, None]; o = np.concatenate([a+(p1-a)*t[:-1], (1-t)**2*p1+2*(1-t)*t*e+t*t*p2, (p2+(w-p2)*t)[1:]]); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(o, axis=0), axis=1))]); q = np.linspace(0, d[-1], n*2)
        return np.stack([np.interp(q, d, o[:, i]) for i in range(3)], 1)
    @staticmethod
    def ik(a, w, l1, l2, pole):
        d = w-a; L = min(np.linalg.norm(d), (l1+l2)*.995); u = nrm(d); x = (l1*l1-l2*l2+L*L)/(2*L); h = math.sqrt(max(l1*l1-x*x, 0)); q = np.asarray(pole, float); q = nrm(q-u*(q@u)); return a+u*x+q*h, a+u*L

    def pose(self, x=0, y=FLOOR, z=70, yaw=0, tilt=None, pelvis=((0, 48, 0), (0, 0, 0)), chest=(0, 0, 0), chest_off=(0, 0, 0), head=(0, 0, 0), look=(0, 0), hands=None, feet=None, face='face', brows=0., swing=(0, 0, 0), elbows=None, knees=None, squash=1., blink=0., scale=1., arm=1., neck=(0, 0, 0), roll=0., sag=0., long=1.31, tall=1.):
        """angles in degrees, places in his own axes. hands / feet: his left then his right: (place, rotation matrix or angles, kind). roll tips him clockwise on the screen, around his feet; sag lets the coat hang by the real down; long is the coat's length, tall stretches his trunk"""
        self.clear(); c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); R = np.array([[c, 0, s], [0, -1, 0], [s, 0, -c]])
        R = R if tilt is None else R @ euler(*tilt); a = math.radians(roll); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]) @ R; self.root = (R*scale, np.array([x, y, z], float)); g = self
        Pp = np.array(pelvis[0], float); Rp = euler(*pelvis[1]); Rc = Rp @ euler(*chest); up0, up1 = Rp[:, 1], Rc[:, 1]; H = 58.*tall
        Pc = Pp+(up0+up1)/2*H+Rp @ np.array(chest_off, float); m0, m1 = up0*H, up1*H                      # the neck's root
        def center(h):
            h = np.asarray(h, float)[..., None]; a = 2*h**3-3*h**2+1; b = h**3-2*h**2+h; c_ = -2*h**3+3*h**2; d = h**3-h**2; o = a*Pp+b*m0+c_*Pc+d*m1; lo = np.minimum(h, 0); hi = np.maximum(h-1, 0); return np.where(h < 0, Pp+m0*lo, np.where(h > 1, Pc+m1*hi, o))
        def axes(h): k = S(np.asarray(h, float))[..., None, None]; A = Rp*(1-k)+Rc*k; x_ = A[..., :, 0]; x_ = x_/np.linalg.norm(x_, axis=-1, keepdims=True); z_ = A[..., :, 2]; z_ = z_-x_*(z_*x_).sum(-1, keepdims=True); return x_, z_/np.linalg.norm(z_, axis=-1, keepdims=True)
        hs = [-.25, -.08, .08, .20, .32, .46, .62, .76, .86, .93, .98, 1.02, 1.08]; rx = [18.5, 19.4, 20.2, 20.0, 20.6, 21.2, 21.0, 20.8, 20.8, 19.0, 14.2, 8.6, 6.8]; rz = [17, 17.8, 18.6, 19.0, 20.2, 20.6, 19.4, 18.0, 16.0, 13.6, 10.4, 7.8, 6.6]; fz = [0, .4, 1.0, 1.8, 2.8, 3.0, 2.0, .6, -.4, -.8, -.6, 0, .4]
        def tor(h, f, extra=0., ex=None):
            """a point on the trunk at height h (0 hips, 1 neck), angle f from the front towards his left"""
            h = np.asarray(h, float); X, Zz = axes(h); a = np.interp(h, hs, rx)+extra; b = np.interp(h, hs, rz)+(extra if ex is None else ex); q = np.interp(h, hs, fz); w = np.sin(f); v = np.cos(f); w = np.sign(w)*np.abs(w)**.92; v = np.sign(v)*np.abs(v)**.92
            return center(h)+X*(a*w)[..., None]+Zz*(b*v+q)[..., None]
        ph = np.linspace(0, 2*math.pi, 64, endpoint=False); red, wine, white, gold, navy, blue = hx('#ad0d2c'), hx('#880b20'), hx('#f3ead8'), hx('#f7b70e'), hx('#1d2748'), hx('#23479c')
        h = np.linspace(-.10, 1.03, 30); g.surf('tunic', tor(h[:, None]*np.ones(64), ph*np.ones((30, 1))), hx('#9e0d25'), 'cloth')
        # belt, buckle, buttons, collar
        q = np.array([.155, .165, .19, .225, .25, .26]); e = np.array([-.2, .9, 1.25, 1.25, .9, -.2]); g.surf('belt', tor(q[:, None]*np.ones(64), ph*np.ones((6, 1)), e[:, None]), navy, 'leather', sub=1)
        def front(hh, ff=0., out=0.): p0 = tor(np.array([hh]), np.array([ff]), out)[0]; X, Zz = axes(np.array([hh])); return p0, np.stack([X[0]*math.cos(ff)-Zz[0]*math.sin(ff), nrm(center(np.array([hh+.02]))[0]-center(np.array([hh-.02]))[0]), Zz[0]*math.cos(ff)+X[0]*math.sin(ff)], 1)
        p0, A = front(.205, 0, 1.6); B = []; o = [(-4.7, -4.9), (4.7, -4.9), (4.7, 4.9), (-4.7, 4.9)]; i_ = [(-2.4, -2.5), (2.4, -2.5), (2.4, 2.5), (-2.4, 2.5)]
        prof = [(1.0, -.6), (1.04, .5), (.98, 1.3), (.80, 1.7), (.60, 1.5), (.53, .8), (.52, -.4)]; rr = lambda s_: [np.array((s_*4.9*np.sign(math.cos(t))*abs(math.cos(t))**.35, s_*5.1*np.sign(math.sin(t))*abs(math.sin(t))**.35)) for t in np.linspace(0, 2*math.pi, 40, endpoint=False)]
        g.surf('buckle', np.array([[p0+A @ np.array((v[0], v[1], z_)) for v in rr(s_)] for s_, z_ in prof]), gold, 'gold'); g.surf('tongue', np.array([[p0+A @ np.array((-3.0+5.4*t+0*a, .85*math.cos(a), 1.0+.85*math.sin(a))) for a in np.linspace(0, 2*math.pi, 10, endpoint=False)] for t in np.linspace(0, 1, 5)]), gold, 'gold')
        for hb in (.40, .575, .75):
            p0, A = front(hb, 0, .2); g.surf('button', np.array([[p0+A @ np.array((2.55*math.sin(t)*math.cos(a), 2.55*math.sin(t)*math.sin(a), 1.7*math.cos(t))) for a in np.linspace(0, 2*math.pi, 20, endpoint=False)] for t in np.linspace(0.01, 1.75, 10)]), hx('#f9ad14'), 'gold')
        q = np.array([.86, .875, .91, .96, 1.0, 1.03]); e = np.array([-.4, 1.3, 1.9, 2.2, 2.0, .2]); w = np.linspace(0, 2*math.pi, 64, endpoint=False); dip = (np.cos(w)*.5+.5)**3*.10; g.surf('collar', tor(q[:, None]-dip*np.linspace(1, .1, 6)[:, None], w*np.ones((6, 1)), e[:, None]), hx('#e9a90c'), 'cloth', sub=1)
        # the coat: open at the front, hanging free below the hips
        n, k = 40, 57; c_ = np.linspace(0, 1, n); hh = 1.0-c_*long/tall; op = np.interp(c_, [0, .12, .35, .62, .8, 1], [.46, .54, .66, .74, .84, .96]); f = op[:, None]+(2*math.pi-2*op[:, None])*np.linspace(0, 1, k)
        ext = np.interp(c_, [0, .05, .14, .5, .72, 1.0], [1.6, 2.0, 2.2, 2.6, 4.0, 8.6]); swg = S((c_-.62)/.38)[:, None, None]*(np.asarray(swing, float)); fold = S((c_-.55)/.45)[:, None]*(1.05*np.sin(f*7+.6)+.7*np.sin(f*11.3+2)); fold = fold+.35*np.sin(f*5+c_[:, None]*14)*S((c_-.1)/.2)[:, None]
        coat = tor(np.maximum(hh, -.42)[:, None]*np.ones(k), f, ext[:, None]+fold)+swg; low = np.maximum(-.02-hh, 0)[:, None, None]*H; grav = np.array(pelvis_down(Rp, tilt)); grav = nrm(grav*(1-sag)+sag*(R.T @ np.array((0, 1., 0)))); coat = coat+low*(grav-(-up0))*.75
        # the coat lies over his legs instead of cutting through them
        feet = feet or [((8.5, 9.4, 0), (0, 8, 0)), ((-8.5, 9.4, 0), (0, -8, 0))]; legs = []
        for i, sd in enumerate((1, -1)):
            a = Pp+Rp @ np.array((sd*8.2, -3, 0.)); kn, an = g.ik(a, np.asarray(feet[i][0], float), 20.5, 20.5, np.array(knees[i] if knees else (sd*.12, .1, 1.), float)); legs.append((a, kn, an, g.bend(a, kn, an, 26, .3)))
        axis = center(np.maximum(hh, -.42))[:, None, :]+low*(grav-(-up0))*.75+swg; o = coat-axis; o = o-up0*(o @ up0)[..., None]; o = o/np.maximum(np.linalg.norm(o, axis=-1, keepdims=True), 1e-6); need = np.zeros(coat.shape[:2])
        for _, _, _, p_ in legs:
            N = len(p_); rad = np.interp(np.arange(N)/(N-1), [0, .33, .56, .66, 1], [10.0, 10.4, 9.6, 8.6, 8.0])+1.5
            for j in range(4, N, 2): v = coat-p_[j]; b = (v*o).sum(-1); cc = (v*v).sum(-1)-rad[j]**2; di = b*b-cc; t = np.where(di > 0, -b+np.sqrt(np.maximum(di, 0)), 0); need = np.maximum(need, np.where(b > -9, t, 0))
        need *= S((c_-.42)/.12)[:, None]; need = np.clip(need, 0, 13)
        for _ in range(3): q = np.pad(need, 1, mode='edge'); need = np.maximum(need*.96, (q[:-2, 1:-1]+q[2:, 1:-1]+q[1:-1, :-2]+q[1:-1, 2:]+2*need)/6)
        coat = coat+o*need[..., None]
        ins = coat-(coat-center(np.maximum(hh, -.42))[:, None, :]-swg)*.055; g.surf('coat', np.concatenate([coat, ins[::-1]]), np.concatenate([np.broadcast_to(red, coat.shape), np.broadcast_to(wine*.8, coat.shape)]), 'cloth', False, 1)
        def trim(line, r, name, seed):
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]); N = max(8, int(L[-1]/.9)); s_ = np.linspace(0, L[-1], N); p_ = np.stack([np.interp(s_, L, line[:, i]) for i in range(3)], 1); rg = np.random.default_rng(seed); j = rg.normal(size=(N, 28))*.16+.35*np.sin(s_*.55+seed)[:, None]*.6
            spots = [(u, rg.uniform(0, 6.28)) for u in np.arange(3, L[-1], 5.4)]
            def cf(t, a):
                d = 1e9
                for u, b in spots: w_ = (a-b+math.pi) % (2*math.pi)-math.pi; d = np.minimum(d, np.hypot((t*L[-1]-u)*(.62), w_*r*1.3))
                return white*(1-S((1.15-d)/.5)[:, None])+hx('#1d1715')*S((1.15-d)/.5)[:, None]
            def rf(t, a): i = min(N-1, int(t*(N-1)+.5)); cap = min(1., .35+min(t, 1-t)*L[-1]/r); return (r+j[i])*math.sqrt(min(1, cap))
            g.limb(name, p_, rf, cf, 'fur', 28)
        trim(coat[1, 1:-1]+Rc[:, 1]*1.2, 2.3, 'neck', 4)
        trim(coat[1:, 0], 2.7, 'trimL', 1); trim(coat[1:, -1], 2.7, 'trimR', 2); trim(np.concatenate([coat[-1, 1:-1]]), 2.9, 'hem', 3)
        # arms
        hands = hands or [((30, 62, 6), (0, 0, 0), 'open'), ((-30, 62, 6), (0, 0, 0), 'open')]; Xc, Zc = axes(np.array([.86])); sh = center(np.array([.87]))[0]
        for i, sd in enumerate((1, -1)):
            a = sh+Xc[0]*sd*16.4-Zc[0]*.5; w0 = np.asarray(hands[i][0], float); pole = np.array(elbows[i] if elbows else (sd*.5, -.8, -.6), float); el, wr = g.ik(a, w0, 23*arm+(arm-1)*24, 22*arm-(arm-1)*8, pole); p_ = g.bend(a, el, wr); N = len(p_)
            puff = p_[:int(N*.56)]; band = np.clip(np.linspace(0, 1, 12), 0, 1); L = np.linspace(0, 1, len(puff)); g.limb('puff%d' % i, puff, lambda t, q: soft(t, [0, .22, .5, .78, .94, 1], [9.6, 10.4, 11.6, 10.6, 7.4, 5.4])*(1+.05*np.abs(np.sin(q*5))), lambda t, q: np.where((np.cos(q*9+.3) > -.05)[:, None], hx('#f3e2df'), hx('#a4102a')), 'cloth', 60)
            roll = puff[int(len(puff)*.20):int(len(puff)*.42)]; g.limb('roll%d' % i, roll, lambda t, q: 10.5+2.5*math.sin(math.pi*np.clip(t, .02, .98))**.6+.18*np.sin(q*9), hx('#f0b20e'), 'cloth', 40)
            top = np.linspace(0, 1, 12)[:, None]; cap_ = a-nrm(el-a)*3; g.limb('cap%d' % i, cap_+(puff[int(len(puff)*.30)]-cap_)*top, lambda t, q: soft(t, [0, .1, .35, 1], [3.8, 8.0, 10.8, 11.4]), red, 'cloth', 40)
            fore = p_[int(N*.52):]; g.limb('fore%d' % i, fore, lambda t, q: soft(t, [0, .14, .5, 1], [6.0, 7.3, 7.0, 5.4])+.16*np.sin(q*4+t*9), hx('#a40e28'), 'cloth', 32); cuff = p_[int(N*.93):]; g.limb('cuff%d' % i, cuff, lambda t, q: 5.2+1.5*math.sin(math.pi*np.clip(t, .03, .97))**.5, gold, 'cloth', 32)
            hr = hands[i][1]; dr = nrm(wr-el); A = hr if isinstance(hr, np.ndarray) else None
            if A is None: xx = dr; zz = nrm(np.cross(xx, (0, 1, 0)))*sd if abs(xx[1]) < .95 else np.array((0, 0, 1.)); yy = np.cross(zz, xx)*1; A = np.stack([xx, yy, zz], 1) @ euler(*hr)
            if sd < 0: A = A.copy()
            g.add(g.rigid('hand_'+hands[i][2], 'skin', sd < 0), A*1.16, wr+A[:, 0]*2.8)
        # legs
        for i, sd in enumerate((1, -1)):
            a, kn, an, p_ = legs[i]; N = len(p_)
            g.limb('thigh%d' % i, p_[:int(N*.66)], lambda t, q: soft(t, [0, .5, .85, 1], [10, 10.2, 9.0, 7.4])+.25*np.sin(q*5+t*7), blue, 'cloth', 32); g.limb('shaft%d' % i, p_[int(N*.60):], lambda t, q: np.interp(t, [0, 1], [7.0, 6.2]), hx('#7c2f22'), 'leather', 32)
            for u in (.63, .90): b_ = p_[int(N*u):int(N*u)+5]; g.limb('ring%d' % i, g.bend(b_[0], (b_[0]+b_[-1])/2, b_[-1], 8), lambda t, q, u=u: (7.4 if u < .8 else 6.5)+1.3*math.sin(math.pi*np.clip(t, .04, .96))**.5, gold, 'gold', 32)
            fr = feet[i][1]; g.add(g.rigid('boot', 'leather'), fr if isinstance(fr, np.ndarray) else euler(*fr), an)
        # head and crown
        Rh = Rc @ euler(*head); Rh = Rh*.95; hp = Pc+Rc @ (np.array((0, 4.4, 0))+neck)+Rh @ np.array((0, 14.5, 2.2)); g.add(g.rigid(face, 'skin'), Rh, hp)
        for nme, mt in (('beard', 'hair'), ('tache', 'hair'), ('hair', 'hair')): g.add(g.rigid(nme, mt), Rh, hp)
        g.add(g.rigid('brow', 'hair'), Rh, hp+Rh @ np.array((0, brows, 0)))
        def cap3(c0, r, ax, cap, m, col, sc=(1, 1, 1), n=24): ax = nrm(ax); u = nrm(np.cross(ax, (.3, 1, .2))); v = np.cross(ax, u); g.surf('eye', np.array([[hp+Rh @ (np.array(c0)+r*(ax*math.cos(t)+math.sin(t)*(u*math.cos(a)+v*math.sin(a)))*np.array(sc)) for a in np.linspace(0, 2*math.pi, n, endpoint=False)] for t in np.linspace(.001, math.pi*cap, 12)]), hx(col), m, flip=True)
        for sd in (1, -1):
            c0 = (sd*4.15, 3.75, 8.3); d_ = np.array((math.sin(math.radians(look[0])), math.sin(math.radians(look[1])), 1.)); cap3(c0, 3.45, (0, 0, 1), .62, 'eye', '#fbfaf5'); cap3(c0, 3.56, d_+np.array((-sd*.06, 0, 0)), .115, 'eye', '#17100c', n=18); e_ = nrm(d_)+np.array((-.16, .20, 0)); cap3(np.array(c0)+nrm(e_)*3.5, .42, (0, 0, 1), .6, 'eye', '#ffffff', n=8)
            cap3(c0, 3.75, (sd*.1, 1, -.02-blink), .27+.12*blink, 'skin', '#e79a6c'); cap3(c0, 3.7, (0, -1, -.02), .24, 'skin', '#eca275')
        N = 80; a = np.arange(N)/N*2*math.pi; zig = np.abs(((a*5/(2*math.pi)+.5) % 1)*2-1); crest = 13.0+7.6*(1-zig)**1.2
        def ring(yy, r0, k_=1.): return np.stack([np.sin(a)*(11.4*r0), yy*np.ones(N), np.cos(a)*(11.9*r0)-.6], 1)
        rows = []; 
        for t, o_ in ((0, 1.00), (.02, 1.045), (.16, 1.06), (.30, 1.04), (.34, 1.075), (.6, 1.12), (.97, 1.23), (1.0, 1.225), (1.0, 1.17), (.6, 1.06), (.2, 1.0), (0, .97)): rows.append(ring(8.0+(crest-8.0)*t, o_))
        g.surf('crown', np.array([hp+(q_ @ (Rh @ RX(-.05)).T) for q_ in rows]), gold, 'gold')
        for i in range(5):
            b = i*2*math.pi/5; c1 = np.array((math.sin(b)*11.4*1.225, 13.2+7.4+1.1, math.cos(b)*11.9*1.225-.6)); c1 = hp+Rh @ RX(-.05) @ c1; t = np.linspace(.01, math.pi-.01, 12); w = np.linspace(0, 2*math.pi, 18, endpoint=False); g.surf('pearl', np.array([[c1+1.65*np.array((math.sin(q)*math.cos(v), math.cos(q), math.sin(q)*math.sin(v))) for v in w] for q in t]), hx('#f9d36a'), 'gold')
        return self
def pelvis_down(Rp, tilt):
    """straight down in his axes, for hanging cloth"""
    d = np.array((0, -1., 0)); return d if tilt is None else euler(*tilt).T @ d
