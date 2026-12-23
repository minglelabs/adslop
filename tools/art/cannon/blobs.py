"""The soft rubber bodies of the forked road: the little men and the big yellow one. Ordinary Python with scikit-image (not Blender):  python blobs.py <out folder>
Writes one .npz per piece (corners and triangles, lengths in the game's axes: x right, y up, z towards the player). mob.py and brute.py put the pieces together.
A little man is 1 high with his feet at 0; the big one is as large as in the game, about 1.5 high when he walks bent forward."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sdf import *
def save(out, name, f, lo, hi, step): v, t = mesh(f, lo, hi, step); np.savez('%s/%s.npz' % (out, name), v=v, t=t); print(name, len(v), 'corners', v.min(0).round(3), v.max(0).round(3))
def flip(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
# ---- the little men: a head as wide as a pumpkin on a small pear of a body
def trunk(p):
    q = flip(p); head = ell(p, (0, .605, 0), (.315, .262, .285)); jaw = ell(p, (0, .52, .02), (.255, .17, .235)); body = cap(p, (0, .335, 0), (0, .205, .0), .145, .188)
    return smin(smin(head, jaw, .10), body, .055)
def blue(p):        # one lock on his crown, bent back
    return smin(trunk(p), path(p, [(0, .83, .01), (0, .925, -.005), (.015, 1.0, -.045)], [.085, .044, .014], .02), .10)
def red(p):         # two stubby horns and a ruffled crown
    q = flip(p); return smin(smin(trunk(p), path(q, [(.115, .80, .02), (.165, .90, .005), (.178, .965, -.01)], [.075, .045, .014], .02), .055), path(p, [(0, .84, .02), (0, .925, -.01)], [.07, .018]), .06)
def arm(p): return smin(cap(p, (0, 0, 0), (0, -.165, 0), .062, .056), ell(p, (0, -.205, .005), (.068, .072, .072)), .05)
def leg(p): return smin(cap(p, (0, .02, 0), (0, -.10, 0), .088, .066), ell(p, (0, -.142, .035), (.072, .046, .108)), .045)
# ---- the big one: a barrel of a chest that grows into his shoulders, the head sunk low in front of it
def torso(p):
    q = flip(p); d = smin(ell(p, (0, .60, -.02), (.30, .27, .26)), ell(p, (0, .90, .03), (.43, .36, .335)), .22); d = smin(d, ell(p, (0, 1.15, -.10), (.45, .25, .29)), .20); d = smin(d, ell(q, (.47, 1.08, -.02), (.27, .245, .25)), .18)
    d = smin(d, ell(q, (.17, .93, .24), (.21, .165, .13)), .07)           # his chest
    h = smin(ell(p, (0, 1.12, .36), (.195, .20, .185)), ell(p, (0, 1.02, .42), (.175, .125, .15)), .07); h = smin(h, cap(q, (.02, 1.195, .50), (.115, 1.19, .475), .036, .03), .05); h = smin(h, ell(p, (0, 1.095, .575), (.034, .038, .034)), .03)
    return smin(d, h, .10)
def tuft(p):
    a = path(p, [(0, 1.27, .44), (-.02, 1.37, .45), (-.075, 1.43, .44)], [.07, .05, .012], .02); b = path(p, [(.02, 1.27, .44), (.05, 1.39, .44), (.045, 1.475, .42)], [.065, .045, .010], .02); c = path(p, [(.05, 1.26, .43), (.11, 1.34, .43), (.14, 1.40, .43)], [.05, .032, .010], .02); return smin(smin(a, b, .03), c, .03)
def sleeve(p):      # the yellow upper arm, cut off clean above the elbow
    d = smin(ell(p, (0, -.02, 0), (.275, .265, .265)), cap(p, (0, -.06, 0), (0, -.44, 0), .238, .205), .12); return smax(d, -(p[..., 1]+.43), .035)
def forearm(p): return smin(cap(p, (0, .06, 0), (0, -.38, 0), .180, .155), ell(p, (0, -.08, .02), (.192, .20, .19)), .10)
def fist(p):
    d = ell(p, (0, -.10, .0), (.178, .165, .178)); q = p
    for i in range(4): x = -.108+i*.072; d = smin(d, path(p, [(x, -.13, .115), (x*1.03, -.215, .125), (x*1.0, -.262, .045)], [.054, .056, .046], .02), .030)
    d = smin(d, cap(p, (0, .03, 0), (0, -.04, 0), .158, .165), .05); return smax(d, p[..., 1]-.045, .03)
def thumb(p): return path(p, [(-.13, -.07, .06), (-.165, -.15, .125), (-.10, -.205, .175)], [.052, .053, .042], .02)
def hand(p): return smin(fist(p), thumb(p), .035)
def pants(p): q = flip(p); return smin(ell(p, (0, .52, -.02), (.285, .19, .24)), cap(q, (.15, .46, 0), (.19, .30, .0), .165, .15), .10)
def thigh(p): return cap(p, (0, .03, 0), (0, -.22, 0), .158, .135)
def shin(p): return smin(cap(p, (0, .0, 0), (0, -.17, 0), .135, .115), ell(p, (0, -.225, .065), (.125, .075, .19)), .07)
if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); s = .0085
    for n, f in (('mob_blue', blue), ('mob_red', red)): save(out, n, f, (-.36, -.03, -.34), (.36, 1.05, .34), s)
    save(out, 'mob_arm', arm, (-.1, -.32, -.1), (.1, .1, .12), s); save(out, 'mob_leg', leg, (-.12, -.22, -.12), (.12, .14, .18), s); s = .017
    save(out, 'big_torso', torso, (-.82, .26, -.48), (.82, 1.46, .68), s); save(out, 'big_tuft', tuft, (-.14, 1.16, .32), (.2, 1.54, .56), .010); save(out, 'big_sleeve', sleeve, (-.32, -.52, -.32), (.32, .32, .32), s)
    save(out, 'big_forearm', forearm, (-.24, -.60, -.24), (.24, .30, .26), s); save(out, 'big_hand', hand, (-.26, -.36, -.24), (.24, .10, .28), .013); save(out, 'big_pants', pants, (-.44, .08, -.34), (.44, .78, .30), s); save(out, 'big_thigh', thigh, (-.2, -.42, -.2), (.2, .24, .2), s); save(out, 'big_shin', shin, (-.2, -.36, -.18), (.2, .18, .32), s)
