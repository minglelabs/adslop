import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from king import *
from poses import POSES
out, npz = args()[:2]; s = reset(48); lights(); k = King(npz); b = mesh('bg', [(-400, -400, 150), (900, -400, 150), (900, 400, 150), (-400, 400, 150)], [(0, 1, 2, 3)], mat('bg', '#3a2820')); mesh('fl', [(-400, 0, -80), (900, 0, -80), (900, 0, 160), (-400, 0, 160)], [(0, 1, 2, 3)], mat('fl', '#c98a0c'))
n = args()[2]; k.pose(y=0, z=40, **POSES[n]); f = float(args()[3]) if len(args()) > 3 else 1; camera(0, -78 if f == 1 else -128, 190/f, 180/f, 1100, 3.6*f); render(out)
