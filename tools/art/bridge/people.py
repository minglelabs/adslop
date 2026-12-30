"""The zombies and the soldier of the bridge, dressed and posed (runs inside Blender, see cast.py)."""
from cast import *
def sn(u): return math.sin(2*math.pi*u)
def cs(u): return math.cos(2*math.pi*u)
# ---- zombies
WAY = [dict(lean=30, reach=(.55, .35), head=-18), dict(lean=36, reach=(1., .7), head=-26), dict(lean=24, reach=(.3, .95), head=-8), dict(lean=32, reach=(.45, .5), head=-22), dict(lean=40, reach=(.95, .45), head=-28), dict(lean=28, reach=(.7, 1.), head=-14)]
def zmats():
    return dict(skin=painted('zskin', .52, .35, sss=.06, scale=55, bump=.45, dist=.006), cloth=painted('zcloth', .88, .15, sheen=.15, scale=38, bump=.5, dist=.008, squash=(1, .45, 1)), shoe=painted('zshoe', .5, .4), hair=painted('zhair', .45, .45, scale=120, bump=.9, dist=.01, squash=(1, .2, 1)))
def zrun(b, i, u, turn=0):
    q = WAY[i]; a = 33*sn(u); s, c = sn(u), cs(u); legs = {}
    for n, k in (('L', 1), ('R', -1)):
        v = u+(0 if k > 0 else .5); f = sn(v); lift = max(0, cs(v)); th = 30*f+6; kn = 16+58*lift*max(0, 1-abs(f)*.4); legs[n] = ('dir', (k*.05, -math.cos(math.radians(th)), math.sin(math.radians(th))), (k*.03, -math.cos(math.radians(kn-th)), -math.sin(math.radians(kn-th))), (14*f-18*lift, 0, 0))
    arms = {}
    for n, k, r in (('L', 1, q['reach'][0]), ('R', -1, q['reach'][1])):
        w = -s*k; f = r*1.0+(1-r)*.55*w; up = (k*(.80-.30*r), -.80+.62*r, .10+.70*r+.42*w*(1-.5*r)); lo = (k*(-.10-.12*r), -.55+.55*r+.25*w, .85+.35*r+.30*w); arms[n] = ('dir', up, lo, (0, 0, 0))
    b.pose((0, .035*abs(c)-.045, 0), turn, (q['lean']*.45, 7*s, 3*c), (q['lean']*.4, -5*s, 0), (q['lean']*.35, -9*s, -2*c), (-6, 4*s, 0), (q['head'], 6*sn(u+.2), 5*c), arms, legs)
def zflail(b, i, u): b.pose((0, 0, 0), 0, (0, 0, 0), (-14, 0, 8), (-16, 12, 6), (0, 0, 0), (-18, 10, 8), {'L': ('dir', (.9, .45-u*.5, .2), (.35, .8, .5)), 'R': ('dir', (-.95, -.15+u*.6, .1), (-.7, .2, .7))}, None)
def zstand(b, i, u, turn=0): b.pose((0, -.03, 0), turn, (6+4*u, 6-10*(i % 2), 0), arms=None, legs={'L': ('dir', (.12, -1, .10-.05*u), (.02, -1, -.20)), 'R': ('dir', (-.10, -1, -.02), (-.03, -1, -.16-.1*u))})
def zdrop(b, i, u):
    """legs that fold forward onto the road"""
    e = u*u; k = 1-(1-u)**2; b.pose((0, -.62*k, .30*e), 0, (6+88*e, 4, 6*(i % 3-1)*e), arms=None, legs={'L': ('dir', (.12, -1+.5*k, .1+.9*k*(1-e)), (.02, -1+.6*e, -.25-1.*k)), 'R': ('dir', (-.12, -1+.4*k, -.02+.8*k*(1-e)), (-.03, -1+.7*e, -.2-1.1*k))})
def half(b, low, cut=1.06, tip=0):
    """hides one half of the body behind a cutting plane in the resting pose; the cut is closed with a flat bright cap"""
    me = b.me; bm = bmesh.new(); bm.from_mesh(me); r = bm.verts.layers.float_vector['rest']; bm.verts.ensure_lookup_table(); dead = [v for v in bm.verts if (v[r].y > cut if low else v[r].y < cut-.03 and abs(v[r].x) < .30) or (low and abs(v[r].x) > .24)]; bmesh.ops.delete(bm, geom=dead, context='VERTS')
    ring = [e for e in bm.edges if e.is_boundary]; n0 = len(bm.faces); bmesh.ops.holes_fill(bm, edges=ring, sides=0); bm.faces.ensure_lookup_table(); k = len(me.materials)
    for f in bm.faces[n0:]: f.material_index = k; f.smooth = False
    o = bpy.data.meshes.new('half'); bm.to_mesh(o); bm.free(); [o.materials.append(m) for m in me.materials]; g = bpy.data.materials.get('cut')
    if not g: g = mat('cut', '#000000', 1, emit='#00ff00')
    o.materials.append(g); x = bpy.data.objects.new('half', o); bpy.context.scene.collection.objects.link(x); x.parent = b.root; b.o.hide_render = True; return x
