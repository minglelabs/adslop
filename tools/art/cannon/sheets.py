"""Puts the soldiers' pictures together:  python sheets.py <folder of soldier.py and rider.py> <out folder>
men_<tilt>.webp = 20 columns; rows 0-7 red, 8-15 blue (one per direction), row 16 the riders."""
import sys, os
from PIL import Image
src, out = sys.argv[1:3]
for t in (40, 52, 64):
    p = [Image.open('%s/%s_%d.png' % (src, n, t)).convert('RGBA') for n in ('red', 'blue', 'rider')]; W = Image.new('RGBA', (p[0].width, sum(i.height for i in p))); y = 0
    for i in p: W.paste(i, (0, y)); y += i.height
    f = '%s/men_%d.webp' % (out, t); W.save(f, quality=88, method=6); print(f, W.size, os.path.getsize(f))
