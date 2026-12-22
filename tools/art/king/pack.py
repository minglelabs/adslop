"""Puts the rendered pictures of the king game into site/assets/king and their places into site/king.html (between /*ART*/ and /*END*/).
python3 tools/art/king/pack.py <folder with the renders>"""
import sys, os, json, glob, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from atlas import *
from concurrent.futures import ThreadPoolExecutor
SRC = sys.argv[1]; ROOT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..'); OUT = os.path.join(ROOT, 'site/assets/king'); im = lambda p: Image.open(os.path.join(SRC, p)); jobs = []; art = {}
def grade(a, mul, sat=1.): r = np.asarray(a.convert('RGBA')).astype(np.float32); g = r[..., :3].mean(-1, keepdims=True); r[..., :3] = np.clip((g+(r[..., :3]-g)*sat)*np.array(mul), 0, 255); return Image.fromarray(r.astype(np.uint8), 'RGBA')
def tone(a, gain, gamma): r = np.asarray(a.convert('RGBA')).astype(np.float32); r[..., :3] = np.clip((r[..., :3]/255)**np.array(gamma)*np.array(gain), 0, 1)*255; return Image.fromarray(r.astype(np.uint8), 'RGBA')
def noise(n, f, seed):
    r = np.random.default_rng(seed); o = np.zeros((n, n))
    for k in range(4): g = r.random((f*2**k+3, f*2**k+3)).astype(np.float32); o += np.asarray(Image.fromarray(g, 'F').resize((n, n), Image.BICUBIC))/2**k
    return (o-o.min())/(o.max()-o.min())
# the castle: a wide cut for lying screens and a tall one for phones; the mask says what stands in front of the stones and the serpent
X0, Y0, P = -510, -340, 2.2; a, f = im('lay/all.png').convert('RGB'), im('lay/front.png'); m = f.getchannel('A'); art['cut'] = {}
for n, (x0, y0, x1, y1) in dict(wide=(-510, -165, 1160, 780), tall=(-20, -340, 670, 1060)).items():
    c = tuple(round(v) for v in ((x0-X0)*P, (y0-Y0)*P, (x1-X0)*P, (y1-Y0)*P)); c = (c[0], c[1], c[0]+(c[2]-c[0])//8*8, c[1]+(c[3]-c[1])//8*8); art['cut'][n] = [round(c[0]/P+X0, 2), round(c[1]/P+Y0, 2), round(c[2]/P+X0, 2), round(c[3]/P+Y0, 2)]
    jobs += [(a.crop(c), 'castle_'+n, .64, 86), (m.crop(c), 'front_'+n, .64, 88)]
# light on the stones' plane, brightest = 1
s = np.asarray(im('lay/shade.png').convert('RGB')).astype(np.float32); s = s/np.percentile(s.max(-1), 99.5); s = np.clip(s/np.maximum(s.max((0, 1)), 1e-3)*1.0, 0, 1)
# inside the walls there is no light; a stone's picture reaches a little over the edge, so there it gets the light of the nearest place in the open
from scipy import ndimage
v = s.max(-1); open_ = ndimage.binary_erosion(v > .30*np.median(v[v > .1]), iterations=1); k = ndimage.distance_transform_edt(~open_, return_distances=False, return_indices=True); s = s[k[0], k[1]]; m = np.median(s[open_], 0); s = np.where(s < m, m-(m-s)*.55, s)
os.makedirs(OUT, exist_ok=True); webp(Image.fromarray((s*255).astype(np.uint8)), OUT+'/light.webp', 90); art['light'] = [-510, -340, 1160, 1060]
# the king
A = Atlas(4096); moves = {}; BOX = dict(push=(-8, 140, 138), strain=(-8, 152, 132), back=(-14, 78, 146), cheer=(-52, 52, 170), turn=(-22, 124, 150))
for mv, (x0, x1, h) in BOX.items():
    L = sorted(glob.glob(SRC+'/king/%s_*.png' % mv)); moves[mv] = len(L)
    for i, p in enumerate(L): g = Image.open(p); A.add('%s%d' % (mv, i), g, g.width/(x1-x0), -x0*g.width/(x1-x0), g.height-3*g.height/(h+6))
sheet = A.pack(); jobs.append((sheet, 'king', .6, 84)); art['king'] = A.out; art['moves'] = moves; print('king', sheet.size)
# the serpent: heads by direction, one pitch of the body by direction
A = Atlas(3072, 8); HEAD, BODY = ((1.24, 1.22, 5.), (1.2, 1.41, 2.)), ((1.36, 1.36, 6.6), (1.39, 1.39, 2.))   # measured on the ad
for i in range(25): g = im('head/%02d.png' % i); A.add('h%d' % i, tone(g, *HEAD), g.width/200, g.width/2, g.height/2)
for i in range(24): g = im('body/%02d.png' % i); A.add('b%d' % i, tone(g, *BODY), g.width/111, g.width/2, g.height/2, False)
sheet = A.pack(); jobs.append((sheet, 'serpent', .6, 84)); art['serpent'] = A.out; print('serpent', sheet.size)
# the board, the planks, dust, chips
A = Atlas(2048)
for q in range(4): A.add('t%d' % q, grade(im('block%d.png' % q), (.955, .955, .965)), 2.2, 12*2.2, 12*2.2, False)
p = im('pieces.png')
for i, (mul, sat) in enumerate((((.96, .62, .88), 1.08), ((.55, 1.13, .62), 1.12), ((1., 1., .82), 1.08))): A.add('p%d' % (i+1), grade(p.crop((i*132, 0, i*132+132, 132)), mul, sat), 3.3*1.03, 66, 66)
g = im('lay/wood.png'); A.add('wood', g.crop((6, 6, g.width-6, g.height-6)), 2.4, 0, 0, False)
y, x = np.mgrid[0:160, 0:160]/79.5-1; d = np.hypot(x, y)
for i in range(4):
    v = np.clip((1-d)*1.9-noise(160, 3, i)*.9, 0, 1)**.8; sh = np.clip(.80+.24*noise(160, 4, 9+i)-.16*(y+.2), 0, 1); q = np.zeros((160, 160, 4)); q[..., :3] = sh[..., None]*np.array((255, 250, 242)); q[..., 3] = v*235; A.add('puff%d' % i, Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), 'RGBA'), 80, 80, 80, False)
