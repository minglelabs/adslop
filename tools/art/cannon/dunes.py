"""The desert of the eighth map, painted without Blender:  python dunes.py <site/assets/cannon> [hills] [road] [sky] [gates] [marks]
hills: mountains around the first road, washed out by rain that is counted drop by drop; skull_rise.webp = how high the ground is (one grey step is TOP/255), skull_hills.webp = the same ground seen from straight above with its light and shadow already in it
road: one piece of the first road, 10.24 wide and 24 long, that fits onto itself.  sky: half a turn of sky.  gates: the ground of the second road, near (fine) and far (coarse).  marks: cracks and the crater, as light and dark
Lengths are the game's (SKULL in site/shooter.html): x right, z towards the player."""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter as blur, map_coordinates, zoom
def hexc(h): return np.array([int(h[i:i+2], 16) for i in (1, 3, 5)], float)/255
def lin(c): return np.asarray(c)**2.2
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mixc(a, b, k): return a+(b-a)*np.clip(k, 0, 1)[..., None]
def noise(h, w, cy, cx, seed, octaves=1, gain=.5):
    """smooth noise 0..1 that repeats at all four edges; cy, cx = cells of the first octave"""
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.; tot = 0
    for _ in range(octaves):
        g = r.random((cy, cx)); y = np.arange(h)/h*cy; x = np.arange(w)/w*cx; i = y.astype(int); j = x.astype(int); fy = (y-i)[:, None]; fx = x-j; fy = fy**3*(fy*(fy*6-15)+10); fx = fx**3*(fx*(fx*6-15)+10); i2 = (i+1) % cy; j2 = (j+1) % cx
        out += amp*((g[np.ix_(i, j)]*(1-fx)+g[np.ix_(i, j2)]*fx)*(1-fy)+(g[np.ix_(i2, j)]*(1-fx)+g[np.ix_(i2, j2)]*fx)*fy); tot += amp; amp *= gain; cy *= 2; cx *= 2
    return out/tot
def save(out, name, rgb, q=80, **o): Image.fromarray((np.clip(rgb, 0, 1)*255+.5).astype(np.uint8)).save('%s/%s.webp' % (out, name), quality=q, method=6, **o); print(name, rgb.shape[1], 'x', rgb.shape[0], os.path.getsize('%s/%s.webp' % (out, name)), 'bytes', flush=True)
# ---- the hills. The square runs from X0 to X0+SIZE and from Z0 to Z0+SIZE; between ZT and ZT+PER the ground repeats, so the game can lay that stretch again and again under the flying cannon
X0, Z0, SIZE, PER, ZT, TOP, N = -104., -204., 208., 96., -92., 26., 1040
SUN = np.array([-1.25, 1.12, -.95])                                      # where the sun stands: far to the left, behind the hills
def roof(X, Z, a, b, ha, hb, slope, o=None):
    """a ridge from a to b, its height falling from ha to hb, its sides falling off with this slope"""
    dx, dz = b[0]-a[0], b[1]-a[1]; k = np.clip(((X-a[0])*dx+(Z-a[1])*dz)/(dx*dx+dz*dz+1e-9), 0, 1); return ha+(hb-ha)*k**.8-slope*np.hypot(X-a[0]-dx*k, Z-a[1]-dz*k)
def massif(X, Z, x, z, h, r, seed, arms=5, slope=1.0):
    """a peak with ridges running down from it, and smaller ridges running down from those"""
    q = np.random.default_rng(seed); H = np.full(X.shape, -99.); a0 = q.uniform(0, 6.28)
    for i in range(arms):
        a = a0+i*6.283/arms+q.uniform(-.35, .35); l = r*q.uniform(.75, 1.15); p = (x, z); hp = h; n = 3
        for s in range(n):
            a += q.uniform(-.45, .45); e = (p[0]+np.cos(a)*l/n, p[1]+np.sin(a)*l/n); he = h*(1-(s+1)/n)**1.15*q.uniform(.85, 1.1); H = np.maximum(H, roof(X, Z, p, e, hp, he, slope*q.uniform(.9, 1.15)))
            if s < 2:
                for sd in (-1, 1): b = a+sd*q.uniform(.75, 1.15); m = l*q.uniform(.22, .40); H = np.maximum(H, roof(X, Z, e, (e[0]+np.cos(b)*m, e[1]+np.sin(b)*m), he, he*.15, slope*1.1))
            p, hp = e, he
    return H
