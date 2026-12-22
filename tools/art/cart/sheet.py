"""Puts the cannon, its wheel, the key and the fat figures into one picture:  python sheet.py <folder of cannon.py> <out.webp> <out.json> [preview.png]
   The figures are drawn here from thick strokes with softened corners: white with a black rim and a drop, and all black for the locked bars."""
import sys, os, json, math
import numpy as np
from PIL import Image, ImageFilter
SRC, OUT, META = sys.argv[1:4]
PX = 5                                              # picture points per field unit for the gun
KX = 3.4                                            # and for the key


def load(n):
    a = np.asarray(Image.open(os.path.join(SRC, n)).convert('RGBA'), np.float32)/255; a[..., :3] *= a[..., 3:]; return a


def pic(a):
    b = a.copy(); b[..., :3] = np.where(b[..., 3:] > 0, b[..., :3]/np.maximum(b[..., 3:], 1e-4), 0); return Image.fromarray((np.clip(b, 0, 1)*255+.5).astype(np.uint8), 'RGBA')


def size(a, k):
    h, w = a.shape[:2]; H, W = round(h*k), round(w*k); return np.stack([np.asarray(Image.fromarray(a[..., i]).resize((W, H), Image.LANCZOS)) for i in range(4)], -1).clip(0, 1)


def grow(m, r):
    """widens a soft mask by r points, with a round pen"""
    n = int(math.ceil(r)); out = m.copy(); P = np.pad(m, n)
    for dy in range(-n, n+1):
        for dx in range(-n, n+1):
            d = math.hypot(dx, dy)
            if 0 < d <= r+.5: out = np.maximum(out, P[n+dy:n+dy+m.shape[0], n+dx:n+dx+m.shape[1]]*min(1, r+.5-d))
    return out


def blur(m, s): return np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(s)), np.float32)/255


def rim(a, r, c=(.055, .05, .035), soft=0, shift=0, dark=.35):
    """black rim of r points round a picture, and a soft shadow under it"""
    p = int(r+soft*2+abs(shift)+3); a = np.pad(a, ((p, p), (p, p), (0, 0))); m = grow(a[..., 3], r); o = np.zeros_like(a); o[..., :3] = np.array(c)*m[..., None]; o[..., 3] = m; o = a+o*(1-a[..., 3:])
    if soft: s = np.roll(blur(m, soft), shift, 0)*dark; b = np.zeros_like(a); b[..., 3] = s; o = o+b*(1-o[..., 3:])
    return o


# ---------------------------------------------------------------- figures
E = 160                                             # an em on the drawing board; figures are 100 high


class Ink:
    def __init__(s): s.Y, s.X = np.mgrid[0:E*2, 0:E*2].astype(np.float32)/2+.25; s.m = np.zeros_like(s.X)
    def seg(s, pts, w, cap=True):
        """thick straight strokes; ends are square"""
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            dx, dy = bx-ax, by-ay; L = math.hypot(dx, dy); u = ((s.X-ax)*dx+(s.Y-ay)*dy)/L; v = np.abs((s.X-ax)*dy-(s.Y-ay)*dx)/L; s.m = np.maximum(s.m, ((v <= w/2) & (u >= 0) & (u <= L)).astype(np.float32))
        return s
    def arc(s, cx, cy, rx, ry, a0, a1, w):
        """a bent stroke: part of an oval ring, angles clockwise from the right"""
        t = np.degrees(np.arctan2((s.Y-cy)/ry, (s.X-cx)/rx)) % 360; d = np.hypot((s.X-cx)/rx, (s.Y-cy)/ry); i = np.hypot((s.X-cx)/max(1, rx-w), (s.Y-cy)/max(1, ry-w)); a = (t-a0) % 360 <= (a1-a0); s.m = np.maximum(s.m, ((d <= 1) & (i >= 1) & a).astype(np.float32)); return s
    def poly(s, p, v=1.):
        c = np.zeros(s.X.shape, bool); n = len(p)
        for i in range(n):
            (ax, ay), (bx, by) = p[i], p[(i+1) % n]
            if ay != by: c ^= ((ay <= s.Y) != (by <= s.Y)) & (s.X < ax+(s.Y-ay)*(bx-ax)/(by-ay))
        s.m[c] = v; return s
    def done(s, r=2.6): return (blur(np.clip(s.m, 0, 1), r*2) > .5).astype(np.float32)          # corners go round


