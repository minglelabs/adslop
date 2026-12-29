"""What happens in the opening of the twelfth map and when: the gardener's poses, the bush, the camera. Times are the ad's own seconds; the game takes over at LEN. garden_film.py builds the set and takes the pictures.
Places in the world are the game's. A pose is written in the gardener's own axes (x to his left, y up, z forward; he is 100 tall); most were read off the ad's frames."""
import numpy as np, math
RX = lambda a: np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
RY = lambda a: np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
RZ = lambda a: np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
def euler(p=0, y=0, r=0): p, y, r = map(math.radians, (p, y, r)); return RY(y)@RX(p)@RZ(r)
def nrm(v): v = np.asarray(v, float); return v/max(np.linalg.norm(v), 1e-9)
def ease(t): t = np.clip(t, 0, 1); return t*t*(3-2*t)
FPS, LEN = 30, 3.8
WIN = dict(tall=(-24, 744, -140, 1420), wide=(-1040, 1760, 0, 1280))      # what the two cuts show, in points of the ad's frame
SIZE = .0078                                              # he is .78 high
K0 = np.array((-2.27, 0., -8.60)); FRONT = -9.06          # where he works, the front of the hedge
HOLE = (-1.665, .555, .235)                                # the hole he cuts: x, y, how wide
MUZZLE = np.array((0, .344, -.116))
# ---- a smooth way through keys that never overshoots
def way(t, T, Y):
    T = np.asarray(T, float); Y = np.asarray(Y, float); Y = Y[:, None] if Y.ndim == 1 else Y; n = len(T); t = min(max(t, T[0]), T[-1]); i = min(max(int(np.searchsorted(T, t, 'right'))-1, 0), n-2); h = np.diff(T)[:, None]; d = np.diff(Y, axis=0)/h; m = np.zeros_like(Y)
    if n > 2: w1, w2 = 2*h[1:]+h[:-1], h[1:]+2*h[:-1]; a, b = d[:-1], d[1:]; ok = a*b > 0; m[1:-1] = np.where(ok, (w1+w2)/(w1/np.where(ok, a, 1)+w2/np.where(ok, b, 1)), 0)
    m[0], m[-1] = d[0], d[-1]; H = h[i, 0]; k = (t-T[i])/H; return (2*k**3-3*k**2+1)*Y[i]+(k**3-2*k**2+k)*H*m[i]+(-2*k**3+3*k**2)*Y[i+1]+(k**3-k**2)*H*m[i+1]
# ---- the poses
BEND = 11.
def handle(op, k): a = math.radians(op/2+BEND)*(-1 if k == 0 else 1); return np.array((math.sin(a), -math.cos(a)))
def hand(wrist, fingers, back, kind='hold'): x = nrm(fingers); y = np.asarray(back, float); y = nrm(y-x*(y@x)); return np.asarray(wrist, float), np.stack([x, y, np.cross(x, y)], 1), kind
def grip(sh, far, back, side, sd):
    """a hand (sd 1 left, -1 right) round a handle of the shears"""
    pv, A, op = sh; q = np.array((*handle(op, 0 if side == 'a' else 1), 0.)); h = np.asarray(pv)+A@(q*far); hz = -(A@q)*sd; hy = np.asarray(back, float); hy = nrm(hy-hz*(hy@hz)); hx = np.cross(hy, hz); return h-hx*5.5+hy*3.6, np.stack([hx, hy, hz], 1), 'grip'
def held(yaw, pv, phi, op, tip=0):
    """the shears as the viewer sees them: pivot, where the blades point (degrees from the right), how far open"""
    R = RY(math.radians(yaw)).T; p, t = math.radians(phi), math.radians(tip); Y = np.array((math.cos(p)*math.cos(t), math.sin(p)*math.cos(t), math.sin(t))); X = nrm(np.cross(Y, (0, 0, 1))); return R@np.array(pv, float), R@np.stack([X, Y, np.cross(X, Y)], 1), op
