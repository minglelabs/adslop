"""Puts the opening's frames together: the dissolve between the two shots, the dust, a tall cut for phones and a wide one, and their places in the page.
python film.py <folder with film/A000.png .. B281.png> <root that has site/> [last frame]"""
import sys, os, json, time, subprocess
import numpy as np
from PIL import Image
SRC, ROOT = sys.argv[1], sys.argv[2]; LAST = int(sys.argv[3]) if len(sys.argv) > 3 else 281; OUT = os.path.join(ROOT, 'site/assets/king'); FPS = 30
X0, Y0, X1, Y1 = -510, -250, 1160, 1030; PX = 650/720
CUT = dict(tall=(-20, -250, 670, 1030), wide=(-510, -165, 1160, 780))
def noise(n, k, seed):
    r = np.random.default_rng(seed); a = np.zeros((n, n)); amp = 1.
    for i in range(4): g = r.random((k*2**i+1,)*2); a += amp*np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((n, n), Image.BICUBIC))/255.; amp *= .55
    return (a-a.min())/(a.max()-a.min())
y, x = np.mgrid[0:160, 0:160]/79.5-1; d = np.hypot(x, y); PUFF = [np.clip((1-d)*1.7-noise(160, 3, i)*.95, 0, 1)**.9 for i in range(6)]
# where the ad raises dust, by frame, in the ad's own pixels: under the hand that trails up the slope, under his coat on the floor, under his arm when the steel comes down
DUST = [dict(at=[(119, 505, 245), (122, 482, 268), (125, 440, 318), (128, 404, 334), (131, 410, 350), (134, 420, 360), (138, 440, 370), (142, 424, 380)], every=.55, size=34, life=11, a=.34, rise=.9, spread=16),
        dict(at=[(164, 300, 566), (168, 316, 566), (174, 322, 562), (180, 336, 560), (186, 344, 562), (196, 350, 564), (212, 350, 570), (224, 366, 572), (232, 372, 572)], every=.5, size=40, life=15, a=.30, rise=.35, spread=34),
        dict(at=[(236, 530, 530), (240, 556, 526), (242, 560, 506), (244, 442, 494), (246, 402, 500), (247, 392, 500)], every=.4, size=36, life=9, a=.40, rise=.6, spread=22)]
def born():
    r = np.random.default_rng(5); o = []
    for D in DUST:
        K = np.array(D['at'], float); f = K[0, 0]
        while f < K[-1, 0]: o.append((f, np.interp(f, K[:, 0], K[:, 1])+r.normal()*D['spread'], np.interp(f, K[:, 0], K[:, 2])+r.normal()*D['spread']*.28, D['size']*r.uniform(.7, 1.3), D['life']*r.uniform(.7, 1.3), D['a']*r.uniform(.6, 1.1), D['rise'], int(r.integers(6)), int(r.integers(4)))); f += D['every']
    return o
P = born(); CAM = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'intro_cam.json')))['B']
SIZE = Image.open('%s/film/B%03d.png' % (SRC, LAST)).size          # every frame shows the same window; a stray one may be a point narrower
def pic(s, f): i = Image.open('%s/film/%s%03d.png' % (SRC, s, f)).convert('RGB'); return np.asarray(i if i.size == SIZE else i.resize(SIZE, Image.LANCZOS)).astype(np.float32)
def dust(im, f):
    k = im.shape[1]/(X1-X0)
    for f0, px, py, size, life, a, rise, n, turn in P:
        t = (f-f0)/life
        if t < 0 or t >= 1: continue
        # a puff stays where it was raised while the camera moves on
        c0, c1 = CAM[min(int(f0), 281)], CAM[min(f, 281)]; wx, wy = c0[1]+c0[0]*px, c0[2]+c0[0]*py; qx, qy = (wx-c1[1])/c1[0], (wy-c1[2])/c1[0]; z = c0[0]/c1[0]
        s = size*(.55+1.1*t**.6)*z*PX*k; cx, cy = (qx*PX-X0)*k, ((qy-rise*(f-f0)*z)*PX-Y0)*k; w = int(s*2)
        if w < 4: continue
        m = np.rot90(PUFF[n], turn); m = np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((w, w), Image.BILINEAR)).astype(np.float32)/255*a*min(1, t*6)*(1-t)**1.2; x0, y0 = int(cx-w/2), int(cy-w/2); a0, b0 = max(0, -x0), max(0, -y0); x1, y1 = min(im.shape[1], x0+w), min(im.shape[0], y0+w)
        if x1 <= max(x0, 0) or y1 <= max(y0, 0): continue
        m = m[b0:b0+y1-max(y0, 0), a0:a0+x1-max(x0, 0), None]; q = im[max(y0, 0):y1, max(x0, 0):x1]; q[:] = q+(np.array((214, 204, 192.))-q)*m
    return im
def frame(f):
    if f < 114: return pic('A', f)
    b = dust(pic('B', f).copy(), f) if f <= LAST else None
    if f >= 120: return b
    k = (f-113)/7.; return pic('A', f)*(1-k)+b*k
def box(c): k = 1.1006; a = [round((c[0]-X0)*k), round((c[1]-Y0)*k), round((c[2]-X0)*k), round((c[3]-Y0)*k)]; a[2] -= (a[2]-a[0]) % 2; a[3] -= (a[3]-a[1]) % 2; return a
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); W = {}; art = dict(len=round((LAST+1)/FPS, 3), v=time.strftime('%m%d%H%M%S')); first = pic('A', 0); size = first.shape
    for n, c in CUT.items():
        b = box(c); b[2] = min(b[2], size[1]-(size[1]-b[0]) % 2); b[3] = min(b[3], size[0]-(size[0]-b[1]) % 2); k = size[1]/(X1-X0); w, h = b[2]-b[0], b[3]-b[1]; art[n] = [round(b[0]/k+X0, 2), round(b[1]/k+Y0, 2), round(b[2]/k+X0, 2), round(b[3]/k+Y0, 2)]
        W[n] = (b, subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (w, h), '-r', str(FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-profile:v', 'high', '-g', '60', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'iec61966-2-1', '-color_range', 'tv', '-movflags', '+faststart', '%s/open_%s.mp4' % (OUT, n)], stdin=subprocess.PIPE))
        Image.fromarray(first[b[1]:b[3], b[0]:b[2]].astype(np.uint8)).save('%s/open_%s.webp' % (OUT, n), quality=82, method=6)
    for f in range(LAST+1):
        im = np.clip(frame(f), 0, 255).astype(np.uint8)
        for b, p in W.values(): p.stdin.write(im[b[1]:b[3], b[0]:b[2]].tobytes())
    for _, p in W.values(): p.stdin.close(); p.wait()
    page = os.path.join(ROOT, 'site/king.html'); h = open(page).read(); i, j = h.index('/*ART*/')+7, h.index('/*END*/'); a = json.loads(h[i:j] or '{}'); a['film'] = art; open(page, 'w').write(h[:i]+json.dumps(a, separators=(',', ':'))+h[j:])
    print(art, {n: os.path.getsize('%s/open_%s.mp4' % (OUT, n))//1024 for n in CUT}, 'KB')
