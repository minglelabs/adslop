"""The worker and the customers: one thickset body, dressed twice. Bones: 0 hips, 1 chest, 2 head, 3/4 left upper arm / forearm, 5/6 right, 7/8 left thigh / shin, 9/10 right. Left is +x; they look to +z."""
from kit import *
from sdf import ell, cap, rbox, smin, smax, path, rot, ss
J = dict(hip=(0, .64, 0), waist=(0, .78, 0), neck=(0, 1.17, -.01), sh=(.275, 1.09, -.01), el=(.40, .86, -.005), wr=(.465, .645, .05), th=(.125, .62, 0), kn=(.15, .35, .015), an=(.155, .09, -.01))
m = lambda p: np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
def side(a, b): return lambda V: np.where(V[:, 0] > 0, a, b)
def blend(a, b, t): return lambda V: (a(V) if callable(a) else np.full(len(V), a), b(V) if callable(b) else np.full(len(V), b), np.clip(t(V), 0, 1))
def one(b): return lambda V: (b(V) if callable(b) else np.full(len(V), b), np.zeros(len(V), int), np.zeros(len(V)))
ARMU, ARMF, LEGT, LEGS = side(3, 5), side(4, 6), side(7, 9), side(8, 10)
def along(a, b, V):
    q = m(V); a, b = np.array(a), np.array(b); return ((q-a)@(b-a))/((b-a)@(b-a))
elbow = blend(ARMU, ARMF, lambda V: (along(J['sh'], J['el'], V)-.78)/.44)
knee = blend(LEGT, LEGS, lambda V: (.47-V[:, 1])/.22)
shoulder = lambda V: (np.where(V[:, 0] > 0, 3, 5), np.full(len(V), 1), np.clip(1-(np.abs(V[:, 0])-.17)/.15, 0, 1))
torso = lambda V: (np.full(len(V), 1), np.zeros(len(V), int), np.clip((.86-V[:, 1])/.2, 0, 1))
seat = lambda V: (np.zeros(len(V), int), LEGT(V), np.clip((.66-V[:, 1])/.12, 0, 1)*np.clip((np.abs(V[:, 0])-.02)/.07, 0, 1)*.85)
def trunk(p, out=0.):
    q = m(p); d = ell(p, (0, 1.02, .0), (.285, .2, .185)); d = smin(d, ell(p, (0, .84, .005), (.205, .17, .15)), .12); d = smin(d, ell(q, (.13, 1.045, .075), (.15, .115, .105)), .05)   # chest, belly, the two halves of the chest
    d = smin(d, cap(q, (0, 1.15, -.03), (.25, 1.1, -.015), .1, .105), .07); d = smin(d, ell(q, (.16, 1.0, -.08), (.14, .18, .1)), .06); return d-out
def sleeve(p): q = m(p); return smax(smin(cap(q, J['sh'], (.365, .925, -.005), .135, .118), ell(q, (.285, 1.1, -.01), (.14, .135, .14)), .05), -(.118-np.abs(0))*0+((q-np.array((.366, .925, 0), np.float32))@np.array((.5, -.866, 0), np.float32)), .02)
def arm(p): q = m(p); d = cap(q, (.30, 1.05, -.01), J['el'], .092, .085); d = smin(d, ell(q, (.35, .975, .02), (.088, .12, .09)), .03); d = smin(d, cap(q, J['el'], J['wr'], .088, .058), .05); return smin(d, ell(q, (.415, .80, .01), (.083, .11, .083)), .04)
def glove(p):
    q = m(p); d = cap(q, (.447, .705, .036), (.463, .655, .049), .073, .068); d = smin(d, rbox(q, (.478, .575, .068), (.052, .072, .062), .045), .03); d = smin(d, cap(q, (.45, .6, .12), (.452, .555, .15), .026, .022), .02)
    for i in range(4): d = smin(d, cap(q, (.49, .535, .025+i*.03), (.476, .49, .03+i*.03), .021, .018), .012)
    return d
