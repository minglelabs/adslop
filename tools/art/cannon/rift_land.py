"""The land of the tenth map, made without Blender:  python rift_land.py <site/assets/cannon> <folder for soft pieces> [rock] [sheet] [hills] [stone] [road]
rock:  the canyon as a solid: plates of layered stone whose rims were read off the ad's flight pictures, cut out of a grid (gorge.npz; rift.py thins it out, export.py measures how open it is to the sky)
sheet: the ground round the canyon from straight above, light and shadow in it.  hills: the desert behind it as far as the mountains; its picture and its heights are drawn closer together the farther off they are (UV below)
stone: the layered rock of the walls, fits onto itself.  road: the asphalt of the broken road
Lengths are the game's (RIFT in site/shooter.html, first road): x right, y up, z towards the player, the near road breaks off at z 0, the far one begins at -7.8."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as blur, distance_transform_edt as edt, map_coordinates, zoom
import dunes
from dunes import hexc, lin, ss, mixc, noise, save
# ---- the canyon. BOX = the grid (x, y, z from .. to), STEP its width
BOX, STEP = ((-47., 27.), (-15., 1.7), (-27., 6.)), .125
FAR = [(-60, -3.4), (-46.4, -3.4), (-44.6, -6.2), (-41.6, -7.6), (-39, -10), (-35.7, -8.4), (-33.2, -12.7), (-30.6, -11.6), (-29.6, -10), (-27.9, -10.7), (-26.3, -10.8), (-24.5, -11.7), (-22.4, -11), (-20.8, -12.1), (-19.9, -14.2), (-18.7, -13.1), (-16.8, -11.8), (-14.4, -11.2), (-13.6, -12.1), (-12, -10.6), (-10, -10.1), (-8.6, -11.1), (-7.1, -10.4), (-5.7, -10), (-3.9, -9.6), (0, -9.7), (4.1, -10.2), (5, -9.8), (6.2, -9.3), (8.2, -10.4), (11, -9.6), (14.5, -11.6), (17.6, -9.6), (20.6, -7.4), (22.6, -4.2), (40, -4.2)]
STEP1 = [(-45.4, -27.5), (-45.8, -21), (-43.6, -15.6), (-39, -13.6), (-36.2, -15), (-33.4, -14.2), (-31.4, -14.9), (-28.7, -14.7), (-27, -15.1), (-24, -15.8), (-21.5, -15.3), (-19.1, -15.8), (-18.8, -18.4), (-17.2, -21.9), (-16, -21.2), (-13.4, -22.4), (-11.6, -22.6), (-10.6, -25), (-10.8, -27.5)]
STEP2 = [(-41, -27.5), (-41.6, -22), (-38, -19.4), (-33, -18.6), (-29.9, -19.1), (-25.4, -20.7), (-22.8, -24.2), (-20.6, -25.4), (-20.2, -27.5)]
NEAR = [(-60, -3.4), (-46.4, -3.4), (-44.4, .4), (-42, 2.6), (-38, 4.0), (-32, 3.0), (-30.8, 1.2), (-27.4, -1.8), (-25.4, .7), (-24.6, 3.4), (-22.8, 3.9), (-20.7, 3.0), (-18.6, .9), (-16.3, -.5), (-15, -.3), (-13.5, 0), (-11.7, -.8), (-9.2, -1.8), (-7.7, -1), (-6.5, -1.7), (-5.3, -1.2), (-3.8, -.3), (0, .1), (3.5, 0), (4.6, -.8), (6.1, -.5), (8.3, -1.4), (11, -.6), (14, .2), (18, -1.2), (20.8, -2.6), (22.6, -4.2), (40, -4.2)]
ISLES = [([(-30, -6), (-28.6, -7.6), (-27.1, -8.7), (-24.6, -8.4), (-22.9, -8.6), (-21.9, -6.9), (-22.5, -4.6), (-24, -3), (-26, -2.9), (-27.8, -3.9)], -1.0), ([(-41, -4.6), (-38, -5.8), (-35.4, -4.8), (-34.8, -2.4), (-37.6, -.6), (-41.2, -1.4)], -.7), ([(11.5, -6.6), (13.6, -7.4), (16.4, -6.2), (16, -3.9), (13.1, -3.3)], -1.5), ([(-20.4, -11.6), (-18.3, -11.8), (-17.9, -10.4), (-19.8, -9.9)], -2.1), ([(-14.2, -11.6), (-13.0, -11.8), (-11.7, -10.9), (-12.9, -9.7)], -3.1)]
def ax(i): a, b = BOX[i]; return np.arange(a, b+1e-6, STEP, np.float32)
def inside(P, x, z, k=4):
    """how far every place of the grid lies outside the outline P (inside: less than 0); the outline is drawn k times finer"""
    c = STEP/k; w, h = len(x)*k, len(z)*k; I = Image.new('1', (w, h)); ImageDraw.Draw(I).polygon([((a-x[0])/c, (b-z[0])/c) for a, b in P], fill=1); M = np.asarray(I); d = np.where(M, -edt(M), edt(~M))*c; return d.reshape(h//k, k, w//k, k).mean((1, 3)).astype(np.float32)
def ragged(P, seed, amp=.34, cut=.55):
    """an outline with the corners broken off: more points, each pushed aside a little, long straight pieces between sharp kinks"""
    r = np.random.default_rng(seed); o = []
    for (a, b), (c, d) in zip(P, P[1:]+P[:1]):
        l = np.hypot(c-a, d-b); n = max(1, int(l/cut/ r.uniform(1.0, 2.2))) if l < 12 else 1; nx, nz = -(d-b)/l, (c-a)/l
        for i in range(n): t = i/n; q = r.uniform(-1, 1)*amp*(min(1, l/2.5) if i else .25); o.append((a+(c-a)*t+nx*q, b+(d-b)*t+nz*q))
    return o
def field():
    """how far inside the stone every place of the grid is (x, y, z), 0 = its skin"""
    x, y, z = ax(0), ax(1), ax(2); r = np.random.default_rng(41); nx, ny, nz = len(x), len(y), len(z); print('grid', nx, ny, nz, flush=True)
    n2 = lambda cz, cx, s, o=2: noise(nz, nx, cz, cx, s, o).astype(np.float32)-.5
    a, b = 6., -40.; A = inside(ragged(FAR, 1)+[(40, b), (-60, b)], x, z); U = inside(ragged(STEP1, 2, .30), x, z); W = inside(ragged(STEP2, 3, .34), x, z); N = inside(ragged(NEAR, 4)+[(40, 30), (-60, 30)], x, z); I = [(inside(ragged(P, 9+i, .22), x, z), t) for i, (P, t) in enumerate(ISLES)]
    # the layers: where one ends and the next begins, how far each stands out, and how it is broken into blocks along the wall
    T = [.46, .30, .95, .34, 1.25, .5, 1.7, .55, 2.1, .8, 2.6, 1., 3., 1.]; J = [0., .34, .02, .30, -.10, .22, -.16, .20, -.12, .22, 0, .3, .1, .2]; edge = np.cumsum(T); F = np.full((nx, ny, nz), -9., np.float32); w = (np.arange(nx)*STEP); g1, g2, g3 = n2(8, 18, 5, 3), n2(18, 40, 6, 2), n2(40, 90, 7, 2); ledge = np.clip(.80+n2(5, 11, 8, 3)*3.4, .12, 1.75); but = n2(6, 17, 9, 2)*3.0
    blocks = []
    for k in range(len(T)):          # breaks between .5 and 2.4 thicknesses apart, no two layers alike
        p = [-1.]
        while p[-1] < w[-1]+4: p.append(p[-1]+np.clip(T[k]*r.uniform(1.0, 3.4), .7, 4.5))
        blocks.append((np.array(p), r.uniform(-.20, .22, len(p)+1), r.uniform(-.10, .10, len(p)+1)))
    calm = np.clip((5.2-z)/2.5, 0, 1)[:, None]; X2 = np.repeat(w[None], nz, 0); Z2 = np.repeat((z-z[0])[:, None], nx, 1)
    for j, yy in enumerate(y):
        out = np.full((nz, nx), -9., np.float32); dep = -yy+g1*.55+g2*.16                                             # layers are not level
        lay = np.clip(np.searchsorted(edge, dep), 0, len(T)-1); e = np.zeros((nz, nx), np.float32); gap = np.full((nz, nx), 9., np.float32); u = X2+Z2*.42+g2*.7
        for k in np.unique(lay):
            m = lay == k; p, q, s = blocks[k]; i = np.searchsorted(p, u[m]); c = (u[m]-p[np.clip(i-1, 0, len(p)-1)])/np.maximum(p[np.clip(i, 0, len(p)-1)]-p[np.clip(i-1, 0, len(p)-1)], .1); e[m] = J[k]+q[np.clip(i, 0, len(q)-1)]+s[np.clip(i, 0, len(s)-1)]*(c*2-1); gap[m] = np.minimum(np.abs(u[m]-p[np.clip(i-1, 0, len(p)-1)]), np.abs(u[m]-p[np.clip(i, 0, len(p)-1)]))
        e -= .16*np.exp(-(gap/.07)**2)                                                                                 # a crack where two blocks meet
        deep = np.clip((dep-.46)/.12, 0, 1); below = np.clip((dep-1.2)/1.6, 0, 1); far = e*np.minimum(1, dep+.4)+ledge*deep+but*below+np.maximum(0, dep-2)*.045+g3*.20
        lid = lambda f, t: np.minimum(f, (t-yy)*1.6); out = np.maximum(out, lid(far-A, .02+g2*.12)); near = e*.8+g3*.2+.15*deep; out = np.maximum(out, lid(near-N, .06+g2*.20*calm))
        for q, t in I: out = np.maximum(out, lid(e*.9+g3*.2+np.maximum(0, t-yy)*.05-q, t+g2*.20))
        back = ss(-26.5, -20, z)[:, None]; side = ss(-45, -38, X2+BOX[0][0]); out = np.maximum(out, lid(g3*.24+.10*np.clip((.2-yy)*4, 0, 1)-U, (.52+g2*.20+g1*.2)*back*side)); out = np.maximum(out, lid(g3*.24-W, (1.02+g2*.20+g1*.3)*back*side)); F[:, j, :] = out.T
    F = np.clip(F, -.5, .5)
    # under the slabs the stone ends a little lower, so that it never shows through the asphalt
    road = (np.abs(x) < 3.62)[:, None, None] & (y > -.30)[None, :, None]; F[np.broadcast_to(road, F.shape)] = -.5
    return x, y, z, blur(F, .62)
def rock(out, soft):
    from skimage.measure import marching_cubes
    x, y, z, F = field(); np.save('%s/gorge_top.npy' % soft, top(y, F)); F = np.pad(F, ((1, 1), (0, 1), (1, 1)), constant_values=-.5); v, t, _, _ = marching_cubes(F, 0, spacing=(STEP,)*3); v += np.array([x[0]-STEP, y[0], z[0]-STEP], np.float32)
    # nobody ever sees the backs: what looks away from the player (towards -z), the outer sides of the block and what lies under the plates' far ends
    a, b, c = v[t[:, 0]], v[t[:, 1]], v[t[:, 2]]; n = np.cross(b-a, c-a); s = np.sign((n[:, 1]*(np.abs((a[:, 1]+15) > .3))).sum()); n = n/(np.linalg.norm(n, axis=1)[:, None]+1e-9); m = (a+b+c)/3
    up = n[:, 1]; g = map_coordinates(F, [(m[:, 0]+n[:, 0]*.1-x[0]+STEP)/STEP, (m[:, 1]+n[:, 1]*.1-y[0])/STEP, (m[:, 2]+n[:, 2]*.1-z[0]+STEP)/STEP], order=1); s = -1 if (g > 0).mean() > .5 else 1; n = n*s; mid = np.interp(m[:, 0], [-47, -32, -29, -21, 8, 27], [1., .5, -2.4, -1.5, -4.6, -4.6]); keep = (n[:, 2] > -.72) & ((m[:, 2] < mid) | (m[:, 1] > -.75)) & ((n[:, 1] > -.2) | (m[:, 1] < 0)) & (m[:, 1] < 1.6) & (m[:, 0] > x[0]+.2) & (m[:, 0] < x[-1]-.2) & (m[:, 2] < z[-1]-.2) & (m[:, 2] > z[0]+.2) & (m[:, 1] > y[0]+.1); t = t[keep] if s > 0 else t[keep][:, ::-1]; u, i = np.unique(t, return_inverse=True); v, t = v[u], i.reshape(-1, 3); np.savez('%s/gorge.npz' % soft, v=v.astype(np.float32), t=t.astype(np.int32)); print('gorge', len(v), 'corners', len(t), 'triangles', flush=True)
def top(y, F):
    """how high the stone reaches at every place seen from above, -15 where there is none"""
    S = F > 0; j = S.shape[1]-1-np.argmax(S[:, ::-1], 1); has = S.any(1); a = np.take_along_axis(F, j[:, None], 1)[:, 0]; b = np.take_along_axis(F, np.minimum(j+1, S.shape[1]-1)[:, None], 1)[:, 0]; h = y[0]+STEP*(j+np.clip(a/np.maximum(a-b, 1e-4), 0, 1)); return np.where(has, h, -15.).T
def cells(w, h, n, seed, wrap=False, tall=1., warp=0.):
    """how far every point of a picture lies from the border between two cells, in cells; n of them side by side"""
    from scipy.spatial import cKDTree
    r = np.random.default_rng(seed); m = max(2, round(n*h/w*tall)); P = np.array([((i+r.uniform(.08, .92))/n, (j+r.uniform(.08, .92))/m) for i in range(n) for j in range(m)]); Q = np.concatenate([P+[a, b] for a in (-1, 0, 1) for b in (-1, 0, 1)]) if wrap else P; x = np.repeat(((np.arange(w)+.5)/w)[None], h, 0); y = np.repeat(((np.arange(h)+.5)/h)[:, None], w, 1)
    if warp: c = max(2, n//2); d = max(2, m//2); x = x+(noise(h, w, d*2, c*2, seed+1, 4)-.5)*warp/n; y = y+(noise(h, w, d*2, c*2, seed+2, 4)-.5)*warp/m
    d, i = cKDTree(Q*[n, m]).query(np.stack([x.ravel()*n, y.ravel()*m], 1), k=2, workers=-1); return ((d[:, 1]-d[:, 0])).reshape(h, w), (i[:, 0] % len(P)).reshape(h, w)
def grown(A, k): return zoom(A, k, order=1, grid_mode=True, mode='nearest')
# ---- the ground round the canyon, x SX0 .. SX1, z SZ0 .. SZ1, PX points for one unit
SX0, SX1, SZ0, SZ1, PX = -60., 32., -27., 17., 32
def ground(soft):
    """how high the ground is there, on the canyon's grid; where there is a gap: -15"""
    T = np.load('%s/gorge_top.npy' % soft); h, w = round((SZ1-SZ0)/STEP), round((SX1-SX0)/STEP); x = SX0+(np.arange(w)+.5)*STEP; z = SZ0+(np.arange(h)+.5)*STEP; X, Z = np.meshgrid(x, z)
    H = map_coordinates(T, [np.clip((Z-BOX[2][0])/STEP, 0, T.shape[0]-1.01), np.clip((X-BOX[0][0])/STEP, 0, T.shape[1]-1.01)], order=0); k = ss(4.6, 5.8, Z); return X, Z, np.where(H > -3.5, H*(1-k), H*(k < .5))
