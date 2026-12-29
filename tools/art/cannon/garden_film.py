"""The opening of the twelfth map as pictures: the hedge he cuts, the red men behind it, the garden, the cannon. What happens when is in garden_play.py, the gardener himself in gardener.py.
  blender -b --factory-startup -P garden_film.py -- <man.npz> <folder> <tall|wide> <points per point of the ad's frame> <samples> <first:last frame (first-last: one picture each, to look at), or seconds like 1.7s ...>
start.json (where the hedges and the red men stand when the game begins) and board<n>.png (the six gates' pictures) lie beside man.npz; both are read from the running page. Then: python garden_cut.py"""
import sys, os, json, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gardener import *
import kit, land, hedge as G, garden, garden_play as play
from garden_play import FRONT, HOLE, SIZE, K0, MUZZLE, WIN
UP = 2.05; TOP = .665; MOUTH, HX, HZ, HC, HR = -9.06, .24, .25, 82, 79; GONE = (2.96, 3.26); BITE = (.50, .68, 1.985)          # the big hedges are so much higher while he works at them, and sink while the camera flies up
# rounder leaves than the game's: here one sees them from close by
_x, _y, _z = [.17, .30, .33, .26, .12], [.09, .28, .50, .72, .90], [.03, .07, .09, .07, .02]
G.LEAF = [(0, 0, 0)]+list(zip(_x, _y, _z))+[(0, 1, -.03)]+[(-a, b, c) for a, b, c in zip(_x, _y, _z)][::-1]+[(0, b, c) for b, c in zip(_y, (0, 0, .01, 0, -.01))]
G.LEAFF = [(0, 1, 12), (0, 12, 11)]+[q for i in range(4) for q in ((1+i, 2+i, 13+i, 12+i), (12+i, 13+i, 10-i, 11-i))]+[(5, 6, 16), (16, 6, 7)]
def cells(start):
    """which bites of the two big hedges are there: x of the middle, z of the front edge, open to the front, left, right"""
    h = np.array(start['hg'], bool).reshape(HR, HC); x = (np.arange(HC)+.5-HC/2)*HX; z = MOUTH-np.arange(HR)*HZ; half = 3.5+np.maximum(0, -9.6-(z-HZ/2))*.45; h &= np.abs(x)[None] <= half[:, None]+.1; f = h.copy(); f[1:] &= ~h[:-1]; l = h.copy(); l[:, 1:] &= ~h[:, :-1]; r = h.copy(); r[:, :-1] &= ~h[:, 1:]; j, i = np.nonzero(h); return x[i], z[j], f[j, i], l[j, i], r[j, i], j
def slabs(B, m, name):
    """many boxes (x0, x1, y0, y1, z0, z1) as one mesh"""
    B = np.asarray(B, float); q = np.array([(a, b, c) for a in (0, 1) for b in (2, 3) for c in (4, 5)]); v = np.stack([B[:, q[:, k]] for k in range(3)], 2).reshape(-1, 3); f = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); F_ = (f[None]+np.arange(len(B))[:, None, None]*8).reshape(-1, 4); me = bpy.data.meshes.new(name); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], F_.tolist()); me.update(); me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