def jeans(p):
    q = m(p); d = ell(p, (0, .66, -.005), (.2, .13, .15)); d = smin(d, cap(q, J['th'], J['kn'], .122, .1), .06); d = smin(d, ell(q, (.12, .60, -.05), (.115, .13, .12)), .05); d = smin(d, cap(q, J['kn'], (.158, .13, -.01), .1, .088), .04); return smax(d, p[..., 1]-.765, .02)
def boot(p):
    q = m(p); d = cap(q, (.158, .19, -.012), (.158, .09, -.012), .095, .09); d = smin(d, rbox(q, (.162, .062, .055), (.083, .06, .15), .055), .05); d = smin(d, ell(q, (.163, .075, .13), (.084, .078, .1)), .04); return smax(d, -p[..., 1]+.0, .01)
def head(p):
    q = m(p); d = ell(p, (0, 1.325, .012), (.118, .145, .135)); d = smin(d, rbox(p, (0, 1.245, .035), (.088, .062, .088), .05), .05); d = smin(d, cap(p, (0, 1.12, -.02), (0, 1.22, -.005), .1, .092), .05); d = smin(d, cap(p, (0, 1.335, .14), (0, 1.285, .163), .018, .026), .025); d = smin(d, ell(q, (.05, 1.362, .118), (.05, .018, .025)), .02); d = smin(d, ell(q, (.118, 1.31, -.005), (.02, .037, .028)), .01); return d
SKINC = '#f4b095'
def face(V):
    C = np.tile(rgb(SKINC), (len(V), 1)); beard = ss(1.315, 1.28, V[:, 1])*ss(-.02, .05, V[:, 2]+.35*(1.25-V[:, 1]))*ss(1.17, 1.2, V[:, 1]); mouth = ((np.abs(V[:, 0]) < .035) & (np.abs(V[:, 1]-1.262) < .012) & (V[:, 2] > .09))
    C = C+(rgb('#5c4a48')-C)*(beard*.5)[:, None]; C[mouth] = rgb('#8a4a42'); q = np.abs(V[:, 0]); eye = (np.hypot((q-.052)/1.25, V[:, 1]-1.338) < .017) & (V[:, 2] > .08); C[eye] = rgb('#2c2226'); brow = (np.abs(V[:, 1]-1.372) < .014) & (q > .012) & (q < .1) & (V[:, 2] > .07); C[brow] = rgb('#3a2c2c'); return C
