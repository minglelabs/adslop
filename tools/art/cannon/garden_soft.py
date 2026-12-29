"""The soft parts of the gardener in the twelfth map's opening, as distance functions: his face with its five looks, his gloves, his boots, and the grim face of the soldiers behind the hedge.
  python garden_soft.py out.npz [coarser]        then garden_film.py builds the men from it
Lengths: he is 100 tall. Face: origin in the middle of the skull, x to his left, y up, z forward. Glove: from the wrist along +x, palm down (-y), thumb to +z. Boot: origin on the floor under the ankle, toes along +z."""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from sdf import *
def sym(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def spl(pts, n=6):
    p = np.array(pts, float); o = []
    for i in range(len(p)-1):
        a, b, c, d = p[max(i-1, 0)], p[i], p[i+1], p[min(i+2, len(p)-1)]
        for q in range(n): t = q/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])
def rad(r, n): return np.interp(np.linspace(0, len(r)-1, n), range(len(r)), r)
# ---- the face. A look = how far the jaw hangs, and the line of the mouth (or the kind of opening)
LOOKS = dict(puck=dict(o=1, shut=1), gasp=dict(o=1), yell=dict(open=1, jaw=1.5), smug=dict(e=.74, line=[(-2.6, -4.65, 10.0), (-.9, -4.95, 10.55), (.8, -4.85, 10.5), (2.3, -4.35, 10.1), (3.3, -3.6, 9.4)]), grin=dict(e=.74, line=[(-3.1, -4.05, 9.5), (-1.7, -4.95, 10.2), (0, -5.25, 10.55), (1.7, -4.95, 10.2), (3.1, -4.05, 9.5)]),
    grit=dict(e=.74, line=[(-2.5, -5.3, 10.0), (-1.2, -4.85, 10.4), (0, -4.75, 10.5), (1.2, -4.85, 10.4), (2.5, -5.3, 10.0)]))
OPEN = [(-3.1, -7.3, 9.2), (-2.35, -4.6, 10.2), (0, -3.7, 10.7), (2.35, -4.6, 10.2), (3.1, -7.3, 9.2), (0, -7.7, 9.9)]
LID = [(1.7, .55, 10.6), (2.8, .0, 11.2), (4.2, -.3, 11.0), (5.7, -.1, 10.2), (6.9, .45, 8.9)]                     # where the lashes of a shut eye lie
def flat(p, L, r=0.): q = p.copy(); q[..., 2] = 0; L = np.array(L)*np.array((1, 1, 0)); return path(q, L, [r]*len(L))
def face(p, o=0, open=0, jaw=0., line=None, shut=0, e=1.):
    q = sym(p); d = ell(q, (0, .4, 0), (10.4, 11.3, 10.2)); d = smin(d, ell(q, (0, -6.0-jaw*.5, 2.7), (7.9, 5.9+jaw*.4, 7.3)), 4.2); d = smin(d, ell(q, (5.1, -3.1, 6.4), (3.7, 3.3, 3.2)), 2.8); d = smin(d, ell(p, (0, -9.8-jaw, 7.0), (3.0, 2.1, 2.4)), 2.0)
    d = smin(d, cap(p, (0, 3.0, 9.0), (0, -.2, 10.5), .9, 1.3), 3.4); d = smax(d, -ell(q, (4.15, 1.7, 9.7), (3.3*e, 3.0*e, 1.9)), 1.3*e); d = smin(d, ell(q, (4.1, 5.5, 7.8), (3.9, 1.1, 1.7)), 1.7); d = smin(d, ell(p, (0, -1.0, 11.2), (1.9, 1.6, 2.0)), 1.1); d = smin(d, ell(q, (1.45, -1.5, 10.5), (1.0, .85, 1.05)), .6); d = smax(d, -ell(q, (.75, -2.45, 11.7), (.45, .35, .7)), .25)
    if shut: d = smin(d, ell(q, (4.2, 1.5, 7.8), (3.1, 2.7, 2.65)), 2.0); d = d+.34*np.exp(-(flat(q, spl(LID, 5))/.26)**2)*(p[..., 2] > 5)
    if o: r = np.hypot(p[..., 0]/1.12, p[..., 1]+4.7); d = smin(d, ell(p, (0, -4.7, 9.6), (2.6, 2.4, 1.9)), 1.4); d = smin(d, np.hypot(r-.98, p[..., 2]-11.15)-.68, .8); d = smax(d, -ell(p, (0, -4.7, 11.4), (.62, .58, 1.5)), .3)
    if open:
        L = spl(OPEN+OPEN[:1], 5); d = smin(d, path(p, L, [.45]*len(L)), .8); d = smax(d, -smax(ell(p, (0, -6.5, 9.6), (3.1, 3.0, 4.2)), -(p[..., 1]+7.7), .5), .35)
    if line:
        L = spl(line, 5); n = len(L); d = smin(d, path(p, L+np.array([0, .62, -.30]), rad([.2, .45, .40, .45, .2], n)), 1.0); d = smin(d, path(p, L[2:-2]+np.array([0, -.72, -.30]), rad([.2, .60, .66, .60, .2], n-4)), 1.1); d = d+.40*np.exp(-(flat(p, L)/.24)**2)*(p[..., 2] > 5)
    return d
