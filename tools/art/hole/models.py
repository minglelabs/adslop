"""The city of the hole game:  python3 tools/art/hole/models.py site/assets/hole   (needs `pip install bpy` for its ray casting; no Blender window)
Every model stands on y = 0 with its front to +z. A house is a pile of pieces (base, floors, roof) that the game stacks, so that it can come apart."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                                       # brings mathutils
from clay import *
W = 2.0; FL = 1.27                                               # a town house: width, one floor
SKIN = '#f2b48c'; GLASSC = ('#6fb0e6', '#a8daf6'); M = {}; AROUND = {}
SKY = 9                                                          # a large plain wall or roof: shade gathers on it only a little
BRIGHT = dict(wall=.7, fence=.7, magnet=.75, column=.35, tower=.45, round=.35, crown=.3, pot=.35)
def keep(name, c, **extra): M[name] = (c, extra)
def glass(c, x, y, z, w, h, face='z', cols=GLASSC, d=.0):
    """a pane on the +z or +x side, lighter towards one upper corner"""
    lo, hi = rgb(cols[0]), rgb(cols[1]); q = [(-w/2, 0), (w/2, 0), (w/2, h), (-w/2, h)]; C = np.array([lo, mix(lo, hi, .35), hi, mix(lo, hi, .6)])
    P = [(x+a, y+b, z+d) if face == 'z' else (x+d, y+b, z-a) if face == 'x' else (x-a, y+b, z-d) if face == 'z-' else (x-d, y+b, z+a) for a, b in q]; c.quad(P, C, GLASS)
def window(c, x, y, z, w, h, face='z', frame='#f4f0fb', t=.07, out=.05, cols=GLASSC):
    """a fat frame with a pane in it"""
    if face == 'z': c.box(x, y-t, z+out/2, w+2*t, h+2*t, out, frame, .03, skip=('z-',)); glass(c, x, y, z+out+.004, w, h, 'z', cols)
    elif face == 'x': c.box(x+out/2, y-t, z, out, h+2*t, w+2*t, frame, .03, skip=('x-',)); glass(c, x+out+.004, y, z, w, h, 'x', cols)
    elif face == 'x-': c.box(x-out/2, y-t, z, out, h+2*t, w+2*t, frame, .03, skip=('x+',)); glass(c, x-out-.004, y, z, w, h, 'x-', cols)
    else: c.box(x, y-t, z-out/2, w+2*t, h+2*t, out, frame, .03, skip=('z+',)); glass(c, x, y, z-out-.004, w, h, 'z-', cols)
def lid(c, y, w, d, col, up):
    """a floor or a roof; cut near its edge, so that the shade of a rim stays at the rim"""
    X = [-w/2, -w/2+min(.34, w*.2), w/2-min(.34, w*.2), w/2]; Z = [-d/2, -d/2+min(.34, d*.2), d/2-min(.34, d*.2), d/2]; V = [(x, y, z) for z in Z for x in X]; Q = [(i*4+j, i*4+4+j, i*4+5+j, i*4+1+j) for i in range(3) for j in range(3)]; c.faces(V, Q if up else [q[::-1] for q in Q], col, SKY, 10)
def walls(c, y, h, w, d, lo, hi, b=.05, cuts=(0, .1, .3, .7, .92, 1)):
    """four soft-edged walls, darker at the foot, cut across and near the corners so that shade can gather"""
    a, e = w/2, d/2; i, j = a-min(.42, a*.5), e-min(.42, e*.5); ring = [(-a+b, e), (-i, e), (i, e), (a-b, e), (a, e-b), (a, j), (a, -j), (a, -e+b), (a-b, -e), (i, -e), (-i, -e), (-a+b, -e), (-a, -e+b), (-a, -j), (-a, j), (-a, e-b)]; lo, hi = rgb(lo), rgb(hi); n = len(ring); R = [[(p[0], y+h*t, p[1]) for p in ring] for t in cuts]
    V = [p for r in R for p in r]; VC = np.array([lo+(hi-lo)*t for t in cuts for _ in ring]); Q = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(cuts)-1) for j in range(n)]; c.tinted(V, Q, VC, SKY, 50)
SIDES = (('z', 0, 1), ('x', 1, 0), ('z-', 0, -1), ('x-', -1, 0))
def on(face, u, w, d):                                           # a spot on a wall: u along it
    return dict(z=(u, d/2), x=(w/2, -u))[face] if face in ('z', 'x') else ((-u, -d/2) if face == 'z-' else (-w/2, u))
def awning(c, x, y, z, w, d, a, b, face='z', n=6):
    """a striped sunshade that hangs over a door or a shop window"""
    if face == 'x': c.push(x, 0, z, ry=math.pi/2); x = z = 0
    for i in range(n):
        u = x-w/2+w*i/n; v = u+w/n; k = a if i % 2 == 0 else b; h = .34*d/.45
        c.quad([(u, y-h, z+d), (v, y-h, z+d), (v, y, z), (u, y, z)], k); c.quad([(u, y-h-.1, z+d), (v, y-h-.1, z+d), (v, y-h, z+d), (u, y-h, z+d)], mix(rgb(k), rgb('#8a80c0'), .18)); c.quad([(v, y-h-.1, z+d-.002), (u, y-h-.1, z+d-.002), (u, y-.02, z), (v, y-.02, z)], mix(rgb(k), rgb('#4a4478'), .5))
    for sx in (-1, 1): u = x+sx*w/2; P = [(u, y-h, z+d), (u, y, z), (u, y-h-.1, z+d)]; c.quad(P if sx < 0 else P[::-1], mix(rgb(a), rgb('#6a60a0'), .3))
    if face == 'x': c.pop()
def quoins(c, h, w, d, col):
    for sx in (-1, 1):
        for sz in (-1, 1):
            for i in range(5): k = .34 if i % 2 else .24; c.box(sx*(w/2-k/2+.025), h*(i+.06)/5, sz*(d/2-k/2+.025), k, h/5*.86, k, mix(rgb(col), rgb('#ffffff'), .12*(i % 2)), .03, skip=('y-', 'x-' if sx > 0 else 'x+', 'z-' if sz > 0 else 'z+'))
# ---- town houses
def house(k, wall, band, base, rim, top, kind, trim=None, shop=None, glasses=GLASSC):
    lo, hi = mix(wall, '#6a4a9a', .12), mix(wall, '#ffffff', .05)
    b = Clay(); H = 1.35; walls(b, 0, H, W, W, mix(base, '#201838', .25), mix(base, '#ffffff', .06)); b.box(0, H-.13, 0, W+.12, .16, W+.12, band, .04, skip=()); b.box(0, 0, 0, W+.07, .12, W+.07, mix(base, '#9a90c0', .35), .03)
    if kind == 'step':                                           # a dark shop floor with a stoop
        window(b, -.45, .42, W/2, .5, .55, 'z', mix(base, '#8fa0d0', .35)); b.box(.45, 0, W/2+.01, .52, .98, .05, '#2b2440', .02); glass(b, .45, .32, W/2+.04, .34, .55, 'z', ('#5a86b8', '#8fc0e0')); awning(b, .45, 1.2, W/2, .74, .42, '#ffc766', '#fff3dc')
        for i in range(3): b.box(.45, 0, W/2+.14+.15*(2-i), .6, .09*(i+1), .16, '#a7a3d2', .02)
        for sx in (-1, 1): b.tube([(.45+sx*.32, .1, W/2+.52), (.45+sx*.32, .42, W/2+.5), (.45+sx*.32, .62, W/2+.08)], .03, '#6f6aa6', 5)
        window(b, 0, .42, -W/2, 1.1, .5, 'z-', mix(base, '#8fa0d0', .35))
    elif kind == 'shop':                                         # an awning over a shop door with round pillars
        b.box(0, H-.3, 0, W+.07, .2, W+.07, '#f3cdb8', .03, skip=()); glass(b, -.5, .25, W/2+.03, .6, .62); glass(b, .22, .25, W/2+.03, .5, .62); b.box(-.1, 0, W/2+.03, .28, .88, .05, '#a33a48', .02); awning(b, -.15, 1.06, W/2, 1.3, .44, '#6fa4ec', '#a9cdf8', n=6)
        for sx in (-1, 1): b.lathe(sx*.93, 0, W/2+.0, [(.13, 0), (.13, .1), (.09, .14), (.09, .95), (.13, 1.02), (.13, 1.1)], '#f6c3ac', 8)
        b.box(W/2+.05, .55, .1, .1, .34, .34, '#5d8ec0', .05); window(b, 0, .35, -W/2, 1.1, .5, 'z-', '#ffd0c0')
    else:                                                        # an old front with tall dark windows
        for u in (-.62, 0, .62): window(b, u, .2 if u else .06, W/2, .36, .8 if u else .96, 'z', mix(base, '#9fb4d0', .28), .05, .04, ('#5b93c4', '#8cc2ea'))
        for u in (-.95, -.32, .32, .95): b.box(u, 0, W/2+.03, .11, H, .08, mix(base, '#9fb4d0', .2), .02); b.box(-u, 0, -W/2-.03, .11, H, .08, mix(base, '#9fb4d0', .2), .02)
    m = Clay(); walls(m, 0, FL, W, W, lo, hi)
    if kind == 'old': quoins(m, FL, W, W, trim); m.box(0, FL-.1, 0, W+.1, .1, W+.1, mix(trim, wall, .35), .03, skip=())
    else: m.box(0, FL-.15, 0, W+.1, .17, W+.1, band, .05, skip=())
    for f in ('z', 'z-'):
        if kind == 'step': x, z = on(f, 0, W, W); window(m, x, .32, z, 1.12, .58, f, mix(wall, '#b8d4f4', .5), .05, .03, glasses)
        else:
            for u in (-.46, .46): x, z = on(f, u, W, W); window(m, x, .3, z, .44, .6, f, '#fff3e6' if kind == 'old' else '#f6f2ff', .075, .06)
    if kind == 'shop':                                           # a tall sign down one side
        m.box(W/2+.1, .28, .62, .1, .3, .3, '#5d8ec0', .05); m.box(W/2+.16, .0, -.25, .16, FL, .62, '#f2a04c', .05, skip=('y-', 'y+')); m.box(W/2+.245, .0, -.25, .02, FL, .5, '#f7b766', .01, skip=('y-', 'y+'))
        for v, z_, t_ in ((.2, -.25, .36), (.5, -.37, .1), (.5, -.13, .1), (.84, -.25, .36)): m.box(W/2+.262, v, z_, .02, .14 if t_ > .2 else .3, t_, '#e0483c', .01)
    lid(m, 0, W-.04, W-.04, '#c9a07a', False); lid(m, FL+.008, W-.04, W-.04, '#b08a78', True)
    r = Clay(); lid(r, 0, W-.04, W-.04, '#c9a07a', False)
    if kind == 'step':                                           # a stepped hat
        r.box(0, -.06, 0, W+.18, .26, W+.18, mix(rim, '#3050a0', .25), .06, skip=()); r.box(0, .2, 0, W+.06, .42, W+.06, rim, .07, top=(.74, .74), shade=(mix(rim, '#3a50b0', .2), mix(rim, '#ffffff', .18))); r.box(0, .6, 0, 1.0, .2, 1.0, mix(rim, '#ffffff', .2), .05, top=(.9, .9)); r.box(0, .78, 0, .56, .15, .56, mix(rim, '#ffffff', .42), .04)
    else:                                                        # a flat roof with a fat rim
        t = .2; y0 = -.05; h = .4
        for sx in (-1, 1): r.box(sx*(W/2+.03-t/2+.05), y0, 0, t, h, W+.16, rim, .06, skip=()); r.box(0, y0, sx*(W/2+.03-t/2+.05), W+.16, h, t, rim, .06, skip=())
        lid(r, .12, W-.1, W-.1, top, True)
        if kind == 'shop':
            for px, pz, ph in ((.25, -.45, .62), (.6, -.2, .46)): r.box(px, .12, pz, .26, ph, .26, '#e9a79a', .03); r.box(px, .12+ph*.5, pz, .32, .08, .32, '#8d86ba', .02); r.box(px, .12+ph, pz, .34, .1, .34, '#9a94c8', .03)
        elif trim != '#ffe6c4':
            for i in range(3): r.box(-.42+.3*i, .12, -.48, .26, .26, .42, '#bfd4e6', .05)
    hh = .9 if kind == 'step' else .35
    keep(k+'_b', b, h=H, w=W, d=W); keep(k+'_m', m, h=FL, w=W, d=W); keep(k+'_t', r, h=hh, w=W, d=W); AROUND[k+'_b'] = [(m, H)]; AROUND[k+'_m'] = [(m, FL), (m, -FL)]; AROUND[k+'_t'] = [(m, -FL)]
house('red', '#ee6a6c', '#df5458', '#cf5560', '#ff7b7b', '#cfc9e2', 'shop')
house('blue', '#869dca', '#5c79bd', '#453e5e', '#5b97ea', '#8cc6ff', 'step')
house('violet', '#8a63be', '#6b49a6', '#3c3054', '#6047ba', '#8a72e0', 'step', glasses=('#7ab4e0', '#aee0f4'))
house('pink', '#ea5f7e', '#d2506e', '#474a66', '#ffe0cc', '#f6cdec', 'old', trim='#ffc9c6')
house('cream', '#eba866', '#d08f52', '#2d5a46', '#ffead0', '#cdb6f2', 'old', trim='#ffe6c4')
# ---- the brick house with a water tank
def tank():
    w = 3.0; d = 3.0; b = Clay(); H = 1.82; walls(b, 0, H, w, d, '#22566f', '#3a7f99'); b.box(0, 0, 0, w+.14, .22, w+.14, '#2b5f7a', .05); b.box(0, H-.2, 0, w+.16, .24, w+.16, '#3f86a0', .06, skip=())
    for sx in (-1, 1):
        for sz in (-1, 1): b.lathe(sx*(w/2-.02), .2, sz*(d/2-.02), [(.15, 0), (.15, .12), (.1, .18), (.1, H-.5), (.15, H-.42)], '#4a93ad', 8)
    for f in ('z', 'x', 'z-', 'x-'):
        x, z = on(f, 0, w, d); window(b, x, .45, z, 1.5, .8, f, '#2b617a', .06, .03, ('#3b7590', '#5fa3b8'))
    m = Clay(); h = 1.95; walls(m, 0, h, w, d, '#d76f45', '#f08a58')
    for f in ('z', 'x', 'z-', 'x-'):
        for u in (-.72, .72):
            for v in (.18, 1.05):
                x, z = on(f, u, w, d); window(m, x, v, z, .3, .48, f, '#ffdba6', .08, .07, ('#4f8fd0', '#86bdf0'))
                if f == 'z': m.lathe(x, v+.48, z+.035, [(.23, -.035), (.23, .035)], '#ffdba6', 10, sz=.2)
    for sx in (-1, 1): m.box(sx*(w/2-.04), 0, d/2-.04, .18, h, .18, '#e57f50', .05, skip=('y-', 'y+')); m.box(sx*(w/2-.04), 0, -d/2+.04, .18, h, .18, '#e57f50', .05, skip=('y-', 'y+'))
    lid(m, 0, w-.1, d-.1, '#c9a07a', False); lid(m, h+.008, w-.1, d-.1, '#b08a78', True)
    r = Clay(); lid(r, 0, w-.1, d-.1, '#c9a07a', False); t = .22
    for sx in (-1, 1): r.box(sx*(w/2-.02), -.05, 0, t, .46, d+.18, '#f0aa78', .07, skip=()); r.box(0, -.05, sx*(d/2-.02), w+.18, .46, t, '#f0aa78', .07, skip=())
    lid(r, .1, w-.2, d-.2, '#2f6796', True)
    r.box(-.5, .1, .1, 1.0, .55, 1.0, '#c25f48', .04, top=(.9, .9)); r.box(-.5, .62, .1, 1.12, .12, 1.12, '#e0846a', .04, skip=())
    r.lathe(-.5, .74, .1, [(.56, 0), (.57, .1), (.55, .14), (.55, .8), (.6, .86), (.6, .92), (.34, 1.12), (0, 1.26)], ['#4a7cc4', '#5b90d8', '#4f84cc', '#5f97e0', '#6aa4ea', '#7db6f6', '#8ac2fc', '#96ccff'], 14)
    for i in range(2): r.box(.75, .1, -.7+.62*i, .5, .14, .44, '#dfe6f2', .04); [r.box(.75, .2, -.84+.62*i+.1*j, .38, .05, .05, '#56749a', .01) for j in range(3)]
    keep('tank_b', b, h=H, w=w, d=d); keep('tank_m', m, h=h, w=w, d=d); keep('tank_t', r, h=.5, w=w, d=d); AROUND['tank_b'] = [(m, H)]; AROUND['tank_m'] = [(b, -H), (r, h)]; AROUND['tank_t'] = [(m, -h)]
tank()
# ---- offices
def office(k, w, wall, rim, top, base, panes, hat, nw=4, fl=1.05, door='#4a3850'):
    b = Clay(); H = 1.5; walls(b, 0, H, w, w, mix(base, '#181028', .3), base); b.box(0, 0, 0, w+.16, .2, w+.16, mix(base, '#a090b0', .2), .05); b.box(0, H-.16, 0, w+.2, .22, w+.2, mix(base, '#c0a8b0', .22), .06, skip=())
    for f in ('z', 'x', 'z-', 'x-'):
        for u in np.linspace(-w*.33, w*.33, 3):
            if f == 'z' and abs(u) < .1: continue
            x, z = on(f, u, w, w); window(b, x, .42, z, w*.2, .74, f, mix(base, '#a090a8', .25), .06, .05, ('#4a6f9a', '#7fb0d2'))
    b.box(0, 0, w/2+.05, .8, 1.15, .14, mix(base, '#c0a8b0', .3), .05); b.box(0, 0, w/2+.13, .5, .95, .03, door, .02); [b.box(0, 0, w/2+.2+.14*(2-i), .8, .09*(i+1), .16, mix(base, '#c8b8c8', .5), .02) for i in range(3)]
    m = Clay(); walls(m, 0, fl, w, w, mix(wall, '#7a5a9a', .1), mix(wall, '#ffffff', .03), cuts=(0, .5, 1))
    for f in ('z', 'x', 'z-', 'x-'):
        for i, u in enumerate(np.linspace(-w*.36, w*.36, nw)): x, z = on(f, u, w, w); window(m, x, .24, z, w*.115, .55, f, mix(wall, '#50304a', .18), .045, .025, panes)
    lid(m, 0, w-.1, w-.1, '#c9a07a', False); lid(m, fl+.008, w-.1, w-.1, '#b08a78', True)
    r = Clay(); t = .24; lid(r, 0, w-.1, w-.1, '#c9a07a', False)
    for sx in (-1, 1): r.box(sx*(w/2), -.08, 0, t, .5, w+.24, rim, .07, skip=()); r.box(0, -.08, sx*(w/2), w+.24, .5, t, rim, .07, skip=())
    lid(r, .1, w-.16, w-.16, top, True); r.box(-.1, .1, -.2, 1.2, .62, 1.1, hat, .06, top=(.96, .96)); r.box(-.1, .72, -.2, .5, .06, .5, mix(hat, '#ffffff', .4), .03)
    r.box(.1, .1, .36, .24, .42, .04, '#6a3c3c', .01)
    for i in range(3): r.box(w*.3, .1, -w*.28+.34*i, .62, .2, .26, '#bfe2ea', .06); r.box(-w*.33, .1, w*.1+.3*i, .3, .18, .22, '#bfe2ea', .05)
    keep(k+'_b', b, h=H, w=w, d=w); keep(k+'_m', m, h=fl, w=w, d=w); keep(k+'_t', r, h=.5, w=w, d=w); AROUND[k+'_b'] = [(m, H)]; AROUND[k+'_m'] = [(m, fl), (m, -fl)]; AROUND[k+'_t'] = [(m, -fl)]
office('tan', 3.3, '#e2a274', '#f4b488', '#8f8a9c', '#70403f', ('#6d3f3c', '#8c5850'), '#f6c6c0')
office('gray', 3.3, '#cbb5b2', '#d2b4a8', '#8f7e96', '#544a58', ('#5b92d2', '#8cc2f0'), '#f1eef4')
def slab():                                                      # the low dark office with orange roofs
    w = 2.9; b = Clay(); H = 1.5
    for lv in range(2):
        y = lv*.75; walls(b, y, .75, w, w, '#3b3a50', '#55546e', cuts=(0, .5, 1)); b.box(0, y+.62, 0, w+.08, .13, w+.08, '#3a384e', .03, skip=())
        for f in ('z', 'x', 'z-', 'x-'):
            for u in np.linspace(-w*.36, w*.36, 4): x, z = on(f, u, w, w); window(b, x, y+.14, z, .46, .4, f, '#6c7690', .03, .02, ('#8fc0dc', '#c4e6f2'))
    lid(b, 0, w-.1, w-.1, '#c9a07a', False); lid(b, H, w-.1, w-.1, '#8a7c88', True)
    r = Clay(); lid(r, 0, w-.1, w-.1, '#c9a07a', False)
    for sx in (-1, 1): r.box(sx*w/2, -.05, 0, .22, .42, w+.22, '#f0945c', .06, skip=()); r.box(0, -.05, sx*w/2, w+.22, .42, .22, '#f0945c', .06, skip=())
    lid(r, .1, w-.14, w-.14, '#f6b083', True); r.box(.3, .1, -.3, .9, .42, .7, '#f4f2f8', .05); [r.box(-.6+.26*i, .1, .5, .22, .26, .5, '#a9a4cc', .04) for i in range(3)]
    keep('slab_b', b, h=H, w=w, d=w); keep('slab_t', r, h=.5, w=w, d=w); AROUND['slab_b'] = [(r, H)]; AROUND['slab_t'] = [(b, -H)]
slab()
# ---- glass towers
def skin(c, pts, y, h, lo, hi, line, n):
    """a wall of tall panes: every pane has its own blue"""
    R = np.random.RandomState(n); k = len(pts); lo, hi = rgb(lo), rgb(hi); cuts = (0, .22, .5, .78, 1)
    for i in range(k):
        a, e = np.array(pts[i], float), np.array(pts[(i+1) % k], float); u = R.rand()*.16-.06; nx, nz = (e-a)[1], -(e-a)[0]; l = math.hypot(nx, nz); nrm = np.array([-nx/l, 0, -nz/l]) if (nx*a[0]+nz*a[1]) < 0 else np.array([nx/l, 0, nz/l])
        for t0, t1 in zip(cuts, cuts[1:]):
            P = np.array([(a[0], y+h*t0, a[1]), (e[0], y+h*t0, e[1]), (e[0], y+h*t1, e[1]), (a[0], y+h*t1, a[1])]); C = np.clip([lo+(hi-lo)*(t0+u), lo+(hi-lo)*(t0+u+.05), lo+(hi-lo)*(t1+u+.05), lo+(hi-lo)*(t1+u)], 0, 1)
            T = np.array([(0, 1, 2), (0, 2, 3)]); c.add(P[T], np.broadcast_to(nrm, (2, 3, 3)), C[T], GLASS)
def tower():
    w = 3.7; b = Clay(); H = 1.15; walls(b, 0, H, w-.1, w-.1, '#3c3b56', '#57557a', cuts=(0, .5, 1)); b.box(0, 0, 0, w+.2, .1, w+.2, '#a79dcc', .03); b.box(0, H-.16, 0, w+.16, .24, w+.16, '#5d5f8e', .06, skip=())
    for f in ('z', 'x', 'z-', 'x-'):
        for u in np.linspace(-w*.4, w*.4, 6): x, z = on(f, u, w-.1, w-.1); window(b, x, .46, z, .42, .44, f, '#4a4a68', .04, .03, ('#9ccde8', '#cdeaf4'))
        x, z = on(f, 0, w-.1, w-.1)
        if f in ('z', 'x'):
            for s_ in (-1, 1): x, z = on(f, s_*(w/2-.1), w-.1, w-.1); b.box(x, 0, z, .22, H, .22, '#4d4c6c', .04)
    b.box(.3, .72, w/2+.34, 1.5, .1, .62, '#eef2f8', .04, skip=()); b.box(.3, .8, w/2+.34, 1.36, .1, .5, '#b9c4d8', .03, skip=())
    h = 6.3; a = w/2-.04; n = 9; side = [(-a+2*a*i/n, a) for i in range(n)]+[(a, a-2*a*i/n) for i in range(n)]+[(a-2*a*i/n, -a) for i in range(n)]+[(-a, -a+2*a*i/n) for i in range(n)]
    m = Clay(); skin(m, side, 0, h, '#4a86da', '#78b2f6', None, 3)
    for sx in (-1, 1):
        for sz in (-1, 1): m.box(sx*(a-.02), 0, sz*(a-.02), .14, h, .14, '#8d90e2', .04, skip=('y-', 'y+'))
    for f in ('z', 'x', 'z-', 'x-'):
        for i in range(1, n): u = -a+2*a*i/n; x, z = on(f, u, 2*a, 2*a); m.box(x, 0, z, .035, h, .035, '#2f5fc0', .01, skip=('y-', 'y+'))
    m.box(0, h-.22, 0, w+.14, .26, w+.14, '#7d86d2', .06, skip=()); lid(m, 0, w-.1, w-.1, '#3560b4', False); lid(m, h+.008, w-.1, w-.1, '#8480c0', True)
    r = Clay(); lid(r, 0, w-.1, w-.1, '#3560b4', False)
    for sx in (-1, 1): r.box(sx*(w/2), -.06, 0, .26, .5, w+.26, '#68659a', .06, skip=()); r.box(0, -.06, sx*(w/2), w+.26, .5, .26, '#68659a', .06, skip=())
    lid(r, .12, w-.2, w-.2, '#8a84c8', True); r.box(-.35, .12, -.5, 1.9, .95, 1.5, '#e0757e', .05, top=(1, 1)); r.box(-.35, 1.05, -.5, 1.96, .1, 1.56, '#f09aa0', .03); r.box(-.1, .12, .27, .4, .7, .04, '#1f5660', .01)
    r.tube([(.3, .28, 1.15), (.5, .28, 1.15), (1.5, .28, 1.15)], .15, '#a6abc8', 7); [r.box(.95, .5, -.9+.5*i, .1, .42, .42, '#c6cbe0', .04) for i in range(2)]
    keep('tower_b', b, h=H, w=w, d=w); keep('tower_m', m, h=h, w=w, d=w); keep('tower_t', r, h=.5, w=w, d=w); AROUND['tower_b'] = [(m, H)]; AROUND['tower_t'] = [(m, -h)]; AROUND['tower_m'] = []
    # the round one
    R_ = 2.05; N_ = 28; b = Clay(); H = 1.15
    b.lathe(0, 0, 0, [(R_+.28, 0), (R_+.28, .12), (R_+.1, .16), (R_+.1, .72), (R_+.3, .8), (R_+.34, .94), (R_+.24, 1.08), (R_+.04, 1.15)], ['#a79dcc', '#b3a9d8', '#54507a', '#5f5a88', '#8b7cc6', '#9b8cd6', '#8b7cc6', '#7a6cb4'], N_)
    for i in range(0, N_, 2): a = 2*math.pi*i/N_; b.push(math.sin(a)*(R_+.1), 0, math.cos(a)*(R_+.1), ry=a); window(b, 0, .28, 0, .3, .36, 'z', '#5a5684', .03, .02, ('#a4d2ec', '#d4eef6')); b.pop()
    b.push(0, 0, R_+.1); b.box(0, 0, .12, .9, .86, .3, '#8b7cc6', .06); [glass(b, -.28+.19*i, .14, .28, .15, .56, 'z', ('#ffd37a', '#ffe9b4')) for i in range(4)]; b.pop()
    m = Clay(); h = 2.9; N2 = 32; skin(m, [(math.sin(2*math.pi*i/N2)*R_, math.cos(2*math.pi*i/N2)*R_) for i in range(N2)], 0, h, '#3566cc', '#5f9cf2', None, 5)
    m.lathe(0, h-.16, 0, [(R_, 0), (R_+.12, .03), (R_+.14, .1), (R_+.12, .17), (R_, .2)], '#56548a', N_, cap=False); m.lathe(0, 0, 0, [(R_-.05, 0), (0, 0)], '#3560b4', N_, cap=False); m.lathe(0, h, 0, [(R_-.05, 0), (0, 0)], '#8480c0', N_, cap=False)
    # round panes get round normals
    for i in range(len(m.P)):
        if m.F[i][0] == GLASS: q = m.P[i].copy(); q[:, 1] = 0; m.N[i] = q/np.linalg.norm(q, axis=1, keepdims=True)
    r = Clay(); r.lathe(0, 0, 0, [(R_+.02, -.05), (R_+.16, 0), (R_+.16, .34), (R_-.06, .36), (R_-.1, .12), (0, .12)], ['#56548a', '#5d5b92', '#6d6ba4', '#6d6ba4', '#7f7ec4', '#8f90dc'], N_, cap=False)
    r.lathe(0, .12, 0, [(1.15, 0), (1.15, .12), (1.05, .16), (0, .16)], ['#59608a', '#6a7298', '#7d86a8', '#8a93b4'], 8, cap=False); r.lathe(0, .285, 0, [(.86, 0), (.72, .002)], '#eef2fa', 20, cap=False)
    for x, z, w_, d_ in ((-.2, 0, .12, .62), (.2, 0, .12, .62), (0, 0, .4, .12)): r.quad([(x-w_/2, .292, z+d_/2), (x+w_/2, .292, z+d_/2), (x+w_/2, .292, z-d_/2), (x-w_/2, .292, z-d_/2)], '#eef2fa')
    keep('round_b', b, h=H, w=2*R_, d=2*R_); keep('round_m', m, h=h, w=2*R_, d=2*R_); keep('round_t', r, h=.4, w=2*R_, d=2*R_); AROUND['round_b'] = [(m, H)]; AROUND['round_t'] = [(m, -h)]; AROUND['round_m'] = []
tower()
# ---- the old cream tower with a silver crown and bird heads, the biggest thing in town
def crown():
    G = ('#1c5ecb', '#4a94ee'); CR = '#ffe2c6'; CD = '#f0c8a8'
    def tier(c, y, w, h, nw, rows, cut=.3):
        """a block with rounded corners, tall blue panes between cream ribs"""
        a = w/2; k = cut*w*.5; ring = []
        for cx, cz, a0 in ((a-k, a-k, 0), (a-k, -a+k, 90), (-a+k, -a+k, 180), (-a+k, a-k, 270)):
            for t in range(4): q = math.radians(a0+t*30); ring.append((cx+math.sin(q)*k, cz+math.cos(q)*k))
        c.loft([[(p[0], y, p[1]) for p in ring], [(p[0], y+h, p[1]) for p in ring]], mix(CD, CR, .5), PLAIN, 60); rh = h/rows
        for j in range(rows):
            for f in ('z', 'x', 'z-', 'x-'):
                for u in np.linspace(-(a-k)*.72, (a-k)*.72, nw): x, z = on(f, u, w, w); glass(c, x+(.012 if f == 'x' else -.012 if f == 'x-' else 0), y+rh*(j+.14), z+(.012 if f == 'z' else -.012 if f == 'z-' else 0), (a-k)*1.44/nw*.74, rh*.72, f, G)
            for q in range(4):                                   # round panes at the corners
                i0 = q*4; P = [np.array(ring[i0+t]) for t in range(4)]
                for t in range(3):
                    A, B = P[t], P[t+1]; o = (A+B)/2; o = o/np.linalg.norm(o)*.014; yy = y+rh*(j+.14); c.quad([(A[0]+o[0], yy, A[1]+o[1]), (B[0]+o[0], yy, B[1]+o[1]), (B[0]+o[0], yy+rh*.72, B[1]+o[1]), (A[0]+o[0], yy+rh*.72, A[1]+o[1])], np.array([rgb(G[0]), mix(*G, .3), rgb(G[1]), mix(*G, .7)]), GLASS)
            big = [[(p[0]*s_, y+rh*(j+1)+e, p[1]*s_) for p in ring] for s_, e in ((1.0, -.12), (1.035, -.09), (1.035, .04), (1.0, .07))]; c.loft(big, CR, PLAIN, 60, (False, False))
        c.loft([[(p[0]*.985, y+h+.0, p[1]*.985) for p in ring], [(p[0]*.95, y+h+.001, p[1]*.95) for p in ring]], '#b5503c', PLAIN, 60)
    def bird(c, x, y, z, ry):
        c.push(x, y, z, ry=ry); c.loft([[(math.sin(t)*r*1.0+0, v+math.cos(t)*r, d) for t in np.linspace(0, 2*math.pi, 8, endpoint=False)] for d, r, v in ((-.1, .26, 0), (.3, .24, .02), (.62, .2, .08), (.86, .2, .1), (1.02, .13, .06), (1.24, .05, -.08))][::-1], '#bcd2dc', PLAIN, 60); [c.box(s_*.12, .16, .72, .1, .1, .22, '#dcebf0', .03, skip=()) for s_ in (-1, 1)]; c.pop()
    b = Clay(); walls(b, 0, 1.4, 5.0, 5.0, '#2c3a6a', '#3f5590', cuts=(0, .5, 1)); b.box(0, 0, 0, 5.3, .2, 5.3, '#a79dcc', .04); b.box(0, 1.25, 0, 5.24, .26, 5.24, CR, .08, skip=())
    for f in ('z', 'x', 'z-', 'x-'):
        for u in np.linspace(-1.9, 1.9, 5): x, z = on(f, u, 5, 5); window(b, x, .3, z, .58, .78, f, CR, .07, .06, ('#3a78c8', '#86c0f0'))
    lo = Clay(); tier(lo, 0, 5.0, 2.6, 5, 2, .25); tier(lo, 2.6, 4.3, 1.5, 4, 1, .3); 
    for q in range(4): a = math.pi/4+q*math.pi/2; bird(lo, math.sin(a)*2.5, 3.25, math.cos(a)*2.5, a)
    lid(lo, 0, 4.6, 4.6, '#c9a07a', False)
    md = Clay(); tier(md, 0, 3.3, 3.9, 3, 3, .32); lid(md, 0, 3.0, 3.0, '#c9a07a', False)
    hi = Clay(); tier(hi, 0, 3.3, 2.6, 3, 2, .32); lid(hi, 0, 3.0, 3.0, '#c9a07a', False)
    for q in range(4): a = math.pi/4+q*math.pi/2; bird(hi, math.sin(a)*1.7, 2.45, math.cos(a)*1.7, a)
    t = Clay(); lid(t, 0, 2.6, 2.6, '#c9a07a', False); S = '#b6cdd6'
    def arch(c, y, w, h, d, col, rib):                           # a round-headed shell on each side, one behind the other
        n = 9; pts = [(-w/2, 0)]+[(-math.cos(math.pi*i/n)*w/2, h-w/2+math.sin(math.pi*i/n)*w/2) for i in range(n+1)]+[(w/2, 0)]
        for q in range(4):
            c.push(0, y, 0, ry=q*math.pi/2); F_ = [(p[0], p[1], d) for p in pts]; c.faces(F_+[(p[0], p[1], 0) for p in pts], [list(range(len(pts)))[::-1]]+[(i, i+1, i+1+len(pts), i+len(pts)) for i in range(len(pts)-1)], col, PLAIN, 40)
            for i in range(1, n): a = math.pi*i/n; r0, r1 = w*.16, w*.45; cx, cy = 0, h-w/2; c.quad([(cx-math.cos(a+.06)*r0, cy+math.sin(a+.06)*r0, d+.012), (cx-math.cos(a+.05)*r1, cy+math.sin(a+.05)*r1, d+.012), (cx-math.cos(a-.05)*r1, cy+math.sin(a-.05)*r1, d+.012), (cx-math.cos(a-.06)*r0, cy+math.sin(a-.06)*r0, d+.012)][::-1], rib)
            c.pop()
    for i, (w, h, d) in enumerate(((2.6, 2.3, 1.3), (2.1, 2.2, 1.05), (1.6, 2.1, .8), (1.15, 1.9, .58), (.75, 1.6, .38))): arch(t, i*.95, w, h, d, mix(S, '#ffffff', .07*i), mix('#7f9cb0', S, .2))
    t.lathe(0, 5.0, 0, [(.24, 0), (.16, .6), (.06, 1.6), (.02, 3.0), (0, 3.1)], '#dbe9ee', 8)
    for k, c, h in (('crown_b', b, 1.4), ('crown_1', lo, 4.1), ('crown_2', md, 3.9), ('crown_3', hi, 2.6), ('crown_t', t, 4.5)): keep(k, c, h=h, w=5. if k in ('crown_b', 'crown_1') else 3.3, d=5. if k in ('crown_b', 'crown_1') else 3.3)
    AROUND.update(crown_b=[(lo, 1.4)], crown_1=[(md, 4.1)], crown_2=[(hi, 3.9)], crown_3=[(t, 2.6)], crown_t=[(hi, -2.6)])
crown()
# ---- the glass column full of balls: a lattice of round windows; the balls behind them are the game's
def column():
    w = 2.5; c = Clay(); H = 2.1; R = np.random.RandomState(4); dots = ['#f6ecdc', '#efe6e4', '#e4dccb', '#f2e8c8', '#e2d4e6', '#d9ead8']; cap = ['#ff6fb8', '#ffdf5a', '#54d6ee', '#fff6ea']
    walls(c, 0, H, w, w, '#857b92', '#a9a0b4', .04, cuts=(0, 1))
    for f in ('z', 'x', 'z-', 'x-'):
        for i in range(6):
            for j in range(5):
                u = -w/2+w*(i+.5)/6; v = H*(j+.5)/5; x, z = on(f, u, w, w); ang = dict(z=0, x=1, **{'z-': 2, 'x-': 3})[f]*math.pi/2; c.push(x, v, z, ry=ang); k = cap[R.randint(4)] if j == 4 else dots[R.randint(6)]; r = .17; n = 9
                V = [(0, 0, .1)]+[(math.sin(2*math.pi*q/n)*r, math.cos(2*math.pi*q/n)*r, .02) for q in range(n)]; c.faces(V, [(0, 1+(q+1) % n, 1+q) for q in range(n)], k, GLASS, 80); c.pop()
    lid(c, 0, w-.04, w-.04, '#c9a07a', False); lid(c, H, w-.04, w-.04, '#d8cfe8', True); keep('column', c, h=H, w=w, d=w); AROUND['column'] = [(c, H), (c, -H)]
    b = Clay(); b.ball(0, 0, 0, .2, '#ffffff', 9, 6, PAINT); keep('ball', b, r=.2)
column()
# ---- the burger place
def burger():
    w = 3.6; d = 2.8; c = Clay(); walls(c, 0, 1.25, w, d, '#4a2e3e', '#6a4456'); c.box(0, 0, 0, w+.14, .14, d+.14, '#8d80a8', .04); c.box(0, 1.1, 0, w+.16, .2, d+.16, '#4f3348', .05, skip=()); lid(c, 1.32, w, d, '#39507c', True)
    for sx in (-1, 1): c.box(sx*w/2, 1.2, 0, .2, .36, d+.2, '#5d3c50', .05, skip=()); c.box(0, 1.2, sx*d/2, w+.2, .36, .2, '#5d3c50', .05, skip=())
    for u in (-1.2, -.4, .4, 1.2): window(c, u, .3, d/2, .56, .5, 'z', '#8a5a62', .05, .03)
    for u in (-.8, 0, .8): window(c, w/2, .3, u, .56, .5, 'x', '#8a5a62', .05, .03)
    awning(c, 0, 1.12, d/2, w, .5, '#e84a5c', '#fff6f0', n=12); awning(c, w/2, 1.12, 0, d, .5, '#e84a5c', '#fff6f0', 'x', n=9)
    for i in range(3): c.box(-.9+.62*i, 1.32, -.5, .5, .16, .9, '#8fb8ec', .05)
    c.push(.95, 1.35, .55); c.lathe(0, 0, 0, [(.5, 0), (.62, .08), (.62, .2), (.5, .24)], '#e39a4c', 14); c.lathe(0, .22, 0, [(.6, 0), (.7, .05), (.6, .1)], '#79c94a', 14, lobes=9, deep=.12); c.lathe(0, .3, 0, [(.6, 0), (.66, .06), (.64, .16), (.56, .2)], '#6a3626', 14); c.lathe(0, .46, 0, [(.66, 0), (.68, .03), (.5, .06)], '#ffd24a', 4)
    c.lathe(0, .5, 0, [(.62, 0), (.68, .1), (.62, .3), (.42, .5), (.16, .6), (0, .62)], '#b0683a', 16); R = np.random.RandomState(2)
    for _ in range(14): a = R.rand()*6.3; r = R.rand()**.5*.5; c.ball(math.sin(a)*r, .5+.62*math.sqrt(max(0, 1-(r/.7)**2))+.0, math.cos(a)*r, .045, '#ffeec4', 5, 3)
    c.pop(); keep('burger', c, h=1.5, w=w, d=d)
burger()
# ---- green things
def greens():
    dk, lt = '#0c7f58', '#2ab277'; c = Clay(); c.lathe(0, 0, 0, [(.2, 0), (.15, .1), (.15, .36)], ['#7a4430', '#96583a', '#96583a'], 8)
    for y, r, h in ((.24, .74, .84), (.76, .6, .78), (1.26, .43, .8)): c.lathe(0, y, 0, [(.1, .1), (r*.8, .0), (r, .07), (r*.94, .2), (r*.62, h*.55), (r*.28, h*.85), (0, h)], [mix(dk, '#08365a', .5), mix(dk, '#08365a', .35), dk, mix(dk, lt, .4), mix(dk, lt, .75), lt, lt], 20, PLAIN, 75, 9, .17, turn=y, cap=False)
    keep('pine', c, r=.68, h=2.05)
    c = Clay(); c.lathe(0, 0, 0, [(.13, 0), (.09, .1), (.09, .5)], '#8a4f36', 7); dk, lt = '#37b52c', '#8cf04a'
    for x, y, z, r in ((0, .85, 0, .42), (-.24, .7, .12, .3), (.26, .74, .06, .32), (.04, .72, -.24, .32), (.02, 1.12, .02, .28), (.06, .68, .26, .28)): c.lathe(x, y, z, [(r*math.sin(math.pi*t), -r*math.cos(math.pi*t)) for t in np.linspace(0, 1, 7)], [mix(dk, lt, q) for q in (0, .05, .25, .5, .8, 1, 1)], 9, PLAIN, 80, cap=False)
    keep('tree', c, r=.45, h=1.35)
    c = Clay(); c.lathe(0, 0, 0, [(.13, 0), (.15, .1), (.12, .1)], '#3f8fc0', 8); c.lathe(0, .1, 0, [(.11, 0), (.15, .08), (.1, .2), (.0, .38)], ['#2c9c30', '#4cc83c', '#74e24c', '#a0f860'], 8, PLAIN, 80); keep('pot', c, r=.14, h=.5)
    c = Clay(); dk, lt = '#0d8257', '#34c584'
    for x, y, z, r in ((0, .36, 0, .46), (-.42, .28, .05, .36), (.42, .28, 0, .36), (-.2, .3, .3, .34), (.25, .3, .28, .34), (.15, .55, -.05, .32), (-.22, .54, -.02, .3)): c.lathe(x, y, z, [(r*math.sin(math.pi*t), -r*math.cos(math.pi*t)*.95) for t in np.linspace(.1, 1, 6)], [mix(dk, lt, q) for q in (0, .1, .35, .65, .9, 1)], 9, PLAIN, 80, cap=False)
    keep('bush', c, r=.6, h=.85)
    c = Clay(); c.box(0, 0, 0, 1.3, .36, .34, '#33b93a', .08, shade=('#1f9a34', '#74e84e')); keep('hedge', c, r=.5, h=.36, w=1.3, d=.34)
    c = Clay(); [c.ball(x, .08, z, .07, k, 6, 4) for x, z, k in ((0, 0, '#ffb52e'), (.13, .05, '#ff8a2a'), (-.1, .09, '#ffd046'), (.03, -.12, '#ff9a30'))]; keep('bloom', c, r=.15, h=.14)
greens()
# ---- street things
def street():
    B, BL = '#3f8cc4', '#7cc4f2'; c = Clay(); c.lathe(0, 0, 0, [(.135, 0), (.135, .06), (.095, .1), (.065, .14), (.052, .7), (.085, .74), (.085, .8), (.052, .83)], [B, '#4c9ad0', '#4c9ad0', '#5aa8dc', BL, BL, BL, BL], 8); c.tube([(0, .8, 0), (0, .9, .02), (0, .98, .08), (0, 1.0, .18)], .05, '#7cc4f2', 7); c.box(0, .92, .32, .19, .12, .28, '#8ed0f8', .038, skip=(), top=(.75, .9)); c.box(0, .89, .32, .15, .045, .23, '#fff6c8', .018, GLOW, skip=()); keep('lamp', c, r=.135, h=1.05)
    c = Clay(); c.lathe(0, 0, 0, [(.1, 0), (.1, .045), (.072, .09)], '#e01820', 8); c.lathe(0, .1, 0, [(.068, 0), (.065, .09)], '#f02028', 8, cap=False); c.lathe(0, .19, 0, [(.065, 0), (.062, .1)], '#fff4f4', 8, cap=False); c.lathe(0, .29, 0, [(.062, 0), (.061, .06), (.07, .07), (.07, .125), (.042, .16)], ['#f02028', '#f02028', '#ff3a3a', '#ff4a46', '#ff5a50'], 8); keep('post', c, r=.1, h=.46)
    c = Clay(); c.box(0, 0, 0, .26, .04, .26, '#e8402a', .015); c.lathe(0, .04, 0, [(.1, 0), (.075, .08)], '#f0301e', 7, cap=False); c.lathe(0, .12, 0, [(.075, 0), (.055, .06)], '#fff4f0', 7, cap=False); c.lathe(0, .18, 0, [(.055, 0), (.025, .1)], '#f0301e', 7); keep('cone', c, r=.13, h=.28)
    c = Clay(); c.lathe(0, 0, 0, [(.235, 0), (.235, .025), (.2, .035), (.195, .03), (0, .03)], ['#8fb8ec', '#a8ccf6', '#a8ccf6', '#5a80da', '#5a80da'], 18, cap=False); [c.box(-.14+.07*i, .027, 0, .021, .009, .3 if 0 < i < 4 else .21, '#86a8f0', .004) for i in range(5)]; keep('grate', c, r=.22, h=.05)
    c = Clay(); c.lathe(0, 0, 0, [(.12, 0), (.12, .04), (.08, .06), (.08, .24), (.11, .26), (.1, .31), (.04, .37), (0, .38)], '#e8323c', 8); [c.lathe(s_*.1, .17, 0, [(.04, -.04), (.04, .04)], '#ff6a66', 6) for s_ in (-1, 1)]; keep('hydrant', c, r=.11, h=.38)
    c = Clay(); [c.box(sx*.1, 0, sz*.08, .05, .1, .05, '#24508c', .01) for sx in (-1, 1) for sz in (-1, 1)]; c.box(0, .08, 0, .3, .3, .26, '#2f6fca', .03); c.push(0, .38, 0, rz=math.pi/2); c.lathe(0, -.15, 0, [(.13, 0), (.13, .3)], '#3f84e0', 10); c.pop(); c.box(0, .3, .135, .2, .05, .02, '#123a72', .005); keep('mail', c, r=.16, h=.5)
    c = Clay(); c.lathe(0, 0, 0, [(.13, 0), (.15, .03), (.15, .3), (.18, .33), (.18, .37), (.1, .44), (.0, .46)], ['#4a93c4', '#5aa4d4', '#6cb6e4', '#8ccdf6', '#8ccdf6', '#7cc2f0', '#7cc2f0'], 9); keep('bin', c, r=.15, h=.45)
    c = Clay(); [c.box(0, .2, -.09+.09*i, 1.0, .035, .07, '#f4c272', .012, skip=()) for i in range(3)]; [c.box(0, .32+.1*i, -.15-.02*i, 1.0, .07, .03, '#ffd186', .012, skip=()) for i in range(2)]; [c.box(sx*.38, 0, -.04, .05, .22, .26, '#3f8cae', .012) for sx in (-1, 1)]; [c.box(sx*.38, .2, -.17, .05, .28, .04, '#3f8cae', .012) for sx in (-1, 1)]; keep('bench', c, r=.3, h=.5, w=1.0, d=.34)
    c = Clay(); c.lathe(0, 0, 0, [(.06, 0), (.045, .03), (.04, .82)], '#1b1b28', 6); H = [(math.cos(math.radians(30+60*i))*.27, 1.06+math.sin(math.radians(30+60*i))*.29) for i in range(6)]; c.loft([[(x, y, -.05) for x, y in H], [(x, y, .05) for x, y in H]], '#20202e', PLAIN, 20)
    G = '#22ff4a'; z = .056
    def bar(a, b, r):
        a, b = np.array(a), np.array(b); d = (b-a)/np.linalg.norm(b-a); q = np.array([-d[1], d[0]])*r; P = [a-q, b-q, b+q, a+q]; c.quad([(p[0], p[1], z) for p in P], G, GLOW); c.quad([(p[0], p[1], -z) for p in P[::-1]], G, GLOW)
    c.faces([(math.sin(2*math.pi*i/10)*.045, 1.225+math.cos(2*math.pi*i/10)*.045, z) for i in range(10)], [list(range(10))[::-1]], G, GLOW); c.faces([(math.sin(2*math.pi*i/10)*.045, 1.225+math.cos(2*math.pi*i/10)*.045, -z) for i in range(10)], [list(range(10))], G, GLOW)
    for a, b, r in (((.0, 1.18), (.0, 1.04), .035), ((0, 1.06), (-.1, .88), .025), ((0, 1.06), (.1, .96), .025), ((.1, .96), (.12, .88), .022), ((0, 1.15), (-.12, 1.08), .02), ((0, 1.15), (.1, 1.05), .02)): bar(a, b, r)
    keep('walk', c, r=.07, h=1.3)
    c = Clay(); c.lathe(0, 0, 0, [(.05, 0), (.03, .03), (.03, .73)], '#22202e', 6); c.ball(0, .8, 0, .085, '#ff2a2a', 10, 6, PLAIN); keep('redsign', c, r=.08, h=.95)
    c = Clay(); c.lathe(0, 0, 0, [(.1, 0), (.1, .05), (.05, .1), (.045, .52), (.07, .56)], '#5f9ecb', 8); c.push(0, .68, 0, rx=math.pi/2); c.lathe(0, -.06, 0, [(.115, 0), (.125, .02), (.125, .1), (.115, .12)], '#e0484a', 14); c.lathe(0, .065, 0, [(.09, 0), (0, .001)], '#fff8f0', 14, cap=False); c.pop(); c.box(0, .67, .068, .016, .07, .01, '#333333', .002); c.box(.02, .67, .068, .05, .016, .01, '#333333', .002); keep('clock', c, r=.12, h=.98)
    c = Clay(); c.box(0, 0, 0, .34, .06, .34, '#a79dcc', .02); c.box(0, .06, 0, .28, .74, .26, '#ef7f5c', .05); glass(c, 0, .4, .135, .18, .3); c.box(0, .8, 0, .34, .1, .32, '#f6a07c', .04); keep('phone', c, r=.17, h=.9)
    c = Clay(); [c.lathe(sx*.34, 0, sz*.18, [(.05, 0), (.05, .06)], '#2c2a3c', 6) for sx in (-1, 1) for sz in (-1, 1)]; c.box(0, .06, 0, .92, .4, .54, '#3b9a68', .05, top=(1.06, 1.1)); c.box(0, .46, -.02, .98, .1, .6, '#4e4a72', .04, skip=()); c.box(0, .2, .29, .8, .05, .03, '#62c48c', .01); keep('dump', c, r=.42, h=.56, w=.96, d=.6)
    c = Clay(); c.lathe(0, 0, 0, [(.12, 0), (.12, .06), (.07, .1), (.07, .3)], '#5876b8', 8); c.box(0, .3, 0, .3, .62, .22, '#6f95d4', .07, top=(.86, .9)); glass(c, 0, .62, .112, .16, .16, 'z', ('#bfe6f4', '#eefaff')); c.box(0, .44, .115, .1, .05, .02, '#2c3f74', .006); keep('meter', c, r=.15, h=.95)
    c = Clay(); c.lathe(0, 0, 0, [(.05, 0), (.03, .03), (.03, .74)], '#8a86a8', 6); c.faces([(-.19, .98, 0), (.19, .98, 0), (0, .68, 0)], [(2, 1, 0), (0, 1, 2)], '#f04848'); c.faces([(-.11, .935, .004), (.11, .935, .004), (0, .76, .004)], [(2, 1, 0)], '#fff6f6'); keep('yield', c, r=.07, h=1.0)
    c = Clay(); c.lathe(0, 0, 0, [(.04, 0), (.03, .8)], '#e8e6f4', 6)
    for i in range(8): a, b = 2*math.pi*i/8, 2*math.pi*(i+1)/8; k = ('#f23c50', '#fff8f8')[i % 2]; P = [(math.sin(a)*.5, .72, math.cos(a)*.5), (math.sin(b)*.5, .72, math.cos(b)*.5), (0, .98, 0)]; c.quad(P, k); c.quad(P[::-1], mix(k, '#605890', .4))
    c.lathe(0, .0, 0, [(.0, .3), (.28, .32), (.28, .36)], '#fff4ea', 10); keep('sunshade', c, r=.3, h=1.0)
    c = Clay()
    for x, y in ((-.15, .1), (.05, .1), (.25, .1), (-.05, .27), (.15, .27)): c.push(x, y, -.45, rx=math.pi/2); c.lathe(0, 0, 0, [(.095, 0), (.095, .9)], '#b9c6dc', 8, cap=False); c.lathe(0, 0, 0, [(.0, .88), (.07, .88), (.095, .9)], '#6a7898', 8, cap=False); c.pop()
    c.box(0, .0, -.2, .7, .03, .06, '#e8b070', .008); c.box(0, 0, .25, .7, .03, .06, '#e8b070', .008); keep('pipes', c, r=.38, h=.36, w=.7, d=.9)
    # the lower one, with a shoe
    c = Clay(); K = '#565378'
    for sx in (-1, 1): c.lathe(sx*.62, 0, 0, [(.24, 0), (.24, .14), (.13, .24), (.12, 1.5), (.2, 1.6), (.2, 1.76), (.12, 1.84), (.12, 2.0)], [K, '#66628c', K, K, '#66628c', '#6e6a96', K, K], 9)
    c.box(0, 1.95, 0, 2.05, .16, .5, '#6a6692', .05, skip=()); c.box(0, 2.08, 0, 1.95, 1.05, .18, '#5c5884', .05, skip=()); c.quad([(-.88, 2.16, .095), (.88, 2.16, .095), (.88, 3.05, .095), (-.88, 3.05, .095)], np.array([rgb('#1aa6a0'), rgb('#15909c'), rgb('#36d4b8'), rgb('#2cc4b4')]), GLOW); c.quad([(.88, 2.16, -.095), (-.88, 2.16, -.095), (-.88, 3.05, -.095), (.88, 3.05, -.095)], '#4e4a72')
    z = .1; sh = [(-.62, 2.36), (.62, 2.36), (.66, 2.5), (.3, 2.58), (.08, 2.76), (-.1, 2.9), (-.3, 2.8), (-.46, 2.86), (-.62, 2.78)]; c.quad([(x, y, z) for x, y in [(-.62, 2.44), (.64, 2.44), (.6, 2.54), (.3, 2.6), (.06, 2.78), (-.1, 2.9), (-.3, 2.78), (-.5, 2.86), (-.62, 2.72)]], np.array([rgb(k) for k in ('#8a3ad0', '#f05a3a', '#ff8a30', '#ffb030', '#ffd23a', '#ff7a3a', '#e84a70', '#a040c8', '#7a3ad8')]), GLOW); c.quad([(-.66, 2.34, z+.002), (.68, 2.34, z+.002), (.66, 2.45, z+.002), (-.64, 2.45, z+.002)], '#fff8f0', GLOW)
    for i in range(4): x = -.02+.1*i; c.quad([(x-.1, 2.72-.05*i, z+.004), (x+.04, 2.78-.05*i, z+.004), (x+.04, 2.81-.05*i, z+.004), (x-.1, 2.75-.05*i, z+.004)], '#ffffff', GLOW)
    for sx in (-.5, .5): c.tube([(sx, 3.1, -.02), (sx, 3.25, .1), (sx, 3.2, .3)], .03, '#8a86b0', 5); c.box(sx, 3.12, .32, .16, .09, .12, '#e8e6f4', .02, skip=())
    keep('shoe', c, r=.8, h=3.2, w=2.0, d=.5)
    # billboard: two fat legs under a picture of houses. It stands as one thing and falls as three
    K = '#565378'
    def leg(c, x):
        c.lathe(x, 0, 0, [(.24, 0), (.24, .12), (.13, .22), (.12, 1.2), (.2, 1.28), (.2, 1.42), (.16, 1.46), (.19, 1.5), (.19, 1.6), (.12, 1.68), (.12, 2.5), (.2, 2.58), (.2, 2.7)], [K, '#66628c', K, K, '#66628c', '#6e6a96', K, '#66628c', '#6e6a96', K, K, '#66628c', '#6e6a96'], 9)
    def panel(c, y):
        c.box(0, y, 0, 2.3, .16, .5, '#6a6692', .05, skip=()); c.box(0, y+.13, 0, 2.2, 1.35, .18, '#5c5884', .05, skip=()); z = .096; F = lambda P, k, dz=0: c.quad([(u, y+.23+v, z+dz) for u, v in P], k, GLOW)
        F([(-1, 0), (1, 0), (1, 1.15), (-1, 1.15)], '#f3e2cf'); F([(-1, 0), (1, 0), (1, .2), (-1, .2)], '#e0593a', .003); F([(-1, .2), (1, .2), (1, .27), (-1, .27)], '#fff8f0', .003)
        for u, w, h in ((-.62, .46, .3), (.02, .6, .42), (.64, .44, .28)):
            F([(u-w/2, .27), (u+w/2, .27), (u+w/2, .27+h), (u-w/2, .27+h)], '#4f78c4', .004); F([(u-w*.62, .25+h), (u+w*.62, .25+h), (u, .27+h+w*.5)], '#35589e', .005); F([(u-w*.12, .27), (u+w*.12, .27), (u+w*.12, .27+h*.55), (u-w*.12, .27+h*.55)], '#f3e2cf', .006)
        c.quad([(1, y+.23, -z), (-1, y+.23, -z), (-1, y+1.38, -z), (1, y+1.38, -z)], '#4e4a72')
        for sx in (-.55, .55): c.tube([(sx, y+1.45, -.02), (sx, y+1.6, .1), (sx, y+1.55, .3)], .03, '#8a86b0', 5); c.box(sx, y+1.47, .32, .16, .09, .12, '#e8e6f4', .02, skip=())
    c = Clay(); leg(c, -.62); leg(c, .62); panel(c, 2.68); keep('board', c, r=.8, h=4.2, w=2.2, d=.5)
    c = Clay(); leg(c, 0); keep('leg', c, r=.24, h=2.7, w=.45, d=.45); c = Clay(); panel(c, 0); keep('panel', c, r=1.1, h=1.5, w=2.2, d=.45)
    c = Clay(); [c.box(-.5+.5*i, 0, 0, .07, .5, .07, '#c6d6ea', .015) for i in range(2)]; [c.box(-.25, .12+.22*i, 0, .5, .05, .035, '#9fb6d4', .01, skip=()) for i in range(2)]; [c.box(-.4+.1*i, .1, 0, .025, .32, .02, '#b4c8e2', .006) for i in range(4)]; keep('fence', c, r=.2, h=.5, w=.5, d=.07)
    c = Clay(); c.box(0, 0, 0, 1.0, .5, .2, '#ffe3c0', .03, shade=('#eec6a4', '#ffeed2')); c.box(0, .46, 0, 1.0, .1, .28, '#fff0d8', .03, skip=()); c.box(-.5, 0, 0, .28, .66, .32, '#ffe9cc', .04); c.box(.06, .12, .1, .5, .05, .02, '#e0b492', .006); c.box(-.1, .28, .1, .4, .05, .02, '#e0b492', .006); keep('wall', c, r=.4, h=.6, w=1.0, d=.3)
    # one piece of track, half a stall long in x
    c = Clay(); [c.box(-.25+.5*i, .02, 0, .2, .07, 1.25, '#a8684a', .02, skip=('y-',)) for i in range(2)]; [c.box(-.0, .09, s_*.42, 1.0, .09, .07, '#8a86ae', .015) for s_ in (-1, 1)]; keep('track', c, r=.4, h=.16, w=1.0, d=1.25)
    c = Clay()
    # the red magnet that floats over the town: it pulls things in
    n = 12; R0, R1 = .62, .36; pts = [(-math.cos(math.pi*i/n), -math.sin(math.pi*i/n)) for i in range(n+1)]; t = .17
    def leg(x, y0, y1, k): c.box(x, y0, 0, R0-R1, y1-y0, 2*t, k, .05, skip=())
    ring = [[(p[0]*R0, .75+p[1]*R0, -t), (p[0]*R0, .75+p[1]*R0, t), (p[0]*R1, .75+p[1]*R1, t), (p[0]*R1, .75+p[1]*R1, -t)] for p in pts]; c.loft([r[::-1] for r in ring], '#f01c1c', PLAIN, 45); m_ = (R0+R1)/2; [leg(s_*m_, .74, 1.05, '#f01c1c') for s_ in (-1, 1)]; [leg(s_*m_, 1.03, 1.36, '#ffffff') for s_ in (-1, 1)]; keep('magnet', c, r=.6, h=1.4)
street()
# ---- cars. The nose points to +z
def sect(z, w, y0, y1, k=10, sq=.55):
    """one slice through a soft box: k points"""
    out = []; 
    for i in range(k): a = 2*math.pi*(i+.5)/k; c_, s_ = math.cos(a), math.sin(a); out.append((math.copysign(abs(c_)**sq, c_)*w/2, (y0+y1)/2+math.copysign(abs(s_)**sq, s_)*(y1-y0)/2, z))
    return out
def car(k, body, cabin, paint=PAINT, col='#ffffff', roof=None, extra=None, wl=.44, wheel=.155):
    c = Clay(); c.loft([sect(*s_, k=12, sq=.5) for s_ in body], col, paint, 62)
    def slab_(z0, z1, zt0, zt1, w0, w1, y0, y1):                  # the glass house: lower and upper outline
        a, b = w0/2, w1/2; lo = [(-a, y0, z1), (a, y0, z1), (a, y0, z0), (-a, y0, z0)]; hi = [(-b, y1, zt1), (b, y1, zt1), (b, y1, zt0), (-b, y1, zt0)]; c.faces(lo+hi, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mix(col, '#9aa0c0', .1), paint, 20)
        L = np.array(lo, float); U = np.array(hi, float); g0, g1 = rgb('#2f74dc'), rgb('#7cc0fa')
        for i, j, m0, m1 in ((0, 1, .1, .9), (2, 3, .12, .88), (1, 2, .07, .47), (1, 2, .54, .93), (3, 0, .07, .46), (3, 0, .53, .93)):
            P = []; 
            for u, v in ((m0, .12), (m1, .12), (m1, .84), (m0, .84)): P.append((L[i]*(1-u)+L[j]*u)*(1-v)+(U[i]*(1-u)+U[j]*u)*v)
            P = np.array(P); n = np.cross(P[1]-P[0], P[2]-P[0]); n /= np.linalg.norm(n); c.quad(P+n*.012, np.array([g0, mix(g0, g1, .3), g1, mix(g0, g1, .75)]), GLASS)
    slab_(*cabin); z0, z1, zt0, zt1, w0, w1, y0, y1 = cabin; c.box(0, y1-.02, (zt0+zt1)/2, w1+.02, .05, zt1-zt0+.02, roof or col, .024, paint if roof is None else PLAIN)
    for sz in (-1, 1):
        for sx in (-1, 1):
            x = sx*(body[3][1]/2-.03); c.push(x, wheel, sz*wl, rz=-sx*math.pi/2); c.lathe(0, -.05, 0, [(wheel, 0), (wheel, .08), (wheel*.84, .11), (wheel*.6, .11)], '#454360', 12, cap=False); c.lathe(0, .05, 0, [(wheel*.62, 0), (wheel*.5, .025), (0, .03)], '#aab4d8', 10, cap=False); c.pop()
    zf, zb = body[-1][0], body[0][0]; wf = body[-2][1]
    for sx in (-1, 1): c.box(sx*wf*.32, .25, zf-.0, .15, .09, .05, '#fdf8dc', .02, skip=('z-',)); c.box(sx*wf*.34, .27, zb, .14, .08, .05, '#ff3030', .02, skip=('z+',)); c.box(sx*(w0/2+.05), y0+.02, z1-.16, .09, .07, .05, mix(col, '#303050', .5), .02, paint, skip=())
    c.box(0, .14, zf+.0, .28, .07, .04, '#f4f4fa', .01, skip=('z-',)); c.box(0, .17, zb, .24, .07, .04, '#f4f4fa', .01, skip=('z+',))
    if extra: extra(c)
    keep(k, c, w=body[3][1], d=zf-zb, h=y1, r=.5)
SED = [(-.79, .5, .14, .3), (-.76, .64, .1, .36), (-.66, .7, .09, .4), (-.3, .74, .08, .42), (.25, .74, .08, .42), (.6, .7, .09, .39), (.76, .62, .1, .34), (.79, .48, .14, .28)]
WAG = [(-.8, .52, .14, .34), (-.77, .66, .1, .42), (-.66, .71, .09, .45), (-.3, .74, .08, .46), (.28, .74, .08, .45), (.6, .7, .09, .4), (.76, .62, .1, .35), (.79, .48, .14, .28)]
car('sedan', SED, (-.52, .36, -.3, .1, .66, .5, .39, .64))
def bags(c):
    for sx in (-1, 1): c.tube([(sx*.2, .67, -.5), (sx*.2, .7, -.45), (sx*.2, .7, .1), (sx*.2, .67, .15)], .015, '#3c4458', 5)
    c.box(-.02, .69, -.3, .46, .17, .24, '#f0874a', .05, skip=()); c.box(.03, .69, -.02, .4, .15, .24, '#e0743e', .05, skip=()); c.box(-.02, .7, -.3, .07, .18, .25, '#b9522c', .02, skip=()); c.box(.1, .7, -.02, .05, .16, .25, '#b9522c', .02, skip=())
car('wagon', WAG, (-.76, .38, -.66, .14, .68, .54, .42, .68), extra=bags)
car('jeep', WAG, (-.74, .36, -.66, .14, .68, .56, .42, .7), extra=lambda c: ([c.box(sx, .7, -.26, .07, .045, .7, '#a4561c', .015) for sx in (-.17, 0, .17)], c.box(0, .3, -.82, .24, .24, .08, '#4a3a3a', .03)))
car('taxi', SED, (-.52, .36, -.3, .1, .66, .5, .39, .64), PLAIN, '#ffc21e', extra=lambda c: (c.box(0, .65, -.1, .26, .1, .12, '#fff8e0', .02), [c.box(sx*.373, .25, -.2+.12*i, .012, .06, .06, '#2a2838', .003, skip=()) for sx in (-1, 1) for i in range(6)]))
car('police', SED, (-.52, .36, -.3, .1, .66, .5, .39, .64), PLAIN, '#f2f4fc', extra=lambda c: (c.box(-.1, .65, -.1, .16, .08, .1, '#ff3040', .02, GLOW), c.box(.1, .65, -.1, .16, .08, .1, '#3060ff', .02, GLOW), c.box(0, .395, .56, .66, .02, .3, '#3a3e68', .008), [c.box(sx*.373, .16, -.02, .012, .18, .5, '#3a3e68', .003, skip=()) for sx in (-1, 1)]))
def van(k, col, strip, light):
    c = Clay(); c.loft([sect(z, w, a, b, 12, .42) for z, w, a, b in ((-1.0, .7, .12, .86), (-.96, .8, .09, .92), (-.5, .84, .08, .95), (.3, .84, .08, .95), (.5, .84, .08, .9), (.66, .82, .08, .56), (.9, .78, .09, .48), (.96, .6, .13, .4))], col, PLAIN, 60); g = np.array([rgb('#2f74dc'), rgb('#3f84e4'), rgb('#7cc0fa'), rgb('#6cb0f0')])
    c.quad([(-.33, .56, .675), (.33, .56, .675), (.3, .86, .535), (-.3, .86, .535)], g, GLASS)
    for sx in (-1, 1):
        for z, d in ((.28, .32), (-.14, .3), (-.56, .3)): x = sx*.424; P = [(x, .54, z+d/2), (x, .54, z-d/2), (x, .8, z-d/2), (x, .8, z+d/2)]; c.quad(P if sx > 0 else P[::-1], g, GLASS)
        c.box(sx*.42, .36, -.2, .02, .09, 1.3, strip, .006, skip=())
        for z in (-.58, .58): c.push(sx*.38, .17, z, rz=-sx*math.pi/2); c.lathe(0, -.05, 0, [(.17, 0), (.17, .08), (.14, .11), (.1, .11)], '#454360', 12, cap=False); c.lathe(0, .05, 0, [(.1, 0), (.08, .025), (0, .03)], '#aab4d8', 10, cap=False); c.pop()
        c.box(sx*.26, .28, .95, .14, .08, .05, '#fdf8dc', .02, skip=('z-',))
    if light: c.box(-.16, .95, .2, .22, .1, .14, '#ff3040', .03, GLOW); c.box(.16, .95, .2, .22, .1, .14, '#3060ff', .03, GLOW); c.box(0, .955, -.45, .3, .02, .1, '#f02838', .005); c.box(0, .955, -.45, .1, .022, .3, '#f02838', .005)
    else: [c.box(-.2+.2*i, .95, -.3, .12, .05, .9, '#8cc0ff', .02) for i in range(3)]
    keep(k, c, w=.84, d=1.96, h=.95, r=.6)
van('medic', '#f6f6fc', '#3f7cf0', True); van('van', '#3f78e8', '#f0f4ff', False)
def lorry():
    c = Clay(); c.loft([sect(z, w, a, b, 12, .42) for z, w, a, b in ((.32, .74, .12, .82), (.4, .78, .1, .86), (.7, .78, .1, .84), (.86, .76, .1, .6), (.98, .7, .12, .46), (1.02, .5, .16, .36))], '#8f96b4', PLAIN, 60); c.quad([(-.3, .54, .885), (.3, .54, .885), (.28, .78, .755), (-.28, .78, .755)], np.array([rgb('#2f74dc'), rgb('#3f84e4'), rgb('#7cc0fa'), rgb('#6cb0f0')]), GLASS)
    c.box(0, .2, -.36, .86, .84, 1.3, '#f6f6fc', .07, skip=()); [c.box(sx*.435, .5, -.36, .012, .12, .9, '#ff9a4a', .004, skip=()) for sx in (-1, 1)]; c.box(0, .1, 0, .6, .12, 1.8, '#4a4868', .03)
    for sx in (-1, 1):
        for z in (-.68, -.3, .66): c.push(sx*.36, .17, z, rz=-sx*math.pi/2); c.lathe(0, -.05, 0, [(.17, 0), (.17, .08), (.14, .11), (.1, .11)], '#454360', 12, cap=False); c.lathe(0, .05, 0, [(.1, 0), (.08, .025), (0, .03)], '#aab4d8', 10, cap=False); c.pop()
    keep('lorry', c, w=.86, d=2.06, h=1.04, r=.62)
lorry()
def train():
    L = 3.6; c = Clay(); c.loft([[(x, y, z*1.0) for x, y, _ in sect(0, 1.1, .22, 1.3, 14, .36)] for z in (-L/2, L/2)], '#ee3a30', PLAIN, 40)
    top = [(-.5, 1.12), (-.47, 1.27), (-.36, 1.38), (-.18, 1.43), (.18, 1.43), (.36, 1.38), (.47, 1.27), (.5, 1.12)]; c.loft([[(x*1.08, y, -L/2+.0) for x, y in top][::-1], [(x*1.08, y, L/2) for x, y in top][::-1]], '#f4f2fb', PLAIN, 50)
    for z in (-1.0, .1, 1.1): c.box(0, 1.41, z, .34, .05, .42, '#3b3a54', .02)
    g = np.array([rgb('#4a8a9a'), rgb('#4a8a9a'), rgb('#8fd0cc'), rgb('#7cc0c0')])
    for sx in (-1, 1):
        x = sx*.557
        for z in (-.85, -.3, .3, .85): P = [(x, .74, z+.19), (x, .74, z-.19), (x, 1.04, z-.19), (x, 1.04, z+.19)]; c.quad(P if sx > 0 else P[::-1], g, GLASS)
        for z in (-1.4, 1.4): c.box(sx*.55, .3, z, .03, .82, .46, '#d42a26', .01, skip=()); P = [(x+sx*.014, .74, z+.14), (x+sx*.014, .74, z-.14), (x+sx*.014, 1.04, z-.14), (x+sx*.014, 1.04, z+.14)]; c.quad(P if sx > 0 else P[::-1], g, GLASS); [c.tube([(sx*.585, .34, z+u), (sx*.585, 1.08, z+u)], .022, '#f6f2f4', 4) for u in (-.27, .27)]
        for z in (-1.25, -.85, .85, 1.25): c.push(sx*.36, .2, z, rz=-sx*math.pi/2); c.lathe(0, 0, 0, [(.17, 0), (.17, .07), (.1, .1), (0, .1)], '#dcdff0', 10, cap=False); c.pop()
    for s_ in (-1, 1):
        c.push(0, 0, s_*L/2, ry=0 if s_ > 0 else math.pi); c.box(0, .34, .04, .62, .9, .1, '#f6f2f4', .08, skip=('z-',)); c.box(0, .42, .09, .4, .72, .03, '#e23630', .04, skip=('z-',)); glass(c, 0, .78, .11, .26, .28, 'z', ('#4a8a9a', '#8fd0cc')); c.pop()
    c.box(0, .1, 0, .7, .16, L-.3, '#45425e', .03); keep('train', c, w=1.1, d=L, h=1.4, r=1.0)
train()
# ---- people, .62 tall. What swings is told by the use of a corner
class Plain(Clay):
    """the same shapes with far fewer triangles, for when people are a few pixels tall"""
    def lathe(s, x, y, z, prof, c, n=12, *a, **k): super().lathe(x, y, z, prof, c, max(4, int(n*.56+.5)), *a, **k)
    def tube(s, pts, r, c, n=6, f=PLAIN): super().tube([pts[0], pts[-1]], [r[0], r[-1]], c, 4, f)
    def ball(s, x, y, z, r, c, n=10, m=6, *a, **k):
        if r > .03: super().ball(x, y, z, r, c, n, 3, *a, **k)
    def box(s, x, y, z, w, h, d, c, b=0, f=PLAIN, skip=(), **k):
        a, e = w/2, d/2; s.faces([(x+i*a, y+j*h, z+q*e) for j in (0, 1) for i, q in ((-1, 1), (1, 1), (1, -1), (-1, -1))], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)], c, f, 20)
def man(k, skin_, hair, shirt, legs, shoes, kind, kit=Clay):
    if kit is Clay: man(k+'1', skin_, hair, shirt, legs, shoes, kind, Plain)
    c = kit(); dress = kind == 'dress'; lady = kind in ('dress', 'suit')
    c.ball(0, .525, 0, .068, skin_, 9, 6, BODY, 1.12)
    c.ball(0, .545, -.012, .08, hair, 9, 5, BODY, 1.0, .42, 1.0)          # hair on top and behind
    if lady: c.ball(0, .5, -.03, .078, hair, 8, 5, BODY, 1.15, .1, .9)
    if kind == 'beard': c.ball(0, .49, .022, .056, hair, 8, 4, BODY, .9, 0, .62)
    c.lathe(0, .42, 0, [(.03, 0), (.028, .05)], skin_, 6, BODY, cap=False)
    for sx in (-1, 1): c.ball(sx*.026, .532, .062, .011, '#20202c', 5, 3, BODY)
    wst = .062 if lady else .078
    c.loft([[(math.sin(t)*a, y, math.cos(t)*b) for t in np.linspace(0, 2*math.pi, 9, endpoint=False)] for y, a, b in ((.25, .086 if lady else .082, .06), (.3, wst, .05), (.38, .092, .058), (.425, .088, .05), (.445, .04, .03))], shirt, BODY, 70)
    if dress: c.lathe(0, .135, 0, [(.13, 0), (.125, .03), (.085, .13), (.064, .17)], ['#ffffff', shirt, shirt, shirt], 10, BODY, 70, sz=.85, cap=False); c.box(0, .295, 0, .14, .022, .115, '#ffffff', .006, BODY, skip=()); c.box(0, .395, .045, .09, .05, .025, '#ffffff', .01, BODY, skip=())
    elif kind == 'suit': c.lathe(0, .15, 0, [(.085, 0), (.09, .06), (.07, .14)], legs, 9, BODY, 70, sz=.8, cap=False); c.box(0, .37, .05, .035, .08, .015, '#5aa0f0', .006, BODY, skip=())
    else: c.box(0, .33, .05, .026, .1, .018, '#e02a2a', .006, BODY, skip=()); c.box(0, .225, 0, .15, .05, .1, legs, .02, BODY, skip=())
    lc = skin_ if lady else legs
    for sx, f in ((-1, LEGL), (1, LEGR)):
        x = sx*.04; c.tube([(x, .24, 0), (x, .13, .004), (x, .03, -.004)], (.034 if not lady else .026, .03 if not lady else .023, .025 if not lady else .019), lc, 6, f); c.box(x, 0, .018, .045, .035, .1, shoes, .014, f, skip=())
    for sx, f in ((-1, ARML), (1, ARMR)):
        x = sx*.1; c.tube([(x, .42, 0), (x+sx*.018, .33, .0), (x+sx*.014, .285, .03)], (.027, .023, .02), shirt if not dress else shirt, 6, f); c.ball(x+sx*.014, .262, .045, .021, skin_, 6, 4, f)
    keep(k, c, h=.62, r=.1)
man('boss', SKIN, '#3a2420', '#fbf9ff', '#5a2430', '#2c2028', 'beard')
man('lad', SKIN, '#7a4422', '#8fb312', '#1c8ed2', '#7a4a34', 'plain')
man('girl', SKIN, '#ffc814', '#f01a1a', '#f01a1a', '#2452b0', 'dress')
man('suit', SKIN, '#ffc61a', '#2e2e3e', '#2b2b3a', '#2050b0', 'suit')
# ---- bake and write
if __name__ == '__main__':
    out = sys.argv[1]; only = set(sys.argv[2:]); done = {}; import time; t0 = time.time()
    for k, (c, extra) in M.items():
        if only and k not in only: continue
        P, N, C, F = c.mesh(); ar = []
        for o, y in AROUND.get(k, ()): q = o.mesh()[0].copy(); q[:, 1] += y; ar.append(q)
        high = k.endswith(('_m', '_t', '_2', '_3', '_1')) or k in ('ball', 'magnet', 'column'); man_ = k.rstrip('1') in ('boss', 'lad', 'girl', 'suit'); big = k.split('_')[0] in ('tower', 'round', 'crown')
        A = bake(P, N, ar, floor=not high, reach=.25 if man_ else 2. if big else 1.1, n=24 if len(P) > 9000 else 40); A = 1-(1-A)*(1.0 if not man_ else .8); A = np.where(F == SKY, .58+.42*A, A); F = np.where(F == SKY, PLAIN, F); q = BRIGHT.get(k.split('_')[0], 0); A = q+(1-q)*A
        done[k] = (P, N, C, F, A, extra)
    pack(done, out); print('%.0f s' % (time.time()-t0))
