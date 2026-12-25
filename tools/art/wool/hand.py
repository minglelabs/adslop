"""The two hands that show a tap on site/wool.html's newer boards, as soft shapes: ordinary Python with scikit-image (not Blender).  python hand.py <out folder>
hand.bin (see soft.py) holds the white glove of the hill and the sea, then the bare hand with a white cuff of the desert. The finger tip is at the origin, x right, y up, z to the viewer; one unit is a quarter of the glove."""
import sys
from soft import *
C = {k: rgb(v) for k, v in dict(white='#ffffff', dim='#dfe6f2', skin='#ffc48d', blush='#e88a56', nail='#ffdcc0', cuff='#fff3ea').items()}
no = lambda p, n: (p[..., 0]*0, p[..., 0]*0)
def disc(p, c, ax, r, h, k=.10):
    """a flat round thing: the middle, the direction it faces, how wide, half its height, how round its rim"""
    ax = V(*ax); ax /= np.linalg.norm(ax); q = p-V(*c); l = q@ax; d = np.linalg.norm(q-l[..., None]*ax, axis=-1); a, b = d-r+k, np.abs(l)-h+k; return np.minimum(np.maximum(a, b), 0)+np.hypot(np.maximum(a, 0), np.maximum(b, 0))-k
AX = (.66, -.52, .55)
def glove(p):
    index = cap(p, (0, 0, .10), (.86, -.86, .12), .270, .345); thumb = path(p, [(.02, -1.36, .12), (.45, -1.33, .20), (.98, -1.42, .10)], [.265, .300, .380], .10)
    palm = many(.22, ell(p, (1.28, -1.02, .0), (.80, .78, .46)), ell(p, (1.52, -1.32, .02), (.66, .60, .44))); d = many(.14, index, palm); d = smin(d, thumb, .16)
    for c, r in (((1.05, -.40, .16), .31), ((1.50, -.42, .10), .33), ((1.86, -.76, .04), .33)): d = smin(d, ell(p, c, (r*1.02, r*1.15, r*.95)), .055)
    return smin(d, disc(p, (1.86, -1.60, .10), AX, .50, .20, .12), .10)
def hole(p): return disc(p, (1.985, -1.70, .20), AX, .425, .10, .05)
def c_glove(p, n): return mix(np.broadcast_to(C['white'], p.shape).copy(), C['dim'], ss(.25, -.35, n[..., 2])*.8)
def bare(p):
    index = path(p, [(0, 0, .10), (.60, -.66, .18), (1.20, -1.30, .10)], [.270, .325, .430], .10); palm = many(.30, ell(p, (1.62, -1.62, .0), (.98, .92, .52)), ell(p, (1.42, -1.92, .02), (.80, .72, .48)), cap(p, (1.7, -1.7, .0), (2.20, -2.20, .02), .54, .44)); d = smin(index, palm, .30)
    for c, r in (((1.44, -.93, .19), .35), ((1.92, -.92, .14), .36), ((2.32, -1.20, .08), .36)): d = smin(d, ell(p, c, (r*1.05, r*1.10, r*.95)), .07)
    return d
def nail(p): return smax(ell(p, (-.07, .02, .245), (.150, .185, .115)), -(p[..., 2]-.20), .02)
def c_bare(p, n):
    c = np.broadcast_to(C['skin'], p.shape).copy(); tip = np.exp(-((p[..., 0]+.12)**2+(p[..., 1]-.10)**2)/.05); low = ss(-1.9, -2.8, p[..., 1]-.35*p[..., 0]+.6); return mix(c, C['blush'], np.clip(tip*.75+low*.65+ss(.45, -.25, n[..., 2])*.9, 0, 1))
def sleeve(p):
    """a loose white cuff across the wrist"""
    a, b = V(2.98, -1.84, .06), V(1.90, -2.92, .08); ax = (b-a)/np.linalg.norm(b-a); q = p-(a+b)/2; l = q@ax; o = V(.76, -.64, .10); o /= np.linalg.norm(o); u = q@o; z = np.cross(ax, o); w = q@z
    L = np.linalg.norm(b-a)/2; wave = .035*np.sin(l*9+1)+.05*(l/L)**2; k = .16; x = np.stack([np.abs(l)-L-.10*u+k, np.abs(u-wave)-.275+k, np.abs(w)-.68+.10*(l/L)**2+k], -1); return np.linalg.norm(np.maximum(x, 0), axis=-1)+np.minimum(x.max(-1), 0)-k
def one(k): return lambda p, n: np.broadcast_to(C[k], p.shape).copy()
GLOVE = dict(hand=(glove, (-.45, -2.45, -.70), (2.65, .45, .90), .055, c_glove, no, 0, 0), hole=(hole, (1.3, -2.4, -.5), (2.7, -1.0, .8), .05, one('dim'), no, 0, 0))
BARE = dict(hand=(bare, (-.45, -3.10, -.80), (3.10, .45, .95), .055, c_bare, no, 0, 0), nail=(nail, (-.35, -.3, .1), (.2, .3, .45), .028, one('nail'), no, 0, 0), sleeve=(sleeve, (1.5, -3.5, -.85), (3.6, -1.4, .95), .055, one('cuff'), no, 0, 0))
if __name__ == '__main__': write(sys.argv[1]+'/hand.bin', build(GLOVE), build(BARE))
