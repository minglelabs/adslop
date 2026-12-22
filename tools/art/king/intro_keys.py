"""The king's acting in the opening, read off the ad frame by frame. K(frame, x, y, ...): where his feet are seen on the wall's plane, then the pose (see King.pose).
A is the first shot (the pipe, the lid), B the second (the slide, the floor, the steel arm); each has the ad's own units."""
import numpy as np, math
import poses
from poses import palm, wave
from king import nrm
def hd(f, b):
    """a hand with the fingers along f and its back towards b"""
    x = nrm(f); y = np.asarray(b, float); y = nrm(y-x*(y@x)); return np.stack([x, y, np.cross(x, y)], 1)
UP, FW, OUT = (0, 1, 0), (0, 0, 1), (1, 0, 0)
A, B = [], []
REST = dict(yaw=0, roll=0, z=72, tilt=(0, 0, 0), pelvis=((0, 48, 0), (0, 0, 0)), chest=(0, 0, 0), head=(0, 0, 0), look=(0, 0), brows=.6, swing=(0, 0, 0), neck=(0, -2, 1), arm=1., sag=0., long=1.31, tall=1., elbows=[(.6, -.6, -.5), (-.6, -.6, -.5)], knees=[(.12, .1, 1), (-.12, .1, 1)],
    hands=[((32, 60, 10), hd((.2, -.8, .5), (1, 0, 0)), 'open'), ((-32, 60, 10), hd((-.2, -.8, .5), (-1, 0, 0)), 'open')], feet=[((8.5, 9.4, 0), (0, 8, 0)), ((-8.5, 9.4, 0), (0, -8, 0))])
def K(L, f, x, y, **p): L.append((f, {**REST, 'x': x, 'y': y, **p}))
def LR(l, r): return [l, r]

