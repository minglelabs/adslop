"""The little men of the cannon game, every pose on one sheet:  blender -b --factory-startup -P soldier.py -- <out folder> [tilt ...]
One picture per team and tilt (degrees the camera looks down): rows = directions he faces, columns = frames. A man is 1 high here; the game scales him."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
RUN, HIT, FALL = 8, 6, 6; COLS = RUN+HIT+FALL; DIRS = 8; CELL = 1.5; PX = 64          # frames; a cell is 1.5 x 1.5 man heights at 64 points a unit
TILTS = (40, 52, 64); sn = lambda t: math.sin(2*math.pi*t); cs = lambda t: math.cos(2*math.pi*t)
TEAM = dict(blue=dict(coat='#1c56e4', light='#3b86ff', dark='#0c2470', trim='#7fb4ff', skin='#c99a86', steel='#a9c2f0'), red=dict(coat='#ae0f1c', light='#d0252f', dark='#4a070e', trim='#e8686a', skin='#c98a72', steel='#d9a3a0'))
class Man:
    def __init__(s, t):
        q = TEAM[t]; A = mat('coat', q['coat'], .42, 0, .5, coat=.35); L = mat('light', q['light'], .3, 0, .5, coat=.7); D = mat('dark', q['dark'], .6); K = mat('skin', q['skin'], .6); ST = mat('steel', q['steel'], .3, .5); W = mat('trim', q['trim'], .4); B = mat('boot', '#2a2028', .6)
        s.root = bone(); s.hip = bone(parent=s.root); s.chest = bone(parent=s.hip); s.head = bone(parent=s.chest); s.b = {}
        lathe([(0, .13), (.10, .13), (.135, .06), (.15, -.02), (.185, -.12), (.17, -.125), (0, -.05)], A, s.hip, None, 24, 50, wave=lambda a, t_, r: r*(1+.05*math.sin(a*8)*(t_ > .55)))      # the coat's skirt
        cyl(.148, .148, .035, D, s.hip, T(0, .02, 0), 24, .01); box(.05, .045, .03, W, s.hip, T(0, .037, .145), .008)
        lathe([(0, .30), (.06, .30), (.12, .27), (.155, .20), (.15, .10), (.125, .02), (0, .0)], A, s.chest, S(1.06, 1, .86), 24, 60)
        torus(.085, .028, L, s.chest, T(0, .29, 0), 24, 8)
        for k in (1, -1): ball(.078, L, s.chest, T(k*.165, .235, 0)@S(1, .85, 1.05), 20)
        ball(.108, K, s.head, T(0, .10, .01), 20)
        # the helmet: a round shiny cap, a brim, a guard down the nose, cheeks and neck covered, a low crest
        lathe([(0, .152), (.05, .146), (.095, .118), (.128, .07), (.14, .01), (.138, -.02), (.13, -.02)], L, s.head, T(0, .115, 0), 28, 60)
        lathe([(.136, .0), (.158, -.012), (.160, -.026), (.136, -.022)], W, s.head, T(0, .115, 0), 28, 40)
        lathe([(.132, -.02), (.128, -.10), (.120, -.10), (.122, -.02)], L, s.head, T(0, .115, 0)@R('y', 180), 24, 60, sweep=230); box(.026, .09, .02, W, s.head, T(0, .07, .142), .006)
        tube([(0, .235, .10), (0, .285, .03), (0, .285, -.06), (0, .22, -.14), (0, .14, -.17)], [.012, .022, .026, .024, .014], D, s.head, None, 10, 1.)
        for n, k in (('l', 1), ('r', -1)):
            u = s.b['arm'+n] = bone(parent=s.chest); place(u, T(k*.17, .22, 0)); limb((0, 0, 0), (0, -.115, 0), .046, .042, A, u); f = s.b['fore'+n] = bone(parent=u); limb((0, 0, 0), (0, -.10, 0), .042, .036, L, f); ball(.042, D, f, T(0, -.12, 0), 14)
            t_ = s.b['leg'+n] = bone(parent=s.hip); limb((0, 0, 0), (0, -.15, 0), .062, .052, D, t_); c = s.b['shin'+n] = bone(parent=t_); limb((0, 0, 0), (0, -.13, 0), .05, .044, B, c); limb((0, -.155, -.01), (0, -.16, .065), .042, .036, B, c)
        h = s.b['forel']; g = bone(parent=h); place(g, T(.045, -.075, .02)@R('y', 78)); lathe([(0, .035), (.05, .032), (.11, .018), (.14, 0), (.135, -.012), (0, -.004)], L, g, R('x', 90), 28, 40); torus(.138, .014, W, g, R('x', 90), 28, 8); ball(.04, W, g, T(0, 0, .03), 14)
        g = bone(parent=s.b['forer']); place(g, T(0, -.125, .0)@R('x', 82)); s.sword = g; box(.036, .36, .012, ST, g, T(0, .25, 0), .005, 2, .45); box(.12, .022, .03, W, g, T(0, .06, 0), .006); cyl(.014, .014, .12, D, g, T(0, -.05, 0), 10)
    def pose(s, M, hip=(0, .335, 0), lean=0, twist=0, roll=0, chest=0, head=0, arm=None, leg=None, sword=82):
        place(s.root, M); place(s.hip, T(*hip)@R('y', twist*.4)@R('x', lean)@R('z', roll)); place(s.chest, T(0, .06, 0)@R('y', twist)@R('x', chest)); place(s.head, T(0, .30, .005)@R('x', head)@R('y', -twist))
        for n, k in (('l', 1), ('r', -1)):
            a, o, e = arm[n]; place(s.b['arm'+n], T(k*.17, .22, 0)@R('z', k*o)@R('x', -a)); place(s.b['fore'+n], T(0, -.115, 0)@R('x', -e)); a, o, e = leg[n]; place(s.b['leg'+n], T(k*.062, -.01, 0)@R('z', k*o)@R('x', -a)); place(s.b['shin'+n], T(0, -.15, 0)@R('x', e))
        place(s.sword, T(0, -.125, 0)@R('x', sword))
def run(m, M, u):
    a = 38*sn(u); m.pose(M, (0, .325+.022*abs(cs(u)), 0), 9, 9*sn(u), 0, 4, -8, dict(l=(28-a*.4, 14, 78), r=(12+a*.7, 12, 62)), dict(l=(a+6, 2, 18+34*max(0, -cs(u))), r=(-a+6, 2, 18+34*max(0, cs(u)))), 74)
def hit(m, M, u):       # wind up over the shoulder, cut down, back
    k = min(1, u*3)*(u < .45)+max(0, 1-(u-.45)*5)*(u >= .45); m.pose(M, (0, .325, .02*(1-k)), 6-10*k, 26*k-14, 0, 6-12*k, -6, dict(l=(48, 18, 66), r=(70+92*k, 12, 26+60*k)), dict(l=(24, 5, 22), r=(-20, 5, 14)), 86-20*k)
def fall(m, M, u):      # knocked backwards, on his back at the end, his middle over his own spot
    e = 1-(1-u)**2; m.pose(M@T(0, .10*math.sin(math.pi*min(1, u*1.2)), .42*e)@R('x', -86*e), (0, .335-.225*e*.2, 0), -6, 8*u, 6*u, -10*(1-u), -16*(1-u), dict(l=(60*u+20, 30+40*u, 30), r=(110*u, 30+36*u, 24)), dict(l=(26*u, 8, 30*u), r=(48*(1-u)+8, 10, 46*(1-u)+6)), 60)
def lights():
    world('#dfe8ff', .72, .5); sun((.62, -1, -.28), 3.1, 9, '#fff1dc')
if __name__ == '__main__':
    out, *tl = args(); s = reset(64); lights()
    for team in TEAM:
        for o in list(bpy.data.objects):
            if o.type not in ('LIGHT',): bpy.data.objects.remove(o)
        men = []
        for tilt in [int(t) for t in tl] or TILTS:
            sy = math.sin(math.radians(tilt)); gx, gz = CELL, CELL/sy          # a cell in the picture and the ground it covers
            if not men: men = [[Man(team) for _ in range(COLS)] for _ in range(DIRS)]
            for d in range(DIRS):
                for c in range(COLS):
                    M = T((c+.5-COLS/2)*gx, 0, (d+.5-DIRS/2)*gz)@R('y', d*360/DIRS); k, u = (run, c/RUN) if c < RUN else (hit, (c-RUN)/HIT) if c < RUN+HIT else (fall, (c-RUN-HIT+1)/FALL); k(men[d][c], M, u)
            w, h = COLS*CELL, DIRS*CELL; ct = math.cos(math.radians(tilt)); cam = ortho(tilt, w, h, PX, (0, .47, 0)); bpy.context.scene.camera = cam
            render('%s/%s_%d.png' % (out, team, tilt), transparent=True)
