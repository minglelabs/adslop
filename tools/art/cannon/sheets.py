"""Puts the soldiers' pictures together:  python sheets.py <folder of soldier.py and rider.py> <out folder>,  or  python sheets.py mob <folder of mob.py> <out folder>  for the rubber men of the forked road, or  foe <folder of foe.py> <out folder>  for the red horde of the bridge
men_<tilt>.webp = 20 columns; rows 0-7 red, 8-15 blue (one per direction), row 16 the riders. mob_<tilt>.webp = the same without riders. foe_<tilt>.webp = the red ones only."""
import sys, os
import numpy as np
from PIL import Image
a = sys.argv[1:]; mob = a[0] == 'mob'; foe = a[0] == 'foe'; src, out = a[-2:]
def deep(i, by):
    """the ad's red and blue are purer than what the desert light leaves of them: pull every pixel by its own share of colour, so that the eyes stay white"""
    v = np.asarray(i).astype(float); c = v[..., :3]; k = (c.max(-1)-c.min(-1))/np.maximum(c.max(-1), 1); v[..., :3] = np.clip(c+k[..., None]*np.array(by), 0, 255); return Image.fromarray(np.round(v).astype('uint8'), 'RGBA')
for t in (6, 15) if foe else (12, 22, 34, 48) if mob else (40, 52, 64):
    p = [Image.open('%s/%s_%d.png' % (src, n, t)).convert('RGBA') for n in (('foe',) if foe else ('mob_red', 'mob_blue') if mob else ('red', 'blue', 'rider'))]
    if mob: p = [deep(i, by) for i, by in zip(p, ((-4, -53, -41), (-44, 3, -7)))]
    W = Image.new('RGBA', (p[0].width, sum(i.height for i in p))); y = 0
    for i in p: W.paste(i, (0, y)); y += i.height
    f = '%s/%s_%d.webp' % (out, 'foe' if foe else 'mob' if mob else 'men', t); W.save(f, quality=88, method=6); print(f, W.size, os.path.getsize(f))
