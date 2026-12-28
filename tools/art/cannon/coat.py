"""The men of the castle wall, every pose on one sheet:  blender -b --factory-startup -P coat.py -- <out folder> [tilt ...]
Round hat with a brim, a wide cape over the shoulders, a long coat, a thin white sword. The same order as soldier.py (rows = eight directions, columns = 8 running, 6 striking, 6 falling). A man is 1 high here (.655 in the game). Then: python sheets.py coat <out folder> <site/assets/cannon>
A few poses, large:  ... coat.py -- test <out.png> [tilt] [points per man height]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mob import put, RUN, HIT, FALL, COLS, DIRS, CELL, sn, cs
TILTS = {32: 72, 44: 80}                                # degrees the camera looks down: points per man height
TEAM = dict(blue=dict(coat='#1f58e0', cape='#3a7cf6', hat='#3474f4', belt='#0f2c9c', sleeve='#2a66e8'), red=dict(coat='#bb2722', cape='#da443a', hat='#dc463c', belt='#7c1212', sleeve='#c6322b'))
def parts(q):
    """the pieces of a man, made once and shared by all of them"""
    A = mat('coat', q['coat'], .62, 0, .3); K = mat('cape', q['cape'], .55, 0, .35); H = mat('hat', q['hat'], .48, 0, .4, coat=.10); D = mat('belt', q['belt'], .6); U = mat('sleeve', q['sleeve'], .6, 0, .3); L = mat('leg', '#2a1c1c', .7); B = mat('boot', '#4a3028', .6, 0, .35); O = mat('sole', '#c79a78', .7); W = mat('blade', '#f4f6fb', .30, .1, .6); G = mat('hand', '#e6e9f4', .5); P = {}
    def take(n, *o):
        for x in o: x.select_set(False)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); b = bmesh.new(); ms = []
        for x in o:
            me = bpy.data.meshes.new_from_object(x.evaluated_get(dg)); me.transform(x.matrix_world); k = len(ms); ms += list(me.materials)
            for p in me.polygons: p.material_index += k
            b.from_mesh(me)
        me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); [me.materials.append(m) for m in ms]; P[n] = me
        for x in o: bpy.data.objects.remove(x)
    fold = lambda a, t, r: r*(1+.055*math.sin(a*9)*max(0, t-.45)*1.8)
    take('ct_body', lathe([(0, .76), (.09, .75), (.135, .70), (.140, .62), (.126, .53), (.122, .495), (.138, .43), (.158, .34), (.176, .245), (.168, .238), (.08, .36), (0, .38)], A, None, S(1, 1, .84), 36, 60, wave=fold),
         torus(.126, .017, D, None, T(0, .505, 0)@S(1, 1, .85), 28, 8),
         lathe([(0, .800), (.07, .798), (.125, .782), (.172, .744), (.203, .690), (.212, .648), (.203, .640), (.16, .69), (.08, .74), (0, .75)], K, None, S(1.03, 1, .80), 36, 60, wave=lambda a, t, r: r*(1+.022*math.sin(a*7+.6)*(t > .5))),
         torus(.078, .024, K, None, T(0, .796, 0), 24, 8))
    take('ct_head', ball(.074, U, None, T(0, .846, .004), 18), lathe([(0, 1.0), (.022, .997), (.044, .986), (.062, .967), (.074, .941), (.079, .913), (.079, .888), (.090, .876), (.106, .864), (.105, .857), (.088, .861), (.07, .864)], H, None, T(0, 0, .002), 32, 55))
    take('ct_leg', limb((0, 0, 0), (0, -.15, 0), .058, .046, L, None, None, 12), limb((0, -.145, 0), (0, -.255, 0), .052, .044, B, None, None, 12), limb((0, -.262, -.022), (0, -.268, .062), .044, .036, B, None, None, 12), box(.075, .016, .145, O, None, T(0, -.306, .020), .006, 2))
    take('ct_arm', limb((0, 0, 0), (0, -.115, 0), .056, .050, U, None, None, 12)); take('ct_fore', limb((0, 0, 0), (0, -.095, 0), .050, .046, U, None, None, 12), ball(.034, G, None, T(0, -.128, 0), 12))
    take('ct_sword', box(.024, .50, .010, W, None, T(0, .31, 0), .003, 1, .55), box(.095, .018, .026, G, None, T(0, .055, 0), .005, 1), cyl(.012, .012, .09, D, None, T(0, -.05, 0), 8)); return P
class Man:
    def __init__(s, P):
        s.root = bone(); s.body = bone(parent=s.root); put(P['ct_body'], None, s.body); s.head = bone(parent=s.body); put(P['ct_head'], None, s.head, T(0, -.80, 0)); s.b = {}
        for n in 'lr':
            s.b['arm'+n] = bone(parent=s.body); put(P['ct_arm'], None, s.b['arm'+n]); s.b['fore'+n] = bone(parent=s.b['arm'+n]); put(P['ct_fore'], None, s.b['fore'+n]); s.b['leg'+n] = bone(parent=s.root); put(P['ct_leg'], None, s.b['leg'+n])
        s.sword = bone(parent=s.b['forer']); put(P['ct_sword'], None, s.sword)
    def pose(s, M, y=0, at=(0, 0), lean=0, turn=0, tip=0, head=0, leg=((0, 0), (0, 0)), arm=((10, 14, 30), (10, 14, 40)), sword=(60, 0)):
        """leg: (forward swing, outward); arm: (raised forward, outward, bend of the elbow), left and right; sword: (up from the forearm, turned aside)"""
        place(s.root, M); H = T(at[0], y, at[1])@R('y', turn)@R('x', lean)@R('z', tip); place(s.body, H); place(s.head, T(0, .80, 0)@R('x', head)@R('y', -turn))
        for i, (n, k) in enumerate((('l', 1), ('r', -1))):
            a, o, e = arm[i]; place(s.b['arm'+n], T(k*.150, .700, 0)@R('z', k*o)@R('x', -a)); place(s.b['fore'+n], T(0, -.120, 0)@R('x', -e)); place(s.b['leg'+n], H@T(k*.066, .310, 0)@R('z', k*leg[i][1])@R('x', -leg[i][0]))
        place(s.sword, T(0, -.128, 0)@R('z', sword[1])@R('x', sword[0]))
def run(m, M, u): a = 36*sn(u); m.pose(M, .022*abs(cs(u)), (0, 0), 6, 6*sn(u), 2.5*cs(u), -3, ((a, 2), (-a, 2)), ((-a*.55, 13, 30), (a*.35+8, 15, 38)), (150, -10))
def hit(m, M, u):       # the sword up over the shoulder, down to the front, back
    k = min(1, u*3)*(u < .45)+max(0, 1-(u-.45)*5)*(u >= .45); m.pose(M, .01*k, (0, .05*(1-k)), 4+9*(1-k), 24*k-16, 0, 0, ((20, 5), (-20, 5)), ((34, 16, 44), (62+96*k, 14, 18+52*k)), (178-108*k, -8))
def fall(m, M, u):      # knocked over backwards; his middle stays over his own spot
    e = 1-(1-u)**2; m.pose(M, .06*math.sin(math.pi*min(1, u*1.2))+.10*e, (0, .40*e), -84*e, 9*u, 7*u, -12*(1-u), ((26*u, 9), (46*(1-u)+10, 12)), ((60*u+16, 34+38*u, 26), (100*u, 34+34*u, 24)), (70, 30*u))
def lights(): world('#dfe6ff', .66, .5); sun((.62, -1, -.25), 3.0, 8, '#fff6ea')
if __name__ == '__main__':
    a = args()
    if a[0] == 'test':
        tilt = int(a[2]) if len(a) > 2 else 42; px = int(a[3]) if len(a) > 3 else 200; s = reset(48); lights(); catcher(0, 200, '#b9b7c4'); gz = 1.42/math.sin(math.radians(tilt))
        for row, team in enumerate(('blue', 'red')):
            P = parts(TEAM[team])
            for c, (f, u, d) in enumerate(((run, .0, 180), (run, .25, 180), (run, .6, 0), (run, .1, 0), (hit, .35, 180), (hit, .75, 180), (hit, .75, 0), (fall, .5, 0), (fall, 1., 180), (run, .4, 90))): f(Man(P), T((c-4.5)*1.1, 0, (row-.5)*gz)@R('y', d), u)
        ortho(tilt, 10*1.1+.3, 3.0, px, (0, .4, 0), 140); s.view_settings.view_transform = 'Standard'; render(a[1], transparent=True); sys.exit()
    out, *tl = a; reset(48); lights(); LAMPS = list(bpy.data.objects)
    for team, q in TEAM.items():
        for o in list(bpy.data.objects):
            if o not in LAMPS: bpy.data.objects.remove(o)
        P = parts(q); men = [[Man(P) for _ in range(COLS)] for _ in range(DIRS)]
        for tilt in [int(t) for t in tl] or TILTS:
            gz = CELL/math.sin(math.radians(tilt))
            for d in range(DIRS):
                for c in range(COLS):
                    M = T((c+.5-COLS/2)*CELL, 0, (d+.5-DIRS/2)*gz)@R('y', d*360/DIRS); k, u = (run, c/RUN) if c < RUN else (hit, (c-RUN+.5)/HIT) if c < RUN+HIT else (fall, (c-RUN-HIT+1)/FALL); k(men[d][c], M, u)
            ortho(tilt, COLS*CELL, DIRS*CELL, TILTS[tilt], (0, .47, 0), 140); render('%s/coat_%s_%d.png' % (out, team, tilt), transparent=True)