def ring(x, y): a = np.arctan2(y-HOLE[1], (x-HOLE[0])*1.02); return np.hypot((x-HOLE[0])*1.02, y-HOLE[1])/(HOLE[2]*(1+.07*np.sin(a*3+1)+.05*np.sin(a*7)))   # < 1 inside the hole
class Set:
    def __init__(s, src, M):
        r = s.r = rng(11); start = json.load(open(os.path.join(src, 'start.json'))); s.M = M; s.hole, s.whole, s.garden, s.early = [], [], [], []; s.big = bone('big')
        dark = G.foliage('hedge', '#3a672c', '#67a448', '#c9e698', .36, .45); lite = G.foliage('top', '#3c7a30', '#63a64c', '#9ad47c', .6, .15); deep = G.foliage('deep', '#16300f', '#2f5f22', '#6da050', .45, .3); core = mat('core', '#0f230a', .95, 0, .05); lid = mat('lid', '#5c9c48', .95, 0, .05); twig = mat('twig', '#7a5a3c', .7, 0, .2); s.leaf, s.core, s.twig = dark, core, twig
        # ---- the two big hedges: dark boxes, bright leaves on top, dark glossy ones where a side is open
        x, z, f, l, r_, j = cells(start); near = (np.abs(x-HOLE[0]) < .50) & (j < 4); hx, hy, hr = HOLE; ly = hy-UP
        s.fix(slabs(np.stack([x-HX/2, x+HX/2, np.full(len(x), -UP), np.full(len(x), TOP-.045), z-HZ, z-.02*f], 1)[~near], core, 'cores')); b = np.stack([x-HX/2, x+HX/2, 0*x, 0*x, z-HZ, z-.02*f], 1)[near]
        lo, hi = b.copy(), b.copy(); lo[:, 2], lo[:, 3], hi[:, 2], hi[:, 3] = -UP, ly-.42, ly+.42, TOP-.045; s.fix(slabs(np.concatenate([lo, hi]), core, 'round the hole')); s.fix(slabs([(hx-.8, hx+.8, ly-.6, ly+.6, FRONT-1.05, FRONT-1.0)], core, 'behind')); s.whole.append(s.fix(slabs([(hx-.52, hx+.52, ly-.44, ly+.44, FRONT-.30, FRONT-.03)], core, 'plug')))
        # once it is cut the hedge goes in like a funnel all round the hole
        a = np.linspace(0, 2*math.pi, 72, endpoint=False); wob = 1+.07*np.sin(a*3+1)+.05*np.sin(a*7); q = [np.stack([hx+np.cos(a)*hr*wob*k/1.02, ly+np.sin(a)*hr*wob*k, np.full(72, FRONT-d)], 1) for k, d in ((.93, .62), (.96, .30), (1.04, .25), (1.25, .18), (1.5, .10), (1.8, .045))]; f = np.minimum(.53/np.maximum(np.abs(np.cos(a)), 1e-6), .45/np.maximum(np.abs(np.sin(a)), 1e-6)); q.append(np.stack([hx+np.cos(a)*f, ly+np.sin(a)*f, np.full(72, FRONT-.03)], 1)); q = np.concatenate(q); o = mesh([tuple(p) for p in q], [(r*72+i, r*72+(i+1) % 72, (r+1)*72+(i+1) % 72, (r+1)*72+i) for r in range(6) for i in range(72)], core, s.big, None, None, 'funnel'); s.hole.append(o)
        s.fix(slabs(np.stack([x-HX/2, x+HX/2, np.full(len(x), TOP-.05), np.full(len(x), TOP-.02), z-HZ, z], 1), lid, 'lids'))
        n = np.where(j < 26, 78, 46); k = np.repeat(np.arange(len(x)), n); m = len(k); P_ = np.stack([x[k]+(r.random(m)-.5)*HX, np.full(m, TOP-.01)-r.random(m)**2*.05, z[k]-r.random(m)*HZ], 1); D = np.stack([r.normal(size=m)*.6, .30+.35*r.random(m), r.normal(size=m)*.6], 1); U_ = np.array((-.35, 1, .3))+r.normal(size=(m, 3))*.24; s.fix(G.leaves(P_, D, U_, np.where(j[k] < 26, r.uniform(.050, .085, m), r.uniform(.07, .11, m)), np.clip(r.normal(.64, .12, m), 0, 1), lite, 'tops', 1.2))
        # the front, leaf by leaf; what lies in the hole goes when he has cut it
        def wall(x0, x1, n, name, seed, hole=False, y0=-UP-.015):
            q = rng(seed); P_ = np.stack([q.uniform(x0, x1, n), q.uniform(y0, TOP+.015, n), FRONT-q.random(n)**1.6*.075], 1); N = np.tile((0, 0, 1.), (n, 1)); bump = .020*np.sin(P_[:, 0]*9+1.3)*np.sin(P_[:, 1]*7+.4); P_[:, 2] += bump; D, U_ = G.dress(P_, N, q, .50, .62, .10); U_ += N*.7; L = q.uniform(.032, .052, n); tone = np.clip(q.normal(.40, .20, n)+.34*(q.random(n) < .13)+.16*(P_[:, 1]-TOP+.1 > 0), 0, 1); s.sprigs(x0, x1, y0, q, int(n/4200))
            if not hole: return s.fix(G.leaves(P_, D, U_, L, tone, dark, name, 1.05))
            tip = P_+D/np.linalg.norm(D, axis=1)[:, None]*L[:, None]*.5; c = ring(tip[:, 0], tip[:, 1]+UP); e = c < 1.75; s.fix(G.leaves(P_[~e], D[~e], U_[~e], L[~e], tone[~e], dark, name, 1.05)); s.whole.append(s.fix(G.leaves(P_[e], D[e], U_[e], L[e], tone[e], dark, name+' plug', 1.05)))
            e = (c >= 1) & (c < 1.75); w = (1.75-c[e])/.75; P2 = P_[e].copy(); P2[:, 2] -= .24*w; s.hole.append(s.fix(G.leaves(P2, D[e], U_[e], L[e]*(1-.1*w), np.clip(tone[e]*(1-.75*w**.6), 0, 1), deep, 'funnel leaves', 1.05)))
            # leaves at the rim, where it is darkest
            n = 3400; a = q.random(n)*6.283; w = q.random(n)**1.3*.30; rr = hr*(1+.07*np.sin(a*3+1)+.05*np.sin(a*7))*(1.0+.05*q.random(n)); C = np.stack([hx+np.cos(a)*rr/1.02, ly+np.sin(a)*rr, FRONT-.24-w], 1); N = np.stack([-np.cos(a), -np.sin(a), np.full(n, .35)], 1); N /= np.linalg.norm(N, axis=1)[:, None]; D, U_ = G.dress(C, N, q, .25, .5); s.hole.append(s.fix(G.leaves(C, D, U_, q.uniform(.032, .050, n), np.clip(q.normal(.18, .12, n), 0, 1), deep, 'rim', 1.05)))
        wall(-3.56, -.47, 137000, 'left front', 3, True); wall(.47, 3.56, 92000, 'right front', 4); s.early.append(wall(-4.7, -3.50, 48000, 'more', 5)); s.early.append(s.fix(slabs([(-4.75, -3.5, -UP, TOP-.03, FRONT-.4, FRONT-.03)], core, 'more core')))
        # a wide screen sees past their outer ends: there the hedge goes on, coarser, and sinks right into the ground
        s.side = bone('side'); q = rng(17)
        for sd in (-1, 1):
            n = 62000; x0, x1 = sorted((sd*3.62, sd*13.)); slabs([(x0, x1, -UP-.9, TOP-.05, FRONT-1.4, FRONT-.45)], core, 'side core').parent = s.side; P_ = np.stack([q.uniform(x0, x1, n), q.uniform(-UP, TOP+.03, n), FRONT-.42-q.random(n)**1.6*.10], 1); D, U_ = G.dress(P_, np.tile((0, 0, 1.), (n, 1)), q, .5, .6, .1); G.leaves(P_, D, U_, q.uniform(.066, .105, n), np.clip(q.normal(.40, .2, n), 0, 1), dark, 'side leaves', 1.1, s.side)
        # their sides along the gap and at the outer ends
        for q0, sd in ((l, -1), (r_, 1)):
            c = np.nonzero(q0 & (j < 60))[0]; n = np.where(j[c] < 12, 570, 130); k = np.repeat(c, n); m = len(k); y0 = np.where(j[k] < 12, -UP, 0.); P_ = np.stack([x[k]+sd*(HX/2+.005-r.random(m)**1.6*.06), y0+(TOP-y0)*r.random(m), z[k]-r.random(m)*HZ], 1); D, U_ = G.dress(P_, np.tile((sd*1., 0, 0), (m, 1)), r, .55, .60, .1); s.fix(G.leaves(P_, D, U_, r.uniform(.036, .060, m), np.clip(r.normal(.42, .19, m), 0, 1), dark, 'sides', 1.12))
        # ---- the red men who wait between them, and those who look out of the hole
        s.reds = bone('reds'); s.army(start); s.faces()
        # ---- the garden he runs into: gates, fences, the low hedges beside the lanes, all of it comes out of the ground
        s.rise = bone('rise'); lane = [(-3.43, -1.64), (-1.38, 1.38), (1.64, 3.43)]
        for n, (g, zz) in enumerate([(0, -4.14), (0, -5.2), (0, -6.26), (1, -2.85), (2, -3.23), (2, -4.9)]):
            x0, x1 = lane[g][0]+.01, lane[g][1]-.01; im = bpy.data.images.load(os.path.join(src, 'board%d.png' % n)); bm = mat('board%d' % n, '#000000', 1, 0, 0); t = node(bm, 'ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; t.extension = 'EXTEND'; b = bsdf(bm); link(bm, t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; o = mesh([(x0, .0125, zz), (x1, .0125, zz), (x1, .6675, zz), (x0, .6675, zz)], [(0, 1, 2, 3)], bm, s.rise, None, None, 'gate', uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); o.visible_diffuse = False; o.visible_glossy = False
        post = mat('post', '#8a5a3c', .6, 0, .3)
        for g, zz in [(0, -4.14), (0, -5.2), (0, -6.26), (1, -2.85), (2, -3.23), (2, -4.9)]:
            for xx in lane[g]: box(.05, .74, .05, post, s.rise, T(xx, .37, zz), .008, 1)
        for g, deep, cd in ((-1, 9, .222), (1, 4, .2425)):
            z0, z1 = -1.1-deep*cd, -1.1; x0, x1 = sorted((g*2.52-.94, g*2.52+.94)); B = (x0, x1, 0, TOP, z0, z1); slabs([(x0+.02, x1-.02, 0, TOP-.05, z0+.02, z1-.03)], core, 'low core').parent = s.rise
            P_, N = G.skin_of(30000, r, B, 1., 'flr'); P_ -= N*(r.random(30000)**1.6*.06)[:, None]; D, U_ = G.dress(P_, N, r, .55, .6, .1); G.leaves(P_, D, U_, r.uniform(.040, .066, 30000), np.clip(r.normal(.42, .19, 30000), 0, 1), dark, 'low', 1.12, s.rise); n = int((x1-x0)*(z1-z0)*1500); P_ = np.stack([r.uniform(x0, x1, n), TOP-.01-r.random(n)**2*.05, r.uniform(z0, z1, n)], 1); D = np.stack([r.normal(size=n)*.6, .3+.35*r.random(n), r.normal(size=n)*.6], 1); G.leaves(P_, D, np.array((-.35, 1, .3))+r.normal(size=(n, 3))*.24, r.uniform(.050, .085, n), np.clip(r.normal(.66, .12, n), 0, 1), lite, 'low top', 1.2, s.rise); slabs([(x0+.02, x1-.02, TOP-.05, TOP-.02, z0+.02, z1-.03)], lid, 'low lid').parent = s.rise
        # ---- ground, railings, pond
        old = set(bpy.data.objects); land.hedge(); bpy.context.view_layer.update()
        for o in set(bpy.data.objects)-old:
            if o.type != 'MESH' or o.parent: continue
            c = sum((o.matrix_world@Vector(q) for q in o.bound_box), Vector())/8
            if 1.3 < abs(c.x) < 1.72 and -5.8 < -c.y < -1.0 and c.z < .8: o.parent = s.rise
        F_ = bpy.data.materials['floor']; b = bsdf(F_).inputs['Base Color']; q = [l for l in F_.node_tree.links if l.to_socket == b][0].from_socket; x = node(F_, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); z = [i for i in x.inputs if i.enabled]; z[0].default_value = 1; link(F_, q, z[1]); s.pale = z[2]; link(F_, [o for o in x.outputs if o.enabled][0], b); s.gun = bone('cannon'); garden.rollgun().parent = s.gun; s.barrel = bpy.data.objects['gun']
        # ---- what he cuts off: on the floor, in the air, and the bush he stops the hole with
        n = 76; q = rng(21); P_ = np.stack([K0[0]-.05+1.15*q.random(n)**.8, np.full(n, .012), FRONT+.05+q.random(n)**1.5*.62], 1); D = np.stack([q.normal(size=n), .04+.12*q.random(n), q.normal(size=n)], 1); fresh = G.foliage('fresh', '#4c8f2c', '#7cbc45', '#b4df78', .45, .35); s.fallen = [G.leaves(P_[a::4], D[a::4], np.array((0, 1, 0))+q.normal(size=(len(P_[a::4]), 3))*.25, q.uniform(.036, .075, len(P_[a::4])), q.uniform(.3, 1, len(P_[a::4])), fresh, 'fallen', 1.1) for a in range(4)]; s.fly = []; s.fresh = fresh
        s.bush = bone('bush'); q = rng(8); n = 5200; N = q.normal(size=(n, 3)); N /= np.abs(N).max(1)[:, None]; N = N/np.linalg.norm(N, axis=1)[:, None]**.62; E = np.array((.158, .150, .125)); P_ = N*E*(1-q.random(n)**1.6*.14)[:, None]; D, U_ = G.dress(P_, nrm_(N), q, .35, .6); G.leaves(P_, D, U_, q.uniform(.034, .054, n), np.clip(q.normal(.50, .2, n), 0, 1), G.foliage('bush', '#2f6220', '#5c9a3a', '#a6d67a', .45, .35), 'bush', 1.12, s.bush); ball(1, core, s.bush, S(.125, .118, .095), 24)
    def fix(s, o): o.parent = s.big; return o
    def sprigs(s, x0, x1, y0, q, n):
        """a few lighter sprigs on bare twigs stand out of the hedge"""
        for _ in range(n):
            p = np.array((q.uniform(x0+.1, x1-.1), q.uniform(y0+.1, TOP-.05), FRONT+.01)); 
            if ring(p[0], p[1]+UP) < 2.1: continue
            d = np.array((q.normal()*.9, .25+q.random()*.7, .55)); d /= np.linalg.norm(d); e = p+d*q.uniform(.05, .10); s.fix(tube([p-d*.03, (p+e)/2+q.normal(size=3)*.006, e], [.0036, .003, .0016], s.twig, None, None, 5)); k = 2+int(q.integers(3)); t = np.linspace(.45, 1, k)[:, None]; D = d+q.normal(size=(k, 3))*.8; s.fix(G.leaves(p+(e-p)*t, D, np.array((0, .6, .8))+q.normal(size=(k, 3))*.3, q.uniform(.040, .066, k), q.uniform(.75, 1, k), s.leaf, 'sprig', 1.05))
    def army(s, start):
        import coat
        P_ = coat.parts(coat.TEAM['red']); me = []; dim(P_)
        for u in (0, .25, .5, .75):
            old = set(bpy.data.objects); m = coat.Man(P_); coat.run(m, T(0, 0, 0), u); bpy.context.view_layer.update(); new = set(bpy.data.objects)-old; dg = bpy.context.evaluated_depsgraph_get(); b = bmesh.new(); ms = []
            for o in new:
                if o.type != 'MESH' or 'sword' in o.data.name: continue
                q = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); q.transform(o.matrix_world); k = len(ms); ms += list(q.materials)
                for p in q.polygons: p.material_index += k
                b.from_mesh(q)
            q = bpy.data.meshes.new('red%d' % len(me)); b.to_mesh(q); b.free(); [q.materials.append(a) for a in ms]; q.polygons.foreach_set('use_smooth', [True]*len(q.polygons)); me.append(q); [bpy.data.objects.remove(o) for o in new]
        r = rng(3); s.men = []
        for k, x, z in zip(start['kind'], start['mx'], start['mz']):
            if k: continue
            o = bpy.data.objects.new('red', me[int(r.integers(4))]); s.garden_link(o); o.parent = s.reds; o.rotation_mode = 'XYZ'; o.rotation_euler = (0, 0, math.radians(r.normal()*14)); o['x'] = float(x+r.normal()*.026); s.men.append((o, z+r.normal()*.030))
        print('reds', len(s.men), min(z for _, z in s.men), max(z for _, z in s.men))
    def garden_link(s, o): bpy.context.scene.collection.objects.link(o)
    def faces(s):
        """grim red men look out of the hole, packed one above the other"""
        g = Man(s.M, RED); r = rng(6); hx, hy, hr = HOLE; k = 0
        for m in g.m.values():                                       # hardly any light falls in there: they glow a little
            b = bsdf(m); q = [l for l in m.node_tree.links if l.to_socket == b.inputs['Base Color']]; b.inputs['Emission Strength'].default_value = .16
            if q: link(m, q[0].from_socket, b.inputs['Emission Color'])
            else: b.inputs['Emission Color'].default_value = b.inputs['Base Color'].default_value
        for row in range(8):
            for c in range(-3, 4):
                x = hx+.030+(c+.5*(row % 2))*.098+r.normal()*.005; y = hy-.262+row*.086; z = FRONT-.40-.034*row-.02*r.random()
                if (x-hx-.02)**2/.25**2+(y-hy+.02)**2/.27**2 > 1.1: continue
                A = euler(-3+r.normal()*5, -math.degrees(math.atan2(x-hx, .9))+r.normal()*9-8, r.normal()*4); g.root = (np.eye(3)*.0039, np.array((x, y, z))); g.add(g.rigid('grim', 'skin'), A, (0, 0, 0)); g.helmet(A, np.zeros(3)); g.eyes(A, np.zeros(3), .50, (-8-r.random()*10, -3), None, .22, -.25, .62, (3.9, 2.3, 7.5), 1.1); k += 1
                a = np.linspace(0, 2*math.pi, 24, endpoint=False); g.surf('coat', np.array([np.stack([np.sin(a)*w, np.full(24, h), np.cos(a)*w*.85-1], 1) for w, h in ((6, -9), (11, -13), (15, -19), (16, -30))]), 'cape')
        s.heads = g.live; g.live = []; c = bpy.data.collections.new('heads'); [c.objects.link(o) for o in s.heads]; l = bpy.data.lights.new('lamp', 'AREA'); l.energy = 17; l.size = .5; l.color = (1, .95, .9); s.lamp = bpy.data.objects.new('lamp', l); s.garden_link(s.lamp); s.lamp.location = V((hx-.45, hy+.55, FRONT+.9)); s.lamp.rotation_mode = 'QUATERNION'; s.lamp.rotation_quaternion = (V((hx, hy, FRONT-.4))-s.lamp.location).to_track_quat('-Z', 'Y'); s.lamp.light_linking.receiver_collection = c; s.lamp.light_linking.blocker_collection = c
    # ---- how all this stands at a time
    def at(s, t):
        k = 1-float(ease((t-GONE[0])/(GONE[1]-GONE[0]))); place(s.big, T(0, UP*k, 0)); place(s.side, T(0, UP*k-1.0*(1-k), 0)); hide(s.side, t > GONE[1]); hole = BITE[0] < t < BITE[2]
        for o in s.hole: o.hide_render = not hole
        for o in s.heads+[s.lamp]: o.hide_render = not BITE[1] < t < BITE[2]
        for o in s.whole: o.hide_render = hole
        for o in s.early: o.hide_render = t > 2.9
        up = float(ease((t-3.0)/.085)); gx, gz, gk = play.gun(t); fat = play.fat(t); place(s.barrel, T(0, .395, 0)@kit.R('x', -78)@S(fat, 1.05*(1-.36*(fat-1)), fat)); place(s.rise, T(0, -.80*(1-up), 0))
        for o in s.rise.children: o.hide_render = up <= 0
        place(s.gun, T(gx, 0, .20+gz)@S(.70*gk*(1+.10*bump(t, 3.36, .09)), .70*gk*(1+.06*bump(t, 3.38, .09)), .70*gk)); hide(s.gun, t < 2.6)
        # behind the hedges the red men stand on a slope as long as the camera is low; they come on all the time
        tilt = .36*(1-float(ease((t-2.93)/.40))); show = t > 2.5; dz = -.6*(3.8-t); big = .39*(1.45-.45*float(ease((t-3.05)/.25)))
        for o, z in s.men:
            o.hide_render = not show
            if show: zz = z+dz; o.location = (o['x'], -zz, max(0, -zz-12.0)*tilt); o.scale = (big, big, big)
        w = 1-float(ease((t-2.6)/.3)); v = .10*(1-float(ease((t-3.3)/.4))); s.pale.default_value = (1+v+(.24-v+.10)*w, 1+v*1.15+(.31-v*1.15)*w, 1+v+(.20-v)*w, 1)
        # leaves fall while he cuts
        for a, o in enumerate(s.fallen): o.hide_render = not (0, .25, .5, .75)[a] <= t < 2.99
        for o in s.fly: bpy.data.objects.remove(o)
        s.fly = []; q = rng(33)
        for t0 in (.10, .13, .50, .54, .60):
            for _ in range(5):
                v = np.array((q.uniform(-.55, .75), q.uniform(.3, 1.3), q.uniform(.15, .7))); p = np.array((K0[0]+.22+q.uniform(0, .30), .72+q.uniform(-.1, .12), FRONT+.30)); w = q.uniform(-14, 14); a = q.random()*6; l = q.uniform(.045, .075); c = q.uniform(.4, 1); u = t-t0
                if not 0 <= u < 1.0: continue
                y = p[1]+v[1]*u-3.4*u*u
                if y < .015: continue
                g = p+v*u; g[1] = y; b = a+w*u; s.fly.append(G.leaves([g], [(math.cos(b), .4*math.sin(b*.7), math.sin(b))], [(math.sin(b*.6), 1, math.cos(b*.8))], l, [c], s.fresh, 'fly', 1.1))
        b = play.bush(t); hide(s.bush, b is None)
        if b: place(s.bush, T(*b[0])@R('y', b[1]))
