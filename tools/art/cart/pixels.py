"""The figures of the cup-and-cannon game, in pixel art: the gunner, the zombies, the reaper and the dragon.
   python pixels.py <out.webp> <out.json> [preview.png]
   Everything is drawn one art pixel at a time: rows of letters for the small figures, flat shapes without soft edges for the big ones."""
import sys, json, math
import numpy as np
from PIL import Image, ImageDraw

INK = '#0f0b0d'


def rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


class Pic:
    def __init__(s, w, h):
        s.im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); s.d = ImageDraw.Draw(s.im); s.w, s.h = w, h

    def rect(s, x, y, w, h, c):
        s.d.rectangle([x, y, x + w - 1, y + h - 1], fill=rgb(c)); return s

    def poly(s, p, c):
        """points are pixel corners; a pixel belongs to the shape when its middle does"""
        n = len(p)
        for y in range(max(0, int(min(q[1] for q in p)) - 1), min(s.h, int(max(q[1] for q in p)) + 2)):
            yc = y + .5; xs = []
            for i in range(n):
                (ax, ay), (bx, by) = p[i], p[(i + 1) % n]
                if (ay <= yc) != (by <= yc):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                a, b = math.ceil(a - .5), math.ceil(b - .5) - 1
                if b >= a:
                    s.d.line([(a, y), (b, y)], fill=rgb(c))
        return s

    def ell(s, cx, cy, rx, ry, c, part=None):
        for y in range(max(0, int(cy - ry) - 1), min(s.h, int(cy + ry) + 2)):
            for x in range(max(0, int(cx - rx) - 1), min(s.w, int(cx + rx) + 2)):
                u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
                if u * u + v * v <= 1 and (part is None or part(u, v)):
                    s.im.putpixel((x, y), rgb(c))
        return s

    def line(s, p, c, w=1):
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            n = max(1, int(max(abs(bx - ax), abs(by - ay)) * 2))
            for i in range(n + 1):
                x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
                s.rect(math.floor(x - (w - 1) / 2), math.floor(y - (w - 1) / 2), w, w, c)
        return s

    def map(s, x, y, rows, pal):
        n = len(rows[0])
        for j, r in enumerate(rows):
            assert len(r) == n, (len(r), n, r)
            for i, ch in enumerate(r):
                if ch in pal and 0 <= x + i < s.w and 0 <= y + j < s.h:
                    s.im.putpixel((x + i, y + j), rgb(pal[ch]))
        return s

    def paste(s, o, x, y):
        s.im.alpha_composite(o.im, (max(0, x), max(0, y)), (max(0, -x), max(0, -y))); return s

    def swap(s, table):
        a = np.array(s.im)
        for k, v in table.items():
            m = (a[..., :3] == np.array(rgb(k)[:3])).all(-1) & (a[..., 3] > 0); a[m] = rgb(v)
        s.im = Image.fromarray(a); s.d = ImageDraw.Draw(s.im); return s

    def outline(s, c=INK, corners=False):
        a = np.array(s.im); on = a[..., 3] > 0; p = np.pad(on, 1)
        near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if corners:
            near |= p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
        a[near & ~on] = rgb(c); s.im = Image.fromarray(a); s.d = ImageDraw.Draw(s.im); return s

    def flip(s):
        s.im = s.im.transpose(Image.FLIP_LEFT_RIGHT); s.d = ImageDraw.Draw(s.im); return s

    def copy(s):
        o = Pic(s.w, s.h); o.im = s.im.copy(); o.d = ImageDraw.Draw(o.im); return o


# ------------------------------------------------------------------ zombies
G = {'K': '#0d1712', '1': '#8ac0a2', '2': '#6cab8b', '3': '#4f9073', '4': '#3b715a', '5': '#295242', 'y': '#fbffdf', 'Y': '#c3e06a', 'g': '#5d9d49',
     'r': '#8a1c26', 'R': '#54101a', 'h': '#93b9a8', 'H': '#64897a', 'w': '#b5b3a4', 'f': '#3b1712', 'm': '#9b5a55', 'M': '#6a2d2e', 'd': '#3c1416', 'b': '#1b2b22'}
HEAD = ['.....KKKKKKKK.....',
        '...KK22222223KK...',
        '..K2211222222334K.',
        '.K22111122222334K.',
        '.K211112222223344K',
        '.K221122222223344K',
        '.K222222222233344K',
        '.K322222222333445K',
        '.K433322233344455K',
        '.K554443334445555K',
        '.KgY5432234gY5554K',
        '.KyyY432234yyY554K',
        '.Kyy5422234yy5445K',
        '.K254322223553444K',
        '.K223322223434444K',
        '.K223332223334444K']
BODY = ['.K122332223334445K',
        '.K122332222334445K',
        '.K122343322334445K',
        '..K12245432233445K',
        '..K1223543223445K.',
        '..K112223332344K..',
        '..KrrrrrrrrrrRRK..',
        '..KrRrrrrrrrRRRK..',
        '...KRRRKKKRRRRK...']
LEG = ['KwwK', 'KwHK', 'KffK', 'KKK.']
ARM = ['.KKK.', 'KmmMK', 'KmmMK', 'KmmMK', 'KmmMK', 'KmMdK', 'KmMdK', 'KKKKK', 'KhhHK', 'KhhHK', 'KKKK.']
FIST = ['KKK', 'KhK', 'KhK', 'KhH', 'KKK']


