"""one model from the game's camera:  blender -b --factory-startup -P test_props.py -- out.png name [tilt] [points per unit] [width] [height] [yaw]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import props
from giant import lights
out, name, *r = args(); r = [float(v) for v in r]+[None]*5; tilt, px, w, h, yaw = [d if v is None else v for v, d in zip(r, (45, 120, 4, 4, 0))]; r_y = {'horse': .5, 'tower': .5, 'bell': .3, 'trio': .3, 'jet': .3}.get(name, .9); s = reset(40); lights(); catcher(); t = 0
for i, n in enumerate(name.split('+')):
    root = props.MODELS[n]()
    if n in ('pack', 'drum'): place(root, T(0, .30, 0))
ortho(tilt, w, h, px, (0, r_y, 0), yaw=yaw); render(out, transparent=True)