def dim(parts):
    """the red men a little darker than on their own sheet: here the light is stronger"""
    seen_ = set()
    for o in parts.values():
        for m in (o.data.materials if hasattr(o, 'data') else o.materials if hasattr(o, 'materials') else []):
            if m is None or m.name in seen_: continue
            seen_.add(m.name); b = bsdf(m).inputs['Base Color']; q = [l for l in m.node_tree.links if l.to_socket == b]
            if q: x = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); z = [i for i in x.inputs if i.enabled]; z[0].default_value = 1; z[2].default_value = (.80, .62, .74, 1); link(m, q[0].from_socket, z[1]); link(m, [i for i in x.outputs if i.enabled][0], b)
            else: c = b.default_value; b.default_value = (c[0]*.80, c[1]*.62, c[2]*.74, 1)
def nrm_(N): return N/np.linalg.norm(N, axis=1)[:, None]
def bump(t, c, w): return math.exp(-((t-c)/w)**2)
def hide(o, off):
    o.hide_render = bool(off)
    for c in o.children: hide(c, off)
def turn(t):
    """the sun stands on the other side as long as he works at the hedge"""
    k = float(ease((t-2.58)/.30)); a = np.array((-.50, -1, -.62)); b = np.array(G.SUN); d = nrm(a*(1-k)+b*k+np.array((0, -.3, 0))*k*(1-k)); return V(d)