def sheet(out, soft):
    X, Z, H = ground(soft); k = round(PX*STEP); h, w = H.shape[0]*k, H.shape[1]*k; gap = H < -4; n = lambda c, s, o: noise(h, w, max(1, round(c*h/w)), c, s, o); print('sheet', w, h, flush=True)
    a, b, c, d = n(12, 61, 5), n(46, 62, 4), n(1400, 63, 1), n(150, 64, 3); bed = ss(5.6, 3.7, np.abs(X)+(noise(*X.shape, 22, 46, 68, 3)-.5)*1.5)*~gap; H = H*(1-bed)+.02*bed; fill = np.where(gap, -3.2, H); D = grown(blur(fill, .55), k); rim = np.minimum(edt(~gap), 60)*STEP; step = blur(np.abs(fill-blur(fill, 2.6)), 1.6); rough = grown(np.clip(ss(2.6, .5, rim)*.85+ss(.05, .22, step), 0, 1), k); rough = np.clip(rough*(.55+b*.9), 0, 1); rough = np.maximum(rough, grown(blur(ss(.10, .30, H)*(~gap), 1.2), k)*ss(.30, .62, b+(a-.5)*.5))          # the low plates of rock behind the canyon
    # what the big grid is too coarse for: thin cracks near the rims, chips, ripples
    ck = grown(cells(w//2, h//2, 44, 65, warp=1.5)[0], 2); c3 = grown(cells(w//2, h//2, 110, 66, warp=1.4)[0], 2); crack = np.maximum(ss(.085, .02, ck)*ss(.34, .62, rough+(a-.5)*.7), ss(.12, .03, c3)*ss(.60, .85, rough+(b-.5)*.8)*.7); D = D+(d-.5)*.16*rough+(n(330, 67, 2)-.5)*.05*rough-crack*.13+(b-.5)*.07*(1-rough)
    half = lambda A: A[::2, ::2]; nl, sh, ao, _, _ = dunes.lit(half(D), 2/PX); nl2 = dunes.SUN/np.linalg.norm(dunes.SUN); gz, gx = np.gradient(D, 1/PX); nl = np.clip((-gx*nl2[0]+nl2[1]-gz*nl2[2])/np.sqrt(1+gx*gx+gz*gz), 0, 1); sh, ao = grown(sh, 2), np.clip(grown(ao, 2), 0, 1); XX, ZZ = grown(X, k), grown(Z, k)
    far = ss(-9, -18.5, ZZ+(a-.5)*13); sand = mixc(hexc('#d9ab78'), hexc('#c99a66'), a*.9+(b-.5)*.5); sand = mixc(sand, mixc(hexc('#efcfa8'), hexc('#dfb98d'), a*.9+(b-.5)*.5), far); stone = mixc(mixc(hexc('#d0a071'), hexc('#a87646'), b*.7+(d-.5)*.7+.1), hexc('#8a5a34'), ss(.55, .9, d)*.6); alb = lin(mixc(sand, stone, rough*.80)); alb *= (1+(c-.5)*.10+(d-.5)*.16*rough)[..., None]; alb *= (1-.55*crack)[..., None]
    f = 1/(np.array([1.10, .97, .82])*nl2[1]*.98+np.array([.52, .485, .445])); col = alb*(((nl*sh)[..., None]*np.array([1.10, .97, .82])*.98+(ao**1.25)[..., None]*np.array([.52, .44, .36]))*f); cur = D-blur(D, 3.0); col *= (1+np.clip(cur*2.2, -.30, .45)*(.25+.75*rough))[..., None]; col = np.clip(col, 0, 1)**(1/2.2)
    np.save('%s/sheet_edge.npy' % soft, np.stack([col[:4].mean(0), ])); save(out, 'rift_sheet', col, 76)
# ---- the desert behind it. Its picture is drawn closer together the farther off it is: u 0..1 -> x, v 0..1 -> z
UC, XC, ZT, ZB, NU = .60, -10., 17., 357., 2048
def ux(u): q = np.where(u < UC, (UC-u)/UC, (u-UC)/(1-UC)); return np.where(u < UC, XC-45*(np.exp(np.log(1+180/45.)*q)-1), XC+45*(np.exp(np.log(1+130/45.)*q)-1))
def vz(v): return ZT-40*(np.exp(np.log(1+ZB/40.)*v)-1)
def way(z): d = np.maximum(0, -85-z); return -d*d/640.
# the ridges the ad shows behind the skeleton, read off its first picture point by point (x, z, height); their depth comes from the flight, which shows the peaks from several places
RIDGES = [[(-62, -138, 8.0), (-57, -134, 10.0), (-51, -130.6, 13.2), (-46.4, -129, 15.6), (-43.4, -128.4, 19.2), (-41.6, -128.2, 22.6), (-39.8, -127.8, 19.4), (-37, -127, 16.4), (-34.6, -126, 14.2), (-29.6, -124, 10.4), (-24.4, -121.6, 6.8), (-18.6, -119.4, 3.4), (-14.4, -118, .2)], [(-41.6, -128.2, 22.2), (-39.4, -121, 15.0), (-33, -114, 9.0), (-27, -109, 4.4), (-20, -104, .2)], [(-34.6, -126, 14.4), (-28, -116, 7.2), (-20, -109, 1)], [(-51, -130.6, 13.0), (-51, -119, 8.0), (-46, -108, 2.6)],
          [(-92, -104, 33), (-76, -90, 29), (-68, -84, 22.4), (-61, -80, 17.6), (-52, -75.4, 14.2), (-45, -72, 14.0), (-42, -71, 15.2), (-39, -72.6, 11.8), (-36.4, -74, 10.2), (-34.8, -76, 8.6), (-32.4, -77, 7.7), (-30, -78, 5.8), (-26.4, -79.5, 4.6), (-20.2, -81.5, 2.9), (-12.4, -84.4, .2)], [(-42, -71, 15.0), (-39.6, -63, 9.2), (-35, -56, 4.6), (-31, -50, 1.4)], [(-36.4, -74, 10.0), (-31.4, -65, 5.4), (-25.4, -58, 2.0)], [(-52, -75.4, 14), (-51, -64, 9.4), (-47, -55, 6.2)], [(-30, -78, 5.6), (-23.4, -68, 3.0), (-16.4, -60, 1.9), (-13, -50, .4)], [(-61, -80, 17.4), (-62, -66, 11.6), (-58, -55, 10)],
          [(-72, -56, 19), (-60, -50, 14.4), (-46, -48, 10), (-36.4, -46, 8.3), (-31.6, -43, 7.3), (-27, -41, 5.5), (-23.2, -39.6, 3.5), (-20, -38.6, 1.6), (-16.8, -38, 0)], [(-36.4, -46, 8.2), (-32.6, -36.6, 4.8), (-27, -29, 1.4)], [(-27, -41, 5.4), (-23.4, -33.6, 2.0), (-20, -30, .3)], [(-46, -48, 10), (-44.6, -37, 6.4), (-40, -29.6, 2.4)], [(-60, -50, 14.2), (-58, -37, 9.6), (-54, -27, 4.6)],
          [(-47, -234, 6.0), (-39, -233, 8.6), (-32, -232, 11.4), (-27.4, -231, 14.6), (-24.6, -231, 18.0), (-21.6, -231, 14.4), (-17, -230, 10.4), (-11, -228, 5.2), (-5, -224, 2)], [(-24.6, -231, 17.6), (-23, -221, 9.0), (-20, -211, 2.4)], [(-32, -232, 11), (-33, -222, 5), (-34, -215, 1)], [(-17, -230, 10), (-11, -219, 4.4), (-6, -211, .6)],
          [(-78, -322, 12), (-62, -318, 16), (-48, -314, 20.6), (-38, -312, 25), (-32, -312, 28.6), (-26, -312, 24), (-14, -314, 24.6), (0, -318, 29), (16, -322, 31), (30, -320, 25)], [(-32, -312, 28), (-30, -296, 14), (-26, -282, 5)], [(0, -318, 28), (-3, -298, 13), (-2, -284, 4)]]
# x, z, height, reach, seed: the others
MOUNTS = [(-93, -217, 22.6, 23, 11), (-62, -168, 11, 20, 51), (-74, -16, 15, 19, 17), (-92, -52, 26, 30, 19), (-100, -110, 33, 36, 29), (-130, -30, 33, 38, 57), (-140, -150, 40, 44, 61), (-165, -80, 42, 46, 63), (-74, -272, 17, 27, 67), (-150, -290, 30, 38, 71), (-170, -230, 44, 48, 73),
          (30, -38, 7.5, 13, 31), (50, -60, 14, 19, 37), (28, -88, 8, 14, 41), (68, -28, 17, 21, 43), (80, -100, 23, 27, 47), (44, -128, 15, 20, 53), (100, -58, 26, 30, 59), (62, -178, 23, 28, 77), (28, -210, 13, 20, 79), (100, -210, 32, 36, 83), (12, -330, 27, 30, 89), (50, -290, 24, 30, 97), (100, -310, 34, 38, 101)]
HTOP = 46.
def spine(X, Z, L, seed):
    """a ridge along these points (x, z, height): steep below its edge, gentler towards the foot, now and then a step"""
    H = np.full(X.shape, -9.); q = np.random.default_rng(seed)
    for (ax_, az, ah), (bx, bz, bh) in zip(L, L[1:]):
        dx, dz = bx-ax_, bz-az; r = 1.6*max(ah, bh)+6; m = (X > min(ax_, bx)-r) & (X < max(ax_, bx)+r) & (Z > min(az, bz)-r) & (Z < max(az, bz)+r)
        if not m.any(): continue
        x, z = X[m], Z[m]; k = np.clip(((x-ax_)*dx+(z-az)*dz)/(dx*dx+dz*dz), 0, 1); d = np.hypot(x-ax_-dx*k, z-az-dz*k); h = ah+(bh-ah)*k; l = np.maximum(1.0, h*.27); H[m] = np.maximum(H[m], h-.98*l*(1-np.exp(-d/l))-.45*d*q.uniform(.92, 1.12))
    return H
def hills(out, soft): land(out, 'hills', 'rise', (-190, 120, -340, 17), RIDGES, MOUNTS, ux, vz, NU, NU, 512, soft)
# what lies beside the road under the flying cannon, from the canyon to the end of the flight: spurs that come down from the left as far as the flat sand; the places of their tops are measured in the ad's pictures of the flight, each in two of them
SPURS = [[(-78, 12, 10), (-58, 15, 8.4), (-44, 18, 6.6), (-35, 19.6, 5.4), (-29, 20.3, 5.6), (-23, 21.8, 4.2), (-17.9, 22.9, 3.3), (-12.5, 24.4, 1.4), (-8, 26, 0)], [(-29, 20.3, 5.4), (-27, 28, 3.2), (-25.5, 35, 1.2)], [(-17.9, 22.9, 3.2), (-17, 28, 1.2), (-16.4, 31, .1)],
         [(-62, 40, 9), (-46, 42, 8), (-33, 43, 7.2), (-26, 43.6, 7.4), (-21.3, 44.2, 8.2), (-17.4, 45.4, 4.4), (-13.4, 47, 1.6), (-10.4, 48.4, 0)], [(-21.3, 44.2, 8), (-20.6, 50, 4), (-19.6, 55, 1)], [(-46, 42, 8), (-45, 50, 4), (-43, 56, 2)],
         [(-74, 58, 12), (-56, 61, 9), (-42, 63, 7.2), (-34, 63.4, 6.4), (-29, 63.7, 6.8), (-23, 66, 3.6), (-17, 69, 1.4), (-12.8, 71, 0)], [(-29, 63.7, 6.6), (-28, 70, 3), (-26, 75, 1)],
         [(-60, 82, 10), (-44, 80, 8.4), (-32, 80.6, 7.4), (-23.1, 81.4, 8.6), (-18.6, 82.6, 5), (-14.6, 84, 2), (-11.4, 85.6, 0)], [(-23.1, 81.4, 8.4), (-23.4, 88, 4), (-22, 94, 1)], [(-44, 80, 8.4), (-43, 89, 5), (-41, 97, 3)],
         [(-104, 126, 33), (-80, 122, 26), (-60, 119, 19), (-46, 117.4, 14.6), (-38, 116.8, 13.4), (-32.7, 116.4, 15.6), (-28, 114.6, 12), (-24, 112.8, 10), (-19.5, 111, 8.8), (-15, 107.6, 5), (-11.4, 104.6, 2.2), (-8.4, 102.6, 0)], [(-32.7, 116.4, 15.4), (-29.4, 121, 10), (-25, 125.2, 6.4), (-22.4, 126, 6.4), (-18, 130, 3), (-14, 133, .6)], [(-60, 119, 19), (-56, 129, 12), (-50, 138, 7), (-46, 146, 3)], [(-19.5, 111, 8.6), (-17.6, 117, 4), (-15, 121, 1)],
         [(-70, 162, 20), (-52, 160, 15), (-38, 158, 11), (-27, 157, 8.6), (-20.5, 156.4, 7.6), (-16.1, 156.1, 8.6), (-13, 156.6, 5), (-10.4, 157.4, 1.6), (-8.4, 158, 0)], [(-16.1, 156.1, 8.4), (-16.4, 163, 4.6), (-15.4, 170, 1)], [(-27, 157, 8.4), (-29, 166, 4.4), (-30, 174, 1)], [(-52, 160, 15), (-50, 171, 8), (-46, 180, 4)],
         [(-74, 196, 17), (-54, 192, 12), (-40, 190, 10), (-30, 188.4, 10.8), (-24, 187.4, 6.8), (-17, 186, 3.2), (-11.4, 185, 0)], [(-30, 188.4, 10.6), (-28, 197, 6), (-25, 205, 2)], [(-66, 226, 14), (-44, 222, 9), (-30, 219, 7.6), (-20, 217, 3.4), (-13, 216, 0)],
         [(46, 32, 6), (28, 37, 2.6), (15, 41, 0)], [(48, 102, 7), (30, 97, 3), (16, 93, 0)], [(50, 160, 7), (28, 167, 2.8), (15, 171, 0)], [(46, 214, 6), (30, 208, 2.6), (17, 205, 0)]]
BACK = [(-112, 34, 24, 34, 11), (-122, 82, 30, 38, 17), (-118, 168, 32, 42, 19), (-112, 214, 28, 36, 29), (-96, 60, 15, 22, 31), (-92, 98, 17, 20, 37), (-86, 142, 18, 24, 41), (-90, 184, 18, 24, 43), (58, 66, 11, 18, 47), (60, 132, 13, 20, 53), (58, 190, 12, 18, 59)]
def px(u): return np.where(u < .62, -6-38*(np.exp(np.log(1+118/38.)*(.62-u)/.62)-1), -6+38*(np.exp(np.log(1+62/38.)*(u-.62)/.38)-1))
def pz(v): return 236-228*v
def passage(out, soft): land(out, 'pass', 'lift', (-124, 56, 8, 236), SPURS, BACK, px, pz, 2048, 2560, 320, None)
def land(out, name, rise, box, ridges, mounts, ux, vz, M, N, g, soft):
    c = .25; x = np.arange(box[0], box[1], c)+c/2; z = np.arange(box[2], box[3], c)+c/2; X, Z = np.meshgrid(x, z); h, w = X.shape; n = lambda cz, cx, s, o, g=.5: noise(h, w, max(2, round(cz*h/1428)), max(2, round(cx*w/1240)), s, o, g); fz, fx = (n(60, 52, 21, 4)-.5)*3.0, (n(60, 52, 22, 4)-.5)*3.0; wx, wz = (n(33, 28, 1, 4)-.5)*4.6, (n(33, 28, 2, 4)-.5)*4.6; H = np.full(X.shape, -9.); soft_ = lambda a, b, r: np.maximum(a, b)+np.maximum(0, r-np.abs(a-b))**2/(4*r)
    for a, b, t, r, s in mounts: H = np.maximum(H, dunes.horn(X+wx, Z+wz, a, b, t, r, s))
    H = np.where(H > 0, np.maximum(H, 0)**1.12/(46**.12)*1.12, H)
    for i, L in enumerate(ridges): H = soft_(H, spine(X+fx*.62, Z+fz*.62, L, i), 1.1)
    # smaller ribs and hollows, never at the same distance, only on the slopes
    a_, b_ = X+fx*1.5, Z+fz*1.5; at_ = lambda A: map_coordinates(A, [np.clip((b_-z[0])/c, 0, h-1), np.clip((a_-x[0])/c, 0, w-1)], order=1); rid = lambda cz, cx, s: 1-2*np.abs(at_(n(cz, cx, s, 2, .45))-.5); some = n(24, 20, 31, 3); H = H+((rid(46, 40, 3)-.62)*.85*ss(.35, .65, some)+(rid(104, 90, 5)-.62)*.30+(rid(230, 200, 8)-.62)*.20)*ss(.4, 6, H); H = H+(n(300, 260, 41, 3)-.5)*.30*ss(.5, 4, H)
    road = np.abs(X-way(Z)); keep = ss(6.0, 15, road+(n(16, 14, 4, 3)-.5)*4); H = np.where(H > 0, H*keep, H); H = 1.0*np.log1p(np.exp(np.clip(H/1.0, -30, 46)))-.02; H *= keep; lim = np.maximum(0, road-5.4)*.95*(1+.35*(n(44, 38, 6, 3)-.5)); H = np.maximum(0, np.where(H > lim-1.2, lim-1.2+1.2*(1-np.exp(-np.maximum(0, H-lim+1.2)/1.2)), H))
    L_ = zoom(H, .5, order=1); R_ = dunes.rain(L_, round(520000*L_.size/442680), 44, 7, c*2); H = np.maximum(0, H+blur(zoom(R_-L_, (h/L_.shape[0], w/L_.shape[1]), order=1), .8)*.62); H += .22*(blur(H, 1.)-H); H += (n(26, 22, 14, 2)-.5)*.6*ss(5.6, 13, road)*(ss(-32, -44, Z) if soft else 1)
    # towards the canyon it becomes the plates of stone
    if soft:
        gx_, gz_, G = ground(soft); G = blur(np.where(G < -2, 0, G), 2); at = map_coordinates(G, [np.clip((Z-SZ0)/STEP-.5, 0, G.shape[0]-1), np.clip((X-SX0)/STEP-.5, 0, G.shape[1]-1)], order=1)*ss(SX1+4, SX1-2, X); k = ss(-34, -27.4, Z)*ss(SX0-16, SX0-1, X)*ss(SX1+14, SX1+1, X); H = np.maximum(H*(1-k)+at*k, 0); H = np.where(Z > -8, H*ss(17, 6, Z), H)
    print('highest', H.max().round(1), flush=True); U, V_ = ux((np.arange(M)+.5)/M), vz((np.arange(N)+.5)/N); see = lambda F, o=1: map_coordinates(F, np.meshgrid(np.clip((V_-z[0])/c, 0, h-1), np.clip((U-x[0])/c, 0, w-1), indexing='ij'), order=o)
    ug = np.arange(g)/(g-1); Hg = map_coordinates(H, np.meshgrid(np.clip((vz(ug)-z[0])/c, 0, h-1), np.clip((ux(ug)-x[0])/c, 0, w-1), indexing='ij'), order=1); save(out, 'rift_'+rise, np.repeat(np.sqrt(np.clip(Hg/HTOP, 0, 1))[..., None], 3, 2), 100, lossless=True)
    nl, sh, ao, gx, gz = dunes.lit(H, c); steep = np.hypot(gx, gz); cur = H-blur(H, 1.6); cu2 = H-blur(H, 7); q = lambda k, s, o: noise(N, M, round(k*N/2048), k, s, o); n1, n2, n3 = q(64, 11, 4), q(300, 12, 3), q(16, 13, 4); G2 = np.stack([blur(gz, 2), blur(gx, 2)]); L = np.sqrt((G2**2).sum(0))+1e-6; dy, dx = see(G2[0]/L), see(G2[1]/L)
    y_, x_ = np.mgrid[0:N, 0:M].astype(np.float32); acc = np.zeros((N, M)); py, qx = y_.copy(), x_.copy(); src = q(700, 14, 2)
    for i in range(12): acc += src[py.astype(int) % N, qx.astype(int) % M]; py += dy*1.5; qx -= dx*1.5          # v runs away from the player
    streak = (acc/12-.5)*3.2; st = see(steep); hb = see(H); rockk = np.maximum(ss(.22, .62, st+(n1-.5)*.34+(n3-.5)*.25), ss(.35, 1.5, hb+(n1-.5)*1.7+(n3-.5)*.8)*.94); cv, c2 = see(cur), see(cu2); blown = ss(.52, .76, n3*.62+n1*.38+(q(30, 15, 4)-.5)*.35); sand = mixc(hexc('#efcfa8'), hexc('#dfbb92'), n3*.9+(n2-.5)*.25); stone = mixc(hexc('#b48a61'), hexc('#8a6745'), n1*.8+streak*.18+(n2-.5)*.6+.1); rockk = np.clip(rockk*(1-blown*.42*ss(1.0, .35, st)), 0, 1); alb = lin(mixc(sand, stone, rockk)); scrub = ss(.56, .70, q(520, 17, 2)*.7+n1*.3)*ss(.25, .6, rockk)*ss(.38, .60, n3); alb *= (1+streak*.09*rockk+(n2-.5)*.16+(n1-.5)*.20*rockk-scrub*.34)[..., None]
    sunl = see(nl*sh); aob = np.clip(see(ao), 0, 1); s1 = dunes.SUN[1]/np.linalg.norm(dunes.SUN); AMB = np.array([.47, .40, .335]); SUNC = np.array([1.10, .97, .82])*.98; f = 1/(SUNC*s1+np.array([.52, .485, .445])); col = alb*((sunl[..., None]*SUNC+(aob**1.05)[..., None]*AMB)*f); col *= (1+np.clip(cv*.9, -.22, .34)*ss(.12, .5, st)+np.clip(c2*.10, -.14, .18))[..., None]
    dust = blur(q(9, 16, 4), 3); col = mixc(col, lin(hexc('#e4c398'))*(.74+.32*sunl[..., None]), ss(.44, .74, dust)*ss(7, 1.0, hb)*ss(.08, .45, st)*.6); save(out, 'rift_'+name, np.clip(col, 0, 1)**(1/2.2), 78)
# ---- the stone of the walls: 9 x 9 units, layers on top of one another, fits onto itself on all sides
def stone(out):
    M = 1024; n = lambda cy, cx, s, o=3: noise(M, M, cy, cx, s, o); y = (np.arange(M)+.5)/M; X, Y = np.meshgrid(y, y); r = np.random.default_rng(6); w = Y+(n(3, 3, 1, 4)-.5)*.10+(n(7, 12, 2, 4)-.5)*.045; cut = np.concatenate([[0], np.cumsum(r.uniform(.25, 2.6, 17))]); cut = cut/cut[-1]; k = np.clip(np.searchsorted(cut, w % 1, side='right')-1, 0, 16); t = ((w % 1)-cut[k])/(cut[k+1]-cut[k]); wid = (cut[k+1]-cut[k])*M; stand, tone = r.uniform(-1, 1, 17)[k], r.uniform(0, 1, 17)[k]
    e1, i1 = cells(M, M, 7, 21, True, .8, 1.3); e2, i2 = cells(M, M, 17, 22, True, 1.7, 1.2); e3, _ = cells(M, M, 44, 23, True, 1.5, 1.); b1, b2 = r.uniform(-1, 1, 999)[i1 % 999], r.uniform(-1, 1, 999)[i2 % 999]; some, here = n(5, 5, 24, 4), n(9, 7, 25, 4)
    H = stand*.55+b1*.9+b2*.35*ss(.45, .65, some)+(n(6, 5, 4, 7)-.5)*3.0+(n(40, 26, 5, 5)-.5)*1.3+(n(200, 130, 7, 2)-.5)*.45
    H -= 1.1*ss(4, 0, np.minimum(t, 1-t)*wid)*ss(.50, .68, here)+1.2*ss(.05, .008, e1)*ss(.44, .60, some)+.7*ss(.07, .015, e2)*ss(.54, .68, here)+.5*ss(.10, .03, e3)*ss(.62, .74, some)
    Hb = np.pad(H, 48, mode='wrap'); q = lambda a: blur(Hb, a)[48:-48, 48:-48]; s = q(.8); gy = np.roll(s, -1, 0)-np.roll(s, 1, 0); gx = np.roll(s, -1, 1)-np.roll(s, 1, 1); s3 = q(3.); g3 = np.roll(s3, -4, 0)-np.roll(s3, 4, 0); occ, oc2 = s-q(7), s-q(26); l = np.clip(.72+gy*.36+g3*.10-gx*.14+occ*.16+oc2*.10, .16, 1.4)          # light from the open sky above: what looks up is bright
    # stains that run down the rock, lighter dust, rusty and nearly black places
    st1 = n(3, 26, 31, 4)*.6+n(9, 60, 32, 3)*.4; base = mixc(mixc(hexc('#86592f'), hexc('#a5784a'), tone*.45+b1*.18+.25), hexc('#64432a'), n(7, 7, 9, 5)*1.5-.45); base = mixc(base, hexc('#a4632f'), ss(.55, .78, n(5, 6, 10, 4))*.45); base = mixc(base, hexc('#4a3323'), ss(.54, .72, st1)*.55); base = mixc(base, hexc('#b99466'), ss(.56, .76, n(8, 11, 33, 5))*.45); base = mixc(base, hexc('#cfa172'), ss(.06, .24, gy+g3*.25)*ss(-.3, .6, occ)*.35); col = lin(base)*(l*1.30)[..., None]*(1+(n(400, 400, 12, 1)-.5)*.24)[..., None]; col = col/col.mean((0, 1))*lin(hexc('#8a5f3b')); save(out, 'rift_stone', np.clip(col, 0, 1)**(1/2.2), 78)
# ---- the asphalt: 7.2 wide, one piece is 18 long and fits onto the next. White lines at the edges, a broken one in the middle
def road(out):
    W, L = 7.2, 18.; w, h = 736, 1840; x = (np.arange(w)+.5)/w*W-W/2; z = (np.arange(h)+.5)/h*L; X, Z = np.meshgrid(x, z); n = lambda cx, s, o: noise(h, w, round(cx*L/W), cx, s, o); a, b, c = n(3, 1, 5), n(8, 2, 4), n(150, 3, 2); e = np.abs(X); base = mixc(hexc('#b9a8a1'), hexc('#ac9a93'), b*1.1); base *= (1+(c-.5)*.045+(a-.5)*.06)[..., None]
    q = Z % 6.; dash = ss(.062, .048, e+(b-.5)*.015)*ss(0, .04, q-1.8)*ss(4.32, 4.28, q)*(1-ss(.035, .015, np.abs(q-2.90+(b-.5)*.1))); line = ss(.060, .046, np.abs(e-3.30)); worn = ss(.24, .44, b*.55+c*.5); base = mixc(base, hexc('#f1ece6'), np.maximum(dash, line)*(.25+.75*worn)); base = mixc(base, hexc('#8f7d74'), ss(3.40, 3.50, e)*.5); save(out, 'rift_road', base, 76)
# ---- the road of the gates (x across, z up the road is minus): yellow sand with soft bumps, lit from the left, and a mauve road with two white lines. near is a piece of far, painted finer
def gate(out):
    N = 1024; x = -64+(np.arange(N)+.5)/8; z = -112+(np.arange(N)+.5)/8; X, Z = np.meshgrid(x, z); n = lambda size, s, o, g=.5: noise(N, N, round(128/size), round(128/size), s, o, g); wide = ss(3.8, 9, np.abs(X))
    H = (n(17, 71, 3)-.5)*4.4*wide+(n(6, 72, 3)-.5)*1.7*wide+(n(2.4, 73, 3)-.5)*.42*ss(3.8, 5.5, np.abs(X)); far = ss(-24, -46, X+(n(12, 74, 3)-.5)*14)*ss(-26, -58, Z+(n(12, 75, 3)-.5)*18); rid = 1-2*np.abs(n(9, 76, 3)-.5); H = H+far*(rid**2*7+n(3.4, 77, 4)*2.6); tone, patch = n(11, 78, 4), n(3.2, 79, 4)
    for name, w, h, x0, x1, z0, z1, q in (('near', 1536, 1920, -12, 12, -16, 14, 76), ('far', N, N, -64, 64, -112, 16, 78)):
        x = x0+(np.arange(w)+.5)/w*(x1-x0); z = z0+(np.arange(h)+.5)/h*(z1-z0); X, Z = np.meshgrid(x, z); at = lambda A: map_coordinates(A, [np.clip((Z+112)*8-.5, 0, N-1), np.clip((X+64)*8-.5, 0, N-1)], order=1 if name == 'far' else 3, mode='nearest'); m = lambda size, s, o: noise(h, w, round((z1-z0)/size), round((x1-x0)/size), s, o); fine = m(.9, 81, 4) if name == 'near' else np.full(X.shape, .5); grain = m(.10 if name == 'near' else .26, 82, 1)
        D = at(H)+(fine-.5)*.13*ss(3.7, 4.6, np.abs(X)); gz, gx = np.gradient(D, (x1-x0)/w); L = np.array([-.78, 1, -.10]); nl = np.clip((-gx*L[0]+L[1]-gz*L[2])/np.sqrt(1+gx*gx+gz*gz), 0, 2); t, p, r = at(tone), at(patch), at(far); e = np.abs(X)
        sand = mixc(hexc('#f4d3a0'), hexc('#dfb884'), np.clip(t*.75+(p-.5)*.4, 0, 1)); sand = mixc(sand, mixc(hexc('#b98f5c'), hexc('#8a653f'), p), np.clip(r*1.2, 0, 1)*ss(.35, .75, p*.6+t*.5)); sand = sand*np.clip(.60+.40*nl, .5, 1.30)[..., None]*np.array([1, .99, .985])*(1+(grain-.5)*.05)[..., None]
        way_ = mixc(hexc('#94898a'), hexc('#877b78'), p*.8+(t-.5)*.7+(fine-.5)*.25); way_ = way_*(1+(grain-.5)*.05)[..., None]; way_ = mixc(way_, hexc('#a4907c'), ss(.58, .86, t*.5+p*.55)*.35)
        rough = (fine-.5)*.020+(grain-.5)*.012; k = 1 if name == 'near' else 1.6; line = ss(.052*k, .036*k, np.abs(e-1.5)+rough)*(Z > -12.5); rim = ss(.050*k, .034*k, np.abs(e-3.40)+rough*1.5)*ss(.70, .52, p*.7+fine*.3); dash = ss(.075, .055, e)*ss(0, .1, Z % 6-1.6)*ss(4.3, 4.2, Z % 6)*(Z < -16)
        way_ = mixc(way_, hexc('#dcd5d3'), np.clip(line*.94+rim*.80+dash*.8, 0, 1)); edge = ss(3.46, 3.74, e+(fine-.5)*.34+(p-.5)*.30); col = mixc(way_, sand, edge); col = mixc(col, col*.80, ss(.20, .02, np.abs(e-3.70))*.8); save(out, 'rift_'+name, np.clip(col, 0, 1), q)
if __name__ == '__main__':
    out, soft, *what = sys.argv[1:]
    for f in what or ('rock', 'sheet', 'hills', 'passage', 'stone', 'road', 'gate'): globals()[f](*((out, soft) if f in ('rock', 'sheet', 'hills', 'passage') else (out,)))
