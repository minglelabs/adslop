"""The still parts of the puzzle's screen: blender -P layers.py -- all|front|shade|wood out.png"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
X0, X1, Y0, Y1, PPU = -510, 1160, -340, 1060, float(os.environ.get('PPU', 2.2))
def shot(px, x0=X0, x1=X1, y0=Y0, y1=Y1):
    """the game's own camera, showing more to every side: the lens is shifted so that the vanishing point stays put"""
    s = bpy.context.scene; w, h = x1-x0, y1-y0; c = camera(CX, CY, w, h, DIST, px); m = max(w, h); c.data.shift_x = ((x0+x1)/2-CX)/h; c.data.shift_y = -((y0+y1)/2-CY)/h; return c
if __name__ == '__main__':
    kind, out = args()[:2]; s = reset(int(os.environ.get('SPP', 160 if kind != 'shade' else 256)))
    if kind == 'wood':
        # the boards: a long plank lying across the picture, 400 x 40 units
        world('#fff3e2', .55); sun(.1, .5, .95, 1.7, 40); r, H, W = rng(4), 400, 2000; y, x = np.mgrid[0:H, 0:W].astype(float); g = noise2(H, W, (24, 3), 5, 3)*.6+noise2(H, W, (90, 5), 6, 2)*.4; ring = np.sin((y/H*9+noise2(H, W, (3, 4), 7, 2)*5)*2*math.pi)*.5+.5
        k = np.clip(g*.75+ring*.25, 0, 1)[..., None]; a = np.array((92, 62, 44.))*(1-k)+np.array((136, 98, 74.))*k; m = mat('wood2', rough=.6, spec=.25); tiled(m, image('wood', a/255), 400, 80, 0, 0, 'xy', image('woodh', k[..., 0], False), .5)
        box(0, 0, 0, 400, 40, 20, m, 1.4); camera(200, 20, 404, 44, 1128, 2.4); render(out, transparent=True); sys.exit()
    M, a = build(); shot(PPU if kind != 'shade' else .55)
    if kind == 'all': render(out)
    if kind == 'front':
        for o in s.objects:
            if o.type == 'MESH' and o.get('layer') != 'front': o.visible_camera = False
        render(out, transparent=True)
    if kind == 'shade':
        m = mat('white', '#ffffff', rough=1, spec=0); bsdf(m).inputs['Base Color'].default_value = (.5, .5, .5, 1)
        for o in s.objects:
            if o.type == 'MESH': o.visible_camera = False
        o = mesh('screen', [(-900, TOP, 50.7), (1800, TOP, 50.7), (1800, 1400, 50.7), (-900, 1400, 50.7)], [(0, 1, 2, 3)], m); fix(o)
        for q in o.data.polygons:
            if q.normal.y > 0: q.flip()
        render(out)
