"""The red werewolf and the butcher, for flesh.py."""
from flesh import *
def J_(J, n): return np.array(J[n][1], float)
def wolf():
    J = human(sh=.285, arm=(.335, .30), out=24, hip=.128, y=dict(pelvis=1.00, spine=1.12, chest=1.30, neck=1.52, head=1.66, sh=1.475, hip=.95, knee=.51, ankle=.09)); J['jaw'] = ('head', (0, 1.690, .085)); F = Fig(J); P = F.part; j = lambda n: J_(J, n); claws = []; teeth = []
    P('chest', lambda p: ell(p, (0, 1.36, -.01), (.225, .20, .150))); P('chest', lambda p: ell(p, (0, 1.475, -.035), (.265, .115, .135)), .06); P('spine', lambda p: ell(p, (0, 1.14, .0), (.158, .19, .112)), .06); P('pelvis', lambda p: ell(p, (0, .985, 0), (.168, .115, .122)), .05)
    P('neck', lambda p: cap(p, (0, 1.48, -.045), (0, 1.70, .0), .150, .108), .07)
    for n, k in (('L', 1), ('R', -1)):
        P('chest', lambda p, k=k: ell(p, (k*.118, 1.405, .118), (.124, .088, .064), rot('z', k*.20)), .010); P('chest', lambda p, k=k: ell(p, (k*.170, 1.30, -.050), (.070, .165, .085), rot('z', -k*.20)), .05); P('chest', lambda p, k=k: cap(p, (k*.05, 1.62, -.05), (k*.255, 1.525, -.03), .078, .070), .06)
        for y, w, x in ((1.255, .052, .053), (1.170, .050, .050), (1.088, .046, .046)): P('spine', lambda p, k=k, y=y, w=w, x=x: ell(p, (k*x, y, .102), (w, .037, .022), rot('z', -k*.10)), .020)
        for y in (1.27, 1.20, 1.13): P('spine', lambda p, k=k, y=y: ell(p, (k*.128, y, .062), (.026, .034, .046), rot('z', k*.6)), .014)
        s, e, w = j('up'+n), j('lo'+n), j('hand'+n); M = axes(s, w)
        P('up'+n, lambda p, s=s, k=k: ell(p, s+V(k*.020, .004, 0), (.112, .122, .112)), .04); P('up'+n, lambda p, s=s, e=e: cap(p, s, e, .085, .060), .03); P('up'+n, lambda p, s=s, e=e, M=M: ell(p, s*.42+e*.58+M[:, 2]*.034, (.058, .105, .050), M), .016); P('up'+n, lambda p, s=s, e=e, M=M: ell(p, s*.50+e*.50-M[:, 2]*.040, (.058, .115, .048), M), .016)
        P('lo'+n, lambda p, e=e, w=w: cap(p, e, w, .062, .042), .03); P('lo'+n, lambda p, e=e, w=w, M=M: ell(p, e*.70+w*.30+M[:, 0]*.010, (.072, .110, .060), M), .025); hand(F, n, w, M, 1.62, claws, .55, 1.12, 1.05)
        h, a, f = j('thigh'+n), j('shin'+n), j('foot'+n)
        P('thigh'+n, lambda p, h=h, a=a: cap(p, h, a, .122, .074), .04); P('thigh'+n, lambda p, h=h, a=a, k=k: ell(p, h*.52+a*.48+V(k*.034, 0, .034), (.056, .165, .056), rot('z', -k*.05)), .012); P('thigh'+n, lambda p, h=h, a=a, k=k: ell(p, h*.42+a*.58+V(-k*.036, 0, .030), (.050, .120, .052), rot('z', k*.12)), .012); P('pelvis', lambda p, h=h, k=k: ell(p, h+V(-k*.02, .0, -.060), (.095, .105, .085)), .04)
        P('shin'+n, lambda p, a=a: ell(p, a+V(0, .004, .024), (.056, .056, .050)), .02); P('shin'+n, lambda p, a=a, f=f: cap(p, a, f, .068, .052), .03); P('shin'+n, lambda p, a=a, f=f, k=k: ell(p, a*.68+f*.32+V(k*.016, 0, -.024), (.070, .130, .062)), .02); P('foot'+n, lambda p, f=f, k=k: cap(p, f+V(0, -.035, -.02), f+V(k*.03, -.045, .17), .055, .050, (0, 1.3)), .03)
    P('pelvis', lambda p: path(p, [(-.02, .96, -.12), (-.12, .86, -.23), (-.21, .68, -.25), (-.24, .52, -.19)], [.05, .052, .046, .020], .03), .03)
    H = lambda x, y, z: (x*1.12, 1.755+y*1.10, .045+z*1.12)   # the head: skull, muzzle, heavy brows, ears, and a jaw of its own
    P('head', lambda p: ell(p, H(0, 0, 0), (.108, .102, .128)), .04); P('head', lambda p: cap(p, H(0, -.028, .09), H(0, -.056, .272), .066, .040), .03); P('head', lambda p: cap(p, H(0, .022, .08), H(0, -.034, .284), .044, .026), .02); P('head', lambda p: ell(p, H(0, -.042, .305), (.028, .022, .022)), .012)
    P('jaw', lambda p: cap(p, H(0, -.098, .050), H(0, -.166, .222), .050, .026, (0, 1.15)), .012)
    for k in (1, -1):
        P('head', lambda p, k=k: cap(p, H(k*.040, -.066, .10), H(k*.024, -.078, .268), .026, .019), .016); P('head', lambda p, k=k: cap(p, H(k*.018, .040, .128), H(k*.086, .066, .082), .025, .022), .014); P('head', lambda p, k=k: ell(p, H(k*.080, -.026, .070), (.036, .042, .050)), .03)
        for q in range(3): P('head', lambda p, k=k, q=q: cap(p, H(k*(.022+.004*q), .010-.018*q, .135+.030*q), H(k*(.052-.002*q), -.012-.018*q, .125+.030*q), .008), .006)   # the snarl on the nose
        P('head', lambda p, k=k: smax(cap(p, H(k*.072, .070, -.012), H(k*.108, .215, -.036), .048, .006), np.abs(p[..., 2]-H(0, 0, -.014)[2]+.2*(p[..., 1]-1.83))-.020, .012), .02); F.cut(lambda p, k=k: cap(p, H(k*.080, .085, .020), H(k*.104, .180, -.008), .024, .004), .006); F.cut(lambda p, k=k: ell(p, H(k*.052, .026, .128), (.026, .015, .026), rot('z', k*.35)), .006); F.cut(lambda p, k=k: ell(p, H(k*.012, -.040, .328), (.007, .006, .010)), .004)
        for i in range(7):
            t = i/6; big = 1.9 if i == 5 else 1.; x = k*(.040-.018*t); z = .135+.140*t; teeth.append((H(x, -.084, z), H(x*.97, -.084-.034*big, z+.004), .0100*(1.25 if big > 1 else 1))); y = -.080-.066*t; z = .090+.128*t; big = 1.7 if i == 6 else 1.; teeth.append((H(x*.86, y, z), H(x*.84, y+.030*big, z+.008), .0092*(1.2 if big > 1 else 1)))
    # what is worn, and what is not skin
    def wraps(p, b):
        d = np.full(p.shape[:-1], 9., np.float32)
        for n, k in (('L', 1), ('R', -1)): e, w = j('lo'+n), j('hand'+n); a = (w-e)/np.linalg.norm(w-e); u = (p-V(*e))@V(*a); L = np.linalg.norm(w-e); q = b-.011-.0045*np.abs(np.sin(u*88+2.2*np.sin(np.arctan2(p[..., 2]-e[2], p[..., 0]-e[0]))))+.003*wobble(p, 40, 3); q = smax(q, L*.34-u, .01); q = smax(q, u-L*1.04, .01); d = np.where((k*p[..., 0] > .30), np.minimum(d, q), d)
        return d
    F.layer('wrap', wraps, lambda p: dirt(np.repeat(rgb('#75604f')[None], len(p), 0), p, 21, .34, 24))
    def rag(p, b):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; r = .006*wobble(p*V(1, .35, 1), 34, 5)+.004*np.sin(x*88+y*20); belt = np.where(np.abs(x) > .27, 9., smax(b-.020+r+.006*np.sin(y*130+x*14), np.abs(y-1.018-.10*np.abs(x)+.05*x)-.036, .008))
        low = .600+.36*np.abs(x-.02)+.055*np.abs(np.sin(x*38+1))+.028*np.sin(x*97); zz = .150+.030*np.cos(x*9)-.55*x*x+.026*np.sin(x*46+y*6)*ss(1.02, .8, y)-.02*(1.0-y); f = np.abs(z-zz)-.008; f = smax(f, y-1.03, .006); f = smax(f, low-y, .004); f = smax(f, np.abs(x-.015)-(.125-.02*(1.03-y)), .006)
        hb = smax(np.abs(b-.016+r)-.006, y-1.02, .006); side = smax(hb, .865+.05*np.sin(x*60+z*45)+.03*np.sin(z*90)-.12*(np.abs(x)-.16)-y, .004); side = smax(side, .080-np.abs(x)-1.2*np.maximum(-z, 0), .01); side = np.where(np.abs(x) > .27, 9., side)
        return smin(smin(belt, f, .02), side, .012)
    F.layer('rag', rag, lambda p: dirt(np.repeat(rgb('#8f8878')[None], len(p), 0), p, 22, .36, 15))
    def cones(l):
        def f(p, b=None):
            d = np.full(p.shape[:-1], 9., np.float32)
            for a, e, r in l: m = np.linalg.norm(p-V(*a), axis=-1) < .12; d[m] = np.minimum(d[m], cap(p[m], a, e, r, .0015))
            return d
        return f
    F.layer('claw', cones(claws), lambda p: np.repeat(rgb('#241a18')[None], len(p), 0)); F.layer('tooth', cones(teeth), lambda p: np.repeat(rgb('#efe6cf')[None], len(p), 0))
    F.layer('eye', lambda p, b: np.minimum(ell(p, H(.050, .024, .112), (.027, .019, .022)), ell(p, H(-.050, .024, .112), (.027, .019, .022))), lambda p: np.repeat(rgb('#ff7a14')[None], len(p), 0))
    flesh = lambda p: fleshy(p, j); F.crease = None
    def skin(p):
        k = flesh(p); n = fbm(p, 14, 31); c = mix(np.repeat(rgb('#8e1408')[None], len(p), 0), rgb('#c9693f'), k); c = c*(1+.18*n)[:, None]; h = p-V(*H(0, 0, 0)); mz = ss(.10, .17, h[:, 2])*(p[:, 1] > 1.5); c = mix(c, rgb('#c98a68'), mz*.92); c = mix(c, rgb('#0e0a0a'), np.exp(-(np.linalg.norm(p-V(*H(0, -.040, .312)), axis=1)/.030)**4)); mouth = np.exp(-((h[:, 1]+.098+.12*(h[:, 2]-.10))/.021)**2)*(h[:, 2] > .02)*(np.abs(h[:, 0]) < .055)*(p[:, 1] > 1.5); c = mix(c, rgb('#3a0806'), mouth)
        for s in (1, -1): c = mix(c, rgb('#1a0604'), np.exp(-(np.linalg.norm((p-V(*H(s*.052, .026, .128)))/V(1.4, 1, 1), axis=1)/.030)**4)*.95); c = mix(c, rgb('#b8553a'), np.exp(-(np.linalg.norm(p-V(*H(s*.092, .13, .01)), axis=1)/.05)**4)*(h[:, 2] > -.02))
        return c
    q = F.build((-.76, -.02, -.32), (.76, 2.06, .50), .0095, skin, .035); crease(q); q.update(fur(q, j, H, flesh)); return q
