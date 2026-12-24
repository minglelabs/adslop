"""The little rubber men of the forked road, every pose on one sheet:  blender -b --factory-startup -P mob.py -- <folder of blobs.py> <out folder> [tilt ...]
The same order as soldier.py (rows = eight directions, columns = 8 running, 6 leaping at somebody, 6 falling), but the camera of this road looks far lower, so the tilts are others. Then: python sheets.py mob <out folder> <site/assets/cannon>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
RUN, HIT, FALL = 8, 6, 6; COLS = RUN+HIT+FALL; DIRS = 8; CELL = 1.5; TILTS = {12: 48, 22: 64, 34: 80, 48: 88}          # degrees the camera looks down: points per man height
sn = lambda t: math.sin(2*math.pi*t); cs = lambda t: math.cos(2*math.pi*t)
def load(folder, name):
    d = np.load('%s/%s.npz' % (folder, name)); v, t = d['v'], d['t']; me = bpy.data.meshes.new(name); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], t.tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); return me
def put(me, m, par, M=None):
    o = bpy.data.objects.new(me.name, me); bpy.context.scene.collection.objects.link(o); o.parent = par
    if m and not me.materials: me.materials.append(m)
    if M is not None: place(o, M)
    return o
def rubber(name, c, rim, k=.5, rough=.42):
    """soft plastic whose edges catch the light, so that every man stands out from the crowd"""
    m = mat(name, c, rough, 0, .45, coat=.12); t = m.node_tree; b = bsdf(m); w = node(m, 'ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; r = node(m, 'ShaderNodeMapRange'); r.inputs[1].default_value = .62; r.inputs[2].default_value = .97; r.inputs[4].default_value = k; link(m, w.outputs['Facing'], r.inputs[0])
    b.inputs['Emission Color'].default_value = lin(rim); link(m, r.outputs[0], b.inputs['Emission Strength']); return m
class Mob:
    def __init__(s, team, P, m, eye):
        s.root = bone(); s.body = bone(parent=s.root); s.b = {}; put(P['mob_'+team], m, s.body)
        for k in (1, -1): ball(.052, eye, s.body, T(k*.108, .598, .262)@R('y', k*20)@S(1, 1.12, .55), 16)
        for n, k in (('l', 1), ('r', -1)): s.b['arm'+n] = bone(parent=s.body); put(P['mob_arm'], m, s.b['arm'+n]); s.b['leg'+n] = bone(parent=s.root); put(P['mob_leg'], m, s.b['leg'+n])
    def pose(s, M, y=0, lean=0, turn=0, tip=0, sq=1., arm=None, leg=None, at=(0, 0)):
        """arm and leg: (forward swing, outward) of the left and the right one; sq = how much he is stretched"""
        place(s.root, M); H = T(at[0], y, at[1])@R('y', turn)@R('x', lean)@R('z', tip); place(s.body, H@S(1/math.sqrt(sq), sq, 1/math.sqrt(sq)))
        for i, (n, k) in enumerate((('l', 1), ('r', -1))): place(s.b['arm'+n], T(k*.165, .365, 0)@R('z', k*arm[i][1])@R('x', -arm[i][0])); place(s.b['leg'+n], H@T(k*.098, .195, 0)@R('z', k*leg[i][1])@R('x', -leg[i][0]))
def run(m, M, u): a = 46*sn(u); h = abs(cs(u)); m.pose(M, .055*h, 7, 9*sn(u), 5*cs(u), .95+.09*h, ((-a*.9+20, 42+14*h), (a*.9+20, 42+14*h)), ((a, 4), (-a, 4)))
def hit(m, M, u): k = math.sin(math.pi*u); m.pose(M, .13*k, 16-34*(1-u)*k+20*u*k, 0, 0, .92+.16*k, ((150*k+14, 24), (150*k+14, 24)), ((34*k, 9), (-30*k, 9)), (0, .10*k))
def fall(m, M, u): e = 1-(1-u)**2; m.pose(M, .10+.14*math.sin(math.pi*min(1, u*1.15))*(1-.3*u), -82*e, 10*u, 8*u, 1, ((70+70*e, 62), (60+80*e, 66)), ((40+20*e, 22), (62*(1-u)+22, 24)), (0, .36*e))
def lights():
    """the sun of this road: over the player's left shoulder, 45 degrees high"""
    world('#e3ecff', .95, .5); sun((.70, -1, -.72), 2.9, 7, '#fff3e0')
if __name__ == '__main__':
    src, out, *tl = args(); reset(48); lights(); P = {n: load(src, n) for n in ('mob_blue', 'mob_red', 'mob_arm', 'mob_leg')}; LAMPS = list(bpy.data.objects)
    TEAM = dict(red=rubber('red', '#e62a20', '#ff8d78', .42), blue=rubber('blue', '#3f9ff2', '#bdf0ff', .50)); eye = mat('eye', '#ffffff', .4, emit='#ffffff'); bsdf(eye).inputs['Emission Strength'].default_value = .35
    for team, m in TEAM.items():
        for o in list(bpy.data.objects):
            if o not in LAMPS and o.type != 'CAMERA': bpy.data.objects.remove(o)
        for n in ('mob_arm', 'mob_leg'): P[n].materials.clear()
        men = [[Mob(team, P, m, eye) for _ in range(COLS)] for _ in range(DIRS)]
        for tilt in [int(t) for t in tl] or TILTS:
            gz = CELL/math.sin(math.radians(tilt))
            for d in range(DIRS):
                for c in range(COLS):
                    M = T((c+.5-COLS/2)*CELL, 0, (d+.5-DIRS/2)*gz)@R('y', d*360/DIRS); k, u = (run, c/RUN) if c < RUN else (hit, (c-RUN+.5)/HIT) if c < RUN+HIT else (fall, (c-RUN-HIT+1)/FALL); k(men[d][c], M, u)
            ortho(tilt, COLS*CELL, DIRS*CELL, TILTS[tilt], (0, .47, 0), 90); render('%s/mob_%s_%d.png' % (out, team, tilt), transparent=True)
