"""The bodies of the zombie bridge, modelled as distance functions and meshed once in a resting pose with skin weights:
  python flesh.py <out folder> [name ...]        names: z0..z5 (zombies), man (the soldier), wolf, butcher
Ordinary Python (numpy, scikit-image, scipy). Each <name>.npz holds v, f, col (sRGB 0..1), mat (which layer), w (weights per bone), rest (same as v), bones, joints, parents and, for the wolf, the roots of his fur.
Lengths: a man is about 1.8 high, x to his left, y up, z the way he looks. cast.py poses and renders them."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sdf import V, ell, cap, path, rbox, smin, smax, ss, rot, mix, rgb, wobble
from skimage.measure import marching_cubes
from scipy.ndimage import zoom
def fbm(p, f, seed=0, n=3): return sum(wobble(p, f*2**i, seed+i*7)/2**i for i in range(n))/1.6

def march(f, lo, hi, step, band=3.2):
    """marching cubes that looks closely only near the surface"""
    lo, hi = np.array(lo, np.float32), np.array(hi, np.float32); K = 4; n = np.ceil((hi-lo)/(step*K)).astype(int)+1
    ax = [lo[i]+np.arange(n[i], dtype=np.float32)*step*K for i in range(3)]; C = f(np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3)).reshape(n)
    m = (n-1)*K+1; g = [np.linspace(0, n[i]-1, m[i]) for i in range(3)]
    F = C.astype(np.float32)
    for i in range(3):
        a = np.floor(g[i]).astype(int).clip(0, n[i]-2); t = (g[i]-a).astype(np.float32); sh = [1, 1, 1]; sh[i] = -1; F = np.take(F, a, i)*(1-t.reshape(sh))+np.take(F, a+1, i)*t.reshape(sh)
    M = np.abs(F) < step*K*band*.5; I = np.argwhere(M); P = lo+I.astype(np.float32)*step; out = np.empty(len(P), np.float32)
    for i in range(0, len(P), 400000): out[i:i+400000] = f(P[i:i+400000])
    F[M] = out; v, t, _, _ = marching_cubes(F, 0, spacing=(step,)*3); v = (v+lo).astype(np.float32)
    for _ in range(2):
        e = step*.5; d = f(v); G = np.stack([f(v+o)-f(v-o) for o in np.eye(3, dtype=np.float32)*e], 1)/(2*e); v = v-G*(np.clip(d, -step, step)/np.maximum((G*G).sum(1), .3))[:, None]
    return v.astype(np.float32), t[:, ::-1].astype(np.int32)

class Fig:
    """bones: name -> (parent, joint). part(bone, f, k) adds flesh; layer(name, f, colour) adds what is worn: f(p, body) -> distance"""
    def __init__(s, bones): s.b = bones; s.names = list(bones); s.parts = []; s.cuts = []; s.layers = []
    def part(s, bone, f, k=.03): s.parts.append((bone, f, k))
    def cut(s, f, k=.01): s.cuts.append((f, k))
    def layer(s, name, f, col): s.layers.append((name, f, col))
    def body(s, p):
        d = None
        for _, f, k in s.parts: e = f(p); d = e if d is None else smin(d, e, k)
        for f, k in s.cuts: d = smax(d, -f(p), k)
        return d
    def dist(s, p):
        b = s.body(p); d = b
        for _, f, _ in s.layers: d = np.minimum(d, f(p, b))
        return d
    def build(s, lo, hi, step, skin, sharp=.028, calm=(), tame=None):
        """calm: layers whose ripples are smoothed away. tame(v): how much of the arms' pull a spot keeps"""
        v, f = march(s.dist, lo, hi, step); b = s.body(v); D = [b]+[g(v, b) for _, g, _ in s.layers]; mat = np.argmin(np.stack(D, 1), 1); col = skin(v)
        for i, (_, _, c) in enumerate(s.layers): m = mat == i+1; col[m] = c(v[m])
        near = np.full((len(v), len(s.names)), 9., np.float32)
        for bone, g, _ in s.parts: i = s.names.index(bone); near[:, i] = np.minimum(near[:, i], g(v))
        w = np.exp(-np.maximum(near-near.min(1, keepdims=True), 0)/sharp); w[w < .02] = 0
        if tame:
            for n in ('upL', 'upR', 'loL', 'loR', 'handL', 'handR'): w[:, s.names.index(n)] *= tame(v)
        w = np.maximum(w, 1e-6*(near == near.min(1, keepdims=True))); w /= w.sum(1, keepdims=True)
        # weights flow a little along the surface, so that a joint bends softly
        from scipy.sparse import coo_matrix, diags
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))).tocsr(); A = diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A
        for _ in range(10): w = .5*w+.5*(A@w)
        for n in calm:
            m = mat == [q for q, _, _ in s.layers].index(n)+1
            for i in range(14): u = v+(.5 if i % 2 == 0 else -.52)*(A@v-v); v = np.where(m[:, None], u, v).astype(np.float32)
        return dict(v=v, f=f, col=np.clip(col, 0, 1).astype(np.float32), mat=mat.astype(np.int32), w=(w/w.sum(1, keepdims=True)).astype(np.float32), bones=np.array(s.names), joints=np.array([s.b[n][1] for n in s.names], np.float32), parents=np.array([s.names.index(s.b[n][0]) if s.b[n][0] else -1 for n in s.names]), layers=np.array(['skin']+[n for n, _, _ in s.layers]))