def crease(q, by=.62):
    """darkens the furrows between the muscles"""
    from scipy.sparse import coo_matrix, diags
    v, f = q['v'].astype(float), q['f']; n = np.zeros_like(v); g = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); [np.add.at(n, f[:, i], g) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); A = coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (len(v), len(v))).tocsr(); A = diags(1/np.maximum(np.asarray(A.sum(1)).ravel(), 1))@A
    s = v
    for _ in range(60): s = A@s
    h = ((s-v)*n).sum(1)*(1 if (n[:, 0]*v[:, 0]).mean() > 0 else -1)
    for _ in range(4): h = A@h
    q['dark'] = (1-by*ss(.0005, .0090, h)).astype(np.float32); m = q['mat'] == 0; q['col'][m] *= q['dark'][m][:, None]**1.3
def fleshy(p, j):
    """1 where the skin shows through short hair: chest, belly, the fronts of the thighs, the hands"""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]; k = ss(.045, .10, z)*ss(1.535, 1.485, y)*ss(.98, 1.04, y)*ss(.235, .175, np.abs(x)); k = np.maximum(k, .72*ss(.055, .10, z)*(y < .92)*ss(.30, .80, y)*(np.abs(x) < .30)); k = np.maximum(k, .55*ss(.03, .07, z)*(y < .34)*(np.abs(x) < .30))
    for n in 'LR': s, e, w = j('up'+n), j('lo'+n), j('hand'+n); k = np.maximum(k, .60*np.exp(-(np.linalg.norm(p-(s*.42+e*.58+V(0, 0, .075)), axis=1)/.075)**2)); a = (w-e)/np.linalg.norm(w-e); k = np.maximum(k, ss(-.02, .03, (p-V(*w))@V(*a))*(np.abs(x) > .32)*.9)
    return k