# ---- the pipe
up = LR(((25, 148, 4), wave(1, 6), 'open'), ((-25, 148, 4), wave(-1, 6), 'open')); el = [(1, 0, .2), (-1, 0, .2)]
K(A, 0, 560, 134, roll=9, pelvis=((0, 52, 0), (-6, 0, 2)), chest=(-4, 0, 0), head=(2, 0, 0), look=(0, 6), hands=up, elbows=el, feet=[((9, 32, -6), (45, 6, 0)), ((-8, 9, 0), (52, -4, 0))], knees=[(.25, .3, 1), (-.1, .2, 1)], neck=(0, -5, 1))
K(A, 6, 494, 207, roll=31, pelvis=((0, 50, 0), (-6, 0, -4)), chest=(-4, 0, 3), head=(2, 0, -4), look=(-4, 6), hands=LR(((30, 146, 4), wave(1, 14), 'open'), ((-20, 147, 4), wave(-1, -6), 'open')), elbows=el, feet=[((10, 20, 2), (45, 8, 0)), ((-9, 10, 6), (45, -8, 0))], knees=[(.3, .2, 1), (-.3, .2, 1)], neck=(0, -5, 1))
K(A, 12, 387, 280, roll=43, pelvis=((0, 50, 0), (-6, 0, -4)), chest=(-4, 0, 4), head=(2, 0, -4), look=(-4, 6), hands=LR(((32, 144, 4), wave(1, 20), 'open'), ((-20, 147, 4), wave(-1, -8), 'open')), elbows=el, feet=[((10, 18, 2), (45, 8, 0)), ((-9, 10, 6), (45, -8, 0))], knees=[(.3, .2, 1), (-.3, .2, 1)], neck=(0, -5, 1))
K(A, 16, 343, 330, roll=22, pelvis=((0, 51, 0), (-6, 0, 0)), chest=(-4, 0, 0), head=(2, 0, 0), look=(0, 0), hands=up, elbows=el, feet=[((9, 26, -4), (48, 6, 0)), ((-8, 9, 2), (50, -4, 0))], knees=[(.2, .3, 1), (-.1, .2, 1)], neck=(0, -5, 1))
K(A, 19, 329, 407, roll=8, pelvis=((0, 52, 0), (-6, 0, 2)), chest=(-4, 0, 0), head=(4, 0, 0), look=(0, -8), hands=up, elbows=el, feet=[((9, 38, -8), (52, 5, 0)), ((-8, 8, 0), (56, -4, 0))], knees=[(.2, .3, 1), (-.1, .2, 1)], neck=(0, -5, 1))
K(A, 22, 325, 474, roll=3, yaw=-8, z=84, pelvis=((0, 52, 0), (-4, 0, 2)), chest=(-2, 0, 0), head=(6, 0, 0), look=(0, -10), hands=up, elbows=el, feet=[((9, 34, -12), (50, 5, 0)), ((-8, 8, 0), (56, -4, 0))], knees=[(.2, .3, 1), (-.1, .2, 1)], neck=(0, -5, 1), swing=(4, 6, 0))
# ---- on the lid
K(A, 25, 333, 517, yaw=-28, z=96, pelvis=((0, 41, -2), (6, 0, 0)), chest=(2, 0, 0), head=(4, 14, 0), look=(12, -6), hands=LR(((40, 84, 24), hd((.1, .2, 1), (0, 1, 0)), 'open'), ((-42, 98, 34), hd((-.6, .1, .8), (0, 1, 0)), 'open')), elbows=[(.8, -.5, -.3), (-.4, -.9, 0)], feet=[((9, 9.4, -4), (0, 8, 0)), ((-9, 9.4, 4), (0, -8, 0))], swing=(8, 2, 0), brows=1.2)
K(A, 28, 341, 520, yaw=-48, z=96, pelvis=((0, 34, -8), (16, 0, 0)), chest=(14, 0, 0), head=(-6, 6, 0), look=(4, -16), hands=LR(((27, 40, 18), hd((.1, -.9, .4), (.8, 0, -.4)), 'open'), ((-18, 48, 44), hd((-.2, -.3, 1), (0, 1, .3)), 'open')), elbows=[(.6, -.3, -.8), (-.6, -.3, -.6)], feet=[((9, 9.4, -4), (0, 8, 0)), ((-9, 9.4, 6), (0, -8, 0))])
K(A, 31, 360, 529, yaw=-62, z=92, pelvis=((0, 38, -4), (30, 0, 0)), chest=(18, 0, 0), head=(-14, 4, 0), look=(4, -18), hands=LR(((19, 50, 26), hd((-.1, -.8, .6), (.9, 0, 0)), 'open'), ((-10, 52, 58), hd((0, -.4, 1), (0, 1, .3)), 'open')), elbows=[(.6, .1, -.8), (-.6, -.3, -.6)], feet=[((9, 9.4, -8), (12, 8, 0)), ((-9, 20, 20), (0, -8, 0))])
grab = lambda y, z, d=(0, -.35, 1): LR(((6.5, y, z), hd(d, (.35, 1, .2)), 'grip'), ((-6.5, y+1, z-1), hd(d, (-.35, 1, .2)), 'grip'))
K(A, 34, 381, 550, yaw=-84, z=80, pelvis=((0, 46, 20), (42, 0, 0)), chest=(18, 0, 0), head=(-26, 0, 0), look=(0, -20), hands=grab(66, 80, (0, -.7, .8)), elbows=[(.8, .3, -.4), (-.8, .3, -.4)], feet=[((8, 9.4, 0), (8, 6, 0)), ((-9, 36, 38), (0, -6, 0))], arm=1.05)
K(A, 37, 392, 550, yaw=-84, z=78, pelvis=((0, 46, 20), (42, 0, 0)), chest=(18, 0, 0), head=(-26, 0, 0), look=(0, -20), hands=grab(74, 82, (0, -.6, .9)), elbows=[(.8, .3, -.4), (-.8, .3, -.4)], feet=[((8, 9.4, 0), (8, 6, 0)), ((-9, 9.4, 22), (0, -6, 0))], arm=1.05)
K(A, 40, 394, 550, yaw=-82, z=74, pelvis=((0, 41, 2), (24, 0, 0)), chest=(18, 0, 0), head=(-18, 0, 0), look=(0, -12), hands=grab(90, 62, (0, -.2, 1)), elbows=[(.8, -.2, -.6), (-.8, -.2, -.6)], feet=[((8, 9.4, -4), (0, 6, 0)), ((-9, 9.4, 10), (0, -6, 0))])
K(A, 44, 411, 550, yaw=-82, z=72, pelvis=((0, 45, 0), (0, 0, 0)), chest=(2, 0, 0), head=(-2, 0, 0), look=(0, -6), hands=grab(94, 28, (0, .2, 1)), elbows=[(.9, -.3, -.6), (-.9, -.3, -.6)], feet=[((8, 9.4, -5), (0, 6, 0)), ((-9, 9.4, 8), (0, -6, 0))])
HOLD = dict(yaw=-82, z=72, pelvis=((0, 38, -18), (-24, 0, 0)), chest=(-3, 0, 0), head=(12, 0, 0), look=(0, 0), hands=grab(78, 2, (0, -.1, 1)), elbows=[(.7, -.6, 0), (-.7, -.6, 0)], feet=[((8, 9.4, -10), (0, 6, 0)), ((-9, 9.4, 20), (0, -6, 0))], swing=(0, 0, 4))
K(A, 48, 428, 550, **{**HOLD, 'pelvis': ((0, 39, -15), (-18, 0, 0))}); K(A, 51, 431, 550, **HOLD); K(A, 86, 431, 550, **HOLD); K(A, 88, 432, 550, **HOLD)
K(A, 91, 437, 550, yaw=-82, z=72, pelvis=((0, 42, -12), (-9, 0, 0)), chest=(-2, 0, 0), head=(4, 0, 0), hands=grab(94, 28, (0, .1, 1)), elbows=[(.7, -.6, -.1), (-.7, -.6, -.1)], feet=[((8, 9.4, -6), (0, 6, 0)), ((-9, 9.4, 14), (0, -6, 0))])
K(A, 94, 437, 550, yaw=-80, z=72, pelvis=((0, 43, -4), (21, 0, 0)), chest=(8, 0, 0), head=(-20, 0, 0), look=(0, -8), hands=LR(((9, 97, 64), hd((.1, .5, 1), (0, 1, -.6)), 'open'), ((-9, 99, 65), hd((-.1, .5, 1), (0, 1, -.6)), 'open')), elbows=[(.6, -.8, 0), (-.6, -.8, 0)], feet=[((8, 9.4, -8), (0, 6, 0)), ((-9, 9.4, 10), (0, -6, 0))])
# ---- and off again
K(A, 97, 411, 549, yaw=-62, z=78, pelvis=((0, 45, -2), (8, 0, 0)), chest=(6, 0, 0), head=(-8, 4, 0), look=(4, -8), hands=LR(((15, 88, 36), hd((-.1, .2, 1), (0, 1, -.3)), 'open'), ((-18, 104, 47), hd((-.1, .7, 1), (0, 1, -.8)), 'open')), elbows=[(.8, -.8, -.4), (-.6, -.8, 0)], feet=[((8, 9.4, -12), (14, 6, 0)), ((-9, 24, 12), (-6, -6, 0))])
K(A, 100, 378, 545, yaw=-48, z=84, pelvis=((0, 48, 0), (8, 0, 0)), chest=(3, 0, 0), head=(-4, 6, 0), look=(4, -8), hands=LR(((32, 68, 14), hd((.2, -.8, .5), (.9, .2, -.2)), 'open'), ((-26, 104, 40), hd((-.3, .4, 1), (0, 1, -.5)), 'open')), elbows=[(.7, -.2, -.8), (-.6, -.8, 0)], feet=[((8, 28, -24), (45, 6, 0)), ((-9, 10, 12), (0, -6, 0))], swing=(5, 0, -4))
K(A, 103, 349, 531, yaw=-38, z=90, pelvis=((0, 47, 4), (8, 0, 0)), chest=(3, 0, 0), head=(-3, 8, 0), look=(6, -8), hands=LR(((33, 68, 14), hd((.2, -.9, .3), (.9, .2, -.2)), 'open'), ((-30, 70, 34), hd((-.5, .1, 1), (0, 1, -.2)), 'open')), elbows=[(.7, -.1, -.8), (-.8, -.5, -.3)], feet=[((8, 10, -12), (34, 6, 0)), ((-9, 34, 22), (0, -6, 0))])
K(A, 105, 323, 517, yaw=-28, z=92, pelvis=((0, 44, 2), (4, 0, 0)), chest=(2, 0, 0), head=(0, 8, 0), look=(6, -6), hands=LR(((33, 64, 14), hd((.2, -.8, .5), (.9, .2, -.2)), 'open'), ((-32, 70, 24), hd((-.7, 0, .8), (0, 1, 0)), 'open')), elbows=[(.8, -.1, -.6), (-.8, -.4, -.4)], feet=[((9, 9.4, -4), (4, 8, 0)), ((-9, 16, 8), (16, -8, 0))])
K(A, 108, 296, 492, yaw=-6, z=88, roll=-3, pelvis=((0, 41, 0), (0, 0, 2)), chest=(2, 0, 0), head=(4, 0, 2), look=(0, -8), hands=LR(((30, 70, 24), hd((.3, -.5, .8), (.4, .8, 0)), 'open'), ((-36, 54, 12), hd((-.3, -.9, .3), (-.9, .2, 0)), 'open')), elbows=[(1, .1, -.3), (-1, 0, -.4)], feet=[((13, 21, -14), (50, 8, 0)), ((-6, 18, -8), (50, -5, 0))], brows=1.2)
K(A, 111, 224, 476, yaw=0, z=80, roll=2, tilt=(-6, 0, 0), pelvis=((0, 45, 2), (-4, 0, 2)), chest=(0, 0, 0), head=(6, 0, 0), look=(0, -8), hands=LR(((54, 112, 6), hd((.8, .6, .2), (0, .3, -1)), 'open'), ((-58, 97, 8), hd((-1, .1, .2), (0, 1, -.2)), 'open')), elbows=[(.3, -.8, -.4), (-.3, -.8, -.4)], feet=[((12, 14, -12), (48, 8, 0)), ((-11, 8, -8), (50, -8, 0))], brows=1.4)
K(A, 114, 186, 531, roll=12, z=74, pelvis=((0, 51, 0), (-6, 0, 0)), chest=(-4, 0, 0), head=(4, 0, 0), look=(0, -8), hands=up, elbows=el, feet=[((10, 22, -4), (50, 8, 0)), ((-8, 9, 2), (52, -6, 0))], neck=(0, -5, 1), brows=1.4, swing=(6, 8, 0))
K(A, 117, 136, 582, roll=18, z=74, pelvis=((0, 51, 0), (-6, 0, 0)), chest=(-4, 0, 0), head=(4, 0, 0), look=(0, -8), hands=up, elbows=el, feet=[((10, 22, -4), (50, 8, 0)), ((-8, 9, 2), (52, -6, 0))], neck=(0, -5, 1), brows=1.4, swing=(6, 8, 0))
K(A, 121, 70, 650, roll=26, z=74, pelvis=((0, 51, 0), (-6, 0, 0)), chest=(-4, 0, 0), head=(4, 0, 0), look=(0, -8), hands=up, elbows=el, feet=[((10, 22, -4), (50, 8, 0)), ((-8, 9, 2), (52, -6, 0))], neck=(0, -5, 1), brows=1.4)