# ---- the soldier and what he carries
def kit(b):
    K = mat('hard', '#2b2d33', .42, .1, .5, bump=None); D = mat('strap', '#202226', .75); G = mat('pouch', '#3a3d43', .72, 0, .25); M = mat('metal', '#8d8f94', .34, .85, .5); DM = mat('dark', '#33343a', .40, .7, .5); BR = mat('brass', '#c08a34', .38, .8, .5); GR = mat('guard', '#3f4148', .5, .4); OR = mat('worn', '#7a5a3a', .5, .5); LN = mat('lens', '#15171b', .12, .2, .6, coat=.6); W = mat('barrel', '#b9babd', .28, .9, .5)
    I = Matrix.Identity(4); c = lambda bn, o: b.carry(bn, o, o.matrix_basis and CI@o.matrix_basis@C)
    # helmet with a rim, a headset over it, goggles in front
    y = 1.705; c('head', lathe([(0, .128), (.05, .122), (.088, .100), (.110, .064), (.119, .020), (.121, -.018), (.117, -.046), (.108, -.050), (.106, -.02), (.10, .03), (0, .09)], K, None, T(0, y, -.008)@S(.94, 1, 1.06), 44, 40))
    c('head', torus(.119, .0065, D, None, T(0, y-.035, -.008)@S(.95, 1, 1.07), 44, 8)); c('head', box(.030, .012, .20, D, None, T(0, y+.120, -.012), .005)); c('head', torus(.116, .008, DM, None, T(0, y+.004, -.004)@R('z', 90)@S(1.10, 1, 1.10), 40, 8))
    for k in (1, -1): c('head', cyl(.040, .034, .036, DM, None, T(k*.098, y-.034, .002)@R('z', -k*90), 24, .008)); c('head', torus(.036, .008, D, None, T(k*.104, y-.034, .002)@R('z', 90), 24, 8))
    c('head', box(.15, .048, .05, LN, None, T(0, y-.018, .098), .016)); c('head', box(.205, .022, .20, D, None, T(0, y-.016, .006), .01))
    # the back: plate, a tall pouch over two short ones, webbing, shoulder straps, belt
    z = -.150; c('chest', box(.235, .30, .055, G, None, T(0, 1.285, z)@R('x', 4), .020)); 
    for yy, w, h, d in ((1.395, .19, .075, .050), (1.300, .092, .085, .060), (1.200, .092, .090, .064)):
        for x in ((0,) if w > .1 else (-.052, .052)): c('chest', box(w, h, d, G, None, T(x, yy, z-.036)@R('x', 4), .014)); c('chest', box(w*1.02, h*.34, d*1.10, D, None, T(x, yy+h*.36, z-.037)@R('x', 4), .010)); c('chest', box(.018, h*.5, .008, OR, None, T(x, yy+h*.05, z-.036-d*.54)@R('x', 4), .003))
    for k in (1, -1): c('chest', tube([(k*.088, 1.17, -.150), (k*.105, 1.36, -.158), (k*.110, 1.465, -.090), (k*.108, 1.488, -.005), (k*.098, 1.44, .092), (k*.092, 1.30, .142)], .017, D, None, None, 10, 1.9)); c('chest', box(.024, .10, .05, D, None, T(k*.160, 1.20, -.03), .008))
    c('chest', box(.05, .10, .035, DM, None, T(-.115, 1.40, -.178), .008)); c('chest', cyl(.004, .003, .17, DM, None, T(-.128, 1.45, -.178), 8))
    c('pelvis', lathe([(.142, -.022), (.150, -.018), (.150, .018), (.142, .022)], D, None, T(0, 1.005, 0)@S(1.12, 1, .90), 40, 40))
    for x, zz in ((.165, -.02), (-.165, -.02), (.10, -.118), (-.10, -.118)): c('pelvis', box(.058, .075, .046, G, None, T(x, .985, zz)@R('y', 90 if abs(x) > .15 else 0), .012))
    for n in 'LR': j = b.joint('shin'+n); c('shin'+n, lathe([(0, .036), (.03, .032), (.052, .012), (.056, -.02), (.048, -.05), (0, -.058)], K, None, T(j[0], j[1]-.005, j[2]+.058)@R('x', 90)@S(1, .55, 1.25), 24, 50))
    return dict(M=M, DM=DM, BR=BR, D=D, K=K, G=G, OR=OR, W=W, GR=GR)
