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
def massif(X, Z, x, z, h, r, seed, arms=4, slope=.92):
    """a peak with a few long ridges running down from it, each with steps and knolls of its own, and shorter spurs beside them; between them broad plain faces"""
    q = np.random.default_rng(seed); H = np.full(X.shape, -99.); a0 = q.uniform(0, 6.28)
    for i in range(arms):
        a = a0+i*6.283/arms+q.uniform(-.55, .55); l = r*q.uniform(.60, 1.35); p = (x, z); hp = h; n = 4
        for s in range(n):
            a += q.uniform(-.55, .55); k = q.uniform(.7, 1.3); e = (p[0]+np.cos(a)*l*k/n, p[1]+np.sin(a)*l*k/n); he = h*(1-(s+1)/n)**1.05*q.uniform(.80, 1.18); H = np.maximum(H, roof(X, Z, p, e, hp, he, slope*q.uniform(.8, 1.2)))
            if s < 3 and q.random() < .75: b = a+q.choice((-1, 1))*q.uniform(.7, 1.3); m = l*q.uniform(.22, .50); H = np.maximum(H, roof(X, Z, e, (e[0]+np.cos(b)*m, e[1]+np.sin(b)*m), he, he*.12, slope*q.uniform(.9, 1.2)))
            p, hp = e, he
    return H
def horn(X, Z, x, z, h, r, seed, side=1.12):
    """a pointed mountain: straight ridges run down from the top, plain faces between them, and every ridge throws off a pair of smaller ones"""
    q = np.random.default_rng(seed); H = np.full(X.shape, -99.); n = q.integers(5, 7); a0 = q.uniform(0, 6.28)
    for i in range(n):
        a = a0+(i+q.uniform(-.26, .26))*6.283/n; l = r*q.uniform(.78, 1.30); m = q.uniform(.34, .58); hm = h*(1-m)*q.uniform(.86, 1.02); p = (x+np.cos(a)*l*m, z+np.sin(a)*l*m); b = a+q.uniform(-.22, .22); e = (p[0]+np.cos(b)*l*(1-m), p[1]+np.sin(b)*l*(1-m))
        H = np.maximum(H, line(X, Z, (x, z), p, h, hm, side)); H = np.maximum(H, line(X, Z, p, e, hm, 0, side))
        for k in (.35, .72):
            c = b+q.choice((-1, 1))*q.uniform(.55, .95); u = (x+(p[0]-x)*k*1.5, z+(p[1]-z)*k*1.5); hu = h-(h-hm)*k*1.5 if k*1.5 < 1 else hm*.86; t = l*q.uniform(.26, .46); H = np.maximum(H, line(X, Z, u, (u[0]+np.cos(c)*t, u[1]+np.sin(c)*t), hu*.97, hu*.97-t*h/r*1.05, side))
    return H
def line(X, Z, a, b, ha, hb, side):
    dx, dz = b[0]-a[0], b[1]-a[1]; k = np.clip(((X-a[0])*dx+(Z-a[1])*dz)/(dx*dx+dz*dz+1e-9), 0, 1); return ha+(hb-ha)*k-side*np.hypot(X-a[0]-dx*k, Z-a[1]-dz*k)
# x, z, height, reach: the first ones make the skyline that the ad shows behind the skeleton's right shoulder (their directions are measured from its picture), then the ones the camera passes in flight and the lower hills on the right
PEAKS = [(-21.5, -62, 17.5, 17, 3), (-28.5, -44, 13.6, 15, 7), (-64, -78, 23.4, 24, 11), (-37, -80, 14, 15, 5), (-38, -33, 13, 15, 21), (-19.5, -13, 5.0, 8, 25), (-54, -36, 15, 18, 9), (-49, -6, 15, 18, 13), (-76, -20, 20, 24, 17), (-84, -54, 23, 26, 19), (-94, -88, 22, 24, 29), (-27, -20, 8.5, 12, 33), (-23, -31, 10.0, 13, 35), (-16.5, -23, 5.6, 8.5, 45), (-15.5, -40, 6.4, 9, 49), (-30, -8, 8.5, 12, 51), (-19, -2, 5.0, 8, 55),
         (31, -26, 8.0, 14, 31), (47, -52, 13, 18, 37), (27, -66, 7.5, 13, 41), (62, -20, 16, 20, 43), (72, -78, 20, 24, 47), (44, -88, 14, 17, 53), (88, -44, 21, 24, 59)]