# ---- the slide: lying back on it, half turned away, his left arm trailing up the slope
YAW0 = -32          # the places of his hands below were read off with this much of a turn
def turned(v, yaw):
    """the same place or direction in the picture, told in the axes of a king turned by yaw"""
    R = lambda a: np.array([[math.cos(math.radians(a)), 0, math.sin(math.radians(a))], [0, -1, 0], [math.sin(math.radians(a)), 0, -math.cos(math.radians(a))]]); return tuple(R(yaw) @ R(YAW0) @ np.asarray(v, float))
def lie(f, x, y, roll, l=(50, 146, 0), r=(-40, 80, 18), ld=(.5, 1, 0), rd=(-.8, -.5, .4), kind='open', yaw=-50, elbows=[(.6, -.5, -.6), (-.8, .5, -.3)], **p):
    T = lambda v: turned(v, yaw); K(B, f, x, y, **{**dict(yaw=yaw, roll=roll, z=48, pelvis=((0, 51, 0), (-4, 0, 2)), chest=(0, 0, 0), head=(2, 30, 26), look=(4, 0), hands=LR((T(l), hd(T(ld), T((.8, -.5, .2))), 'open'), (T(r), hd(T(rd), T((-.2, .9, -.5))), kind)), elbows=[T(e) for e in elbows], feet=[((8, 15, -5), (40, 10, 0)), ((-7, 9.4, 4), (40, -4, 0))], knees=[(.1, .3, 1), (-.2, .2, 1)], neck=(-2, -4, 3), brows=1.1, sag=.2, arm=1.22, long=1.74, tall=1.06), **p})