def zombie(i, kind='zombie'):
    """six steps of the walk: the body rocks, the legs and arms swing against each other"""
    s = math.sin(i / 6 * math.tau); b = [0, 0, 1, 0, 0, 1][i]; sw = round(s * 1.6)
    p = Pic(24, 33)
    ox, oy = 2, 2 + b
    p.map(ox + 4 + max(0, -sw) - 1, oy + 24 - b - (1 if s > .5 else 0), LEG, G)
    p.map(ox + 10 + min(0, sw) + 1, oy + 24 - b - (1 if s < -.5 else 0), LEG, G)
    p.map(ox - 1 + (1 if s > .3 else 0), oy + 15 - sw, FIST, G)
    p.map(ox, oy, HEAD + BODY, G)
    p.map(ox + 13 + (1 if s < -.3 else 0), oy + 11 + sw, ARM, G)
    if kind == 'bucket':
        P = {'K': '#101318', 'a': '#eef3f7', 'b': '#c3ccd6', 'c': '#97a3b1', 'd': '#6b7787', 'e': '#475261', 'r': '#9a5a3a'}
        p.map(ox - 1, oy - 2, ['....KKKKKKKKKK.....',
                               '...KccccccccddK....',
                               '..KabbbbbcccddeK...',
                               '..KabbbbbbcccdeK...',
                               '..KabbbrbbcccdeK...',
                               '.KabbbbrrbccccdeK..',
                               '.KabbbbbbbccrcdeK..',
                               '.KabbbbbbbccccdeK..',
                               'KabbbbbbbbcccccdeK.',
                               'KabbbbbbbbccccdeeK.',
                               'KaaabbbbbbbcccccdeK',
                               'KeeeeeeeeeeeeeeeeeK',
                               '.KKKKKKKKKKKKKKKKK.'], P)
    if kind == 'runner':
        # leans into the run, tattered shirt, burning eyes
        a = np.array(p.im); o = np.zeros_like(a)
        for y in range(33):
            k = max(0, (22 - y) // 6)
            o[y, :24 - k] = a[y, k:] if k else a[y]
        p.im = Image.fromarray(o); p.d = ImageDraw.Draw(p.im)
        p.swap({'#fbffdf': '#fff3c0', '#c3e06a': '#ff8a2a', '#5d9d49': '#c23a1c', '#8ac0a2': '#b5c07a', '#6cab8b': '#97a75f', '#4f9073': '#778a4a', '#3b715a': '#586a38', '#295242': '#3b4a28',
                '#8a1c26': '#3f4f78', '#54101a': '#28344f', '#9b5a55': '#5d6f9c', '#6a2d2e': '#3c4a70', '#3c1416': '#222b45', '#93b9a8': '#b5c07a', '#64897a': '#778a4a'})
    return p


def brute(i):
    """a hulk twice their size: small head between huge shoulders, a torn brown waistcoat, a plank with nails"""
    s = math.sin(i / 6 * math.tau); b = [0, 0, 1, 1, 0, 0][i]; sw = round(s * 2)
    p = Pic(52, 50); g = lambda k: G[str(k)]
    # legs
    for x, l in ((13, sw), (25, -sw)):
        p.rect(x + l, 38, 9, 8 - (1 if l > 0 else 0), '#5b4632').rect(x + l + 6, 38, 3, 8 - (1 if l > 0 else 0), '#41311f').rect(x + l - 2, 45 - (1 if l > 0 else 0), 11, 3, '#2d2018')
    y = b
    # far arm
    p.poly([(35, 14 + y), (43, 17 + y), (46, 27 + y + sw), (43, 35 + y + sw), (37, 34 + y + sw), (38, 25 + y)], g(4)).ell(41, 36 + y + sw, 4.4, 3.6, g(5))
    # trunk
    p.poly([(9, 14 + y), (15, 9 + y), (31, 8 + y), (39, 13 + y), (40, 26 + y), (35, 40 + y), (12, 40 + y), (8, 27 + y)], g(3))
    p.poly([(10, 14 + y), (16, 10 + y), (26, 9 + y), (25, 18 + y), (14, 24 + y), (10, 23 + y)], g(2)).poly([(12, 13 + y), (18, 11 + y), (20, 13 + y), (13, 19 + y)], g(1))
    p.poly([(32, 12 + y), (39, 14 + y), (39, 27 + y), (35, 40 + y), (30, 40 + y), (33, 26 + y)], g(4))
    # waistcoat
    p.poly([(24, 9 + y), (33, 9 + y), (39, 14 + y), (39, 27 + y), (36, 38 + y), (33, 35 + y), (30, 39 + y), (27, 35 + y), (27, 22 + y)], '#6d4a2f').poly([(33, 10 + y), (39, 14 + y), (39, 27 + y), (36, 38 + y), (34, 35 + y), (35, 22 + y)], '#4c321f')
    p.poly([(9, 24 + y), (14, 24 + y), (16, 33 + y), (14, 38 + y), (11, 36 + y)], '#6d4a2f').rect(26, 18 + y, 1, 14, '#8a6240')
    p.line([(16, 27 + y), (23, 26 + y)], g(4)).line([(15, 31 + y), (23, 31 + y)], g(4)).line([(20, 24 + y), (20, 36 + y)], g(4))
    p.rect(12, 37 + y, 24, 3, '#2d2018').rect(20, 37 + y, 4, 3, '#c9a13a')
    # head, sunk between the shoulders
    p.poly([(12, 5 + y), (15, 2 + y), (24, 2 + y), (28, 5 + y), (28, 14 + y), (25, 18 + y), (14, 18 + y), (11, 14 + y)], g(3)).poly([(13, 5 + y), (16, 3 + y), (22, 3 + y), (21, 8 + y), (13, 9 + y)], g(2)).rect(15, 4 + y, 4, 2, g(1)).rect(25, 5 + y, 3, 10, g(4))
    p.rect(12, 8 + y, 12, 2, g(5)).rect(12, 10 + y, 3, 2, '#ffe9a0').rect(20, 10 + y, 3, 2, '#ffe9a0').rect(13, 11 + y, 1, 1, '#e0332a').rect(21, 11 + y, 1, 1, '#e0332a').rect(16, 11 + y, 3, 3, g(2)).rect(13, 15 + y, 10, 2, '#16241c')
    for x in (13, 16, 19, 22):
        p.rect(x, 15 + y, 1, 1, '#e8e4cc')
    p.line([(17, 0 + y), (19, 2 + y)], '#2b1c18').line([(21, 0 + y), (21, 2 + y)], '#2b1c18')
    # near arm with the plank
    ay = -sw
    p.poly([(4, 17 + y), (9, 13 + y), (15, 16 + y), (15, 24 + y), (11, 33 + y + ay), (4, 32 + y + ay), (3, 24 + y)], g(2)).poly([(11, 16 + y), (15, 17 + y), (15, 24 + y), (11, 33 + y + ay), (8, 32 + y + ay), (11, 24 + y)], g(3)).rect(5, 18 + y, 3, 4, g(1))
    q = Pic(52, 50); q.poly([(-1, 13), (5, 11), (10, 36), (5, 38)], '#9a6a3c').poly([(3, 12), (5, 11), (10, 36), (8, 37)], '#73492a').line([(1, 18), (3, 26)], '#b98550').rect(0, 14, 2, 1, '#c9ccd2').rect(1, 20, 2, 1, '#c9ccd2').rect(5, 15, 2, 1, '#8b9099'); q.outline()
    p.outline(); p.paste(q, 0, y + ay - 3)
    p.ell(8, 34 + y + ay, 5, 4.2, INK).ell(8, 34 + y + ay, 4, 3.3, g(2)).rect(5, 33 + y + ay, 1, 3, g(4)).rect(8, 33 + y + ay, 1, 3, g(4))
    return p


# ------------------------------------------------------------------ the gunner
def cowboy(fire, breath):
    p = Pic(50, 46); X, Y = 4, 4 + breath
    P = lambda pts, c: p.poly([(x + X, y + Y) for x, y in pts], c)
    R = lambda x, y, w, h, c: p.rect(x + X, y + Y, w, h, c)
    # boots and trousers stay on the ground
    y0 = Y - breath
    for x in (10, 21):
        p.rect(x + X, y0 + 34, 5, 3, '#2b2024').rect(x + X, y0 + 36, 6, 3, '#8f7d74').rect(x + X, y0 + 36, 3, 1, '#d8ccc2').rect(x + X, y0 + 38, 6, 1, '#4b3a35')
    # body: dark coat, waistcoat, red scarf
    P([(9, 24), (27, 24), (28, 34), (9, 34)], '#6b4a33'); P([(9, 24), (14, 24), (13, 34), (9, 34)], '#543725'); R(15, 27, 8, 7, '#94785a'); R(16, 28, 2, 5, '#b0946f'); R(9, 33, 19, 2, '#2f1f19'); R(17, 33, 3, 2, '#e8b63a'); R(14, 26, 1, 8, '#3a261b'); R(23, 26, 1, 8, '#3a261b')
    # hair, face
    R(8, 15, 20, 7, '#1a1213'); R(10, 16, 16, 8, '#f7dcbf'); R(10, 21, 16, 3, '#e9c3a0'); R(8, 16, 2, 6, '#2b1d1d'); R(26, 16, 2, 6, '#2b1d1d')
    P([(10, 16), (14, 16), (18, 18.6), (18, 20), (13, 18.6), (10, 18)], '#ffffff'); P([(26, 16), (22, 16), (18, 18.6), (18, 20), (23, 18.6), (26, 18)], '#ffffff')          # bushy white brows
    R(12, 19, 4, 1, INK); R(20, 19, 4, 1, INK); R(13, 20, 2, 1, INK); R(21, 20, 2, 1, INK)
    R(17, 19, 2, 3, '#efbf99'); R(17, 21, 2, 1, '#d99f78')
    P([(11, 22), (18, 21.4), (25, 22), (27, 25), (22, 24.4), (18, 23.4), (14, 24.4), (9, 25)], '#fdf8ef'); R(16, 24, 4, 1, '#3b2020')                               # moustache
    P([(10, 25), (26, 25), (24, 28), (20, 29), (18, 31), (16, 29), (12, 28)], '#c8453f'); R(12, 25, 6, 1, '#e0675c'); R(17, 28, 2, 2, '#96302f')
    # the hat: battered crown, wide brim curled up at both ends
    P([(9, 4), (10, 1.4), (13, .4), (16, 1.6), (18, 1.6), (21, .2), (24, 1), (25.6, 4), (27, 9), (27.6, 13.6), (8.6, 13.6)], '#66403f')
    P([(9, 4), (10, 1.4), (13, .4), (14, 1.6), (12, 5), (11.4, 13), (8.6, 13)], '#7d5250'); P([(18, 2), (21, .4), (23.6, 1.4), (24, 5), (22, 8.6), (18.6, 6)], '#80575a'); P([(23.4, 2), (25.6, 4), (27, 9), (27.6, 13), (24, 13), (24.6, 8)], '#4c2c31'); P([(15, 2.4), (18, 2.4), (17, 7), (15.6, 6)], '#50302f')
    R(9, 11, 18, 3, '#2f1a1e'); R(9, 11, 18, 1, '#472a2b')
    P([(0, 9), (3, 8), (5, 9.4), (6, 12), (10, 13.4), (18, 14.2), (26, 13.4), (28.6, 11.4), (31, 9.4), (34.6, 9), (36.4, 11), (35.4, 14), (31, 16), (25, 17), (18, 17.4), (11, 17), (5, 16), (1.4, 13)], '#6d4442')
    P([(1, 9), (3, 8.4), (4.6, 10), (5.6, 12.6), (10, 14.2), (10, 15), (4.6, 14), (2, 12)], '#86595a'); P([(29, 11.6), (32, 9.8), (34.6, 9.6), (35.6, 11), (33, 13), (28, 14.4)], '#86595a'); P([(6, 15.4), (18, 16.4), (30, 15.4), (25, 17), (18, 17.4), (11, 17)], '#3f252a')
    # arms
    P([(7, 25), (11, 25), (12, 30), (8, 31.4), (5.6, 29)], '#5c3e2b'); P([(26, 25), (30, 26), (32, 29), (29, 31.4), (26, 30)], '#5c3e2b')
    p.outline()
    # the left revolver is held up, the right one points up and away, or down the road when it fires
    g = Pic(50, 46); A = lambda pts, c: g.poly([(x + X, y + Y) for x, y in pts], c); Q = lambda x, y, w, h, c: g.rect(x + X, y + Y, w, h, c)
    A([(11.6, 5.6), (14.2, 6), (12.6, 15.4), (9.8, 15)], '#c9ccd4'); A([(11.6, 5.6), (12.7, 5.8), (11, 15), (9.8, 15)], '#eef1f5'); A([(8.8, 14.6), (13, 15.2), (12.2, 20.6), (7.8, 20)], '#9aa0ad'); A([(9.4, 15.6), (10.8, 15.8), (10, 20), (8.6, 19.8)], '#dfe3ea'); A([(8, 20), (11.6, 20.6), (10.6, 24.6), (7.6, 24)], '#7a4e2c')
    if fire:
        Q(34, 21, 11, 2, '#eef1f5'); Q(34, 23, 11, 1, '#9aa0ad'); Q(44, 20, 1, 1, '#c9ccd4'); Q(29, 20, 6, 5, '#aab0bc'); Q(29, 21, 6, 1, '#e3e7ed'); Q(30, 23, 4, 1, '#6d7482'); A([(27, 24), (31, 25), (29.6, 30), (26, 29)], '#7a4e2c')
    else:
        A([(38, 9), (40, 11), (33.4, 17.8), (31.2, 15.6)], '#c9ccd4'); A([(38, 9), (39, 10), (32.2, 16.8), (31.2, 15.6)], '#eef1f5'); A([(30.4, 15.4), (34, 18.8), (30.4, 22.6), (26.8, 19.4)], '#9aa0ad'); A([(30, 16.4), (31.4, 17.8), (28.6, 20.8), (27.4, 19.6)], '#dfe3ea'); A([(27.4, 20.4), (30.6, 23), (30.6, 28), (27.4, 27)], '#7a4e2c')
    g.outline()
    h = Pic(50, 46); h.rect(X + 7, Y + 21, 5, 4, '#f4cfa8').rect(X + 7, Y + 24, 5, 1, '#d9a87e'); (h.rect(X + 27, Y + 24, 5, 4, '#f4cfa8').rect(X + 27, Y + 27, 5, 1, '#d9a87e') if fire else h.rect(X + 27, Y + 23, 5, 4, '#f4cfa8').rect(X + 27, Y + 26, 5, 1, '#d9a87e')); h.outline()
    p.paste(g, 0, 0).paste(h, 0, 0); return p


# ------------------------------------------------------------------ the reaper
V = dict(a='#c6a6ff', b='#9a6bf2', c='#6f38df', d='#4a1fae', e='#2d1272', o='#f0b43c', O='#b87418', x='#120a1c')


def curve(p, n=10):
    """a smooth line through the points"""
    q = [p[0]] + list(p) + [p[-1]]; out = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n; a, b, c, d = q[i - 1], q[i], q[i + 1], q[i + 2]
            out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out + [tuple(p[-1])]


def reaper(i):
    """floats: the hem of the robe waves, the cloak swings. The scythe is a picture of its own"""
    t = i / 4 * math.tau; p = Pic(66, 74); w = lambda k: math.sin(t + k) * 1.6
    # tattered hem
    hem = [(17, 40)] + [(14 + j * 3.4 + w(j) * .5, 62 + (6 if j % 2 else 0) + w(j * 1.7)) for j in range(11)] + [(47, 40)]
    p.poly(hem, V['c']); p.poly([(x * .62 + 11, y) for x, y in hem], V['b']); p.poly([(38, 40), (47, 40), (49 + w(9) * .5, 62 + w(17)), (45, 66), (41, 58)], V['d'])
    for j in (20, 27, 34, 41):
        p.line([(j, 46), (j - 1 + w(j) * .4, 60)], V['d'])
    # cloak over the shoulders
    p.poly([(9, 32), (20, 24), (44, 24), (56, 32), (58, 44 + w(1)), (50, 50 + w(2)), (44, 42), (20, 42), (14, 50 + w(3)), (6, 44 + w(4))], V['c'])
    p.poly([(10, 32), (21, 25), (30, 25), (26, 38), (18, 42), (12, 46), (8, 42)], V['b']); p.poly([(11, 32), (18, 28), (20, 30), (13, 39), (9, 40)], V['a']); p.poly([(45, 26), (55, 32), (57, 43 + w(1)), (50, 49 + w(2)), (47, 40)], V['d'])
    # gold edges of the cloak, crossing at a red stone
    p.line(curve([(9, 34), (18, 38), (30, 45)]), V['o'], 2); p.line(curve([(55, 34), (46, 38), (34, 45)]), V['o'], 2); p.line([(9, 35), (18, 39), (30, 46)], V['O']); p.line([(55, 35), (46, 39), (34, 46)], V['O'])
    # belt
    p.poly([(21, 48), (43, 48), (44, 52), (20, 52)], V['e']); p.line([(21, 48), (43, 48)], V['o']); p.line([(20, 52), (44, 52)], V['o'])
    # hood
    p.poly([(18, 26), (17, 14), (21, 6), (28, 2), (36, 2), (43, 6), (47, 14), (46, 26), (40, 33), (24, 33)], V['c']); p.poly([(19, 24), (18, 14), (22, 7), (28, 3), (34, 3), (30, 8), (24, 13), (22, 24)], V['b']); p.poly([(21, 14), (24, 7), (29, 4), (27, 8), (23, 15)], V['a']); p.poly([(43, 8), (46, 14), (45, 26), (40, 32), (42, 20)], V['d'])
    p.ell(32, 20, 11.4, 13, V['o']); p.ell(32, 20.4, 9.8, 11.6, V['O']); p.ell(32, 20.6, 9, 11, V['x'])
    # the eyes burn
    for d, x in ((1, 24), (-1, 40)):
        p.poly([(x, 17), (x + d * 5, 20), (x + d * 5, 22), (x + d * 1, 21)], '#e0232f'); p.rect(x + (2 if d > 0 else -4), 19, 2, 2, '#ffb38a')
    p.rect(27, 27, 10, 1, '#3c2a55')
    p.ell(32, 45.5, 4, 4, V['o']); p.ell(32, 45.5, 2.6, 2.6, '#c3172c'); p.rect(31, 44, 1, 1, '#ffc0b0')
    # sleeves, bone hands
    for d, x, y in ((-1, 12, 46 + w(3) * .5), (1, 52, 45 + w(1) * .5)):
        p.poly([(x - 5, y - 8), (x + 5, y - 8), (x + 7 * (d > 0) + 5 * (d < 0), y + 4), (x - 7 * (d < 0) - 5 * (d > 0), y + 4)], V['c'] if d > 0 else V['b']); p.line([(x - 6, y + 4), (x + 6, y + 4)], V['o'], 2)
        for k in range(3):
            p.rect(int(x - 4 + k * 3), int(y + 6), 2, 5 - (k == 1), '#f3ecff'); p.rect(int(x - 3 + k * 3), int(y + 6), 1, 5 - (k == 1), '#bfa9e8')
    return p.outline()


def scythe():
    p = Pic(74, 74)
    p.line([(10, 66), (45, 14)], '#8a4b26', 3); p.line([(9, 65), (44, 13)], '#b86c3a'); p.line([(12, 67), (46, 15)], '#5b2c14')
    for k in (.2, .5, .8):
        x, y = 10 + 35 * k, 66 - 52 * k; p.rect(int(x) - 2, int(y) - 1, 5, 3, V['o'])
    out = curve([(38, 13), (52, 8), (64, 18), (70, 36), (69, 54)]); inn = curve([(69, 54), (62, 38), (54, 27), (40, 22)])
    p.poly(out + inn, '#b79bf5'); mid = curve([(69, 54), (65, 37), (57, 23), (42, 17)]); p.poly(curve([(40, 22), (54, 27), (62, 38), (69, 54)]) + mid, '#ffffff'); p.poly([(36, 10), (44, 9), (46, 23), (39, 24)], V['O']); p.poly([(37, 11), (42, 10), (43, 22), (40, 23)], V['o'])
    return p.outline()


# ------------------------------------------------------------------ the dragon
D = ['#223a1c', '#31552a', '#437236', '#5b9143', '#7fb256', '#a9cf73']      # greens, dark to light
Bn = ['#6d4a34', '#a27a52', '#cfae7b', '#ead3a0']                             # belly and membrane


def scales(p, mask_colors, seed, dens=.35):
    """breaks flat greens up into little scales: short dark arcs with a light spot over each"""
    r = np.random.default_rng(seed); a = np.array(p.im); keys = [rgb(c)[:3] for c in mask_colors]
    out = a.copy(); H, W = a.shape[:2]
    for y in range(1, H - 1, 3):
        for x in range((y // 3 % 2) * 2, W - 3, 4):
            c = tuple(a[y, x, :3])
            if a[y, x, 3] and c in keys and r.random() < dens:
                i = keys.index(c); lo, hi = rgb(mask_colors[max(0, i - 1)]), rgb(mask_colors[min(len(keys) - 1, i + 1)])
                for dx, dy, q in ((0, 0, lo), (1, 1, lo), (2, 1, lo), (3, 0, lo), (1, 0, hi), (2, 0, hi)):
                    if a[y + dy, x + dx, 3] and tuple(a[y + dy, x + dx, :3]) == c:
                        out[y + dy, x + dx] = q
    p.im = Image.fromarray(out); p.d = ImageDraw.Draw(p.im); return p


def wing(k, near):
    """k: 1 up, 0 level, -1 down. Fingers fan out from the wrist, the membrane hangs between them"""
    p = Pic(160, 200); sx, sy = 62, 126                      # shoulder
    wr = (sx + 20 * (1 if near else -.4), sy - 46 * (.55 + .45 * k))
    f = []
    for j, (a, L) in enumerate(((-62, 58), (-34, 66), (-6, 60), (22, 46))):
        q = math.radians(a - k * 26 + (18 if near else -46)); f.append((wr[0] + math.cos(q) * L, wr[1] + math.sin(q) * L))
    edge = []
    for a, b in zip(f, f[1:] + [(sx + 14, sy + 10)]):
        m = ((a[0] + b[0]) / 2 * .82 + wr[0] * .18, (a[1] + b[1]) / 2 * .82 + wr[1] * .18); edge += curve([a, m, b])[:-1]
    skin = [wr] + edge + [(sx, sy)]
    p.poly(skin, Bn[2] if near else Bn[1])
    c = (sum(q[0] for q in skin) / len(skin), sum(q[1] for q in skin) / len(skin))
    p.poly([(wr[0] * .35 + x * .65, wr[1] * .35 + y * .65) for x, y in skin], Bn[3] if near else Bn[2])
    # dark hollows along the arm, rings like eyes on the skin
    p.poly([wr, (sx, sy), (sx + 14, sy + 8), ((wr[0] + sx) / 2 + 12, (wr[1] + sy) / 2)], Bn[0] if near else '#54382a')
    r = np.random.default_rng(3 if near else 4)
    a = np.array(p.im)
    for j, (u, v) in enumerate(zip(f, f[1:] + [(sx + 18, sy + 6)])):
        for t, z in ((.52, 5.4), (.74, 6.4), (.9, 4.2)):
            cx, cy = wr[0] + ((u[0] + v[0]) / 2 - wr[0]) * t, wr[1] + ((u[1] + v[1]) / 2 - wr[1]) * t
            if 0 <= cx < 160 and 0 <= cy < 200 and a[int(cy), int(cx), 3]:
                q = Pic(160, 200); q.ell(cx, cy, z, z * .8, Bn[0]); q.ell(cx + .8, cy + .6, z - 1.7, z * .8 - 1.5, Bn[3] if near else Bn[2]); q.rect(int(cx), int(cy), 2, 1, Bn[0])
                m = np.array(q.im); on = (m[..., 3] > 0) & (a[..., 3] > 0); a[on] = m[on]
    p.im = Image.fromarray(a); p.d = ImageDraw.Draw(p.im)
    for q in f[1:]:
        p.line([wr, q], Bn[0], 2)
    # arm and first finger
    for (a_, b_, w0) in (((sx, sy), wr, 8), (wr, f[0], 4)):
        n = math.hypot(b_[0] - a_[0], b_[1] - a_[1]); nx, ny = -(b_[1] - a_[1]) / n, (b_[0] - a_[0]) / n; w1 = w0 * .55
        p.poly([(a_[0] + nx * w0, a_[1] + ny * w0), (b_[0] + nx * w1, b_[1] + ny * w1), (b_[0] - nx * w1, b_[1] - ny * w1), (a_[0] - nx * w0, a_[1] - ny * w0)], D[2] if near else D[1])
        p.poly([(a_[0] + nx * w0, a_[1] + ny * w0), (b_[0] + nx * w1, b_[1] + ny * w1), (b_[0] + nx * w1 * .2, b_[1] + ny * w1 * .2), (a_[0] + nx * w0 * .2, a_[1] + ny * w0 * .2)], D[4] if near else D[2])
    p.poly([(wr[0] - 4, wr[1] + 2), (wr[0] - 9, wr[1] - 7), (wr[0] + 2, wr[1] - 3)], '#efe6cf')
    scales(p, D[:5], 9 if near else 8, .5)
    return p.outline()


def dragon(i):
    """a wyvern walking in from the right, wings beating. Four steps"""
    k = [1, .25, -.7, .1][i]; s = [1, 0, -1, 0][i]; b = [0, 1, 3, 1][i]
    p = Pic(160, 200)
    p.paste(wing(k, False), -14, 8 + b)
    q = Pic(150, 150); y = b
    # tail
    q.poly(curve([(86, 92 + y), (106, 104 + y), (122, 122 + y), (146, 131)]) + curve([(146, 133), (124, 131 + y), (104, 122 + y), (84, 116 + y)]), D[2]); q.poly(curve([(86, 94 + y), (107, 106 + y), (123, 124 + y), (145, 132)]) + curve([(145, 132), (122, 127 + y), (104, 113 + y), (86, 103 + y)]), D[4])
    q.poly(curve([(86, 113 + y), (104, 121 + y), (124, 130 + y), (146, 133)]) + curve([(146, 133), (124, 128 + y), (104, 117 + y), (86, 108 + y)]), D[0])
    for j in range(7):
        x, z = 92 + j * 8, 96 + y + j * 4.6; q.poly([(x - 3, z + 3), (x + 1, z - 5), (x + 5, z + 5)], D[1])
    q.poly([(140, 131), (149, 124), (149, 138)], D[1])
    # far leg
    q.poly([(50, 104 + y), (70, 108 + y), (64 - s * 3, 124), (57 - s * 4, 139), (48 - s * 4, 139), (50 - s * 3, 124)], D[1]); q.poly([(39 - s * 4, 139), (46 - s * 4, 135), (58 - s * 4, 135), (60 - s * 4, 142), (39 - s * 4, 142)], '#6b4a34')
    for x in (38, 45):
        q.poly([(x - s * 4, 139), (x + 4 - s * 4, 139), (x - 1 - s * 4, 143)], '#c9b690')
    # trunk and chest
    q.poly(curve([(40, 78 + y), (52, 66 + y), (72, 66 + y), (90, 82 + y), (96, 104 + y), (86, 122 + y), (68, 126 + y), (52, 116 + y), (40, 98 + y), (40, 78 + y)]), D[2]); q.poly(curve([(48, 70 + y), (64, 65 + y), (82, 76 + y), (92, 96 + y), (80, 96 + y), (62, 82 + y), (46, 82 + y), (48, 70 + y)]), D[4])
    q.poly(curve([(40, 80 + y), (46, 88 + y), (56, 108 + y), (66, 124 + y), (54, 118 + y), (42, 102 + y), (38, 90 + y), (40, 80 + y)]), Bn[2]); q.poly(curve([(41, 86 + y), (46, 96 + y), (56, 112 + y), (50, 112 + y), (41, 98 + y), (41, 86 + y)]), Bn[3])
    for j in range(5):
        q.line([(40 + j * 3.4, 90 + y + j * 6), (49 + j * 3.6, 88 + y + j * 6.4)], Bn[1])
    # neck and head, bent down towards the gunner
    q.poly(curve([(62, 68 + y), (46, 56 + y), (32, 58 + y), (22, 70 + y)]) + curve([(28, 82 + y), (36, 74 + y), (46, 76 + y), (54, 90 + y)]), D[2]); q.poly(curve([(62, 68 + y), (46, 57 + y), (32, 59 + y), (23, 70 + y)]) + curve([(27, 73 + y), (36, 65 + y), (47, 65 + y), (58, 76 + y)]), D[4])
    q.poly(curve([(28, 82 + y), (37, 75 + y), (46, 78 + y), (52, 88 + y)]) + curve([(46, 86 + y), (40, 82 + y), (32, 85 + y)]), Bn[2])
    for j, (x, z) in enumerate(((58, 64), (50, 58), (42, 55), (34, 56), (66, 65), (74, 68), (82, 74))):
        q.poly([(x - 3, z + 4 + y), (x + 3, z - 6 + y), (x + 4, z + 4 + y)], D[1])
    # skull: long jaws, a horn on the nose, horns swept back
    q.poly([(30, 62 + y), (44, 50 + y), (41, 61 + y), (33, 68 + y)], '#efe6cf'); q.poly([(33, 64 + y), (43, 53 + y), (40, 61 + y), (34, 67 + y)], '#c9b690')
    q.poly([(12, 74 + y), (20, 66 + y), (30, 64 + y), (36, 70 + y), (33, 80 + y), (24, 84 + y), (10, 86 + y), (3, 84 + y), (4, 79 + y)], D[3]); q.poly([(13, 74 + y), (20, 67 + y), (29, 65 + y), (28, 71 + y), (18, 76 + y), (6, 80 + y)], D[5])
    q.poly([(8, 87 + y), (22, 85 + y), (31, 81 + y), (30, 87 + y), (22, 93 + y), (10, 93 + y)], Bn[2]); q.poly([(10, 91 + y), (22, 91 + y), (28, 86 + y), (22, 93 + y), (10, 93 + y)], Bn[1])
    q.poly([(4, 84 + y), (30, 81 + y), (22, 87 + y), (9, 88 + y)], '#5a1420')
    for x in (6, 11, 16, 21):
        q.poly([(x, 84 + y), (x + 3, 84 + y), (x + 1.5, 88 + y)], '#fff8e2')
    for x in (12, 18):
        q.poly([(x, 89 + y), (x + 3, 89 + y), (x + 1.5, 85.6 + y)], '#fff8e2')
    q.poly([(5, 80 + y), (3, 71 + y), (11, 76 + y)], '#efe6cf'); q.rect(21, 71 + y, 5, 3, '#ffd23a'); q.rect(22, 71 + y, 2, 3, '#b3201c'); q.line([(18, 69 + y), (27, 70 + y)], D[0], 2); q.rect(7, 79 + y, 2, 1, D[0])
    # near leg
    q.poly(curve([(68, 100 + y), (86, 98 + y), (92, 112 + y), (83, 124), (77 + s * 4, 138)]) + [(67 + s * 4, 138)] + curve([(69 + s * 3, 126), (62, 114 + y), (68, 100 + y)]), D[3]); q.poly(curve([(68, 102 + y), (80, 101 + y), (84, 110 + y), (72, 118 + y), (64, 112 + y), (68, 102 + y)]), D[5]); q.poly([(82, 108 + y), (90, 110 + y), (83, 124), (77 + s * 4, 138), (73 + s * 4, 138), (77, 122)], D[1])
    q.poly([(57 + s * 4, 141), (65 + s * 4, 136), (79 + s * 4, 136), (81 + s * 4, 145), (57 + s * 4, 145)], '#8a5f3e')
    for x in (56, 63, 70):
        q.poly([(x + s * 4, 141), (x + 5 + s * 4, 141), (x - 1 + s * 4, 146)], '#efe6cf')
    # small claw of the arm
    q.poly([(50, 96 + y), (58, 98 + y), (52, 108 + y), (42, 110 + y), (44, 104 + y)], D[1]); q.poly([(44, 104 + y), (38, 112 + y), (46, 110 + y)], '#efe6cf')
    scales(q, D, 5, .55); q.outline(); p.paste(q, 0, 46)
    p.paste(wing(k, True), 2, 0 + b)
    # the shoulder covers the root of the near wing
    h = Pic(160, 200); h.ell(66, 128 + b, 13, 10.5, D[3]); h.ell(64, 125 + b, 9, 6, D[5]); h.ell(70, 134 + b, 7, 4, D[2]); scales(h, D, 6, .6)
    m = Pic(160, 200); m.ell(66, 128 + b, 13.8, 11.3, INK, lambda u, v: v > .1 and u > -.2); p.paste(m, 0, 0); p.paste(h, 0, 0)
    return p


# ------------------------------------------------------------------ small things
def skull():
    p = Pic(14, 13); p.rect(2, 1, 10, 7, '#fbf3c4').rect(3, 8, 8, 3, '#fbf3c4').rect(2, 1, 2, 5, '#fffbe6').rect(3, 4, 3, 3, '#8c7a3c').rect(8, 4, 3, 3, '#8c7a3c').rect(6, 7, 2, 1, '#8c7a3c').rect(5, 9, 1, 2, '#8c7a3c').rect(8, 9, 1, 2, '#8c7a3c'); return p


# ------------------------------------------------------------------ the sheet
def crop(ps):
    """the same crop for all frames of a figure"""
    b = [q.im.getbbox() for q in ps]; x0, y0, x1, y1 = min(q[0] for q in b), min(q[1] for q in b), max(q[2] for q in b), max(q[3] for q in b)
    return [q.im.crop((x0, y0, x1, y1)) for q in ps], (x0, y0)


# name: (frames, the point of the picture that stands on the figure's place)
FIG = {
    'zombie': ([zombie(i) for i in range(6)], (11.5, 30.5)), 'bucket': ([zombie(i, 'bucket') for i in range(6)], (11.5, 30.5)), 'runner': ([zombie(i, 'runner') for i in range(6)], (11, 30.5)),
    'brute': ([brute(i) for i in range(6)], (24, 47.5)), 'cowboy': ([cowboy(f, b) for f in (0, 1) for b in (0, 1)], (22.5, 43)),
    'reaper': ([reaper(i) for i in range(4)], (32, 70)), 'scythe': ([scythe()], (22, 48)), 'dragon': ([dragon(i) for i in range(4)], (68, 191)), 'skull': ([skull()], (7, 6.5))}


def sheet():
    items = []; meta = {}
    for n, (ps, (ax, ay)) in FIG.items():
        ims, (ox, oy) = crop(ps); meta[n] = {'a': [ax - ox, ay - oy], 'w': ims[0].width, 'h': ims[0].height, 'f': []}
        items += [(n, i, m) for i, m in enumerate(ims)]
    W = 620; x = y = h = 0; at = {}
    for n, i, m in sorted(items, key=lambda q: -q[2].height):
        if x + m.width + 1 > W:
            x, y, h = 0, y + h + 1, 0
        at[n, i] = (x, y); x += m.width + 1; h = max(h, m.height)
    out = Image.new('RGBA', (W, y + h), (0, 0, 0, 0))
    for n, i, m in items:
        out.paste(m, at[n, i]); meta[n]['f'].append(at[n, i])
    return out, meta


if __name__ == '__main__':
    im, meta = sheet(); im.save(sys.argv[1], lossless=True, method=6); json.dump(meta, open(sys.argv[2], 'w'), separators=(',', ':'))
    if len(sys.argv) > 3:
        k = 5; names = [('cowboy', 0), ('cowboy', 2), ('zombie', 0), ('zombie', 2), ('zombie', 4), ('bucket', 0), ('runner', 1), ('brute', 0), ('brute', 2), ('reaper', 0), ('scythe', 0), ('dragon', 0), ('dragon', 2)]
        rows = [names[:9], names[9:]]; W = 1500; o = Image.new('RGB', (W, 260 + 620), '#a08a3e'); y = 6
        for row in rows:
            x = 6; h = 0
            for n, i in row:
                m = meta[n]; f = m['f'][i]; q = im.crop((f[0], f[1], f[0] + m['w'], f[1] + m['h'])); z = k if n not in ('dragon',) else 3; q = q.resize((q.width * z, q.height * z), 0)
                o.paste(q, (x, y), q); x += q.width + 10; h = max(h, q.height)
            y += h + 14
        o.save(sys.argv[3])
