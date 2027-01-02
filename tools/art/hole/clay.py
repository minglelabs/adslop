"""Little clay kit for the hole game's city: builds shapes as plain triangles with a colour, a normal and a use per corner, bakes how open every corner is to the sky, and packs them.
Axes are the game's: x = down-right street, y = up, z = down-left street (front of a house). One unit is one parking stall."""
import numpy as np, math, json, os
from mathutils.bvhtree import BVHTree
PLAIN, PAINT, GLASS, GLOW = 0, 1, 2, 3                            # PAINT takes the copy's own colour, GLASS shines, GLOW is never in shade
BODY, LEGL, LEGR, ARML, ARMR = 10, 11, 12, 13, 14                 # people: what swings
def rgb(h):
    if not isinstance(h, str): return np.asarray(h, float)
    h = h.lstrip('#'); return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)/255
def mix(a, b, t): return rgb(a)*(1-t)+rgb(b)*t
class Clay:
    def __init__(s): s.P = []; s.N = []; s.C = []; s.F = []; s.M = np.eye(4); s.stack = []
    # where the next shapes go
    def push(s, x=0, y=0, z=0, ry=0, rx=0, rz=0, k=1):
        s.stack.append(s.M.copy()); cy, sy = math.cos(ry), math.sin(ry); cx, sx = math.cos(rx), math.sin(rx); cz, sz = math.cos(rz), math.sin(rz)
        R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])@np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
        T = np.eye(4); T[:3, :3] = R*np.array(k, float); T[:3, 3] = (x, y, z); s.M = s.M@T; return s
    def pop(s): s.M = s.stack.pop(); return s
    def add(s, p, n, c, f):                                       # p, n: (triangles, 3, 3)
        p = np.asarray(p, float).reshape(-1, 3); n = np.asarray(n, float).reshape(-1, 3); A = s.M[:3, :3]; p = p@A.T+s.M[:3, 3]; n = n@np.linalg.inv(A); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12
        if np.linalg.det(A) < 0: p = p.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3); n = n.reshape(-1, 3, 3)[:, ::-1].reshape(-1, 3)
        c = np.asarray(rgb(c) if isinstance(c, str) else c, float); c = np.broadcast_to(c, p.shape) if c.ndim == 1 else c.reshape(-1, 3)
        s.P.append(p); s.N.append(n); s.C.append(np.array(c)); s.F.append(np.full(len(p), f))
    def faces(s, V, Q, c, f=PLAIN, smooth=50):
        """V corners, Q polygons (counter-clockwise from outside). Edges flatter than `smooth` degrees are rounded"""
        V = np.asarray(V, float); T = []; own = []
        for i, q in enumerate(Q):
            for k in range(1, len(q)-1): T.append((q[0], q[k], q[k+1])); own.append(i)
        T = np.array(T); a = V[T]; fn = np.cross(a[:, 1]-a[:, 0], a[:, 2]-a[:, 0]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-10; T, a, fn, ar = T[ok], a[ok], fn[ok], ar[ok]; u = fn/ar[:, None]
        key = np.unique(np.round(V*1e4).astype(int), axis=0, return_inverse=True)[1].ravel(); by = {}
        for t in range(len(T)):
            for v in T[t]: by.setdefault(key[v], []).append(t)
        cs = math.cos(math.radians(smooth)); N = np.zeros((len(T), 3, 3))
        for t in range(len(T)):
            for j in range(3): w = [b for b in set(by[key[T[t, j]]]) if u[b]@u[t] >= cs]; N[t, j] = fn[w].sum(0)
        N /= np.linalg.norm(N, axis=2, keepdims=True)+1e-12; s.add(a, N, c, f)
    # a box with soft edges. skip: sides that nobody sees, out of 'x-','x+','y-','y+','z-','z+'. top: how much narrower (x, z) it is above
    def box(s, x, y, z, w, h, d, c, b=.03, f=PLAIN, skip=('y-',), top=(1, 1), shade=None):
        """x, z are the middle, y the bottom"""
        b = min(b, w*.45, h*.45, d*.45); H = np.array([w, h, d])/2; V = []; N = []; ix = {}
        for ax in range(3):
            for sg in (-1, 1):
                for i in (-1, 1):
                    for j in (-1, 1):
                        p = np.zeros(3); q = [(ax+1) % 3, (ax+2) % 3]; p[ax] = sg*H[ax]; p[q[0]] = i*(H[q[0]]-b); p[q[1]] = j*(H[q[1]]-b); [p.__setitem__(a, d*H[a]) for a in q for d in (-1, 1) if 'xyz'[a]+('-' if d < 0 else '+') in skip and p[a]*d > 0]; n = np.zeros(3); n[ax] = sg; ix[(ax, sg, i, j)] = len(V); V.append(p); N.append(n)
        V = np.array(V); N = np.array(N); Q = []; name = 'xyz'
        g = lambda ax, sg, e: ix[(ax, sg, e[(ax+1) % 3], e[(ax+2) % 3])]
        for ax in range(3):
            for sg in (-1, 1):
                if name[ax]+('-' if sg < 0 else '+') in skip: continue
                q = [ix[(ax, sg, *k)] for k in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; Q.append(q if sg > 0 else q[::-1])
        for ax in range(3):                                       # the edges that run along ax
            a1, a2 = (ax+1) % 3, (ax+2) % 3
            for s1 in (-1, 1):
                for s2 in (-1, 1):
                    if name[a1]+('-' if s1 < 0 else '+') in skip or name[a2]+('-' if s2 < 0 else '+') in skip: continue
                    e0 = [0, 0, 0]; e0[ax] = -1; e0[a1] = s1; e0[a2] = s2; e1 = list(e0); e1[ax] = 1
                    q = [g(a1, s1, e0), g(a1, s1, e1), g(a2, s2, e1), g(a2, s2, e0)]; n = np.cross(V[q[1]]-V[q[0]], V[q[2]]-V[q[0]]); o = np.zeros(3); o[a1] = s1; o[a2] = s2; Q.append(q if n@o > 0 else q[::-1])
        for i in (-1, 1):
            for j in (-1, 1):
                for k in (-1, 1):
                    e = (i, j, k)
                    if any(name[a]+('-' if e[a] < 0 else '+') in skip for a in range(3)): continue
                    q = [g(a, e[a], e) for a in range(3)]; n = np.cross(V[q[1]]-V[q[0]], V[q[2]]-V[q[0]]); Q.append(q if n@np.array(e) > 0 else q[::-1])
        t = (V[:, 1]/h+.5); V[:, 0] *= 1+(top[0]-1)*t; V[:, 2] *= 1+(top[1]-1)*t
        T = [(q[0], q[k], q[k+1]) for q in Q for k in range(1, len(q)-1)]; T = np.array(T); P = V+np.array([x, y+h/2, z]); col = c
        if shade is not None: lo, hi = (rgb(v) if isinstance(v, str) else v for v in shade); col = (lo+(hi-lo)*t[:, None])[T]
        s.add(P[T], N[T], col, f)
    def quad(s, P, c, f=PLAIN):
        P = np.asarray(P, float); n = np.cross(P[1]-P[0], P[2]-P[0]); n /= np.linalg.norm(n); k = len(P); T = [(0, i, i+1) for i in range(1, k-1)]; s.add(P[np.array(T)], np.broadcast_to(n, (k-2, 3, 3)), c if isinstance(c, str) or np.ndim(c) == 1 else np.asarray(c)[np.array(T)], f)
    # a round thing: profile [(radius, height), ...] from the bottom up (outside on the right)
    def lathe(s, x, y, z, prof, c, n=12, f=PLAIN, smooth=50, lobes=0, deep=0, turn=0, sx=1, sz=1, cap=True):
        V = []; Q = []; m = len(prof); cols = None
        for i in range(n):
            a = 2*math.pi*i/n+turn; k = 1-deep*(1-abs(math.cos(a*lobes/2))) if lobes else 1
            for r, h in prof: V.append((x+math.sin(a)*r*k*sx, y+h, z+math.cos(a)*r*k*sz))
        for i in range(n):
            j = (i+1) % n
            for k in range(m-1): Q.append((i*m+k, j*m+k, j*m+k+1, i*m+k+1))
        if cap and prof[-1][0] > 1e-4: Q.append([i*m+m-1 for i in range(n)])
        if isinstance(c, list): cc = np.array([rgb(v) if isinstance(v, str) else v for v in c]); return s.tinted(V, Q, np.tile(cc, (n, 1)), f, smooth)
        s.faces(V, Q, c, f, smooth)
    def tinted(s, V, Q, VC, f=PLAIN, smooth=50):
        i = len(s.P); s.faces(V, Q, '#ffffff', f, smooth); inv = np.linalg.inv(s.M); p = s.P[i]@inv[:3, :3].T+inv[:3, 3]; V = np.asarray(V, float); d = ((p[:, None]-V[None])**2).sum(2).argmin(1); s.C[i] = VC[d]
    def ball(s, x, y, z, r, c, n=10, m=6, f=PLAIN, sy=1, lo=0., hi=1., lobes=0, deep=0, sx=1, sz=1):
        s.lathe(x, y, z, [(r*math.sin(math.pi*t), -r*sy*math.cos(math.pi*t)) for t in np.linspace(lo, hi, m+1)], c, n, f, 70, lobes, deep, sx=sx, sz=sz, cap=False)
    # a skin over rings of points (each ring the same number, counter-clockwise seen from where the next ring is not)
    def loft(s, rings, c, f=PLAIN, smooth=50, ends=(True, True)):
        k = len(rings[0]); V = [p for r in rings for p in r]; Q = []
        for i in range(len(rings)-1):
            for j in range(k): a, b = i*k+j, i*k+(j+1) % k; Q.append((a, b, b+k, a+k))
        if ends[0]: Q.append(list(range(k))[::-1])
        if ends[1]: Q.append([(len(rings)-1)*k+j for j in range(k)])
        s.faces(V, Q, c, f, smooth)
    def tube(s, pts, r, c, n=6, f=PLAIN):
        pts = np.asarray(pts, float); R = []; up = np.array([0., 1, 0]); r = np.broadcast_to(r, len(pts))
        for i, p in enumerate(pts):
            d = pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]; d /= np.linalg.norm(d); u = np.cross(d, up if abs(d[1]) < .9 else np.array([1., 0, 0])); u /= np.linalg.norm(u); v = np.cross(d, u)
            R.append([p+r[i]*(math.cos(a)*u+math.sin(a)*v) for a in np.linspace(0, 2*math.pi, n, endpoint=False)])
        s.loft(R, c, f, 70)
    def mesh(s): return np.concatenate(s.P), np.concatenate(s.N), np.concatenate(s.C), np.concatenate(s.F)
    def put(s, o): s.P += o.P; s.N += o.N; s.C += o.C; s.F += o.F; return s
def rays(n):
    g = (1+5**.5)/2; i = np.arange(n); y = np.sqrt((i+.5)/n); r = np.sqrt(1-y*y); a = 2*np.pi*i/g; return np.c_[r*np.cos(a), y, r*np.sin(a)]   # more of them straight up: every ray counts the same
def bake(P, N, around=(), floor=True, reach=1.2, n=56):
    """how much sky each corner sees, 0..1. around: triangles that also stand in the way"""
    T = [P.reshape(-1, 3, 3)]+[np.asarray(a).reshape(-1, 3, 3) for a in around]
    if floor: g = 40.; T.append(np.array([[(-g, 0, -g), (-g, 0, g), (g, 0, g)], [(-g, 0, -g), (g, 0, g), (g, 0, -g)]], float))
    A = np.concatenate(T).reshape(-1, 3); tree = BVHTree.FromPolygons([tuple(v) for v in A], [(i, i+1, i+2) for i in range(0, len(A), 3)]); D = rays(n); out = np.zeros(len(P)); seen = {}
    for i in range(len(P)):
        k = tuple(np.round(np.r_[P[i]*500, N[i]*8]).astype(int)); a = seen.get(k)
        if a is None:
            w = N[i]; u = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(w, u); o = P[i]+w*.012; h = 0.
            for d in D@np.array([u, w, v]):
                r = tree.ray_cast(o, d, reach)
                if r[0] is not None: h += 1-r[3]/reach
            a = seen[k] = 1-h/n
        out[i] = a
    return out
def pack(models, folder):
    """one file for all: 16 bytes a corner (place 3 x int16, sky u8, use u8, normal 3 x int8, spare, colour 3 x u8, spare), then the triangles of every model as u16"""
    raw = b''; idx = b''; info = {}
    for name, (P, N, C, F, A, extra) in models.items():
        big = float(np.abs(P).max()); st = np.zeros(len(P), np.dtype([('p', '<i2', 3), ('a', 'u1'), ('f', 'u1'), ('n', 'i1', 3), ('x', 'u1'), ('c', 'u1', 3), ('y', 'u1')]))
        st['p'] = np.round(P/big*32767); st['a'] = np.round(np.clip(A, 0, 1)*255); st['f'] = F; st['n'] = np.round(N*127); st['c'] = np.round(np.clip(C, 0, 1)*255)
        u, inv = np.unique(st, return_inverse=True); I = inv.ravel().astype('<u2'); assert len(u) < 65536
        info[name] = dict(v=[len(raw)//16, len(u)], i=[len(idx)//2, len(I)], big=round(big, 5), **extra); raw += u.tobytes(); idx += I.tobytes(); print('%-10s %5d corners %5d triangles' % (name, len(u), len(I)//3))
    os.makedirs(folder, exist_ok=True); open(folder+'/city.bin', 'wb').write(raw+idx); json.dump(dict(corners=len(raw)//16, models=info), open(folder+'/city.json', 'w'), separators=(',', ':')); print('city.bin', len(raw)+len(idx), 'bytes')