def human(sh=.19, arm=(.27, .25), out=38, hip=.10, y=dict()):
    """the joints of a man standing with his arms held out from his sides"""
    Y = dict(pelvis=.98, spine=1.10, chest=1.27, neck=1.49, head=1.58, sh=1.43, hip=.93, knee=.50, ankle=.09); Y.update(y); a = np.radians(out); b = {'pelvis': (None, (0, Y['pelvis'], 0)), 'spine': ('pelvis', (0, Y['spine'], 0)), 'chest': ('spine', (0, Y['chest'], 0)), 'neck': ('chest', (0, Y['neck'], -.01)), 'head': ('neck', (0, Y['head'], .0))}
    for n, k in (('L', 1), ('R', -1)):
        s = np.array((k*sh, Y['sh'], -.01)); d = np.array((k*np.sin(a), -np.cos(a), 0)); e = s+d*arm[0]; w = e+d*arm[1]
        b['up'+n] = ('chest', tuple(s)); b['lo'+n] = ('up'+n, tuple(e)); b['hand'+n] = ('lo'+n, tuple(w))
        b['thigh'+n] = ('pelvis', (k*hip, Y['hip'], 0)); b['shin'+n] = ('thigh'+n, (k*(hip+.012), Y['knee'], .012)); b['foot'+n] = ('shin'+n, (k*(hip+.018), Y['ankle'], -.02))
    return b
def axes(a, b, front=(0, 0, 1)):
    """columns: across, along the bar from a to b, to the front"""
    y = np.array(b, float)-np.array(a, float); y /= np.linalg.norm(y); z = np.array(front, float); z -= y*(z@y); z /= np.linalg.norm(z); return np.stack([np.cross(y, z), y, z], 1).astype(np.float32)
def hand(F, n, w, M, s=1., claw=None, grip=.35, spread=1., thick=1.):
    """palm, four bent fingers and a thumb, hanging along M's second column"""
    w = np.array(w, float); at = lambda x, y, z: tuple(w+M@np.array((x, y, z))*s); k = 1 if n == 'L' else -1; b = 'hand'+n
    F.part(b, lambda p: rbox(p, at(0, .045, .004), (.040*s, .048*s, .017*s*thick), .016*s, M), .02*s)
    for i, (x, l) in enumerate(((-.030, .070), (-.010, .080), (.010, .078), (.030, .062))):
        x *= spread; a = at(x, .088, .004); m = at(x*1.12, .088+l*.52, .004+l*grip*.5); e = at(x*1.15, .088+l*(1-.25*grip), .004+l*grip*1.35); r = .0115*s*thick
        F.part(b, lambda p, a=a, m=m, e=e, r=r: path(p, [a, m, e], [r*1.08, r, r*.82]), .008*s)
        if claw is not None: d = np.array(e)-np.array(m); d /= np.linalg.norm(d); claw.append((e, tuple(np.array(e)+d*.036*s+M@np.array((0, 0, .010))*s), r*.95))
    a = at(-k*-.036, .015, .006); m = at(k*.058, .055, .022); e = at(k*.060, .095, .034); F.part(b, lambda p: path(p, [a, m, e], [.016*s*thick, .014*s*thick, .010*s*thick]), .014*s)
    if claw is not None: d = np.array(e)-np.array(m); d /= np.linalg.norm(d); claw.append((e, tuple(np.array(e)+d*.032*s), .010*s))
