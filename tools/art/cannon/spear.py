"""The spearmen of the watchtower road, every pose on one sheet:  blender -b --factory-startup -P spear.py -- <out folder> [tilt ...]
The same order as soldier.py (rows = eight directions, columns = 8 running, 6 thrusting, 6 falling); this camera looks lower than the desert's. A man is 1 high here (.40 in the game). Then: python sheets.py spear <out folder> <site/assets/cannon>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mob import put, RUN, HIT, FALL, COLS, DIRS, CELL, sn, cs
from fork import named
TILTS = {11: 64, 20: 72}                                # degrees the camera looks down: points per man height
TEAM = dict(blue=dict(coat='#1a63e0', head='#3f9bff', hem='#1444b4', skin='#3f9bff'), red=dict(coat='#b8141a', head='#e2362c', hem='#7c0a12', skin='#e2362c'))
def parts(q):
    """the pieces of a man, made once and shared by all of them"""
    C = mat('coat', q['coat'], .50, 0, .4, coat=.12); H = mat('head', q['head'], .30, 0, .55, coat=.55); D = mat('hem', q['hem'], .6, 0, .3); L = mat('leg', '#33201c', .65, 0, .3); B = mat('boot', '#5a2c1c', .6, 0, .35); S_ = mat('shaft', '#3a2a28', .55); W = mat('blade', '#f2f4f8', .30, .15, .6); P = {}
    def take(n, *o):
        for x in o: x.select_set(False)
        dg = bpy.context.evaluated_depsgraph_get(); dg.update(); b = bmesh.new(); ms = []
        for x in o:
            me = bpy.data.meshes.new_from_object(x.evaluated_get(dg)); me.transform(x.matrix_world); k = len(ms); ms += list(me.materials)
            for p in me.polygons: p.material_index += k
            b.from_mesh(me)
        me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); [me.materials.append(m) for m in ms]; P[n] = me
        for x in o: bpy.data.objects.remove(x)
    take('sp_body', lathe([(0, .775), (.055, .772), (.105, .748), (.138, .700), (.136, .630), (.122, .540), (.132, .440), (.158, .330), (.172, .262), (.160, .255), (.08, .40), (0, .42)], C, None, S(1, 1, .84), 22, 60), lathe([(.166, .290), (.180, .284), (.181, .252), (.164, .248)], D, None, S(1, 1, .84), 22, 50), torus(.122, .016, D, None, T(0, .535, 0)@S(1, 1, .84), 22, 6), ball(.066, C, None, T(.142, .690, 0), 14), ball(.066, C, None, T(-.142, .690, 0), 14))
    take('sp_head', ball(.112, H, None, T(0, .872, .006)@S(.96, 1.04, 1), 22), lathe([(.104, .846), (.126, .840), (.128, .826), (.104, .820)], H, None, T(0, 0, .006), 22, 50))
    take('sp_leg', limb((0, 0, 0), (0, -.17, .005), .058, .046, L, None, None, 12), limb((0, -.20, .0), (0, -.285, .0), .050, .046, B, None, None, 12), limb((0, -.290, -.012), (0, -.295, .062), .042, .038, B, None, None, 12))
    take('sp_armr', limb((0, 0, 0), (-.045, -.115, .03), .046, .042, C, None, None, 12), limb((-.045, -.115, .03), (-.050, -.165, .125), .040, .036, C, None, None, 12), ball(.044, L, None, T(-.050, -.170, .140), 12))
    take('sp_arml', limb((0, 0, 0), (.035, -.120, .02), .046, .042, C, None, None, 12), limb((.035, -.120, .02), (-.03, -.150, .115), .040, .036, C, None, None, 12), ball(.044, L, None, T(-.04, -.152, .125), 12))
    take('sp_spear', limb((0, 0, -.34), (0, 0, .46), .0165, .0150, S_, None, None, 8), mesh([(-.046, 0, .44), (0, .018, .46), (.046, 0, .44), (0, -.018, .46), (0, 0, .70), (-.052, 0, .52), (.052, 0, .52)], [(0, 1, 5), (1, 4, 5), (1, 2, 6), (1, 6, 4), (2, 3, 6), (3, 4, 6), (3, 0, 5), (3, 5, 4), (0, 3, 2, 1)], W))
    return P
class Man:
    def __init__(s, P):
        s.root = bone(); s.body = bone(parent=s.root); put(P['sp_body'], None, s.body); put(P['sp_head'], None, s.body); s.b = {}
        for n, k in (('l', 1), ('r', -1)): s.b['arm'+n] = bone(parent=s.body); put(P['sp_arm'+n], None, s.b['arm'+n]); s.b['leg'+n] = bone(parent=s.root); put(P['sp_leg'], None, s.b['leg'+n])
        s.spear = bone(parent=s.body); put(P['sp_spear'], None, s.spear)
    def pose(s, M, y=0, lean=0, turn=0, tip=0, leg=((0, 0), (0, 0)), at=(0, 0), arm=(0, 0), spear=(0, 0, 0), sq=1.):
        """leg: (forward swing, outward) of the left and the right one; arm: how far each is lifted; spear: pushed forward, raised, turned outward"""
        place(s.root, M); H = T(at[0], y, at[1])@R('y', turn)@R('x', lean)@R('z', tip); place(s.body, H@S(1/math.sqrt(sq), sq, 1/math.sqrt(sq)))
        for i, (n, k) in enumerate((('l', 1), ('r', -1))): place(s.b['arm'+n], T(k*.142, .690, 0)@R('x', -arm[i])); place(s.b['leg'+n], H@T(k*.070, .335, 0)@R('z', k*leg[i][1])@R('x', -leg[i][0]))
        p, u, o = spear; place(s.spear, T(-.185, .525, .135)@R('y', -24-o)@R('x', -10-u)@T(0, 0, p))
def run(m, M, u): a = 40*sn(u); m.pose(M, .028*abs(cs(u)), 8, 7*sn(u), 4*cs(u), ((a, 2), (-a, 2)), (0, 0), (8*sn(u), -8*sn(u)), (.03*sn(u), 6*cs(2*u), 0), .98+.035*abs(cs(u)))
def hit(m, M, u): k = math.sin(math.pi*min(1, u*1.25)); m.pose(M, .03*k, 6+13*k, 14-30*k, 0, ((30*k, 4), (-26*k, 4)), (0, .07*k), (28*k, 34*k), (.26*k-.07*(1-k), -4*k, -20*k), .97+.05*k)
def fall(m, M, u): e = 1-(1-u)**2; m.pose(M, .05+.18*math.sin(math.pi*min(1, u*1.15))*(1-.3*u), -84*e, 12*u, 9*u, ((34+18*e, 12), (54*(1-u)+14, 14)), (0, .36*e), (60*e, 70*e), (-.10*e, 14*math.sin(math.pi*u)-8*e, 60*e))
def lights(): world('#dcdef4', .58, .5); sun((-.65, -1, -1.24), 3.1, 5, '#fff4e6')
if __name__ == '__main__':
    out, *tl = args(); reset(48); lights(); LAMPS = list(bpy.data.objects)
    for team, q in TEAM.items():
        for o in list(bpy.data.objects):
            if o not in LAMPS: bpy.data.objects.remove(o)
        P = parts(q); men = [[Man(P) for _ in range(COLS)] for _ in range(DIRS)]
        for tilt in [int(t) for t in tl] or TILTS:
            gz = CELL/math.sin(math.radians(tilt))
            for d in range(DIRS):
                for c in range(COLS):
                    M = T((c+.5-COLS/2)*CELL, 0, (d+.5-DIRS/2)*gz)@R('y', d*360/DIRS); k, u = (run, c/RUN) if c < RUN else (hit, (c-RUN+.5)/HIT) if c < RUN+HIT else (fall, (c-RUN-HIT+1)/FALL); k(men[d][c], M, u)
            ortho(tilt, COLS*CELL, DIRS*CELL, TILTS[tilt], (0, .47, 0), 140); render('%s/spear_%s_%d.png' % (out, team, tilt), transparent=True)
