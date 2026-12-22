"""a few poses, large:  blender -b --factory-startup -P test_soldier.py -- out.png [tilt] [points per unit]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from soldier import *
out, *r = args(); tilt = int(r[0]) if r else 50; px = int(r[1]) if len(r) > 1 else 200; s = reset(48); lights(); catcher(); gz = 1.45/math.sin(math.radians(tilt))
for row, team in enumerate(TEAM):
    for c, (f, u, d) in enumerate(((run, .0, 180), (run, .25, 180), (run, .6, 0), (hit, .15, 180), (hit, .5, 0), (fall, .5, 0), (fall, 1., 180), (run, .4, 90))): f(Man(team), T((c-3.5)*1.3, 0, (row-.5)*gz)@R('y', d), u)
ortho(tilt, 8*1.3+.3, 3.1, px, (0, .4, 0)); s.view_settings.view_transform = 'Standard'; bpy.data.worlds['w'].node_tree.nodes; render(out, transparent=True)
