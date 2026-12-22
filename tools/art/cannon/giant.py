"""The red giant of the cannon game: a knight in crimson plate with spiked shoulders, a barred steel helmet and a long lance. He is 2.5 high and faces the player.
Pictures: blender -b --factory-startup -P giant.py -- <out folder> [walk hit fall ...]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
sn = lambda t: math.sin(2*math.pi*t); cs = lambda t: math.cos(2*math.pi*t)
def ease(k): k = min(1, max(0, k)); return k*k*(3-2*k)
def mixp(a, b, k): return {n: tuple(x+(y-x)*k for x, y in zip(a[n], b[n])) if isinstance(a[n], tuple) else a[n]+(b[n]-a[n])*k for n in a}
class Giant:
    def __init__(s):
        RED = mat('red', '#c40d1e', .30, .0, .6, coat=.8); DRED = mat('dred', '#93081a', .34, .0, .5, coat=.5); CL = mat('cloth', '#a80a18', .8, sheen=.4); ST = steel('steel', '#dbe2ee', .26); SD = steel('steel2', '#8f9ab0', .34); SL = mat('slate', '#46597a', .42, .35, .5); DK = mat('dark', '#1b1d26', .5, .3); BK = mat('black', '#07080c', .7); WH = mat('white', '#e9eaf0', .35, .2, .5, coat=.4); BR = mat('brass', '#b9822e', .3, .8)
        s.mats = (RED, DRED, CL, ST, SD, SL, DK, BK, WH, BR)
        s.root = bone(); s.hip = bone(parent=s.root); s.chest = bone(parent=s.hip); s.head = bone(parent=s.chest); s.b = {}
        rim = lambda R_, r, par, M, m=WH, seg=48: torus(R_, r, m, par, M, seg, 10)
        # ---- hips: mail, a broad belt with a buckle, hinged plates all round, a long cloth in front and behind
        lathe([(0, .16), (.40, .16), (.47, .05), (.46, -.12), (.30, -.24), (0, -.26)], DK, s.hip, S(1.05, 1, .82), 40)
        cyl(.475, .485, .10, SD, s.hip, S(1.05, 1, .84)@T(0, .08, 0), 44, .025); lathe([(0, .05), (.085, .045), (.12, .015), (.125, 0), (0, 0)], BR, s.hip, T(0, .13, .405)@R('x', 90), 28); ball(.05, RED, s.hip, T(0, .13, .45), 16)
        for i in range(10):
            a = (i+.5)*36; g = bone(parent=s.hip); place(g, R('y', a)@T(0, .07, .455-.10*abs(math.cos(math.radians(a))))@R('x', -16)); slab([(-.15, 0), (.15, 0), (.165, -.24), (.09, -.36), (0, -.40), (-.09, -.36), (-.165, -.24)], .05, RED if i % 2 else DRED, g, None, .018)
            tube([(-.165, -.235, .03), (-.09, -.36, .03), (0, -.402, .03), (.09, -.36, .03), (.165, -.235, .03)], .017, WH, g, None, 8)
        s.cloth = [s._cloth(CL, WH, .40, .92, T(0, .06, .47)), s._cloth(CL, WH, .55, .95, T(0, .06, -.44))]
        # ---- chest: belly bands, a deep breastplate with a ridge and riveted trims, back plate
        for i, (y, r) in enumerate(((.02, .40), (.12, .43), (.22, .47))): lathe([(r-.03, -.06), (r+.015, -.055), (r+.035, 0), (r+.01, .055), (r-.03, .06)], RED if i % 2 == 0 else DRED, s.chest, S(1.05, 1, .80)@T(0, y, 0), 44)
        prof = [(.0, .24), (.44, .24), (.53, .30), (.62, .44), (.66, .60), (.63, .76), (.52, .90), (.36, .99), (.24, 1.01), (0, 1.01)]
        lathe(prof, RED, s.chest, S(1.04, 1, .76), 64, 50, wave=lambda a, t, r: r*(1+.075*math.exp(-(a if a < math.pi else a-2*math.pi)**2*14)+.03*math.cos(2*a)))
        for a, b in (((-.60, .82), (-.05, .36)), ((.60, .82), (.05, .36))):       # two steel bands running down to the middle
            p = []; 
            for k in np.linspace(0, 1, 14): x = a[0]+(b[0]-a[0])*k; y = a[1]+(b[1]-a[1])*k-.05*math.sin(k*math.pi); r = np.interp(y, [.24, .30, .44, .60, .76, .90], [.44, .53, .62, .66, .63, .52]); p.append((x, y, .76*math.sqrt(max(.02, (r*1.0)**2-(x/1.04)**2))+.045+.05*math.exp(-(x/.16)**2)))
            tube(p, .028, WH, s.chest, None, 10)
        for x, y in ((.30, .62), (-.30, .62), (.16, .48), (-.16, .48)): ball(.034, ST, s.chest, T(x, y, .50), 14)
        box(.07, .62, .07, WH, s.chest, T(0, .62, .555)@R('x', -4), .02)
        lathe([(.20, .0), (.38, .0), (.43, .05), (.41, .13), (.33, .19), (.24, .20)], RED, s.chest, T(0, .95, .05)@R('x', 8)@S(1, 1, .92), 48); rim(.415, .026, s.chest, T(0, 1.02, .055)@R('x', 8)@S(1, 1, .92)); cyl(.17, .15, .24, DK, s.chest, T(0, 1.0, .06), 24)
        # ---- the helmet: a tall steel egg, a brow band with a spike at each ear, four dark slits, a pointed chin guard, a dark-edged crest
        h = s.head; W = S(.94, 1, 1.06)
        lathe([(0, .62), (.06, .612), (.13, .57), (.19, .49), (.232, .37), (.245, .25), (.24, .12), (.215, .02), (.18, -.03), (.12, -.05)], ST, h, W, 56, 60)
        lathe([(.243, -.03), (.268, -.03), (.274, .0), (.268, .03), (.243, .03)], WH, h, W@T(0, .285, 0), 56, 40)
        for k in (1, -1): spike(.045, .30, ST, h, T(k*.235, .285, .02)@R('z', -k*90)); ball(.058, SD, h, T(k*.24, .285, .02), 16)
        for x in (-.135, -.047, .047, .135):       # the slits, sunk into the face
            z = math.sqrt(max(0, .252**2-x*x))*1.06; box(.050, .215, .05, BK, h, T(x*.96, .135, z-.012)@R('y', math.degrees(math.atan2(x, z)))@R('x', 4), .018)
        for x in (-.18, -.09, 0, .09, .18): z = math.sqrt(max(0, .256**2-x*x))*1.06; tube([(x*.95, .255, z+.004), (x*.95, .13, z+.012), (x*.86, .01, z-.012)], .0165, WH, h, None, 8)
        tube([(-.215, .06, .10), (-.18, .0, .185), (-.09, -.075, .262), (0, -.135, .295), (.09, -.075, .262), (.18, .0, .185), (.215, .06, .10)], [.03, .036, .04, .044, .04, .036, .03], WH, h, None, 12)
        c = [(0, .30, .272), (0, .44, .262), (0, .56, .19), (0, .64, .05), (0, .635, -.10), (0, .56, -.21), (0, .42, -.29)]; tube(c, .03, DK, h, None, 10)
        o = []; pr = spline([(q[2], q[1]) for q in c], 5); n = len(pr); up = [(z*(1+.36*math.sin(min(1, i/(n-1)*1.25)*math.pi)), y+.17*math.sin(min(1, (i+1)/n*1.05)*math.pi)**.7) for i, (z, y) in enumerate(pr)]
        slab([(z, y) for z, y in pr]+[(z, y) for z, y in up[::-1]], .045, SD, h, R('y', -90), .012); spike(.035, .24, ST, h, T(0, .63, .13)@R('x', 16))
        # ---- the left shoulder (on the player's right): a great barrel of plate between two white rims, bristling with spikes
        g = s.b['padl'] = bone(parent=s.chest); pr = [(.30, -.34), (.41, -.30), (.47, -.16), (.49, 0), (.47, .16), (.41, .30), (.30, .34)]
        lathe(pr, RED, g, R('z', -90)@S(1, 1, 1), 56, 50, wave=lambda a, t, r: r); 
        for y, r, w in ((-.30, .425, .036), (.30, .425, .040), (0, .497, .014)): torus(r, w, WH if w > .02 else DRED, g, R('z', -90)@T(0, y, 0), 56, 10)
        for a, x in ((4, -.13), (40, .13), (-34, .12), (72, -.12), (84, .17), (-74, -.05), (118, .04), (22, -.0)): M = R('x', a)@T(x, .465, 0); cyl(.085, .07, .05, DK, g, M, 20, .01); spike(.064, .27, ST, g, M@T(0, .035, 0))
        # ---- the right shoulder (on the player's left): hoops of red and white plate, turned so that we look into their slate inside
        g = s.b['padr'] = bone(parent=s.chest)
        for i, (r0, r1, y) in enumerate(((.10, .33, .34), (.40, .43, .175), (.42, .47, .10), (.475, .49, -.055), (.475, .492, -.16))): b = .035 if i % 2 else .085; lathe([(r0-.04, y+b-.01), (r0, y+b), ((r0+r1)/2+.02, y+b*.3), (r1+.01, y-b*.55), (r1-.03, y-b*.7)], WH if i % 2 else RED, g, S(1.0, 1, 1.12), 56, 60)
        lathe([(0, .30), (.20, .29), (.34, .18), (.42, .02), (.455, -.27)], SL, g, S(1.0, 1, 1.12), 56, 80); torus(.478, .034, WH, g, T(0, -.27, 0)@S(1.0, 1, 1.12), 56, 10)
        for a, b in ((28, -30), (62, -20), (45, 28), (96, 0)): M = R('y', a+90)@T(0, .16-.004*abs(b), .40)@R('x', 62); cyl(.07, .06, .05, DK, g, M, 20, .01); spike(.052, .24, ST, g, M@T(0, .035, 0))
        # ---- arms
        for n, k in (('l', 1), ('r', -1)):
            u = s.b['arm'+n] = bone(parent=s.chest); limb((0, 0, 0), (0, -.36, 0), .175, .15, DK, u)
            for i in range(4): lathe([(.15, -.065), (.215-.008*i, -.06), (.232-.008*i, 0), (.20-.008*i, .06), (.15, .065)], (WH if i % 2 else RED) if n == 'r' else (RED if i % 2 else DRED), u, T(0, -.05-i*.095, 0)@R('z', 0), 36)
            f = s.b['fore'+n] = bone(parent=u); ball(.165, SD, f, None, 24); spike(.06, .24, ST, f, T(0, 0, -.13)@R('x', -90)); lathe([(.12, -.06), (.17, -.07), (.215, -.20), (.225, -.34), (.20, -.45), (.12, -.46)], RED, f, None, 36, 50); torus(.222, .026, WH, f, T(0, -.335, 0), 36, 8); torus(.176, .02, WH, f, T(0, -.085, 0), 36, 8)
            for a in (0, 120, 240): spike(.04, .16, ST, f, R('y', a+180)@T(0, -.24, .19)@R('x', 90))
            hnd = s.b['hand'+n] = bone(parent=f); ball(.125, DK, hnd, T(0, -.02, 0)@S(1, 1.1, .85), 20)
            for i in range(4): tube([(-.09+i*.06, -.06, .06), (-.092+i*.062, -.135, .105), (-.092+i*.062, -.20, .05), (-.088+i*.06, -.19, -.03)], [.034, .037, .034, .026], DK, hnd, None, 10); ball(.036, SD, hnd, T(-.092+i*.062, -.135, .115), 12)
            tube([(k*.10, -.03, .04), (k*.15, -.10, .07), (k*.10, -.17, .09)], [.036, .038, .028], DK, hnd, None, 10)
        # ---- the lance: a dark shaft bound in red, a steel guard, a long blade with a barb
        L = s.lance = bone(); L.parent = s.b['handr']; cyl(.042, .042, 2.45, DK, L, T(0, -.55, 0), 18, .01); ball(.085, ST, L, T(0, -.58, 0), 18); spike(.05, .16, ST, L, T(0, -.63, 0)@R('x', 180))
        for i in range(5): torus(.05, .022, RED if i % 2 else WH, L, T(0, 1.25+i*.07, 0), 24, 8)
        lathe([(.05, 0), (.16, .02), (.19, .07), (.14, .10), (.06, .16)], ST, L, T(0, 1.62, 0), 32); s._blade(ST, WH, L, T(0, 1.74, 0))
        # ---- legs: mail thigh, knee cap with a spike, greave, pointed shoe
        for n, k in (('l', 1), ('r', -1)):
            t = s.b['leg'+n] = bone(parent=s.hip); limb((0, 0, 0), (0, -.40, 0), .215, .17, DK, t); lathe([(.14, -.10), (.225, -.09), (.245, .02), (.20, .12), (.12, .13)], RED, t, T(0, -.24, .03), 32)
            c = s.b['shin'+n] = bone(parent=t); ball(.175, SD, c, T(0, 0, .03), 24); spike(.055, .22, ST, c, T(0, .02, .19)@R('x', 80)); lathe([(.12, .0), (.165, -.04), (.205, -.20), (.215, -.34), (.18, -.42), (.12, -.43)], RED, c, None, 36, 50); torus(.205, .026, WH, c, T(0, -.385, 0), 36, 8); torus(.17, .02, WH, c, T(0, -.055, .01), 36, 8)
            q = bone(parent=c); s.b['foot'+n] = q; limb((0, .02, -.06), (0, -.015, .20), .125, .095, SD, q); spike(.09, .24, ST, q, T(0, -.02, .22)@R('x', 94)); lathe([(0, 0), (.15, 0), (.155, .02), (.13, .035), (0, .035)], DK, q, T(0, -.12, .06)@S(1, 1, 1.75), 28)
    def _cloth(s, m, trim, w, l, M):
        """a hanging cloth, its lower edge cut in points; waves are put on for every pose"""
        n, k = 16, 14; v = [(0, 0, 0)]*((n+1)*(k+1)); f = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(k) for i in range(n)]; g = np.array([((i/n-.5)*w, -j/k*l, 0) for j in range(k+1) for i in range(n+1)]); o = mesh(g, f, m, s.hip, M, 80); o.data.materials.append(trim)
        for q, c in zip(o.data.polygons, f):
            i, j = c[0] % (n+1), c[0]//(n+1)
            if i in (0, n-1) or j == k-1: q.material_index = 1
        solid(o, .025); return [o, g, w, l, n, k]
    def flap(s, i, swing, wind, t):
        o, g, w, l, n, k = s.cloth[i]; d = -g[:, 1]/l; x = g[:, 0]; y = -d*l*np.cos(swing*d*.6); z = np.sin(swing*d*.6)*l*d+wind*.05*np.sin(x*9+t*6.28+d*5)*d+.03*np.sin(x*22)*d; x = x*(1+.22*d); e = (d > .97); y = y-np.where(e, .10*np.abs(np.sin((g[:, 0]/w+.5)*math.pi*3)), 0)
        co = np.stack([x, -z, y], 1).astype(np.float32); o.data.vertices.foreach_set('co', co.ravel()); o.data.update()
    def _blade(s, m, m2, par, M):
        """a long leaf of steel with a sharp middle ridge and one barb"""
        o = [(.0, -.05), (.075, .0), (.19, .10), (.205, .22), (.15, .52), (.07, .92), (0, 1.22)]; v = []; f = []
        for x, y in o: v += [(x, y, 0), (0, y, .055*(1-y/1.3)), (-x, y, 0), (0, y, -.055*(1-y/1.3))]
        for i in range(len(o)-1):
            for j in range(4): a, b = i*4+j, i*4+(j+1) % 4; f.append((a, b, b+4, a+4))
        mesh(v, f, m, par, M, 20, 'blade'); slab([(.10, .10), (.34, -.12), (.30, .02), (.20, .22)], .035, m, par, M, .008); slab([(-.10, .10), (-.27, -.04), (-.25, .06), (-.18, .20)], .035, m, par, M, .008)
    def pose(s, p, M=Matrix()):
        """p: hip (x, y, z), body (lean, turn, roll), chest (lean, turn, roll), head (nod, turn, roll), arml/armr (lift forward, out, turn, elbow), lance (the way it points, in the giant's own axes), padr (pitch, yaw, roll), legl/legr (lift, out, knee, foot), cloth (front, back), t"""
        place(s.root, M); a, b, c = p['body']; H = T(*p['hip'])@R('y', b)@R('x', a)@R('z', c); place(s.hip, H); a, b, c = p['chest']; Q = T(0, .10, 0)@R('y', b)@R('x', a)@R('z', c); place(s.chest, Q); a, b, c = p['head']; place(s.head, T(0, 1.02, .27)@R('y', b)@R('x', a)@R('z', c))
        for n, k in (('l', 1), ('r', -1)):
            a, o, t, e = p['arm'+n]; A = T(k*.72, .84, .04)@R('z', k*o)@R('x', -a)@R('y', k*t); F = T(0, -.42, 0)@R('x', -e); place(s.b['arm'+n], A); place(s.b['fore'+n], F); D = T(0, -.52, 0); place(s.b['hand'+n], D)
            if n == 'l': place(s.b['padl'], T(.76, .88, .02)@R('z', o*.35-14)@R('x', -a*.30))
            else:
                x, y, z = p['padr']; place(s.b['padr'], T(-.74, .90, .06)@R('y', y)@R('x', x)@R('z', z)); W = (H@Q@A@F@D).to_3x3(); d = (W.inverted()@Vector(p['lance'])).normalized(); u = Vector((0, 1, 0)).rotation_difference(d).to_matrix().to_4x4(); place(s.lance, T(0, -.13, .05)@u)
            a, o, e, q = p['leg'+n]; place(s.b['leg'+n], T(k*.27, -.12, 0)@R('z', k*o)@R('x', -a)); place(s.b['shin'+n], T(0, -.42, 0)@R('x', e)); place(s.b['foot'+n], T(0, -.46, .02)@R('x', q))
        f, w = p['cloth']; s.flap(0, f, .8, p['t']); s.flap(1, w, 1.2, p['t']+.3)
# the poses
def walk(u):
    a = 24*sn(u); return dict(hip=(.045*sn(u), 1.12+.03*abs(cs(u)), 0), body=(8, 7*sn(u), 2.5*sn(u)), chest=(14+1.5*cs(2*u), -9*sn(u)-4, -2*sn(u)), head=(-34, 7*sn(u)*.4+4, 0), arml=(-2-a*.5, 24, 0, 34), armr=(64+a*.18, 36, 0, 18), lance=(.60, .56+.03*sn(u), -.60), padr=(-88+3*sn(u), -30, 0), legl=(a+6, 9, 12+26*max(0, -cs(u)), -8), legr=(-a+6, 9, 12+26*max(0, cs(u)), -8), cloth=(.35+.16*cs(2*u), -.5-.12*cs(2*u)), t=u)
def rest():
    """standing still; the shade between the plates is measured like this"""
    return walk(0)
def lights():
    studio(); sun((.62, -1, -.28), 3.1, 9, '#fff1dc')