def fur(q, j, H, flesh, N=230000):
    """roots, directions and lengths of the hair in the resting pose"""
    r = np.random.default_rng(5); v, f = q['v'], q['f']; ok = (q['mat'][f] == 0).all(1); f = f[ok]; a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; n = np.cross(b-a, c-a); A = np.linalg.norm(n, axis=1); n /= np.maximum(A, 1e-9)[:, None]; cen = (a+b+c)/3; x, y, z = cen.T
    if (n[:, 0]*x).mean() < 0: n = -n
    h = cen-V(*H(0, 0, 0)); face = ss(.02, .10, h[:, 2])*(y > 1.52); arm = np.abs(x) > .32; k = flesh(cen); L = np.full(len(cen), .042); L = np.where(arm, .050, L); mane = np.exp(-(np.linalg.norm((cen-V(0, 1.66, -.06))/V(1.25, 1, 1), axis=1)/.19)**4); sh = np.exp(-(((np.abs(x)-.20)/.16)**2+((y-1.56)/.10)**2)); L = L+.100*mane+.045*sh; crest = np.exp(-((x/.07)**2))*(y > 1.80)*ss(.10, .0, h[:, 2]); L = L+.070*crest
    L = np.where(y < .17, .020, L); L = L+.055*np.exp(-(np.minimum(np.linalg.norm(cen-V(-.12, .86, -.23), axis=1), np.linalg.norm(cen-V(-.22, .62, -.24), axis=1))/.11)**4)*(z < -.12); L = L*(1-.80*k); L = np.where(face > 0, L*(1-face)+(.030-.020*ss(.10, .20, h[:, 2]))*face, L); L = np.where((y > 1.84) & (np.abs(x) > .06), .022, L); D = .55+.45*(1-k)
    for n_ in 'LR': L = np.where(np.linalg.norm(cen-(j('hand'+n_)+V(0, -.09, 0)), axis=1) < .15, .012, L); D = np.where(np.linalg.norm(cen-(j('hand'+n_)+V(0, -.09, 0)), axis=1) < .15, .35, D)
    nose = np.linalg.norm(cen-V(*H(0, -.040, .312)), axis=1) < .034; D = np.where(nose, 0, D); D = np.where((h[:, 1] < -.080) & (h[:, 1] > -.12) & (h[:, 2] > .06) & (np.abs(x) < .04), 0, D)
    for s in (1, -1): D = np.where(np.linalg.norm(cen-V(*H(s*.052, .026, .124)), axis=1) < .030, 0, D)
    pr = A*D; pr /= pr.sum(); t = r.choice(len(f), N, p=pr); u, w = r.random(N), r.random(N); m = u+w > 1; u[m] = 1-u[m]; w[m] = 1-w[m]; B = np.stack([1-u-w, u, w], 1).astype(np.float32); root = a[t]*B[:, :1]+b[t]*B[:, 1:2]+c[t]*B[:, 2:]; n = n[t]
    down = np.repeat(V(0, -1, 0)[None], N, 0); X = root[:, 0]; hh = root-V(*H(0, 0, 0)); mn = np.exp(-(np.linalg.norm((root-V(0, 1.72, -.04))/V(1.1, 1, 1.), axis=1)/.17)**4); back = np.stack([np.sign(X)*.35*np.minimum(np.abs(X)*8, 1), np.where(hh[:, 1] > .03, .55, -.25), np.full(N, -.95)], 1); d = down*(1-mn)[:, None]+back*mn[:, None]; d = np.where((hh[:, 2] > .04)[:, None] & (root[:, 1] > 1.52)[:, None], np.stack([np.sign(X)*.4, .25+0*X, -1+0*X], 1), d); ear = (root[:, 1] > 1.84) & (np.abs(X) > .06); d[ear] = (0, 1, -.1)
    d = d+.55*np.stack([wobble(root, 13, s) for s in (1, 2, 3)], 1)*np.array((1, .5, 1)); d = d-n*(d*n).sum(1, keepdims=True); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-6)[:, None]; lift = .42+.35*mn+.25*sh[t]; lift = np.where(k[t] > .4, .30, lift); dd = d+n*lift[:, None]+r.normal(size=(N, 3))*.13; dd /= np.linalg.norm(dd, axis=1)[:, None]
    ll = L[t]*r.uniform(.55, 1.2, N); return dict(hr=root.astype(np.float32), hd=dd.astype(np.float32), hn=n.astype(np.float32), hl=ll.astype(np.float32), ht=f[t].astype(np.int32), hb=B, hk=k[t].astype(np.float32), hs=np.clip((.22+.62*r.random(N)+.30*wobble(root, 7, 9))*q['dark'][f[t, 0]], 0, 1).astype(np.float32))