FAR = [(-62, -128, 20, 23, 61), (-90, -150, 25, 28, 67), (-60, -176, 22, 24, 71), (1.5, -157, 20.5, 19, 73), (-14, -196, 23, 24, 79), (16, -127, 15.5, 15, 83), (32, -106, 15, 16, 89), (46, -160, 22, 24, 97), (74, -130, 22, 25, 101), (84, -178, 25, 28, 103), (-80, -198, 25, 28, 107), (30, -190, 20, 22, 109)]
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
    wx, wz = (pn(9, 19, 1, 4)-.5)*4.2, (pn(9, 19, 2, 4)-.5)*4.2; A, B = X+wx, Z+wz; H = np.full(X.shape, -9.)
    for px, pz, h, r, s in PEAKS:
        for q in (-2, -1, 0, 1): zz = pz+q*PER; H = np.maximum(H, horn(A, B, px, zz, h, r, s)) if zz > Z0-40 else H
    near = H; E = np.full(X.shape, -9.)
    for px, pz, h, r, s in FAR: E = np.maximum(E, horn(A, B, px, pz, h, r, s))
    k = ss(-94, -104, Z); H = near*(1-k)+np.maximum(E, near-9)*k
    road = np.abs(X-way(Z)); keep = ss(6.2, 15, road); H = np.where(H > 0, H*keep, H)
    H = 1.25*np.log1p(np.exp(np.clip(H/1.25, -30, 30)))-.02                       # the foot runs out softly into the sand
    H = H*keep; rid = lambda cy, cx, sd: 1-2*np.abs(pn(cy, cx, sd, 1)-.5); H = H+(rid(9, 20, 3)*1.1+rid(19, 41, 5)*.85+rid(38, 82, 8)*.50-1.2)*ss(1.0, 6, H)*.85; lim = np.maximum(0, road-6.4)*.80*(1+.35*(pn(12, 26, 6, 3)-.5)); H = np.where(H > lim-1.2, lim-1.2+1.2*(1-np.exp(-np.maximum(0, H-lim+1.2)/1.2)), H)      # nowhere does a slope rise from the road like a wall
    H = np.maximum(H, 0); L_ = zoom(H, .5, order=1); R_ = rain(L_, 240000, 40, 7, c*2); H = np.maximum(0, H+blur(zoom(R_-L_, 2, order=1), 1.0)*.75); H = H+.25*(blur(H, 1.0)-H)          # the rain works on a coarser ground: few broad gullies, no combed slopes
    H += (pn(7, 15, 4, 2)-.5)*.55*ss(5.6, 12, road)                                    # low waves in the sand
    H = np.maximum(H, 0)*ss(5.0, 6.6, road); k = ss(2.1, 3.9, Z[:, 0])[:, None]; H[per:] = H[per:]*(1-k[per:])+H[:-per]*k[per:]; return H      # the last steps run into what comes before the repeated stretch: no seam where it is laid down again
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
    per = round(PER/c); more = np.concatenate([H, H[N-per:N-per+N//4]]); nl, sh, ao, gx, gz = [a[:N] for a in lit(more, c)]; up = 2048/N; big = lambda a: zoom(a, up, order=1)[:2048, :2048]; steep = np.hypot(gx, gz); cur = H-blur(H, 2.2); cu2 = H-blur(H, 7)
    M = 2048; n1 = noise(M, M, 64, 64, 11, 4); n2 = noise(M, M, 260, 260, 12, 3); n3 = noise(M, M, 14, 14, 13, 4)
    # streaks: fine noise dragged downhill
    y, x = np.mgrid[0:M, 0:M].astype(np.float32); G = np.stack([big(blur(gz, 2)), big(blur(gx, 2))]); L = np.sqrt((G*G).sum(0))+1e-6; G = G/L; acc = np.zeros((M, M)); py, px = y.copy(), x.copy(); src = noise(M, M, 512, 512, 14, 2)
    for i in range(12): acc += src[py.astype(int) % M, px.astype(int) % M]; py -= G[0]*1.6; px -= G[1]*1.6
    streak = (acc/12-.5)*3.2; st = big(steep); rock = ss(.30, .72, st+(n1-.5)*.30+(n3-.5)*.25); cv = big(cur); c2 = big(cu2)
    blown = ss(.50, .74, n3*.62+n1*.38+(noise(M, M, 30, 30, 15, 4)-.5)*.35); sand = mixc(hexc('#dcb68c'), hexc('#c99f72'), n3*.9+(n2-.5)*.25); stone = mixc(hexc('#ad8c6c'), hexc('#83674c'), n1*.7+streak*.10+.2); rock = np.clip(rock*(1-blown*.62*ss(1.35, .55, st)), 0, 1); alb = lin(mixc(sand, stone, rock)); alb = alb*(1+(streak*.05*rock+(n2-.5)*.12+(n1-.5)*.22*rock)[..., None])
    sunl = big(nl*sh); aob = np.clip(big(ao), 0, 1)
    col = alb*(sunl[..., None]*np.array([1.10, .97, .82])*.98+(aob**1.15)[..., None]*np.array([.52, .485, .445])*1.0)
    col *= (1+np.clip(cv*1.5, -.28, .55)*ss(.15, .6, st)+np.clip(c2*.20, -.22, .30))[..., None]                       # edges catch the light, gullies hold the dark
    dust = blur(noise(M, M, 9, 9, 16, 4), 3); hb = big(H); col = mixc(col, lin(hexc('#d9b88f'))*(.72+.5*sunl[..., None]), ss(.46, .74, dust)*ss(9, 1.5, hb)*ss(.10, .5, st)*.55)      # sand in the air hangs about the feet of the hills
    save(out, 'skull_hills', np.clip(col, 0, 1)**(1/2.2), 74)
# ---- one piece of the first road
def road(out):
    W, L = 10.24, 24.; w, h = 832, 1952; x = (np.arange(w)+.5)/w*W-W/2; z = (np.arange(h)+.5)/h*L; X, Z = np.meshgrid(x, z); n = lambda cx, s, o: noise(h, w, round(cx*L/W), cx, s, o)
    a, b, c, d = n(3, 1, 5), n(9, 2, 4), n(120, 3, 2), n(2, 4, 4); edge = np.abs(X)
    base = mixc(hexc('#b3a099'), hexc('#a08c86'), b*1.1); base *= (1+(c-.5)*.09+(a-.5)*.10)[..., None]
    lane = .5+.5*np.cos(X*1.40); base *= (1-.05*lane)[..., None]                                                         # the wheels of long ago
    dust = ss(.52, .74, a*.62+b*.30+ss(2.4, 4.4, edge)*.20+(d-.5)*.25); base = mixc(base, hexc('#c39d74')*(.94+.16*c)[..., None], dust*.60)
    crack = np.abs(n(5, 6, 4)-.5); base *= (1-.09*ss(.010, .0, crack)*ss(.45, .6, b))[..., None]
    p = 6.; q = (Z % p); dash = ss(.072, .056, edge)*ss(0, .05, q-1.4)*ss(4.45, 4.40, q); worn = ss(.30, .52, b*.6+c*.5); base = mixc(base, hexc('#f1ebe6'), dash*(.45+.55*worn))
    side = ss(4.42, 4.56, edge+(b-.5)*.16); sand = mixc(hexc('#cfaa7e'), hexc('#bb9264'), a*.8+(c-.5)*.3); base = mixc(base, hexc('#a3825f')*(.95+.1*c)[..., None], ss(4.28, 4.42, edge+(b-.5)*.2)*(1-side)*.8); base = mixc(base, sand, side); save(out, 'skull_road', base, 74)
# ---- the sky: half a turn from left (-90) to right (90), from 30 degrees above the horizon (top) to 4 below it. The game's cameras never look higher
def sky(out):
    w, h, S = 2560, 484, 2560/180.; el = 30-(np.arange(h)+.5)/S; az = (np.arange(w)+.5)/S-90; E = np.repeat(el[:, None], w, 1); Az = np.repeat(az[None], h, 0); r = np.random.default_rng(12)
    C = mixc(hexc('#cdd3d6'), hexc('#a4c3da'), ss(2, 10, E)); C = mixc(C, hexc('#5fb0d4'), ss(8.5, 14.5, E)); C = mixc(C, hexc('#3b93c4'), ss(14, 26, E)*.9)
    v = 1/np.tan(np.radians(np.maximum(E, 0)+7)); X = Az/57.3*v; n = lambda a, b, sd, o: map_coordinates(noise(1024, 1024, 8, 8, sd, o, .52), [(v*b*128+400*sd) % 1024, (X*a*128+300*sd) % 1024], order=1, mode='grid-wrap')
    veil = ss(.46, .72, n(1.1, 2.4, 42, 5)*.8+n(.4, .8, 43, 3)*.35); C = mixc(C, hexc('#dfe3e6'), veil*ss(16, 7, E)*.55)
    # heaps: balls lying on one another, white where they look to the upper left, blue-grey below. The two windows in the ad's sky stay open
    A = np.zeros((h, w)); B = np.zeros((h, w)); hole = lambda a, e: max(np.exp(-((a+33)/7.5)**2-((e-13.4)/2.6)**2), np.exp(-((a-2)/6.5)**2-((e-14.5)/3.0)**2)); gz = noise(h, w, 34, 180, 51, 4)
    spots = [(a+r.uniform(-4, 4), e+r.uniform(-1.6, 1.6), r.uniform(.8, 1.25)) for e in (26, 21.5, 17.2, 13.0, 9.6, 7.2) for a in np.arange(-96, 100, 13 if e > 9 else 10)+r.uniform(0, 8)]
    for a, e, k in spots:
        if hole(a, e) > .34 or r.random() < .16: continue
        sc = k*(.55+.45*min(1, e/16.)); wd, hg = 7.6*sc, 2.7*sc
        for m in range(46):
            t = r.uniform(-1, 1); u = r.random()**1.4*(1-abs(t)**1.7); ra = sc*(1.55-.75*abs(t))*r.uniform(.45, 1.1)*(1-.35*u); cx, cy = a+t*wd, e-hg*.45+u*hg*1.25; px, py, pr = (cx+90)*S, (30-cy)*S, ra*S
            y0, y1, x0, x1 = int(max(0, py-pr-3)), int(min(h, py+pr*.8+3)), int(max(0, px-pr*1.25-3)), int(min(w, px+pr*1.25+3))
            if y1 <= y0 or x1 <= x0: continue
            yy, xx = np.mgrid[y0:y1, x0:x1]; qx, qy = (xx-px)/pr/1.2, (yy-py)/pr; d = np.hypot(qx, qy)+(gz[y0:y1, x0:x1]-.5)*.55; al = ss(1.0, .80, d); sh = np.clip(.60-.34*qx*.8-.52*qy+.10*(1-d), 0, 1)*.72+.28*np.clip(.35+u*1.1, 0, 1); A[y0:y1, x0:x1] = A[y0:y1, x0:x1]*(1-al)+al; B[y0:y1, x0:x1] = B[y0:y1, x0:x1]*(1-al)+sh*al
    B = np.where(A > .01, B/np.maximum(A, .01), .6); B = blur(B, 1.6); A = blur(A, .9); cl = mixc(hexc('#9db4c8'), hexc('#c9d6e0'), ss(.18, .50, B)); cl = mixc(cl, hexc('#fbfcfc'), ss(.46, .82, B)); C = mixc(C, cl, A*(.55+.45*ss(5, 11, E))*ss(3.5, 8, E))
    C = mixc(C, hexc('#d6cbb9'), ss(6.0, -1.0, E)*.80); save(out, 'skull_sky', C, 80)
# ---- the ground of the second road. near: x -12..12, z -16..14; far: x -64..64, z -112..16
def gates(out):
    for name, w, h, x0, x1, z0, z1, q in (('near', 1536, 1920, -12, 12, -16, 14, 76), ('far', 512, 512, -64, 64, -112, 16, 80)):
        x = x0+(np.arange(w)+.5)/w*(x1-x0); z = z0+(np.arange(h)+.5)/h*(z1-z0); X, Z = np.meshgrid(x, z); k = (x1-x0)/24.; n = lambda c, s, o: noise(h, w, max(1, round(c*(z1-z0)/(x1-x0))), c, s, o); a, b, c, f = n(5, 21, 5), n(14, 22, 4), n(260 if name == 'near' else 200, 23, 1), n(3, 24, 3)
        sand = mixc(hexc('#e6bf93'), hexc('#d9ad7e'), a*.9+(b-.5)*.4); sand *= (1+(c-.5)*.05)[..., None]; e = np.abs(X); wave = .5+.5*np.sin(X*.9+Z*.55+(a-.5)*9); sand *= (1+(wave-.5)*.05)[..., None]
        way_ = mixc(hexc('#a8948d'), hexc('#957f79'), b*.9+(a-.5)*.5); way_ *= (1+(c-.5)*.06)[..., None]; lo = ss(3.9, 3.0, e+(b-.5)*1.6); way_ = mixc(way_, hexc('#c9a27a'), (1-lo)*ss(.40, .66, a*.6+f*.4)*.85+ss(.60, .80, b*.6+a*.5)*.22)
        if name == 'near':
            ln = ss(.034, .024, np.abs(e-1.5)); worn = ss(.18, .36, b*.6+c*.35); way_ = mixc(way_, hexc('#efe6df'), ln*(.55+.42*worn)*ss(-5.9, -5.5, Z))
        if name == 'near': drift = ss(.42, .72, a*.55+n(9, 31, 4)*.65-.30*ss(3.6, 1.7, X))*ss(1.5, 2.6, X)*ss(3.0, 5.5, Z+(f-.5)*3); way_ = mixc(way_, hexc('#d9b087'), np.clip(drift, 0, 1)*.88)
        g = mixc(way_, hexc('#8d6a4c'), ss(3.62, 3.74, e+(b-.5)*.08)*.55); col = mixc(g, sand, ss(3.72, 3.92, e+(b-.5)*.25)); save(out, 'gates_'+name, col, q)
# ---- marks on the road: red = how dark, green = how it glows, blue = how late it shows (0 at once). Left: a net of cracks around the skeleton; right: the crater under the sword
def marks(out):
    m = 768; y, x = (np.mgrid[0:m, 0:m]+.5)/m*2-1; r = np.random.default_rng(8); wob = (noise(m, m, 22, 22, 4, 3)-.5)*.05; wo2 = (noise(m, m, 22, 22, 5, 3)-.5)*.05; g = 8; P = np.array([((i+r.uniform(.12, .88))/g*2.4-1.2, (j+r.uniform(.12, .88))/g*2.4-1.2) for i in range(g) for j in range(g)])
    D = np.sort(np.stack([np.hypot(x+wob-a, y+wo2-b) for a, b in P]), 0); e = (D[1]-D[0]); R = np.hypot(x, y); w = .050*(1.15-R)+.010; dark = ss(w, w*.55, e)*ss(1.0, .78, R+(noise(m, m, 6, 6, 6, 2)-.5)*.5); glow = ss(w*.50, w*.05, e)*ss(.95, .5, R+(noise(m, m, 6, 6, 9, 2)-.5)*.4); A = np.stack([dark, glow, np.clip(R, 0, 1)], 2)
    # the hole of the blow: wide cracks from the middle, two broken rings of plates between them, a dark pit with fire at the bottom, the ground around it scorched red-brown
    n = noise(m, m, 12, 12, 40, 4); n2 = noise(m, m, 26, 26, 41, 3); q = 0; gl = 0; a = np.sort((np.arange(15)+r.uniform(-.32, .32, 15))/15*2*np.pi); X, Y = x+(n-.5)*.07+(n2-.5)*.03, y+(noise(m, m, 12, 12, 42, 4)-.5)*.07+(noise(m, m, 26, 26, 43, 3)-.5)*.03
    seg = lambda p, u: (lambda k: np.hypot(X-p[0]-(u[0]-p[0])*k, Y-p[1]-(u[1]-p[1])*k))(np.clip(((X-p[0])*(u[0]-p[0])+(Y-p[1])*(u[1]-p[1]))/((u[0]-p[0])**2+(u[1]-p[1])**2), 0, 1)); at = lambda b, l: (np.cos(b)*l, np.sin(b)*l)
    L = r.uniform(.55, .95, 15); I = r.uniform(.24, .33, 15); O = r.uniform(.44, .60, 15)
    for i in range(15):
        k = (i+1) % 15; w = np.clip(.030*(1.05-R/L[i]), .003, 1); d = seg(at(a[i], .03), at(a[i]+r.uniform(-.12, .12), L[i])); q = np.maximum(q, ss(w, w*.45, d)); gl = np.maximum(gl, ss(w*.5, 0, d)*ss(.52, .10, R))
        for A_, c in ((I, .017), (O, .011)):
            if r.random() < (.95 if A_ is I else .62): d = seg(at(a[i], A_[i]), at(a[k], A_[k])); q = np.maximum(q, ss(c, c*.4, d))
    pit = ss(.46, .16, R+(n-.5)*.22)*.90; stain = ss(1., .42, R+(n-.5)*.5)*.46; B = np.stack([np.maximum(np.maximum(q, pit), stain), np.maximum(np.maximum(gl*.75, ss(.17, .03, R+(n2-.5)*.14)), .24*ss(.36, .52, R)*(q < .3)), np.clip(R, 0, 1)*.8], 2); save(out, 'skull_marks', np.concatenate([A, B], 1), 82)
if __name__ == '__main__':
    out, *what = sys.argv[1:]
    for f in what or ('hills', 'road', 'sky', 'gates', 'marks'): globals()[f](out)
