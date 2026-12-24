"""The red horde of the bridge with the two barrels, every pose on one sheet:  blender -b --factory-startup -P foe.py -- <folder of keg_soft.py> <out folder> [tilt ...]
The same order as mob.py (rows = eight directions, columns = 8 running, 6 leaping, 6 falling); this camera looks nearly level. A man is 1 high here (.84 in the game). Then: python sheets.py foe <out folder> <site/assets/cannon>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mob import load, put, RUN, HIT, FALL, COLS, DIRS, CELL, sn, cs
TILTS = {6: 60, 15: 96}; K = 1/.857
class Foe:
    def __init__(s, P, m, leg):
        s.root = bone(); s.body = bone(parent=s.root); put(P['foe_top'], m, s.body, S(K)); s.b = {}
        for n in 'lr': s.b[n] = bone(parent=s.root); put(P['foe_leg'], leg, s.b[n], S(K))
    def pose(s, M, y=0, lean=0, turn=0, tip=0, sq=1., leg=((0, 0), (0, 0)), at=(0, 0)):
        place(s.root, M); H = T(at[0], y, at[1])@R('y', turn)@R('x', lean)@R('z', tip); place(s.body, H@S(1/math.sqrt(sq), sq, 1/math.sqrt(sq)))
        for i, (n, k) in enumerate((('l', 1), ('r', -1))): place(s.b[n], H@T(k*.100, .365, 0)@R('z', k*leg[i][1])@R('x', -leg[i][0]))
def run(m, M, u): a = 38*sn(u); m.pose(M, .035*abs(cs(u)), 6, 7*sn(u), 5*cs(u), .97+.05*abs(cs(u)), ((a, 2), (-a, 2)))
def hit(m, M, u): k = math.sin(math.pi*u); m.pose(M, .10*k, 18-30*(1-u)*k+16*u*k, 0, 0, .94+.12*k, ((28*k, 6), (-24*k, 6)), (0, .10*k))
def fall(m, M, u): e = 1-(1-u)**2; m.pose(M, .06+.16*math.sin(math.pi*min(1, u*1.15))*(1-.3*u), -84*e, 12*u, 9*u, 1, ((36+20*e, 12), (54*(1-u)+16, 14)), (0, .34*e))
if __name__ == '__main__':
    src, out, *tl = args(); reset(48); world('#dcdcf6', .40, .4); sun((-.42, -1, -.75), 3.5, 5, '#fff3e6'); P = {n: load(src, n) for n in ('foe_top', 'foe_leg')}; LAMPS = list(bpy.data.objects)
    m = mat('red', '#d8151a', .52, 0, .30, coat=.10); leg = mat('leg', '#7a2a30', .55, 0, .4)
    men = [[Foe(P, m, leg) for _ in range(COLS)] for _ in range(DIRS)]
    for tilt in [int(t) for t in tl] or TILTS:
        gz = CELL/math.sin(math.radians(tilt))
        for d in range(DIRS):
            for c in range(COLS):
                M = T((c+.5-COLS/2)*CELL, 0, (d+.5-DIRS/2)*gz)@R('y', d*360/DIRS); k, u = (run, c/RUN) if c < RUN else (hit, (c-RUN+.5)/HIT) if c < RUN+HIT else (fall, (c-RUN-HIT+1)/FALL); k(men[d][c], M, u)
        ortho(tilt, COLS*CELL, DIRS*CELL, TILTS[tilt], (0, .47, 0), 200); render('%s/foe_%d.png' % (out, tilt), transparent=True)
