"""The last row of the soldiers' sheets: a blue rider on a galloping horse seen from behind, eight frames:  blender -b --factory-startup -P rider.py -- <out folder> [tilt ...]
Drawn 1.7 times smaller than the men, so that he fits a man's cell; the game draws him 1.7 times bigger."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soldier import *; import props
out, *tl = args(); reset(64); lights(); K = 1/1.7
for c in range(8):
    u = c/8; X = (c+.5-COLS/2)*CELL; root = props.horse(); b = {o.name.split('.')[0]: o for o in root.children_recursive}; b['root'] = root
    place(root, T(X, .10*max(0, sn(u))*K, .05)@R('y', 90)@S(K)@R('z', 7*sn(u+.12)))
    for n, x, z, a in (('fl', .36, .13, 46*sn(u+.05)+8), ('fr', .36, -.13, 46*sn(u+.17)+8), ('bl', -.40, .14, -50*sn(u-.02)), ('br', -.40, -.14, -50*sn(u+.10))): place(b[n], T(x, .58, z)@R('z', a))
    place(b['neck'], T(.44, .80, 0)@R('z', -12+9*sn(u+.3)))
    m = Man('blue'); m.pose(T(X, (.10*max(0, sn(u))+.70)*K, .05-.02*K)@R('x', -7*sn(u+.12))@S(K)@R('y', 180), (0, .335, 0), 16, 0, 0, 8, -14, dict(l=(52, 16, 60), r=(66, 20, 40)), dict(l=(58, 34, 66), r=(58, 34, 66)), 70)
for tilt in [int(t) for t in tl] or TILTS:
    bpy.context.scene.camera = ortho(tilt, COLS*CELL, CELL, PX, (0, .47, 0)); render('%s/rider_%d.png' % (out, tilt), transparent=True)