def main():
    src, out, cut, k, samples, *when = args(); k = float(k); t0 = time.time(); sc = reset(int(samples)); os.makedirs(out, exist_ok=True); land.noon(); lamp = [o for o in bpy.data.objects if o.type == 'LIGHT'][0]; lamp.rotation_mode = 'QUATERNION'
    st = Set(os.path.dirname(os.path.abspath(src)), src); man = Man(src); print('set %.1f s' % (time.time()-t0)); cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; co.rotation_mode = 'XYZ'; cam.sensor_fit = 'VERTICAL'; cam.clip_start = .05; cam.clip_end = 200
    x0, x1, y0, y1 = WIN[cut] if cut in WIN else [float(v) for v in cut.split(',')]; cut = cut if cut in WIN else 'close'; sc.render.resolution_x = round((x1-x0)*k/2)*2; sc.render.resolution_y = round((y1-y0)*k/2)*2; T_ = []
    for w in when:
        if w.endswith('s'): T_.append((w, float(w[:-1]), 1)); continue
        if '-' in w: a, b = w.split('-'); T_ += [('%03d' % f, f/play.FPS, 1) for f in range(int(a), int(b)+1)]; continue
        for f in range(*[int(q)+i for i, q in enumerate(w.split(':'))]): q = play.split(f); T_ += [('%03d' % f if len(q) == 1 else '%03d_%d' % (f, i), t, len(q)) for i, t in enumerate(q)]
    for name, t, n in T_:
        t1 = time.time(); sc.cycles.samples = max(10, round(float(samples)*(1 if n == 1 else 1.7/n))); st.at(t); lamp.rotation_quaternion = turn(t).to_track_quat('-Z', 'Y'); p = play.act(t); man.clear()
        if p:
            g = {q: p[q] for q in ('at', 'yaw', 'lean', 'scale', 'pelvis', 'hips', 'chest', 'head', 'feet', 'knees', 'hands', 'elbows', 'face', 'eyes', 'look', 'brows', 'skirt', 'tab', 'shears', 'lift', 'sly', 'shrug', 'squash', 'hem', 'sink', 'reach', 'collar', 'slim', 'leg', 'fine')}; man.pose(**g)
        e, down, yaw, half = play.camera(t); u = half/640; w0, w1, h0, h1 = (x0-360)*u, (x1-360)*u, (640-y1)*u, (640-y0)*u; co.location = V(e); co.rotation_euler = (math.pi/2-math.radians(down), 0, math.radians(-yaw)); H = h1-h0; cam.angle = 2*math.atan(H/2); cam.shift_x = (w0+w1)/2/H; cam.shift_y = (h0+h1)/2/H
        t2 = time.time(); render(os.path.join(out, '%s_%s.png' % (cut, name))); print('%s %.2f  built %.1f s, drawn %.1f s' % (name, t, t2-t1, time.time()-t2), flush=True)
if __name__ == '__main__': main()
