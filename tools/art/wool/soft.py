"""Knitted shapes for site/wool.html from distance functions, for head.py, cat.py and hand.py: ordinary Python with scikit-image (not Blender).
A piece is (distance, box low, box high, grid, colour(p, n), stitches(p, n), knitted 0..1, its number). write() puts pieces into one .bin: a line of JSON {v, i, k, parts} padded to 512 bytes, then per corner int16 x, y, z (/8192) and the
piece's number (/4096), int8 normal and open sky (/127), uint8 colour and how knitted (255) or smooth (0) it is, int16 stitch and row (/256), and uint16 triangles."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sdf import *
def flip(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def many(k, *d):
    o = d[0]
    for e in d[1:]: o = smin(o, e, k)
    return o
def tear(p, a, b, w, t, up):
    """a teardrop from its round foot a to its point b: w wide, t thick, up = the direction it is flat against"""
    a, b, up = V(*a), V(*b), V(*up); ax = (b-a)/np.linalg.norm(b-a); L = np.linalg.norm(b-a); s = np.cross(up, ax); s /= np.linalg.norm(s); n = np.cross(ax, s); q = p-a; l = q@ax; u = np.clip(l/L, 0, 1)
    r = np.sqrt(np.clip(np.sin(np.pi*np.clip((u+.18)/1.18, 0, 1)**.62), 0, 1))*(1-u**3*.55)+.02; e = np.sqrt((q@s)**2+((q@n)*w/t)**2+np.maximum(-l, 0)**2+np.maximum(l-L, 0)**2); return (e-w*r)*.62*min(1, t/w*1.6)
def grad(f, v, e=.012): return np.stack([f((v+o)[None])[0]-f((v-o)[None])[0] for o in np.eye(3, dtype=np.float32)*e], 1)
def norm(a): return a/np.maximum(np.linalg.norm(a, axis=1), 1e-6)[:, None]
def build(pieces):
    def solid(p): return np.min([f(p) for f, *_ in pieces.values()], 0)
    def sky(v, n):
        """how open a corner is: the distance to everything else, a little off the surface"""
        o = np.ones(len(v), np.float32)
        for h, k in ((.06, 1.0), (.14, .8), (.30, .55), (.55, .35)): o *= np.clip(1-k*(1-np.clip(solid((v+n*h)[None])[0]/h, 0, 1)), 0, 1)
        return o*(.80+.20*np.clip(n[:, 1]*.6+.5, 0, 1))
    out = []; base = 0
    for name, (f, lo, hi, step, col, st, knit, num) in pieces.items():
        v, t = mesh(f, lo, hi, step); n = norm(grad(f, v)); fn = np.cross(v[t[:, 1]]-v[t[:, 0]], v[t[:, 2]]-v[t[:, 0]]); t = t if (fn*n[t].mean(1)).sum() > 0 else t[:, ::-1]
        rest = [g for k, (g, *_) in pieces.items() if k != name]
        if rest:   # what lies inside another piece is left out
            hid = np.min([g(v[None])[0] for g in rest], 0) < -.05; t = t[(~hid[t]).any(1)]; used = np.unique(t); m = np.full(len(v), -1); m[used] = np.arange(len(used)); v, n, t = v[used], n[used], m[t]
        c, (a, b) = col(v, n), st(v, n); out.append((v, n, sky(v, n), c, np.full(len(v), knit) if np.isscalar(knit) else knit(v, n), a, b, np.full(len(v), num, np.float32), t+base)); base += len(v); print('%-9s' % name, len(v), 'corners', len(t), 'triangles', v.min(0).round(2), v.max(0).round(2))
    return [np.concatenate([o[i] for o in out]) for i in range(9)]
def write(path, *builds):
    """several builds go into one file one after the other; parts tells where each one's triangles are"""
    base = 0; parts = []; k = 0; T = []
    for b in builds: T.append(b[8]+base); base += len(b[0]); parts.append([k, int(b[8].size)]); k += int(b[8].size)
    v, n, ao, c, kn, u, w, j = [np.concatenate([b[i] for b in builds]) for i in range(8)]; t = np.concatenate(T); N = len(v); assert N < 65536
    q = lambda a, ty, m: np.clip(np.round(a*m), np.iinfo(ty).min, np.iinfo(ty).max).astype(ty); head = json.dumps(dict(v=N, i=int(t.size), parts=parts)).encode(); assert len(head) <= 512
    data = head.ljust(512)+np.concatenate([q(v, np.int16, 8192), q(j[:, None], np.int16, 4096)], 1).tobytes()+np.concatenate([q(n, np.int8, 127), q(ao[:, None], np.int8, 127)], 1).tobytes()+np.concatenate([q(c, np.uint8, 255), q(kn[:, None], np.uint8, 255)], 1).tobytes()+np.stack([q(u, np.int16, 256), q(w, np.int16, 256)], 1).tobytes()+t.astype(np.uint16).tobytes()
    open(path, 'wb').write(data); print(os.path.basename(path), len(data)//1024, 'KB', N, 'corners', len(t), 'triangles', parts)
