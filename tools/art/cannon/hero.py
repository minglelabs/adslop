"""The figures painted on the two barrels. In Blender:  blender -b --factory-startup -P hero.py -- <out folder> [king knight]     writes flat colour, light and shape of each figure;
in ordinary Python:  python hero.py <folder> king knight     turns them into a cartoon (three tones, dark outlines -> <folder>/hero_<name>.png) and paints that on the unrolled staves of the barrel -> <folder>/staves_<name>.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
FRAME = dict(king=(2.10, 2.50, 1.80, 380), knight=(1.02, .93, .475, 640))          # width, height, middle, points per unit
def draw():
    from kit import bpy, args, reset, world, sun, ortho, place, T, R, S, mat, bsdf, node, link, render
    import keg
    out, *names = args()
    for n in names or list(FRAME):
        reset(24)
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        root = keg.MODELS['king' if n == 'king' else 'champion'](); B = {o.name.split('.')[0]: o for o in bpy.data.objects if o.type == 'EMPTY'}
        if n == 'king':
            place(B['armr'], T(-.52, .93, .10)@R('z', -30)@R('x', -22)); place(B['forer'], T(0, -.49, 0)@R('y', 62)@R('x', -78)); place(B['handr'], T(0, -.40, 0)@R('y', -20)); B['sword'].parent = None; place(B['sword'], T(-.33, 1.205, .74)@R('z', -47)@R('y', 24)@S(1.12, 1.18, 1.12)); place(B['arml'], T(.50, .94, 0)@R('z', 30)); place(B['forel'], T(0, -.49, 0)@R('z', -30)@R('x', -30))
        else:
            place(B['armr'], T(-.185, .545, .0)@R('z', -6)); place(B['arml'], T(.185, .545, .0)@R('z', 16)); place(B['spear'], T(-.285, .36, .10)@R('x', -90)@S(.92, .92, .78))
        w, h, mid, px = FRAME[n]; ortho(4, w, h, px, (0, mid, 0)); world('#ffffff', .30, .3); sun((.55, -.75, -.60), 3.2, 1)
        ms = [m for m in bpy.data.materials if m.use_nodes]; base = {m.name: tuple(bsdf(m).inputs['Base Color'].default_value) for m in ms if bsdf(m)}
        def paint(kind):
            for m in ms:
                if m.name not in base: continue
                t = m.node_tree; o = [q for q in t.nodes if q.type == 'OUTPUT_MATERIAL'][0]
                if kind == 'light': q = t.nodes.new('ShaderNodeBsdfDiffuse'); q.inputs[0].default_value = (.8, .8, .8, 1)
                else:
                    q = t.nodes.new('ShaderNodeEmission')
                    if kind == 'flat': q.inputs[0].default_value = base[m.name]
                    else: g = t.nodes.new('ShaderNodeNewGeometry'); a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY_ADD'; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); t.links.new(g.outputs['Normal'], a.inputs[0]); t.links.new(a.outputs[0], q.inputs[0])
                t.links.new(q.outputs[0], o.inputs[0])
            render('%s/hero_%s_%s.png' % (out, n, kind), transparent=True)
        [paint(k) for k in ('flat', 'light', 'shape')]
def ink(d, names):
    import numpy as np; from PIL import Image, ImageFilter; from scipy import ndimage as nd
    for n in names:
        F, L, N = [np.asarray(Image.open('%s/hero_%s_%s.png' % (d, n, k)).convert('RGBA')).astype(float)/255 for k in ('flat', 'light', 'shape')]; a = F[..., 3]; l = nd.gaussian_filter(L[..., :3].mean(-1), 1.6); r = lambda e0, e1, x: np.clip((x-e0)/(e1-e0), 0, 1)
        c = F[..., :3]; g = c.mean(-1, keepdims=True); c = np.clip(g+(c-g)*1.18, 0, 1); lo = c*np.array([.52, .50, .66]); hi = np.clip(c*1.10+.10, 0, 1); k1 = r(.40, .43, l)[..., None]; k2 = r(.80, .83, l)[..., None]; o = lo+(c-lo)*k1; o = o+(hi-o)*k2
        edge = lambda I: np.hypot(*[nd.sobel(nd.gaussian_filter(I, .8), i) for i in (0, 1)]); e = np.maximum(sum(edge(N[..., i]) for i in range(3))*.62, sum(edge(F[..., i]) for i in range(3))*1.0); e = np.maximum(e, edge(a)*1.3); m = nd.maximum_filter(r(.62, 1.0, e), 3); out_ = nd.maximum_filter(a, 9); rim = np.clip(out_-a, 0, 1); m = np.clip(np.maximum(m*a, 0), 0, 1)[..., None]; o = o*(1-m)+np.array([.085, .055, .075])*m
        A = np.maximum(a, out_); o = o*a[..., None]+np.array([.085, .055, .075])*(1-a[..., None]); im = Image.fromarray((np.dstack([o, A]).clip(0, 1)*255).astype('uint8'), 'RGBA'); im.save('%s/hero_%s.png' % (d, n)); print(n, im.size)
def staves(d, names):
    """the outside of a barrel rolled flat: across = once around (the middle is his front), down = from the upper rim to the floor"""
    import numpy as np; from PIL import Image; from scipy import ndimage as nd; from cask import CASKS, bulge
    for n in names:
        R_, H, k, w, lo, _ = CASKS[n]; W, h = (2400, 900) if n == 'king' else (1500, 520); r = np.random.default_rng(7); a = ((np.arange(W)+.5)/W-.5)*2*np.pi; y = (1-(np.arange(h)+.5)/h)*H; i = np.floor((a/(2*np.pi)+.5)*k).astype(int) % k; f = (a/(2*np.pi)+.5)*k % 1
        streak = nd.gaussian_filter1d(nd.gaussian_filter1d(r.normal(size=(h, W)), 42, 0), 1.1, 1); streak /= streak.std(); broad = nd.gaussian_filter(r.normal(size=(h, W)), (90, 7)); broad /= broad.std(); tone = r.uniform(-1, 1, k)[i]
        c = np.array([.878, .588, .255])[None, None]*(1+.050*tone[None, :, None]+.045*streak[..., None]+.040*broad[..., None]); c = c*(1-.10*np.clip(1-y/H*2.2, 0, 1)[:, None, None]); gap = np.minimum(f, 1-f)*2*np.pi*R_/k; c = c*(1-.58*np.exp(-(gap/.0085)**2)-.13*np.exp(-(gap/.030)**2))[None, :, None]
        im = Image.open('%s/hero_%s.png' % (d, n)); I = np.asarray(im).astype(float)/255; s_ = w/im.width; Y, A = np.meshgrid(y, a, indexing='ij'); x = np.array([bulge(q/H) for q in y])[:, None]*R_*np.sin(A); u = x/s_+im.width/2; v = im.height-(Y-lo)/s_; ok = (np.cos(A) > .1)&(u > 0)&(u < im.width-1)&(v > 0)&(v < im.height-1)
        P = np.stack([nd.map_coordinates(I[..., q], [v.clip(0, im.height-1), u.clip(0, im.width-1)], order=1) for q in range(4)], -1); al = P[..., 3:]*ok[..., None]; c = c*(1-al)+P[..., :3]*(1+.02*streak[..., None])*al; Image.fromarray((c.clip(0, 1)*255).astype('uint8')).save('%s/staves_%s.png' % (d, n)); print('staves', n)
if __name__ == '__main__':
    try: import bpy
    except ImportError: bpy = None
    draw() if bpy else [q(sys.argv[1], sys.argv[2:] or list(FRAME)) for q in (ink, staves)]