def along(pv, up, face, op): Y = nrm(up); Z = np.asarray(face, float); Z = nrm(Z-Y*(Z@Y)); return np.asarray(pv, float), np.stack([np.cross(Y, Z), Y, Z], 1), op
FOOT = lambda x, z, turn=0, up=0, pitch=0, roll=0: (np.array((x, up, z), float), euler(pitch, turn, roll))
BASE = dict(yaw=0, lean=0, size=1, at=(0, 0, 0), pelvis=(0, 40, 0), hips=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), feet=(FOOT(7.5, 1, 14), FOOT(-7.5, 1, -14)), knees=((.15, .1, 1), (-.15, .1, 1)), hands=None, elbows=((.6, -.7, -.5), (-.6, -.7, -.5)), face='smug', eyes=(.62, .16), look=(0, 0), brows=(.1, 0, .5), skirt=(0, 0), tab=(0, 0), lift=(0, 0), sly=0, shrug=0, squash=1, hem=1, sink=0, reach=1, collar=1, slim=1, leg=1, shears=None, show=False)
def P(**k): return {**BASE, **k}
def snip(op, phi=64, face='puck', eyes=None, look=(0, 0), brows=None, head=(-3, 4, -3), **k):
    yaw = 17; R = RY(math.radians(yaw)).T; v = lambda *a: R@np.array(a, float); sh = held(yaw, (21.5, 70.5-(36-op)*.05, 19), phi, op, 6)
    return P(yaw=yaw, at=(-.050, 0, 0), face=face, eyes=eyes, look=look, brows=brows, shears=sh, show=True, hands=(grip(sh, 22, v(.6, 0, -.55), 'b', 1), grip(sh, 38, v(-.1, .25, 1), 'a', -1)), elbows=(v(.75, -.7, -.3), v(-.9, -.45, -.2)), feet=(FOOT(19, -6, 22), FOOT(-15.5, 5, -30)), head=head, chest=(0, -3, 0), lift=(0, 1.5), **k)
def run(ph, over=0., **k):
    """ph 0: his left foot in front, .5: his right. over: how far the shears stand up beside his helmet. Running he is slimmer and his legs are shorter, like the ad's"""
    a = math.cos(ph*2*math.pi); f = lambda sd, a: FOOT(sd*6.5, 16*a+2, sd*6, max(0, -a)*11+3*(1-abs(a)), max(0, -a)*50-max(0, a)*22); sh = along((-19-3*over, 72+1.0*a+8*over, 2-2*over), (.60-.18*over, .40, -.69-.12*over), (-.3, .75, .55), 3); q = grip(sh, 25, (-.75, -.55, .30), 'a', -1)
    return P(**{**dict(pelvis=(0, 31.0+1.8*abs(a), -2), hips=(10, -6*a, 2*a), chest=(5, 9*a, -1*a), head=(-11, -2*a, -1*a), feet=(f(1, a), f(-1, -a)), hands=(hand((27, 40+4*a, 10-12*a), (.12, -.70, .6-.35*a), (1, .1, 0), 'fist'), q), elbows=((.85, -.35, -.55), (-.9, -.35, .1)), shears=sh, show=True, tab=(-1, 2), skirt=(-1.0*a, -3), eyes=(.42, .10), sly=-.30, brows=(-1.0, -.9, .3), look=(0, -2), lift=(0, 2), hem=.70, sink=4, collar=.94, slim=.84, leg=.80), **k})