def glyph(c):
    k = Ink(); T, B = 30, 130                       # top and bottom of the figures
    if c == '0': k.arc(80, 80, 37, 50, 0, 360, 25).poly([(66, 66), (94, 66), (94, 94), (66, 94)], 0)
    if c == '1': k.poly([(66, T), (92, T), (92, B), (65, B), (65, 60), (50, 66), (48, 46)])
    if c == '2': k.arc(79, 62, 35, 32, 172, 395, 26).poly([(88, 62), (112, 72), (86, 106), (114, 106), (114, B), (46, B), (46, 110)])
    if c == '3': k.arc(77, 57, 35, 27, 190, 450, 25).arc(77, 101, 37, 29, 270, 530, 26).poly([(66, 68), (84, 68), (84, 90), (66, 90)])
    if c == '4': k.poly([(74, T), (104, T), (104, 86), (117, 86), (117, 110), (104, 110), (104, B), (77, B), (77, 110), (41, 110), (41, 88)]).poly([(77, 62), (77, 87), (62, 87)], 0)
    if c == '5': k.poly([(48, T), (111, T), (111, 54), (72, 54), (71, 66), (50, 80), (46, 80)]).arc(76, 97, 37, 33, 205, 512, 26).poly([(46, 76), (62, 62), (74, 78), (64, 88), (47, 88)])
    if c == '6': k.arc(80, 97, 37, 33, 0, 360, 26).poly([(76, T), (107, T), (72, 88), (43, 97), (45, 84)])
    if c == '7': k.poly([(44, T), (114, T), (114, 52), (84, B), (54, B), (82, 55), (44, 55)])
    if c == '8': k.arc(80, 57, 33, 27, 0, 360, 23).arc(80, 101, 37, 29, 0, 360, 25).poly([(73, 72), (87, 72), (87, 80), (73, 80)])
    if c == '9': k.arc(80, 63, 37, 33, 0, 360, 26).poly([(84, B), (53, B), (88, 72), (117, 63), (115, 76)])
    if c == 'X': k.poly([(38, T), (69, T), (81, 58), (93, T), (123, T), (99, 79), (125, B), (94, B), (81, 101), (68, B), (36, B), (63, 80)])
    if c == 'K': k.poly([(46, T), (74, T), (74, 66), (90, T), (121, T), (97, 77), (123, B), (92, B), (74, 92), (74, B), (46, B)])
    if c == 'M': k.poly([(34, T), (62, T), (80, 74), (98, T), (126, T), (126, B), (100, B), (100, 78), (87, 106), (73, 106), (60, 78), (60, B), (34, B)])
    if c == 'B': k.arc(82, 57, 33, 27, 270, 450, 24).arc(82, 102, 37, 28, 270, 450, 25).poly([(47, T), (84, T), (84, 53), (73, 53), (73, 69), (84, 69), (84, 90), (73, 90), (73, 106), (84, 106), (84, B), (47, B)])
    if c == 'T': k.poly([(43, T), (117, T), (117, 55), (94, 55), (94, B), (66, B), (66, 55), (43, 55)])
    if c == 'a': k.arc(76, 100, 34, 32, 0, 360, 24).poly([(88, 70), (113, 70), (113, B), (88, B)])
    if c == '.': k.poly([(68, 106), (92, 106), (92, B), (68, B)])
    if c == '/': k.poly([(84, 22), (107, 22), (76, 138), (53, 138)])
    if c == '+': k.poly([(68, 48), (92, 48), (92, 70), (114, 70), (114, 94), (92, 94), (92, 116), (68, 116), (68, 94), (46, 94), (46, 70), (68, 70)])
    if c == '-': k.poly([(48, 70), (112, 70), (112, 93), (48, 93)])
    if c == 'L':                                    # the padlock
        k.arc(80, 60, 27, 33, 180, 360, 14).poly([(53, 58), (67, 58), (67, 84), (53, 84)]).poly([(93, 58), (107, 58), (107, 84), (93, 84)]); y = np.hypot((k.X-80)/38, (k.Y-102)/34); k.m[y <= 1] = 1; h = np.hypot(k.X-80, (k.Y-96)*1.05); k.m[h <= 9.5] = 0; k.poly([(76, 100), (84, 100), (87, 116), (73, 116)], 0)
    return k.done(2.2 if c not in 'L4' else 1.4)