def gatling(q, spin=0):
    """a six-barrelled gun lying along z with its muzzle at +z, held at the origin by the rear grip"""
    g = bone(); M, DM, BR, D, W, OR = q['M'], q['DM'], q['BR'], q['D'], q['W'], q['OR']; r = bone(parent=g); r.name = 'spin'
    for i in range(6): a = i/6*360+spin; o = cyl(.0165, .0165, .60, W, g, R('z', a)@T(0, .047, .42)@R('x', 90), 14, .003); cyl(.011, .011, .012, D, g, R('z', a)@T(0, .047, 1.012)@R('x', 90), 12)
    for z, w, rr in ((.46, .05, .080), (.66, .030, .078), (.86, .030, .078), (.985, .050, .082)): lathe([(.030, 0), (rr, 0), (rr+.004, w*.25), (rr+.004, w*.75), (rr, w), (.030, w)], OR if z in (.985, .66) else DM, g, T(0, 0, z)@R('x', 90), 36, 40)
    cyl(.020, .020, .56, DM, g, T(0, 0, .44)@R('x', 90), 12); lathe([(0, 0), (.070, 0), (.092, .025), (.098, .10), (.098, .26), (.084, .31), (.078, .36), (0, .36)], M, g, T(0, 0, .10)@R('x', 90), 36, 40); torus(.099, .010, DM, g, T(0, 0, .20)@R('x', 90), 36, 8); torus(.099, .010, DM, g, T(0, 0, .33)@R('x', 90), 36, 8)
    box(.13, .15, .20, DM, g, T(0, -.02, .03), .02); cyl(.050, .050, .20, M, g, T(.075, -.075, .06)@R('x', 90), 24, .01); cyl(.038, .042, .10, DM, g, T(-.05, .085, .12)@R('x', 90), 20, .008); box(.05, .04, .26, D, g, T(0, .118, .22), .01)
    tube([(0, .10, .40), (0, .185, .40), (0, .200, .36), (0, .200, .26), (0, .185, .22), (0, .10, .22)], .016, D, g); tube([(0, -.03, -.06), (0, -.02, -.14), (0, .05, -.17), (0, .10, -.13), (0, .10, -.05)], .015, D, g); box(.034, .11, .045, D, g, T(0, -.10, -.03)@R('x', 14), .012)
    # the belt: brass rounds in an arc from the feed down to the hip
    n = 17; P = [(-.09-.13*math.sin(t*2.4), -.02-.30*t+.09*math.sin(t*3.1), .10-.20*t) for t in np.linspace(0, 1, n)]
    for i, p in enumerate(P):
        d = N3(P[min(n-1, i+1)])-N3(P[max(0, i-1)]); a = math.degrees(math.atan2(d[1], d[0])); cyl(.0105, .0105, .085, BR, g, T(*p)@R('z', a)@T(0, 0, -.042)@R('x', 90), 10, .003); cyl(.0085, .002, .030, OR, g, T(*p)@R('z', a)@T(0, 0, .043)@R('x', 90), 10)
    return g
def rifle(q):
    """an assault rifle lying along z, muzzle at +z, held by the grip at the origin"""
    g = bone(); D, DM, M, OR, G = q['D'], q['DM'], q['M'], q['OR'], q['G']; box(.040, .070, .26, DM, g, T(0, .045, .06), .008); box(.050, .060, .20, D, g, T(0, .048, .29), .012); cyl(.011, .011, .22, M, g, T(0, .055, .38)@R('x', 90), 12); cyl(.016, .016, .06, DM, g, T(0, .055, .56)@R('x', 90), 12, .003); box(.034, .085, .16, D, g, T(0, .020, -.17), .012); box(.030, .040, .10, DM, g, T(0, .045, -.08), .006); box(.030, .10, .040, D, g, T(0, -.035, -.012)@R('x', 14), .01); box(.026, .15, .055, OR, g, T(0, -.055, .10)@R('x', -12), .008); box(.030, .034, .11, DM, g, T(0, .100, .06), .008); cyl(.018, .018, .10, D, g, T(0, .112, .01)@R('x', 90), 14, .003); return g
