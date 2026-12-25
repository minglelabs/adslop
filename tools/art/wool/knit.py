"""The knitted cloth everything in the dragon game is made of: one repeating picture, 4 stitches wide and 5 rows high.  python knit.py <out folder> [floor]
floor writes cloth.png instead, with the wide open chevrons of the sea and desert floors, for land.py.
Red and green lean the light (the surface's slope to the right and down), blue is how open the spot is to the sky (dark between the strands). Ordinary Python with numpy and Pillow."""
import sys, numpy as np
from PIL import Image
N, SX, SY, C = 1024, 4, 5, .8        # pixels, stitches across, rows, the height of a row in stitch widths
def field(floor=False):
    y, x = np.mgrid[0:N, 0:N].astype(np.float32); x = (x+.5)/N*SX; y = (N-y-.5)/N*SY*C; h = np.full((N, N), -.30, np.float32); r = np.random.default_rng(4)
    for j in range(-3, SY+3):
        for i in range(-1, SX+1):
            q = np.random.default_rng(1000+(j % SY)*37+(i % SX)); jx, jy, jr = q.normal(0, .018), q.normal(0, .016), q.normal(0, .008)
            for s in (-1, 1):
                # one leg of the V: up and outward from the foot, bulging in the middle, its top tucked under the next row
                a = np.array([i+.5+s*.050+jx, j*C-.02+jy]); b = np.array([i+.5+s*.395+jx, j*C+.80+jy])
                if floor: a = np.array([i+.5+s*.02+jx, j*C-.02+jy]); b = np.array([i+.5+s*.43+jx, j*C+.62+jy])
                d = b-a; L2 = d@d
                t = np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/L2, 0, 1); bow = s*.030*np.sin(np.pi*t); ex = x-a[0]-t*d[0]-bow; ey = y-a[1]-t*d[1]; w = (.215 if floor else .118+.075*np.sin(np.pi*np.clip(t*.80+.10, 0, 1))-.03)+jr+.030*np.sin(np.pi*np.clip(t*1.15, 0, 1)); e = np.sqrt(ex*ex+ey*ey)/w
                z = .16*np.sin(np.pi*np.clip(t*.92+.12, 0, 1))-.20*t if floor else .22*np.sin(np.pi*np.clip(t*.92+.12, 0, 1))-.34*t; ply = .010*np.sin((t*11+ex*s*9)*2*np.pi)
                h = np.where(e < 1, np.maximum(h, z+w*1.05*np.sqrt(np.clip(1-e*e, 0, 1))+ply), h)
    return h
def wrap(a, dy, dx): return np.roll(np.roll(a, dy, 0), dx, 1)
def sky(h, px, reach=.42, dirs=20, steps=9):
    """the share of the sky each spot sees over its neighbours"""
    o = np.zeros_like(h)
    for k in range(dirs):
        a = 2*np.pi*k/dirs; m = np.zeros_like(h)
        for s in range(1, steps+1): d = reach*(s/steps)**1.5; m = np.maximum(m, (wrap(h, int(round(np.sin(a)*d*px)), int(round(np.cos(a)*d*px)))-h)/d)
        o += 1-m/np.sqrt(1+m*m)
    return o/dirs
if __name__ == '__main__':
    out = sys.argv[1]; floor = 'floor' in sys.argv[2:]; h = field(floor); px = N/SX; k = 2
    from numpy.fft import fft2, ifft2, fftfreq
    f = np.hypot(*np.meshgrid(fftfreq(N), fftfreq(N))); soft = lambda a, s: np.real(ifft2(fft2(a)*np.exp(-2*(np.pi*f*s)**2))).astype(np.float32); h = soft(h, 3.2)
    gx = (wrap(h, 0, -1)-wrap(h, 0, 1))*px/2; gy = (wrap(h, -1, 0)-wrap(h, 1, 0))*px/2; ao = soft(sky(h, px), 2.); n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    im = np.stack([n[..., 0]*.5+.5, n[..., 1]*.5+.5, np.clip((ao-ao.min())/(np.percentile(ao, 99.5)-ao.min()), 0, 1)], -1); im = Image.fromarray((im*255+.5).astype(np.uint8)).resize((N//k, N//k), Image.LANCZOS)
    im.save(out+('/cloth.png' if floor else '/knit.png'))
    if not floor: im.save(out+'/knit.webp', lossless=False, quality=90, method=6, exact=True)
    print('knit', im.size, ao.min(), ao.max())
