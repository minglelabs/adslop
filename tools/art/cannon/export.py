"""Turns the models into what the game draws:  blender -b --factory-startup -P export.py -- <out folder> [name ...]
<name>.bin holds the corners (12 bytes each: place 3 x int16, normal 3 x int8, open sky 0..255, material, spare) and then the triangles; models.json says where everything is and what each material looks like."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import kit
from mathutils.bvhtree import BVHTree
def look_of(m):
    b = bsdf(m); g = lambda n: b.inputs[n].default_value; c = [max(0, min(1, v)) for v in g('Base Color')[:3]]; return [round(12.92*v if v <= .0031308 else 1.055*v**(1/2.4)-.055, 4) for v in c]+[round(g('Roughness'), 3), round(g('Metallic'), 3), round(g('Coat Weight'), 3)]
def rays(n):
    g = (1+5**.5)/2; o = []
    for i in range(n): y = (i+.5)/n; r = math.sqrt(1-y*y); a = 2*math.pi*i/g; o.append((r*math.cos(a), y, r*math.sin(a)))
    return np.array(o)
def export(name, root, out, floor=True, reach=.9, n=40, flips=(), lift=.006, even=0, dark=None):
    """root: the top bone. Every bone keeps its own piece; how open each corner is to the sky is measured in the pose the model stands in, from a point this far (lift) above the surface.
    even = how many times that is evened out between neighbours; dark(bone, x, y, z) = what else takes light away from a corner (game axes, 1 = nothing)"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); bones = []; index = {}
    def walk_(o):
        if o.type == 'EMPTY':
            index[o] = len(bones); L = CI@o.matrix_local@C; bones.append([o.name.split('.')[0], index.get(o.parent, -1), [round(v, 5) for r in L.transposed() for v in r]])
        for c in o.children: walk_(c)
    walk_(root); mats = {}; parts = [[] for _ in bones]; av = []; af = []; base = 0
    for o in [q for q in bpy.data.objects if q.type == 'MESH']:
        p = o.parent
        if p not in index: continue
        e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); W = o.matrix_world; LB = p.matrix_world.inverted()@W; N3 = LB.to_3x3().inverted().transposed(); flip = LB.to_3x3().determinant() < 0
        co = [LB@v.co for v in me.vertices]; wo = [W@v.co for v in me.vertices]; av += wo; af += [tuple(base+i for i in t.vertices) for t in me.loop_triangles]; base += len(wo); cn = me.corner_normals; names = [m.name for m in me.materials]
        for t in me.loop_triangles:
            mi = names[t.material_index] if names else 'none'; k = mats.setdefault(mi, len(mats)); tri = []
            for l, v in zip(t.loops, t.vertices): q = N3@Vector(cn[l].vector); q.normalize(); tri.append((co[v], q, wo[v], k))
            parts[index[p]].append(tri[::-1] if flip else tri)
        e.to_mesh_clear()
    if floor: f = 30; av += [Vector((-f, -f, 0)), Vector((f, -f, 0)), Vector((f, f, 0)), Vector((-f, f, 0))]; af += [(base, base+1, base+2), (base, base+2, base+3)]
    tree = BVHTree.FromPolygons(av, af); dirs = rays(n); verts = []; idx = []; pieces = []; big = max(max(abs(c) for c in v[0]) for p in parts for t in p for v in t); cache = {}
    wq = [b.matrix_world.to_3x3().normalized() for b in index]
    for bi, p in enumerate(parts):
        seen = {}; i0 = len(idx)
        for t in p:
            for v, q, w, k in t:
                key = (round(v[0], 4), round(v[1], 4), round(v[2], 4), round(q[0], 1), round(q[1], 1), round(q[2], 1), k)
                if key not in seen:
                    wn = (wq[bi]@q).normalized(); ck = (round(w[0], 3), round(w[1], 3), round(w[2], 3), round(wn[0], 1), round(wn[1], 1), round(wn[2], 1)); a = cache.get(ck)
                    if a is None:
                        u = wn.orthogonal().normalized(); s_ = wn.cross(u); o_ = w+wn*lift; hit = 0.
                        for x, y, z in dirs:
                            d = u*x+wn*y+s_*z; r = tree.ray_cast(o_, d, reach)
                            if r[0] is not None: hit += (1-(r[3]/reach)**1.0)*y
                        a = cache[ck] = max(0., 1-hit/float(dirs[:, 1].sum()))
                    seen[key] = len(verts); verts.append((v[0], v[2], -v[1], q[0], q[2], -q[1], a, k))
                idx.append(seen[key])
        pieces.append([i0, len(idx)-i0])
    V_ = np.array(verts)
    if even:                                                       # corners at the same place count as one
        key = np.round(V_[:, :3]/big*4000).astype(int); key = np.unique(np.c_[key, V_[:, 7].astype(int), np.repeat(np.arange(len(pieces)), [0 if not p[1] else len(np.unique(idx[p[0]:p[0]+p[1]])) for p in pieces])], axis=0, return_inverse=True)[1].ravel(); m_ = key.max()+1; T3 = key[np.array(idx).reshape(-1, 3)]
        for _ in range(even):
            a_ = np.bincount(key, V_[:, 6], m_)/np.bincount(key, None, m_); s_ = a_*2; w_ = np.full(m_, 2.)
            for i in range(3):
                for k in (1, 2): s_ += np.bincount(T3[:, i], a_[T3[:, (i+k) % 3]], m_); w_ += np.bincount(T3[:, i], None, m_)
            V_[:, 6] = (s_/w_)[key]
    if dark:
        for bi, p in enumerate(pieces):
            for v in np.unique(idx[p[0]:p[0]+p[1]]): V_[v, 6] *= dark(bones[bi][0], *V_[v, :3])
    st = np.zeros(len(V_), np.dtype([('p', '<i2', 3), ('n', 'i1', 3), ('a', 'u1'), ('m', 'u1'), ('x', 'u1')])); st['p'] = np.round(V_[:, :3]/big*32767); st['n'] = np.round(V_[:, 3:6]*127); st['a'] = np.round(V_[:, 6]*255); st['m'] = V_[:, 7]
    raw = st.tobytes(); I = np.array(idx, '<u2' if len(V_) < 65536 else '<u4'); os.makedirs(out, exist_ok=True); open('%s/%s.bin' % (out, name), 'wb').write(raw+I.tobytes())
    j = '%s/models.json' % out; d = json.load(open(j)) if os.path.exists(j) else {}; d[name] = dict(n=len(V_), i=len(I), big=round(big, 5), bones=bones, parts=pieces, mats={m: look_of(bpy.data.materials[m]) for m in mats}); json.dump(d, open(j, 'w'), separators=(',', ':')); print('MODEL', name, len(V_), 'corners', len(I)//3, 'triangles', len(raw)+I.nbytes, 'bytes', len(bones), 'bones')
if __name__ == '__main__':
    out, *names = args(); s = reset(8)
    for nm in names or ('giant',):
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        kit.DETAIL = dict(giant=.62, pack=.62, drum=.5, big=.5, horse=.55, tower=.6, archer=.55, knight=.5, champion=.8, king=.7, ogre=.7, stake=1, snub=.62, marksman=.62, perch=1, keep=.8, ballista=.62, spire=.75, jamb=1, sill=1, shaft=1, colossus=.56, bones=.56, cleaver=.7, titan=.46, drake=.42, healer=.58, corsair=.36, pal=.46, kong=.44, demon=.50, ember=.52, ooze=.52, bolt=.52, bomb=.8, pot=.66, coffer=.7, octo=.56, dino=.46, axe=.7, agave=1, gorge=1, hips=.62, trike=.62, iron=.62, rollgun=.62, bed99=.6, bed999=.6, clod=1, chunk=1, brawler=.62, lancer=.56, plazagun=.62).get(nm, .8)
        if nm == 'giant': import giant as g_; q = g_.Giant(); q.pose(g_.rest()); root = q.root; [setattr(b, 'name', n) for n, b in [('root', q.root), ('hip', q.hip), ('chest', q.chest), ('head', q.head), ('lance', q.lance)]+list(q.b.items())]; bpy.context.view_layer.update(); export(nm, root, out)
        else: import props; root = props.MODELS[nm](); bpy.context.view_layer.update(); export(nm, root, out, n=48, reach=dict(bones=2.6, corsair=.45, gorge=4.5).get(nm, .9), **(dict(lift=.05, even=2, dark=props.hollow) if nm == 'bones' else dict(lift=.08, floor=False) if nm == 'gorge' else {}))
