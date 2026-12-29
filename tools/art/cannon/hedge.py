"""The twelfth map, the garden with the hedges: its paving, its stone railings, its leaves. land.py (hedge) builds the ground from here, garden_film.py the opening.
  blender -b --factory-startup -P hedge.py -- <out.png> [points per unit] [samples]      the sheet of the tufts the game's hedges are made of (SHEET below; sheets.py is not needed)
Lengths are the game's (HEDGE in site/shooter.html): x right, y up, z towards the player."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
SUN = (.54, -1, -.45)                                                 # the light comes over the player's left shoulder
SIDE, TURN, LEAN, WIDE, FENCE = 3.55, -9.35, .45, 9.95, 1.5           # the railings, where they turn outwards and how much, how far out they end, the fences between the lanes
# ---- the paving: twelve stones on a grid of six by six, over and over (read off the ad's floor): column, row, how many wide and deep, how much lighter
LAP = 1.435; TILE = [(0, 0, 1, 1, -.022), (1, 0, 1, 2, .006), (2, 0, 2, 2, .001), (1, 2, 2, 2, .003), (3, 2, 1, 1, .032), (4, 1, 1, 2, .004), (3, 3, 2, 2, .002), (4, 5, 2, 2, .021), (5, 1, 2, 3, .005), (5, 4, 1, 1, .004), (0, 4, 3, 2, .002), (3, 5, 1, 1, -.021)]; TX, TZ = -2.606, .589
def smooth(a, b, v): t = np.clip((v-a)/(b-a), 0, 1); return t*t*(3-2*t)
def paving(rect, k, seed=4, joint=.13, light=.055, wide=.011):
    """the floor as numbers (k points a unit, x to the right and z down the page): how light it is (1 = the stone itself), and how high"""
    x0, x1, z0, z1 = rect; w, h = int((x1-x0)*k), int((z1-z0)*k); X = x0+(np.arange(w)+.5)/k; Z = z0+(np.arange(h)+.5)/k; out = np.ones((h, w), np.float32); up = np.zeros((h, w), np.float32); r = rng(seed); u = LAP/6
    for j in range(math.floor((z0-TZ)/LAP)-1, math.ceil((z1-TZ)/LAP)+1):
        for i in range(math.floor((x0-TX)/LAP)-2, math.ceil((x1-TX)/LAP)+1):
            for c, q, a, b, tone in TILE:
                xa, za = TX+i*LAP+c*u, TZ+j*LAP+q*u; xb, zb = xa+a*u, za+b*u; j0, j1, i0, i1 = max(0, int((xa-x0-.03)*k)), min(w, int((xb-x0+.03)*k)+1), max(0, int((za-z0-.03)*k)), min(h, int((zb-z0+.03)*k)+1); v = r.normal(size=5)
                if j1 <= j0 or i1 <= i0: continue
                x = X[None, j0:j1]; z = Z[i0:i1, None]; wob = .004; L, R_, U_, D = x-xa+wob*np.sin(z*19+v[0]*3), xb-x+wob*np.sin(z*17+v[1]*3), z-za+wob*np.sin(x*21+v[2]*3), zb-z+wob*np.sin(x*16+v[3]*3); e = np.minimum(np.minimum(L, R_), np.minimum(U_, D)); s = np.minimum(R_, D)
                t = (1+tone+.012*v[4])*(1-joint*np.exp(-(np.maximum(e, 0)/wide)**2))*(1+light*np.exp(-((s-wide*2.2)/wide)**2)); inside = e > -.002; out[i0:i1, j0:j1] = np.where(inside, t, out[i0:i1, j0:j1]); up[i0:i1, j0:j1] = np.where(inside, 1-np.exp(-(np.maximum(e, 0)/(wide*1.4))**2)+.06*v[4], up[i0:i1, j0:j1])
    return out, up
# ---- leaves
LEAF = [(0, 0, 0), (.27, .30, .06), (.30, .52, .085), (.20, .78, .06), (0, 1, -.02), (-.20, .78, .06), (-.30, .52, .085), (-.27, .30, .06), (0, .30, 0), (0, .55, .01), (0, .80, .0)]
LEAFF = [(0, 1, 8), (0, 8, 7), (1, 2, 9, 8), (8, 9, 6, 7), (2, 3, 10, 9), (9, 10, 5, 6), (3, 4, 10), (10, 4, 5)]
def foliage(name='leaf', dark='#1f4a17', mid='#3f8a2c', light='#7cc257', gloss=.42, spec=.35, seed_attr=True):
    """green that differs from leaf to leaf (the leaf's own number lies in the second picture coordinate), a little light shining through it, a pale rib down the middle"""
    m = mat(name, mid, gloss, 0, spec); t = m.node_tree; uv = node(m, 'ShaderNodeUVMap'); uv.uv_map = 'own'; s = node(m, 'ShaderNodeSeparateXYZ'); link(m, uv.outputs[0], s.inputs[0]); r = node(m, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = lin(dark); e[1].position = 1; e[1].color = lin(light); q = e.new(.55); q.color = lin(mid); link(m, s.outputs[0], r.inputs[0]); c = r.outputs[0]
    a = node(m, 'ShaderNodeUVMap'); a.uv_map = 'leaf'; b = node(m, 'ShaderNodeSeparateXYZ'); link(m, a.outputs[0], b.inputs[0]); k = node(m, 'ShaderNodeMath', operation='ABSOLUTE'); link(m, b.outputs[0], k.inputs[0]); d = node(m, 'ShaderNodeMapRange'); d.inputs[1].default_value = .0; d.inputs[2].default_value = .035; d.inputs[3].default_value = .45; d.inputs[4].default_value = 0; link(m, k.outputs[0], d.inputs[0])
    x = node(m, 'ShaderNodeMix', data_type='RGBA'); z = [i for i in x.inputs if i.enabled]; link(m, d.outputs[0], z[0]); link(m, c, z[1]); z[2].default_value = lin(light); c = [o for o in x.outputs if o.enabled][0]; link(m, c, bsdf(m).inputs['Base Color'])
    tr = node(m, 'ShaderNodeBsdfTranslucent'); link(m, c, tr.inputs[0]); mix = node(m, 'ShaderNodeMixShader'); mix.inputs[0].default_value = .26; out = [n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'][0]; link(m, bsdf(m).outputs[0], mix.inputs[1]); link(m, tr.outputs[0], mix.inputs[2]); link(m, mix.outputs[0], out.inputs[0]); return m
def leaves(P, D, U_, L, tone, m, name='leaves', width=1., par=None):
    """many leaves as one mesh. P = where each is tied, D = where it points, U_ = where its upper side looks, L = how long, tone = its colour (0 dark .. 1 light). Game axes"""
    P, D, U_ = [np.asarray(q, float) for q in (P, D, U_)]; n = len(P); L = np.broadcast_to(np.asarray(L, float), n); D = D/np.linalg.norm(D, axis=1)[:, None]; S_ = np.cross(D, U_); S_ /= np.linalg.norm(S_, axis=1)[:, None]+1e-9; N = np.cross(S_, D); T_ = np.asarray(LEAF); k = len(T_)
    V_ = P[:, None]+L[:, None, None]*(S_[:, None]*T_[None, :, :1]*width+D[:, None]*T_[None, :, 1:2]+N[:, None]*T_[None, :, 2:3]); V_ = V_.reshape(-1, 3); me = bpy.data.meshes.new(name); F = np.concatenate([np.concatenate([np.asarray(f)+i*0 for f in LEAFF]) for i in (0,)])
    sizes = np.tile([len(f) for f in LEAFF], n); loops = (F[None]+np.arange(n)[:, None]*k).ravel(); me.vertices.add(len(V_)); me.vertices.foreach_set('co', np.stack([V_[:, 0], -V_[:, 2], V_[:, 1]], 1).ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index', loops); me.polygons.add(len(sizes)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(sizes)[:-1]]); me.polygons.foreach_set('loop_total', sizes)
    me.update(calc_edges=True); own = me.uv_layers.new(name='own'); own.data.foreach_set('uv', np.stack([np.repeat(np.clip(tone, 0, 1), len(F)), np.zeros(n*len(F))], 1).astype(np.float32).ravel()); lf = me.uv_layers.new(name='leaf'); lf.data.foreach_set('uv', T_[np.tile(F, n)][:, :2].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth', np.ones(len(sizes), bool)); me.materials.append(m)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = par; return o
def skin_of(n, r, box_, top=1., faces='tfblr'):
    """n places on the outside of a box (x0, x1, y0, y1, z0, z1) and the way out at each"""
    x0, x1, y0, y1, z0, z1 = box_; w, h, d = x1-x0, y1-y0, z1-z0; A = dict(t=w*d*top, f=w*h, b=w*h, l=d*h, r=d*h); K = [f for f in faces]; a = np.array([A[f] for f in K]); c = r.choice(len(K), n, p=a/a.sum()); u, v = r.random(n), r.random(n); P = np.zeros((n, 3)); N = np.zeros((n, 3))
    for i, f in enumerate(K):
        q = c == i
        if f == 't': P[q] = np.stack([x0+w*u[q], np.full(q.sum(), y1), z0+d*v[q]], 1); N[q] = (0, 1, 0)
        elif f in 'fb': P[q] = np.stack([x0+w*u[q], y0+h*v[q], np.full(q.sum(), z1 if f == 'f' else z0)], 1); N[q] = (0, 0, 1 if f == 'f' else -1)
        else: P[q] = np.stack([np.full(q.sum(), x0 if f == 'l' else x1), y0+h*u[q], z0+d*v[q]], 1); N[q] = (-1 if f == 'l' else 1, 0, 0)
    return P, N
def dress(P, N, r, up=.75, wild=.55, droop=0.):
    """for places on a hedge's skin: where a leaf points (outwards and up, some astray) and where its upper side looks"""
    n = len(P); D = N*.55+np.array([0, up, 0])*(1-abs(N[:, 1:2]))+r.normal(size=(n, 3))*wild; D[:, 1] -= droop; D += N*(.12-np.minimum(0, (D*N).sum(1)))[:, None]; U_ = N*.8+np.array([0, .8, .15])+r.normal(size=(n, 3))*.45; return D, U_
# ---- a stone railing: posts with square caps, between them little round columns under a broad flat rail
def stone(name, c, k=.16, rough=.88):
    from land import noise, ramp, mixc, bumpy
    m = mat(name, c, rough, 0, .2); q = ramp(m, noise(m, 3.1, 5, .62), [(.28, '#%02x%02x%02x' % ((int(255*(1-k)),)*3)), (.72, '#ffffff')]); w = ramp(m, noise(m, .55, 3, .6), [(.35, '#ffffff'), (.75, '#e6e8df')]); link(m, mixc(m, mixc(m, c, q, 1., 'MULTIPLY'), w, 1., 'MULTIPLY'), bsdf(m).inputs['Base Color']); bumpy(m, (noise(m, 9, 4, .6), .008), (noise(m, 44, 2, .5), .0025)); return m
COLUMN = [(0, 0), (.052, 0), (.052, .035), (.032, .06), (.030, .10), (.050, .17), (.056, .22), (.046, .28), (.028, .335), (.034, .36), (.050, .375), (.050, .41), (0, .41)]
def railing(line, h, w, ms, r, pitch=1.83, first=.0, ends=(True, True), gap=.165, cap=.27, post=.19):
    """along a line of (x, z). first = how far along it the first post stands; h = the top of the rail"""
    P = np.asarray(line, float); d = np.hypot(*np.diff(P, axis=0).T); s = np.r_[0, np.cumsum(d)]; at = lambda t: np.array([np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]); L = s[-1]; posts = sorted(set([round(first+i*pitch, 4) for i in range(-1, int(L/pitch)+2) if 0 <= first+i*pitch <= L]+([0.] if ends[0] else [])+([L] if ends[1] else []))); col = None
    def yaw(t): a, b = at(max(0, t-.02)), at(min(L, t+.02)); return math.degrees(math.atan2(b[0]-a[0], b[1]-a[1]))
    for t in posts:
        x, z = at(t); M = T(x, 0, z)@R('y', yaw(t)+r.normal()*.5); m = ms[int(r.integers(len(ms)))]; box(post, h+.04, post, m, None, M@T(0, (h+.04)/2, 0), .014, 2); box(cap, .062, cap, m, None, M@T(0, h+.065, 0), .016, 2); box(cap*.72, .03, cap*.72, m, None, M@T(0, h+.10, 0), .012, 2); box(post*1.25, .08, post*1.25, m, None, M@T(0, .04, 0), .012, 2)
    cuts = sorted(set([0., L]+posts+[float(v) for v in s]))
    for a, b in zip(cuts, cuts[1:]):
        if b-a < .05: continue
        p, q = at(a), at(b); l = math.hypot(*(q-p)); M = T(*((p[0]+q[0])/2, 0, (p[1]+q[1])/2))@R('y', math.degrees(math.atan2(q[0]-p[0], q[1]-p[1]))); m = ms[int(r.integers(len(ms)))]; box(w, .072, l, m, None, M@T(0, h-.036, 0), .020, 3); box(w*.82, .03, l, m, None, M@T(0, h-.085, 0), .006, 1); box(w, .07, l, m, None, M@T(0, .035, 0), .010, 2); n = max(1, round((l-post)/gap)); k = (h-.17)/.41
        for i in range(n):
            t = (i+.5)/n; c = p+(q-p)*t
            if col is None: col = lathe(COLUMN, ms[0], None, None, 14, 50)
            o = bpy.data.objects.new('column', col.data); bpy.context.scene.collection.objects.link(o); place(o, T(c[0], .07, c[1])@S(1, k, 1))
    if col is not None: col.hide_render = True
def lily(x, z, s, m, r, y):
    """a round leaf on the water with a notch"""
    n = 22; a0 = r.random()*6.28; P = [(0, .012, 0)]+[(s*(1+.05*math.sin(3*a+a0))*math.cos(a+a0), .014+.03*s*r.random(), s*(1+.05*math.sin(3*a+a0))*math.sin(a+a0)) for a in np.linspace(.18, 6.10, n)]; mesh([(p[0]+x, p[1]+y, p[2]+z) for p in P], [(0, i+1, i+2) for i in range(n-1)], m, None, None, 60, 'lily')
# ---- the tufts of the game's hedges: one bite each, seen from two heights. Each stands among its neighbours (they shade it, the camera does not see them), and is open on the sides where nothing grows any more
CELL, TALL = .245, .68; TILTS = (26, 36); KINDS = [('t', 8), ('f', 8), ('l', 4), ('r', 4), ('fl', 4), ('fr', 4), ('flr', 2)]           # t: none but the top is open, f: the front too, l: its left side, r: its right side
COLS, WIDTH, HIGH, FOOT = 17, .56, .98, .10                           # one picture: so wide and high (units), its foot so far above the lower edge
SKYWARD = (-.35, 1, .30)                                               # the leaves on top turn towards the light
def plan(): return [(k, i) for k, n in KINDS for i in range(n)]
def tuft(kind, seed, x, z, M):
    """what belongs to one tuft; the rest of what it builds is hidden from the camera"""
    c = CELL; mine = []
    for i in range(-2, 3):
        for j in range(-2, 3):
            if 'l' in kind and i < 0 or 'r' in kind and i > 0 or 'f' in kind and j > 0: continue
            own = i == 0 == j; X, Z = x+i*c, z+j*c; q = rng(seed*977+(i+2)*5+j+2); faces = 't'+('f' if 'f' in kind and j == 0 else '')+('l' if 'l' in kind and i == 0 else '')+('r' if 'r' in kind and i == 0 else ''); B = (X-c/2-.004, X+c/2+.004, .02, TALL-.055, Z-c/2-.004, Z+c/2+.004); new = []
            P, N = [np.concatenate(v) for v in zip(*[skin_of(190 if f == 't' else 210, q, B, 1, f) for f in faces])]; P = P-N*(q.random(len(P))**2*.045)[:, None]; D, U_ = dress(P, N, q, .5, .55); t = N[:, 1] > .5; D[t] = D[t]*(1, .55, 1)+(0, .12, 0); U_[t] = np.array(SKYWARD)+q.normal(size=(t.sum(), 3))*.30
            tone = np.where(t, q.normal(.66, .12, len(P)), q.normal(.40, .20, len(P))+.22*(P[:, 1]/TALL)**3); new.append(leaves(P+q.normal(size=P.shape)*.008, D, U_, q.uniform(.044, .074, len(P)), np.clip(tone, 0, 1), M['leaf'], 'tuft', 1.15))
            new.append(box(c+.002, TALL-.10, c+.002, M['core'], None, T(X, (TALL-.10)/2, Z))); new.append(box(c+.004, .03, c+.004, M['lid'], None, T(X, TALL-.085, Z)))
            if own:                                                   # cut stems stand out where the hedge has been hacked at
                for f in faces[1:]:
                    for _ in range(2+int(q.integers(3))): p, o = skin_of(1, q, B, 1, f); d = o[0]*.8+np.array([0, .5, .2])+q.normal(size=3)*.5; d /= np.linalg.norm(d); a = p[0]; e = a+d*q.uniform(.07, .17); new.append(tube([a-d*.02, (a+e)/2+q.normal(size=3)*.008, e], [.0055, .0045, .0025], M['twig'], None, None, 5))
                mine += new
            else:
                for o in new: o.visible_camera = False
    return mine
def light(): world('#cdd8f2', .78, .4); sun(SUN, 2.78, 5, '#fff3df')
def sheet(out, px, samples):
    s = reset(samples); light(); L = plan(); M = dict(leaf=foliage('leaf', '#356f28', '#64a84c', '#a5da84', .6, .15), core=mat('core', '#234a1b', .95, 0, .05), lid=mat('lid', '#63a64c', .95, 0, .05), twig=mat('twig', '#8fa04c', .8, 0, .2)); W, H = round(WIDTH*px), round(HIGH*px); rows = math.ceil(len(L)/COLS); A = np.zeros((rows*len(TILTS)*H, COLS*W, 4), np.float32); G = 5.
    g = mesh([(-9, 0, -9), (G*len(L)+9, 0, -9), (G*len(L)+9, 0, 9), (-9, 0, 9)], [(0, 3, 2, 1)], mat('floor', '#c4c2ce', .95)); g.visible_camera = False; mine = [tuft(k, i+17*n, n*G, 0, M) for n, (k, i) in enumerate(L)]; tmp = out+'.part.png'
    for a, tilt in enumerate(TILTS):
        for n in range(len(L)):
            t = math.radians(tilt); up = HIGH/2-FOOT; c = ortho(tilt, WIDTH, HIGH, px, (n*G, up/math.cos(t), CELL/2)); render(tmp, transparent=True); q = bpy.data.images.load(tmp); v = np.empty(W*H*4, np.float32); q.pixels.foreach_get(v); bpy.data.images.remove(q); r = a*rows+n//COLS; A[r*H:(r+1)*H, n % COLS*W:(n % COLS+1)*W] = v.reshape(H, W, 4)[::-1]; bpy.data.objects.remove(c)
    os.remove(tmp); im = bpy.data.images.new('sheet', A.shape[1], A.shape[0], alpha=True); im.pixels.foreach_set(A[::-1].ravel()); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); print('sheet', A.shape)
if __name__ == '__main__': out, *a = args(); sheet(out, float(a[0]) if a else 170, int(a[1]) if len(a) > 1 else 64)
