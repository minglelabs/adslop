"""Things of the watchtower road in a row, as the ad's camera sees them:  blender -b --factory-startup -P test_watch.py -- out.png name[@yaw][,name...] [tilt] [points per unit] [height of the picture] [distance between them]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import watch
def lights(): world('#d6d8ee', .62, .5); sun((-.65, -1, -1.24), 3.0, 3, '#fff4e6')
if __name__ == '__main__':
    out, names, *r = args(); r = [float(v) for v in r]+[None]*4; tilt, px, h, gap = [d if v is None else v for v, d in zip(r, (20, 190, 3.4, 1.9))]; reset(24); lights(); catcher(0, 200, '#aaa6b2'); l = names.split(',')
    for i, n in enumerate(l): n, _, a = n.partition('@'); k = watch.MODELS[n](); g = bone(); k.parent = g; place(g, T((i-(len(l)-1)/2)*gap, 0, 0)@R('y', float(a or 0)))
    ortho(tilt, gap*len(l), h, px, (0, h*.42, 0)); render(out, transparent=True)