def smats():
    return dict(skin=painted('skin', .5, .4, sss=.05), cloth=painted('suit', .80, .22, sheen=.25, scale=60, bump=.35, dist=.005, squash=(1, .6, 1)), vest=painted('vest', .78, .2, scale=140, bump=.5, dist=.003), boot=painted('boot', .5, .4, scale=70, bump=.4, dist=.004), glove=painted('glove', .7, .3, scale=90, bump=.4, dist=.003))
def hold(b, g, bn, M): g.parent = b.root; b.kits = [k for k in b.kits if k[1] is not g]; b.kits.append((bn, g, M))
def gun_at(b, g, at, yaw=0, pitch=0, roll=0): g.parent = b.root; place(g, T(*at)@R('y', yaw)@R('x', -pitch)@R('z', roll))
def stance(b, g, q=0, side=0, u=0, kick=0):
    """the heavy gun at the right hip, feet wide apart. side = -1, 1: walking left or right with phase u. The figure looks along +z (away from the player once turned)"""
    if side:
        s, c = sn(u), cs(u); L = (.22*s+.02, .13+.13*max(0, c), .05); Rr = (-.22*s-.10, .13+.13*max(0, -c), .02); root = (0, -.10+.03*abs(c), 0); legs = {'L': ('to', (.16+.20*s, .10+.14*max(0, -c*side), -.02+.02*c), (.25, 0, 1)), 'R': ('to', (-.16-.20*s*-1*1, .10+.14*max(0, c*side), .06-.02*c), (-.25, 0, 1))}
        legs = {'L': ('to', (.18+.21*s, .10+.14*max(0, c*side), -.04), (.3, 0, 1)), 'R': ('to', (-.18+.21*s*-1, .10+.14*max(0, -c*side), .08), (-.3, 0, 1))}
    else: root = (.02, -.150-.008*kick, -.02*kick); legs = {'L': ('to', (.44, .10, -.16), (.5, 0, 1)), 'R': ('to', (-.27, .10, .22), (-.45, 0, 1))}
    lean = -6*side; at = N3((-.40, .90+root[1]*.75, .02-.04*kick)); yaw = 1; M = ry(yaw)
    grip = at+M@N3((0, -.10, -.04)); top = at+M@N3((0, .27, .40)); g.parent = b.root; place(g, T(*at)@R('y', yaw)@R('x', -2-2*kick)@S(1.32))
    b.pose(root, 0, (6, -26, lean*.6), (7, -10, lean), (10, -8, -lean*.4), (-6, 18, 0), (-10, 22, 0), {'R': ('to', grip+N3((-.03, .085, -.07)), (-.9, -.1, -1), (0, 0, 0)), 'L': ('to', top+N3((.06, .06, -.05)), (.4, -.8, .6), (0, 0, 0))}, legs)
def rrun(b, g, u, kick=0):
    """running with the rifle at the shoulder"""
    s, c = sn(u), cs(u); legs = {}
    for n, k in (('L', 1), ('R', -1)):
        v = u+(0 if k > 0 else .5); f = sn(v); lift = max(0, cs(v)); th = 40*f+10; kn = 14+82*lift; legs[n] = ('dir', (k*.05, -math.cos(math.radians(th)), math.sin(math.radians(th))), (k*.02, -math.cos(math.radians(kn-th)), -math.sin(math.radians(kn-th))), (22*f*-1+34*lift, 0, 0))
    y = .045*abs(c)-.05; at = N3((-.115, 1.40+y, .30-.03*kick)); gun_at(b, g, at, 0, 0, 0)
    b.pose((0, y, 0), 0, (9, 8*s, 0), (6, -6*s-8, 0), (5, -14-4*s, 0), (-4, 12, 0), (-6, 12, -8), {'R': ('to', at+N3((-.01, -.015, -.075)), (-.8, -.8, -.2), (0, 0, 0)), 'L': ('to', at+N3((.04, .0, .20)), (.7, -1, 0), (0, 0, 0))}, legs)
def rstand(b, g, kick=0):
    y = -.09; at = N3((-.115, 1.40+y, .30-.03*kick)); gun_at(b, g, at, 0, 0, 0)
    b.pose((0, y, 0), 0, (8, -10, 0), (6, -10, 0), (5, -12, 0), (-4, 14, 0), (-6, 14, -8), {'R': ('to', at+N3((-.01, -.015, -.075)), (-.8, -.8, -.2), (0, 0, 0)), 'L': ('to', at+N3((.04, .0, .20)), (.7, -1, 0), (0, 0, 0))}, {'L': ('to', (.17, .10, .20), (.2, 0, 1)), 'R': ('to', (-.17, .10, -.22), (-.3, 0, 1))})