# x, z, height, reach: the ones the ad's camera sees behind the skeleton's right shoulder, then the ones it passes in flight and the lower hills on the right
PEAKS = [(-33, -58, 15.5, 21, 3), (-25, -79, 18.5, 20, 7), (-58, -72, 22, 27, 11), (-30, -30, 9.5, 17, 5), (-19.5, -14, 5.4, 11, 21), (-52, -34, 14, 22, 9), (-48, -6, 15, 22, 13), (-74, -20, 20, 28, 17), (-82, -56, 23, 30, 19), (-21, -46, 4.6, 9, 23), (-92, -88, 22, 28, 29),
         (30, -26, 8.5, 17, 31), (47, -52, 14, 22, 37), (27, -66, 8, 16, 41), (62, -20, 16, 24, 43), (72, -78, 20, 28, 47), (44, -88, 13, 20, 53), (88, -44, 21, 28, 59)]
FAR = [(-62, -128, 20, 27, 61), (-90, -150, 25, 32, 67), (-48, -168, 21, 28, 71), (-20, -192, 23, 30, 73), (12, -186, 20, 27, 79), (30, -128, 13, 21, 83), (46, -160, 22, 30, 89), (74, -130, 22, 30, 97), (84, -178, 26, 34, 101), (-78, -196, 27, 34, 103), (-38, -122, 9, 15, 107), (14, -150, 7, 13, 109)]
def way(z):
    """the middle of the red road behind the skeleton: straight, then away to the left"""
    d = np.maximum(0, -82-z); return -d*d/250.
