"""Guns, gold stands, horses and the siege engine of the cannon game. Each function builds one model around its own origin (y up, the player looks from +z) and returns its top bone.
Everything that can turn gold or gray in the game is made of plain materials with telling names: the game swaps their colours (see PAINT in shooter.html)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
def named(name, parent=None): return bone(name, parent)
def ring(r_in, r_out, h, m, par, M, seg=28, bev=.02): return lathe([(r_in, 0), (r_out-bev, 0), (r_out, bev), (r_out, h-bev), (r_out-bev, h), (r_in, h), (r_in, 0)], m, par, M, seg, 40, 'ring')
def barrel(par, M, r, L, body, lip, bore, seg=24, lipw=.16, thick=.26, back=True):
    """a gun barrel lying along y from 0 to L, its mouth at L: a lip around a dark bore one can look into"""
    q = r*(1-thick); lathe(([(0, 0), (r*.92, 0)] if back else [(r*.92, 0)])+[(r*.92, L-lipw)], body, par, M, seg, 40, 'barrel')
    lathe([(r*.92, L-lipw), (r, L-lipw+.012), (r, L-.02), (r-.02, L), (q+.015, L), (q, L-.02)], lip, par, M, seg, 35, 'lip'); lathe([(q, L-.02), (q*.98, L-.75), (0, L-.76)], bore, par, M, seg, 40, 'bore')
def blues(): return mat('body', '#1c70da', .34, 0, .5, coat=.6), mat('light', '#46a2f6', .30, 0, .5, coat=.7), mat('dark', '#0e48ae', .42, 0, .5, coat=.3), mat('bore', '#082668', .8)
AIM = lambda pitch, yaw=0: R('y', yaw)@R('x', 90-pitch)                # turns something that points up so that it points at the player, pitch degrees above level, yaw to the right
def small():
    """the first cannon: a fat silver barrel with a blue muzzle and a blue button behind, on a red-brown carriage with four pale rollers. It points away from the player."""
    root = named('root'); SIL = mat('silver', '#c9cfe2', .26, .25, .5, coat=.8); BL = mat('light', '#4f97ec', .3, 0, .5, coat=.7); OAK = mat('oak', '#b85a32', .5, 0, .4, coat=.25); OAK2 = mat('oak2', '#7a2f1c', .6); RIM = mat('rim', '#d8bfae', .5); HUB = mat('hub', '#3a2620', .6); BORE = mat('bore', '#1a1e2c', .8)
    for k in (1, -1):
        slab([(-.52, -.13), (.50, -.13), (.56, .0), (.53, .12), (.36, .22), (.10, .27), (-.20, .25), (-.42, .20), (-.54, .06)], .24, OAK, root, T(k*.44, .25, .02)@R('y', 90), .075, 4); box(.05, .09, .50, OAK2, root, T(k*.565, .27, .0), .015)
        for z in (-.40, .44): cyl(.19, .19, .20, RIM, root, T(k*.50, .19, z-.02)@R('x', 90), 28, .05); cyl(.105, .105, .03, HUB, root, T(k*.50, .19, z+.175)@R('x', 90), 20, .01); ball(.045, RIM, root, T(k*.50, .19, z+.20), 12)
    box(.72, .13, .28, OAK2, root, T(0, .22, .36), .03); box(.72, .13, .26, OAK2, root, T(0, .22, -.32), .03)
    g = named('gun', root); place(g, T(0, .56, .28)@R('x', -73))       # y = along the barrel, away from the player and a little up
    lathe([(0, -.22), (.13, -.21), (.24, -.15), (.315, -.03), (.345, .13), (.342, .30), (.31, .56), (.268, .86), (.252, 1.04)], SIL, g, None, 40, 60); lathe([(.243, 1.03), (.262, 1.04), (.275, 1.07), (.275, 1.27), (.262, 1.30), (.20, 1.30), (.185, 1.28), (.18, .8), (0, .8)], BL, g, None, 40, 35); lathe([(.181, 1.27), (.176, .75), (0, .75)], BORE, g, None, 28)
    torus(.256, .016, SIL, g, T(0, .985, 0), 40, 8)
    lathe([(0, -.24), (.06, -.235), (.12, -.21), (.155, -.17), (.16, -.13), (.13, -.10), (0, -.10)], BL, g, None, 28, 60); ball(.055, BL, g, T(0, -.26, 0), 16); return root
def gun6():
    """the blue gun of the second level: six barrels in an arch in front of an eight-cornered housing, four rollers along its back"""
    root = named('root'); A, L, D, B = blues(); g = named('gun', root)
    arch = lambda w, h, c, y0=.12: [(-w, y0), (w, y0), (w, h-c*1.05), (w-c, h), (-w+c, h), (-w, h-c*1.05)]
    o, i = arch(.96, 1.40, .52), arch(.66, 1.08, .38, .28); n = len(o)
    # the thick frame with a sunken panel, facing the player
    v = [(x, y, .84) for x, y in o]+[(x, y, .84) for x, y in i]+[(x, y, .66) for x, y in i]+[(x*.94, y*.97, -.30) for x, y in o]; f = [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[(n+k, n+(k+1) % n, 2*n+(k+1) % n, 2*n+k) for k in range(n)]+[tuple(2*n+k for k in range(n))]+[(3*n+k, 3*n+(k+1) % n, (k+1) % n, k) for k in range(n)]+[tuple(3*n+k for k in range(n))[::-1]]
    bevel(mesh(v, f, A, g, R('x', -14)@T(0, .0, 0)), .028, 3, 25); M = R('x', -14)
    slab([(-.44, 0), (.44, 0), (.34, .20), (-.34, .20)], .10, L, g, M@T(0, .86, .70), .025); box(1.16, .10, .10, D, g, M@T(0, .36, .69), .03)
    ring(.125, .20, .10, A, g, M@T(0, .60, .66)@R('x', 90), 32); cyl(.14, .14, .04, D, g, M@T(0, .60, .65)@R('x', 90), 24, .01)
    for a in (0, 90): box(.045, .32, .05, L, g, M@T(0, .60, .765)@R('z', a), .012)
    for x, y, L_, r in ((-.272, 1.16, 1.36, .272), (.272, 1.16, 1.36, .272), (-.66, .94, 1.12, .225), (.66, .94, 1.12, .225), (-.86, .56, .96, .215), (.86, .56, .96, .215)): barrel(g, T(x, y, .28)@R('x', -80), r, L_, A, L, B, 26, .24)
    box(1.72, .30, 1.42, D, root, T(0, .24, .08), .06); box(1.86, .16, .34, A, root, T(0, .30, .72), .05)
    for x in (-.66, -.22, .22, .66): cyl(.205, .205, .26, A, root, T(x, .205, .70)@R('x', 90), 28, .03); ring(.10, .185, .05, L, root, T(x, .205, .955)@R('x', 90), 28, .015); cyl(.10, .10, .02, B, root, T(x, .205, .955)@R('x', 90), 20)
    return root
def pack_():
    root = named('root'); g = named('gun', root); A = mat('gold', '#f0a828', .26, .62, .5, coat=.5); L = mat('gold2', '#ffd873', .24, .5, .5, coat=.6); D = mat('gold3', '#c9781a', .34, .5, .5, coat=.3); B = mat('bore', '#4a1c06', .9); return root, g, A, L, D, B
def pack():
    """what stands on the stand marked 10: nine barrels held together by a strap"""
    root, g, A, L, D, B = pack_(); place(g, T(-.80, 1.12, -.78)@AIM(17, 40)@S(1.17)); s, q = .425, .368
    for k in range(3):
        for i in range(3): barrel(g, T((i-1)*s+(k-1)*s/2, .06*((i*2+k) % 3), (k-1)*q), .208, 2.0, A, L, B, 24, .12)
    w, h, c = 1.02, .74, .36; o = [(-w, -h+c), (-w+c*.7, -h), (w-c*.9, -h), (w, -h+c*.6), (w+.08, h-c), (w-c*.6, h), (-w+c*.9, h), (-w-.06, h-c*.6)]; n = len(o); i = [(x*.88, z*.86) for x, z in o]
    v = [(x, y, z) for y in (.22, .78) for x, z in o]+[(x, y, z) for y in (.22, .78) for x, z in i]; f = [(k, (k+1) % n, n+(k+1) % n, n+k) for k in range(n)]+[(2*n+k, 3*n+k, 3*n+(k+1) % n, 2*n+(k+1) % n) for k in range(n)]+[(n+k, n+(k+1) % n, 3*n+(k+1) % n, 3*n+k) for k in range(n)]+[(k, 2*n+k, 2*n+(k+1) % n, (k+1) % n) for k in range(n)]
    o = mesh(v, f, L, g); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); bevel(o, .03, 3, 25)
    box(1.5, .5, .5, D, root, T(-.55, .50, -.85)@R('y', 36), .06); return root
def drum(scale=1.):
    """what stands on the stand marked 300: nineteen barrels in a honeycomb, held by two great rings, on a cradle"""
    root, g, A, L, D, B = pack_(); place(g, T(.10, 1.72, -.62)@AIM(29, -31)); s = .53; k = 0
    for r in range(-2, 3):
        n = 5-abs(r)
        for i in range(n): barrel(g, T((i-(n-1)/2)*s, .07*((k*7) % 4)/3, r*s*.866), .262, 1.72, A, L, B, 26, .13); k += 1
    ring(1.16, 1.52, .34, L, g, T(0, .12, 0), 56, .06); ring(1.10, 1.40, .20, A, g, T(0, .60, 0), 56, .05); torus(1.44, .075, L, g, T(0, .92, 0), 56, 12); cyl(1.22, 1.36, .62, A, g, T(0, -.36, 0), 56, .08); ring(1.0, 1.50, .16, L, g, T(0, -.50, 0), 56, .05); cyl(.80, 1.12, .30, D, g, T(0, -.72, 0), 48, .06)
    for a in range(0, 360, 45): box(.16, .30, .10, D, g, R('y', a)@T(0, .28, 1.53), .025)
    # the cradle: a turntable, two cheeks with a bolt, a prop behind
    cyl(1.10, 1.02, .22, D, root, T(0, .10, -.45), 48, .05); ring(.70, 1.18, .12, L, root, T(0, .10, -.45), 48, .03)
    for k in (1, -1):
        M = T(.02, 0, -.55)@R('y', -31); slab([(-.52, .10), (.62, .10), (.50, .55), (.30, 1.18), (.05, 1.42), (-.22, 1.32), (-.40, .75)], .22, A, root, M@T(k*1.30, .06, .10)@R('y', 90), .05); cyl(.24, .24, .12, L, root, M@T(k*1.42, 1.06, .0)@R('z', -k*90), 28, .03); cyl(.12, .12, .05, D, root, M@T(k*1.54, 1.06, .0)@R('z', -k*90), 20, .015); box(.34, .30, .62, D, root, M@T(k*1.28, .28, .62), .06); cyl(.10, .10, .34, L, root, M@T(k*1.11, .33, .80)@R('z', 90) if k < 0 else M@T(1.45, .33, .80)@R('z', 90), 18, .02)
    return root
def big():
    """the same nineteen barrels in blue, on wheels of its own: the gun of the third level. It points away from the player."""
    root = named('root'); A, L, D, B = blues(); g = named('gun', root); place(g, T(0, 1.42, .38)@R('x', -62)); s = .44; k = 0
    for r in range(-2, 3):
        n = 5-abs(r)
        for i in range(n): barrel(g, T((i-(n-1)/2)*s, .06*((k*7) % 4)/3, r*s*.866), .218, 1.62, A, L, B, 22, .14); k += 1
    ring(.95, 1.26, .30, A, g, T(0, .30, 0), 48, .06); torus(1.20, .065, L, g, T(0, .74, 0), 48, 10); cyl(1.02, 1.14, .55, D, g, T(0, -.22, 0), 48, .08); cyl(.62, .98, .26, A, g, T(0, -.48, 0), 40, .06); ring(.20, .42, .12, L, g, T(0, -.60, 0), 32, .03); cyl(.21, .21, .06, D, g, T(0, -.56, 0), 24, .02)
    for a in (0, 90): box(.60, .06, .07, L, g, T(0, -.60, 0)@R('y', a), .015)
    for k in (1, -1):
        slab([(-.95, .0), (.90, .0), (.98, .30), (.60, .52), (.32, 1.22), (.0, 1.46), (-.30, 1.30), (-.62, .60), (-1.0, .34)], .24, A, root, T(k*1.22, .16, .10)@R('y', 90), .055); cyl(.25, .25, .12, L, root, T(k*1.32, 1.36, .10)@R('z', -k*90), 28, .03)
        for z in (-.55, .15, .85): cyl(.27, .27, .26, D, root, T(k*1.30, .27, z)@R('z', -k*90), 28, .05); cyl(.13, .13, .06, L, root, T(k*1.55, .27, z)@R('z', -k*90), 20, .015)
    box(2.3, .28, 1.9, D, root, T(0, .32, .12), .06); return root
def stand(w=2.65, d=2.8, h=.32):
    """a flat gold stand with a raised rim; the game writes the number on it"""
    root, g, A, L, D, B = pack_(); box(w, h*.55, d, D, root, T(0, h*.275, 0), .03); box(w-.10, h*.5, d-.10, A, root, T(0, h*.70, 0), .05)
    for x, z, a, b in ((0, d/2-.13, w-.20, .09), (0, -d/2+.13, w-.20, .09), (w/2-.13, 0, .09, d-.20), (-w/2+.13, 0, .09, d-.20)): box(a, .07, b, L, root, T(x, h*.95+.012, z), .02)
    box(w+.02, .08, .07, L, root, T(0, h*.55, d/2), .02); return root
def standL(): return stand(2.65)
def standR(): return stand(2.90)
def horse():
    """a horse under a blanket that covers its haunches and chest. It faces +x, its hooves at y 0, .92 high at the withers"""
    root = named('root'); H = mat('hide', '#9a5a34', .5, 0, .4, coat=.2); H2 = mat('hide2', '#c08a60', .55); Y = mat('cloth', '#f0c312', .55, 0, .4, sheen=.3); Y2 = mat('trim', '#fff0a0', .5); SA = mat('saddle', '#5a2c1c', .5, 0, .4, coat=.3); MA = mat('mane', '#2a1a18', .7); HF = mat('hoof', '#241a18', .6)
    body = named('body', root)
    lathe([(0, -.62), (.10, -.61), (.20, -.55), (.265, -.42), (.27, -.25), (.245, -.02), (.25, .18), (.265, .34), (.235, .48), (.14, .57), (0, .60)], H, body, T(0, .66, 0)@R('z', -90)@S(1.05, 1, .92), 32, 70)
    # the blanket: over the back half and around the chest, down to the knees, with a pale hem
    def skirt(x0, x1, top, drop, m, n=22):
        p = [];
        for i in range(n+1):
            a = math.pi*(i/n-.5)*2; s = math.sin(a/2*1.0); p.append(a)
        v = []; k = 10
        for j in range(k+1):
            x = x0+(x1-x0)*j/k; w = .285-.02*abs(j/k-.5)*2
            for side in (-1, 1):
                for i in range(9): t = i/8; ang = t*math.pi/2; y = top-w*.95*(1-math.cos(ang)) if t < 1 else top-w*.95; z = side*w*math.sin(ang); v.append((x, y, z))
                v.append((x, top-w*.95-drop*.5, side*(w+.025+.012*math.sin(j*2.2)))); v.append((x, top-w*.95-drop, side*(w+.05+.02*math.sin(j*2.2+1))))
        r = 11; f = []
        for j in range(k):
            for s_ in range(2):
                for i in range(r-1): a = j*2*r+s_*r+i; b = a+2*r; f.append((a, a+1, b+1, b) if s_ else (a, b, b+1, a+1))
        o = mesh(v, f, m, body, None, 70, 'skirt'); o.data.materials.append(Y2)
        for q, c in zip(o.data.polygons, f):
            if (c[0] % r) == r-2: q.material_index = 1
        bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return solid(o, .02, 1)
    skirt(-.60, -.10, .955, .26, Y); skirt(.22, .52, .93, .24, Y); box(.10, .05, .56, Y2, body, T(-.08, .925, 0), .02)
    lathe([(0, .10), (.14, .095), (.20, .05), (.215, -.02), (.20, -.06), (0, -.05)], SA, body, T(.06, .93, 0)@S(.95, 1, 1.15), 28, 60); tube([(-.10, 1.0, -.12), (-.145, 1.07, 0), (-.10, 1.0, .12)], .035, SA, body, None, 10); ball(.04, SA, body, T(.20, 1.02, 0), 14)
    # neck, head, ears, mane
    n = named('neck', body); place(n, T(.44, .80, 0))
    tube([(-.10, -.10, 0), (.05, .10, 0), (.17, .27, 0), (.27, .42, 0), (.34, .50, 0)], [.215, .19, .155, .125, .11], H, n, None, 18, .82); h = named('head', n); place(h, T(.31, .48, 0)@R('z', -48))
    lathe([(0, -.10), (.075, -.09), (.115, -.02), (.12, .06), (.10, .17), (.075, .28), (.072, .36), (.055, .41), (0, .425)], H, h, R('z', -90)@S(1.1, 1, .82), 24, 70); lathe([(0, 0), (.078, 0), (.082, .08), (.06, .125), (0, .14)], H2, h, T(.29, -.002, 0)@R('z', -90)@S(1.1, 1, .85), 20, 70)
    for k in (1, -1): spike(.032, .14, H, h, T(-.02, .11, k*.06)@R('z', 28)@R('x', k*12), 10); ball(.02, HF, h, T(.10, .055, k*.088), 10); tube([(.02, .03, k*.105), (.16, .0, k*.09), (.30, .02, k*.07)], .012, SA, h, None, 6)
    pts = [(-.13, .22, 0), (.0, .40, 0), (.10, .54, 0), (.20, .66, 0), (.31, .70, 0), (.40, .66, 0)]; tube(pts, [.05, .075, .08, .075, .06, .03], MA, n, None, 12, .55)
    for i, (x, y) in enumerate(((-.08, .30), (.03, .44), (.13, .57), (.23, .67))): spike(.055, .20, MA, n, T(x, y, 0)@R('z', 62-i*8)@S(1, 1, .6), 8)
    tube([(-.58, .84, 0), (-.70, .86, 0), (-.80, .74, 0), (-.83, .56, .01), (-.79, .36, .0)], [.05, .075, .09, .075, .02], MA, body, None, 14)
    for nm, x, z in (('fl', .36, .13), ('fr', .36, -.13), ('bl', -.40, .14), ('br', -.40, -.14)):
        t = named(nm, body); place(t, T(x, .58, z)); back = nm[0] == 'b'; limb((0, .05, 0), (.02 if back else 0, -.24, 0), .115 if back else .09, .058, H, t); limb((.02 if back else 0, -.24, 0), (-.02 if back else 0, -.46, 0), .056, .045, H, t); cyl(.075, .058, .10, HF, t, T(-.02 if back else 0, -.58, 0), 18, .02)
    return root
def tower():
    """the siege engine: a long cart with three steel beaks in front (at -x), a plank deck for the crew and a watch tower. Its own middle is at x 0, z 0; the player looks at its long side."""
    root = named('root'); W = mat('wood', '#b5603c', .6, 0, .4); W2 = mat('wood2', '#8a3f28', .65); W3 = mat('wood3', '#d8906a', .55); DK = mat('deck', '#a45a3c', .65); ST = mat('iron', '#aab0bd', .36, .45, .5); ST2 = mat('iron2', '#6d7280', .45, .35, .5); BK = mat('shade', '#33231e', .8)
    B = lambda w, h, d, x, y, z, m=W, rz=0, bev=.02, ry=0, rx=0: box(w, h, d, m, root, T(x, y, z)@R('y', ry)@R('z', rz)@R('x', rx), bev)
    # the bed of the cart
    for z in (-.50, .50): B(2.75, .17, .12, .10, .42, z, W); B(2.75, .05, .14, .10, .525, z, W3)
    for x in (-1.1, -.5, .3, .9, 1.4): B(.12, .13, 1.0, x, .40, 0, W2)
    for i in range(3): B(1.26, .05, .315, -.62, .545, (i-1)*.32, DK, bev=.008)
    B(.07, .11, 1.08, -1.25, .56, 0, W3); B(1.30, .07, .06, -.60, .58, -.50, W3); B(1.30, .07, .06, -.60, .58, .50, W3)
    for x in (-.95, .18, 1.30):
        cyl(.05, .05, 1.35, ST2, root, T(x, .29, -.675)@R('x', 90), 14, .01)
        for k in (1, -1):
            M = T(x, .29, k*.62)@R('x', k*90); r = .29 if x != .18 else .22; ring(r*.78, r, .15, W2, root, M, 32, .03); cyl(r*.80, r*.80, .10, W, root, M@T(0, .01, 0), 28); cyl(.075, .06, .19, ST2, root, M, 16, .02)
            for a in range(0, 360, 72): cyl(r*.19, r*.19, .02, BK, root, M@R('y', a+20)@T(r*.50, .098, 0), 12)
    # the prow: an iron-bound board leaning forward, three beaks
    M = T(-1.34, .52, 0)@R('z', 16); box(.12, .56, 1.12, ST2, root, M, .03);
    for y in (-.22, .22): box(.16, .07, 1.16, ST, root, M@T(0, y, 0), .02)
    for z in (-.55, .55): box(.17, .60, .08, ST, root, M@T(0, 0, z), .02)
    for z, y, a in ((-.37, .10, -9), (.02, .02, 0), (.39, -.10, 9)): Q = M@T(-.04, y-.05, z)@R('y', a)@R('z', 97); cyl(.205, .185, .08, ST2, root, Q, 16, .02); spike(.18, .56, ST, root, Q@T(0, .05, 0), 14)
    # the tower: four leaning posts with cross beams, a boxed upper room, a rim with a floor inside
    cart = root; root = named('top', cart); cx = .50; place(root, T(cx-.10, .5, 0)@S(.80, 1.3, .80)@T(-cx, -.5, 0))
    lo, hi = .39, .30; y0, y1 = .50, 1.26
    for a in (-1, 1):
        for b in (-1, 1): tube([(cx+a*lo, y0, b*lo), (cx+a*hi, y1, b*hi)], .055, W, root, None, 8)
    for y, m in ((.60, W), (.92, W3), (1.26, W)):
        s_ = lo+(hi-lo)*(y-y0)/(y1-y0)
        for b in (-1, 1): B(s_*2+.16, .085, .085, cx, y, b*s_, m); B(.085, .085, s_*2+.16, cx+b*s_, y, 0, m)
    for i in range(4): B(.13, .64, .03, cx-.22+i*.147, .90, .30, W2, bev=.008, rx=-6); B(.03, .64, .13, cx+.30, .90, -.22+i*.147, W2, bev=.008); B(.03, .64, .13, cx-.30, .90, -.22+i*.147, W2, bev=.008)
    for i in range(4):
        for b in (-1, 1): B(.150, .50, .05, cx-.236+i*.157, 1.55, b*.33, W if i % 2 else W2, bev=.012); B(.05, .50, .150, cx+b*.33, 1.55, -.236+i*.157, W if i % 2 else W2, bev=.012)
    for a in (-1, 1):
        for b in (-1, 1): B(.10, .62, .10, cx+a*.34, 1.56, b*.34, W3)
    for y in (1.33, 1.80):
        for b in (-1, 1): B(.84, .09, .09, cx, y, b*.37, W3); B(.09, .09, .84, cx+b*.37, y, 0, W3)
    B(.62, .04, .62, cx, 1.70, 0, DK)
    for b in (-1, 1): B(.92, .13, .11, cx, 1.90, b*.40, ST2, bev=.025); B(.11, .13, .92, cx+b*.40, 1.90, 0, ST2, bev=.025)
    for a in (-1, 1):
        for b in (-1, 1): B(.13, .16, .13, cx+a*.40, 1.905, b*.40, ST2, bev=.025)
    # a short beak over the deck, a ladder that leans on the back
    cyl(.055, .055, .14, ST2, root, T(cx-.38, 1.56, -.04)@R('z', 90), 10); spike(.10, .36, ST, root, T(cx-.50, 1.56, -.04)@R('z', 90), 12)
    for b in (-1, 1): tube([(1.55, .50, b*.30), (cx+.34, 1.30, b*.24)], .05, W3, root, None, 8); tube([(1.45, .52, b*.46), (cx+.30, .62, b*.42)], .045, W, root, None, 8)
    for i in range(6): t = (i+.5)/6; B(.10, .035, .56-.1*t, 1.55+(cx+.34-1.55)*t, .53+.78*t, 0, DK, 34, .01)
    root = cart; B(.50, .12, 1.06, 1.42, .47, 0, W2); B(.12, .26, 1.10, 1.52, .47, 0, W, bev=.03); return root
MODELS = dict(small=small, gun6=gun6, pack=pack, drum=drum, big=big, standL=standL, standR=standR, horse=horse, tower=tower)
from fork import MODELS as more; MODELS.update(more)          # the forked road has its models in a file of its own
from keg import MODELS as more; MODELS.update(more)           # and so has the bridge with the two barrels
from watch import MODELS as more; MODELS.update(more)         # and the watchtower road
from skull import MODELS as more, hollow; MODELS.update(more)         # and the road of the skeleton
from rift import MODELS as more; MODELS.update(more)          # and the broken road
from burg import MODELS as more; MODELS.update(more)          # and the castle wall
from garden import MODELS as more; MODELS.update(more)        # and the garden with the hedges
from gold import MODELS as more; MODELS.update(more)          # and the road with the golden bars
from plaza import MODELS as more; MODELS.update(more)         # and the wheat plaza