hug = lambda y, z, w, up=.0: (hand((w, y+1, z-5), (-.30, up, .9), (.95, .1, .3)), hand((-w, y-3, z-5), (.30, up, .9), (-.95, .1, .3)))
KEYS = [
    (0.00, snip(36)), (.14, snip(4, 60)), (.24, snip(4, 60)), (.40, snip(36)), (.54, snip(4, 60)), (.64, snip(4, 60)), (.80, snip(36)),
    (.86, snip(36, face='gasp', eyes=(.72, .10), look=(6, 0), brows=(.4, .2, .5))), (.95, snip(36, face='gasp', eyes=(1., .05), look=(16, 0), brows=(1.2, .6, .5), head=(-5, 14, -2), pelvis=(0, 41.5, 0), shrug=1.5)),
    (1.08, snip(37, face='yell', eyes=(1., .05), look=(12, -2), brows=(1.4, .9, .4), head=(-6, 9, -3), pelvis=(0, 41, 0), shrug=2)), (1.30, snip(36, face='yell', eyes=(1., .05), look=(9, -2), brows=(1.3, .9, .4), head=(-4, 5, -4))), (1.55, snip(36, face='yell', eyes=(1., .05), look=(9, -2), brows=(1.3, .9, .4), head=(-4, 6, -3))),
    (1.60, P(yaw=20, at=(-.020, 0, 0), pelvis=(0, 38, 0), hips=(6, 0, 0), chest=(4, 2, 0), head=(4, 8, -2), face='yell', eyes=(.95, .06), look=(8, -14), brows=(1.2, .9, .4), feet=(FOOT(16, -6, 22), FOOT(-16, 5, -30)), hands=(hand((25, 47, 12), (.25, -.75, .45), (.9, .2, .1)), hand((-25, 45, 14), (-.1, -.7, .6), (-.9, .2, .1))), elbows=((.9, -.4, -.4), (-.9, -.4, -.4)), shears=held(20, (14, 64, 26), 70, 33, 8), show=True)),
    (1.65, P(yaw=32, at=(.050, 0, 0), pelvis=(0, 34, -5), hips=(24, 0, 0), chest=(14, 6, 0), head=(-24, 10, 0), face='gasp', eyes=(.60, .1), look=(6, -18), brows=(.5, .4, .4), feet=(FOOT(17, 1, 20), FOOT(-19, 0, -34)), hands=(hand((25, 36, 20), (.2, -.45, .85), (.7, .7, .1)), hand((-22, 24, 24), (0, -.6, .8), (-.6, .7, .1))), elbows=((.9, -.1, -.4), (-.9, -.1, -.4)), shears=held(20, (-46, 14, 30), 176, 24, 10), show=True)),
    (1.71, P(yaw=46, at=(.045, 0, .02), pelvis=(-2, 29, -12), hips=(44, 0, 0), chest=(20, 4, 0), head=(-44, -22, 0), face='grit', eyes=(.50, .1), look=(4, -14), brows=(-.1, -.4, .4), feet=(FOOT(17, 6, 18), FOOT(-20, -6, -26)), hands=hug(15, 38, 21), elbows=((1, .1, -.1), (-1, .1, -.1)), shears=held(20, (-30, -6, 30), 190, 20, 10), show=False)),
    (1.77, P(yaw=46, at=(.045, 0, .02), pelvis=(-2, 28, -12), hips=(45, 0, 0), chest=(21, 4, 0), head=(-44, -22, 0), face='grit', eyes=(.50, .1), look=(4, -14), brows=(-.1, -.4, .4), feet=(FOOT(17, 6, 18), FOOT(-20, -6, -26)), hands=hug(14, 38, 21), elbows=((1, .1, -.1), (-1, .1, -.1)))),
    (1.85, P(yaw=58, at=(.055, 0, .02), pelvis=(-1, 32, -10), hips=(34, 0, 0), chest=(18, 2, 0), head=(-37, -22, 0), face='grit', eyes=(.50, .1), look=(4, -10), brows=(-.1, -.4, .4), feet=(FOOT(15, 8, 14), FOOT(-18, -10, -22)), hands=hug(24, 38, 21), elbows=((1, .1, -.1), (-1, .1, -.1)))),
    (1.905, P(yaw=74, at=(.040, 0, .02), pelvis=(0, 35, 0), hips=(24, 0, 0), chest=(9, 0, 0), head=(-28, -14, 0), face='grit', eyes=(.6, .1), look=(4, -4), brows=(-.1, -.4, .4), feet=(FOOT(11, 14, 8), FOOT(-12, -13, -16)), hands=hug(38, 39, 19), elbows=((1, -.1, -.1), (-1, -.1, -.1)), tab=(0, 3))),
    (1.955, P(yaw=78, at=(.030, 0, .02), reach=1.12, pelvis=(0, 39, 8), hips=(15, 0, 0), chest=(6, 0, 0), head=(-15, 2, 0), face='grit', eyes=(.6, .1), look=(4, 0), brows=(-.1, -.4, .4), feet=(FOOT(8, 17, 6), FOOT(-10, -18, -12)), hands=(hand((13, 74, 43), (-.10, .25, .95), (.9, .25, .1)), hand((-13, 69, 45), (.10, .2, .95), (-.9, .25, .1))), elbows=((.8, -.5, -.1), (-.8, -.5, -.1)), tab=(0, 7))),
    (2.00, P(yaw=79, at=(.030, 0, .02), reach=1.2, pelvis=(0, 41.0, 11), hips=(12, 0, 0), chest=(5, 0, 0), head=(-12, 2, 0), face='grit', eyes=(.6, .1), look=(4, 0), brows=(-.1, -.4, .4), feet=(FOOT(7, 19, 4), FOOT(-9, -24, -10, 1.6, 16)), hands=(hand((11, 82, 47), (0, .85, .25), (0, .25, -.95), 'push'), hand((-11, 75, 52), (0, .80, .30), (0, .3, -.95), 'push')), elbows=((.8, -.5, -.1), (-.8, -.5, -.1)), tab=(0, 12), skirt=(0, -2))),
    (2.14, P(yaw=79, at=(.030, 0, .02), reach=1.2, pelvis=(0, 40.6, 12), hips=(13, 0, 0), chest=(5, 0, 0), head=(-13, 2, 0), face='grit', eyes=(.6, .1), look=(4, 0), brows=(-.1, -.4, .4), feet=(FOOT(7, 19, 4), FOOT(-9, -24, -10, 1.6, 16)), hands=(hand((11, 82, 47), (0, .85, .25), (0, .25, -.95), 'push'), hand((-11, 75, 52), (0, .80, .30), (0, .3, -.95), 'push')), elbows=((.8, -.5, -.1), (-.8, -.5, -.1)), tab=(0, 12), skirt=(0, -2))),
    (2.20, P(yaw=38, at=(.060, 0, .03), pelvis=(0, 37, 1), hips=(12, 4, 0), chest=(4, 4, 0), head=(-2, -4, 0), face='smug', eyes=(.6, .12), look=(-6, 0), brows=(.2, 0, .4), feet=(FOOT(14, 6, 10), FOOT(-14, -8, -10)), hands=(hand((22, 56, 24), (.1, -.1, .95), (.6, .7, 0)), hand((-15, 46, 28), (.2, -.2, .95), (-.6, .7, 0))), elbows=((.9, -.3, -.3), (-.9, -.3, -.3)), tab=(0, 5))),
    (2.29, P(yaw=10, at=(.010, 0, .05), hips=(0, 0, -2), chest=(-3, 0, 2), head=(0, -4, -3), eyes=(.23, .16), look=(-12, 0), brows=(.5, -.1, .5), feet=(FOOT(8.5, 1, 14), FOOT(-8.5, 2, -12)), hands=(hand((17, 42, -14), (-.9, -.2, -.3), (.2, .1, -.95)), hand((-17, 42, -14), (.9, -.2, -.3), (-.2, .1, -.95))), elbows=((.95, -.2, .15), (-.95, -.2, .15)), shrug=1.)),
    (2.44, P(yaw=8, at=(-.055, 0, .07), hips=(0, 0, -2), chest=(-4, 0, 2), head=(-1, 4, 3), eyes=(.23, .16), look=(8, 0), brows=(.6, -.1, .5), feet=(FOOT(8.5, 1, 14), FOOT(-8.5, 2, -12)), hands=(hand((17, 42, -14), (-.9, -.2, -.3), (.2, .1, -.95)), hand((-17, 42, -14), (.9, -.2, -.3), (-.2, .1, -.95))), elbows=((.95, -.2, .15), (-.95, -.2, .15)), shrug=1.5)),
    (2.55, P(yaw=6, at=(-.085, 0, .14), hips=(3, 4, 0), chest=(0, -4, 0), head=(1, 3, 2), eyes=(.30, .14), look=(0, 0), brows=(.5, -.1, .5), feet=(FOOT(8, -4, 12), FOOT(-8, 8, -10, 2, -10)), hands=(hand((27, 43, 4), (.2, -.8, .4), (.9, .1, -.2), 'fist'), hand((-19, 42, -8), (.5, -.5, -.3), (-.6, .1, -.7), 'fist')), elbows=((.9, -.3, -.4), (-.95, -.2, .0)), shears=along((-20, 58, -16), (.2, .9, -.4), (-.3, .4, .9), 3), show=False)),
    (2.62, run(.42, yaw=4, pelvis=(0, 34.5, -1), hips=(7, 4, -2), chest=(3, -5, 1), head=(-7, 2, 2), eyes=(.36, .12), sly=-.1, brows=(-.2, -.4, .4), look=(0, 0), skirt=(0, 0), hem=.88, slim=.95, leg=.90)),
    (2.72, run(.56, yaw=0, hips=(9, -4, 2), chest=(4, 6, -1), head=(-9, 0, 0), eyes=(.40, .10), sly=-.2, brows=(-.6, -.6, .4), look=(0, 0), skirt=(0, -1), slim=.88)),
    (2.79, run(.92)), (2.86, run(1.02)), (2.93, run(1.16, over=.25)), (3.00, run(1.52, over=.8)), (3.07, run(1.66, over=1.)), (3.14, run(1.90, over=1.)),
    (3.19, run(2.10, lean=8, pelvis=(0, 33, 0), hips=(14, 0, 0), chest=(6, 0, 0), head=(-13, 0, 0), skirt=(0, 2), over=1., feet=(FOOT(6.5, -10, 6, 13, 58), FOOT(-6.5, -3, -6, 5, 32)))),
    (3.245, run(2.10, lean=14, pelvis=(0, 33, 0), hips=(14, 0, 0), chest=(6, 0, 0), head=(-13, 0, 0), skirt=(0, 2), over=1., feet=(FOOT(6.5, -10, 6, 13, 58), FOOT(-6.5, -3, -6, 5, 32)))),
    (3.30, run(3.0, lean=92, hips=(8, 0, 0), chest=(4, 0, 0), head=(-14, 0, 0), feet=(FOOT(10, -20, 8, 17, 85), FOOT(-8, -6, -8, 4, 60)), face='grin', hands=(hand((30, 60, 12), (.8, .5, .3), (.5, -.6, -.6)), hand((-30, 60, 12), (-.8, .5, .3), (-.5, -.6, -.6))), elbows=((.9, .2, -.3), (-.9, .2, -.3)), show=False, size=.98)),
    (3.36, run(3.0, lean=97, hips=(6, 0, 0), chest=(2, 0, 0), head=(-4, 0, 0), feet=(FOOT(10, -8, 8, 4, 60), FOOT(-9, -24, -8, 20, 95)), face='grin', hands=(hand((18, 82, 10), (.1, .95, .2), (.7, 0, -.6)), hand((-18, 82, 10), (-.1, .95, .2), (-.7, 0, -.6))), elbows=((.9, .2, -.3), (-.9, .2, -.3)), show=False, size=.80)),
    (3.42, run(3.0, lean=98, hips=(4, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), feet=(FOOT(10, -24, 8, 20, 95), FOOT(-9, -9, -8, 4, 60)), face='grin', hands=(hand((14, 84, 8), (.0, .95, .2), (.7, 0, -.6)), hand((-14, 84, 8), (0, .95, .2), (-.7, 0, -.6))), elbows=((.9, .2, -.3), (-.9, .2, -.3)), show=False, size=.62)),
    (3.52, run(3.0, lean=98, hips=(4, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), feet=(FOOT(9, -9, 8, 4, 60), FOOT(-9, -24, -8, 20, 95)), face='grin', hands=(hand((12, 84, 6), (.0, .95, .2), (.7, 0, -.6)), hand((-12, 84, 6), (0, .95, .2), (-.7, 0, -.6))), elbows=((.9, .2, -.3), (-.9, .2, -.3)), show=False, size=.30))]