CH = '0123456789XKMBTa./+-'
GH = 84                                             # height of a figure's cell in the sheet; the figure itself is GH * 100 / 160


def figure(c, black=False):
    m = glyph(c); K = GH*4; m = np.asarray(Image.fromarray(m).resize((K, K), Image.BOX)); u = K/160; r = 0 if black else 6.4*u; x = np.where(m.max(0) > .3)[0]; a = np.zeros((K, K, 4), np.float32)
    if black: a[..., 3] = grow(m, 2.2*u); a[..., :3] = 0
    else:
        g = grow(m, r); d = np.maximum(g, np.roll(g, round(4.6*u), 0)); d = np.maximum(d, np.roll(g, round(2.4*u), 0)); s = np.linspace(0, 1, K)[:, None]; w = np.clip(1.04-.10*np.clip((s-.45)/.35, 0, 1), 0, 1); a[..., :3] = (m*w)[..., None]*np.array([1, 1, 1])+((1-m)*d)[..., None]*np.array([.06, .045, .05]); a[..., 3] = d
    a = a.reshape(GH, 4, GH, 4, 4).mean((1, 3)); return a, [round(float(x[0])/u, 1), round(float(x[-1]+1)/u, 1)]


parts = []; meta = {}
gun = size(load('gun.png'), PX/6); wheel = size(load('wheel.png'), PX/6)
ys = np.where(gun[..., 3].max(1) > 0)[0]; xs = np.where(gun[..., 3].max(0) > 0)[0]
meta['gun'] = {'px': PX, 'a': [gun.shape[1]/2-int(xs[0]), gun.shape[0]/2-int(ys[0])]}      # the point of the picture that is (middle, y 524)
parts.append(('gun', gun[ys[0]:ys[-1]+1, xs[0]:xs[-1]+1])); parts.append(('wheel', wheel))
keys = [rim(size(load('key_%02d.png' % i), KX/6), 1.15*KX) for i in range(24)]
m = np.max([k[..., 3] for k in keys], 0); ky = np.where(m.max(1) > .02)[0]; meta['key'] = {'px': KX, 'cy': round((keys[0].shape[0]/2-int(ky[0]))/KX, 2)}
for i, k in enumerate(keys):
    x = np.where(k[..., 3].max(0) > .02)[0]; parts.append(('key%d' % i, k[ky[0]:ky[-1]+1, x[0]:x[-1]+1])); meta['key'].setdefault('ox', []).append(round((keys[0].shape[1]/2-int(x[0]))/KX, 2))
meta['num'] = {}; meta['ink'] = {}
for c in CH: a, w = figure(c); parts.append(('n'+c, a)); meta['num'][c] = w
for c in '0123456789L': a, w = figure(c, True); parts.append(('b'+c, a)); meta['ink'][c] = w

W = 1024; x = y = h = 0; at = {}
for n, a in sorted(parts, key=lambda q: -q[1].shape[0]):
    if x+a.shape[1]+2 > W: x, y, h = 0, y+h+2, 0
    at[n] = (x, y, a.shape[1], a.shape[0]); x += a.shape[1]+2; h = max(h, a.shape[0])
o = np.zeros((y+h, W, 4), np.float32)
for n, a in parts: X, Y_, w, hh = at[n]; o[Y_:Y_+hh, X:X+w] = a
meta['at'] = at; im = pic(o); im.save(OUT, quality=90, method=6, alpha_quality=95); json.dump(meta, open(META, 'w'), separators=(',', ':')); print(im.size, os.path.getsize(OUT))
if len(sys.argv) > 4: b = Image.new('RGBA', im.size, '#5fbf4f'); b.alpha_composite(im); b.convert('RGB').save(sys.argv[4])
