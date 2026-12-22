"""Soft shapes as distance functions, meshed with marching cubes. Runs in ordinary Python (numpy, scikit-image), writes .npz for Blender."""
import numpy as np
from skimage.measure import marching_cubes
V = lambda *a: np.array(a, np.float32)
def ell(p, c, r, m=None):
    q = p-V(*c)
    if m is not None: q = q@np.asarray(m, np.float32)          # columns of m: the ellipsoid's own axes
    r = V(*r); k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/(r*r), axis=-1); return k0*(k0-1)/np.maximum(k1, 1e-6)
def cap(p, a, b, ra, rb=None, flat=None):
    """a round bar from a to b with a radius at each end; flat = (axis, factor) makes it wider along one axis"""
    rb = ra if rb is None else rb; a, b = V(*a), V(*b); q = p
    if flat: s = np.ones(3, np.float32); s[flat[0]] = 1/flat[1]; q = p*s; a = a*s; b = b*s
    d = b-a; k = np.clip(((q-a)@d)/max(d@d, 1e-9), 0, 1); return np.linalg.norm(q-a-k[..., None]*d, axis=-1)-(ra+(rb-ra)*k)
def path(p, pts, rs, k=0., flat=None):
    """bars through several points"""
    d = None
    for i in range(len(pts)-1): e = cap(p, pts[i], pts[i+1], rs[i], rs[i+1], flat); d = e if d is None else (np.minimum(d, e) if not k else smin(d, e, k))
    return d
def rbox(p, c, h, r, m=None):
    q = p-V(*c)
    if m is not None: q = q@np.asarray(m, np.float32)
    q = np.abs(q)-V(*h)+r; return np.linalg.norm(np.maximum(q, 0), axis=-1)+np.minimum(q.max(-1), 0)-r
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def smax(a, b, k): return -smin(-a, -b, k)
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def rot(ax, a):
    c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax], np.float32)
def mesh(f, lo, hi, step):
    """f(points) -> distance. Works slab by slab so a fine grid fits in memory"""
    ax = [np.arange(l, h+step, step, np.float32) for l, h in zip(lo, hi)]; F = np.empty([len(a) for a in ax], np.float32)
    for i in range(0, len(ax[0]), 24): F[i:i+24] = f(np.stack(np.meshgrid(ax[0][i:i+24], ax[1], ax[2], indexing='ij'), -1))
    v, t, n, _ = marching_cubes(F, 0, spacing=(step,)*3); v = v+np.array(lo, np.float32)
    # two short steps onto the true surface take away the grid's ripples
    for _ in range(2):
        e = step*.5; d = f(v[None])[0]; g = np.stack([f((v+o)[None])[0]-f((v-o)[None])[0] for o in np.eye(3, dtype=np.float32)*e], 1)/(2*e); v = v-g*(d/np.maximum((g*g).sum(1), .2))[:, None]
    return v.astype(np.float32), t[:, ::-1].astype(np.int32)
def mix(a, b, k): return a+(b-a)*np.clip(k, 0, 1)[..., None]
def rgb(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def wobble(p, f, seed=0):
    """cheap smooth noise from a few sines, about -1..1"""
    r = np.random.default_rng(seed); o = 0
    for i in range(6): k = r.normal(size=3); k *= f*(1+i*.35)/np.linalg.norm(k); o = o+np.sin(p@k.astype(np.float32)+r.uniform(0, 6.28))/(1+i*.35)
    return o/3.2