def anatomy(F, J, big=1., belly=1., fat=0., neck=1., legs=1., headscale=1., face=True, hands=True, trim=.0):
    """flesh on the bones of human(); big = how strong, belly = how round"""
    j = lambda n: np.array(J[n][1], float); P = F.part; q = big
    P('chest', lambda p: ell(p, (0, 1.31, -.005), (.160*q, .19, .112*q))); P('chest', lambda p: ell(p, (0, 1.405, -.012), (.172*q, .085, .095*q)), .05); P('spine', lambda p: ell(p, (0, 1.13, .008+.03*fat), (.128*q*belly, .150, .094*q*belly)), .06); P('pelvis', lambda p: ell(p, (0, .975, 0), (.150*(.6*q+.4), .110, .108*(.6*q+.4))), .05)
    P('neck', lambda p: cap(p, (0, 1.44, -.018), (0, 1.60, .006), .062*q*neck, .054*neck), .05)
    for n, k in (('L', 1), ('R', -1)):
        P('chest', lambda p, k=k: ell(p, (k*.078*q, 1.355, .072*q), (.086*q, .058, .042*q), rot('z', k*.18)), .022); P('chest', lambda p, k=k: ell(p, (k*.120*q, 1.27, -.045), (.055*q, .135, .062*q), rot('z', -k*.16)), .045); P('chest', lambda p, k=k: cap(p, (k*.03, 1.525, -.028), (k*.160*q, 1.452, -.022), .040*q, .034*q), .05)
        for i, yy in enumerate((1.225, 1.155, 1.085)): P('spine', lambda p, k=k, yy=yy: ell(p, (k*.036, yy, .090*q*belly+.03*fat), (.034, .030, .016)), .02)
        s, e, w = j('up'+n), j('lo'+n), j('hand'+n); M = axes(s, w); d = M[:, 1]
        P('up'+n, lambda p, s=s: ell(p, s+V(k*.006, .004, 0), (.066*q, .070*q, .066*q)), .035); P('up'+n, lambda p, s=s, e=e: cap(p, s, e, .050*q, .038*q), .03)
        P('up'+n, lambda p, s=s, e=e, M=M: ell(p, s*.45+e*.55+M[:, 2]*.018, (.034*q, .078, .030*q), M), .02); P('up'+n, lambda p, s=s, e=e, M=M: ell(p, s*.52+e*.48-M[:, 2]*.022, (.034*q, .085, .028*q), M), .02)
        P('lo'+n, lambda p, e=e, w=w: cap(p, e, w, .039*q, .026*q), .025); P('lo'+n, lambda p, e=e, w=w, M=M: ell(p, e*.70+w*.30+M[:, 0]*.006, (.042*q, .085, .036*q), M), .025)
        if hands: hand(F, n, w, M, .98*(.5*q+.5))
        h, a, f = j('thigh'+n), j('shin'+n), j('foot'+n); L = legs
        P('thigh'+n, lambda p, h=h, a=a: cap(p, h, a, .083*L, .052*L), .04); P('thigh'+n, lambda p, h=h, a=a: ell(p, h*.55+a*.45+V(0, 0, .022), (.062*L, .155, .050*L)), .03); P('pelvis', lambda p, h=h: ell(p, h+V(-k*.018, -.005, -.052), (.080*L, .088, .072*L)), .04)
        P('shin'+n, lambda p, a=a, f=f: cap(p, a, f, .050*L, .033*L), .03); P('shin'+n, lambda p, a=a, f=f: ell(p, a*.70+f*.30+V(0, 0, -.026), (.045*L, .105, .038*L)), .03)
        P('foot'+n, lambda p, f=f: cap(p, f+V(0, -.045, -.020), f+V(k*.018, -.062, .125), .036, .026, (0, 1.25)), .03)
    if face: head(F, headscale)