# from 2.6 s on he runs down the garden: seconds, where he is (world) and how big
PATH = [(2.55, (-2.355, 0, -8.46, 1.01)), (2.60, (-2.319, 0.04, -8.205, 1.08)), (2.65, (-2.241, 0.07, -8.075, 1.12)), (2.72, (-2.01, 0.06, -7.688, 1.14)), (2.80, (-1.583, 0.065, -6.449, 1.14)), (2.85, (-1.181, 0.085, -4.983, 1.16)), (2.90, (-0.77, 0.085, -2.994, 1.18)), (2.95, (-0.494, 0.1, -1.851, 1.22)), (3.00, (-0.379, 0.1, -1.54, 1.25)), (3.05, (-0.356, 0.09, -1.083, 1.26)), (3.10, (-0.322, 0.08, -0.764, 1.24)), (3.15, (-0.295, 0.09, -0.796, 1.26)), (3.20, (-0.261, 0.14, -0.857, 1.31)), (3.245, (-0.255, 0.19, -0.80, 1.26)), (3.30, (-0.214, 0.40, -0.70, 1.00)), (3.36, (-0.22, 0.36, -0.52, 0.84)), (3.42, (-0.224, 0.34, -0.23, 0.62)), (3.52, (-0.239, 0.344, -0.12, 0.30))]
F = [('yaw', 1), ('lean', 1), ('size', 1), ('at', 3), ('pelvis', 3), ('hips', 3), ('chest', 3), ('head', 3), ('look', 2), ('skirt', 2), ('tab', 2), ('lift', 2), ('sly', 1), ('shrug', 1), ('squash', 1), ('hem', 1), ('sink', 1), ('reach', 1), ('collar', 1), ('slim', 1), ('leg', 1)]
def flat(p):
    v = [np.atleast_1d(np.asarray(p[n], float)) for n, _ in F]; v += [np.asarray(p['eyes'] or (0, .1), float), np.asarray(p['brows'] or (0, 0, .5), float)]
    for i in (0, 1): v += [np.asarray(p['feet'][i][0], float), np.asarray(p['feet'][i][1], float).ravel(), nrm(p['knees'][i]), np.asarray(p['hands'][i][0], float), np.asarray(p['hands'][i][1], float).ravel(), nrm(p['elbows'][i])]
    s = p['shears']; v += [np.asarray(s[0], float), np.asarray(s[1], float).ravel(), np.array([float(s[2])])]; return np.concatenate(v)
