"""The king's moves for the game: blender -P king_frames.py -- king.npz outdir move first last. Each picture covers BOX around the place where the board meets the floor."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from king import *
import poses, json
Z = 72.; BX = 330.                       # how deep he stands, and the board's right side while the pictures are taken
MOVES = dict(push=(32, lambda u: poses.push(u), 66), strain=(32, lambda u: poses.push(u, 38, 71, 14, -114, 12), 71), back=(24, poses.back, 0), cheer=(24, poses.cheer, None))
BOX = dict(push=(-8, 130, 138), strain=(-8, 140, 132), back=(-14, 78, 146), cheer=(-52, 52, 170))
if __name__ == '__main__':
    npz, out, mv, a, b = args(); a, b = int(a), int(b); s = reset(96); s.render.use_persistent_data = False; lights(); g = King(npz); n, f, gap = MOVES[mv]; x0, x1, h = BOX[mv]; PPU = 2.4
    fl = mesh('floor', [(-400, FLOOR, 0), (1200, FLOOR, 0), (1200, FLOOR, D), (-400, FLOOR, D)], [(0, 1, 2, 3)], mat('fl', '#c98a0c')); fl.is_shadow_catcher = True
    w, hh = x1-x0, h+6; c = camera(CX, CY, w, hh, DIST, PPU); c.data.shift_x = (BX+(x0+x1)/2-CX)/hh if hh > 0 else 0; c.data.shift_y = -((FLOOR+3-hh/2)-CY)/hh
    k = DIST/(DIST+Z)                    # places at his depth look this much closer to the middle
    for i in range(a, min(b, n)):
        p = f(i/n); yaw = math.radians(p['yaw']); X = CX+(BX-CX)/k
        if gap is not None and mv != 'back': X += gap*abs(math.sin(yaw))+2
        elif mv == 'back': X += 4
        g.pose(x=X, y=FLOOR, z=Z, **p); render('%s/%s_%02d.png' % (out, mv, i), transparent=True)
