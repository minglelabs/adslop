"""The king alone at some frames of the opening: blender -P test_intro.py -- king.npz out A|B frame:cx:cy:r ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from intro import *
npz, out, shot, *L = args(); s = reset(16); lights(); g = King(npz); cam = camera(CX, CY, 650, 813, DIST, 1.3); tr = keys.track(getattr(keys, shot)); tr = {shot: tr}
for q in L: f, cx, cy, r = map(float, q.split(':')); act(g, shot, f, tr); shoot(cam, shot, f, (cx-r, cy-r, cx+r, cy+r), 470/r/2); render('%s/%s%03d.png' % (out, shot, f), transparent=True)