def square(M): u, _, w = np.linalg.svd(M); return u@w
last = None; KEYS.sort(key=lambda k: k[0])
for _, p in KEYS: p['shears'] = p['shears'] or last; last = p['shears']
KT = np.array([k[0] for k in KEYS]); KV = np.array([flat(p) for _, p in KEYS])
def act(t):
    """the arguments of Man.pose at a time, or nothing once he is gone"""
    if t >= KT[-1]: return None
    v = way(t, KT, KV); i = int(np.searchsorted(KT, t+1e-6, 'right'))-1; j = min(i+1, len(KEYS)-1); now = KEYS[i][1] if t < (KT[i]+KT[j])/2 else KEYS[j][1]; o = 0; p = {}
    def take(n):
        nonlocal o
        o += n; return v[o-n:o]
    for n, k in F: q = take(k); p[n] = float(q[0]) if k == 1 else tuple(q)
    eyes, brows = tuple(take(2)), tuple(take(3)); p['eyes'] = eyes if now['eyes'] else (None, 0); p['brows'] = brows if now['brows'] else None; p['feet'], p['knees'], p['hands'], p['elbows'] = [], [], [], []
    for i_ in (0, 1): p['feet'].append((take(3), square(take(9).reshape(3, 3)))); p['knees'].append(take(3)); p['hands'].append((take(3), square(take(9).reshape(3, 3)), now['hands'][i_][2])); p['elbows'].append(take(3))
    s = (take(3), square(take(9).reshape(3, 3)), float(take(1)[0])); p['shears'] = s if KEYS[i][1]['show'] and not 1.675 < t < 2.55 else None; p['face'] = now['face']; p['fine'] = t > 2.58; size = p.pop('size'); at = K0+np.array(p['at'])
    if t > PATH[0][0]: *at, size = way(t, [q[0] for q in PATH], [q[1] for q in PATH]); at = np.array(at)
    k = float(ease((t-1.02)/.08)*ease((1.60-t)/.06))                                    # he trembles while he screams
    if k: p['head'] = tuple(np.array(p['head'])+k*np.array((1.1*math.sin(t*92), 1.5*math.sin(t*75+1), 1.3*math.sin(t*83)))); at = at+k*np.array((.0030*math.sin(t*88), 0, 0))
    p['at'] = tuple(at); p['scale'] = SIZE*size
    if p['shears'] is not None and p['hands'][0][2] == 'grip' and t < 1.56:                  # both hands stay on the handles while the shears open and close
        R = RY(math.radians(p['yaw'])).T; u = lambda *a: R@np.array(a, float); p['hands'] = [grip(s, 22, u(.6, 0, -.55), 'b', 1), grip(s, 38, u(-.1, .25, 1), 'a', -1)]
    return p