def face_col(v, o=0, open=0, jaw=0., line=None, shut=0, e=1.):
    q = sym(v); c = np.broadcast_to(rgb('#f7cbb4'), v.shape); red = lambda c, a, r, k, h='#e8745c': mix(c, rgb(h), ss(r, r*.15, np.linalg.norm(q-V(*a), axis=-1))*k); c = red(c, (5.7, -1.9, 8.6), 5.0, .74); c = red(c, (0, -1.1, 12.4), 3.2, .78); c = red(c, (4.3, 4.3, 9.4), 3.4, .40, '#dd8f7e'); c = red(c, (0, -9.8, 9.2), 2.6, .25)
    if shut: L = spl(LID, 5); c = red(c, (4.2, 1.6, 10.4), 3.4, .35, '#d98470'); c = mix(c, rgb('#5a2f24'), ss(.42, .16, flat(q, L))*(v[..., 2] > 5))
    lip = lambda e, w: mix(c, rgb('#cf6a5f'), ss(w, w*.35, e)*(.32 if line else .75))
    if o: r = np.hypot(v[..., 0]/1.12, v[..., 1]+4.7); c = mix(c, rgb('#d27a69'), ss(1.3, .5, np.hypot(r-.98, v[..., 2]-11.2))*.6); c = mix(c, rgb('#5a1a18'), ss(.7, .45, r)*ss(10.6, 11.2, v[..., 2]*0+11))
    if open: L = spl(OPEN+OPEN[:1], 5); c = mix(c, rgb('#d27a69'), ss(.9, .3, path(v, L, [.2]*len(L)))*.6); c = mix(c, rgb('#4a1012'), ss(.18, -.1, smax(ell(v, (0, -6.5, 9.6), (2.95, 2.85, 4.0)), -(v[..., 1]+7.8), .5)))
    if line: L = spl(line, 5); n = len(L); c = lip(path(v, L[1:-1]+np.array([0, -.55, 0]), rad([.1, .35, .4, .35, .1], n-2)), 1.0); c = mix(c, rgb('#7c3a30'), ss(.32, .10, flat(v, L))*(v[..., 2] > 5))
    return c
# ---- the grim one: heavy brows, a flat nose, a mouth pulled down
def grim(p):
    q = sym(p); d = ell(q, (0, .2, 0), (10.2, 11.0, 10.0)); d = smin(d, rbox(p, (0, -7.2, 3.4), (7.4, 4.6, 6.2), 3.4), 3.2); d = smin(d, ell(q, (5.2, -2.4, 6.6), (3.4, 2.6, 2.8)), 2.4); d = smin(d, cap(q, (.9, 4.6, 10.0), (6.8, 6.2, 7.4), 1.7, 1.3), 1.5); d = smin(d, cap(p, (0, 3.0, 9.8), (0, -.8, 11.6), 1.3, 2.0), 1.4); d = smin(d, ell(q, (1.7, -1.6, 10.9), (1.4, 1.1, 1.3)), .8)
    d = smax(d, -ell(q, (3.9, 2.3, 10.4), (2.7, 1.6, 1.8)), 1.0); L = spl([(-4.0, -7.3, 8.9), (-2.0, -6.0, 9.9), (0, -5.7, 10.3), (2.0, -6.0, 9.9), (4.0, -7.3, 8.9)], 5); d = smin(d, path(p, L+np.array([0, -1.0, -.2]), rad([.4, .9, 1.0, .9, .4], len(L))), 1.0); return smax(d, -path(p, L+np.array([0, 0, .5]), [.45]*len(L)), .3)
def grim_col(v):
    q = sym(v); c = np.broadcast_to(rgb('#d99a78'), v.shape); c = mix(c, rgb('#b8644f'), ss(5, 1, np.linalg.norm(q-V(5.4, -2.0, 8.6), axis=-1))*.5); c = mix(c, rgb('#b8644f'), ss(3.2, 1, np.linalg.norm(v-V(0, -1.4, 12.2), axis=-1))*.55); c = mix(c, rgb('#4a2418'), ss(1.1, .4, cap(q, (.9, 5.2, 11.2), (6.6, 6.9, 8.4), .5, .4)))
    c = mix(c, rgb('#a8604a'), ss(1.2, .5, ell(q, (3.8, 2.6, 9.9), (2.3, 1.2, 2.0)))*.6); L = spl([(-4.0, -7.3, 8.9), (-2.0, -6.0, 9.9), (0, -5.7, 10.3), (2.0, -6.0, 9.9), (4.0, -7.3, 8.9)], 5); return mix(c, rgb('#5a2018'), ss(.5, .2, path(v, L+np.array([0, 0, .1]), [.15]*len(L))))
