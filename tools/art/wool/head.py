"""The dragon's knitted head for site/wool.html, as soft shapes: ordinary Python with scikit-image (not Blender).  python head.py <out folder>
One unit is the rope's radius. x to the dragon's right, y up (0 = the middle of the rope, the ground is at -1), z forward; the neck joint is at the origin.
Writes head.bin (see soft.py); the number that goes with each corner is how far it moves with the jaw."""
import sys
from soft import *
SW, SH = .215, .178                 # one stitch: how wide, how long
# ---- the pieces: distance, colour, the direction the stitches run
EYE = V(.505, .425, 1.395)
def skull(p):
    q = flip(p); d = many(.30, ell(p, (0, .26, .52), (1.00, 1.06, .98)), ell(q, (.60, -.22, .72), (.46, .52, .74)), ell(p, (0, .62, .98), (.80, .62, .60)))
    snout = many(.16, rbox(p, (0, -.24, 1.58), (.560, .41, .68), .28), ell(q, (.26, -.12, 2.10), (.34, .38, .30)), cap(p, (0, .10, 2.08), (0, .46, 2.25), .29, .15, (0, 1.65)))
    d = smin(d, snout, .30); d = smin(d, cap(q, (.18, .58, 1.52), (.80, .86, 1.10), .16, .14), .14)      # the ridge the brows sit on
    d = smax(d, -ell(q, EYE+V(.03, -.01, .06), (.34, .20, .16), eyem()), .06)
    d = smax(d, -ell(q, (.30, .02, 2.45), (.085, .06, .10)), .05); return smax(d, -(p[..., 1]+.70), .10)
def eyem():
    z = V(.52, .34, .78); z /= np.linalg.norm(z); x = np.cross(V(-.40, 1, 0), z); x /= np.linalg.norm(x); return np.stack([x, np.cross(z, x), z], 1)
def eye(p):   # an almond: two balls' common part
    q = (flip(p)-EYE)@eyem(); return smax(ell(q, (0, -.13, -.03), (.42, .345, .22)), ell(q, (0, .13, -.03), (.42, .345, .22)), .02)
def brow(p): return path(flip(p), [(.135, .515, 1.70), (.46, .690, 1.61), (.92, .985, 1.10)], [.085, .125, .060], .04)
def horn(p): return tear(p, (0, 1.02, 1.16), (0, 1.62, .52), .205, .16, (0, .75, .66))
def jaw(p):
    q = flip(p); d = many(.18, rbox(p, (0, -.86, 1.50), (.74, .135, .92), .13), ell(q, (.62, -.84, .85), (.36, .16, .52))); lip = path(q, [(.70, -.74, .95), (.72, -.72, 1.70), (.66, -.72, 2.28), (.30, -.73, 2.45), (0, -.735, 2.47)], [.10, .105, .115, .115, .115], .05); return smin(d, lip, .07)
def mouth(p): return many(.10, ell(p, (0, -.73, 1.45), (.60, .085, .92)), ell(p, (0, -.68, 1.55), (.34, .11, .72)))
def fang(p): q = flip(p); return tear(q, (.665, -.70, 2.27), (.76, -.17, 2.36), .150, .135, (.7, 0, .7))
RING = [(0, 1.), (30, .96), (-30, .96), (61, 1.04), (-61, 1.04), (93, .96), (-93, .96), (124, .84), (-124, .84), (150, .70), (-150, .70)]
def collar(p):
    d = None
    for a, k in RING: s, c = np.sin(np.radians(a)), np.cos(np.radians(a)); e = tear(p, (.86*s, .10+.90*c, .20), ((.86+.86*k)*s, .10+(.90+.84*k)*c, -.34*k), .30*k+.02, .17, (-s*.42, -c*.42, -.90)); d = e if d is None else np.minimum(d, e)
    return d
C = {k: rgb(v) for k, v in dict(skin='#f26a1a', deep='#e4560f', gold='#ffb728', gold2='#f8a01a', brown='#96501f', white='#f7f2ea', red='#d8231c', navy='#26327f', ink='#0c0b16').items()}
def c_skin(p, n): q = flip(p); return mix(mix(C['skin'], C['deep'], ss(-.15, -.75, p[..., 1])*.8), rgb('#f26a22'), ss(.35, 1.3, p[..., 1])*.5)
def c_eye(p, n):
    q = flip(p); m = eyem(); l = (q-EYE)@m; look = l-V(-.105, -.035, 0); r = np.hypot(look[..., 0], look[..., 1]); c = mix(C['white'], C['navy'], ss(.150, .134, r)); c = mix(c, C['ink'], ss(.092, .078, r)); g = np.hypot(look[..., 0]-.045, look[..., 1]-.055); return mix(c, rgb('#ffffff'), ss(.040, .028, g))
one = lambda k: lambda p, n: np.broadcast_to(C[k], p.shape).copy()
def c_collar(p, n): return mix(C['gold2'], C['gold'], ss(.7, 1.5, np.hypot(p[..., 0], p[..., 1]-.12)))
# stitches: (u across, v along). The head's columns run from the neck over the brow to the nose and round its sides
def st_head(p, n): return np.arctan2(p[..., 0], p[..., 1]+.35)*1.02/SW, (p[..., 2]+.35*np.maximum(0, .9-p[..., 1])*0)/SH
def st_brow(p, n): q = flip(p); return (q[..., 1]*.9-q[..., 0]*.42+q[..., 2]*.3)/(SW*.62), (q[..., 0]*.9+q[..., 1]*.4)/(SH*.62)
def st_collar(p, n):
    a = np.arctan2(p[..., 0], p[..., 1]-.12); k = np.round(a/np.radians(30.8)); return (a-k*np.radians(30.8))*np.hypot(p[..., 0], p[..., 1]-.12)/(SW*.72)+.5, (np.hypot(p[..., 0], p[..., 1]-.12)-p[..., 2]*.6)/(SH*.8)
def st_horn(p, n): return p[..., 0]/(SW*.55)+.5, (p[..., 1]-p[..., 2])/(SH*.8)
def st_fang(p, n): q = flip(p); return (q[..., 0]-q[..., 2])/(SW*.5), p[..., 1]/(SH*.6)
# name: distance, box, grid, colour, stitches, knitted (0..1), moves with the jaw
PIECES = dict(skull=(skull, (-1.2, -1.0, -.6), (1.2, 1.5, 2.62), .078, c_skin, st_head, 1, 0), collar=(collar, (-2.05, -1.55, -.75), (2.05, 2.05, .55), .064, c_collar, st_collar, .9, 0), jaw=(jaw, (-1.1, -1.12, .2), (1.1, -.5, 2.7), .075, one('gold'), st_head, .9, 1), mouth=(mouth, (-.75, -.9, .4), (.75, -.5, 2.5), .08, one('red'), st_head, .35, 1),
    brow=(brow, (-1.15, .35, .9), (1.15, 1.2, 1.95), .046, one('brown'), st_brow, .9, 0), eye=(eye, (-1.0, .05, .95), (1.0, .85, 1.8), .036, c_eye, st_head, 0, 0), horn=(horn, (-.3, .8, .4), (.3, 1.8, 1.5), .048, one('white'), st_horn, .8, 0), fang=(fang, (-1.0, -.95, 2.0), (1.0, 0, 2.6), .046, one('white'), st_fang, .7, 1))
if __name__ == '__main__': write(sys.argv[1]+'/head.bin', build(PIECES))
