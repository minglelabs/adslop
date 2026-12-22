"""How the king stands. See King.pose() in king.py for what each number means. Phases run 0..1."""
import numpy as np, math
from king import euler, S
sn = lambda u: math.sin(u*2*math.pi); cs = lambda u: math.cos(u*2*math.pi)
def step(u, z0, z1, lift=5.):
    """a foot that pushes back along the floor and then steps forward: place along z, height, pitch"""
    u %= 1.
    if u < .68: k = u/.68; return z1+(z0-z1)*k, 0, -10*max(0, k-.75)*4*0+14*max(0, k-.7)/.3
    k = (u-.68)/.32; e = k*k*(3-2*k); return z0+(z1-z0)*e, lift*math.sin(math.pi*k), 14*(1-k)
def push(u, lean=29, board=60., bow=4., yaw=-108, wide=-4.):
    """walking on the spot against the board in front of him: hips well behind his hands, legs under them, one palm high and one low"""
    b = .5*sn(u*2); zl, yl, pl = step(u, -31-wide, 5); zr, yr, pr = step(u+.5, -47-wide, -9); hip = (1.2*sn(u), 42.5+1.1*cs(u*2)-wide*.10, -15.5+1.2*b-wide*.2); l = lean+1.8*cs(u*2)
    y = 87-1.1*wide*.2+bow*.30; return dict(yaw=yaw, pelvis=(hip, (l, 3*sn(u), 2.5*sn(u))), chest=(1+bow*.35+1.2*b, -5*sn(u), -2.5*sn(u)), chest_off=(0, 0, 0), head=(-lean*.62+bow+2.5*b, 6*sn(u)*.5, 0), look=(0, -6), hands=[((9.5, y-3+1.0*b, board-4.2), palm(1, 6), 'push'), ((-9.5, y-15-1.0*b, board-4.2), palm(-1, -4), 'push')],
        elbows=[(.25, -1, .1), (-.25, -1, .1)], feet=[((9, 9.4+yl, zl), (pl, 6, 0)), ((-9, 9.4+yr, zr), (pr, -8, 0))], knees=[(.10, .15, 1), (-.10, .15, 1)], swing=(1.5*sn(u), 7, 6+1.6*cs(u*2)), brows=.4, arm=1.2, neck=(0, -5.0, 4.6), sag=.85)
def palm(s, turn=0):
    """a hand flat against a board ahead of him, fingers up. s: 1 left, -1 right"""
    t = math.radians(turn); x = np.array((math.sin(t), math.cos(t), 0)); y = np.array((0, 0, -1.)); return np.stack([x, y, np.cross(x, y)*1.], 1)
def back(u, yaw=74):
    """his back against the board, feet slipping ahead of him"""
    b = sn(u*2)*.5; zl, yl, pl = step(u, 27, 47, 4); zr, yr, pr = step(u+.5, 18, 39, 4)
    return dict(yaw=yaw, pelvis=((1.0*sn(u), 41+1.0*b, 25), (-19+1.2*b, 3*sn(u), 0)), chest=(8-1.5*b, -3*sn(u), 0), head=(12+3*b, 8*sn(u*1), 0), look=(0, 0), hands=[((24, 63+b, 2), side(1), 'push'), ((-24, 60-b, 2), side(-1), 'push')], elbows=[(.9, .1, -.5), (-.9, .1, -.5)],
        feet=[((8.5, 9.4+yl, zl+6), (pl*-.6, 7, 0)), ((-8.5, 9.4+yr, zr+6), (pr*-.6, -7, 0))], swing=(0, 0, 5+1.5*b), brows=1.2, arm=1., neck=(0, 0, 0))
def mixed(p, q, k):
    """half way between two poses"""
    if isinstance(p, np.ndarray) and p.ndim == 2:
        m = p*(1-k)+np.asarray(q)*k; x = m[:, 0]/np.linalg.norm(m[:, 0]); y = m[:, 1]-x*(m[:, 1]@x); y = y/np.linalg.norm(y); return np.stack([x, y, np.cross(x, y)*(1 if np.linalg.det(p) > 0 else -1)], 1)
    if isinstance(p, (tuple, list)): return type(p)(mixed(a, b, k) for a, b in zip(p, q))
    return p if isinstance(p, str) else p*(1-k)+q*k
def turn(u):
    """from pushing to standing with his back against the board: a quick scramble around, facing us half way"""
    a, b = push(.1), back(.1); k = u*u*(3-2*u); m = {n: mixed(a[n], b[n], k) if n in a and n in b else (a.get(n) or b.get(n)) for n in {*a, *b}}; h = math.sin(math.pi*u); hop = 7*h
    m['yaw'] = -110+184*k; px, py, pz = m['pelvis'][0]; m['pelvis'] = ((px, py+hop*.6, pz+6*h), m['pelvis'][1]); m['brows'] = .4+1.4*h; m['hands'] = [((s*(24+8*h), 62+26*h, 16+10*(1-h)), palm(s, s*(6+20*h)), 'open' if .15 < u < .85 else 'push') for s in (1, -1)]
    f = m['feet']; m['feet'] = [((f[0][0][0], f[0][0][1]+hop, f[0][0][2]), f[0][1]), ((f[1][0][0], f[1][0][1]+hop*.7, f[1][0][2]), f[1][1])]; m['elbows'] = [(.9, -.4, -.4), (-.9, -.4, -.4)]; m['swing'] = (6*math.sin(2*math.pi*u), 0, 3); return m
def side(s): x = np.array((0, -.97, -.24)); y = np.array((0, -.24, .97)); return np.stack([x, y, np.cross(x, y)], 1)
def cheer(u):
    """both arms up, hopping; the game moves him up and down"""
    h = abs(sn(u)); k = 1-h; a = 8*sn(u*2); return dict(yaw=-12+6*sn(u), pelvis=((0, 47-6*k**2, 0), (0, 0, 3*sn(u))), chest=(-6, 0, -4*sn(u)), head=(-8, 0, 5*sn(u)), look=(0, 5), hands=[((33+a*.5, 128+6*h, 6), wave(1, 18+a), 'open'), ((-33+a*.5, 128+6*h, 6), wave(-1, 18-a), 'open')], elbows=[(1, .1, -.2), (-1, .1, -.2)],
        feet=[((10+2*h, 9.4+7*h, 2-6*h), (26*h, 14, 0)), ((-10-2*h, 9.4+9*h, 2-10*h), (34*h, -14, 0))], swing=(0, 5*h, 0), brows=1.4)
def wave(s, a): t = math.radians(a); x = np.array((s*math.sin(t), math.cos(t), 0)); y = np.array((0, 0, -1.)); return np.stack([x, y, np.cross(x, y)], 1)
POSES = dict(
    stand=dict(yaw=0, hands=[((34, 66, 12), (0, 0, 0), 'open'), ((-34, 66, 12), (0, 0, 0), 'open')], brows=.6),
    push=push(.1), push2=push(.6), strain=push(.2, 39, 72, 16, -114, 14), back=back(.1), cheer=cheer(.25), cheer0=cheer(.0))
