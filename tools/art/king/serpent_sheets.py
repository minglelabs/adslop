"""Pictures of the serpent for the game. body: one pitch of a straight body, seen from above, lit from many sides, so the game can bend it along any path.
head: the head turned to every direction it takes on its way down. python: blender -P serpent_sheets.py -- body out.png | head out.png head.npz"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from serpent import *
from mathutils import Matrix as MX
def suns(turn=0., sky=.50, key=1.75):
    """the castle's light, turned around the line of sight"""
    world('#fff3e2', sky); c, s = math.cos(turn), math.sin(turn); x, y = .22, .62; sun(x*c-y*s, x*s+y*c, .95, key, 50, '#fff6ea')
def body_sheet(path, dirs=24, ppu=2.4, half=60):
    """row i: a body whose head end points i * 360 / dirs degrees clockwise from the right; in the picture the head end is always on the right"""
    s = reset(96); m = skin('skin'); at = frames([(-500, 0, 0), (500, 0, 0)]); body(at, 1000-2, 26, m); W = PITCH*ppu; w = round(W); T = []
    cam = camera(0, 0, PITCH*3, half*2, 1128, w*3/(PITCH*3)); s.render.resolution_x = w*3; s.render.resolution_y = round(half*2*ppu); cam.data.shift_x = 0
    for i in range(dirs):
        for o in [o for o in s.objects if o.type == 'LIGHT']: bpy.data.objects.remove(o)
        suns(-i*2*math.pi/dirs); f = path % i; render(f, transparent=True)
def head_sheet(path, npz, a0, a1, n, ppu=2.4, size=200, k=1.12):
    s = reset(96); m = skin('skin'); h = head(npz, m); suns(0, .36, 2.5); camera(0, 0, size, size, 1128, ppu)
    for i in range(n):
        a = math.radians(a0+(a1-a0)*i/(n-1)); d = np.array((math.cos(a), math.sin(a), .10)); side = np.array((-math.sin(a), math.cos(a), 0)); up = np.array((0, 0, -1.))+side*(-.30 if math.cos(a) > 0 else .30)*(1 if abs(math.cos(a)) > .25 else abs(math.cos(a))/.25)
        place(h, d*28*k, d, up, k); render(path % i, transparent=True)
if __name__ == '__main__' and args():
    A = args()
    if A[0] == 'body': body_sheet(A[1])
    if A[0] == 'head': head_sheet(A[1], A[2], 0, 180, 25)