lie(113, 1262, 38, 46); lie(118, 1152, 108, 47); lie(120, 1092, 143, 47); lie(123, 1010, 201, 47); lie(126, 919, 248, 48); lie(129, 862, 283, 47)
lie(133, 813, 328, 43); lie(137, 779, 356, 39); lie(141, 758, 387, 36, z=60)
stand = dict(z=72, feet=[((8, 15, -6), (44, 12, 0)), ((-7, 9.4, 4), (30, 0, 0))], r=(-36, 74, 20))
lie(145, 744, 392, 34, **stand); lie(150, 733, 404, 34, **stand); lie(158, 723, 408, 34, l=(54, 142, 0), **stand); lie(168, 711, 411, 35, l=(62, 126, 2), ld=(.8, .7, 0), **stand)
low = dict(z=72, feet=[((8, 14, -6), (40, 12, 0)), ((-7, 9.4, 4), (28, 0, 0))], chest=(0, 0, 6))
lie(178, 694, 409, 41, l=(66, 112, 4), ld=(1, .4, .1), r=(-22, 62, 30), **low); lie(188, 679, 407, 48, l=(68, 92, 6), ld=(1, -.1, .2), r=(-18, 62, 32), **low)
lie(198, 656, 409, 53, l=(68, 92, 8), ld=(.8, -.5, .3), r=(-18, 74, 32), rd=(-.2, -.8, .6), **low)
side = dict(tall=1.12, z=74, feet=[((8, 13, -6), (34, 12, 0)), ((-8, 9.4, 4), (24, 0, 0))], sag=.1, arm=1.15)
lie(208, 641, 412, 65, l=(60, 104, 8), ld=(.8, -.2, .3), r=(-24, 88, 32), rd=(.2, -.7, .7), kind='grip', **{**side, 'chest': (4, 0, 8), 'head': (4, 30, 34)}); lie(213, 632, 412, 74, l=(46, 126, 8), ld=(.6, .7, .3), r=(-27, 95, 30), rd=(.3, -.7, .6), kind='grip', **{**side, 'chest': (4, 0, 10), 'head': (4, 30, 38)})
floor = dict(tall=1.14, z=76, feet=[((8, 12, -6), (28, 10, 0)), ((-9, 9.4, 4), (20, 0, 0))], chest=(4, 0, 11), head=(4, 30, 42), sag=.05, arm=1.12, elbows=[(.8, .2, -.3), (-1, .8, .1)])
lie(218, 622, 412, 80, l=(34, 141, 8), ld=(.2, 1, .2), r=(-29, 100, 28), rd=(.4, -.8, .5), kind='grip', **floor); lie(228, 602, 412, 85, l=(29, 144, 8), ld=(0, 1, .2), r=(-29, 102, 28), rd=(.4, -.8, .5), kind='grip', **floor)
lie(236, 580, 413, 86, l=(28, 144, 8), ld=(0, 1, .2), r=(-29, 102, 28), rd=(.4, -.8, .5), kind='grip', **floor); lie(239, 565, 414, 86, l=(28, 144, 8), ld=(0, 1, .2), r=(-29, 102, 28), rd=(.4, -.8, .5), kind='grip', **floor)
lie(241, 545, 415, 86, l=(28, 144, 8), ld=(0, 1, .2), r=(-31, 102, 28), rd=(.4, -.8, .5), kind='grip', **floor); lie(243, 470, 415, 82, l=(38, 136, 8), ld=(-.2, 1, .3), r=(-34, 102, 26), rd=(.3, -.8, .5), kind='grip', **floor)
lie(245, 398, 419, 72, l=(40, 76, 12), ld=(-.2, -1, .3), r=(-44, 88, 24), rd=(-.2, -.6, .6), **{**floor, 'chest': (4, 0, 18), 'head': (2, 26, 32), 'elbows': [(1, .8, -.2), (-.8, .9, .1)], 'arm': 1.05})
# ---- sits up, kneels, goes to the board. From here his feet stay put and his body tips
def rise(f, x, tip, hip, l, r, ld=(-1, -.3, .3), rd=(-.2, 1, .1), yaw=-26, feet=None, **p):
    K(B, f, x, 431, **{**dict(yaw=yaw, z=74, pelvis=((0, hip, 0), (4, 0, -tip)), chest=(6, 0, 0), head=(-4, 4, tip*.55), look=(-4, 4), hands=LR((l, hd(ld, (.3, .8, .4)), 'open'), (r, hd(rd, (.4, .1, -1)), 'open')), elbows=[(1, .5, -.4), (-1, -.4, -.1)], feet=feet or [((12, 10, -20), (60, 10, 0)), ((-10, 10, -14), (50, -10, 0))], knees=[(.5, -.2, 1), (-.4, -.1, 1)], neck=(0, -4, 3), brows=1.1, sag=.6), **p})
