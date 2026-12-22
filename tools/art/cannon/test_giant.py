"""the giant from the game's camera and from the front:  blender -b --factory-startup -P test_giant.py -- out.png [tilt] [points per unit] [pose number]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from giant import *
out, *r = args(); tilt = int(r[0]) if r else 45; px = int(r[1]) if len(r) > 1 else 150; u = float(r[2]) if len(r) > 2 else .1; s = reset(48); lights(); catcher(); g = Giant(); g.pose(walk(u)); ortho(tilt, 4.6, 3.9, px, (0, 1.25, 0)); render(out, transparent=True)
