"""The bridge of the ninth map, painted without Blender:  python pier.py <site/assets/cannon> [deck] [crack]
deck: one piece of the road, 7.511 long (from one dash to the next), that fits onto itself: x from -4.2 to 4.2 at 100 dots a unit, the player's end at the bottom; then a strip of concrete, 1.6 wide, for the pillars (half grey = leave the colour as it is)
crack: grey throughout (colour would be blurred when the picture is packed): half grey = nothing, darker = that much darker, lighter = that much lighter. Rows 0-159: the net of cracks of a pillar, its foot on the left, 27.2 high and 1.6 wide. Below it, 192 x 192 each: the two holes at its foot, 1.6 x 1.6, at 0 and 200, and at 400 and 600 when each of their dots shows; from 1000 on, rows 170-249, how high the cracks have to have climbed before the net shows there
Lengths are the game's (PIER in site/shooter.html)."""
import sys, math
import numpy as np
from scipy.ndimage import gaussian_filter as blur
from dunes import hexc, ss, mixc, noise, save
PER, DASH, LANES = 7.511, (1.0, 3.63), (-1.306, .909)
def deck(out):
    n = 1024; z = 4-(np.arange(n)[::-1]+.5)/n*PER; x = -4.2+(np.arange(n)+.5)/100; X, Z = np.meshgrid(x, z); A = abs(X)
    road, side = np.array([181, 179, 187])/255, np.array([183, 181, 191])/255
    a = noise(n, n, 4, 5, 1, 4); b = noise(n, n, 90, 90, 2, 2); c = noise(n, n, 260, 260, 3); col = mixc(road, side, ss(2.99, 3.01, A))*(1+(a-.5)*.045+(b-.5)*.016+(c-.5)*.022)[..., None]
    # the joint between road and pavement: a thin dark line, the edges beside it a little darker, the edge of the pavement catches light
    e = A-3; col *= (1-.10*np.exp(-(e/.07)**2))[..., None]; col = mixc(col, np.array([52, 50, 58])/255, ss(.022, .010, abs(e))*.92); col = mixc(col, np.array([205, 204, 214])/255, ss(.018, .0, abs(e-.036))*.35)
    # joints across the pavement, hardly to be seen
    col *= (1-.035*ss(.014, .004, abs((Z % (PER/3))-PER/6))*(A > 3.02))[..., None]
    for l in LANES:
        k = ss(.066, .054, abs(X-l))*ss(DASH[0]-.02, DASH[0]+.02, Z)*ss(DASH[1]+.02, DASH[1]-.02, Z); col = mixc(col, np.array([216, 214, 222])/255, k*(.90+.2*(b-.5)))
    # where the wall at the edge stands
    col *= (1-.22*ss(3.94, 4.10, A))[..., None]
    # concrete
    w = 184; m = np.ones((n, w)); y, u = np.mgrid[0:n, 0:w]; m += (noise(n, w, 5, 2, 11, 4)-.5)*.070+(noise(n, w, 3, 16, 12, 3)-.5)*.060+(noise(n, w, 120, 26, 13, 2)-.5)*.030; r = np.random.default_rng(5)
    for _ in range(26):
        cy, cx, l, t = r.uniform(0, n), r.uniform(12, w-12), r.uniform(4, 22), r.uniform(1.2, 3); d = (y-cy+n/2) % n-n/2; m += r.uniform(.04, .12)*np.exp(-(d/l)**2-((u-cx)/t)**2)
    for _ in range(46):
        cy, cx, l = r.uniform(0, n), r.uniform(8, w-8), r.uniform(1, 2.6); d = (y-cy+n/2) % n-n/2; m -= r.uniform(.05, .16)*np.exp(-(d/l)**2-((u-cx)/l)**2)
    col[:, n-w:] = (m*.5)[..., None]; save(out, 'pier_deck', col, 86)
def net(h, w, px, py, seed, rows, size, warp, width, lost=.10, thin=.36, tilt=0.):
    """a net of cracks: h x w dots, px and py dots a unit (py up the pillar), cells of about size(height); -> how dark, how high the crack stands"""
    r = np.random.default_rng(seed); P = []; y = -.4
    while y < rows+.8:
        s = size(y); n = max(2, int(round(2.0/s))); P += [((i+.5+r.uniform(-.36, .36))/n*2.0-1.0, y+r.uniform(-.34, .34)*s) for i in range(n)]; y += s*.92
    P = np.array(P); Y, X = (np.arange(w)+.5)/py, (np.arange(h)+.5)/px-h/px/2; Y, X = np.meshgrid(Y, X); q = lambda k, f: noise(h, w, max(1, int(h/px*f)), max(1, int(w/py*f)), seed+k, 2)-.5
    x, y = X+q(1, 2.2)*warp+q(2, 7)*warp*.42, Y+q(3, 2.2)*warp+q(4, 7)*warp*.42; I1 = np.zeros((h, w), int); I2 = np.zeros((h, w), int); D1 = np.full((h, w), 9.); D2 = np.full((h, w), 9.)
    for i, (a, b) in enumerate(P):
        d = np.hypot(x-a, y-b); k = d < D1; D2 = np.where(k, D1, np.minimum(D2, d)); I2 = np.where(k, I1, np.where((d < D2+1e-12) & (d == D2), i, I2)); I1 = np.where(k, i, I1); D1 = np.where(k, d, D1)
    a, b = np.minimum(I1, I2), np.maximum(I1, I2); L = np.hypot(P[I1, 0]-P[I2, 0], P[I1, 1]-P[I2, 1])+1e-6; e = abs(D2**2-D1**2)/(2*L); f = lambda s: (np.sin(a*127.1+b*311.7+s*74.7)*43758.5453) % 1
    k = f(1); W = np.where(k < lost, 0, np.where(k < lost+thin, .35, .75+.75*f(2)))*width*(.55+.9*(noise(h, w, max(1, int(h/px*3)), int(w/py*3), seed+9, 2))); t = (P[a, 1]+P[b, 1])/2+(f(3)-.5)*.9
    return ss(np.maximum(W, 1e-4), W*.42, e)*(W > .002), np.clip(t, 0, rows), e, X, Y
