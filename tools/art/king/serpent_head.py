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
RIDGE = curve([(30, 12, 16), (12, 25, 20), (-10, 33, 25), (-38, 33, 32), (-70, 19, 39), (-106, -8, 46)]); RIDGE_R = np.interp(np.linspace(0, 5, len(RIDGE)), range(6), [4.5, 7.5, 9.5, 12, 11, .5])
CHEEK = curve([(4, -14, 28), (-24, -20, 38), (-50, -28, 47), (-80, -38, 55)]); CHEEK_R = np.interp(np.linspace(0, 3, len(CHEEK)), range(4), [12, 14, 9.5, .5])
def head(p, parts=False):
    q = sym(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]
    skull = ell(q, (-8, 6, 0), (47, 35, 38)); snout = ell(q, (28, 0, 0), (30, 20, 25)); d = smin(skull, snout, 26)
    d = smin(d, ell(q, (45, 7, 8), (12, 9, 10)), 12)                                                   # the nose
    back = ell(q, (-40, 5, 0), (32, 34, 43)); d = smin(d, back, 22)
    horn = path(q, RIDGE, RIDGE_R); web = path(q, curve([(-8, 18, 14), (-40, 20, 24), (-72, 12, 34)]), np.linspace(16, 6, 11)); d = smin(d, smin(horn, web, 16), 16)
    cheek = path(q, CHEEK, CHEEK_R); d = smin(d, cheek, 18)
    d = smax(d, -ell(q, (-92, -4, 0), (46, 34, 33)), 6)                                                # hollow behind, where the neck goes in
    d = smax(d, -ell(q, (-86, -9, 60), (34, 12, 34)), 5); d = smax(d, -ell(q, (-8, 44, 0), (62, 15, 13)), 10)                                               # the bay between the horn and the cheek
    d = smax(d, -ell(q, (22, -4, 28), (13.5, 15, 11)), 5); d = smin(d, path(q, curve([(37, 4, 20), (27, 14, 24.5), (9, 10, 31)]), np.linspace(4., 5.4, 11)), 7)     # eye socket and the heavy brow
    d = smax(d, -ell(q, (56, 8, 8.5), (5, 6, 2.6), rot('x', .3)), 2.5)                                 # nostrils
    d = smax(d, -(y+20-(x-24)*.06), 5)                                                                 # the upper jaw ends here
    d = d+.5*wobble(p, .20, 3)*ss(20, -30, x)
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
    d, horn, cheek = head(p, True); x, y = p[..., 0], p[..., 1]; g, l, o, u = rgb('#5aa816'), rgb('#8fd22c'), rgb('#cf9f1a'), rgb('#8f9a16')
    c = mix(np.broadcast_to(g, p.shape), l, ss(-12, 34, y)*.6); c = mix(c, o, crest(p, RIDGE)*.85); c = mix(c, o, ss(-66, -104, x)*.7); c = mix(c, o, ss(-52, -78, x)*ss(-8, -26, y)*.8)
    c = mix(c, u, ss(-6, -34, y)*.8); c = mix(c, o, ss(40, 58, x)*.3); c = mix(c, o, ss(3.5, 0, path(sym(p), curve([(37, 4, 20), (27, 14, 24.5), (9, 10, 31)]), np.linspace(4., 5.4, 11)))*.45)
    return c*(1+.05*wobble(p, .5, 9))[..., None]
def cone(a, b, r, n=14):
    a, b = np.array(a, float), np.array(b, float); d = b-a; d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.]); u /= np.linalg.norm(u); w = np.cross(d, u); t = np.arange(n)/n*2*np.pi
    rows = [(0, 1), (.45, .8), (.8, .42), (.96, .14)]; v = [a+(b-a)*k+r*s*(np.cos(q)*u+np.sin(q)*w) for k, s in rows for q in t]+[b]; f = []
    for i in range(3): f += [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for j in range(n)]
    f += [(3*n+j, 3*n+(j+1) % n, 4*n, 4*n) for j in range(n)]; return np.array(v, np.float32), np.array(f, np.int32)
if __name__ == '__main__':
    st = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1; o = {}
    v, f = mesh(head, (-114, -48, -64), (64, 50, 64), st); o.update(head_v=v, head_f=f, head_c=colour(v))
    v, f = mesh(jaw, (-50, -46, -36), (54, -8, 36), st); c = colour(v); in_ = ss(-1.5, .5, v[:, 1]+22.5-(v[:, 0]-10)*.16); o.update(jaw_v=v, jaw_f=f, jaw_c=mix(c, rgb('#3a1410'), in_))
    T = []; F = []; n = 0
    for x, z in ((47, 5), (42, 13), (34, 18)):
        for s in (1, -1):
            for a, b, r in (((x, -17, z*s), (x+.5, -24.5, z*s*.98), 2.), ((x-3.8, -25, z*s*.9), (x-3.4, -19, z*s*.9), 1.8)): v, f = cone(a, b, r); T.append(v); F.append(f+n); n += len(v)
    o.update(teeth_v=np.concatenate(T), teeth_f=np.concatenate(F)); np.savez_compressed(sys.argv[1], **o); print({k: a.shape for k, a in o.items()})
