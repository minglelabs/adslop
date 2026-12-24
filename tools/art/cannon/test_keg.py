"""One figure of the bridge as the ad's camera sees it:  blender -b --factory-startup -P test_keg.py -- out.png name [tilt] [points per unit] [width] [height] [yaw] [middle]     (yaw 180 = from behind)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import keg
def lights(): world('#d9dcf4', .62, .5); sun((-.42, -1, -.75), 2.9, 3, '#fff3e6')
if __name__ == '__main__':
    out, name, *r = args(); r = [float(v) for v in r]+[None]*6; tilt, px, w, h, yaw, mid = [d if v is None else v for v, d in zip(r, (20, 300, 1.2, 1.3, 0, .5))]; s = reset(32); lights(); catcher(0, 200, '#b9b0ae'); root = keg.MODELS[name](); place(root, R('y', yaw)); ortho(tilt, w, h, px, (0, mid, 0)); render(out, transparent=True)
