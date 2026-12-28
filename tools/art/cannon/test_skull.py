"""Things of the eighth and the tenth map in a row:  BLOBS=<folder> blender -b --factory-startup -P test_skull.py -- out.png name[@yaw][,name...] [tilt] [points per unit] [height of the picture] [distance between them] [middle of the picture]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import props
def lights(): world('#c9d4ee', .62, .5); sun((.52, -1, -.70), 3.2, 3, '#fff0da')
if __name__ == '__main__':
    out, names, *r = args(); r = [float(v) for v in r]+[None]*5; tilt, px, h, gap, mid = [d if v is None else v for v, d in zip(r, (20, 190, 3.4, 1.9, None))]; reset(20); lights(); catcher(0, 200, '#bfa88e'); l = names.split(',')
    for i, n in enumerate(l): n, _, a = n.partition('@'); k = props.MODELS[n](); g = bone(); k.parent = g; place(g, T((i-(len(l)-1)/2)*gap, 0, 0)@R('y', float(a or 0)))
    for o in bpy.data.objects:
        if o.name.split('.')[0] in ('gripr', 'clawl'): [setattr(c, 'hide_render', True) for c in o.children]
    ortho(tilt, gap*len(l), h, px, (0, h*.42 if mid is None else mid, 0)); render(out, transparent=True)
