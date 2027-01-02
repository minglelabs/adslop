"""Puts the soldiers' pictures together:  python sheets.py <folder of soldier.py and rider.py> <out folder>,  or  python sheets.py mob <folder of mob.py> <out folder>  for the rubber men of the forked road, or  foe <folder of foe.py> <out folder>  for the red horde of the bridge, or  spear <folder of spear.py> <out folder>  for the spearmen of the watchtower road
hedge <sheet of hedge.py> <out folder> only softens the leaves of the garden map, wheat <sheet of plaza.py> <out folder> only packs the wheat of the plaza.
men_<tilt>.webp = 20 columns; rows 0-7 red, 8-15 blue (one per direction), row 16 the riders. mob_<tilt>.webp = the same without riders. foe_<tilt>.webp = the red ones only. spear_<tilt>.webp and coat_<tilt>.webp are like mob_<tilt>.webp."""
import sys, os
import numpy as np
from PIL import Image
a = sys.argv[1:]; mob = a[0] == 'mob'; foe = a[0] == 'foe'; spear = a[0] == 'spear'; coat = a[0] == 'coat'; src, out = a[-2:]
def deep(i, by):
    """the ad's red and blue are purer than what the desert light leaves of them: pull every pixel by its own share of colour, so that the eyes stay white"""
    v = np.asarray(i).astype(float); c = v[..., :3]; k = (c.max(-1)-c.min(-1))/np.maximum(c.max(-1), 1); v[..., :3] = np.clip(c+k[..., None]*np.array(by), 0, 255); return Image.fromarray(np.round(v).astype('uint8'), 'RGBA')
def glint(i):
    """in the ad the red army is dark red with a pale spot on every helmet: the helmets, which are the brightest red, turn pink, all else a little darker"""
    v = np.asarray(i).astype(float); r = v[..., 0]/255; k = np.clip((r-.84)/.14, 0, 1); k = k*k*(3-2*k)*(v[..., 1] < .55*v[..., 0]); v[..., :3] = np.clip(v[..., :3]*(.89+.04*k)[..., None]+k[..., None]*np.array((8, 29, 27)), 0, 255); return Image.fromarray(np.round(v).astype('uint8'), 'RGBA')
def ink(i):
    """the blue spearmen of the ad: navy in the shade, sky blue on the helmets, black boots"""
    v = np.asarray(i).astype(float); c = v[..., :3]; r, b = c[..., 0], c[..., 2]; k = np.clip((r-b)/60+.2, 0, 1)[..., None]; l = np.clip((b/255-.35)/.62, 0, 1)[..., None]; l = l*l*(3-2*l)
    q = c*(.52+.50*l)+l**3*np.array((16, 10, 8)); v[..., :3] = np.clip(q*(1-k)+c*.42*k, 0, 255); return Image.fromarray(np.round(v).astype('uint8'), 'RGBA')
def soft(i, k, gain):
    """leaves: less difference from one to the next (k of it stays), the shape of the whole as it is"""
    from scipy.ndimage import gaussian_filter as blur
    v = np.asarray(i).astype(float); al = v[..., 3:]/255; m = blur(v[..., :3]*al, (7, 7, 0))/np.maximum(blur(al, (7, 7, 0)), .02); v[..., :3] = np.clip((m+(v[..., :3]-m)*k)*np.array(gain), 0, 255); return Image.fromarray(np.round(v).astype('uint8'), 'RGBA')
if a[0] == 'hedge': f = out+'/tufts.webp'; W = soft(Image.open(src).convert('RGBA'), .62, (1.05, 1.07, 1.15)); W.save(f, quality=86, method=6); print(f, W.size, os.path.getsize(f)); sys.exit()
if a[0] == 'wheat': f = out+'/wheat.webp'; W = Image.open(src).convert('RGBA'); W.save(f, quality=90, method=6); print(f, W.size, os.path.getsize(f)); sys.exit()
for t in (6, 15) if foe else (11, 20) if spear else (32, 44) if coat else (12, 22, 34, 48) if mob else (40, 52, 64):
    p = [Image.open('%s/%s_%d.png' % (src, n, t)).convert('RGBA') for n in (('foe',) if foe else ('spear_red', 'spear_blue') if spear else ('coat_red', 'coat_blue') if coat else ('mob_red', 'mob_blue') if mob else ('red', 'blue', 'rider'))]
    if mob: p = [deep(i, by) for i, by in zip(p, ((-4, -53, -41), (-44, 3, -7)))]
    if spear: p = [glint(p[0]), ink(p[1])]
    W = Image.new('RGBA', (p[0].width, sum(i.height for i in p))); y = 0
    for i in p: W.paste(i, (0, y)); y += i.height
    f = '%s/%s_%d.webp' % (out, 'foe' if foe else 'spear' if spear else 'coat' if coat else 'mob' if mob else 'men', t); W.save(f, quality=88, method=6); print(f, W.size, os.path.getsize(f))