def crack(out):
    h, w = 160, 2048; D, T, e, X, Y = net(h, w, 100, w/27.2, 21, 27.2, lambda y: .31+.15*min(1, max(0, y)/8), .15, .031); D *= ss(.80, .70, abs(X)); D2 = np.roll(np.roll(D, 2, 0), -1, 1); G = np.clip(D2-D, 0, 1)*.34; A = .5-.5*D*.96+.5*G; T = (T/27.2)[1::2, 1::2]
    # a hole: broken lumps, each lit from the upper left, dark clefts between them, the upper rim hangs over and throws a deep shadow
    def hole(seed, line, up, low):
        m = 192; px = 120; r = np.random.default_rng(seed); y, x = (np.mgrid[0:m, 0:m]+.5)/px; y = m/px-y; x = x-.8; n = noise(m, m, 5, 5, seed, 3)-.5; n2 = noise(m, m, 22, 22, seed+1, 2)-.5; c = line(x); d = np.minimum((c+up(x)-y)+n*.30+n2*.10, (y-c+low(x))+n*.26+n2*.09)
        d2 = np.minimum(d, ss(.84, .60, abs(x))*.5-.06+n2*.12); P = r.uniform((-.95, -.1), (.95, 1.7), (70, 2)); D_ = np.stack([np.maximum(np.hypot(x+n2*.05-a, y+n*.06-b), 1.12*np.maximum(abs((x-a)*math.cos(c_)+(y-b)*math.sin(c_)), abs((y-b)*math.cos(c_)-(x-a)*math.sin(c_)))) for (a, b), c_ in zip(P, np.random.default_rng(seed+9).uniform(0, 1.5, 70))]); o = np.argsort(D_, 0)[:2]; d1, dd = np.take_along_axis(D_, o, 0); i = o[0]; g = np.random.default_rng(seed+5).uniform(-1, 1, (70, 3))
        ed = (dd-d1); s = .50*g[i, 2]+(x-P[i, 0])*2.6*g[i, 0]+(y-P[i, 1])*2.6*(g[i, 1]+.35)+n2*.9+n*.5; rim = ss(.15, .0, (c+up(x)-y)+n*.30+n2*.10); some = (np.sin(i*37.7+3)*.5+.5 > .45); dark = np.clip(np.maximum(ss(.045, .004, ed)*.42*some, rim*.92)+np.clip(-s-.05, 0, 1)*.50, 0, .95); light = np.clip(s, 0, 1)*.46*(1-rim); k = ss(-.012, .022, d2)*np.where(y < c, ss(-.03, .20, d+n2*.3), 1)
        # short cracks run on from its edge
        N = net(m, m, px, px, seed+31, 1.7, lambda y: .27, .14, .022, .22, .5)[0][:, ::1]; N = np.rot90(N, 1)[::-1]*ss(-.34, -.02, d)*ss(.80, .66, abs(x)); q = np.maximum(dark*k, N*.8*(1-k)); return .5-.5*q+.5*light*k*(1-q), np.clip(1-ss(-.30, .5, d), 0, 1)
    H1 = hole(51, lambda x: .92+.42*x, lambda x: .34+.0*x, lambda x: .40+.1*x); H2 = hole(64, lambda x: .84+.16*np.sin(x*4+.6)+.10*x, lambda x: .28+.16*np.exp(-((x-.15)/.3)**2), lambda x: .24+.08*np.cos(x*5))
    L = np.full((192, w), .5); L[:, 400:792] = 1; L[:, :192], L[:, 400:592] = H1; L[:, 200:392], L[:, 600:792] = H2; L[10:90, 1000:2024] = T; save(out, 'pier_crack', np.repeat(np.concatenate([A, L], 0)[..., None], 3, 2), 90)
if __name__ == '__main__':
    out, *what = sys.argv[1:]
    for f in what or ('deck', 'crack'): globals()[f](out)