def head(F, s=1., jaw=1., c=(0, 1.70, -.002)):
    c = np.array(c, float); a = lambda x, y, z: tuple(c+np.array((x, y, z))*s); P = F.part
    P('head', lambda p: ell(p, a(0, .012, -.010), (.076*s, .096*s, .094*s)), .02); P('head', lambda p: ell(p, a(0, -.062, .026), (.054*s*jaw, .050*s, .056*s)), .03); P('head', lambda p: cap(p, a(0, .0, .080), a(0, -.030, .098), .010*s, .016*s), .015); P('head', lambda p: cap(p, a(-.036, .024, .074), a(.036, .024, .074), .014*s), .015)
    for k in (1, -1):
        P('head', lambda p, k=k: ell(p, a(k*.045, -.022, .056), (.022*s, .016*s, .020*s)), .02); P('head', lambda p, k=k: ell(p, a(k*.078, -.004, -.006), (.010*s, .028*s, .018*s)), .008); F.cut(lambda p, k=k: ell(p, a(k*.030, .002, .088), (.016*s, .011*s, .016*s)), .012)
    F.cut(lambda p: ell(p, a(0, -.080, .084), (.026*s, .022*s, .026*s)), .008)

# ---- the zombies: six people in torn everyday clothes
ZED = [  # skin, trousers, shirt (or None), hair (or None), shoes (or None), strong, belly, sleeves as far as (0 shoulder .. 1 wrist)
 dict(skin='#b58a80', legs='#22242f', shirt=None, hair=None, shoe='#2b2422', big=1.24, belly=1.12, fat=.8, sleeve=0),
 dict(skin='#a87c72', legs='#4b4440', shirt='#4a2624', hair='#17120f', shoe='#33291f', big=1.00, belly=.95, fat=0, sleeve=.32),
 dict(skin='#9c746a', legs='#2a3146', shirt='#3b2f2b', hair='#1d1714', shoe='#1e1a1a', big=1.04, belly=1.0, fat=0, sleeve=1.),
 dict(skin='#bb9085', legs='#5a5552', shirt='#565c70', hair=None, shoe='#3a2c22', big=1.06, belly=1.18, fat=1., sleeve=.45),
 dict(skin='#a3776c', legs='#1d1e27', shirt=None, hair='#120e0d', shoe=None, big=.98, belly=.86, fat=0, sleeve=0),
 dict(skin='#af8478', legs='#3c332d', shirt='#6d4038', hair='#2a1d16', shoe='#251d1a', big=.95, belly=.92, fat=0, sleeve=.12)]
def folds(p, seed, f=16): return wobble(p*V(1, .55, 1), f, seed)*.0045+wobble(p*V(1, 1.6, 1), f*2.1, seed+3)*.0022
def trousers(F, J, top=1.03, hem=.10, t=.012, seed=0, wide=1.):
    j = lambda n: np.array(J[n][1], float)
    def f(p, b):
        d = b-t
        for n in 'LR':
            h, a, k = j('thigh'+n), j('shin'+n), j('foot'+n); d = smin(d, path(p, [h, a, k+V(0, .02, 0)], [.092*wide, .066*wide, .056*wide]), .03)
        d = np.minimum(d+folds(p, seed)*2.4-.005*np.exp(-((p[..., 1]-.50)/.06)**2)*np.sin(p[..., 1]*130), b-.005); return np.where(np.abs(p[..., 0]) > .30, 9., smax(smax(d, p[..., 1]-top-.006*np.sin(p[..., 0]*31+seed), .006), hem-p[..., 1]+.012*np.sin(p[..., 0]*47+p[..., 2]*39+seed), .006))
    return f
