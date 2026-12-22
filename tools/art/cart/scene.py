"""The road of the cup-and-cannon game: clouds, hills, autumn trees and the grass road, painted by numbers.
   python scene.py <out.webp> [preview.png]
   One strip, 358 units wide (it repeats), from y=-6 to y=216 of the field, 4 pixels a unit, see-through where the sky shows."""
import sys, math
import numpy as np
from PIL import Image, ImageFilter

U, SS, W, Y0, Y1 = 4, 2, 358, -6, 216          # pixels per unit, oversampling, the strip in units
K = U * SS
PW, PH = W * K, (Y1 - Y0) * K
rng = np.random.default_rng(11)
img = np.zeros((PH, PW, 4), np.float32)        # colour already multiplied by alpha


def col(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def mix(a, b, k):
    k = np.clip(k, 0, 1)[..., None]
    return a * (1 - k) + b * k


def ramp(v, stops):
    """stops: [(value, colour)...] in rising order"""
    out = np.zeros(v.shape + (3,), np.float32) + stops[0][1]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        out = np.where((v >= a)[..., None], mix(ca, cb, (v - a) / max(1e-6, b - a)), out)
    return out


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def put(x0, y0, x1, y1, f):
    """f(X, Y) gives (colour, alpha) for the units in the box; the box wraps round the strip"""
    a, b = int(math.floor(x0 * K)), int(math.ceil(x1 * K))
    c, d = max(0, int((y0 - Y0) * K)), min(PH, int(math.ceil((y1 - Y0) * K)))
    if d <= c:
        return
    X, Y = np.meshgrid((np.arange(a, b) + .5) / K, (np.arange(c, d) + .5) / K + Y0)
    rgb, al = f(X.astype(np.float32), Y.astype(np.float32))
    al = np.clip(al, 0, 1).astype(np.float32)[..., None]
    idx = np.arange(a, b) % PW
    old = img[c:d][:, idx]
    new = np.concatenate([rgb * al, al], 2) + old * (1 - al)
    img[c:d, idx] = new


class Noise:
    """smooth value noise that repeats every W units"""
    def __init__(self, step, seed):
        self.n = max(2, round(W / step)); self.s = W / self.n
        self.g = np.random.default_rng(seed).random((200, self.n)).astype(np.float32)

    def __call__(self, X, Y):
        x, y = X / self.s, Y / self.s + 60
        i, j = np.floor(x).astype(int), np.floor(y).astype(int)
        u, v = x - i, y - j
        u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
        g = lambda a, b: self.g[b % 200, a % self.n]
        return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v


N1, N2, N3 = Noise(1.6, 1), Noise(4, 2), Noise(14, 3)
AA = .6 / K * 2


def wobble(seed, n=(5, 9, 14, 21), amp=(.028, .024, .016, .01)):
    r = np.random.default_rng(seed); p = r.random(len(n)) * math.tau
    return lambda t: sum(a * np.cos(k * t + q) for k, a, q in zip(n, amp, p))


# ---------------------------------------------------------------- sky things
def disc_cloud(discs, base, top, bottom, a0, a1, soft=.25):
    xs = [d[0] - d[2] for d in discs] + [d[0] + d[2] for d in discs]
    ys = [d[1] - d[2] for d in discs]

    def f(X, Y):
        m = np.zeros_like(X)
        for x, y, r in discs:
            m = np.maximum(m, smooth(r + soft, r - soft, np.hypot(X - x, Y - y)))
        k = np.clip((Y - min(ys)) / (base - min(ys)), 0, 1)
        return mix(col(top), col(bottom), k), m * (a0 + (a1 - a0) * k)
    put(min(xs) - 1, min(ys) - 1, max(xs) + 1, base, f)


# the broad pale arc across the sky
def arc(X, Y):
    y = 42 + ((X - 178) / 178) ** 2 * 25
    w = 9 - ((X - 178) / 178) ** 2 * 5
    return np.zeros(X.shape + (3,), np.float32) + col('#b9dcf3'), .34 * smooth(0, .5, Y - y) * smooth(w + .6, w - .4, Y - y)


put(0, 38, W, 80, arc)
put(0, 30, W, 150, lambda X, Y: (np.zeros(X.shape + (3,), np.float32) + col('#cfe9f2'),
                                 .10 * smooth(0, 3, Y - (58 + 10 * np.sin(X / W * math.tau + 1.2))) * smooth(150, 90, Y)))
disc_cloud([(79, 68, 20), (100, 78, 15.5), (112, 88, 14), (122, 97, 11), (58, 96, 18), (40, 108, 15), (85, 104, 34)], 150, '#a9d3ec', '#c9e6ea', .62, .9)
disc_cloud([(172, 98, 12.5), (186, 104, 11), (205, 96, 17), (222, 104, 15), (160, 110, 10), (240, 113, 14)], 150, '#b4daea', '#cfe9ea', .5, .85)
disc_cloud([(300, 112, 14), (318, 104, 17), (337, 111, 13), (283, 119, 10)], 150, '#b4daea', '#d5ecea', .5, .85)
disc_cloud([(108, 131, 10), (120, 124, 11), (134, 120, 12.5), (147, 126, 10), (98, 137, 8)], 150, '#eaf6ee', '#f3f8e6', .92, .95)
disc_cloud([(345, 128, 10), (357, 122, 11), (370, 129, 9)], 150, '#e4f3ee', '#eef6e6', .85, .95)
for cx, cy, s, a in ((8, 60, 1, .7),):
    disc_cloud([(cx - 6 * s, cy + 2 * s, 3 * s), (cx, cy - 1.6 * s, 4.4 * s), (cx + 5.6 * s, cy + 1.6 * s, 3.2 * s), (cx + 9 * s, cy + 3.4 * s, 1.8 * s)], cy + 4.6 * s, '#a6cfee', '#b9dbf0', a, a)


# ---------------------------------------------------------------- hills
def per(X, c):
    return (X - c + W / 2) % W - W / 2


def hill(crest, stops, edge):
    def f(X, Y):
        y = crest(X)
        d = Y - y
        c = ramp(d + (N3(X, Y * 2.2) - .5) * 5 + (N2(X, Y) - .5) * 1.2, [(v, col(h)) for v, h in stops])
        c = mix(c, col(edge), smooth(1.1, .2, d) * .8)
        return c, smooth(-.12, .12, d)
    put(0, 100, W, 151, f)


hill(lambda X: 130.5 - 20.5 * np.exp(-(per(X, 221) / 58) ** 2) - 5 * np.exp(-(per(X, 20) / 46) ** 2) + .8 * np.sin(X / W * math.tau * 5),
     [(0, '#b59d41'), (6, '#ad953c'), (16, '#a18b37'), (30, '#927c33'), (44, '#84702f')], '#c4ae54')
hill(lambda X: 135.5 - 8.5 * np.exp(-(per(X, 330) / 62) ** 2) - 5.5 * np.exp(-(per(X, 92) / 66) ** 2) + .6 * np.sin(X / W * math.tau * 7 + 1),
     [(0, '#ab9340'), (5, '#9f893a'), (12, '#8f7a33'), (20, '#7f6c2e')], '#bba54c')


# ---------------------------------------------------------------- trees
def trunk(x, top, w=7.2, seed=0):
    r = np.random.default_rng(seed)

    def f(X, Y):
        k = np.clip((Y - top) / (149 - top), 0, 1)
        h = w / 2 * (.86 + .1 * k + .32 * np.clip((k - .9) / .1, 0, 1) ** 2 + .3 * np.clip((.08 - k) / .08, 0, 1) ** 2)
        cx = x + .5 * np.sin(k * 2.4 + seed)
        u = (X - cx) / h
        t = u + (N1(X * 2.4, Y * .12) - .5) * .5
        c = ramp(t, [(-1, col('#453a30')), (-.72, col('#5d4c3f')), (-.35, col('#725e4e')), (.1, col('#665345')), (.45, col('#54453a')), (.8, col('#5b4d40')), (1, col('#3f342b'))])
        c = c * (1 - .28 * smooth(.16, 0, k))[..., None]
        # a few long cracks
        for q in (-.42, .02, .5):
            c = mix(c, col('#463a30'), smooth(.1, .02, np.abs(u - q - .07 * np.sin(Y * .35 + q * 9))) * .55 * (N2(X * .5, Y * .8 + q * 30) > .45))
        c = mix(c, col('#2f261f'), smooth(.86, .98, np.abs(u)) * .8)
        return c, smooth(1.03, .97, np.abs(u))
    put(x - w, top - 1, x + w, 149.6, f)


def line(p, w0, w1, c):
    """a twig: a bent line that gets thinner"""
    xs, ys = [q[0] for q in p], [q[1] for q in p]

    def f(X, Y):
        best = np.full(X.shape, 9.0, np.float32)
        n = len(p) - 1
        for i in range(n):
            (ax, ay), (bx, by) = p[i], p[i + 1]
            dx, dy = bx - ax, by - ay
            t = np.clip(((X - ax) * dx + (Y - ay) * dy) / (dx * dx + dy * dy), 0, 1)
            wd = w0 + (w1 - w0) * (i + t) / n
            best = np.minimum(best, np.hypot(X - ax - dx * t, Y - ay - dy * t) - wd / 2)
        return np.zeros(X.shape + (3,), np.float32) + col(c), smooth(.09, -.09, best)
    put(min(xs) - 2, min(ys) - 2, max(xs) + 2, max(ys) + 2, f)


def bend(a, b, sag, n=8):
    mx, my = (a[0] + b[0]) / 2 + sag[0], (a[1] + b[1]) / 2 + sag[1]
    return [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * mx + t * t * b[0], (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * my + t * t * b[1]) for t in np.linspace(0, 1, n + 1)]


def foliage(blobs, seed, floor=None, base=None):
    """a mass of round leaf clumps. Every clump has a lit patch with a crisp upper edge; between them it is dark, below it is brown"""
    r = np.random.default_rng(seed)
    bs = [(x + r.uniform(-.5, .5), y + r.uniform(-.4, .4), rx * r.uniform(.94, 1.06), ry * r.uniform(.94, 1.06), wobble(seed * 31 + i)) for i, (x, y, rx, ry) in enumerate(blobs)]
    x0, x1 = min(b[0] - b[2] for b in bs) - 2, max(b[0] + b[2] for b in bs) + 2
    y0, y1 = min(b[1] - b[3] for b in bs) - 2, max(b[1] + b[3] for b in bs) + 2
    lo = floor if floor is not None else y1 - 2

    def f(X, Y):
        nz = (N1(X * 1.3, Y * 1.3) - .5)
        field = np.full(X.shape, 9.0, np.float32)
        c = np.zeros(X.shape + (3,), np.float32) + col('#bf6a28')
        for x, y, rx, ry, wb in bs:
            dx, dy = (X - x) / rx, (Y - y) / ry
            a = np.arctan2(dy, dx)
            d = np.hypot(dx, dy) / (1 + wb(a))
            field = np.minimum(field, (d - 1) * (rx + ry) / 2)
            ins = smooth(1.02, .96, d)
            # inside a clump: dark rim, then the lit patch, broken into a few flat strokes
            v = 1 - np.hypot(dx + .06, dy + .16) / 1.02 + nz * .22 + (N2(X, Y) - .5) * .12
            v = np.floor(v * 7 + .5) / 7 * .6 + v * .4
            body = ramp(v, [(0, col('#a9561a')), (.14, col('#bf6722')), (.32, col('#cc752a')), (.46, col('#d68234')), (.7, col('#df8d3b')), (.95, col('#e79846'))])
            under = smooth(.25, 1, dy)
            body = mix(body, col('#a9591f'), under * .55)
            c = mix(c, body, ins * smooth(1.02, .78, d))
        if floor is not None:
            shade = smooth(lo - 7.5, lo + .5, Y)
            c = mix(c, col('#6f3f16'), shade * .82)
        else:
            c = mix(c, col('#8c4c1c'), smooth(y1 - 2 - (y1 - y0) * .42, y1 - 2, Y) * .75)
        edge = field + nz * .5
        c = mix(c, col('#7d4212'), smooth(-.7, -.12, edge) * .75)
        m = smooth(.1, -.1, edge)
        if floor is not None:
            m = m * smooth(lo + .25, lo - .25, Y + nz * 1.6 + .35 * np.sin(X * 1.7 + seed))
        return c, m
    put(x0, y0, x1, min(y1, lo + 2), f)
    # loose leaves stick out here and there
    for _ in range(int((x1 - x0) / 7)):
        b = bs[r.integers(len(bs))]; a = r.uniform(-2.6, -.5); px, py = b[0] + math.cos(a) * (b[2] + .7), b[1] + math.sin(a) * (b[3] + .7)
        if min(np.hypot((px - q[0]) / q[2], (py - q[1]) / q[3]) for q in bs) > 1.03:
            line([(px - .7, py - .5), (px, py + .3), (px + .8, py - .6)], .42, .25, '#8a5a2c')


CROWN = [(0, -9.5, 17, 9), (-19.6, -3.9, 5, 4.2), (19.6, -4, 5.2, 4.4), (-10.2, -18, 6.2, 5), (.8, -20, 7, 5.4), (10.6, -17.8, 6.4, 5.2), (-15.2, -11, 6.2, 5.4), (15.6, -11, 6.6, 5.6),
         (-6.4, -13.2, 7, 5.8), (6.8, -12.6, 7.6, 6), (-12.4, -5.2, 7, 5.4), (12.6, -5.4, 7.4, 5.6), (-.2, -6.4, 8.8, 6.4)]


def tree(x, y, seed, puffs, flip=False, s=.95):
    """y: where the crown's flat underside is"""
    r = np.random.default_rng(seed + 500)
    trunk(x, y - 1, 7.6 * s, seed)
    # the fork under the crown, with bits of light between the twigs
    for d in (-1, 1):
        line(bend((x + d * 2.4, y + 7), (x + d * 7.4, y + .2), (d * -.8, -1.6)), 1.5, .5, '#4a3c31')
        line(bend((x + d * 3, y + 9 + r.uniform(0, 3)), (x + d * 6.6, y + 5 + r.uniform(0, 2)), (0, -1.2)), .9, .35, '#4a3c31')
        line([(x + d * 6.6, y + 5.2), (x + d * 7.6, y + 4.4 + r.uniform(-.6, .8))], .4, .25, '#4a3c31')
    for px, py, w in puffs:
        d = 1 if px > x else -1
        line(bend((x + d * 2.6, py + 7), (px - d * w * .3, py + 2), (0, .6)), 1.5, .8, '#5a4a3d')
        foliage([(px, py, w, w * .7), (px + d * w * .55, py + w * .12, w * .62, w * .52)] if w > 6 else [(px, py, w, w * .84)], seed * 7 + int(px), None)
    for i in range(r.integers(3, 6)):                                   # hanging vines
        a = r.uniform(5, 19) * r.choice((-1, 1)); L = r.uniform(1.6, 4.6); w = r.uniform(1.4, 2.8)
        line(bend((x + a - w, y - .6), (x + a + w, y - .6), (r.uniform(-.8, .8), L * 1.7)), .42, .42, '#6b4a2a')
    foliage([((-bx if flip else bx) * s + x, by * s + y, rx * s, ry * s) for bx, by, rx, ry in CROWN], seed, y)
    for i in range(5):                                                   # light through the leaves over the trunk
        put_dot(x + r.uniform(-4.4, 4.4), y - r.uniform(.1, 1.4), r.uniform(.3, .62), '#e9f3ec')


def put_dot(x, y, rad, c):
    put(x - rad - 1, y - rad - 1, x + rad + 1, y + rad + 1, lambda X, Y: (np.zeros(X.shape + (3,), np.float32) + col(c), smooth(rad + .08, rad - .08, np.hypot(X - x, (Y - y) * 1.2)) * .95))


for o, sd in ((0, 1), (179, 2)):
    tree(o + 16, 114, sd * 10 + 1, [(o + 7.4 - (sd - 1) * 1, 129.6, 7.6)], sd == 2)
    tree(o + 139, 114, sd * 10 + 5, [(o + 128.6, 129.4, 8), (o + 114.8, 129.2, 5)], sd == 1)
    tree(o + 106, 103.4, sd * 10 + 4, [(o + 96.6, 118.4, 6.9)], sd == 2)
    tree(o + 48, 92.4, sd * 10 + 2, [(o + 58.6, 108.2, 8.4), (o + 36.6, 123.4, 6)], False)
    tree(o + 78, 92, sd * 10 + 3, [], True)


# ---------------------------------------------------------------- the road
def road(X, Y):
    y = Y + (N2(X * .6, Y * 1.2) - .5) * .7
    c = ramp(y, [(149, col('#b59d44')), (150.4, col('#c9b548')), (153, col('#c1ac49')), (154.4, col('#a8923c')), (155.2, col('#a18940')), (163, col('#9d8841')), (170.8, col('#98843d')), (171.4, col('#aa9641')),
                 (173.6, col('#ab9744')), (174.4, col('#99833a')), (180, col('#97803a')), (190, col('#8d7b39')), (201, col('#877538')), (202.4, col('#8d7b36')), (204, col('#a08c39')), (206.6, col('#aa9441')), (209, col('#94802f'))])
    # broad, very soft strokes along the road
    c = c * (1 + (N3(X * .35, Y * 2.6) - .5) * .07 + (N2(X * .25, Y * 1.8) - .5) * .035)[..., None]
    n = 15; p = W / n
    u = (X + 3.2) % p
    d = smooth(.2, .5, u) * smooth(p - 4.4, p - 4.7, u) * smooth(176.5, 176.9, Y) * smooth(181.1, 180.7, Y)
    c = mix(c, col('#ae9a45'), d * .95)
    return c


edge = Noise(5.2, 21); edge2 = Noise(2.1, 22)


def lip(X):
    a = X * 0
    return 208.6 + 3.4 * edge(X, a + 5) + 1.7 * edge2(X, a + 9)


def ground(X, Y):
    c = road(X, Y); y = lip(X)
    c = mix(c, col('#7f5f28'), smooth(-1.5, -.2, Y - y) * .9)
    # lighter dashes of grass on the front edge
    s = (N2(X * .5, X * 0 + 3) > .56) * smooth(205, 205.3, Y) * smooth(206.6, 206.2, Y)
    c = mix(c, col('#bda74d'), s * .8)
    return c, smooth(149, 149.25, Y) * smooth(.15, -.15, Y - y)


put(0, 148, W, 216, ground)
# blades of grass along the far edge
r = np.random.default_rng(77); x = 0
while x < W:
    n = r.integers(1, 4)
    for i in range(n):
        px = x + i * 1.05; h = r.uniform(.6, 1.7); lean = (i - n / 2) * .5
        line([(px, 150), (px + lean * .4, 150 - h * .6), (px + lean, 149.4 - h)], .7, .25, r.choice(['#d3c04f', '#c4ae45', '#dccb63']))
    x += r.uniform(4, 15)

# ---------------------------------------------------------------- out
a = img[..., 3:4]
rgb = np.where(a > 0, img[..., :3] / np.maximum(a, 1e-4), 0)
out = np.concatenate([rgb * a, a], 2).reshape(PH // SS, SS, PW // SS, SS, 4).mean((1, 3))
a = out[..., 3:4]
out = np.concatenate([np.where(a > 0, out[..., :3] / np.maximum(a, 1e-4), 0), a], 2)
pic = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
pic.save(sys.argv[1], quality=88, method=6, alpha_quality=92)
if len(sys.argv) > 2:
    H = pic.height
    ys = (np.arange(H) + .5) / U + Y0
    sky = ramp(ys.astype(np.float32), [(-6, col('#4f95f4')), (13, col('#5399f1')), (27, col('#5ea1ef')), (40, col('#69a8eb')), (52, col('#77b0e7')), (65, col('#82b8e6')), (78, col('#8fc4e5')), (90, col('#a8d3e4')), (103, col('#badde3')), (150, col('#c9e6e4'))])
    bg = Image.fromarray((np.repeat(sky[:, None], pic.width, 1) * 255).astype(np.uint8)).convert('RGBA')
    bg.alpha_composite(pic); bg.convert('RGB').save(sys.argv[2])
