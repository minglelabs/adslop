"""The red colossus of the watchtower road: a stooping knight in crimson plate, both shoulders bristling with spikes, a steel helmet whose visor hangs low over two glowing eyes, short legs, a ragged cape and a lance as thick as a tree.
He is 3 high and faces the player; the game turns his joints (see colossus() in shooter.html). watch.py lists him with the other things of that road, test_watch.py takes his picture:
blender -b --factory-startup -P test_watch.py -- out.png colossus 20 260 4 4.4"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
def named(name, parent=None, M=None):
    b = bone(name, parent)
    if M is not None: place(b, M)
    return b
def sheet(fn, nu, nv, m, par, M=None, thick=0., smooth=60):
    """a surface given as fn(u, v), u and v from 0 to 1, made thick"""
    nu, nv = sides(nu, 4), sides(nv, 3); n = nv+1; v = [fn(i/nu, j/nv) for i in range(nu+1) for j in range(n)]; f = [(i*n+j, (i+1)*n+j, (i+1)*n+j+1, i*n+j+1) for i in range(nu) for j in range(nv)]
    o = mesh(v, f, m, par, M, smooth, 'sheet'); return solid(o, thick) if thick else o
def track(xs, ys): return lambda t: float(np.interp(t, xs, ys))
D2 = math.radians
def shoulder(g, k, RED, DRED, ST, SD, DK):
    """a plate bent over the shoulder from the breast over the top to the back, a steel rim around it, a second steel plate under it, and the spikes. k = 1 his left one, -1 his right one"""
    def surf(p, q, out=0.):                        # p: -1 at the neck, 1 outside; q: -1 low in front, 1 low behind
        a = q*D2(108); s = min(1.3, abs(q))**1.7; x = .10+.31*p*(1-.24*s)-.07*s; b = 1-.10*(p-.1)**2-.13*max(0, p)**3; return (k*x, (.44*b+out)*math.cos(a)-.05*max(0, p)**2, -(.50*b+out)*math.sin(a))
    sq = lambda s, t, w=1.: (s*w*math.sqrt(1-.30*t*t), t*w*math.sqrt(1-.30*s*s))
    def edge(w, out, n=11): e = [i/n*2-1 for i in range(n)]; return [surf(*sq(s, t, w), out) for s, t in [(x, -1) for x in e]+[(1, x) for x in e]+[(-x, 1) for x in e]+[(-1, -x) for x in e]]
    sheet(lambda u, v: surf(*sq(u*2-1, v*2-1)), 16, 30, RED, g, None, .045); tube(edge(1.0, .006), .040, ST, g, None, 12, .8, True)
    low = lambda p, q: (p*1.10+.10, q*1.07); sheet(lambda u, v: surf(*low(*sq(u*2-1, v*2-1)), -.055), 14, 26, SD, g, None, .03)
    e = [i/11*2-1 for i in range(11)]; tube([surf(*low(*sq(s, t)), -.050) for s, t in [(x, -1) for x in e]+[(1, x) for x in e]+[(-x, 1) for x in e]+[(-1, -x) for x in e]], .026, ST, g, None, 8, 1., True)
    def on(p, q, out=0.):
        h = 1e-3; a = Vector(surf(p, q)); n = (Vector(surf(p+h, q))-a).cross(Vector(surf(p, q+h))-a).normalized(); n = n if n.dot(a-Vector((k*.10, 0, 0))) > 0 else -n; M = Vector((0, 1, 0)).rotation_difference(n).to_matrix().to_4x4(); M.translation = a+n*out; return M
    for p, q, r, h in ((-.05, -.10, .106, .37), (.12, -.44, .104, .30), (.02, -.74, .082, .23), (.62, -.16, .086, .27), (-.10, .24, .098, .33), (.10, .58, .092, .27), (.60, .30, .074, .22)): M = on(p, q); cyl(r*1.10, r*1.02, .028, DRED, g, M, 22, .008); spike(r, h, ST, g, M@T(0, .02, 0), 22)
    for p, q in ((-.50, -.82), (.50, -.80), (-.55, .80), (.5, .78)): ball(.026, ST, g, on(p, q, .02), 12)
def fist(h, k, GL, ST, SD, open_=0.):
    """a big dark gauntlet, thumb inside; small spikes along its outer edge"""
    lathe([(.120, .15), (.178, .13), (.188, .05), (.160, -.03), (.12, -.05)], GL, h, None, 28, 50); ball(1, GL, h, T(0, -.10, .01)@S(.165, .155, .135), 26)
    for i in range(4):
        x = -.108+i*.072; b = open_*(.5+.3*(i % 2)); tube([(x, -.13, .055), (x*1.05, -.215, .105-.03*b), (x*1.05, -.275-.05*b, .055), (x, -.270-.09*b, -.03-.02*b), (x*.95, -.205-.12*b, -.065)], [.044, .050, .047, .041, .032], GL, h, None, 11)
    tube([(-k*.13, -.06, .07), (-k*.185, -.14, .10), (-k*.150, -.215, .13), (-k*.07, -.235, .145)], [.048, .052, .046, .034], GL, h, None, 11); ball(.030, ST, h, T(k*.03, -.03, .165), 12)
    for i in range(4): spike(.026, .10, SD, h, T(k*.155, .02-.075*i, -.03)@R('z', -k*(80+9*i)))
def colossus():
    RED = mat('red', '#c20f1f', .32, 0, .6, coat=.75); DRED = mat('dred', '#860717', .42, 0, .5, coat=.35); CL = mat('cloth', '#a90d1b', .78, sheen=.4); ST = steel('steel', '#d6dee9', .27); SD = steel('steel2', '#93a4ba', .36); DK = mat('dark', '#2b2d35', .55, .1, .4); BK = mat('black', '#08090d', .75)
    GL = mat('glove', '#20232c', .34, .1, .5, coat=.5); WD = mat('wood', '#5c5452', .46, .1, .5, coat=.25); FC = mat('face', '#33080c', .7); EY = mat('eye', '#ffcf86', .6); SO = mat('sole', '#1d3f9c', .6)
    root = named('root'); hip = named('hip', root, T(0, .94, 0)); chest = named('chest', hip, T(0, .10, 0))
    # ---- the hips: mail, a skirt of torn cloth, a plate with rivets on each side, the long cloth in front
    lathe([(0, .14), (.36, .13), (.41, .03), (.385, -.12), (.26, -.22), (0, -.25)], DK, hip, S(1.02, 1, .84), 32)
    for i, a in enumerate((-150, -112, -74, -40, 40, 74, 112, 150, 180)): w = .15+.03*(i % 3); slab([(-w, .05), (w, .05), (w*.96, -.13), (w*.5, -.25-.05*(i % 2)), (.02, -.17), (-w*.55, -.29), (-w*.97, -.14)], .035, CL, hip, R('y', a)@T(0, .07, .40-.05*abs(math.sin(D2(a))))@R('x', -13), .012, 2)
    for k in (1, -1):
        p = T(k*.335, -.07, .13)@R('y', k*52)@R('x', -15); box(.25, .25, .06, SD, hip, p, .022, 2, .9); box(.20, .055, .075, ST, hip, p@T(0, .10, .005), .015, 2)
        for x in (-.075, .075): ball(.021, ST, hip, p@T(x, -.06, .034), 10)
    fl = named('flap', hip, T(0, .04, .375)); slab([(-.20, .03), (.20, .03), (.18, -.20), (.185, -.45), (.165, -.72), (.09, -.66), (.055, -.80), (-.035, -.74), (-.12, -.83), (-.15, -.70), (-.145, -.42), (-.18, -.20)], .040, CL, fl, None, .013, 2)
    # ---- the chest: a belly of red leather with a seam, a belt, over it the breastplate with its curved lower edge, a fold of cloth with two buttons under the chin
    trunk = named('trunk', chest, S(1.03, 1.24, 1.03)); lathe([(0, -.10), (.36, -.10), (.392, -.02), (.40, .10), (.435, .26), (.46, .42), (.40, .60), (0, .70)], RED, trunk, S(1.03, 1, .84), 44, 60, wave=lambda a, t, r: r*(1+.03*math.cos(2*a)))
    lathe([(.36, -.065), (.415, -.060), (.430, -.01), (.425, .045), (.405, .060), (.37, .06)], DRED, trunk, S(1.04, 1, .87), 44, 40); slab([(-.07, -.05), (.05, -.055), (.02, -.005), (.075, .01), (.06, .055), (-.045, .05), (-.02, .0), (-.08, -.01)], .03, CL, trunk, T(.10, -.003, .372)@R('y', 14), .008, 2)
    ry = track([.18, .30, .44, .58, .72, .84, .93, .97], [.445, .50, .555, .575, .55, .46, .33, .25]); A = D2(122)
    def breast(u, v, out=0.): a = (u*2-1)*A; lo = .20+.17*min(1, abs(a)/1.5)**1.6; y = lo+(.97-lo)*v; r = ry(y)+out; return (r*1.04*math.sin(a), y, r*.82*math.cos(a)*(1+.05*math.exp(-(a/.30)**2)))
    sheet(breast, 40, 18, RED, trunk, None, .035); tube([breast(i/30, .004, .008) for i in range(31)], .021, DRED, trunk, None, 8)
    tube([(.004, y, ry(y)*.82*1.05+.018) for y in np.linspace(.24, .60, 9)], .0085, BK, trunk, None, 6)                                                               # the seam in the middle
    lathe([(0, .10), (.30, .10), (.44, .28), (.53, .48), (.545, .66), (.47, .82), (.34, .92), (0, .95)], DRED, trunk, S(1.0, 1, .78)@T(0, 0, -.02), 36)
    lathe([(.24, .86), (.36, .80), (.435, .84), (.445, .91), (.38, .97), (.27, .985)], CL, trunk, T(0, .0, .03)@R('x', 8)@S(1, 1, .92), 40, 60)                             # the collar
    c = spline([(-.40, .80, .24), (-.33, .705, .405), (-.18, .585, .505), (0, .54, .535), (.18, .585, .505), (.33, .705, .405), (.40, .80, .24)], 5); tube(c, [.045+.030*math.sin(i/(len(c)-1)*math.pi) for i in range(len(c))], CL, trunk, None, 12)
    for k in (1, -1): ball(.078, RED, trunk, T(k*.335, .735, .425), 20)
    # ---- the cape, torn at its end
    cp = named('cape', chest, T(0, .99, -.37)); tooth = lambda u: .16*abs(math.sin(u*math.pi*3.5))+.10*(math.sin(u*17+1) > .2)
    sheet(lambda u, v: ((u-.5)*(.74+.46*v), .06-(1.22-tooth(u)*(v > .97))*v, -.05-.16*v-.05*math.sin(u*math.pi*5)*v+.10*(2*u-1)**2*(1-v)), 28, 12, CL, cp, None, .034)
    # ---- the head
    h = named('head', chest, T(0, 1.13, .17)@R('x', -4)); h = named('helm', h, S(.88)); Z = 1.08
    lathe([(0, .825), (.070, .818), (.140, .790), (.208, .730), (.262, .650), (.303, .550), (.328, .440), (.338, .340), (.334, .26)], ST, h, S(1, 1, Z), 44, 60)
    lathe([(.330, .32), (.334, .20), (.322, .06), (.298, -.05), (.265, -.10)], ST, h, R('y', 180)@S(1, 1, Z), 30, 60, sweep=190)
    vy, vr = track([0, .08, .22, .45, .70, .90, 1], [.660, .625, .555, .445, .330, .245, .210]), track([0, .08, .22, .45, .70, .90, 1], [.262, .293, .322, .352, .374, .400, .414])
    visor = lambda u, v, o=0.: (lambda a: ((vr(v)+o)*math.sin(a), vy(v)-.030*math.cos(a)*v**3, (vr(v)+o)*Z*math.cos(a)))((u*2-1)*D2(102)); sheet(visor, 36, 12, ST, h, None, .035); tube([visor(i/28, 1) for i in range(29)], .020, ST, h, None, 8)
    for a, w in ((-46, .088), (-15.5, .118), (15.5, .118), (46, .088)): q = D2(a); r = .3485; box(w, .235, .05, BK, h, T(r*math.sin(q), .432, r*Z*math.cos(q)+.002)@R('y', a)@R('x', -14), .014, 2, .82)
    ball(1, FC, h, T(0, .06, .02)@S(.29, .25, .305), 28)
    for k in (1, -1):
        slab([(-.078, .012), (-.02, .020), (.03, .020), (.078, .012)]+[(.076*math.cos(b), -.066*math.sin(b)) for b in np.linspace(.25, math.pi-.25, 8)], .03, EY, h, T(k*.122, .098, .305)@R('y', k*20)@R('x', 8)@R('z', k*11), .006, 2)
        cyl(.082, .074, .060, SD, h, T(k*.335, .31, .03)@R('z', -k*90), 24, .014); spike(.062, .25, ST, h, T(k*.385, .31, .03)@R('z', -k*90), 20); spike(.042, .16, ST, h, T(k*.195, .690, .13)@R('z', -k*38)@R('x', 20), 16); ball(.024, ST, h, T(k*.105, .708, .200), 10); ball(.022, ST, h, T(k*.235, .640, .125), 10)
    top, bot = track([0, .4, .8, 1.2, 1.6, 2.1], [.000, .015, .070, .150, .220, .270]), track([0, .35, .8, 1.3, 2.1], [-.350, -.300, -.170, -.03, .06]); br = track([0, .4, .75, 1], [.378, .376, .336, .240])
    def bevor(u, v, o=0.): a = (u*2-1)*D2(118); b = abs(a); y = top(b)+(bot(b)-top(b))*v; r = br(v*(1-.35*min(1, b/1.6)))+o; return (r*math.sin(a), y, r*1.17*math.cos(a)*(1+.05*math.exp(-(a/.22)**2)))
    sheet(bevor, 32, 10, ST, h, None, .050); tube([bevor(i/28, 0) for i in range(29)], .026, ST, h, None, 8); slab([(-.012, .05), (.012, .05), (.004, -.05), (-.006, -.02)], .02, BK, h, T(-.10, -.055, .392)@R('y', -15)@R('z', 24), .002, 1)
    dome = [(.350*math.cos(b), .37+.455*math.sin(b)) for b in np.linspace(D2(46), D2(158), 13)]; hi = track([0, .10, .45, .72, .90, 1], [.040, .095, .125, .140, .125, .050]); crest = [(z*(1+hi(i/12)/.44), .37+(y-.37)*(1+hi(i/12)/.44)) for i, (z, y) in enumerate(dome)]
    slab([(z*.96, .37+(y-.37)*.96) for z, y in dome]+crest[::-1], .076, SD, h, R('y', -90), .014, 2); tube([(0, y, z) for z, y in crest], .046, ST, h, None, 10, .62)
    # ---- the shoulders and the arms
    for n, k in (('l', 1), ('r', -1)):
        shoulder(named('plate'+n, named('pad'+n, chest, T(k*.61, .95, .02)@R('z', -k*13)), S(1.19)), k, RED, DRED, ST, SD, DK)
        u = named('arm'+n, chest, T(k*.69, .93, .02)@R('z', k*18)); limb((0, 0, 0), (0, -.42, 0), .175, .150, SD, u)
        for i in range(3): lathe([(.15, -.075), (.224-.010*i, -.068), (.236-.010*i, 0), (.205-.008*i, .06), (.15, .065)], ST, u, T(0, -.10-i*.115, 0), 28)
        f = named('fore'+n, u, T(0, -.44, 0)@R('x', -28)); ball(.160, SD, f, None, 22); lathe([(.14, -.06), (.165, -.12), (.172, -.24), (.158, -.36), (.12, -.38)], ST, f, None, 28, 60)
        sw = lambda a, v, o=0.: (lambda r: (k*r*math.cos(a), .075-.33*v-.05*abs(math.sin(a*1.6))*v, r*math.sin(a)))(.215+.035*math.sin(v*math.pi)+o)      # a red plate around the outer side of the forearm
        sheet(lambda s, v: sw((s*2-1)*D2(104), v), 20, 8, RED, f, None, .038); tube([sw((i/20*2-1)*D2(104), 1) for i in range(21)], .017, ST, f, None, 8); M = T(k*.235, -.075, .02)@R('z', -k*88); cyl(.094, .087, .025, DRED, f, M, 20, .008); spike(.084, .30, ST, f, M@T(0, .015, 0), 22)
        for a in (52, -52): r = .256; ball(.025, ST, f, T(k*r*math.cos(D2(a)), -.105, r*math.sin(D2(a))), 10)
        fist(named('hand'+n, f, T(0, -.43, 0)@S(1.14)), k, GL, ST, SD, .9 if k > 0 else 0.)
    # ---- the lance: a short grip with a pointed end, a great steel guard, a thick shaft bound in steel, a long barbed blade. It points along y
    L = named('lance', bpy.data.objects['handr'], T(0, -.15, .02)@R('x', 150)); cyl(.062, .062, .66, SD, L, T(0, -.26, 0), 18, .01); torus(.066, .022, ST, L, T(0, -.22, 0), 20, 8); lathe([(0, 0), (.055, .0), (.105, .055), (.06, .12), (0, .28)], ST, L, T(0, -.24, 0)@R('x', 180), 20, 40)
    lathe([(.05, -.075), (.20, -.055), (.40, .010), (.445, .045), (.440, .085), (.40, .080), (.24, .035), (.19, .06), (.05, .06)], ST, L, T(0, .40, 0)@R('y', 22.5)@S(1.14, 1, 1.14), 8, 25)
    lathe([(.0, .0), (.185, .0), (.180, .30), (.152, .85), (.122, 1.36), (0, 1.37)], WD, L, T(0, .42, 0), 26)
    for y, r in ((.60, .182), (.90, .168), (1.20, .152), (1.50, .138)): lathe([(r-.03, -.045), (r+.014, -.045), (r+.026, -.01), (r+.020, .040), (r-.03, .045)], ST, L, T(0, y, 0)@R('x', 7)@R('z', 5), 26, 40); spike(.024, .07, ST, L, T(r*.75, y, r*.72)@R('y', 45)@R('x', 90), 10)
    o = [(.0, -.06), (.150, -.02), (.172, .10), (.150, .40), (.095, .78), (.042, 1.08), (0, 1.22)]; v = []; f = []
    for x, y in o: t = .085*(1-max(0, y)/1.30); v += [(x, y, 0), (0, y, t), (-x, y, 0), (0, y, -t)]
    for i in range(len(o)-1):
        for j in range(4): a, b = i*4+j, i*4+(j+1) % 4; f.append((a, b, b+4, a+4))
    B = T(0, 1.74, 0); mesh(v, f, ST, L, B, 20, 'blade')
    for k in (1, -1): slab([(k*.10, .24), (k*.155, .30), (k*.235, .06), (k*.305, -.24), (k*.17, -.02), (k*.11, .02)], .050, ST, L, B, .012, 2)
    # ---- the legs: mail, a plate, ribbed red caps on the knees, steel shoes
    for n, k in (('l', 1), ('r', -1)):
        t = named('leg'+n, hip, T(k*.225, -.10, 0)@R('z', k*7)); limb((0, 0, 0), (0, -.34, 0), .185, .145, DK, t); box(.20, .19, .055, SD, t, T(0, -.19, .150)@R('x', 5), .020, 2, 1.1)
        c = named('shin'+n, t, T(0, -.355, 0)@R('x', 6)); lathe([(.148*math.sin(b)*(1+.050*math.cos(b*13)), .140*math.cos(b)) for b in np.linspace(0, math.pi, 27)], RED, c, T(0, .0, .070)@S(1.12, 1.1, 1.0), 26, 70); lathe([(.10, .02), (.148, -.03), (.160, -.14), (.176, -.27), (.170, -.325), (.12, -.33)], ST, c, None, 28, 50); torus(.172, .020, SD, c, T(0, -.285, 0), 28, 8)
        q = named('foot'+n, c, T(0, -.365, .01)@R('x', -6)); limb((0, .015, -.09), (0, -.01, .19), .128, .118, ST, q, S(1.12, 1, 1)); lathe([(0, -.03), (.15, -.03), (.158, 0), (.150, .030), (0, .030)], SO, q, T(0, -.095, .06)@S(1, 1, 1.62), 26); torus(.136, .016, SD, q, T(0, .035, .075)@R('x', 74)@S(1.05, 1, .92), 24, 8)
    return root
