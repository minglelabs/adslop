"""The heavy white figures of the gates and the gold stands, one picture:  python digits.py <out.webp>
DejaVu Sans Bold (free to use, it comes with matplotlib) made wider and much fatter, with a black rim and a soft drop below. Prints how wide each figure is, for DGW in site/shooter.html."""
import sys, os, numpy as np, cv2, matplotlib
from PIL import Image, ImageDraw, ImageFont
CH = '0123456789x/-+'; H = 128; K = 4; h = H*K; W = int(h*1.12)
f = ImageFont.truetype(os.path.join(matplotlib.get_data_path(), 'fonts/ttf/DejaVuSans-Bold.ttf'), int(h*.80)); out = []; adv = []
ell = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*int(r)+1, 2*int(r)+1)); soft = lambda m, s: (cv2.GaussianBlur(m, (0, 0), s) > .5).astype(np.float32)
for c in CH:
    im = Image.new('L', (W*2, h), 0); d = ImageDraw.Draw(im); g = {'x': '\u00d7'}.get(c, c)
    if c == '1': d.polygon([(W-h*.20, h*.24), (W-h*.02, h*.17), (W+h*.12, h*.17), (W+h*.12, h*.79), (W-h*.055, h*.79), (W-h*.055, h*.36), (W-h*.20, h*.385)], fill=255)
    else: b = d.textbbox((0, 0), g, font=f, anchor='ls'); d.text((W-(b[0]+b[2])/2, h*.785), g, font=f, fill=255, anchor='ls')
    m = np.asarray(im, np.float32)/255; sx = {'x': 1.05, '/': 1., '1': 1.}.get(c, 1.14); M = np.float32([[sx, 0, W-sx*W], [0, 1, 0]]); m = cv2.warpAffine(m, M, (W*2, h)); fat = {'x': .020, '/': .012, '-': .02, '+': .012, '1': .012}.get(c, .034)
    m = cv2.dilate((m > .5).astype(np.float32), ell(h*fat)); m = soft(m, h*.012); rim = soft(cv2.dilate(m, ell(h*.062)), h*.01); drop = np.roll(rim, int(h*.022), 0); xs = np.where(rim.max(0) > 0)[0]; adv.append((xs[-1]-xs[0]-h*.075)/h); cx = (xs[0]+xs[-1])//2
    y = np.linspace(0, 1, h)[:, None]; white = np.clip(1.02-.13*np.clip((y-.45)/.4, 0, 1), 0, 1); lit = cv2.GaussianBlur(m, (0, 0), h*.02); white = np.minimum(1, white*(.90+.12*np.clip(lit*2-1, 0, 1)))
    a = np.maximum(rim, drop); rgb = np.stack([m*white*v+(1-m)*k for v, k in ((1, .03), (.985, .03), (1, .06))], -1); p = np.dstack([rgb, a]); p = p[:, cx-W//2:cx-W//2+W]; q = p.copy(); q[..., :3] *= q[..., 3:]; q = cv2.resize(q, (W//K, H), interpolation=cv2.INTER_AREA); q[..., :3] /= np.maximum(q[..., 3:], 1e-4); out.append(q)
im = (np.clip(np.hstack(out), 0, 1)*255+.5).astype(np.uint8); Image.fromarray(im, 'RGBA').save(sys.argv[1], quality=92, method=6); print(im.shape, os.path.getsize(sys.argv[1])); print('DGW=['+','.join('%.3f' % a for a in adv)+']')
