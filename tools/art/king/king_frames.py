"""The king's moves for the game: blender -P king_frames.py -- king.npz outdir [push:4 back:0-23 ...]. One Blender at a time: each takes some 6 GB. Each picture covers BOX around the place where the board meets the floor."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from king import *
import poses, json
Z = 72.; BX = 330.                       # how deep he stands, and the board's right side while the pictures are taken
MOVES = dict(push=(32, lambda u: poses.push(u), 71), strain=(32, lambda u: poses.push(u, 39, 80, 12, -112, 12), 80), back=(24, poses.back, 0), cheer=(24, poses.cheer, None), turn=(14, lambda u: poses.turn(u*14/13), 71))
BOX = dict(push=(-8, 140, 138), strain=(-8, 152, 132), back=(-14, 78, 146), cheer=(-52, 52, 170), turn=(-22, 124, 150))
if __name__ == '__main__':
    npz, out, *jobs = args(); s = reset(96); s.render.use_persistent_data = False; lights(); g = King(npz); PPU = 2.4
    fl = mesh('floor', [(-400, FLOOR, 0), (1200, FLOOR, 0), (1200, FLOOR, D), (-400, FLOOR, D)], [(0, 1, 2, 3)], mat('fl', '#c98a0c')); fl.is_shadow_catcher = True; c = camera(CX, CY, 100, 100, DIST, PPU)
    k = DIST/(DIST+Z)                    # places at his depth look this much closer to the middle
    for job in jobs or MOVES:            # a move, "push:4", or "push:0-31"
        mv, _, r = job.partition(':'); n, f, gap = MOVES[mv]; a, _, b = r.partition('-'); a = int(a or 0); b = int(b) if b else (a if r else n-1)
        x0, x1, h = BOX[mv]; w, hh = x1-x0, h+6; c.data.angle = 2*math.atan(hh/2/DIST); c.data.shift_x = (BX+(x0+x1)/2-CX)/hh; c.data.shift_y = -((FLOOR+3-hh/2)-CY)/hh; s.render.resolution_x = round(w*PPU); s.render.resolution_y = round(hh*PPU)
        for i in range(a, min(b+1, n)):
            p = f(i/n); yaw = math.radians(p['yaw']); X = CX+(BX-CX)/k
            if mv == 'back': X += 4
            elif gap is not None: X += gap*abs(math.sin(yaw))+2
            if mv == 'turn': k_ = (i/13)**2*(3-2*i/13); X = CX+(BX-CX)/k+(71*abs(math.sin(math.radians(110)))+2)*(1-k_)+4*k_+math.sin(math.pi*i/13)*10
            g.pose(x=X, y=FLOOR, z=Z, **p); render('%s/%s_%02d.png' % (out, mv, i), transparent=True)
