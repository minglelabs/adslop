"""The soft shapes of the eighth map: the skeleton that eats gates, the giant of the 599 slab (also the red one on the road), the green dragon, the healer in the red hood, the pirate, the little man seen from close by and the big yellow one.
Ordinary Python with scikit-image (not Blender):  python bones.py <out folder> [name ...]     Writes one .npz per piece (corners and triangles, the game's axes: x right, y up, z towards the player); skull.py puts them together.
The skeleton's lengths are those of the first road (SKULL part 0 in site/shooter.html), the giant is 2.3 high, the dragon and the healer about 1.8, the pirate .78."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sdf import *
def save(out, name, f, lo, hi, step): v, t = mesh(f, lo, hi, step); np.savez('%s/%s.npz' % (out, name), v=v, t=t); print(name, len(v), 'corners', v.min(0).round(3), v.max(0).round(3), flush=True)
def flip(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def curve(pts, n):
    """a smooth line through the points"""
    P = np.array([pts[0]]+list(pts)+[pts[-1]], float); o = []
    for i in range(n+1):
        t = i/n*(len(pts)-1); k = min(int(t), len(pts)-2); u = t-k; a, b, c, d = P[k:k+4]; o.append(tuple(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3)))
    return o
def tapes(rs, n): return list(np.interp(np.linspace(0, len(rs)-1, n+1), range(len(rs)), rs))
# ---- the skeleton. The skull turns on (0, 0, 0), where the neck enters it
def sk_skull(p):
    q = flip(p); d = smin(ell(p, (0, 2.38, -.42), (1.32, 1.36, 1.60)), ell(p, (0, 2.22, .42), (1.13, 1.16, 1.00)), .40)
    d = smin(d, path(q, [(0, 1.68, 1.28), (.46, 1.80, 1.27), (.90, 1.62, .98)], [.12, .16, .14], .08), .26)                                    # brow
    d = smin(d, ell(p, (0, .92, .96), (.60, .66, .52)), .26); d = smin(d, ell(q, (.74, 1.02, .93), (.33, .24, .30)), .20)                       # upper jaw, cheek
    d = smin(d, path(q, [(.80, 1.04, .80), (1.00, 1.10, .36), (1.10, 1.26, -.14)], [.16, .11, .14], .06), .12)
    d = smin(d, cap(p, (0, 1.62, 1.30), (0, 1.25, 1.50), .12, .11), .12); d = smin(d, ell(p, (0, .50, 1.04), (.50, .25, .44)), .12)
    d = smax(d, -ell(q, (.50, 1.37, 1.34), (.385, .300, .66), rot('z', -.16)), .10); d = smax(d, -ell(q, (.125, .99, 1.62), (.112, .26, .42), rot('z', .30)), .05)      # eyes, nose
    d = smax(d, -ell(q, (1.58, 1.62, .50), (.36, .46, .52)), .20); return smax(d, -ell(p, (0, -.02, .50), (.56, .40, .84)), .08)
def sk_jaw(p):          # turns on its own joint, .62 above the skull's
    q = flip(p); up = (1, 1.45); d = path(q, [(0, -.95, 1.12), (.32, -.91, 1.04), (.58, -.79, .64), (.74, -.60, .20)], [.170, .170, .15, .14], .10, up)
    d = smin(d, path(q, [(.74, -.60, .18), (.84, -.25, .06), (.88, .10, .0)], [.17, .15, .12], .06), .12); d = smin(d, ell(p, (0, -1.06, 1.15), (.34, .20, .18)), .12)
    return smin(d, path(q, [(0, -.66, 1.08), (.32, -.63, .98), (.54, -.56, .62)], [.11, .11, .09], .05), .08)
def sk_neck(p): r = np.hypot(p[..., 0], p[..., 2]*.95)-(.25+.065*np.cos(p[..., 1]*21)); return smax(smax(r*.8, p[..., 1]-.30, .06), -p[..., 1]-1.22, .06)
def ribs():
    W = [1.28, 1.78, 2.16, 2.42, 2.58, 2.66, 2.62, 2.44]; o = []
    for i, w in enumerate(W):
        y = 3.98-.40*i; z = 1.24+.085*i; s = (.18, y, z) if i < 6 else ((.66, 1.02, 1.64) if i == 6 else (1.25, .76, 1.42)); d = .20+.055*i
        o.append((curve([s, (.56*w, y-d-.04, z*.95), (.90*w, y-d, z*.45), (w, y-.10, -.32), (.74*w, y+.34, -1.18), (0, y+.55, -1.52)], 14), tapes([.135, .135, .145, .14, .125, .12], 14)))
    return o
def sk_cage(p):
    q = flip(p); d = None
    for c, r in ribs():
        e = path(q, c, r); d = e if d is None else np.minimum(d, e)
    s = path(p, [(0, 4.12, 1.20), (0, 3.2, 1.50), (0, 1.9, 1.74), (0, 1.36, 1.74)], [.235, .20, .175, .13], .05, (0, 1.32)); s = smin(s, path(q, curve([(.06, 1.46, 1.72), (.42, 1.08, 1.70), (1.08, .74, 1.52), (1.92, .76, 1.02)], 8), tapes([.16, .15, .14, .12], 8)), .10)
    d = smin(d, s, .11); d = smin(d, path(q, curve([(.20, 4.14, 1.14), (.8, 4.30, 1.12), (1.5, 4.34, .78), (2.12, 4.46, .28)], 8), tapes([.15, .11, .12, .17], 8)), .08)      # collar bones
    b = path(p, [(0, .1, -1.35), (0, 2.2, -1.62), (0, 4.2, -.90)], [.20, .22, .20])-.045*np.cos(p[..., 1]*17); return smin(d, b, .08)
def sk_hume(p): q = flip(p); d = smin(cap(p, (0, -.2, 0), (0, -2.7, 0), .185, .165), ell(p, (0, -.04, 0), (.33, .29, .32)), .20); return smin(d, ell(q, (.17, -2.82, 0), (.19, .19, .20)), .16)
def sk_fore(p):
    d = smin(path(p, curve([(-.10, .06, -.04), (-.19, -1.2, -.02), (-.13, -2.36, 0)], 6), tapes([.16, .095, .11], 6)), path(p, curve([(.12, -.04, .03), (.21, -1.2, .05), (.12, -2.38, .02)], 6), tapes([.12, .09, .125], 6)), .05)
    d = smin(d, ell(p, (0, .05, -.05), (.24, .19, .20)), .12); return smin(d, ell(p, (0, -2.44, .01), (.23, .12, .14)), .10)
def finger(p, a, dir_, L, bend, r):
    """bones of one finger from a, each bent further towards +z"""
    d = None; a = np.array(a, float); t = np.array(dir_, float); t /= np.linalg.norm(t)
    for i, (l, b) in enumerate(zip(L, bend)):
        c, s = np.cos(b), np.sin(b); y, z = t[1], t[2]; t = np.array([t[0], y*c+z*s, -y*s+z*c]); e = a+t*l; k = r*(1-.12*i); s_ = smin(cap(p, a, e, k*.80, k*.70), ell(p, a, (k*1.28,)*3), k*.8); d = s_ if d is None else np.minimum(d, s_); a = e
    return d
def hand_(bend, spread):
    def f(p):
        d = smin(ell(p, (0, -.10, 0), (.27, .15, .13)), ell(p, (-.02, -.20, .02), (.24, .12, .11)), .06)
        for i in range(4): x = (-.215+.145*i); d = smin(d, finger(p, (x*.8, -.24, .01), (x*spread, -1, .02), (.60, .44, .31, .22), bend, .074), .04)
        return smin(d, finger(p, (-.20, -.12, .06), (-.62, -.62, .42), (.36, .34, .26), (0, .35, .45), .078), .05)
    return f
sk_claw = hand_((.02, .42, .48, .42), .80); sk_grip = hand_((.18, 1.35, 1.30, .95), .30)
# ---- the giant: 2.3 high, all chest and arms
def gi_torso(p):
    q = flip(p); d = smin(ell(p, (0, 1.08, 0), (.250, .25, .19)), ell(p, (0, 1.44, -.03), (.40, .30, .24)), .16); d = smin(d, ell(q, (.33, 1.42, -.05), (.21, .32, .19)), .10); d = smin(d, ell(p, (0, 1.68, -.05), (.33, .13, .17)), .12)
    d = smin(d, ell(q, (.185, 1.505, .155), (.195, .150, .125)), .045)                                                                              # chest
    for i, y in enumerate((1.27, 1.155, 1.045)): d = smin(d, ell(q, (.072, y, .165-.006*i), (.070, .055, .055)), .028)
    d = smin(d, ell(q, (.40, 1.66, -.03), (.17, .12, .15)), .09); return smin(d, cap(p, (0, 1.68, .0), (0, 1.86, .07), .115, .105), .08)
def gi_head(p):          # turns on his neck, (0, 1.80, .04)
    q = flip(p); d = smin(ell(p, (0, .15, .055), (.140, .165, .160)), ell(p, (0, .045, .105), (.118, .095, .115)), .07); d = smin(d, cap(q, (.0, .165, .200), (.095, .180, .165), .026, .022), .030); d = smin(d, ell(p, (0, .095, .225), (.026, .042, .030)), .030)
    d = smin(d, ell(q, (.138, .11, .03), (.022, .042, .030)), .02); d = smin(d, ell(p, (0, .005, .185), (.060, .035, .040)), .03); return smax(d, -ell(q, (.060, .132, .222), (.034, .020, .030)), .015)
def spikes(at):
    def f(p):
        d = None
        for a, b, r in at: m = tuple((np.array(a)*.45+np.array(b)*.55)+np.array([0, .012, 0])); e = path(p, [a, m, b], [r, r*.62, .006], .02); d = e if d is None else smin(d, e, .018)
        return d
    return f
gi_mane = spikes([((0, .20, .06), (.01, .47, -.05), .085), ((.07, .18, .05), (.17, .43, -.06), .080), ((-.07, .18, .05), (-.16, .45, -.06), .080), ((.10, .12, .02), (.30, .30, -.10), .080), ((-.10, .12, .02), (-.31, .28, -.10), .080), ((.10, .04, -.02), (.33, .10, -.14), .080), ((-.10, .04, -.02), (-.33, .08, -.14), .080),
                  ((.09, -.03, -.05), (.27, -.13, -.17), .080), ((-.09, -.03, -.05), (-.27, -.14, -.17), .080), ((.0, .15, -.06), (.03, .38, -.27), .10), ((.06, .07, -.08), (.17, .16, -.32), .095), ((-.06, .07, -.08), (-.16, .20, -.32), .095), ((.03, -.02, -.09), (.10, -.10, -.32), .095), ((-.04, -.03, -.09), (-.10, -.14, -.31), .095), ((0, -.08, -.08), (0, -.30, -.25), .09), ((.05, .18, .13), (.08, .36, .10), .05), ((-.05, .18, .13), (-.10, .35, .10), .05)])
def gi_arm(p): d = smin(ell(p, (0, -.01, 0), (.185, .185, .185)), cap(p, (0, -.08, 0), (0, -.43, 0), .125, .100), .08); d = smin(d, ell(p, (0, -.255, .055), (.115, .150, .105)), .05); return smin(d, ell(p, (0, -.265, -.055), (.115, .165, .095)), .05)
def gi_fore(p): d = smin(cap(p, (0, .02, 0), (0, -.38, 0), .105, .074), ell(p, (0, -.105, .0), (.138, .170, .125)), .07); return smin(d, ell(p, (.03, -.07, .04), (.105, .13, .10)), .05)
def gi_fist(p):
    d = ell(p, (0, -.085, .0), (.105, .110, .125))
    for i in range(4): z = -.078+i*.052; d = smin(d, path(p, [(.045, -.120, z), (.02, -.185, z), (-.06, -.165, z)], [.036, .038, .032], .015), .018)
    return smin(d, path(p, [(-.02, -.03, .11), (-.05, -.11, .125), (-.075, -.155, .06)], [.036, .036, .030], .015), .025)
def gi_pants(p): q = flip(p); return smin(ell(p, (0, .885, -.005), (.245, .150, .19)), cap(q, (.125, .82, 0), (.150, .66, .005), .145, .150), .08)
def gi_thigh(p): return smin(cap(p, (0, .02, 0), (0, -.30, .01), .140, .098), ell(p, (.0, -.12, .035), (.135, .17, .12)), .06)
def gi_shin(p): d = smin(cap(p, (0, .0, 0), (0, -.34, -.01), .090, .058), ell(p, (0, -.115, -.035), (.090, .135, .085)), .05); f = smin(ell(p, (0, -.415, .055), (.085, .050, .145)), ell(p, (0, -.435, .155), (.092, .036, .070)), .04); return smax(smin(d, f, .06), -p[..., 1]-.462, .015)
# ---- the dragon: a big soft head on a small pear, 1.8 high
def dr_body(p):
    q = flip(p); d = smin(ell(p, (0, .52, -.02), (.36, .40, .34)), ell(p, (0, .82, .0), (.27, .28, .26)), .14); d = smin(d, path(p, curve([(0, .38, -.24), (0, .26, -.56), (.02, .27, -.86), (.04, .40, -1.08)], 8), tapes([.25, .18, .11, .035], 8)), .12); return smin(d, ell(q, (.27, .30, .02), (.20, .24, .23)), .08)
def dr_belly(p): return smax(ell(p, (0, .56, .065), (.285, .37, .305)), .06-p[..., 2], .03)
def dr_head(p):          # turns on (0, 1.0, .02)
    q = flip(p); d = smin(ell(p, (0, .42, .02), (.46, .40, .44)), ell(p, (0, .34, .42), (.36, .27, .34)), .18); d = smin(d, ell(q, (.10, .47, .70), (.075, .055, .065)), .06); d = smax(d, -cap(q, (.105, .485, .775), (.105, .50, .72), .026, .02), .012); return smax(d, .10-p[..., 1], .05)
def dr_jaw(p): return smax(smin(ell(p, (0, .10, .26), (.335, .17, .44)), ell(p, (0, .04, .0), (.27, .16, .25)), .08), p[..., 1]-.12, .04)
def dr_fin(p):
    d = None
    for a, b, r in (((0, .70, -.10), (0, 1.02, -.30), .17), ((0, .52, -.33), (0, .72, -.66), .16), ((0, .22, -.40), (0, .30, -.70), .13)): e = path(p, [a, tuple((np.array(a)+np.array(b))/2), b], [r, r*.60, .02], .03, (0, .42)); d = e if d is None else np.minimum(d, e)
    return d
def dr_arm(p): d = smin(cap(p, (0, 0, 0), (0, -.24, .03), .105, .085), ell(p, (0, -.31, .05), (.10, .085, .10)), .05); return d
def dr_leg(p): return smax(smin(cap(p, (0, .05, 0), (0, -.17, .01), .17, .13), ell(p, (0, -.235, .075), (.15, .075, .21)), .07), -p[..., 1]-.29, .02)
def dr_claw(p):
    d = None
    for x in (-.058, 0, .058): e = path(p, [(x, 0, 0), (x*1.12, -.028, .055)], [.032, .016]); d = e if d is None else np.minimum(d, e)
    return d
# ---- the healer: a red mushroom of a hood over a dark little body
def he_hood(p):
    q = flip(p); r = np.hypot(p[..., 0], p[..., 2]); d = smin(ell(p, (0, 1.02, -.02), (.62, .40, .60)), path(p, curve([(0, 1.25, -.02), (0, 1.55, -.06), (.06, 1.76, -.16), (.20, 1.80, -.26)], 6), tapes([.42, .25, .13, .05], 6)), .20)
    d = smin(d, cap(p, (0, .95, -.10), (0, .28, -.16), .47, .56), .14); d = smax(d, -ell(p, (0, .80, .52), (.36, .34, .46)), .06); d = smax(d, -cap(p, (0, .85, .06), (0, .0, .10), .36, .46), .06); return smax(d, .16-p[..., 1]+.03*np.cos(np.arctan2(p[..., 0], p[..., 2])*9), .03)
def he_body(p): return smin(cap(p, (0, .22, .02), (0, .62, .02), .30, .25), ell(p, (0, .88, .08), (.29, .24, .26)), .08)
# ---- the pirate: .78 high, most of him is hat
def pi_hat(p):          # the brim: three sides turned up, the tip forward, the corners pulled out
    a = np.arctan2(p[..., 0], p[..., 2]); r = np.hypot(p[..., 0], p[..., 2]); R = .285+.050*np.cos(3*a)+.012*np.cos(a); u = np.clip(r/R, 0, 1.6); up = .085*(1-np.cos(3*a))*.5; h = .055*u**2*0+np.where(u > .55, (u-.55)/.45, 0)**1.5*(.045+up*1.35)
    d = np.maximum(np.abs(p[..., 1]-h)-.013, r-R)*.62; return smax(d, -(r-.10), .02)
def pi_dome(p): return smin(smax(ell(p, (0, .0, 0), (.175, .165, .165)), -p[..., 1]+.0, .02), ell(p, (0, .07, 0), (.145, .10, .135)), .05)
def pi_head(p): q = flip(p); d = smin(ell(p, (0, .10, .0), (.135, .120, .125)), ell(p, (0, .025, .055), (.088, .060, .080)), .04); d = smax(d, -ell(q, (.055, .085, .125), (.040, .040, .050)), .012); return smax(d, -ell(p, (0, .040, .145), (.016, .020, .030)), .008)
def pi_coat(p): q = flip(p); d = smin(cap(p, (0, .36, 0), (0, .275, .0), .095, .108), ell(q, (.105, .365, 0), (.062, .058, .062)), .03); return smin(d, cap(p, (0, .285, -.01), (0, .255, -.01), .115, .122), .03)
def pi_arm(p): return smin(path(p, [(0, 0, 0), (.02, -.105, .015), (-.05, -.130, .12)], [.050, .044, .040], .02), ell(p, (-.06, -.130, .145), (.046, .044, .046)), .02)
def pi_leg(p): return cap(p, (0, .02, 0), (0, -.110, .0), .066, .054)
def pi_boot(p): return smax(smin(cap(p, (0, .02, 0), (0, -.03, 0), .055, .050), ell(p, (0, -.045, .03), (.052, .034, .078)), .025), -p[..., 1]-.065, .01)
# ---- the man who pushes the gate, seen from close by: a hand of his, the arm hanging down, the palm towards +z
def pal_hand(p):
    d = ell(p, (0, -.045, 0), (.058, .058, .030))
    for x, l in ((-.048, .058), (-.016, .072), (.017, .070), (.049, .055)): d = smin(d, cap(p, (x*.8, -.075, 0), (x*1.25, -.085-l, .004), .0185, .0170), .012)
    return smin(d, cap(p, (-.035, -.025, .01), (-.088, -.070, .022), .021, .018), .014)
def pal_body(p):         # 1 high: a round head with two ears and a lock between them, a slim body
    q = flip(p); d = smin(ell(p, (0, .725, 0), (.215, .185, .200)), ell(p, (0, .665, .015), (.185, .135, .175)), .08); d = smin(d, smin(cap(p, (0, .49, 0), (0, .33, 0), .098, .122), ell(q, (.05, .285, -.005), (.085, .085, .100)), .05), .05)
    e = path(q, [(.105, .85, -.01), (.150, .945, -.02), (.165, 1.0, -.03)], [.070, .040, .010], .02); return smin(d, smin(e, path(p, [(0, .87, -.03), (0, .950, -.05)], [.055, .012], .02), .06), .05)
def pal_leg(p): return smin(cap(p, (0, .02, 0), (0, -.115, 0), .068, .056), ell(p, (0, -.02, 0), (.072, .07, .076)), .03)
def pal_shin(p): return smin(cap(p, (0, .0, 0), (0, -.115, 0), .055, .050), ell(p, (0, -.150, .030), (.060, .040, .092)), .035)
# ---- the big yellow one of this road: a bow of two arms as thick as his chest, his head hanging in the middle of it. 1.8 high on his fists
def go_body(p):
    q = flip(p); d = smin(ell(p, (0, 1.42, -.12), (.52, .38, .37)), ell(p, (0, .98, -.34), (.33, .42, .30)), .22); d = smin(d, ell(q, (.44, 1.37, -.06), (.31, .30, .29)), .18); d = smin(d, ell(p, (0, 1.05, -.12), (.30, .30, .24)), .16); return smin(d, cap(p, (0, 1.30, .0), (0, 1.20, .26), .20, .19), .14)
def go_head(p):         # turns on his neck, (0, 1.20, .20)
    q = flip(p); d = smin(ell(p, (0, .02, .17), (.215, .225, .200)), ell(p, (0, -.085, .24), (.170, .125, .165)), .08); d = smin(d, cap(q, (.02, .075, .345), (.13, .115, .300), .036, .030), .035); d = smin(d, ell(p, (0, -.045, .405), (.040, .045, .036)), .03); d = smin(d, ell(q, (.205, .02, .12), (.040, .062, .045)), .03); return smax(d, -path(q, [(0, -.145, .42), (.075, -.150, .39), (.12, -.125, .35)], [.014, .013, .008], .01), .012)
def go_crest(p):        # the red hood on his forehead: five points, like a star
    d = ell(p, (0, .165, .20), (.140, .080, .150))
    for a, l in ((0, .22), (52, .17), (-52, .17), (108, .13), (-108, .13)): c, s = np.sin(np.radians(a)), np.cos(np.radians(a)); d = smin(d, path(p, [(0, .17, .25), (c*l*.55, .17+s*l*.55+.02, .29), (c*l, .17+s*l, .30-.03*(abs(a) > 90))], [.085, .055, .010], .02), .035)
    return d
def go_arm(p): return smin(ell(p, (0, 0, 0), (.285, .27, .27)), path(p, curve([(0, -.05, 0), (.035, -.30, 0), (.02, -.56, .0)], 6), tapes([.265, .255, .235], 6)), .10)
def go_fore(p): return path(p, curve([(0, .02, 0), (-.01, -.18, .01), (-.045, -.40, .03)], 5), tapes([.235, .232, .215], 5))
def go_band(p): r = np.hypot(p[..., 0], p[..., 2]); return smax(np.abs(r-.232)-.022, np.abs(p[..., 1])-.120, .02)
def go_fist(p):
    d = ell(p, (0, -.115, .01), (.225, .185, .235))
    for i in range(4): x = -.135+i*.090; d = smin(d, path(p, [(x, -.09, .165), (x, -.20, .185), (x*.95, -.262, .085)], [.060, .064, .055], .02), .035)
    return smax(smin(d, path(p, [(-.15, -.04, .09), (-.205, -.14, .16), (-.12, -.215, .20)], [.060, .060, .048], .02), .035), p[..., 1]-.05, .03)
def go_pants(p): q = flip(p); return smin(ell(p, (0, .66, -.40), (.31, .20, .27)), cap(q, (.155, .56, -.40), (.185, .36, -.39), .175, .165), .10)
def go_leg(p): return smax(smin(cap(p, (0, .04, 0), (0, -.20, 0), .125, .110), ell(p, (0, -.27, .075), (.130, .085, .205)), .07), -p[..., 1]-.335, .02)
def pal_arm(p): return cap(p, (0, 0, 0), (0, -.20, 0), .060, .048)
def pal_fore(p): return smin(cap(p, (0, 0, 0), (0, -.16, 0), .048, .044), ell(p, (0, -.17, 0), (.046, .04, .038)), .02)
A = dict(sk_skull=((-1.5, -.2, -2.2), (1.5, 3.85, 1.75), .042), sk_jaw=((-1.2, -1.35, -.25), (1.2, .25, 1.45), .034), sk_neck=((-.42, -1.35, -.42), (.42, .42, .42), .030), sk_cage=((-2.95, -.15, -2.0), (2.95, 4.75, 2.1), .046), sk_hume=((-.45, -3.1, -.4), (.45, .35, .4), .032), sk_fore=((-.4, -2.7, -.3), (.4, .35, .3), .026),
         sk_claw=((-1.0, -1.9, -.3), (.65, .15, 1.35), .020), sk_grip=((-.75, -1.2, -.3), (.50, .15, 1.0), .020), gi_torso=((-.62, .80, -.36), (.62, 1.98, .36), .015), gi_head=((-.2, -.1, -.16), (.2, .36, .30), .0085), gi_mane=((-.42, -.36, -.42), (.42, .54, .24), .0125),
         gi_arm=((-.22, -.56, -.22), (.22, .22, .22), .012), gi_fore=((-.18, -.49, -.17), (.18, .16, .17), .010), gi_fist=((-.16, -.27, -.17), (.16, .07, .19), .0085), gi_pants=((-.36, .46, -.25), (.36, 1.08, .25), .014), gi_thigh=((-.18, -.44, -.18), (.18, .20, .20), .012), gi_shin=((-.13, -.50, -.15), (.13, .13, .27), .0095),
         dr_body=((-.58, .0, -1.18), (.58, 1.16, .42), .018), dr_belly=((-.34, .15, .0), (.34, .98, .42), .015), dr_head=((-.52, .04, -.48), (.52, .88, .84), .018), dr_jaw=((-.40, -.18, -.32), (.40, .18, .76), .015), dr_fin=((-.12, .04, -.80), (.12, 1.10, .16), .013), dr_arm=((-.13, -.42, -.13), (.13, .13, .18), .011), dr_leg=((-.2, -.34, -.2), (.2, .26, .32), .013), dr_claw=((-.12, -.07, -.05), (.12, .05, .09), .006),
         he_hood=((-.80, .05, -.90), (.80, 1.92, .80), .020), he_body=((-.36, -.12, -.36), (.36, 1.16, .42), .018), pi_hat=((-.40, -.06, -.40), (.40, .26, .42), .0068), pi_dome=((-.2, -.03, -.2), (.2, .2, .2), .009), pi_head=((-.16, -.06, -.15), (.16, .25, .17), .0075), pi_coat=((-.2, -.03, -.18), (.2, .45, .18), .0085), pi_arm=((-.13, -.20, -.07), (.09, .07, .22), .007), pi_leg=((-.09, -.19, -.09), (.09, .11, .09), .008), pi_boot=((-.07, -.09, -.07), (.07, .09, .13), .007),
         pal_hand=((-.13, -.19, -.05), (.10, .03, .06), .0045), pal_body=((-.26, .16, -.25), (.26, 1.04, .25), .0085), pal_leg=((-.09, -.20, -.10), (.09, .11, .10), .007), pal_shin=((-.08, -.21, -.09), (.08, .08, .15), .006), pal_arm=((-.08, -.27, -.08), (.08, .08, .08), .008),
         go_body=((-.80, .48, -.72), (.80, 1.80, .52), .020), go_head=((-.28, -.26, -.10), (.28, .30, .50), .011), go_crest=((-.26, .0, .0), (.26, .44, .42), .010), go_arm=((-.33, -.84, -.31), (.33, .31, .31), .016), go_fore=((-.32, -.66, -.27), (.28, .30, .30), .015), go_band=((-.28, -.15, -.28), (.28, .15, .28), .013), go_fist=((-.30, -.36, -.26), (.27, .10, .30), .013), go_pants=((-.40, .15, -.72), (.40, .92, -.08), .017), go_leg=((-.17, -.38, -.17), (.17, .20, .32), .013), pal_fore=((-.07, -.23, -.07), (.07, .07, .07), .007))
if __name__ == '__main__':
    out, *names = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    for n in names or A: save(out, n, globals()[n], *A[n])
