"""The serpent's head for the opening, where it is seen from its side (the game itself shows it from above: serpent_head.py). Same axes: x to the snout, y up, z to its left. python serpent_side.py out.npz [step]"""
from serpent_head import *
CREST = curve([(42, 24, 11), (27, 33, 16), (8, 36, 21), (-18, 32, 28), (-44, 23, 36), (-66, 16, 42), (-86, 11, 46), (-100, 8, 48)]); CREST_R = np.interp(np.linspace(0, 7, len(CREST)), range(8), [3.6, 5.2, 6.4, 7.4, 7.2, 5.4, 3., .5])
CHEEK2 = curve([(14, -16, 26), (-8, -18, 33), (-28, -15, 41), (-54, -12, 51)]); CHEEK2_R = np.interp(np.linspace(0, 3, len(CHEEK2)), range(4), [13, 13, 9, .5])
BROW = curve([(46, 15, 14), (37, 19, 20.5), (24, 21, 26.5), (8, 19, 31)]); BROW_R = np.linspace(4.4, 6.6, len(BROW))
def lip(x): return -21-(58-x)*.27-np.maximum(30-x, 0)*.42
def side(p, parts=False):
    q = sym(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]
    d = smin(ell(q, (-6, 2, 0), (46, 35, 34)), ell(q, (36, 0, 0), (32, 24, 23)), 22); d = smin(d, ell(q, (56, 9, 0), (14, 14, 15)), 10)
    crest = path(q, CREST, CREST_R, flat=(1, 1.55)); flap = path(q, curve([(-4, 14, 24), (-26, 9, 32), (-44, 9, 38)]), np.linspace(13, 6, 11), flat=(1, 1.5)); d = smin(d, smin(crest, flap, 9), 13)
    cheek = path(q, CHEEK2, CHEEK2_R); d = smin(d, cheek, 14)
    d = smax(d, -ell(q, (-84, -2, 0), (50, 31, 30)), 4)                                                # hollow behind, for the neck
    d = smax(d, -ell(q, (-82, -5, 52), (40, 8, 30), rot('z', -.05)), 3.5)                          # the bay between the crest and the cheek's thorn
    d = smax(d, -ell(q, (-4, 46, 0), (60, 15, 13)), 9)                                                 # the valley between the crests
    d = smax(d, -ell(q, (32, 1, 27), (11, 13.5, 10)), 5); d = smin(d, path(q, BROW, BROW_R), 10)      # eye socket and brow
    d = smin(d, path(q, curve([(50, 17, 9), (53.5, 10, 14), (50, 2, 18)]), np.linspace(2.6, 1.8, 11)), 4.5)                  # the fold behind the nostril
    d = smax(d, -ell(q, (65.5, 9.5, 9), (4.6, 5.2, 2.0), rot('x', .35)), 1.6)                                # nostrils
    d = smax(d, -(y-lip(x)), 4.5); d = d+.55*wobble(p, .17, 3)*ss(28, -20, x)+.22*wobble(p, .5, 5)
    return (d, crest, cheek) if parts else d
def jaw2(p):
    q = sym(p); x, y = q[..., 0], q[..., 1]; m = rot('z', -.25); d = ell(q, (24, -30, 0), (32, 9, 20), m); d = smin(d, ell(q, (-8, -27, 0), (28, 15, 28)), 16); return smax(d, y+22.5+(58-x)*.27, 3)
def colour2(p):
    q = sym(p); d, crest, cheek = side(p, True); x, y = p[..., 0], p[..., 1]; g, l, o, u, k = rgb('#5fa61c'), rgb('#86c42e'), rgb('#b7a52a'), rgb('#7d9420'), rgb('#3f7a14')
    c = mix(np.broadcast_to(g, p.shape), l, ss(-16, 30, y)*.85+.2*wobble(p, .06, 12)); c = mix(c, o, ss(-60, -92, x)*.75); c = mix(c, o, ss(-34, -52, x)*ss(2, -8, y)*.85)
    e = np.full(p.shape[:-1], 1e9)
    for a, b in zip(CREST[4:-1], CREST[5:]): w = b-a; t = np.clip(((q-a)@w)/(w@w), 0, 1); e = np.minimum(e, np.linalg.norm(q-a-t[..., None]*w-np.array((0, 6.5, 2)), axis=-1))
    c = mix(c, o, ss(9, 2, e)*.5); c = mix(c, o, ss(3.2, 0, path(q, BROW, BROW_R))*.10); c = mix(c, u, ss(-10, -36, y)*.7); c = mix(c, o, ss(56, 72, x)*.22); c = mix(c, k, ss(14, 4, np.linalg.norm(q-np.array((33, 3, 26)), axis=-1)-6)*.55)
    return c*(1+.06*wobble(p, .35, 9))[..., None]
if __name__ == '__main__':
    st = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1; o = {}
    v, f = mesh(side, (-106, -52, -60), (74, 52, 60), st); o.update(head_v=v, head_f=f, head_c=colour2(v)); v, f = mesh(jaw2, (-44, -50, -34), (60, -14, 34), st); c = colour2(v); in_ = ss(-2.5, -.5, v[:, 1]+22.5+(58-v[:, 0])*.27); o.update(jaw_v=v, jaw_f=f, jaw_c=mix(c, rgb('#3a1410'), in_))
    T, J = [], []
    for x, z in ((60, 5), (56, 11), (48, 16), (39, 19)):
        for s in (1, -1): T.append(cone((x, lip(x)+3, z*s), (x+.5, lip(x)-2.6, z*s*.94), 1.0)); J.append(cone((x-5, lip(x-5)-4, z*s*.86), (x-4.6, lip(x-5)+2.4, z*s*.86), 1.1))
    def join(L):
        n = 0; V_, F_ = [], []
        for v, f in L: V_.append(v); F_.append(f+n); n += len(v)
        return np.concatenate(V_), np.concatenate(F_)
    a, b = join(T), join(J); o.update(teeth_v=a[0], teeth_f=a[1], under_v=b[0], under_f=b[1], eye=np.array((31, 1.5, 20.5, 10.8))); np.savez_compressed(sys.argv[1], **o); print({k: a.shape for k, a in o.items()})
