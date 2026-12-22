"""The last touch on a ground picture, and its file for the game:  python grade.py <render.png> <out.webp> [gain r g b] [vignette]
gain = what each channel is multiplied by so that the sand, snow or stone has the ad's colour (measured on its frames); vignette = how much darker the lower corners get."""
import sys, os, numpy as np
from PIL import Image
src, out, *a = sys.argv[1:]; a = [float(v) for v in a]; im = np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255; h, w = im.shape[:2]
if len(a) > 2: im = im*np.float32(a[:3])
if len(a) > 3: y, x = np.mgrid[0:h, 0:w].astype(np.float32); y = y/h; x = abs(x/w*2-1); im *= (1-a[3]*np.clip((y-.45)/.55, 0, 1)*(.55+.45*x**2))[..., None]
im = np.clip(im, 0, 1); im += (np.random.default_rng(1).random(im.shape, np.float32)-.5)/255; Image.fromarray((np.clip(im, 0, 1)*255+.5).astype(np.uint8)).save(out, quality=88, method=6); print(out, w, h, os.path.getsize(out))
