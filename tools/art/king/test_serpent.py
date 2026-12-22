import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serpent import *
out, npz = args()[:2]; s = reset(48); lights(); m = skin('skin'); h = head(npz, m); K = 1.12
neck = lambda l0: (lambda l: .80+.20*np.clip((l0-l)/60, 0, 1))
if args()[2] == 'side':
    at = frames([(500, 40, 0), (150, 30, 0), (60, 10, 0), (0, -30, 0)], (0, -.62, -.78)); L = at.length; body(at, L-8, 10, m, taper=neck(L-8)); p, t, u = at(np.array([L]))
    place(h, (-52, -42, -8), (-1, .10, -.34), (-.05, -.86, -.50), K); camera(35, 0, 330, 250, 700, 2.6)
else:
    at = frames([(500, 0, 0), (0, 0, 0)], (0, -.3, -1)); L = at.length; body(at, L-62, 10, m, taper=neck(L-62))
    place(h, (0, 0, -4), (-1, .0, .10), (0, -.3, -1), K); camera(35, 0, 330, 250, 900, 2.6)
    at = frames([(500, 0, 0), (0, 0, 0)], (0, -.3, -1))
b = mesh('bg', [(-400, -400, 60), (900, -400, 60), (900, 400, 60), (-400, 400, 60)], [(0, 1, 2, 3)], mat('bg', '#3a2820')); render(out)
