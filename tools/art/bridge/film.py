"""Renders every picture of the bridge's people, one file per frame:
  blender -b --factory-startup -P film.py -- <npz folder> <out folder> <sheet> [every n-th frame] [samples]
Sheets: gat, rifle, sword, ghost, crowd, side, halves, gun, wolf, butcher, prints. Next to the pictures it writes <sheet>.json: file -> [points per unit, where the figure's feet are in the picture]. pack.py makes the game's pictures of them."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
from monsters import *
a = args(); src, out, what = a[:3]; EVERY = int(a[3]) if len(a) > 3 else 1; s = reset(int(a[4]) if len(a) > 4 else 64); os.makedirs(out, exist_ok=True); BOOK = {}; count = 0
s.cycles.adaptive_threshold = .012; s.cycles_curves.shape = 'RIBBONS'
def take(name, tilt, w, h, px, up=0., right=0., yaw=0, go=None):
    """one picture w x h units around the point (right, up) on the figure; the feet are at the origin"""
    global count; count += 1
    if (count-1) % EVERY: return
    if go: go()
    t, y = math.radians(tilt), math.radians(yaw); at = (right*math.cos(y), up, -right*math.sin(y)); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type == 'CAMERA']; shot('%s/%s.png' % (out, name), tilt, round(w*px)/px, round(h*px)/px, px, at, yaw); BOOK[name] = [px, round(w*px)/2-right*px, round(h*px)/2+up*math.cos(t)*px]
def prune(o): [bpy.data.objects.remove(q) for q in o]
if what == 'gat':
    lights(); b = Body(src+'/man.npz'); b.dress(**smats()); q = kit(b); place(b.root, R('y', 180)); g = gatling(q); spin = [o for o in g.children if o.type == 'MESH'][:12]; home = [o.matrix_basis.copy() for o in spin]
    def turn(d):
        for o, m in zip(spin, home): o.matrix_basis = C@R('z', d)@CI@m
    for i in range(4): take('gat_f%d' % i, 36, 2.5, 2.5, 138, .86, .14, 0, lambda: (turn(i*37), stance(b, g, kick=(1, .45, .1, 0)[i])))
    for side, n in ((-1, 'l'), (1, 'r')):
        for i in range(10): take('gat_%s%d' % (n, i), 36, 2.5, 2.5, 138, .86, .14, 0, lambda: (turn(i*37), stance(b, g, side=side, u=i/10, kick=(i % 3)/3)))
if what == 'rifle':
    lights(); b = Body(src+'/man.npz'); b.dress(**smats()); q = kit(b); place(b.root, R('y', 180)); g = rifle(q)
    for i in range(12): take('rif_%d' % i, 35, 1.5, 2.3, 130, .92, 0, 0, lambda: rrun(b, g, i/12, (i % 3 == 0)*1.))
if what == 'sword':
    lights(); b = Body(src+'/man.npz'); b.dress(**smats()); kit(b); place(b.root, R('y', 180)); LOW = [o for n, o, _ in b.kits if n.startswith('shin')]; TOP = [o for n, o, _ in b.kits if not n.startswith('shin')]; blue = painted('suit2', .8, .22)
    def arms(y):
        """the arms point where the blade points: y = 0 away from the player, 90 to his left"""
        r = math.radians(y); c = N3((0, 1.23, 0))+ry(y*.62)@N3((0, 0, .46))+N3((math.sin(r)*.10, 0, math.cos(r)*.10)); d = N3((math.sin(r), 0, math.cos(r))); b.pose((0, -.02, 0), 0, (6, y*.16, 0), (5, y*.20, 0), (4, y*.26, 0), (-4, -y*.10, 0), (-4, -y*.12, 0), {'R': ('to', c+d*.05, (-.5, -1, -.2), (0, 0, 0)), 'L': ('to', c-d*.03, (.5, -1, -.2), (0, 0, 0))}); HAND[int(y)] = [round(float(v), 4) for v in (c+d*.10)]
    HAND = {}
    def legs(u): rrun(b, bone(), u)
    def cut(low):
        for o in LOW: o.hide_render = not low
        for o in TOP: o.hide_render = low
        x = half(b, low, 1.03); x.data.materials[-1] = b.me.materials[1]; return x
    for tilt, px in ((17, 165), (22, 135), (28, 108), (33, 94)):
        for i in range(8): X = []; take('leg_%d_%d' % (tilt, i), tilt, 1.2, 1.5, px, .50, 0, 0, lambda: (legs(i/8), X.append(cut(True)))); prune(X)
        for i in range(9): X = []; take('arm_%d_%d' % (tilt, i), tilt, 1.7, 1.5, px, 1.32, 0, 0, lambda: (arms(-120+30*i), X.append(cut(False)))); prune(X)
    BOOK['hand'] = HAND
if what == 'ghost':
    lights(); b = Body(src+'/man.npz'); b.dress(**smats()); kit(b); place(b.root, R('y', 180))
    for i in range(8):
        u = i/7; e = 1-(1-u)**2
        take('gho_%d' % i, 36, 2.3, 2.5, 110, .70, 0, 0, lambda: b.pose((0, -.72*e*e+.25*math.sin(math.pi*u), -.35*e), 0, (-6-80*e, 8*u, 5*u), (-12*(1-e), 0, 0), (-10*(1-e), 0, 4), (6, 0, 0), (14*e, 0, 0), {'L': ('dir', (.8, .1+.9*e, .55-.3*e), (.35, 1, .3)), 'R': ('dir', (-.8, .3+.6*e, .5-.2*e), (-.5, 1, .1))}, {'L': ('dir', (.25, -1+.5*math.sin(math.pi*u), .25+.75*(1-e)*u*2+.35*e), (.05, -1+.2*e, -.15+.3*e)), 'R': ('dir', (-.30, -1+.3*e, .05+.55*e), (-.05, -1, -.55*(1-e)))}))
if what in ('crowd', 'halves', 'side'):
    lights(); m = zmats()
    for i in range(6):
        b = Body(src+'/z%d.npz' % i); b.dress(**m)
        if what == 'crowd':
            place(b.root, R('y', 13))
            for tilt, px in ((15, 70), (24, 86), (34, 104)):
                for k in range(8): take('z_%d_%d_%d' % (tilt, i, k), tilt, 1.9, 2.5, px, .92, 0, 0, lambda: zrun(b, i, k/8+i*.13))
        elif what == 'side':
            # those who close in on the soldier from the side
            place(b.root, R('y', 62))
            for k in range(8): take('z_side_%d_%d' % (i, k), 28, 1.9, 2.5, 96, .92, 0, 0, lambda: zrun(b, i, k/8+i*.13))
        else:
            place(b.root, R('y', 8))
            for k in range(6): X = []; take('low_%d_%d' % (i, k), 31, 1.5, 2.1, 94, .55, 0, 0, lambda: (zstand(b, i, 0) if k == 0 else zdrop(b, i, k/5), X.append(half(b, True)))); prune(X)
            for k in range(2): X = []; take('top_%d_%d' % (i, k), 26, 2.1, 1.7, 94, 1.36, 0, 0, lambda: (zflail(b, i, k), X.append(half(b, False)))); prune(X)
        prune([b.o])
if what == 'wolf':
    lights(key=4.6, sky=.34, back=2.2, d=(-.62, -.80, -.62)); b = make_wolf(src); P = 215; TL = 21; Y = 3.4; e3 = lambda t: t*t*(3-2*t)
    for i in range(8): take('w_idle%d' % i, TL, 1.75, 2.35, P, 1.02, 0, Y, lambda: wolf_pose(b, math.sin(2*math.pi*i/8)))
    for i in range(10): take('w_howl%d' % i, TL, 1.75, 2.35, P, 1.02, 0, Y, lambda: wolf_pose(b, 0, e3((i+1)/10)))
    for i in range(10): take('w_open%d' % i, TL, 2.25, 2.35, P, 1.02, 0, Y, lambda: wolf_pose(b, 0, e3((i+1)/10), .85*e3((i+1)/10)))
    def leap(u):
        """crouch, spring up turning his back to the player, land on all his weight"""
        k = math.sin(math.pi*min(1, max(0, (u-.15)/.85))); c = max(0, 1-abs(u-.12)/.14)+max(0, 1-abs(u-.98)/.16); y = 176*e3(min(1, max(0, (u-.18)/.62)))
        b.pose((0, -.20*c, 0), y, (8+22*c, 0, 0), (8+8*c, 0, 0), (8, 0, 0), (0, 0, 0), (-10, 0, 0), {'L': ('dir', (.9, -.45+1.0*k, .35), (.35, -.1+1.0*k, .9)), 'R': ('dir', (-.9, -.45+1.1*k, .35), (-.35, -.1+1.1*k, .9))}, {'L': ('dir', (.22, -1+.5*k+.35*c, .30+.7*k+.55*c), (.05, -1+.1*k, -.35-.9*k-.7*c)), 'R': ('dir', (-.22, -1+.2*k+.35*c, .10-.2*k+.55*c), (-.05, -1+.2*k, -.30-.8*k-.7*c))}, {'jaw': ('head', (22, 0, 0))})
    for i in range(9): take('w_leap%d' % i, 20, 2.3, 2.7, P*.92, 1.0, 0, 0, lambda: leap(i/8))
    def rake(u):
        """his back to the player: one arm after the other comes over and down"""
        def arm(v): v %= 1; return e3(v/.35) if v < .35 else 1-e3((v-.35)/.18) if v < .53 else 0.
        l, r = arm(u), arm(u+.5); tw = 26*(l-r)
        b.pose((.05*(l-r), -.07, .06), 180, (12, tw*.4, 0), (10, tw*.5, 0), (10, tw*.6, 0), (-6, 0, 0), (-12, -tw*.8, 0), {n: ('dir', (q*(.55+.25*h), -.35+1.35*h, .75-.55*h), (q*(.05+.10*h), -.35+1.35*h, .95-.55*h), (0, 0, 0)) for n, q, h in (('L', 1, l), ('R', -1, r))}, {'L': ('to', (.27, .09, .18), (.5, 0, 1)), 'R': ('to', (-.24, .09, -.26), (-.5, 0, 1))}, {'jaw': ('head', (18, 0, 0))})
    for i in range(14): take('w_rake%d' % i, 20, 1.95, 2.75, P*.92, 1.10, 0, 0, lambda: rake(i/14))
    for i in range(8): take('w_won%d' % i, 20, 2.3, 2.45, P*.92, 1.06, 0, 0, lambda: (lambda h: b.pose((0, -.02, 0), 180-38*h, (3, 0, 0), (4-10*h, 0, 0), (4-12*h, 0, 0), (0-24*h, 0, 0), (0-32*h, 0, 0), {n: ('dir', (q*(.35+.55*h), -1+.25*h, .05), (q*(.10+.5*h), -1+.3*h, .30), (0, 0, 0)) for n, q in (('L', 1), ('R', -1))}, {'L': ('to', (.22, .09, .05), (.4, 0, 1)), 'R': ('to', (-.22, .09, -.05), (-.4, 0, 1))}, {'jaw': ('head', (26*h, 0, 0))}))(e3(i/7)))
if what == 'butcher':
    lights(key=4.2, sky=.40, back=1.8); b = make_butcher(src); Y = -4
    for tilt, px in ((14.5, 128), (19, 158), (25, 204), (29, 238)):
        for i in range(16): take('b_walk%d_%d' % (round(tilt), i), tilt, 1.75, 2.35, px, .92, 0, Y, lambda: butch_walk(b, i/16))
    for i in range(14): take('b_slam%d' % i, 30, 1.95, 3.1, 238, 1.12, 0, Y, lambda: butch_slam(b, i/13))
    def reel(u):
        """fighting the wolf: staggers back and forth, the free arm in front of his face"""
        s_, c_ = math.sin(2*math.pi*u), math.cos(2*math.pi*u); b.pose((.06*s_, -.03, -.05*c_), 0, (-4+6*c_, 9*s_, 5*s_), (-3+4*c_, 6*s_, 0), (-4, 9*s_, 0), (0, 0, 0), (-14-8*c_, 10*s_, 6*s_), {'L': ('dir', (.55, .15+.35*c_, .75), (-.45, .55, .55)), 'R': ('dir', (-.75, -.30-.75*c_, .45), (-.10, .10-.8*c_, .85))}, {'L': ('to', (.21, .09, .14), (.5, 0, 1)), 'R': ('to', (-.22, .09, -.14), (-.5, 0, 1))}); cleave(b, R('x', 60)@R('y', 40))
    for i in range(10): take('b_reel%d' % i, 19.5, 2.0, 2.5, 158, 1.0, 0, Y, lambda: reel(i/10))
    def fall(u):
        e = u*u*(3-2*u); b.pose((0, -.10*e, -.30*e), 0, (-4-78*e, 0, 5*e), (-6*(1-e), 0, 0), (-4, 0, 0), (6*e, 0, 0), (-16+20*e, 0, 0), {'L': ('dir', (1, .2+.5*e, .1), (.6, .5, .3)), 'R': ('dir', (-1, .1+.5*e, .1), (-.7, .4, .3))}, {'L': ('dir', (.25, -1+.2*e, .25+.5*e), (.05, -1, -.1)), 'R': ('dir', (-.25, -1+.3*e, .1+.7*e), (-.05, -1, -.2))}); cleave(b, R('x', 60)@R('y', 40))
    for i in range(10): take('b_fall%d' % i, 19.5, 2.4, 2.6, 158, .95, 0, Y, lambda: fall(i/9))
if what == 'gun':
    # the green rifle on its glowing pad, swinging a little to both sides
    lights(key=4.6, sky=.8, back=2.2); q = bone('q'); g = rifle({k: None for k in ('D', 'DM', 'M', 'OR', 'G')}); g.parent = q; G = [mat('g%d' % i, c, .35, .15, .6, emit=e) for i, (c, e) in enumerate((('#25c43a', '#0b5a14'), ('#168a28', '#063a0c'), ('#5cf06a', '#1c8a2a')))]
    for i, o in enumerate(g.children): o.data.materials.clear(); o.data.materials.append(G[(0, 0, 1, 0, 2, 1)[i % 6]])
    bpy.context.view_layer.update(); vs = [o.matrix_world@v.co for o in g.children for v in o.data.vertices]; lo = [min(v[k] for v in vs) for k in range(3)]; hi = [max(v[k] for v in vs) for k in range(3)]; print('rifle', lo, hi); mid = [(a_+b_)/2 for a_, b_ in zip(lo, hi)]; L_ = max(b_-a_ for a_, b_ in zip(lo, hi))
    for i in range(9): take('gun_%d' % i, 24, 1.3, .8, 230/L_, 0, 0, 0, lambda: place(q, R('z', 10)@R('y', 90+(i-4)*8)@S(1/L_)@T(-mid[0], -mid[2], mid[1])))
if what == 'prints':
    # the drawings on the two columns: hard light from one side, turned to ink by pack.py
    world('#ffffff', .10, .3); sun((-.75, -.55, -.62), 5.2, 3); sun((.9, -.2, -.3), 1.6, 5); b = make_wolf(src); take('p_wolf', 3, 1.7, 2.12, 520, 1.03, 0, 0, lambda: b.pose((0, 0, 0), 0, (0, 0, 0), (2, 0, 0), (3, 0, 0), (6, 0, 0), (4, 0, 0), {'L': ('dir', (.42, -1, .02), (.16, -1, .26), (4, 0, 6)), 'R': ('dir', (-.42, -1, .02), (-.16, -1, .26), (4, 0, -6))}, {'L': ('to', (.21, .09, .03), (.3, 0, 1)), 'R': ('to', (-.21, .09, .03), (-.3, 0, 1))}, {'jaw': ('head', (14, 0, 0))})); b.o.hide_render = b.fur.o.hide_render = True
    b = Body(src+'/man.npz'); b.dress(**smats()); q = kit(b); g = gatling(q); place(b.root, R('y', -14)); take('p_man', 6, 2.0, 2.0, 420, .84, 0, 0, lambda: stance(b, g))
json.dump(BOOK, open('%s/%s.json' % (out, what), 'w'))