def shirt(F, J, bottom=.96, sleeve=.4, t=.010, seed=0, neck=1.475):
    j = lambda n: np.array(J[n][1], float)
    def f(p, b):
        d = np.minimum(b-t+folds(p, seed+11)*1.5, b-.004); tear = .016*np.sin(p[..., 0]*43+seed)+.010*np.sin(p[..., 2]*61+p[..., 0]*23); d = smax(d, bottom-p[..., 1]+tear, .006); d = smax(d, .088+.35*np.maximum(p[..., 1]-1.50, 0)-np.linalg.norm(p[..., [0, 2]]-V(0, .012), axis=-1)-3*np.maximum(1.435-p[..., 1], 0), .008); d = smax(d, p[..., 1]-1.60, .01)
        for n in 'LR':
            s, w = j('up'+n), j('hand'+n); a = w-s; L = np.linalg.norm(a); u = (p-V(*s))@V(*(a/L)); d = np.where((np.abs(p[..., 0]) > .17), smax(d, u-L*max(sleeve, .02)*.98+tear*.5, .006), d)
        return d
    return f
def shoes(J, high=.10):
    j = lambda n: np.array(J[n][1], float)
    def f(p, b):
        d = 9.
        for n, k in (('L', 1), ('R', -1)): a = j('foot'+n); e = smin(cap(p, a+V(0, -.040, -.028), a+V(k*.018, -.052, .128), .050, .040, (0, 1.12)), cap(p, a+V(0, -.04, -.02), a+V(0, high-.09, -.004), .046, .050), .03); d = np.minimum(d, smax(e, -.002-p[..., 1], .008))
        return d
    return f
def dirt(c, p, seed, k=.22, f=9): n = fbm(p, f, seed); return c*(1+k*n)[..., None]
def zombie(i):
    q = ZED[i]; J = human(sh=.182*(.55+.45*q['big'])); F = Fig(J); anatomy(F, J, q['big'], q['belly'], q['fat'], headscale=1.13); F.layer('legs', trousers(F, J, seed=i, wide=1.06+.06*q['belly']), lambda p: dirt(np.repeat(rgb(q['legs'])[None], len(p), 0), p, 40+i, .30, 7))
    if q['shirt']: F.layer('shirt', shirt(F, J, .97, q['sleeve'], seed=i), lambda p: dirt(np.repeat(rgb(q['shirt'])[None], len(p), 0), p, 50+i, .34, 8))
    if q['shoe']: F.layer('shoe', shoes(J), lambda p: dirt(np.repeat(rgb(q['shoe'])[None], len(p), 0), p, 60+i, .2, 20))
    if q['hair']:
        def hair(p, b): c = V(0, 1.724, -.018); d = ell(p, c, (.094, .114, .114))+.006*wobble(p, 60, i); return smax(d, (p[..., 2]-.052)*.8-(p[..., 1]-1.735)*1.1, .008)
        F.layer('hair', hair, lambda p: dirt(np.repeat(rgb(q['hair'])[None], len(p), 0), p, 70+i, .3, 60))
    def skin(p):
        c = np.repeat(rgb(q['skin'])[None], len(p), 0); n = fbm(p, 11, 80+i); c = mix(c, rgb('#7d4a48'), ss(.1, .75, n)*.55); c = mix(c, rgb('#8f8a86'), ss(.1, .8, fbm(p, 6, 90+i))*.35)
        blood = ss(.35, .6, fbm(p*V(1, .5, 1), 14, 100+i))*ss(1.0, 1.35, p[:, 1]); c = mix(c, rgb('#5a1412'), blood*.75); h = p-V(0, 1.70, 0)   # stains, dark round the eyes and the mouth
        for k in (1, -1): c = mix(c, rgb('#2a1512'), np.exp(-(((h[:, 0]-k*.031)/.021)**2+((h[:, 1]-.004)/.018)**2))*(h[:, 2] > .03)*.95)
        c = mix(c, rgb('#451210'), np.exp(-((h[:, 0]/.031)**4+((h[:, 1]+.086)/.024)**4))*(h[:, 2] > .03)*.97); return c
    return F.build((-.62, -.02, -.24), (.62, 1.84, .26), .0085, skin)