# ---- the bush: where its middle is, how it is turned
BUSH = [(1.655, (-1.74, -.22, -8.26), -8), (1.70, (-1.875, .085, -8.33), 0), (1.77, (-1.885, .100, -8.33), 5), (1.80, (-1.945, .185, -8.34), 7), (1.85, (-1.900, .245, -8.38), 10), (1.905, (-1.885, .295, -8.46), 16), (1.955, (-1.755, .505, -8.70), 22), (2.00, (-1.675, .56, -9.00), 26)]
def bush(t):
    if not 1.655 < t < 2.03: return None
    T = [b[0] for b in BUSH]; return way(t, T, [b[1] for b in BUSH]), float(way(t, T, [b[2] for b in BUSH])[0])
# ---- the cannon stands a little nearer to him and is a little bigger until the camera is above it
GUN = [(2.85, (-.33, -.14, 1.09)), (2.95, (-.302, -.17, 1.09)), (3.00, (-.236, -.42, 1.09)), (3.05, (-.243, -.34, 1.10)), (3.10, (-.25, -.17, 1.10)), (3.15, (-.235, -.08, 1.06)), (3.20, (-.210, -.06, .97)), (3.25, (-.211, -.09, .94)), (3.30, (-.214, -.17, .87)), (3.35, (-.220, -.15, .92)), (3.40, (-.222, -.06, .98)), (3.45, (-.234, 0, 1)), (3.55, (-.242, 0, 1)), (3.65, (-.272, 0, 1)), (3.80, (-.30, 0, 1))]
FAT = [(2.80, 1.14), (3.20, 1.14), (3.40, 1.05), (3.55, 1)]                            # and its barrel is rounder until he is inside
def fat(t): return float(way(t, [q[0] for q in FAT], [q[1:] for q in FAT])[0])
def gun(t): return way(t, [g[0] for g in GUN], [g[1] for g in GUN])
# ---- the cloud that puffs out of the muzzle as he goes in: seconds, where and how big in points of the ad's frame, how much of it one sees
PUFF = [(3.26, (324, 772, 40, 0)), (3.285, (323, 783, 62, 1)), (3.30, (322, 790, 74, 1)), (3.35, (319, 816, 82, 1)), (3.40, (315, 842, 90, 1)), (3.45, (308, 866, 100, 1)), (3.50, (302, 900, 112, .97)), (3.55, (297, 936, 123, .72)), (3.65, (286, 968, 135, .20)), (3.70, (281, 980, 140, 0))]
def puff(t): return tuple(way(t, [q[0] for q in PUFF], [q[1] for q in PUFF])) if PUFF[0][0] < t < PUFF[-1][0] else None
# ---- and the blue light on the muzzle's ring after he has gone in: seconds, how strong
GLOW = [(3.46, 0), (3.52, .22), (3.62, .42), (3.70, .30), (3.80, 0)]
def glow(t):
    if not GLOW[0][0] < t < GLOW[-1][0]: return None
    x, y = seen(MUZZLE+np.array((gun(t)[0], 0, 0)), t); return x, y-4, 34, float(way(t, [g[0] for g in GLOW], [g[1] for g in GLOW])[0])
