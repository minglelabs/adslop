"""The serpent's head for the opening, where it is seen from its side (the game itself shows it from above: serpent_head.py). Same axes: x to the snout, y up, z to its left. python serpent_side.py out.npz [step]"""
from serpent_head import *
def row(a, b, n): return np.interp(np.linspace(0, len(b)-1, n), range(len(b)), b)
CREST = curve([(45, 20, 11), (30, 32, 15), (9, 37, 20), (-18, 35, 27), (-44, 29, 35), (-70, 22, 41), (-94, 15, 45), (-112, 10, 47)]); CREST_R = row(0, [4.2, 5.8, 6.6, 6.8, 6.2, 5., 3.2, .7], len(CREST))
KEEL = curve([(12, 12, 25), (-14, 8, 33), (-38, 6, 40), (-62, 7.5, 44), (-86, 9, 46), (-111, 9.6, 47)]); KEEL_R = row(0, [9, 8, 6.6, 5., 3.2, .7], len(KEEL))          # the lower edge of the horn's blade
CHEEK2 = curve([(18, -17, 25), (-6, -19, 33), (-28, -17, 41), (-54, -13, 50)]); CHEEK2_R = row(0, [13, 13, 9, .6], len(CHEEK2))
BROW = curve([(46, 21, 12), (38, 23, 18), (26, 20, 25), (9, 17, 31)]); BROW_R = np.linspace(5.4, 6.8, len(BROW))
def lip(x): return np.where(x > 36, -12-(63-x)*.70, -30.9-(36-x)*.30)
def side(p, parts=False):
    q = sym(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]
    d = smin(ell(q, (-6, 1, 0), (46, 34, 33)), ell(q, (36, 0, 0), (31, 25, 23)), 22); d = smin(d, ell(q, (55, 8, 0), (14.5, 15, 15.5)), 9)
    crest = path(q, CREST, CREST_R); blade = path(q, KEEL, KEEL_R); t = np.linspace(.10, .985, 30); a, b, r = along(CREST, t), along(KEEL, t), np.interp(t, np.linspace(0, 1, len(KEEL)), KEEL_R)
    for u, v, w in zip(a, b, r): blade = smin(blade, cap(q, tuple(u), tuple(v), w*.86, w), 5.)
    d = smin(d, smin(crest, blade, 5), 9)
    cheek = path(q, CHEEK2, CHEEK2_R); d = smin(d, cheek, 13)
    d = smax(d, -ell(q, (-88, -2, 0), (56, 33, 31)), 4)                                                # hollow behind, for the neck
    d = smax(d, -ell(q, (-84, -5.5, 62), (46, 10.5, 60), rot('z', -.03)), 3.)                          # the bay between the horn and the cheek's thorn
    d = smax(d, -ell(q, (-10, 47, 0), (66, 19, 14)), 7)                                                 # the valley between the crests
    d = smax(d, -ell(q, (37, 0, 25), (10.5, 14.5, 10)), 4.5); d = smin(d, path(q, BROW, BROW_R), 4.2)      # eye socket and brow
    d = smin(d, path(q, curve([(53, 18, 9), (54.5, 9, 15), (50, -2, 18)]), np.linspace(3., 2., 11)), 3.5)                  # the fold behind the nostril
    d = smax(d, -ell(q, (66.5, 8.5, 9), (4.8, 5.6, 2.0), rot('x', .35)), 1.4)                                # nostrils
    d = smax(d, -(y-lip(x)), 4.); d = d+.6*wobble(p, .17, 3)*ss(28, -20, x)+.42*wobble(p, .42, 5)*ss(48, 10, x)
    return (d, crest, cheek) if parts else d
def jaw2(p):
    q = sym(p); x, y = q[..., 0], q[..., 1]; d = ell(q, (40, -24, 0), (19, 11, 13), rot('z', -.56)); d = smin(d, ell(q, (6, -30, 0), (30, 10, 19), rot('z', -.12)), 12); return smax(d, y-lip(x)-.4, 1.6)
def colour2(p):
    q = sym(p); d, crest, cheek = side(p, True); x, y = p[..., 0], p[..., 1]; g, l, o, u, k = rgb('#5b9a1a'), rgb('#7fb92a'), rgb('#b9a52c'), rgb('#7f8f20'), rgb('#38700f')
    c = mix(np.broadcast_to(g, p.shape), l, ss(-20, 26, y)*.7+.25*wobble(p, .06, 12)); c = mix(c, o, crestline(q, CREST, 6.)*.85); c = mix(c, o, ss(-84, -108, x)*.75); c = mix(c, o, ss(-30, -50, x)*ss(2, -8, y)*.85); c = mix(c, o, crestline(q, KEEL[14:], 5.)*.5)
    c = mix(c, o, ss(3.6, 0, path(q, BROW, BROW_R))*ss(8, 40, x)*.5); c = mix(c, o, ss(48, 62, x)*.42); c = mix(c, o, ss(5, 0, np.abs(y-lip(x)-3))*ss(-4, 20, x)*.45); c = mix(c, u, ss(-8, -30, y)*.75); c = mix(c, k, ss(13, 3, np.linalg.norm((q-np.array((37, 2, 25)))*np.array((1, .75, 1)), axis=-1)-6)*.6)
    return c*(1+.07*wobble(p, .35, 9))[..., None]
def crestline(q, line, w):
    """1 along the upper edge of a row of points, 0 a few units beside it"""
    e = np.full(q.shape[:-1], 1e9)
    for a, b in zip(line[:-1], line[1:]): v = b-a; t = np.clip(((q-a)@v)/(v@v), 0, 1); e = np.minimum(e, np.linalg.norm(q-a-t[..., None]*v-np.array((0, 5.5, 2)), axis=-1))
    return ss(w+4, w*.3, e)
if __name__ == '__main__':
    st = float(sys.argv[2]) if len(sys.argv) > 2 else 1.1; o = {}
    v, f = mesh(side, (-116, -52, -60), (74, 52, 60), st); o.update(head_v=v, head_f=f, head_c=colour2(v)); v, f = mesh(jaw2, (-40, -52, -34), (62, -8, 34), st); c = colour2(v); in_ = ss(-1.4, -.2, v[:, 1]-lip(v[:, 0])+.9)*ss(13, 9, np.abs(v[:, 2])); o.update(jaw_v=v, jaw_f=f, jaw_c=mix(c, rgb('#3a1410'), in_))
    T, J = [], []
    for x, z in ((56, 6), (50, 11)):
        for s in (1, -1): T.append(cone((x, lip(np.array(x))+3, z*s), (x+.3, lip(np.array(x))-1.2, z*s*.94), 1.1)); J.append(cone((x-3, lip(np.array(x-3))-4, z*s*.9), (x-2.7, lip(np.array(x-3))+1.8, z*s*.9), 1.3))
    def join(L):
        n = 0; V_, F_ = [], []
        for v, f in L: V_.append(v); F_.append(f+n); n += len(v)
        return np.concatenate(V_), np.concatenate(F_)
    a, b = join(T), join(J); o.update(teeth_v=a[0], teeth_f=a[1], under_v=b[0], under_f=b[1], eye=np.array((38, .5, 18., 9.8))); np.savez_compressed(sys.argv[1], **o); print({k: a.shape for k, a in o.items()})
