"""The king's soft parts as distance functions: face, hair, beard, moustache, hands, boots. python king_parts.py out.npz
Head: origin in the middle of the skull, x to his left, y up, z forward. Hand: from the wrist along +x, palm down (-y), thumb to +z. Boot: ankle at the origin, toes along +z."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from sdf import *
def sym(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def spl(pts, n=6):
    p = np.array(pts, float); o = []
    for i in range(len(p)-1):
        a, b, c, d = p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, len(p)-1)]
        for q in range(n): t = q/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def rad(r, n): return np.interp(np.linspace(0, len(r)-1, n), range(len(r)), r)

def face(p, open_=1.):
    q = sym(p); d = ell(q, (0, .5, 0), (10.8, 12.6, 11.2)); d = smin(d, ell(q, (0, -8.5, 2.2), (8.6, 7.4, 8.6)), 5)
    d = smin(d, ell(q, (5.4, -2.6, 8.2), (3.8, 3.2, 3.2)), 3); d = smin(d, cap(p, (0, 5, 10.2), (0, -.4, 12.6), 1.4, 2.0), 2.2); d = smin(d, ell(p, (0, -1.3, 13.2), (3.0, 2.6, 3.0)), 1.6); d = smin(d, ell(q, (2.4, -1.9, 12.1), (1.5, 1.35, 1.6)), 1.0)
    d = smax(d, -ell(q, (4.2, 3.7, 11.4), (3.5, 3.4, 2.6)), 1.6); d = smin(d, ell(q, (4.0, 8.6, 9.0), (4.4, 1.3, 2.0)), 2)
    ear = ell(q, (11.4, .4, -.4), (1.7, 3.5, 2.5)); ear = smax(ear, -ell(q, (12.9, .6, .2), (1.2, 2.3, 1.5)), .8); d = smin(d, ear, 1.2)
    lip = path(q, spl([(0, -10.0, 11.9), (2.0, -9.6, 11.5), (3.9, -8.2, 10.4)]), rad([1.15, 1.0, .5], 13)); d = smin(d, lip, .9); d = smin(d, ell(p, (0, -13.2, 9.2), (3.6, 2.6, 2.6)), 1.6)
    return smax(d, -ell(p, (0, -7.6, 11.6), (3.9, 1.7*open_+.25, 3.2)), .7)
def face_col(v):
    q = sym(v); c = np.broadcast_to(rgb('#f0ab7c'), v.shape); c = mix(c, rgb('#e2825f'), ss(5.5, 0, np.linalg.norm(q-V(6.2, -2.4, 9.6), axis=-1))*.55); c = mix(c, rgb('#e4855c'), ss(3.6, 1, np.linalg.norm(v-V(0, -1.4, 14.2), axis=-1))*.6)
    c = mix(c, rgb('#d2705a'), ss(1.9, .6, path(q, spl([(0, -10.0, 11.9), (2.0, -9.6, 11.5), (3.9, -8.2, 10.4)]), rad([.4, .4, .2], 13)))*.6); ins = ell(v, (0, -7.6, 11.6), (3.6, 1.6, 2.7)); return mix(c, rgb('#451313'), ss(.25, -.25, ins))
def strands(p, f, amp, seed=1):
    """grooves that run along the hair"""
    a = np.arctan2(p[..., 0], p[..., 2]+2); return amp*(np.sin(a*f+1.3*np.sin(p[..., 1]*.45+seed))+.5*np.sin(a*f*2.3+p[..., 1]*.35+seed))
def beard(p):
    q = sym(p); l = spl([(10.6, 3.5, 1.2), (10.9, -3.5, 2.6), (9.4, -10.5, 4.6), (5.6, -16.2, 7.4), (0, -18.2, 8.6)]); d = path(q, l, rad([1.6, 3.2, 4.5, 5.4, 5.8], len(l))); d = smin(d, ell(p, (0, -15.5, 3.5), (8.5, 6.5, 6.5)), 4)
    d = smin(d, cap(q, (2.6, -20.5, 9.3), (.8, -24.0, 9.6), 3.0, .9), 2.4)
    d = smax(d, -ell(p, (0, -8.4, 12.2), (5.6, 5.0, 6)), 1.4); return d+strands(p, 17, .26)
def beard_col(v):
    c = np.broadcast_to(rgb('#54301f'), v.shape); g = ss(-13.5, -19.5, v[..., 1]+1.2*wobble(v, .5, 4)+.10*v[..., 2]*0); c = mix(c, rgb('#a9a3ab'), g*.95); s = strands(v, 17, 1.); return c*(1+.16*np.clip(s, -1, 1))[..., None]
def tache(p):
    q = sym(p); l = spl([(.3, -4.0, 13.7), (3.2, -5.0, 13.6), (7.0, -5.2, 11.6), (10.4, -3.0, 8.4), (12.6, .4, 5.8)]); d = path(q, l, rad([1.7, 2.7, 2.9, 2.0, .35], len(l)), 0, (1, .92)); a = np.arctan2(q[..., 1]+4.6, q[..., 2]-9); return d+.17*np.sin(a*15+q[..., 0]*.5)*ss(0, 2, q[..., 0])
def hair(p):
    d = ell(p, (0, .6, -2.2), (12.1, 12.6, 11.2)); d = smin(d, ell(p, (0, -8.0, -7.4), (9.6, 6.6, 5.4)), 4); q = sym(p); d = smin(d, ell(q, (9.4, -5.6, -4.6), (3.6, 6.2, 4.6)), 3)
    d = smax(d, p[..., 2]-2.6-.0*p[..., 1], 1.5); a = np.arctan2(p[..., 0], -p[..., 2]); return d+.24*np.sin(a*19+.8*np.sin(p[..., 1]*.4))+.12*np.sin(a*41)
def hair_col(v): a = np.arctan2(v[..., 0], -v[..., 2]); return np.broadcast_to(rgb('#54301f'), v.shape)*(1+.14*np.sin(a*19+.8*np.sin(v[..., 1]*.4)))[..., None]
def brow(p): q = sym(p); l = spl([(1.5, 9.4, 11.4), (4.4, 9.5, 11.0), (8.3, 7.4, 8.4)]); return path(q, l, rad([1.0, 1.1, .4], len(l)), 0)+.07*np.sin(q[..., 0]*6)

def hand(kind):
    """fingers: list of joints from the knuckle on"""
    if kind == 'open': F = [[(8.2, .2, 3.6), (12.2, .5, 4.9), (15.4, .4, 5.7)], [(8.8, .5, 1.2), (13.4, .8, 1.6), (17.0, .7, 1.8)], [(8.7, .4, -1.2), (13.0, .7, -1.5), (16.4, .6, -1.7)], [(8.0, .1, -3.5), (11.4, .2, -4.6), (14.0, .1, -5.3)]]; T = [(2.6, -.4, 3.4), (5.2, -.7, 7.0), (7.6, -.6, 9.8)]
    elif kind == 'push': F = [[(8.0, .6, 3.5), (11.6, 1.6, 4.0), (14.4, 3.2, 4.2)], [(8.5, .9, 1.2), (12.6, 2.0, 1.3), (15.6, 3.9, 1.4)], [(8.4, .8, -1.2), (12.3, 1.9, -1.2), (15.1, 3.6, -1.3)], [(7.8, .5, -3.5), (10.8, 1.3, -3.8), (13.1, 2.6, -4.0)]]; T = [(2.6, -.2, 3.4), (5.6, .1, 6.8), (8.6, .9, 8.8)]
    else: F = [[(7.6, .4, z), (10.2, -1.4, z*1.02), (9.4, -4.6, z*1.0), (6.6, -5.2, z*.95)] for z in (3.5, 1.2, -1.2, -3.4)]; T = [(2.8, -1.2, 3.2), (6.0, -3.6, 4.6), (8.6, -5.6, 3.0)]
    R = [2.05, 2.15, 2.05, 1.75]
    def f(p):
        d = rbox(p, (4.2, 0, 0), (4.9, 2.4, 4.9), 2.3); d = smin(d, cap(p, (-3, 0, 0), (2, 0, 0), 3.3, 3.5), 3)
        for j, r in zip(F, R): d = smin(d, path(p, spl(j, 4), rad([r, r*.96, r*.82], len(spl(j, 4))) if len(j) == 3 else rad([r, r, r*.95, r*.85], len(spl(j, 4)))), .8)
        return smin(d, path(p, spl(T, 4), rad([2.7, 2.4, 1.75], len(spl(T, 4)))), 2.2)
    return f
def hand_col(v): c = np.broadcast_to(rgb('#f0ab7c'), v.shape); return mix(c, rgb('#e58a62'), ss(11, 17, np.linalg.norm(v, axis=-1))*.55)
def boot(p):
    d = path(p, spl([(0, -.5, -1.5), (0, -3.4, 1.5), (0, -4.6, 8), (0, -4.6, 13.5)]), rad([6.2, 6.0, 5.4, 5.0], 19), 0, (0, 1.06)); d = smin(d, ell(p, (0, -3.2, -3.6), (5.6, 5.6, 5.2)), 3); d = smax(d, -(p[..., 1]+8.6), 1.2); d = smax(d, p[..., 1]-3.4, 1.)
    sole = rbox(p, (0, -9.2, 5.2), (6.3, 1.1, 12.2), .9); return np.minimum(d, smax(sole, d-1.5, .8))
def boot_col(v): c = np.broadcast_to(rgb('#7c2f22'), v.shape); return mix(c, rgb('#4c1c14'), ss(-7.9, -8.5, v[..., 1]))
if __name__ == '__main__':
    o = {}; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
    def add(n, f, lo, hi, st, col): v, t = mesh(f, lo, hi, st*k); o[n+'_v'] = v; o[n+'_f'] = t; o[n+'_c'] = np.clip(col(v), 0, 1).astype(np.float32); print(n, len(v))
    add('face', face, (-15, -19, -13), (15, 15, 18), .36, face_col); add('shut', lambda p: face(p, .25), (-15, -19, -13), (15, 15, 18), .36, face_col)
    add('beard', beard, (-17, -28, -6), (17, 7, 17), .36, beard_col); add('tache', tache, (-15, -10, 2), (15, 3, 19), .33, lambda v: np.broadcast_to(rgb('#5d3422'), v.shape)*(1+.14*np.sin(np.arctan2(v[..., 1]+4.6, v[..., 2]-9)*15+np.abs(v[..., 0])*.5))[..., None])
    add('hair', hair, (-15, -18, -16), (15, 15, 6), .38, hair_col); add('brow', brow, (-11, 4, 5), (11, 12, 15), .3, lambda v: np.broadcast_to(rgb('#4a2718'), v.shape))
    for n in ('open', 'push', 'grip'): add('hand_'+n, hand(n), (-7, -9, -8), (20, 8, 13), .36, hand_col)
    add('boot', boot, (-9, -12, -12), (9, 6, 21), .42, boot_col); np.savez_compressed(sys.argv[1], **o)