def rain(H, drops, steps, seed, cell):
    """drops run downhill, take ground where they are fast and leave it where they slow down. All drops of a batch move at the same time"""
    r = np.random.default_rng(seed); h, w = H.shape; F = H.copy()
    for _ in range(max(1, drops//40000)):
        n = 40000; y, x = r.uniform(1, h-3, n), r.uniform(1, w-3, n); vy = np.zeros(n); vx = np.zeros(n); v = np.ones(n); wat = np.ones(n); sed = np.zeros(n)
        for s in range(steps):
            i, j = y.astype(int), x.astype(int); fy, fx = y-i, x-j; k = i*w+j; G = F.ravel(); a, b, c, d = G[k], G[k+1], G[k+w], G[k+w+1]; gx = (b-a)*(1-fy)+(d-c)*fy; gy = (c-a)*(1-fx)+(d-b)*fx; z0 = a*(1-fx)*(1-fy)+b*fx*(1-fy)+c*(1-fx)*fy+d*fx*fy
            vx = vx*.25-gx*.75; vy = vy*.25-gy*.75; l = np.hypot(vx, vy)+1e-9; vx /= l; vy /= l; y2 = np.clip(y+vy, 1, h-3); x2 = np.clip(x+vx, 1, w-3); i2, j2 = y2.astype(int), x2.astype(int); f2, e2 = y2-i2, x2-j2; k2 = i2*w+j2; z1 = G[k2]*(1-e2)*(1-f2)+G[k2+1]*e2*(1-f2)+G[k2+w]*(1-e2)*f2+G[k2+w+1]*e2*f2; dz = z1-z0
            cap = np.maximum(-dz, .012*cell)*v*wat*5.; give = np.where(dz > 0, np.minimum(dz, sed), np.maximum(0, sed-cap)*.10); take = np.where(dz > 0, 0, np.minimum(np.maximum(0, cap-sed)*.26, -dz)); q = give-take; sed -= q
            D = np.bincount(np.concatenate([k, k+1, k+w, k+w+1]), np.concatenate([q*(1-fx)*(1-fy), q*fx*(1-fy), q*(1-fx)*fy, q*fx*fy]), h*w).reshape(h, w); F += np.clip(D, -.05*cell, .035*cell)          # many drops may stand in one place: together they move no more than this
            v = np.sqrt(np.maximum(0, v*v-dz*6)); v = np.clip(v, .2, 3); wat *= .975; y, x = y2, x2
    return F
def heights():
    c = SIZE/N; x = X0+(np.arange(N)+.5)*c; z = Z0+(np.arange(N)+.5)*c; X, Z = np.meshgrid(x, z); per = round(PER/c)
    # noise that repeats with the hills: made for one stretch of PER and laid down again
    def pn(cy, cx, seed, o): a = noise(per, N, cy, cx, seed, o); k = (np.round((Z[:, 0]-ZT)/c-.5).astype(int)) % per; return a[k]
    wx, wz = (pn(5, 11, 1, 3)-.5)*9, (pn(5, 11, 2, 3)-.5)*9; A, B = X+wx, Z+wz; H = np.full(X.shape, -9.)
    for px, pz, h, r, s in PEAKS:
        for q in (-2, -1, 0, 1): zz = pz+q*PER; H = np.maximum(H, massif(A, B, px, zz, h, r, s)) if zz > Z0-40 else H
    near = H; E = np.full(X.shape, -9.)
    for px, pz, h, r, s in FAR: E = np.maximum(E, massif(A, B, px, pz, h, r, s))
    k = ss(-94, -104, Z); H = near*(1-k)+np.maximum(E, near-9)*k
    road = np.abs(X-way(Z)); keep = ss(6.2, 15, road); H = np.where(H > 0, H*keep, H)
    H = 1.25*np.log1p(np.exp(np.clip(H/1.25, -30, 30)))-.02                       # the foot runs out softly into the sand
    H = H*keep; H = H*(1+.10*(pn(16, 34, 3, 3)-.5)*ss(1, 5, H)); lim = np.maximum(0, road-6.4)*.80*(1+.35*(pn(12, 26, 6, 3)-.5)); H = np.where(H > lim-1.2, lim-1.2+1.2*(1-np.exp(-np.maximum(0, H-lim+1.2)/1.2)), H)      # nowhere does a slope rise from the road like a wall
    H = rain(np.maximum(H, 0), 520000, 46, 7, c); H = H+.18*(blur(H, 1.2)-H)
    H += (pn(7, 15, 4, 2)-.5)*.55*ss(5.6, 12, road)                                    # low waves in the sand
    return np.maximum(H, 0)*ss(5.0, 6.6, road)
def lit(H, c, wind=0):
    """how much sun and how much sky every place gets"""
    h, w = H.shape; gz, gx = np.gradient(H, c); l = np.sqrt(1+gx*gx+gz*gz); s = SUN/np.linalg.norm(SUN); nl = np.clip((-gx*s[0]+s[1]-gz*s[2])/l, 0, 1); sh = np.zeros(H.shape)
    def shift(A, dy, dx): return map_coordinates(A, [np.clip(np.arange(h)[:, None]+dy, 0, h-1)*np.ones((1, w)), np.clip(np.arange(w)[None]+dx, 0, w-1)*np.ones((h, 1))], order=1)
    for da, up in ((-.05, .95), (0, 1), (.05, 1.06)):
        a = np.arctan2(s[2], s[0])+da; d = np.array([np.sin(a), np.cos(a)]); drop = s[1]/np.hypot(s[0], s[2])*c*up; S = H.copy(); n = 1
        for _ in range(8): S = np.maximum(S, shift(S, d[0]*n, d[1]*n)-drop*n); n *= 2
        sh += (S <= H+.10)/3
    B = blur(H, 1.5); ao = np.zeros(H.shape)
    for i in range(10):
        a = i*.6283; m = np.zeros(H.shape)
        for r in (2, 4, 8, 15, 28): m = np.maximum(m, (shift(B, np.sin(a)*r, np.cos(a)*r)-B)/(r*c))
        ao += (1-m/np.sqrt(1+m*m))/10
    return nl, blur(sh, .8), ao, gx, gz
def hills(out):
    H = heights(); c = SIZE/N; print('highest', H.max().round(1), flush=True); g = zoom(H, 256/N, order=1); save(out, 'skull_rise', np.repeat((g/TOP)[..., None], 3, 2), 100, lossless=True)
    nl, sh, ao, gx, gz = lit(H, c); up = 2048/N; big = lambda a: zoom(a, up, order=1)[:2048, :2048]; steep = np.hypot(gx, gz); cur = H-blur(H, 2.2); cu2 = H-blur(H, 7)
    M = 2048; n1 = noise(M, M, 64, 64, 11, 4); n2 = noise(M, M, 260, 260, 12, 3); n3 = noise(M, M, 14, 14, 13, 4)
    # streaks: fine noise dragged downhill
    y, x = np.mgrid[0:M, 0:M].astype(np.float32); G = np.stack([big(blur(gz, 2)), big(blur(gx, 2))]); L = np.sqrt((G*G).sum(0))+1e-6; G = G/L; acc = np.zeros((M, M)); py, px = y.copy(), x.copy(); src = noise(M, M, 512, 512, 14, 2)
    for i in range(12): acc += src[py.astype(int) % M, px.astype(int) % M]; py -= G[0]*1.6; px -= G[1]*1.6
    streak = (acc/12-.5)*3.2; st = big(steep); rock = ss(.30, .72, st+(n1-.5)*.30+(n3-.5)*.25); cv = big(cur); c2 = big(cu2)
    sand = mixc(hexc('#e6bd88'), hexc('#d3a46f'), n3*.9+(n2-.5)*.25); stone = mixc(hexc('#a07850'), hexc('#7c5a3a'), n1*.8+streak*.35+.1); alb = lin(mixc(sand, stone, rock)); alb = alb*(1+(streak*.16*rock+(n2-.5)*.10)[..., None])
    sunl = big(nl*sh); aob = np.clip(big(ao), 0, 1)
    col = alb*(sunl[..., None]*np.array([1.18, 1.00, .76])*1.02+(aob**1.5)[..., None]*np.array([.40, .42, .47])*.92)
    col *= (1+np.clip(cv*2.6, -.45, .75)*ss(.15, .6, st)+np.clip(c2*.22, -.25, .30))[..., None]                       # edges catch the light, gullies hold the dark
    save(out, 'skull_hills', np.clip(col, 0, 1)**(1/2.2), 74)
# ---- one piece of the first road
def road(out):
    W, L = 10.24, 24.; w, h = 832, 1952; x = (np.arange(w)+.5)/w*W-W/2; z = (np.arange(h)+.5)/h*L; X, Z = np.meshgrid(x, z); n = lambda cx, s, o: noise(h, w, round(cx*L/W), cx, s, o)
    a, b, c, d = n(3, 1, 5), n(9, 2, 4), n(120, 3, 2), n(2, 4, 4); edge = np.abs(X)
    base = mixc(hexc('#8d8086'), hexc('#7d7078'), b*1.1); base *= (1+(c-.5)*.10+(a-.5)*.12)[..., None]
    lane = .5+.5*np.cos(X*1.40); base *= (1-.05*lane)[..., None]                                                         # the wheels of long ago
    dust = ss(.52, .74, a*.62+b*.30+ss(2.4, 4.4, edge)*.20+(d-.5)*.25); base = mixc(base, hexc('#b98f63')*(.94+.16*c)[..., None], dust*.74)
    crack = np.abs(n(5, 6, 4)-.5); base *= (1-.20*ss(.010, .0, crack)*ss(.45, .6, b))[..., None]
    p = 6.; q = (Z % p); dash = ss(.115, .092, edge)*ss(0, .05, q-1.4)*ss(4.45, 4.40, q); worn = ss(.30, .52, b*.6+c*.5); base = mixc(base, hexc('#ddd6d2'), dash*(.40+.55*worn))
    side = ss(4.42, 4.56, edge+(b-.5)*.16); sand = mixc(hexc('#dcb381'), hexc('#c99a68'), a*.8+(c-.5)*.3); base = mixc(base, hexc('#a3825f')*(.95+.1*c)[..., None], ss(4.28, 4.42, edge+(b-.5)*.2)*(1-side)*.8); base = mixc(base, sand, side); save(out, 'skull_road', base, 74)
# ---- the sky: half a turn from left (-90) to right (90), from 30 degrees above the horizon (top) to 4 below it. The game's cameras never look higher
def sky(out):
    w, h, S = 2560, 484, 2560/180.; el = 30-(np.arange(h)+.5)/S; az = (np.arange(w)+.5)/S-90; E = np.repeat(el[:, None], w, 1); Az = np.repeat(az[None], h, 0); r = np.random.default_rng(12)
    C = mixc(hexc('#a9d3e0'), hexc('#3fa2cc'), ss(3, 17, E)); C = mixc(C, hexc('#2f93c4'), ss(16, 30, E)*.8)
    veil = noise(h, w, 4, 14, 31, 5); C = mixc(C, hexc('#eef4f6'), ss(.46, .74, veil)*.55)
    def puff(cx, cy, q, lit_, lo, hi, a):
        """one round tuft of cloud, bright where the sun falls on it"""
        x0, x1 = max(0, int((cx-q*1.05+90)*S)), min(w, int((cx+q*1.05+90)*S)+1); y0, y1 = max(0, int((30-cy-q)*S)), min(h, int((30-cy+q)*S)+1)
        if x1 <= x0 or y1 <= y0: return
        X, Y = (Az[y0:y1, x0:x1]-cx)/q, (E[y0:y1, x0:x1]-cy)/q; d = np.hypot(X, Y); n = fine[y0:y1, x0:x1]-.5; m = ss(1.0, .70, d+n*.62)*a; up = np.clip(.52+.46*(Y*.86-X*.42)+n*.55+lit_, 0, 1); C[y0:y1, x0:x1] = mixc(C[y0:y1, x0:x1], mixc(lo, hi, ss(.08, .82, up)), m)
    fine = noise(h, w, 22, 116, 33, 5, .62)
    def heap(cx, cy, W, H, n, haze):
        """a heap of tufts on a flat foot: big ones below and in the middle, small ones on top and at the ends"""
        lo, hi = mixc(hexc('#93a9c0'), hexc('#c9d3d6'), np.array(haze)), mixc(hexc('#ffffff'), hexc('#f4efe6'), np.array(haze)); L = []
        for _ in range(n):
            u = r.uniform(-1, 1); top = (1-abs(u)**1.7)*(.55+.45*np.cos(u*5+cx)); v = r.uniform(0, 1)**.8*max(.08, top); q = H*(.20+.24*(1-v))*r.uniform(.75, 1.2)*(1-.45*abs(u)); L.append((cx+u*W, cy+v*H, q, v))
        for x, y, q, v in sorted(L, key=lambda t: -t[1]): puff(x, y, q, (v-.55)*.46, lo, hi, .93)
        for _ in range(int(n*.5)): puff(cx+r.uniform(-1, 1)*W, cy+r.uniform(-.10, .06)*H, H*r.uniform(.10, .2), -.36, lo, hi, .5)                      # the foot lies in its own shade
    for i in range(16): heap(-96+i*12.6+r.uniform(-4, 4), r.uniform(1.6, 3.2), r.uniform(4, 9), r.uniform(1.2, 2.6), 26, .62)                                       # low and far away, half lost in the haze
    for i in range(11): heap(-98+i*19+r.uniform(-5, 5), r.uniform(6.2, 8.6), r.uniform(7, 12), r.uniform(3.2, 5), 46, .26)
    # the big ones: over the left peaks, behind the skull and on the right, with blue between them
    for cx, cy, W, H, n in ((-84, 15, 15, 8, 90), (-57, 15.5, 11, 8, 80), (-28, 13.5, 11, 9.5, 95), (-13, 19, 10, 7, 70), (10, 14.5, 9, 8, 80), (27, 19, 11, 8, 80), (52, 13, 15, 10, 100), (80, 16, 14, 10, 90), (-41, 24, 9, 5, 46), (-2, 27, 14, 5, 60), (40, 27, 12, 5, 50)): heap(cx, cy, W, H, n, .04)
    C = mixc(C, hexc('#dcd3c4'), ss(5.5, -1.5, E)*.86); save(out, 'skull_sky', C, 80)
# ---- the ground of the second road. near: x -12..12, z -16..14; far: x -64..64, z -112..16
def gates(out):
    for name, w, h, x0, x1, z0, z1, q in (('near', 1536, 1920, -12, 12, -16, 14, 76), ('far', 512, 512, -64, 64, -112, 16, 80)):
        x = x0+(np.arange(w)+.5)/w*(x1-x0); z = z0+(np.arange(h)+.5)/h*(z1-z0); X, Z = np.meshgrid(x, z); k = (x1-x0)/24.; n = lambda c, s, o: noise(h, w, max(1, round(c*(z1-z0)/(x1-x0))), c, s, o); a, b, c, f = n(5, 21, 5), n(14, 22, 4), n(260 if name == 'near' else 200, 23, 1), n(3, 24, 3)
        sand = mixc(hexc('#e4b98a'), hexc('#d5a473'), a*.9+(b-.5)*.4); sand *= (1+(c-.5)*.05)[..., None]; e = np.abs(X); wave = .5+.5*np.sin(X*.9+Z*.55+(a-.5)*9); sand *= (1+(wave-.5)*.05)[..., None]
        way_ = mixc(hexc('#a2928f'), hexc('#8f7f80'), b*.9+(a-.5)*.5); way_ *= (1+(c-.5)*.06)[..., None]; lo = ss(3.9, 3.0, e+(b-.5)*1.6); way_ = mixc(way_, hexc('#c9a27a'), (1-lo)*ss(.40, .66, a*.6+f*.4)*.85+ss(.60, .80, b*.6+a*.5)*.22)
        if name == 'near':
            ln = ss(.062, .046, np.abs(e-1.5)); worn = ss(.18, .36, b*.6+c*.35); way_ = mixc(way_, hexc('#efe6df'), ln*(.55+.42*worn)*ss(-5.9, -5.5, Z))
        g = mixc(way_, hexc('#8d6a4c'), ss(3.62, 3.74, e+(b-.5)*.08)*.55); col = mixc(g, sand, ss(3.72, 3.92, e+(b-.5)*.25)); save(out, 'gates_'+name, col, q)
# ---- marks on the road: red = how dark, green = how it glows, blue = how late it shows (0 at once). Left: a net of cracks around the skeleton; right: the crater under the sword
def marks(out):
    m = 768; y, x = (np.mgrid[0:m, 0:m]+.5)/m*2-1; r = np.random.default_rng(8); wob = (noise(m, m, 22, 22, 4, 3)-.5)*.05; wo2 = (noise(m, m, 22, 22, 5, 3)-.5)*.05; g = 8; P = np.array([((i+r.uniform(.12, .88))/g*2.4-1.2, (j+r.uniform(.12, .88))/g*2.4-1.2) for i in range(g) for j in range(g)])
    D = np.sort(np.stack([np.hypot(x+wob-a, y+wo2-b) for a, b in P]), 0); e = (D[1]-D[0]); R = np.hypot(x, y); w = .050*(1.15-R)+.010; dark = ss(w, w*.55, e)*ss(1.0, .78, R+(noise(m, m, 6, 6, 6, 2)-.5)*.5); glow = ss(w*.50, w*.05, e)*ss(.95, .5, R+(noise(m, m, 6, 6, 9, 2)-.5)*.4); A = np.stack([dark, glow, np.clip(R, 0, 1)], 2)
    a = np.arctan2(y, x); q = 0; gl = 0
    for i in range(26): b = r.uniform(-np.pi, np.pi); l = r.uniform(.45, .98); d = np.abs((a-b+(noise(m, m, 9, 9, 30+i, 2)-.5)*.5+np.pi) % (2*np.pi)-np.pi)*R; t = .030*(1-R/l)+.002; q = np.maximum(q, ss(t, t*.4, d)*(R < l)); gl = np.maximum(gl, ss(t*.45, 0, d)*(R < l*.8))
    n = noise(m, m, 12, 12, 40, 4); scorch = ss(.62, .10, R+(n-.5)*.35)*.72; B = np.stack([np.maximum(q, scorch), np.maximum(gl*ss(.8, .2, R), ss(.20, .02, R+(n-.5)*.16)), np.clip(R, 0, 1)], 2); save(out, 'skull_marks', np.concatenate([A, B], 1), 82)
if __name__ == '__main__':
    out, *what = sys.argv[1:]
    for f in what or ('hills', 'road', 'sky', 'gates', 'marks'): globals()[f](out)
