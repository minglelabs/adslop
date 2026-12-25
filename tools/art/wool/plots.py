"""Outlines of the roads of the dragon game's three newer boards, for land.py. Ordinary Python with scikit-image (not Blender):  python plots.py <roads.json from roads.mjs> <out.npz>
Writes closed outlines (x, z in game units): <board>_road_<n>; the grass of the hill is everything north of BOTTOM that the road leaves over, with its strips squared off as in the ad."""
import sys, json, numpy as np
from scipy import ndimage as nd
from skimage import measure, draw
Q = 2          # pictures points per unit
HALF = dict(hill=24.3, sea=25.6, sand=18.25); BOTTOM = 118.
def lines(mask, x0, z0, tol=.12):
    f = nd.gaussian_filter(nd.distance_transform_edt(mask)-nd.distance_transform_edt(~mask), 1.1); o = []
    for c in measure.find_contours(np.pad(f, 1, constant_values=-1.), 0):
        if len(c) < 40: continue
        c = measure.approximate_polygon(c, tol*Q); o.append(np.stack([(c[:-1, 1]-.5)/Q+x0, (c[:-1, 0]-.5)/Q+z0], 1))
    return o
def near(road, x0, x1, z0, z1, half):
    """the ground closer than half to the road's middle line"""
    m = np.ones((int((z1-z0)*Q), int((x1-x0)*Q)), bool); p = np.asarray(road)
    for a, b in zip(p[:-1], p[1:]):
        i, j = draw.line(*[int(round(v)) for v in ((a[1]-z0)*Q, (a[0]-x0)*Q, (b[1]-z0)*Q, (b[0]-x0)*Q)]); k = (i >= 0) & (i < m.shape[0]) & (j >= 0) & (j < m.shape[1]); m[i[k], j[k]] = False
    return nd.distance_transform_edt(m) <= half*Q
if __name__ == '__main__':
    B = json.load(open(sys.argv[1])); out = {}
    # the hill: rows with round outer bends, and strips of grass between them whose free ends are square
    x0, x1, z0, z1 = -230, 230, -2300, 160; road = near(B['hill']['road'], x0, x1, z0, z1, HALF['hill']); zz, xx = np.mgrid[0:road.shape[0], 0:road.shape[1]]; zz = zz/Q+z0; xx = xx/Q+x0; R, S, Z0, XL, XR = 43.6, 87.2, -27, -92.8, 94.8
    def strip(zc, half, end, left, c=7.):   # a strip of grass with one free end, squared off with small round corners
        q = (end-xx if left else xx-end)+c; return (np.hypot(np.maximum(q, 0), np.maximum(np.abs(zz-zc)-half+c, 0)) <= c) & ((xx < 0) if left else (xx > 0))
    for i in range(14): road &= ~strip(Z0-S*(i+.5), S/2-HALF['hill'], XR+R-HALF['hill']+1 if i % 2 else XL-R+HALF['hill']-1, i % 2 == 0)
    road &= ~strip((58.7-27)/2, (58.7+27)/2-HALF['hill'], 145.7-HALF['hill']-1, False)
    road |= zz > BOTTOM
    for n, l in enumerate(lines(~road, x0, z0)): out['hill_grass_%d' % n] = l
    for k, box in (('sea', (-330, 330, -520, 640)), ('sand', (-1300, 330, -520, 260))):
        r = B[k]['road']; r = r[:int((60-B[k]['hide'])/2)] if k == 'sand' else r   # the desert's lane comes out of a den just left of the ad's frame
        m = near(r, *box, HALF[k])
        if k == 'sea':   # a round place at the end, where the cat sits
            zz, xx = np.mgrid[0:m.shape[0], 0:m.shape[1]]; e = B[k]['road'][0]; m |= np.hypot(xx/Q+box[0]-e[0]-3, zz/Q+box[2]-e[1]-1) < 30*Q/Q
            m = nd.binary_closing(np.pad(m, 40), iterations=1)[40:-40, 40:-40]
        for n, l in enumerate(lines(m, box[0], box[2])): out['%s_road_%d' % (k, n)] = l
        deep = nd.distance_transform_edt(np.pad(m, 60, mode='edge'))[60:-60, 60:-60] > dict(sea=5.6, sand=6.4)[k]*Q
        for n, l in enumerate(lines(deep, box[0], box[2], .06)): out['%s_seam_%d' % (k, n)] = l
    np.savez(sys.argv[2], **out); print({k: (len(v), v.min(0).round(1).tolist(), v.max(0).round(1).tolist()) for k, v in out.items()})