# the change of footing falls between two frames, while the arm slams past
rise(247, 365, 50, 24, (50, 12, 14), (18, 86, 14), ld=(-1, -.3, .2), rd=(-.6, .8, .1), feet=[((-6, 12, -16), (60, -20, 0)), ((-24, 14, -10), (50, -30, 0))]); rise(249, 340, 38, 25, (56, 14, 14), (2, 96, 14), rd=(-.3, 1, .1), feet=[((2, 10, -18), (60, 0, 0)), ((-18, 12, -12), (50, -20, 0))])
rise(251, 328, 27, 28, (44, 18, 16), (-16, 102, 16)); rise(253, 318, 17, 33, (40, 36, 20), (-26, 102, 22), ld=(-1, -.1, .4), feet=[((9, 10, -8), (20, 10, 0)), ((-10, 9.4, 0), (0, -10, 0))])
rise(255, 314, 7, 41, (18, 54, 34), (-28, 90, 40), yaw=-38, ld=(-1, 0, .4), rd=(-.1, 1, .1), feet=[((9, 9.4, -4), (0, 8, 0)), ((-9, 9.4, 4), (0, -8, 0))], sag=.2)
K(B, 258, 311, 431, yaw=-66, z=72, pelvis=((0, 47, -2), (2, 0, 0)), chest=(0, 0, 0), head=(-2, 0, 0), look=(0, 4), hands=LR(((13, 82, 34), palm(1, 10), 'push'), ((-11, 90, 42), palm(-1, 4), 'push')), elbows=[(.7, -.8, -.2), (-.6, -.8, 0)], feet=[((8, 9.4, -6), (0, 6, 0)), ((-9, 9.4, 4), (0, -6, 0))])
K(B, 262, 313, 431, yaw=-86, z=72, pelvis=((0, 47, 0), (2, 0, 0)), chest=(0, 0, 0), head=(-2, 0, 0), look=(0, 4), hands=LR(((10, 88, 39), palm(1, 4), 'push'), ((-10, 90, 39), palm(-1, -4), 'push')), elbows=[(.6, -1, -.2), (-.6, -1, -.2)], feet=[((8, 9.4, -7), (0, 6, 0)), ((-9, 9.4, 5), (0, -6, 0))])
K(B, 267, 316, 431, yaw=-92, z=72, pelvis=((0, 47, 0), (5, 0, 0)), chest=(1, 0, 0), head=(-4, 0, 0), look=(0, 0), hands=LR(((10, 88, 43), palm(1, 4), 'push'), ((-10, 90, 43), palm(-1, -4), 'push')), elbows=[(.6, -1, -.2), (-.6, -1, -.2)], feet=[((8, 9.4, -10), (4, 6, 0)), ((-9, 9.4, 5), (0, -6, 0))], neck=(0, -3, 2))
K(B, 272, 321, 431, yaw=-99, z=72, pelvis=((0, 45, 0), (15, 0, 0)), chest=(0, 0, 0), head=(-8, 0, 0), look=(0, -4), hands=LR(((10, 88, 55), palm(1, 5), 'push'), ((-10, 91, 55), palm(-1, -4), 'push')), elbows=[(.5, -1, -.1), (-.5, -1, -.1)], feet=[((8, 9.4, -14), (8, 6, 0)), ((-9, 9.4, 6), (0, -6, 0))], neck=(0, -4, 3.5), arm=1.08)