q = np.zeros((128, 128, 4), np.uint8); y, x = np.mgrid[0:128, 0:128]/63.5-1; q[..., :3] = 255; q[..., 3] = np.clip(1-np.hypot(x, y), 0, 1)**2*255; A.add('glow', Image.fromarray(q, 'RGBA'), 64, 64, 64, False); q[..., 3] = 255; A.add('dot', Image.fromarray(q[:16, :16], 'RGBA'), 8, 8, 8, False)
from PIL import ImageDraw
r = np.random.default_rng(4)
for i, (lo, hi, rim) in enumerate((((190, 4, 14), (255, 96, 96), (255, 190, 190)), ((2, 130, 14), (60, 220, 60), (180, 250, 170)), ((214, 124, 6), (255, 208, 60), (255, 240, 170)), ((168, 160, 166), (236, 231, 234), (255, 255, 255)))):
    for j in range(4):
        n = r.integers(4, 6); t = np.sort(r.random(n)*.55+np.arange(n))*2*np.pi/n; R = r.uniform(.55, .95, n)*118; v = [(128+R[k]*np.cos(t[k]), 128+R[k]*np.sin(t[k])) for k in range(n)]; c0 = (128+r.uniform(-24, 24), 128+r.uniform(-24, 24)); g = Image.new('RGBA', (256, 256)); D = ImageDraw.Draw(g)
        for k in range(n):
            a_, b_ = v[k], v[(k+1) % n]; e = np.array((b_[1]-a_[1], a_[0]-b_[0])); e = e/np.linalg.norm(e); w = float(np.clip(.5-.55*(e[1]*.85+e[0]*.4), 0, 1)); D.polygon([a_, b_, c0], fill=tuple(int(lo[z]+(hi[z]-lo[z])*w) for z in range(3))+(255,))
        D.line([v[0], c0, v[1]], fill=rim+(150,), width=5); A.add('c%d%d' % (i, j), g.resize((64, 64), Image.LANCZOS), 32, 32, 32)
sheet = A.pack(); jobs.append((sheet, 'bits', .64, 86)); art['bits'] = A.out; print('bits', sheet.size)
jobs.append((im('pebbles.png'), 'pebbles', .6, 88))
with ThreadPoolExecutor(6) as ex:
    for (j, n, k, q), r in zip(jobs, ex.map(lambda j: both(j[0], OUT+'/'+j[1], j[2], j[3]), jobs)): print(n, j.size, [round(v/1024) for v in r], 'KB')
art['v'] = time.strftime('%m%d%H%M%S'); p = os.path.join(ROOT, 'site/king.html'); h = open(p).read(); i, j = h.index('/*ART*/')+7, h.index('/*END*/'); old = json.loads(h[i:j] or '{}')
if 'film' in old: art['film'] = old['film']          # written by film.py
open(p, 'w').write(h[:i]+json.dumps(art, separators=(',', ':'))+h[j:]); print('art', len(json.dumps(art, separators=(',', ':'))))
