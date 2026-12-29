"""The opening of the twelfth map as a film: puts garden_film.py's pictures together, paints the cloud that puffs out of the cannon and the glow on its muzzle, and packs everything as mp4. Ordinary Python (numpy, Pillow) and ffmpeg.
python garden_cut.py <folder with the pictures> <tall|wide> <out.mp4> <first picture.webp> [quality, less is better: 22]
A picture made of several moments (<cut>_<frame>_<i>.png) is their average in linear light: that is the blur of a fast movement."""
import sys, os, math, subprocess, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import garden_play as play

def linear(a): a = np.asarray(a, np.float32)/255; return np.where(a <= .04045, a/12.92, ((a+.055)/1.055)**2.4)
def shown(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a*12.92, 1.055*a**(1/2.4)-.055)*255

PX = 210
# ---- the cloud: a ring of small cartoon clouds, some tiny ones inside and outside, thin wedges that point inwards, sparks
def cloud(px=PX, over=3):
    """an RGBA picture of 2.6 radii across, px points per radius"""
    R = px*over; n = int(2.6*R); g = (np.arange(n)+.5)/R-1.3; X, Y = np.meshgrid(g, g); col = np.zeros((n, n, 3), np.float32); al = np.zeros((n, n), np.float32); rng = np.random.default_rng(5)
    def lay(m, c, a=1.): m = m*a; col[:] = col*(1-m[..., None])+np.array(c, np.float32)*m[..., None]; al[:] = al+m*(1-al)
    aa = lambda d: np.clip(.5-d*R/over, 0, 1)                                          # soft edge, one point wide in the end
    WHITE, SHADE, LINE = (252, 254, 254), (219, 234, 238), (190, 214, 214)
    def puffy(x, y, s, turn, line=.013):
        """a small cloud of balls: a big one in the middle, two at the sides, a flat foot; s is half its width, its foot points to 'turn'"""
        c, q = math.cos(turn), math.sin(turn); balls = [(0, .18, .56), (-.52, -.06, .40), (.52, -.06, .40), (-.24, -.26, .34), (.26, -.26, .34)]
        d = np.full((n, n), 9., np.float32); e = d.copy()
        for bx, by, br in balls: cx, cy = x+s*(bx*c-by*q), y+s*(bx*q+by*c); d = np.minimum(d, np.hypot(X-cx, Y-cy)-br*s); e = np.minimum(e, np.hypot(X-cx+.075*s*1.2, Y-cy+.12*s*1.2)-br*s)
        lay(aa(d-line), LINE, .85); lay(aa(d), SHADE); lay(aa(np.maximum(d, e)), WHITE)
    def wedge(a, r0, r1, w, c, op=1.):
        u = X*math.cos(a)+Y*math.sin(a); v = -X*math.sin(a)+Y*math.cos(a); k = np.clip((u-r0)/(r1-r0), 0, 1); lay(aa(np.maximum(np.abs(v)-w*k, np.maximum(r0-u, u-r1))), c, op)
    def spark(x, y, s, c):
        u, v = np.abs(X-x)/s, np.abs(Y-y)/s; lay(aa((np.sqrt(np.maximum(u, 0))+np.sqrt(np.maximum(v, 0))-1)*s*.5), c, .72)
    up = lambda a: a+math.pi/2                                                       # a cloud's round side looks outwards
    for i in range(24): a = i/24*math.tau+rng.uniform(-.05, .05); wedge(a, rng.uniform(.36, .50), .72, rng.uniform(.016, .038), WHITE if i%3 else LINE, .9)
    for i in range(16): a = (i+.5)/16*math.tau; wedge(a, .93, rng.uniform(1.02, 1.10), .006, LINE, .7)
    for i in range(4):
        q = i*math.pi/2
        for o, r, s in ((.46, .71, .175), (1.11, .71, .175), (.785, .75, .205), (.27, .67, .13), (1.30, .67, .13)): a = q+o; puffy(r*math.cos(a), r*math.sin(a), s, up(a)+math.pi)
    for i in range(4): a = i*math.pi/2; puffy(.78*math.cos(a), .78*math.sin(a), .305 if i%2 else .30, up(a)+math.pi if i%2 else up(a)+math.pi, .015)
    for i, (a, r) in enumerate(((.80, 1.17), (2.36, 1.16), (3.95, 1.17), (5.48, 1.18))): puffy(r*math.cos(a), r*math.sin(a), .125, rng.uniform(-.3, .3))
    for i, (a, r) in enumerate(((.70, .36), (2.50, .37), (3.85, .36), (5.60, .37))): puffy(r*math.cos(a), r*math.sin(a), .135, rng.uniform(-.5, .5))
    Yl, Bl = (244, 230, 140), (170, 208, 246)
    for x, y, s, c in ((.46, -.98, .085, Yl), (-1.00, -.42, .07, Yl), (.96, .46, .08, Yl), (-.42, 1.00, .075, Yl), (.70, .92, .05, Yl), (-.62, -1.02, .05, Bl), (1.08, -.30, .045, Bl), (-1.06, .34, .045, Yl)): spark(x, y, s, c)
    im = Image.fromarray(np.dstack([np.clip(col/np.maximum(al, 1e-3)[..., None], 0, 255), al*255]).astype(np.uint8), 'RGBA'); return im.resize((n//over,)*2, Image.LANCZOS)

def main(src, cut, out, first, crf='22'):
    W = play.WIN[cut]; names = sorted(q for q in os.listdir(src) if q.startswith(cut+'_') and q.endswith('.png') and q[len(cut)+1:len(cut)+4].isdigit() and 's' not in q[len(cut)+4:-4]); by = {}
    for q in names: by.setdefault(int(q[len(cut)+1:len(cut)+4]), []).append(q)
    need = list(range(int(round(play.LEN*play.FPS))+1)); short = [f for f in need if len(by.get(f, [])) != len(play.split(f))]
    if short: print('still missing or too many:', short[:20])
    size = Image.open(os.path.join(src, names[0])).size; k = size[0]/(W[1]-W[0]); ring = cloud(); half = ring.width/2; yy, xx = np.mgrid[0:size[1], 0:size[0]].astype(np.float32)
    at = lambda x, y: ((x-W[0])*k, (y-W[2])*k)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % size, '-r', str(play.FPS), '-i', '-', '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', str(crf), '-profile:v', 'high', '-g', '30',
        '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'iec61966-2-1', '-color_range', 'tv', '-movflags', '+faststart', out], stdin=subprocess.PIPE)
    for f in need:
        if f not in by: continue
        T = play.split(f); T = T if len(T) == len(by[f]) else [f/play.FPS]*len(by[f]); total = 0
        for t, q in zip(T, sorted(by[f])):
            im = Image.open(os.path.join(src, q)).convert('RGB'); p = play.puff(t)
            if p:
                x, y, r, a = p; s = r*k/PX; w = max(2, round(ring.width*s)); c = ring.resize((w, w), Image.LANCZOS)
                if a < 1: c.putalpha(c.getchannel('A').point(lambda v: round(v*a)))
                px, py = at(x, y); box = (round(px-w/2), round(py-w/2)); im.paste(c, box, c)
            v = linear(im); g = play.glow(t)
            if g: x, y, r, a = g; px, py = at(x, y); d = np.hypot(xx-px, (yy-py)*1.25)/(r*k); v = v+a*np.exp(-d*d*1.6)[..., None]*np.array((.30, .72, 1.0), np.float32)
            total = total+v
        a = shown(total/len(by[f])); a = np.clip(a+.5, 0, 255).astype(np.uint8)
        if f == 0: Image.fromarray(a).save(first, quality=84, method=6)
        enc.stdin.write(a.tobytes())
    enc.stdin.close(); enc.wait(); print(out, size, len(by), 'pictures', os.path.getsize(out)//1000, 'kB')

if __name__ == '__main__': main(*sys.argv[1:])