# ---- where everything moves so fast that a picture has to be several: from, to, how many
FAST = [(.05, .17, 3), (.45, .57, 3), (1.56, 1.76, 6), (1.84, 2.02, 6), (2.13, 2.30, 5), (2.50, 2.78, 4), (2.78, 3.58, 6), (3.58, 3.78, 3)]; SHUTTER = .55
def split(f):
    """the moments a picture is made of"""
    t = f/FPS; n = max([k for a, b, k in FAST if a <= t <= b] or [1]); return [t+(i-(n-1)/2)/n*SHUTTER/FPS for i in range(n)] if n > 1 else [t]
# ---- the camera: eye, degrees down, degrees to the right, half the height of the ad's frame as a slope
HALF = .2642; REST = dict(eye=(.004, 16.53, 20.65), half=.22857/1.3)
# seconds, eye, where the foot of the hedge lies in the ad's frame (from which follows how far it looks down; below 0 = degrees down), degrees to the right. In the end it looks .68 degrees less far down than the game does and still moves a little: the game goes on with both
_ = [(0.00, (-2.117, 0.738, -6.14), None, 0, HALF), (2.56, (-2.117, 0.738, -6.14), None, 0, HALF), (2.65, (-2.08, 0.742, -5.9), 975, 1, HALF), (2.75, (-1.84, 0.76, -5.28), 889, 2, HALF), (2.80, (-1.52, 0.78, -4.1), 751, 1.5, HALF), (2.85, (-1.1, 0.8, -2.45), 663, 0.5, HALF), (2.90, (-0.58, 0.85, -0.3), 566, -2, HALF), (2.95, (-0.19, 0.98, 1.3), 505, -3.7, HALF), (3.00, (-0.1, 1.42, 2.3), 305, -2.55, HALF), (3.05, (-0.107, 1.78, 3.05), 222, -1.94, HALF), (3.10, (-0.115, 2.08, 3.68), 184, -1.35, HALF), (3.15, (-0.1, 2.32, 4.1), 158, -0.95, HALF), (3.20, (-0.07, 2.8, 4.7), 142, -0.3, HALF), (3.25, (-0.065, 3.25, 5.1), 145, -0.1, HALF), (3.30, (-0.062, 3.7, 5.5), 165, 0, HALF), (3.35, (-0.058, 4.3, 6.2), 200, 0, HALF), (3.40, (-0.062, 5.1, 7.1), 225, 0, HALF), (3.45, (-0.07, 6, 8), 255, 0, HALF), (3.55, (-0.055, 8, 9.9), 322, 0, 0.26), (3.65, (-0.03, 10.8, 13), 366, 0, 0.238), (3.70, (-0.016, 13.207, 16.213), -32.577, 0, .207), (3.75, (-0.004, 15.155, 18.814), -33.07, 0, .1873), (3.80, REST['eye'], -33.411, 0, REST['half'])]
def tilt(e, foot, half): return 4.95 if e[1] < .75 else -foot if foot < 0 else math.degrees(math.atan2(e[1], e[2]-FRONT)+math.atan((640-foot)*half/640))
CAM = [(t, e, tilt(e, f, h), y, h) for t, e, f, y, h in _]
def camera(t): v = way(t, [c[0] for c in CAM], [(*c[1], c[2], c[3], c[4]) for c in CAM]); return v[:3], v[3], v[4], v[5]
def seen(p, t):
    """where a place in the world is in the ad's frame (720 x 1280)"""
    e, down, yaw, half = camera(t); q = RX(math.radians(down))@RY(math.radians(yaw))@(np.asarray(p, float)-e); return 360+q[0]/-q[2]*640/half, 640-q[1]/-q[2]*640/half