# ---- the soldier: blue overalls; what he carries is put on in cast.py
def soldier():
    J = human(sh=.190, y=dict()); F = Fig(J); anatomy(F, J, 1.10, 1.02, headscale=1.02, legs=1.04); blue = rgb('#2c50bd')
    j = lambda n: np.array(J[n][1], float)
    def suit(p, b):
        d = b-.016
        for n in 'LR':
            h, a, k = j('thigh'+n), j('shin'+n), j('foot'+n); d = smin(d, path(p, [h, a, k+V(0, .06, 0)], [.100, .074, .066]), .035); s, e, w = j('up'+n), j('lo'+n), j('hand'+n); d = smin(d, path(p, [s, e, w], [.070, .056, .044]), .03)
        # cloth: long soft folds, bunched at the knees, elbows and over the boots
        y = p[..., 1]; r = folds(p, 3, 12)*4.6; r = r+.006*np.exp(-((y-.52)/.09)**2)*np.sin(y*105+p[..., 0]*30)+.007*np.exp(-((y-.20)/.05)**2)*np.sin(y*150)
        for n in 'LR': e = j('lo'+n); g = np.linalg.norm(p-V(*e), axis=-1); r = r+.006*np.exp(-(g/.09)**2)*np.sin((p-V(*e))@V(*(e-j('up'+n)))*420)
        d = np.minimum(d+r, b-.006); d = smax(d, y-1.548, .01); d = smax(d, .165-y, .008)
        for n in 'LR': w = j('hand'+n); a = w-j('lo'+n); a /= np.linalg.norm(a); d = smax(d, np.where(np.abs(p[..., 0]) > .3, (p-V(*w))@V(*a)+.012, -1), .008)
        return d
    F.layer('suit', suit, lambda p: dirt(np.repeat(blue[None], len(p), 0), p, 5, .10, 5))
    def vest(p, b):
        d = np.minimum(b-.036, 9)+.002*wobble(p, 30, 2); y = p[..., 1]; d = smax(d, 1.055-y, .012); d = smax(d, y-1.47+.9*np.maximum(np.abs(p[..., 0])-.125, 0)+.5*np.maximum(.075-np.abs(p[..., 0]), 0), .012); return smax(d, np.abs(p[..., 0])-.158+.10*np.maximum(y-1.33, 0)-.0, .012)
    F.layer('vest', vest, lambda p: dirt(np.repeat(rgb('#33363c')[None], len(p), 0), p, 6, .16, 26))
    F.layer('boot', shoes(J, .20), lambda p: dirt(np.repeat(rgb('#3a261a')[None], len(p), 0), p, 7, .22, 22))
    def glove(p, b):
        d = b-.007
        for n in 'LR': w = j('hand'+n); a = w-j('lo'+n); a /= np.linalg.norm(a); d = np.where((np.abs(p[..., 0]) > .3) & (p[..., 0]*(1 if n == 'L' else -1) > 0), smax(d, -(p-V(*w))@V(*a)-.03, .006), d)
        return np.where(np.abs(p[..., 0]) > .3, d, 9.)
    F.layer('glove', glove, lambda p: dirt(np.repeat(rgb('#4a3a2c')[None], len(p), 0), p, 8, .2, 30))
    return F.build((-.66, -.02, -.24), (.66, 1.84, .26), .0075, lambda p: np.repeat(rgb('#c98e6c')[None], len(p), 0))
MAKE = {**{'z%d' % i: (lambda i=i: zombie(i)) for i in range(6)}, 'man': soldier}
if __name__ == '__main__':
    import time
    from beasts import BEASTS; MAKE.update(BEASTS)
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or MAKE: t = time.time(); q = MAKE[n](); np.savez_compressed('%s/%s.npz' % (out, n), **q); print(n, len(q['v']), len(q['f']), '%.1fs' % (time.time()-t), flush=True)
