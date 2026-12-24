"""The soft shapes of the bridge with the two barrels: coats, beards, bellies, fists. Ordinary Python with scikit-image (not Blender):  python keg_soft.py <out folder> [name ...]
Writes one .npz per piece (corners and triangles; x right, y up, z towards the one who looks him in the face). keg.py puts the pieces together. Lengths are the game's: an archer is .84 high, a knight .95, the king 2.9, the big giant 3.9."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sdf import *
R = lambda *a: np.linalg.multi_dot([rot(ax, np.radians(d)) for ax, d in a]) if len(a) > 1 else rot(a[0][0], np.radians(a[0][1]))
def flip(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def many(k, *d):
    o = d[0]
    for e in d[1:]: o = smin(o, e, k)
    return o
# ---- the archer: a hunched coat with a wide cowl, the right elbow (-x) out, both hands before the chin
def archer_top(p):
    body = cap(p, (0, .34, 0), (0, .50, .0), .082, .104); cowl = ell(p, (.010, .560, -.012), (.142, .096, .128), R(('z', 16))); hood = ell(p, (0, .655, .0), (.088, .080, .092))
    r = path(p, [(-.080, .585, .0), (-.118, .498, .010), (-.070, .425, -.040), (-.040, .470, -.030)], [.056, .052, .040, .030], .02); l = path(p, [(.090, .560, .03), (.108, .490, .080), (-.02, .530, .165)], [.056, .048, .036], .02); h = cap(p, (-.100, .560, .05), (-.085, .590, .140), .046, .036)
    return many(.014, smin(body, hood, .045), cowl, r, l, h)
# ---- the red man: a bullet of a head sunk into a round mantle, two short arms, a coat that ends above the knees
def foe_top(p):
    q = flip(p); head = many(.05, ell(p, (0, .665, .012), (.128, .165, .132)), cap(p, (0, .78, .0), (0, .845, -.006), .050, .010)); mantle = many(.05, ell(p, (0, .505, -.005), (.190, .105, .150)), cap(p, (0, .375, 0), (0, .47, 0), .140, .150)); arm = path(q, [(.170, .51, .0), (.212, .415, .03), (.190, .335, .085)], [.066, .056, .048], .02)
    d = many(.020, mantle, head, arm); slit = rbox(p, (0, .635, .135), (.078, .0085, .035), .006); return smax(d, -slit, .008)
def foe_leg(p): return smin(cap(p, (0, .02, 0), (0, -.235, 0), .076, .058), ell(p, (0, -.278, .030), (.064, .044, .094)), .03)
# ---- the king, 2.9 high with his crown
def king_face(p):
    q = flip(p); d = ell(p, (0, 2.42, .10), (.185, .235, .20)); d = smin(d, cap(q, (.02, 2.478, .282), (.130, 2.492, .240), .030, .024), .04); d = smin(d, cap(p, (0, 2.462, .292), (0, 2.385, .332), .020, .034), .03); return smin(d, ell(q, (.095, 2.375, .222), (.070, .055, .060)), .05)
def king_hair(p):
    q = flip(p); egg = many(.10, ell(p, (0, 2.075, .315), (.168, .215, .152)), ell(p, (0, 2.255, .23), (.150, .100, .130)))
    tash = path(q, [(.012, 2.335, .345), (.085, 2.305, .350), (.155, 2.235, .315), (.205, 2.255, .275)], [.034, .046, .036, .010], .03); side = path(q, [(.165, 2.55, .06), (.215, 2.42, .09), (.232, 2.28, .13), (.205, 2.13, .18), (.245, 2.045, .19)], [.055, .076, .078, .052, .012], .04)
    d = many(.045, egg, tash, side, ell(p, (0, 2.42, -.06), (.200, .240, .170))); brow = cap(q, (.030, 2.492, .305), (.140, 2.530, .250), .019, .010)
    return np.minimum(d+.0045*np.sin(60*np.abs(p[..., 0])+14*p[..., 1]), brow)
def king_shawl(p):
    x, y = p[..., 0], p[..., 1]; d = many(.15, ell(p, (0, 2.15, .04), (.305, .125, .285)), ell(p, (.42, 2.00, .0), (.42, .245, .365)), ell(p, (.10, 1.88, .17), (.47, .245, .295)), ell(p, (-.25, 2.00, .07), (.27, .185, .29)), ell(p, (.55, 1.82, .02), (.30, .24, .32)))
    rim = np.interp(x, [-.60, -.35, -.10, .15, .40, .65, .90], [1.98, 1.87, 1.68, 1.615, 1.61, 1.66, 1.75]); d = d+.011*np.sin(20*(y+.42*x)+3*x)*ss(2.2, 1.95, y)
    d = smax(d, rim-y, .03); return smax(d, -ell(p, (0, 2.36, .12), (.215, .30, .225)), .03)
# ---- the horned giant, 3.7 high; he leans forward with his head before his shoulders
def ogre_skin(p):
    q = flip(p); d = many(.22, ell(p, (0, 1.92, .16), (.735, .70, .655)), ell(p, (0, 2.50, .02), (.80, .52, .50)), ell(q, (.74, 2.66, -.02), (.35, .33, .35)), ell(p, (0, 2.84, .18), (.33, .27, .30)))
    d = smin(d, ell(q, (.27, 2.45, .40), (.33, .215, .165)), .09); return smax(d, -ell(p, (0, 1.735, .80), (.045, .040, .07)), .04)
def ogre_mantle(p):
    q = flip(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; d = many(.18, ell(q, (.68, 2.74, -.03), (.50, .43, .49)), ell(p, (0, 2.84, -.28), (.74, .38, .42)), path(q, [(.60, 2.86, .26), (.53, 2.58, .45), (.47, 2.36, .50)], [.22, .20, .13], .08), ell(p, (0, 2.35, -.38), (.62, .60, .26)))
    a = np.arctan2(x-.45, z+.1); t = y*3.6+.34*np.abs(np.sin(a*4.5+np.floor(y*3.6)*1.57)); row = t % 1; d = d-.105*(1-row)**1.3*ss(3.16, 2.9, y)+.040+.016*np.sin(a*26+y*6)*ss(3.16, 2.9, y)
    d = smax(d, -many(.1, ell(p, (0, 2.42, .70), (.40, .62, .40)), ell(p, (0, 3.02, .55), (.30, .36, .42))), .05); return smax(d, 2.20-y-.10*np.abs(np.sin(a*4)), .03)
def ogre_face(p):
    q = flip(p); d = ell(p, (0, 3.02, .50), (.245, .275, .235)); d = smin(d, cap(q, (.02, 3.095, .725), (.17, 3.105, .660), .040, .034), .05); d = smin(d, ell(p, (0, 3.005, .765), (.062, .072, .070)), .05); return smin(d, ell(q, (.125, 2.965, .665), (.088, .075, .075)), .06)
def ogre_beard(p):
    q = flip(p); d = many(.06, ell(p, (0, 2.80, .63), (.255, .235, .165)), path(p, [(0, 2.80, .70), (0, 2.58, .74), (.01, 2.42, .72)], [.165, .110, .018], .04), path(q, [(.14, 2.86, .64), (.185, 2.67, .69), (.215, 2.52, .67)], [.110, .078, .014], .04), path(q, [(.225, 3.10, .52), (.255, 2.95, .56), (.235, 2.80, .60)], [.045, .070, .090], .04))
    d = smin(d, path(q, [(.015, 2.935, .790), (.105, 2.915, .775), (.190, 2.825, .720), (.225, 2.755, .690)], [.046, .052, .036, .010], .03), .02); return smax(d+.0085*np.sin(42*q[..., 0]+9*p[..., 1]), -ell(p, (0, 2.868, .815), (.075, .020, .06)), .015)
def ogre_upper(p): return many(.10, cap(p, (0, .02, 0), (0, -.62, 0), .265, .180), ell(p, (0, -.26, .06), (.232, .28, .220)))
def ogre_fore(p): return many(.10, cap(p, (0, .02, 0), (0, -.60, 0), .205, .165), ell(p, (0, -.20, .0), (.245, .28, .235)))
def ogre_thigh(p):
    a = np.arctan2(p[..., 0], p[..., 2]); d = many(.10, cap(p, (0, .08, 0), (0, -.36, .02), .365, .355), ell(p, (0, -.46, .03), (.355, .13, .345))); return d-.014*np.sin(a*7+p[..., 1]*4)*ss(.1, -.4, p[..., 1])
def ogre_shin(p): return many(.09, cap(p, (0, .05, 0), (0, -.44, 0), .235, .215), ell(p, (0, -.585, .15), (.245, .135, .375)))
def skull(p):
    q = flip(p); d = many(.10, ell(p, (0, 0, 0), (.270, .245, .300)), cap(p, (0, -.075, .20), (0, -.175, .46), .155, .100), cap(q, (.10, .06, .235), (.215, .03, .150), .055, .05)); d = smax(d, -ell(q, (.125, -.035, .285), (.078, .066, .115)), .03); return smax(d, -ell(q, (.034, -.130, .560), (.026, .040, .055)), .02)
from blobs import hand
PIECES = dict(archer_top=(archer_top, (-.26, .22, -.18), (.24, .76, .22), .0075), foe_top=(foe_top, (-.30, .12, -.20), (.30, .88, .20), .0080), foe_leg=(foe_leg, (-.1, -.34, -.1), (.1, .11, .15), .0080),
    king_face=(king_face, (-.24, 2.14, -.14), (.24, 2.70, .40), .0105), king_hair=(king_hair, (-.32, 1.80, -.28), (.32, 2.72, .52), .0105), king_shawl=(king_shawl, (-.60, 1.50, -.46), (.95, 2.34, .54), .015),
    ogre_skin=(ogre_skin, (-1.16, 1.14, -.56), (1.16, 3.18, .90), .026), ogre_mantle=(ogre_mantle, (-1.30, 1.90, -.84), (1.30, 3.36, .84), .022), ogre_face=(ogre_face, (-.30, 2.68, .20), (.30, 3.34, .88), .013), ogre_beard=(ogre_beard, (-.36, 2.34, .36), (.36, 3.20, .90), .013), ogre_upper=(ogre_upper, (-.36, -.90, -.36), (.36, .36, .36), .022), ogre_fore=(ogre_fore, (-.30, -.84, -.30), (.30, .30, .30), .020),
    ogre_thigh=(ogre_thigh, (-.46, -.70, -.46), (.46, .52, .46), .024), ogre_shin=(ogre_shin, (-.32, -.76, -.32), (.32, .34, .58), .020), skull=(skull, (-.34, -.36, -.36), (.34, .30, .62), .015), fist=(hand, (-.26, -.36, -.24), (.24, .10, .28), .013))
if __name__ == '__main__':
    out, *names = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    for n in names or PIECES: f, lo, hi, s = PIECES[n]; v, t = mesh(f, lo, hi, s); np.savez('%s/%s.npz' % (out, n), v=v, t=t); print(n, len(v), 'corners', v.min(0).round(3), v.max(0).round(3))