def pushing(f, u):
    q = poses.push(u); q.pop('chest_off'); q['hands'] = [(h[0], h[1], h[2]) for h in q['hands']]; K(B, f, 252.5+(60*abs(math.sin(math.radians(q['yaw'])))+2)*1128/1200, 431., **q)
pushing(277, -.09); pushing(281, 0.)          # the game goes on from here

def flat(p):
    """a pose as one row of numbers, and what is needed to undo it"""
    o, w = [], []
    for n in ('x', 'y', 'z', 'yaw', 'roll', 'tilt', 'pelvis', 'chest', 'head', 'look', 'brows', 'swing', 'neck', 'arm', 'sag', 'long', 'tall', 'elbows', 'knees'): v = np.asarray(sum(map(tuple, p[n]), ()) if n in ('pelvis', 'elbows', 'knees') else p[n], float).ravel(); w.append((n, len(v), np.ndim(p[n]))); o.append(v)
    for h in p['hands']: o += [np.asarray(h[0], float), np.asarray(h[1], float).ravel()]
    for f in p['feet']: o += [np.asarray(f[0], float), np.asarray(f[1], float)]
    return np.concatenate(o), w
def unflat(v, w, kinds):
    p, i = {}, 0
    for n, k, d in w: q = v[i:i+k]; i += k; p[n] = float(q[0]) if d == 0 else [tuple(q[j:j+3]) for j in range(0, k, 3)] if n in ('pelvis', 'elbows', 'knees') else tuple(q)
    H = []
    for kind in kinds: a = v[i:i+3]; m = v[i+3:i+12].reshape(3, 3); i += 12; x = nrm(m[:, 0]); y = nrm(m[:, 1]-x*(m[:, 1]@x)); H.append((tuple(a), np.stack([x, y, np.cross(x, y)], 1), kind))
    p['hands'] = H; F = []
    for _ in range(2): F.append((tuple(v[i:i+3]), tuple(v[i+3:i+6]))); i += 6
    p['feet'] = F; return p
