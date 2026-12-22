"""Packs sprites into one picture and writes it in two sizes. Used by the pack.py of each game."""
import numpy as np, subprocess, os, tempfile
from PIL import Image
def trim(im, pad=2):
    a = np.asarray(im.getchannel('A')); ys, xs = np.where(a > 3)
    if not len(xs): return im.crop((0, 0, 1, 1)), 0, 0
    x0, y0, x1, y1 = max(0, xs.min()-pad), max(0, ys.min()-pad), min(im.width, xs.max()+1+pad), min(im.height, ys.max()+1+pad); return im.crop((x0, y0, x1, y1)), int(x0), int(y0)
class Atlas:
    """add(name, picture, pixels per unit, anchor in pixels); sprites come back as [u0, v0, u1, v1, x0, y0, x1, y1]: place in the picture (0..1) and around the anchor (units)"""
    def __init__(s, width=4096, gap=6): s.w = width; s.gap = gap; s.items = []; s.out = {}
    def add(s, name, im, ppu, ax=0., ay=0., cut=True):
        im = im.convert('RGBA'); x = y = 0
        if cut: im, x, y = trim(im)
        s.items.append((name, im, ppu, ax-x, ay-y))
    def pack(s):
        x = y = s.gap; row = 0; at = []
        for it in sorted(s.items, key=lambda q: (-q[1].height, -q[1].width)):
            im = it[1]
            if x+im.width+s.gap > s.w: x = s.gap; y += row+s.gap; row = 0
            at.append((it, x, y)); x += im.width+s.gap; row = max(row, im.height)
        s.h = (y+row+s.gap+15)//16*16; sheet = Image.new('RGBA', (s.w, s.h))
        for (name, im, ppu, ax, ay), x, y in at:
            sheet.paste(im, (x, y)); s.out[name] = [round(v, 5) for v in (x/s.w, y/s.h, (x+im.width)/s.w, (y+im.height)/s.h)]+[round(v, 2) for v in (-ax/ppu, -ay/ppu, (im.width-ax)/ppu, (im.height-ay)/ppu)]
        return sheet
def small(im, k):
    """a smaller copy; colours are weighted by their cover so edges stay clean"""
    size = (round(im.width*k/4)*4, round(im.height*k/4)*4)
    if im.mode != 'RGBA': return im.resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)/255; p = a.copy(); p[..., :3] *= a[..., 3:]; ch = [np.asarray(Image.fromarray(p[..., i], 'F').resize(size, Image.LANCZOS)) for i in range(4)]
    al = np.clip(ch[3], 0, 1); o = np.stack([np.clip(c/np.maximum(al, 1e-4), 0, 1) for c in ch[:3]]+[al], -1); return Image.fromarray((o*255+.5).astype(np.uint8), 'RGBA')
def webp(im, path, q=84, alpha=92):
    os.makedirs(os.path.dirname(path), exist_ok=True); t = tempfile.mktemp(suffix='.png'); im.save(t, compress_level=1)
    subprocess.run(['cwebp', '-quiet', '-q', str(q), '-alpha_q', str(alpha), '-m', '6', '-sharp_yuv', '-metadata', 'none', t, '-o', path], check=True); os.remove(t); return os.path.getsize(path)
def both(im, path, k=.62, q=84):
    """path.webp for big screens, path_s.webp for phones"""
    return webp(im, path+'.webp', q), webp(small(im, k), path+'_s.webp', q)
