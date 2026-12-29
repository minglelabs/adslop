"""The desert road of the thirteenth map, painted without Blender:  python gold_land.py <site/assets/cannon> [hills] [near]
hills: the plain and the bare hills round it; gold_rise.webp = how high the ground is (one grey step is TOP/255), gold_hills.webp = the same ground seen from straight above with its light and shadow already in it
near:  the road itself, finer: asphalt under drifting sand, the painted lines, the tops of the two ledges and the shade they throw
Lengths are the game's (GOLD in site/shooter.html): x right from the middle of the road, z towards the player, 0 at the big cannon."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates, zoom
import dunes
from dunes import hexc, lin, ss, mixc, save, horn, rain
SUN = np.array([-.56, 1., .57])/np.linalg.norm([.56, 1., .57])                    # measured on the ad's shadows: a thing one high throws them .56 to the right and .57 up the road
BOX, TOP, N = (-40., -58., 82., 82.), 9., 1024                                      # x0, z0, width, depth of the plain
NEAR, PX = (-8., -36., 16., 48.), 48                                               # and of the road, points per unit
def vn(X, Z, cell, seed, o=1, gain=.5):
    """smooth noise 0..1 that depends on the place alone, so both pictures show the same ground"""
    out, amp, tot = 0., 1., 0.
    for k in range(o):
        g = np.random.default_rng(seed*31+k).random((64, 64)); u, v = X/cell*2**k+.37*k, Z/cell*2**k+.61*k; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u-i, v-j
        a = a*a*a*(a*(a*6-15)+10); b = b*b*b*(b*(b*6-15)+10); i %= 64; j %= 64; i2, j2 = (i+1) % 64, (j+1) % 64
        out = out+amp*((g[j, i]*(1-a)+g[j, i2]*a)*(1-b)+(g[j2, i]*(1-a)+g[j2, i2]*a)*b); tot += amp; amp *= gain
    return out/tot
# x, z, height, reach, seed: low bare hills that begin a little way off the road and close the view behind it
PEAKS = [(-15.5, -40, 5.2, 8, 3), (-13.2, -33.5, 2.6, 4.6, 5), (-22, -34, 6.0, 9, 7), (-31, -28, 5.4, 9, 9), (-26, -48, 7.6, 11, 11), (-37, -42, 8.4, 11, 13), (-12.5, -52, 5.2, 8, 15), (-20, -20, 3.0, 6, 17), (-38, -14, 4.6, 8, 19), (-29, -8, 2.4, 5, 21), (-37, 6, 4, 7, 23),
         (15.0, -39, 5.4, 8, 31), (13.6, -31.5, 2.5, 4.6, 33), (22, -32, 5.6, 9, 35), (31, -36, 7.4, 11, 37), (24, -48, 7.8, 11, 39), (12.5, -53, 5.0, 8, 41), (38, -24, 6.4, 9, 43), (21, -18, 2.4, 5, 45), (33, -10, 3.4, 7, 47), (38, 4, 4.4, 7, 49), (0, -60, 4.4, 8, 51), (-5, -57, 3.4, 6, 53), (7, -58, 3.8, 6, 55)]
def heights():
    c = BOX[2]/N; x = BOX[0]+(np.arange(N)+.5)*c; z = BOX[1]+(np.arange(N)+.5)*c; X, Z = np.meshgrid(x, z); A, B = X+(vn(X, Z, 5, 1, 3)-.5)*3.0, Z+(vn(X, Z, 5, 2, 3)-.5)*3.0; H = np.full(X.shape, -9.)
    for px, pz, h, r, s in PEAKS: H = np.maximum(H, horn(A, B, px, pz, h, r, s, side=.98))
    keep = ss(6.4, 9.6, np.abs(X)); far = ss(-54.5, -57.5, Z); H = np.where(H > 0, H*np.maximum(keep, far), H); H = .8*np.log1p(np.exp(np.clip(H/.8, -30, 30)))-.02
    H += ((1-2*np.abs(vn(X, Z, 2.4, 3)-.5))*.55+(1-2*np.abs(vn(X, Z, 1.1, 5)-.5))*.30-.42)*ss(.5, 3, H)*.8; H = np.maximum(H, 0)
    L = zoom(H, .5, order=1); G = rain(L, 200000, 40, 7, c*2); H = np.maximum(0, H+blur(zoom(G-L, 2, order=1), 1.)*.95); H += ((vn(X, Z, 7, 11, 2)-.5)*.34+(vn(X, Z, 2.2, 12, 2)-.5)*.10)*ss(4.6, 7, np.abs(X)); return np.maximum(H, 0)*ss(4.4, 6.2, np.abs(X)), X, Z, c
def shades(H, c):
    """how much sun and how much sky every place gets"""
    h, w = H.shape; gz, gx = np.gradient(H, c); l = np.sqrt(1+gx*gx+gz*gz); nl = np.clip((-gx*SUN[0]+SUN[1]-gz*SUN[2])/l, 0, 1); d = np.array([SUN[2], SUN[0]])/np.hypot(SUN[0], SUN[2]); drop = SUN[1]/np.hypot(SUN[0], SUN[2])*c
    def shift(A, y, x): return map_coordinates(A, [np.clip(np.arange(h)[:, None]+y, 0, h-1)*np.ones((1, w)), np.clip(np.arange(w)[None]+x, 0, w-1)*np.ones((h, 1))], order=1)
    S, n = H.copy(), 1
    for _ in range(7): S = np.maximum(S, shift(S, d[0]*n, d[1]*n)-drop*n); n *= 2
    sh = blur((S <= H+.05).astype(float), 1.0); B = blur(H, 1.5); ao = np.zeros(H.shape)
    for i in range(10):
        a = i*.6283; m = np.zeros(H.shape)
        for r in (2, 4, 8, 16, 30): m = np.maximum(m, (shift(B, np.sin(a)*r, np.cos(a)*r)-B)/(r*c))
        ao += (1-m/np.sqrt(1+m*m))/10
    return nl, sh, ao, gx, gz
def grain(X, Z):
    """the bare ground: sand of two tones, long soft streaks, small stains"""
    n, m = vn(X, Z, 6.5, 21, 3), vn(X, Z, 1.7, 22, 3); s = vn(X*.55+Z*.32, Z*1.5-X*.9, 1.5, 23, 3); return lin(mixc(mixc(hexc('#d2a474'), hexc('#e6bd8d'), n*1.1+m*.35-.22), hexc('#c0915f'), ss(.60, .86, s)*.32))*(1+(vn(X, Z, .24, 24, 2)-.5)*.09)[..., None]
def stones(col, X, Z, px, seed, many, big, free):
    """little stones, each with a light side and its shade; free(x, z) says where they may lie"""
    r = np.random.default_rng(seed); x0, z0 = X[0, 0], Z[0, 0]; h, w = X.shape
    for _ in range(many):
        x, z = x0+r.random()*w/px, z0+r.random()*h/px; s = big*r.uniform(.35, 1)**1.6
        if not free(x, z): continue
        i, j = int((z-z0)*px), int((x-x0)*px); q = int(s*px*3.4)+2
        if i < q or j < q or i > h-q-1 or j > w-q-1: continue
        a, b = X[i-q:i+q+1, j-q:j+q+1]-x, Z[i-q:i+q+1, j-q:j+q+1]-z; t = r.uniform(0, 3.14); u, v = (a*np.cos(t)+b*np.sin(t))/s, (b*np.cos(t)-a*np.sin(t))/(s*r.uniform(.6, .9)); d = np.hypot(u, v)*(1+.16*np.sin(np.arctan2(v, u)*3+t*5)); g = .9/(px*s)
        e = np.hypot((a-.40*s)/s, (b+.42*s)/(s*.9)); C = col[i-q:i+q+1, j-q:j+q+1]; k = ss(1.25+g, .75-g, e)*.52; C *= (1-k*np.array([.42, .47, .50])[:, None, None]).transpose(1, 2, 0)
        lit = np.clip(.60-.62*(a*.70-b*.70)/s, .16, 1.3); C[:] = mixc(C, lin(hexc('#b98a60'))*lit[..., None]*1.15, ss(1+g, 1-g, d))
def hills(out):
    H, X, Z, c = heights(); print('highest', H.max().round(2), flush=True); save(out, 'gold_rise', np.repeat((zoom(H, 256/N, order=1)/TOP)[..., None], 3, 2), 100, lossless=True)
    nl, sh, ao, gx, gz = shades(H, c); M = 2048; big = lambda a: zoom(a, M/N, order=1); x = BOX[0]+(np.arange(M)+.5)*BOX[2]/M; X, Z = np.meshgrid(x, BOX[1]+(np.arange(M)+.5)*BOX[3]/M); st = big(np.hypot(gx, gz)); hb = big(H); cur = big(H-blur(H, 2.0)); cu2 = big(H-blur(H, 6))
    n1, n3 = vn(X, Z, 1.1, 31, 4), vn(X, Z, 5.2, 32, 3); rock = np.clip(ss(.34, .80, st+(n1-.5)*.35+(n3-.5)*.3), 0, 1); alb = mixc(grain(X, Z), lin(mixc(hexc('#c0916a'), hexc('#8f6644'), n1*.9+ss(.1, -.1, cu2)*.3)), rock*.88)
    sun = big(nl*sh); sky = np.clip(big(ao), 0, 1)**1.2; col = alb*(sun[..., None]*np.array([1., .93, .80])*.86/SUN[1]+sky[..., None]*np.array([.20, .215, .235]))*1.0
    col *= (1+np.clip(cur*2.2, -.30, .45)*ss(.15, .6, st)+np.clip(cu2*.30, -.22, .30)*ss(.1, .5, st))[..., None]; col = mixc(col, lin(hexc('#dcb489')), ss(1.6, .2, hb)*ss(.08, .4, st)*.30); stones(col, X, Z, M/BOX[2], 5, 1500, .30, lambda a, b: abs(a) > 5.2)
    save(out, 'gold_hills', np.clip(col, 0, 1)**(1/2.2), 76)
def near(out):
    h, w = round(NEAR[3]*PX), round(NEAR[2]*PX); X, Z = np.meshgrid(NEAR[0]+(np.arange(w)+.5)/PX, NEAR[1]+(np.arange(h)+.5)/PX); a = np.abs(X); sand = grain(X, Z)
    relief = (vn(X, Z, 7, 11, 2)-.5)*.34*ss(4.6, 7, a)+(vn(X, Z, 2.2, 12, 2)-.5)*.13*ss(3.6, 6, a)+(vn(X*.8+Z*.3, Z*1.7-X*.6, 1.2, 13, 3)-.5)*.05*ss(3.4, 5, a); gz, gx = np.gradient(relief, 1/PX); sand *= np.clip(1+(-gx*SUN[0]-gz*SUN[2])*1.35, .55, 1.5)[..., None]
    # asphalt: worn grey, warmer where dust lies on it, and the sand that has blown over its edges
    n, m, f = vn(X, Z, 3.4, 41, 3), vn(X, Z, .9, 42, 3), vn(X, Z, .055, 43, 1); road = lin(mixc(hexc('#a38f8b'), hexc('#b39f99'), n*1.2-.1))*(1+(m-.5)*.10+(f-.5)*.045)[..., None]; road = mixc(road, lin(hexc('#a98c7c')), ss(.52, .80, vn(X, Z, 2.3, 44, 3))*.55)
    # it reaches from fence to fence; outside the white lines the sand lies on it in soft, thin patches, more of it near the left fence
    b1, b2 = vn(X*.9, Z*.62, 2.1, 45, 4), vn(X, Z*.8, .62, 48, 3); out_ = ss(2.0, 2.9, a); cov = ss(.40, .74, b1+(b2-.5)*.22+.10*ss(2.6, 3.9, a)+.10*(X < 0)*ss(-3, 3, Z))*.62*out_+.10*out_; cov = np.where(Z < -9.7, 0, np.clip(cov, 0, 1)); edge = np.where(X < 0, -3.98-X, X-4.26)+(vn(X, Z, .8, 49, 3)-.5)*.30; cov = np.maximum(cov, ss(-.16, .14, edge)); col = mixc(road, sand*.98*np.where(edge > .05, 1., .93)[..., None], cov)
    # the faded line beside the fence, the dashes behind the gate. The two white lines of the road are laid over it by the game
    old = ss(.055, .025, np.abs(a-3.86))*ss(.30, .62, vn(X, Z, .5, 47, 3))*(Z > -9.7)*.50; col = mixc(col, lin(hexc('#e3cdb9')), old)
    dash = np.zeros(X.shape)
    for z in np.arange(-14.2, -40, -5.45): dash = np.maximum(dash, ss(.052, .034, np.abs(X-.02))*ss(.02, -.02, Z-z)*ss(-.02, .02, Z-z+2.15))
    col = mixc(col, lin(hexc('#efe2d8')), dash*(.90+.10*m)); stones(col, X, Z, PX, 9, 420, .085, lambda p, q: abs(p) > 4.5 and q > -40)
    # the ledges: their tops, and the shade that lies to their right
    shade = np.zeros(X.shape)
    for x1, top in ((-2.05, 1.58), (3.98, 2.27)):
        r = (X-x1)/.56; s = ss(top+.10, top-.16, r)*ss(-.01, .02, X-x1)*ss(.06, -.06, Z+9.8+r*.57); shade = np.maximum(shade, s)
    col = col*(1-shade[..., None]*(1-np.array([.40, .345, .33]))); foot = np.exp(-np.maximum(0, X-3.98)/.35)*(X > 3.98)*(Z < -9.8)+np.exp(-np.maximum(0, 2.05-a)/.30)*(a < 2.05)*(Z < -9.7); col *= (1-.26*foot)[..., None]
    for x0, x1 in ((-3.72, -2.05), (2.06, 3.98)):
        t = np.minimum(np.minimum(X-x0, x1-X), -9.8-Z); on = (t > 0).astype(float); c = lin(mixc(hexc('#94837b'), hexc('#a5938a'), n*.8+(m-.5)*.6))*(1+(f-.5)*.05)[..., None]*(1+.16*ss(.10, .03, t)*ss(0, .03, t))[..., None]; col = mixc(col, c, on)
    # towards its sides it becomes the plain round it, so that no edge is seen
    f = os.path.join(out, 'gold_hills.webp')
    if os.path.exists(f):
        P = (np.asarray(Image.open(f).convert('RGB'))/255.)**2.2; k = P.shape[0]; at = [(Z-BOX[1])/BOX[3]*k-.5, (X-BOX[0])/BOX[2]*k-.5]; col = mixc(col, np.stack([map_coordinates(P[..., i], at, order=1) for i in range(3)], -1), ss(5.7, 7.5, a))
    save(out, 'gold_near', np.clip(col, 0, 1)**(1/2.2), 80)
if __name__ == '__main__':
    out = sys.argv[1]; what = sys.argv[2:] or ['hills', 'near']
    for k in what: {'hills': hills, 'near': near}[k](out)