def butcher():
    J = human(sh=.330, arm=(.325, .295), out=34, hip=.165, y=dict(pelvis=.92, spine=1.02, chest=1.22, neck=1.47, head=1.56, sh=1.420, hip=.78, knee=.43, ankle=.09)); F = Fig(J); P = F.part; j = lambda n: J_(J, n)
    P('spine', lambda p: ell(p, (0, 1.00, .070), (.375, .340, .320))); P('pelvis', lambda p: ell(p, (0, .780, .040), (.390, .270, .310)), .08); P('chest', lambda p: ell(p, (0, 1.300, .005), (.335, .220, .225)), .08); P('chest', lambda p: ell(p, (0, 1.440, -.060), (.300, .150, .165)), .07); P('neck', lambda p: cap(p, (0, 1.46, -.02), (0, 1.62, .06), .165, .120), .06)
    for n, k in (('L', 1), ('R', -1)):
        P('chest', lambda p, k=k: ell(p, (k*.150, 1.285, .170), (.150, .105, .095), rot('z', k*.12)), .03); P('chest', lambda p, k=k: cap(p, (k*.09, 1.575, -.02), (k*.300, 1.470, -.02), .095, .095), .06); P('spine', lambda p, k=k: ell(p, (k*.290, .98, -.02), (.110, .150, .170)), .06)
        s, e, w = j('up'+n), j('lo'+n), j('hand'+n); M = axes(s, w); P('up'+n, lambda p, s=s, k=k: ell(p, s+V(k*.015, .005, 0), (.132, .130, .128)), .05); P('up'+n, lambda p, s=s, e=e: cap(p, s, e, .112, .090), .04); P('up'+n, lambda p, s=s, e=e, M=M: ell(p, s*.45+e*.55-M[:, 2]*.03+M[:, 0]*(-k)*.02, (.090, .125, .085), M), .03); P('lo'+n, lambda p, e=e, w=w: cap(p, e, w, .090, .060), .04); P('lo'+n, lambda p, e=e, w=w, M=M: ell(p, e*.68+w*.32+M[:, 0]*.01, (.095, .115, .085), M), .03); hand(F, n, w, M, 1.55, None, .75 if n == 'L' else 1.25, 1.10, 1.25)
        h, a, f = j('thigh'+n), j('shin'+n), j('foot'+n); P('thigh'+n, lambda p, h=h, a=a: cap(p, h, a, .165, .105), .05); P('shin'+n, lambda p, a=a, f=f: cap(p, a, f, .105, .070), .04); P('shin'+n, lambda p, a=a, f=f: ell(p, a*.65+f*.35+V(0, 0, -.03), (.095, .13, .085)), .03); P('foot'+n, lambda p, f=f, k=k: cap(p, f+V(0, -.035, -.03), f+V(k*.03, -.050, .15), .060, .048, (0, 1.4)), .03)
        for i in range(5): P('foot'+n, lambda p, f=f, k=k, i=i: ell(p, f+V(k*(.03+(i-2)*.030), -.058, .205-.008*abs(i-1)), (.017, .017, .026)), .008)
    head(F, 1.16, 1.25, (0, 1.665, .085)); P('head', lambda p: ell(p, (0, 1.585, .125), (.108, .070, .098)), .03)
    for k in (1, -1): P('head', lambda p, k=k: ell(p, (k*.070, 1.620, .130), (.045, .050, .050)), .02)
    bod = lambda p: smin(smin(ell(p, (0, 1.00, .070), (.375, .340, .320)), ell(p, (0, .780, .040), (.390, .270, .310)), .08), smin(ell(p, (0, 1.285, .06), (.33, .20, .215)), ell(p, (0, 1.36, .02), (.30, .16, .19)), .05), .08)
    F.layer('legs', trousers(F, J, .80, .17, .014, 4, 1.75), lambda p: dirt(np.repeat(rgb('#33302f')[None], len(p), 0), p, 24, .3, 9))
    def apron(p, b):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = bod(p)-.030; a = np.arctan2(x, z); R = .415+.10*(.76-y)+.014*np.sin(a*7+1)*ss(.75, .35, y)+.010*np.sin(a*15); sk = (np.sqrt((x/1.02)**2+((z-.045)/.86)**2)-R)*.85; sk = smax(sk, y-.78, .10); d = smin(d, sk, .09); d = d+.0045*wobble(p*V(1, .5, 1), 17, 6)+.0025*wobble(p, 52, 7)+.012*np.exp(-((y-1.20-.25*x*x)/.022)**2)*(z > 0)
        # the seams: a long one down the belly, a crooked torn one beside it
        s1 = np.exp(-((x-.020-.012*np.sin(y*14))/.0065)**2)*ss(.50, .54, y)*ss(.93, .89, y); xx = x-.050-.022*np.sin(y*38)-.012*np.sin(y*91); s2 = np.exp(-(xx/.010)**2)*ss(.92, .95, y)*ss(1.20, 1.16, y); st = np.exp(-(np.sin(y*150)/.35)**2)*(np.abs(xx) < .040)*ss(.92, .95, y)*ss(1.20, 1.16, y); d = d+.014*s1+.024*s2-.005*st
        d = smax(d, .285+.026*np.sin(a*5+.6)+.015*np.sin(a*13)-y, .008); top = smax(y-1.425, np.abs(x)-(.150+.62*np.maximum(1.425-y, 0)), .02); d = smax(d, top, .012); side = -(z+.02+.16*ss(1.05, .7, y)); return smax(d, side, .012)
    def leather(p):
        x, y, z = p.T; c = np.repeat(rgb('#6f4e3c')[None], len(p), 0); c = mix(c, rgb('#3f2a21'), ss(.0, .8, fbm(p, 7, 41))*.75); c = mix(c, rgb('#94705a'), ss(.15, .8, fbm(p, 12, 42))*.5); c = mix(c, rgb('#4a130e'), ss(.25, .7, fbm(p*V(1, .4, 1), 9, 43))*.55); c = mix(c, rgb('#2c1c16'), ss(.42, .29, y)*.5); xx = x-.050-.022*np.sin(y*38)-.012*np.sin(y*91); c = mix(c, rgb('#1c0d0a'), np.exp(-(xx/.012)**2)*ss(.92, .95, y)*ss(1.20, 1.16, y)*.95); c = mix(c, rgb('#1f120d'), np.exp(-((x-.020-.012*np.sin(y*14))/.008)**2)*ss(.50, .54, y)*ss(.93, .89, y)*.9); return c
    F.layer('apron', apron, leather)
    def straps(p, b):
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; d = smax(b-.017+.002*wobble(p, 60, 8), np.abs(np.abs(x)-.150-.03*(z < 0))-.034, .008); d = smax(d, 1.36-y-.75*(z < -.02), .01); return np.where(p[..., 1] > 1.72, 9., smax(d, .085-np.linalg.norm(p-V(0, 1.66, .085), axis=-1), .01))
    F.layer('strap', straps, lambda p: dirt(np.repeat(rgb('#3d3431')[None], len(p), 0), p, 44, .3, 30))
    def skin(p):
        n = fbm(p, 8, 45); c = np.repeat(rgb('#a5ab93')[None], len(p), 0); c = mix(c, rgb('#7f8a75'), ss(.0, .8, n)*.7); c = mix(c, rgb('#c2bba4'), ss(.1, .9, fbm(p, 5, 46))*.55); c = mix(c, rgb('#93695c'), ss(.3, .8, fbm(p, 13, 47))*.45); c = mix(c, rgb('#5a6150'), ss(.9, .98, 1-np.abs(wobble(p, 15, 48)))*.35); h = p-V(0, 1.665, .085)
        for n_ in 'LR': c = mix(c, rgb('#6b2b22'), np.exp(-(np.linalg.norm(p-(j('hand'+n_)+V(0, -.10, .02)), axis=1)/.14)**2)*.62)
        for k in (1, -1): c = mix(c, rgb('#15100e'), np.exp(-(((h[:, 0]-k*.037)/.030)**2+((h[:, 1]-.002)/.026)**2))*(h[:, 2] > .04)*.95)
        m = np.exp(-((h[:, 0]/.085)**4+((h[:, 1]+.075)/.038)**4))*(h[:, 2] > .02); c = mix(c, rgb('#4b3a34'), m*.85); c = mix(c, rgb('#170b09'), np.exp(-((h[:, 0]/.050)**4+((h[:, 1]+.081)/.013)**2))*(h[:, 2] > .02)*.95); return c
    q = F.build((-.86, -.02, -.44), (.86, 1.84, .56), .0105, skin, .036, ('apron',), lambda v: np.maximum(ss(-.150, -.085, np.abs(v[:, 0])-.33-(1.42-v[:, 1])*.6745), ss(1.25, 1.36, v[:, 1]))); crease(q, .5); return q
BEASTS = dict(wolf=wolf, butcher=butcher)
