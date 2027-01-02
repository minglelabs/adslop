"""What the oil yard's models are made with: the clay kit of the hole game (tools/art/hole/clay.py), soft bodies from distance functions (tools/art/sdf.py), and a packer of its own.
Axes are the game's: x = right along the counters, y = up, z = towards the front fence. One unit is half a pallet; a man is 1.5 tall."""
import sys, os, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(H, '..', 'hole'), os.path.join(H, '..')]
import bpy                                                       # brings mathutils
from clay import Clay, rgb, mix, bake
import sdf
MATT, SHINE, METAL, GLOW, SKIN, GLASS = 0, 1, 2, 3, 4, 5          # how the game's shader treats a corner
def thin(V, T, n):
    """fewer triangles, same shape (Blender's collapse)"""
    me = bpy.data.meshes.new('t'); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, t)) for t in T]); ob = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n/len(T)); m.use_collapse_triangulate = True; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = ob.evaluated_get(dg).to_mesh()
    v = np.array([p.co[:] for p in e.vertices]); t = np.array([p.vertices[:] for p in e.polygons]); ob.evaluated_get(dg).to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); return v, t
def smooth(V, T):
    f = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); n = np.zeros_like(V)
    for j in range(3): np.add.at(n, T[:, j], f)
    return n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12)
class Body:
    """a figure of soft parts. Every part is one skin with one colour; w(p) -> (bone a, bone b, share of b)"""
    def __init__(s): s.parts = []
    def part(s, f, lo, hi, n, col, w, step=.02, mat=MATT, hardness=None):
        V, T = sdf.mesh(f, lo, hi, step); V, T = thin(V, T, n); N = smooth(V, T)
        # normals of the true surface, not of the few triangles
        e = .004; g = np.stack([f((V+o)[None].astype(np.float32))[0]-f((V-o)[None].astype(np.float32))[0] for o in np.eye(3)*e], 1); k = np.linalg.norm(g, axis=1, keepdims=True); N = np.where(k > 1e-6, g/np.maximum(k, 1e-9), N)
        a = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); flip = (a*N[T].mean(1)).sum(1) < 0; T[flip] = T[flip][:, ::-1]
        C = col(V) if callable(col) else np.tile(rgb(col), (len(V), 1)); A, B, W = w(V); q = T.ravel(); s.parts.append((V[q], N[q], C[q], np.full(len(q), mat), A[q], B[q], W[q])); return s
    def mesh(s): return [np.concatenate(x) for x in zip(*s.parts)]
def edge(P, N):
    """for the dark line round a thing: one direction per place, however many faces meet there"""
    k = np.unique(np.round(P*2000).astype(int), axis=0, return_inverse=True)[1].ravel(); o = np.zeros((k.max()+1, 3))
    # every different facing counts once
    u = np.unique(np.c_[k, np.round(N*12).astype(int)], axis=0, return_index=True)[1]; np.add.at(o, k[u], N[u]); l = np.linalg.norm(o, axis=1, keepdims=True); o = np.where(l > 1e-3, o/np.maximum(l, 1e-9), 0); r = o[k]; bad = (np.abs(r).sum(1) == 0); r[bad] = N[bad]; return r
def pack(models, folder, name='yard'):
    """20 bytes a corner: place 3 x i16, sky u8, bone a u8 | normal 3 x i8, bone b u8 | line direction 3 x i8, share of b u8 | colour 3 x u8, material u8; then the triangles as u16"""
    raw = b''; idx = b''; info = {}; tot = 0
    for k, (P, N, C, F, A, BA, BB, W, extra) in models.items():
        big = float(np.abs(P).max()); E = edge(P, N)
        st = np.zeros(len(P), np.dtype([('p', '<i2', 3), ('a', 'u1'), ('ba', 'u1'), ('n', 'i1', 3), ('bb', 'u1'), ('e', 'i1', 3), ('w', 'u1'), ('c', 'u1', 3), ('m', 'u1')]))
        st['p'] = np.round(P/big*32767); st['a'] = np.round(np.clip(A, 0, 1)*255); st['ba'] = BA; st['n'] = np.round(N*127); st['bb'] = BB; st['e'] = np.round(E*127); st['w'] = np.round(W*255); st['c'] = np.round(np.clip(C, 0, 1)*255); st['m'] = F
        u, inv = np.unique(st, return_inverse=True); I = inv.ravel().astype('<u2'); assert len(u) < 65536
        info[k] = dict(v=[len(raw)//20, len(u)], i=[len(idx)//2, len(I)], big=round(big, 5), **extra); raw += u.tobytes(); idx += I.tobytes(); tot += len(I)//3; print('%-10s %5d corners %5d triangles' % (k, len(u), len(I)//3))
    os.makedirs(folder, exist_ok=True); open(f'{folder}/{name}.bin', 'wb').write(raw+idx); json.dump(dict(corners=len(raw)//20, models=info), open(f'{folder}/{name}.json', 'w'), separators=(',', ':')); print(name, len(raw)+len(idx), 'bytes', tot, 'triangles')
