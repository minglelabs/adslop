"""Packs the pictures of film.py and paper.py for the game:  python3 tools/art/bridge/pack.py <folder with the pictures> <out folder>
Writes men, zeds, wolf0.., butcher0.. .webp and art.json: for every picture [sheet, u0, v0, u1, v1, x0, y0, x1, y1], the last four in the figure's own units around its feet (y down)."""
import sys, os, json, glob, re
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from atlas import Atlas, webp, small
src, out = sys.argv[1:3]; B = {}; [B.update(json.load(open(f))) for f in glob.glob(src+'/*.json')]; HAND = B.pop('hand', None)
def clean(im, name):
    """the bright cut of a halved zombie becomes pure green without a rim of its own colour, and no picture keeps loose crumbs"""
    from scipy.ndimage import label
    a = np.asarray(im).copy(); l, n = label(a[..., 3] > 40)
    if n > 1:
        size = np.bincount(l.ravel()); size[0] = 0; big = size.max(); a[np.isin(l, np.where(size < big*.012)[0]) & (l > 0), 3] = 0
    if name[:3] in ('gat', 'rif', 'leg', 'arm', 'gho'):          # the suit as light a blue as in the ad
        f = a[..., :3].astype(np.float32); k = np.clip((f[..., 2]-f[..., 0]-18)/40, 0, 1)[..., None]; a[..., :3] = np.clip(f*(1+k*np.array([.20, .34, .10])), 0, 255)
    return Image.fromarray(a, 'RGBA')
SHEETS = {
 'men': (2048, 84, [('gat_', 1), ('rif_', 1), ('leg_', 1), ('arm_', 1), ('gho_', 1), ('gun_', 1)]),
 'zeds': (2048, 84, [('z_', 1), ('low_', 1), ('top_', 1), ('s_', 1)]),
 'wolf0': (2048, 88, [('w_idle', 1), ('w_howl', 1), ('w_open', 1)]), 'wolf1': (2048, 86, [('w_leap', 1), ('w_rake', 1), ('w_won', 1)]),
 'butcher0': (2048, 86, [('b_walk14', 2), ('b_walk19', 1), ('b_reel', 1), ('b_fall', 1)]), 'butcher1': (2048, 86, [('b_walk29', 1)]), 'butcher2': (2048, 86, [('b_walk25', 1), ('b_slam', 1)])}
def num(n): return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', n)]
J = {'sheets': list(SHEETS), 'hand': HAND, 'at': {}}; os.makedirs(out, exist_ok=True); px = 0
for i, (sheet, (w, q, kinds)) in enumerate(SHEETS.items()):
    A = Atlas(w, 4)
    for pre, step in kinds:
        for n in sorted((k for k in B if k.startswith(pre)), key=num):
            m = re.search(r'(\d+)$', n); k = int(m.group(1))
            if k % step: continue
            im = clean(Image.open('%s/%s.png' % (src, n)).convert('RGBA'), n); p, ax, ay = B[n]; A.add(n[:m.start()]+str(k//step), im, p, ax, ay)
    im = A.pack(); px += im.width*im.height
    for k, v in A.out.items(): J['at'][k] = [i]+v
    print(sheet, im.size, webp(im, '%s/%s.webp' % (out, sheet), q, 90)//1024, 'KB')
json.dump(J, open(out+'/art.json', 'w'), separators=(',', ':')); print('%.0f MB on the graphics card' % (px*4/1e6))
