"""The soft shapes of the tenth map: the three boys who wait on the bomb, in the pot and on the golden box, the octopus and the dragon the cannon flies over, the head of the skeleton's axe.
Ordinary Python with scikit-image (not Blender):  python rift_soft.py <out folder> [name ...]     Writes one .npz per piece (corners and triangles, the game's axes: x right, y up, z towards the player); rift.py puts them together.
A boy is 1 high with his hair, the octopus 2.3, the axe has the lengths of the first road."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sdf import *
from bones import flip, curve, tapes, poly, save
# ---- the boys: one body, three pairs of arms. Head and hair are one piece: the hair runs over the head like a flame and ends in a tip on the picture's right
def im_head(p):
    q = flip(p); d = smin(ell(p, (0, .665, 0), (.216, .192, .196)), ell(p, (0, .620, .018), (.192, .146, .180)), .05); d = smin(d, ell(q, (.218, .628, -.012), (.046, .054, .034)), .022)
    return smin(d, path(p, curve([(-.120, .782, -.030), (-.020, .850, -.030), (.075, .890, -.028), (.135, .945, -.026), (.172, 1.005, -.024)], 12), tapes([.085, .100, .085, .046, .006], 12), .02), .05)
def im_body(p): return smin(smin(ell(p, (0, .345, 0), (.114, .132, .096)), ell(p, (0, .262, .002), (.108, .072, .092)), .04), cap(p, (0, .40, 0), (0, .50, 0), .066, .060), .04)
def im_leg(p): return smax(smin(cap(p, (0, .03, 0), (0, -.150, 0), .055, .050), ell(p, (0, -.186, .020), (.058, .046, .080)), .03), -p[..., 1]-.224, .012)
def im_box(p): return smin(cap(p, (0, 0, 0), (.095, -.045, .030), .037, .032), ell(p, (.168, -.052, .050), (.092, .090, .092)), .018)          # a fist like a boxing glove
def im_hang(p): return smin(cap(p, (0, 0, 0), (.046, -.140, .004), .041, .036), ell(p, (.056, -.176, .010), (.043, .050, .044)), .02)
def im_wide(p):
    d = smin(cap(p, (0, 0, 0), (.125, -.012, .010), .038, .029), ell(p, (.158, -.004, .014), (.040, .037, .024)), .02)
    for x, y, l in ((.62, .78, .070), (.92, .40, .078), (1, -.05, .074), (.80, -.50, .060)): n = np.hypot(x, y); d = smin(d, cap(p, (.170, .000, .014), (.170+x/n*l, y/n*l, .018), .0165, .0125), .010)
    return d
# ---- the octopus: a hood like a bell with a wavy rim, a round dark face under it
def oc_hood(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; a = np.arctan2(x, z); w = (.060*np.cos(5*a+.9)+.035*np.cos(3*a-.6))*ss(1.35, .70, y); u = y-w
    r = np.interp(u, [.50, .60, .70, .80, .92, 1.10, 1.32, 1.56, 1.80, 2.02, 2.18, 2.27, 2.30], [.82, .98, 1.045, 1.040, .975, .865, .735, .610, .495, .385, .275, .150, 0]); return smax((np.hypot(x, z)-r)*.78, .60-u, .12)
def oc_face(p): return smax(ell(p, (0, .50, .03), (.835, .68, .795)), -p[..., 1]-.02, .05)
def oc_lip(p):          # the mouth: a short horn that opens forward
    q = p@rot('x', .30); r = np.hypot(q[..., 0], q[..., 1]); z = q[..., 2]; R_ = np.interp(z, [-.05, .05, .18, .26, .30], [.20, .150, .135, .175, .185]); return smax(smax(r-R_, z-.30, .05), -(np.hypot(r, (z-.34)*.8)-.110), .05)
# ---- the green dragon the cannon flies over, seen from close by: a big round head with a short snout and a wide smile, plump leaves for a crest, a small fat body. 1.9 high; the head turns on (0, 1.0, .02), the jaw on (0, .12, -.10) in the head
def smile(z): return .135+.10*ss(.42, -.10, z)
def di_head(p):
    q = flip(p); z = p[..., 2]; d = smin(ell(p, (0, .46, -.02), (.52, .42, .48)), ell(p, (0, .30, .35), (.45, .25, .38)), .18); d = smin(d, ell(q, (.34, .30, .10), (.17, .17, .25)), .08)
    d = smin(d, cap(q, (.205, .580, .375), (.440, .672, .150), .036, .050), .05); d = smax(d, -ell(q, (.105, .455, .665), (.028, .022, .040)), .02); return smax(d, smile(z)-p[..., 1], .05)
def di_jaw(p):
    z = p[..., 2]; d = smin(ell(p, (0, .19, .32), (.445, .28, .40)), ell(p, (0, .21, .02), (.43, .29, .36)), .10); d = smax(d, p[..., 1]-smile(z)-.012, .05); return smax(d, -ell(p, (0, .19, .31), (.355, .15, .33)), .04)
def di_leaf(p, a, m, b, r): return path(p, curve([a, m, b], 10), tapes([r*.86, r*1.04, r*.82, .012], 10), .02, (0, .56))
def di_crest(p): return np.minimum(di_leaf(p, (0, .72, .12), (0, .99, -.07), (0, 1.24, -.42), .200), di_leaf(p, (0, .56, -.34), (0, .74, -.58), (0, .92, -.92), .150))
def di_back(p): return np.minimum(di_leaf(p, (0, .92, -.20), (0, 1.02, -.40), (0, 1.08, -.66), .105), di_leaf(p, (0, .52, -.40), (0, .62, -.58), (0, .70, -.82), .095))
def di_body(p):
    q = flip(p); d = smin(ell(p, (0, .47, -.04), (.42, .42, .38)), ell(p, (0, .86, .0), (.32, .28, .30)), .16); d = smin(d, path(p, curve([(0, .36, -.26), (0, .24, -.56), (0, .29, -.84), (0, .47, -1.02)], 10), tapes([.26, .19, .115, .03], 10), .05), .12); return smin(d, ell(q, (.28, .28, .02), (.22, .25, .25)), .09)
def di_belly(p): return smax(ell(p, (0, .52, .055), (.335, .40, .340)), .07-p[..., 2], .04)
def di_arm(p): return smin(cap(p, (0, .02, 0), (0, -.25, .05), .135, .108), ell(p, (0, -.335, .085), (.122, .100, .122)), .06)
def di_leg(p): return smax(smin(cap(p, (0, .06, 0), (0, -.16, .01), .205, .160), ell(p, (0, -.225, .090), (.180, .085, .235)), .08), -p[..., 1]-.285, .02)
def di_claw(p):
    d = None
    for x in (-.082, 0, .082): e = path(p, [(x, 0, 0), (x*1.12, -.030, .085)], [.046, .022]); d = e if d is None else np.minimum(d, e)
    return d
# ---- the head of the axe: x = towards its edge, y = along the stick. Flat on top, its beard drawn far down to a point
AXE = [(-.25, 2.60), (-.12, 2.96), (.28, 3.00), (.92, 2.60), (1.36, 2.06), (1.50, 1.46), (1.37, .94), (1.50, .32), (1.31, .10), (1.03, .56), (.74, 1.10), (.40, 1.50), (.10, 1.64), (-.25, 1.68)]
def ax_blade(p):
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; n = np.sin(x*6.3+y*2.9)*np.sin(y*5.1-x*2.3)*.5+np.sin(x*12+z*9)*np.sin(y*10.7+1.7)*.3; th = .30-.262*ss(.05, 1.30, x+.10*np.sin(y*3.7)); chip = np.minimum(np.hypot(x-1.50, y-1.72)-.10, np.hypot(x-1.42, y-.66)-.08)
    return smax(smax(poly(p, AXE)+n*.024, np.abs(z)-th-n*.034, .06), -chip, .05)
# ---- what the skeleton has below his ribs (on this road he is seen down to the hips): five vertebrae, 0 .. 1.25 high, and a pelvis with two wings, open in front
def sk_loin(p):
    q = flip(p); k = np.clip(np.floor(p[..., 1]/.25), 0, 4); v = p[..., 1]-(k+.5)*.25; r = np.hypot(p[..., 0], p[..., 2]*1.12); q = np.stack([q[..., 0], v, p[..., 2]], -1)
    d = smin(smax((r-.185-.050*np.clip(np.abs(v)/.10, 0, 1.2)**2)*.8, np.abs(v)-.106, .025), smax(smax(r-.165, -p[..., 1], .02), p[..., 1]-1.25, .02), .015)
    d = smin(d, cap(q, (.10, .0, -.15), (.43, .055, -.21), .062, .026), .04); return smin(d, path(p*[1, 0, 1]+np.stack([0*v, v, 0*v], -1), [(0, .02, -.16), (0, -.02, -.36), (0, -.07, -.52)], [.075, .050, .035], .04), .04)
def sk_hips(p):
    q = flip(p); x, y, z = q[..., 0], q[..., 1], q[..., 2]; C, S = np.cos(.62), np.sin(.62); u, w, v = (x-.60)*C+(z+.10)*S, -(x-.60)*S+(z+.10)*C, y-.70+(x-.60)*.18
    w = w-.42*(u*u+.6*v*v); e = np.sqrt((u/.545)**2+(v/.49)**2+1e-9); rim = np.clip((e-.72)/.28, 0, 1); d = smax((e-1)*.44, np.abs(w)-.040-.045*rim*rim, .05)          # a wing: thin in the middle, a round rim
    d = smin(d, ell(q, (.66, .27, .02), (.26, .25, .25)), .14); d = smax(d, -ell(q, (.93, .22, .08), (.17, .16, .17)), .04)          # the socket of the leg
    d = smin(d, path(q, [(.60, .24, -.04), (.47, .02, -.08), (.40, -.16, -.02)], [.17, .13, .12], .06), .08)
    s = path(p, [(0, .98, -.44), (0, .62, -.56), (0, .30, -.56), (0, .08, -.44)], [.27, .23, .15, .07], .08, (2, .62)); return smin(d, smin(s, cap(q, (.05, .84, -.50), (.42, .74, -.36), .19, .15), .12), .10)
# ---- the cannon of the first road: one hood over a fat barrel and a short one on its right. y = along the barrel, z = up
def tr_hull(p):
    d = cap(p, (-.045, .02, .010), (-.045, .480, .030), .168, .102); d = smin(d, cap(p, (.150, .03, -.030), (.172, .312, -.010), .108, .071), .05); d = smin(d, cap(p, (.045, .04, -.03), (.058, .330, -.020), .110, .070), .08)
    d = smin(d, rbox(p, (.0, .10, -.070), (.225, .155, .105), .06), .07); d = smax(d, -p[..., 1]-.075, .04); return smax(d, -p[..., 2]-.165, .03)
A = dict(tr_hull=((-.28, -.12, -.22), (.30, .68, .24), .0088), sk_loin=((-.52, -.06, -.62), (.52, 1.32, .30), .0145), sk_hips=((-1.25, -.34, -.86), (1.25, 1.36, .62), .021), im_head=((-.30, .44, -.24), (.30, 1.04, .24), .0095), im_body=((-.16, .17, -.14), (.16, .58, .14), .0085), im_leg=((-.10, -.24, -.10), (.10, .12, .14), .0070), im_box=((-.06, -.17, -.08), (.29, .07, .17), .0075), im_hang=((-.07, -.25, -.07), (.13, .07, .08), .0070), im_wide=((-.06, -.10, -.06), (.28, .11, .07), .0052),
         di_head=((-.62, .02, -.60), (.62, 1.0, .84), .017), di_jaw=((-.58, -.20, -.46), (.58, .40, .84), .0145), di_crest=((-.16, .40, -1.05), (.16, 1.46, .40), .0125), di_back=((-.12, .40, -.95), (.12, 1.22, -.05), .0105), di_body=((-.60, -.06, -1.12), (.60, 1.22, .48), .019), di_belly=((-.42, .06, -.02), (.42, .98, .46), .0145), di_arm=((-.18, -.48, -.18), (.18, .20, .26), .0105), di_leg=((-.24, -.33, -.24), (.24, .30, .38), .0125), di_claw=((-.17, -.09, -.07), (.17, .07, .14), .0062),
         oc_hood=((-1.2, .40, -1.2), (1.2, 2.40, 1.2), .030), oc_face=((-.90, -.10, -.82), (.90, 1.24, .90), .030), oc_lip=((-.26, -.30, -.15), (.26, .30, .42), .0125), ax_blade=((-.40, -.05, -.34), (1.70, 3.15, .34), .028))
if __name__ == '__main__':
    out, *what = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    for n in what or A: save(out, n, globals()[n], *A[n])