# ---- gloves: fingers as joints from the knuckle on
def glove(kind):
    if kind == 'push': F = [[(6.0, .6, 2.9), (8.9, 1.5, 3.9), (11.3, 2.9, 4.6)], [(6.4, .8, .9), (9.7, 1.8, 1.2), (12.3, 3.4, 1.4)], [(6.3, .7, -1.1), (9.4, 1.7, -1.5), (11.9, 3.2, -1.8)], [(5.8, .4, -2.9), (8.2, 1.2, -4.0), (10.2, 2.3, -4.8)]]; T = [(2.0, -.2, 2.7), (4.0, .1, 5.6), (6.2, .7, 7.7)]
    elif kind == 'hold': F = [[(6.1, .1, 2.8), (9.0, -.7, 3.5), (11.2, -2.4, 3.9)], [(6.5, .3, .9), (9.8, -.5, 1.1), (12.3, -2.4, 1.2)], [(6.4, .2, -1.0), (9.5, -.6, -1.2), (11.9, -2.5, -1.3)], [(5.9, 0, -2.7), (8.3, -.7, -3.3), (10.3, -2.2, -3.7)]]; T = [(2.0, -.5, 2.7), (3.9, -1.6, 5.4), (5.8, -3.0, 7.2)]
    elif kind == 'grip': F = [[(6.0, .5, z), (8.9, -1.7, z), (8.5, -5.4, z*.98), (5.2, -7.0, z*.95)] for z in (2.9, .95, -1.0, -2.9)]; T = [(1.8, -.9, 2.8), (2.2, -4.2, 4.2), (4.8, -7.7, 3.3)]
    else: F = [[(5.7, .3, z), (7.6, -1.1, z*1.02), (7.0, -3.5, z), (4.9, -3.9, z*.95)] for z in (2.65, .9, -.95, -2.6)]; T = [(2.1, -.9, 2.4), (4.5, -2.9, 3.6), (6.5, -4.4, 2.4)]
    R = [1.72, 1.8, 1.72, 1.5]
    def f(p):
        d = rbox(p, (3.1, 0, 0), (3.8, 2.0, 3.95), 1.85); d = smin(d, cap(p, (-3, 0, 0), (1.4, 0, 0), 2.9, 2.9), 2.4)
        for j, r in zip(F, R): L = spl(j, 4); d = smin(d, path(p, L, rad([r, r*.98, r*.86] if len(j) == 3 else [r, r, r*.96, r*.86], len(L))), .55)
        L = spl(T, 4); return smin(d, path(p, L, rad([2.2, 1.95, 1.5], len(L))), 1.5)
    return f
def glove_col(v): c = np.broadcast_to(rgb('#6f4c38'), v.shape); return mix(c, rgb('#8d6750'), ss(-.6, 1.0, wobble(v, .55, 3))*.35)
def boot(p):
    d = ell(p, (0, 4.4, 4.4), (7.2, 5.3, 8.6)); d = smin(d, cap(p, (0, 4.6, -1.8), (0, 15, -1.4), 5.7, 6.2), 3.2); d = smax(d, -(p[..., 1]-1.9), .8); d = smax(d, p[..., 1]-16, .8); s = rbox(p, (0, 1.25, 2.9), (7.6, 1.25, 10.4), 1.0); round_ = np.maximum(ell(p*V(1, 0, 1), (0, 0, 3.0), (7.8, 1, 10.7)), 0)
    return np.minimum(d, smax(s, ell(p*V(1, .01, 1), (0, 0, 2.7), (7.75, 9, 10.3)), .5))
def boot_col(v): c = np.broadcast_to(rgb('#76533d'), v.shape); c = mix(c, rgb('#a17e62'), ss(3.5, 8.5, v[..., 1])*ss(1, 8, v[..., 2])*.45); return mix(c, rgb('#85868c'), ss(2.62, 2.42, v[..., 1]))
if __name__ == '__main__':
    o = {}; k = float(sys.argv[2]) if len(sys.argv) > 2 else 1.
    def add(n, f, lo, hi, st, col): v, t = mesh(f, lo, hi, st*k); o[n+'_v'] = v; o[n+'_f'] = t; o[n+'_c'] = np.clip(col(v), 0, 1).astype(np.float32); print(n, len(v), len(t))
    for n, a in LOOKS.items(): add('face_'+n, lambda p: face(p, **a), (-13, -16, -4), (13, 13, 15), .27, lambda v: face_col(v, **a))
    add('grim', grim, (-13, -15, -3), (13, 13, 16), .5, grim_col)
    for n in ('push', 'hold', 'grip', 'fist'): add('glove_'+n, glove(n), (-7, -11, -8), (15, 6, 11), .30, glove_col)
    add('boot', boot, (-9, -1, -9), (9, 18, 15), .36, boot_col); np.savez_compressed(sys.argv[1], **o)