def limb(c0, c1, a, b): return lambda V: mix_(c0, c1, np.clip((V[:, 1]-b)/(a-b), 0, 1))
def mix_(c0, c1, t): return rgb(c1)+(rgb(c0)-rgb(c1))*t[:, None]
def figure(worker, k=1.):
    n = lambda v: int(v*k); b = Body(); shirt, cuff = ('#3fa3f2', '#2f86d4') if worker else ('#fff6e8', '#ecdccb'); leather, dark = '#6a4437', '#4b2f2a'
    b.part(trunk, (-.45, .6, -.3), (.45, 1.35, .32), n(420), limb(shirt, mix(shirt, '#2a6fc0' if worker else '#dccbb9', .5), 1.1, .78), torso)
    b.part(sleeve, (-.56, .8, -.22), (.56, 1.32, .22), n(300), lambda V: mix_(shirt, cuff, np.clip((along(J['sh'], J['el'], V)+.1)/.85, 0, 1)), shoulder)
    b.part(arm, (-.6, .6, -.18), (.6, 1.2, .2), n(300), limb(SKINC, '#e59c80', 1.0, .7), elbow, mat=SKIN)
    b.part(glove, (-.62, .42, -.1), (.62, .82, .24), n(420), limb('#6b463a', dark, .74, .5), one(ARMF))
    b.part(jeans, (-.4, .02, -.28), (.4, .84, .28), n(440), (lambda V: np.where((V[:, 1] > .5)[:, None], mix_('#2f7fa8', '#2c62b8', np.clip((V[:, 1]-.5)/.2, 0, 1)), mix_('#2c62b8', '#1d3f94', np.clip((V[:, 1]-.15)/.35, 0, 1)))) if worker else limb('#456294', '#2f467a', .7, .15), lambda V: (lambda a, b_: tuple(np.where(V[:, 1] > .52, x, y) for x, y in zip(a, b_)))(seat(V), knee(V)))
    b.part(boot, (-.32, -.02, -.2), (.32, .33, .3), n(380), limb('#7a4c3e' if worker else '#3a2c30', '#573229' if worker else '#2a2026', .25, .02), one(LEGS))
    b.part(head, (-.2, 1.05, -.2), (.2, 1.5, .24), n(560), face, one(2), step=.014, mat=SKIN)
    if worker:
        dome = lambda p: smax(ell(p, (0, 1.365, -.005), (.146, .135, .165)), 1.362-p[..., 1]-.1*p[..., 2]*0, .015)
        brim = lambda p: smax(smax(np.abs(p[..., 1]-1.385+.5*(p[..., 2]-.1)+1.6*p[..., 0]**2)-.013, ell(p*np.array((1, .0, 1), np.float32), (0, 0, .12), (.128, 1, .15)), .01), .09-p[..., 2], .01)
        b.part(lambda p: smin(dome(p), ell(p, (0, 1.5, -.005), (.02, .012, .02)), .01), (-.2, 1.3, -.22), (.2, 1.55, .22), n(240), limb('#55b6fb', '#2a8be0', 1.5, 1.36), one(2), step=.014)
        b.part(brim, (-.18, 1.2, .06), (.18, 1.45, .3), n(130), '#2b86d8', one(2), step=.011)
        # the strap runs over one shoulder and round the waist, and the other way over the back
        def strap(p):
            d = np.abs(trunk(p, .012))-.016; a = (p[..., 0]*.72+(p[..., 1]-.985)*-.70); b2 = (p[..., 0]*.72+(p[..., 1]-.985)*.70); f = np.where(p[..., 2] > 0, np.abs(a), np.minimum(np.abs(a+.02), np.abs(b2)+.0))-.036; return smax(smax(d, f, .012), .74-p[..., 1], .01)
        b.part(strap, (-.42, .7, -.3), (.42, 1.3, .32), n(420), limb('#b06a42', '#8a4e32', 1.2, .8), torso, step=.016)
        belt = lambda p: smax(np.abs(ell(p*np.array((1, 0, 1), np.float32), (0, 0, 0), (.212, 1, .165)))-.02, np.abs(p[..., 1]-.752)-.034, .012); pouch = lambda p: rbox(p, (-.2, .69, .05), (.045, .065, .065), .02)
        b.part(lambda p: np.minimum(belt(p), pouch(p)), (-.3, .6, -.24), (.3, .82, .24), n(260), '#6b4030', one(0), step=.016)
    else:
        hair = lambda p: smax(smin(ell(p, (0, 1.375, -.018), (.136, .125, .15)), rbox(p, (0, 1.40, -.02), (.118, .07, .13), .06), .03), -(ell(p, (0, 1.30, .06), (.125, .125, .125))), .01)
        b.part(lambda p: smax(hair(p), 1.325-p[..., 1]+.25*np.maximum(p[..., 2], 0)+.0, .01), (-.2, 1.25, -.22), (.2, 1.55, .2), n(220), limb('#7d7680', '#56505a', 1.49, 1.33), one(2), step=.014)
    return b
def make():
    out = {}
    for name, w, k in (('worker', 1, 1.15), ('buyer', 0, .4)):
        P, N, C, F, A, B, W = figure(w, k).mesh(); sky = bake(P, N, floor=False, reach=.3, n=36); sky = .4+.6*sky; out[name] = (P, N, C, F, sky, A, B, W, dict(h=1.5))
    return out
