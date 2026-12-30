"""A few poses side by side, to look at:  blender -b --factory-startup -P look.py -- <npz folder> <out.png> <who> [tilt] [points per unit] [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from people import *
a = args(); src, out, who = a[:3]; tilt = float(a[3]) if len(a) > 3 else 33; px = int(a[4]) if len(a) > 4 else 150; s = reset(int(a[5]) if len(a) > 5 else 24); lights()
if who == 'zombies':
    m = zmats(); m = dict(cloth=m['cloth'], skin=m['skin'], shoe=m['shoe'], hair=m['hair'])
    for i in range(6): b = Body(src+'/z%d.npz' % i); b.dress(**m); place(b.root, T((i-2.5)*1.5, 0, 0)); zrun(b, i, .1+i*.17)
    shot(out, tilt, 9.4, 2.4, px, (0, .85, 0))
if who == 'soldier':
    m = smats()
    for i in range(5):
        b = Body(src+'/man.npz'); b.dress(**m); q = kit(b); place(b.root, T((i-2)*1.75, 0, 0)@R('y', 180 if i < 4 else 0))
        if i < 3: g = gatling(q, i*15); stance(b, g, side=(0, -1, 1)[i], u=.12)
        else: g = rifle(q); rrun(b, g, .15) if i == 3 else rstand(b, g)
    shot(out, tilt, 9.0, 2.4, px, (0, .85, 0))
if who in ('wolf', 'butcher'):
    from monsters import *
    bpy.context.scene.cycles_curves.shape = 'RIBBONS' if hasattr(bpy.context.scene, 'cycles_curves') else 'RIBBONS'
    if who == 'wolf':
        for i in range(3): b = make_wolf(src); place(b.root, T((i-1)*1.75, 0, 0)); wolf_pose(b, 0, (0, 1, 0)[i], (0, .9, .2)[i], (0, 0, 180)[i])
        shot(out, tilt, 5.4, 2.5, px, (0, .95, 0))
    else:
        for i in range(3):
            b = make_butcher(src); place(b.root, T((i-1)*1.8, 0, 0)); butch_walk(b, .15) if i == 0 else butch_slam(b, (.5, .95)[i-1])
        shot(out, tilt, 5.6, 2.9, px, (0, 1.0, 0))
