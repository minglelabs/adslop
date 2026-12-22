"""The serpent's head. x points to the snout, y up, z to its left. Origin in the middle of the skull. python serpent_head.py out.npz"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from sdf import *
def sym(p): q = p.copy(); q[..., 2] = np.abs(q[..., 2]); return q
def curve(pts, n=5):
    p = np.array(pts, float); o = []
    for i in range(len(p)-1):
        a, b, c, d = p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, len(p)-1)]
        for q in range(n): t = q/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
RIDGE = curve([(54, 6, 6.5), (38, 19, 10), (12, 30, 15), (-16, 36, 20), (-46, 35, 26), (-76, 26, 31), (-100, 12, 34)]); RIDGE_R = np.interp(np.linspace(0, 6, len(RIDGE)), range(7), [3., 5, 6.6, 8.2, 9.6, 8.6, .8])
CHEEK = curve([(44, -6, 13), (24, -3, 28), (2, -2, 41), (-24, -5, 55), (-56, -8, 68)]); CHEEK_R = np.interp(np.linspace(0, 4, len(CHEEK)), range(5), [7., 9., 9., 8., .8])
def along(line, t): return np.stack([np.interp(t, np.linspace(0, 1, len(line)), line[:, k]) for k in range(3)], -1)
def web(q, a, b, ra, rb, k):
    """a skin stretched between two rows of points"""
    d = None
    for u, v in zip(a, b): e = cap(q, tuple(u), tuple(v), ra, rb); d = e if d is None else smin(d, e, k)
    return d
def head(p, parts=False):
    """the skull; two high ridges run from the nose to the two horns, a valley between them, and a skin from each ridge down to the point of the cheek"""
    q = sym(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]
    d = smin(ell(q, (-8, 2, 0), (50, 25, 36)), ell(q, (30, -2, 0), (28, 16, 20)), 20); d = smin(d, ell(q, (47, 2, 6), (11, 9, 10)), 8)
    t = np.linspace(.04, .80, 14); a = along(RIDGE, t); m = along(RIDGE, np.linspace(.04, .60, 14)); a = a-np.array((0, 8., 1)); m[:, 1] = m[:, 1]-13.; m[:, 2] = 0; d = smin(d, web(q, a, m, 6.5, 6.5, 9), 7)
    t = np.linspace(.02, .80, 16); a = along(RIDGE, t)-np.array((0, 7.5, -1.)); c = along(CHEEK, np.linspace(0, .76, 16)); d = smin(d, web(q, a, c, 6.5, 6., 9), 7)
    horn = path(q, RIDGE, RIDGE_R); cheek = path(q, CHEEK, CHEEK_R); d = smin(d, horn, 5.5); d = smin(d, cheek, 8)
    d = smax(d, -ell(q, (-100, 6, 0), (48, 40, 25)), 5)                                                 # hollow behind, where the neck goes in
    d = smax(d, -ell(q, (57, 6, 8.5), (5, 6, 2.6), rot('x', .3)), 2.5)                                 # nostrils
    d = smax(d, -(y+20-(x-24)*.06), 5)                                                                 # the upper jaw ends here
    d = d+.45*wobble(p, .20, 3)*ss(24, -30, x)
    return (d, horn, cheek) if parts else d
def jaw(p):
    q = sym(p); x, y = q[..., 0], q[..., 1]; m = rot('z', -.16); d = ell(q, (17, -28, 0), (31, 10, 22), m); d = smin(d, ell(q, (-12, -20, 0), (30, 17, 31)), 16)
    return smax(d, y+22.5-(x-10)*.16, 4)
def crest(p, line):
    """1 on the edge of a ridge, 0 a few units beside it"""
    q = sym(p); d = np.full(q.shape[:-1], 1e9); up = np.zeros(q.shape[:-1])
    for a, b in zip(line[:-1], line[1:]):
        e = b-a; w = e/np.linalg.norm(e); k = np.clip(((q-a)@w)/np.linalg.norm(e), 0, 1); o = q-a-k[..., None]*e; n = np.array((0, .86, .5)); n = n-w*(n@w); n /= np.linalg.norm(n); u = np.cross(w, n); l = np.abs(o@u); m = np.linalg.norm(o, axis=-1)
        c = m < d; d = np.where(c, m, d); up = np.where(c, ss(7.5, .5, l)*ss(-2, 3, o@n), up)
    return up
def colour(p, which=0):
    d, horn, cheek = head(p, True); x, y = p[..., 0], p[..., 1]; g, l, o, u = rgb('#6cb81f'), rgb('#a2d838'), rgb('#bdb62a'), rgb('#86a51a')
    c = mix(np.broadcast_to(g, p.shape), l, ss(-14, 30, y)*.45); c = mix(c, o, crest(p, RIDGE)*.85); c = mix(c, o, ss(-70, -100, x)*.6); c = mix(c, o, crest(p, CHEEK)*.7*ss(20, -30, x))
    c = mix(c, u, ss(-8, -34, y)*.8); c = mix(c, o, ss(44, 60, x)*.35)
    return c*(1+.05*wobble(p, .5, 9))[..., None]
def cone(a, b, r, n=14):
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.arange(n)/n*2*np.pi
    rows = [(0, 1), (.45, .8), (.8, .42), (.96, .14)]; v = [a+(b-a)*k+r*s*(np.cos(q)*u+np.sin(q)*w) for k, s in rows for q in t]+[b]; f = []
    for i in range(3): f += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
    f += [(3*n+j, 3*n+(j+1) % n, 4*n, 4*n) for j in range(n)]; return np.array(v, np.float32), np.array(f, np.int32)
if __name__ == '__main__':
    st = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1; o = {}
    v, f = mesh(head, (-108, -40, -72), (66, 50, 72), st); o.update(head_v=v, head_f=f, head_c=colour(v))
    v, f = mesh(jaw, (-50, -46, -36), (54, -8, 36), st); c = colour(v); in_ = ss(-1.5, .5, v[:, 1]+22.5-(v[:, 0]-10)*.16); o.update(jaw_v=v, jaw_f=f, jaw_c=mix(c, rgb('#3a1410'), in_))
    T = []; F = []; n = 0
    for x, z in ((47, 5), (42, 13), (34, 18)):
        for s in (1, -1):
            for a, b, r in (((x, -17, z*s), (x+.5, -24.5, z*s*.98), 2.), ((x-3.8, -25, z*s*.9), (x-3.4, -19, z*s*.9), 1.8)): v, f = cone(a, b, r); T.append(v); F.append(f+n); n += len(v)
    o['blind'] = np.array([1])                                                                          # from above its eyes do not show
    o.update(teeth_v=np.concatenate(T), teeth_f=np.concatenate(F)); np.savez_compressed(sys.argv[1], **o); print({k: a.shape for k, a in o.items()})