def pchip(x, Y, t):
    """a smooth way through the keys that never overshoots them"""
    x = np.asarray(x, float); h = np.diff(x); d = np.diff(Y, axis=0)/h[:, None]; m = np.zeros_like(Y); w1 = (2*h[1:]+h[:-1])[:, None]; w2 = (h[1:]+2*h[:-1])[:, None]; a, b = d[:-1], d[1:]; ok = a*b > 0
    with np.errstate(divide='ignore', invalid='ignore'): m[1:-1] = np.where(ok, (w1+w2)/(w1/np.where(ok, a, 1)+w2/np.where(ok, b, 1)), 0)
    m[0], m[-1] = d[0], d[-1]; i = int(np.clip(np.searchsorted(x, t, side='right')-1, 0, len(x)-2)); k = float(np.clip((t-x[i])/h[i], 0, 1)); return (2*k**3-3*k**2+1)*Y[i]+(k**3-2*k**2+k)*h[i]*m[i]+(-2*k**3+3*k**2)*Y[i+1]+(k**3-k**2)*h[i]*m[i+1]
def track(L):
    x = [f for f, _ in L]; F = [flat(p) for _, p in L]; Y = np.stack([f[0] for f in F])
    def at(t): i = int(np.argmin([abs(t-q) for q in x])); return unflat(pchip(x, Y, t), F[0][1], [h[2] for h in L[i][1]['hands']])
    return at
