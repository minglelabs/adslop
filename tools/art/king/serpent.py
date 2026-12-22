"""The serpent: overlapping plates along a path, and the head from serpent_head.py."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
R0, PITCH = 41., 37.

def skin(name, gloss=.42, shaft=0.):
    m = mat(name, rough=gloss, spec=.24, sss=.10); m.node_tree.nodes['Principled BSDF'].inputs['Subsurface Radius'].default_value = (.5, 1., .15)
    a = node(m, 'ShaderNodeVertexColor', layer_name='col'); link(m, a.outputs[0], bsdf(m).inputs['Base Color'])
    if shaft:                                                                                       # darker while it climbs the shaft on the right
        e = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, e.outputs['Position'], s.inputs[0]); f = []
        for axis, a0, a1 in (('Z', -360, -290), ('X', 590, 630), ('X', 780, 730)): r = node(m, 'ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); r.inputs['From Min'].default_value = a0*U; r.inputs['From Max'].default_value = a1*U; link(m, s.outputs[axis], r.inputs[0]); f.append(r.outputs[0])
        p = node(m, 'ShaderNodeMath', operation='MULTIPLY'); link(m, f[0], p.inputs[0]); link(m, f[1], p.inputs[1]); q = node(m, 'ShaderNodeMath', operation='MULTIPLY'); link(m, p.outputs[0], q.inputs[0]); link(m, f[2], q.inputs[1])
        x = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); link(m, q.outputs[0], x.inputs[0]); link(m, a.outputs[0], x.inputs[6]); x.inputs[7].default_value = (1-shaft, 1-shaft, 1-shaft, 1); link(m, x.outputs[2], bsdf(m).inputs['Base Color'])
    x = node(m, 'ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 9; x.inputs['Detail'].default_value = 3; g = node(m, 'ShaderNodeTexCoord'); link(m, g.outputs['Object'], x.inputs['Vector'])
    b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = .22; b.inputs['Distance'].default_value = .02; link(m, x.outputs['Fac'], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal']); return m
def colours(o, c):
    a = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(c), 4), np.float32); c = np.asarray(c, float); q[:, :3] = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); a.data.foreach_set('color', q.ravel())

NP, NL = 56, 18
def plate_shape():
    """one plate around a straight body: along (towards the tail), angle from the ridge, radius, colour. Free edge: a peak in the middle, a point at each side"""
    f = np.linspace(-1, 1, NP)*2.15; a = np.abs(f); d = np.degrees(a)
    s = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
    edge = 13*(1-s(d/33))+15*s((d-33)/42)-26*s((d-82)/40); edge = PITCH+edge-2
    k = np.linspace(0, 1, NL-5); A = []; F = []; Q = []; C = []
    keel = np.exp(-(d/15)**2); wing = np.exp(-((d-76)/17)**2)
    for i in range(NL):
        t = k[i] if i < len(k) else 1.; l = -9+(edge+9)*t; r = .885+.155*s((l+9)/50.)+.045*keel*s(t*1.4)+.09*wing*s((t-.35)/.65)
        lip = i-len(k)+1
        if lip > 0: b = [0, .5, .9, 1.02, .8, -.6][lip]; q = [0, .28, .85, 1.7, 2.6, 3.0][lip]; l = l+b*2.6; r = r-q*2.1/R0
        A.append(l); F.append(f); Q.append(r); g = s((l-6)/44)
        base, tip, dark = np.array([.50, .62, .10]), np.array([.77, .90, .22]), np.array([.24, .31, .04])
        c = base+(tip-base)*(g*.75+keel*.25*s(t*1.6))[:, None]; c = c+(dark-c)*(np.clip((d-80)/45, 0, 1)*.6)[:, None]
        if lip > 2: c = c*.5
        C.append(np.clip(c, 0, 1))
    return np.array(A), np.array(F), np.array(Q), np.array(C)
SHAPE = plate_shape()
def body(at, s0, n, m, R=R0, flip=1, taper=None, name='body', first=0):
    """at(s) -> position, tangent (towards the head), up; arrays in game axes. Plate 0 begins at s0 behind the head and they run back from there"""
    A, F, Q, C = SHAPE; V = []; K = []; I = []; nl, np_ = A.shape; idx = np.arange(nl*np_).reshape(nl, np_); quad = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1).reshape(-1, 4)
    for i in range(first, n):
        s = s0-i*PITCH; l = s-A.ravel(); p, t, u = at(l); b = np.cross(t, u); r = Q.ravel()*R*(1 if taper is None else taper(l)); f = F.ravel()
        V.append(p+u*(np.cos(f)*r)[:, None]+b*(np.sin(f)*r)[:, None]); K.append(C.reshape(-1, 3)*(1+.05*math.sin(i*2.4))); I.append(quad+(i-first)*nl*np_)
    o = mesh(name, np.concatenate(V), np.concatenate(I).tolist(), m); colours(o, np.concatenate(K)); fix(o); shade(o); o['layer'] = 'serpent'; return o
def frames(points, up=(0, 0, -1)):
    """a path from game points (n x 2 or n x 3), from the tail to the head; up is the side that shows"""
    p = np.asarray(points, float); p = np.concatenate([p, np.zeros((len(p), 1))], 1) if p.shape[1] == 2 else p
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); u = np.asarray(up, float)
    def at(s):
        s = np.asarray(s, float); g = lambda q: np.stack([np.interp(q, d, p[:, k]) for k in range(3)], 1)
        o = g(s); a = np.maximum(0, -s)[:, None]; b = np.maximum(0, s-d[-1])[:, None]; t = g(np.minimum(s+4, d[-1]))-g(np.maximum(s-4, 0)); l = np.linalg.norm(t, axis=1)[:, None]; t = t/np.maximum(l, 1e-6)
        t0 = (p[1]-p[0])/np.linalg.norm(p[1]-p[0]); t1 = (p[-1]-p[-2])/np.linalg.norm(p[-1]-p[-2]); t = np.where(a > 0, t0, t); t = np.where(b > 0, t1, t); o = o-t*a+t*b
        v = u-t*(t@u)[:, None]; v /= np.linalg.norm(v, axis=1)[:, None]; return o, t, v
    at.length = d[-1]; return at

def head(npz, m):
    """parent object of all the head's parts. Its own axes: x to the snout, y up, z to its left, lengths in game units"""
    Z = np.load(npz); e = bpy.data.objects.new('head', None); bpy.context.scene.collection.objects.link(e)
    def raw(name, v, f, mt, c=None):
        me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(v, float).tolist(), [], [tuple(dict.fromkeys(map(int, q))) for q in f]); me.update(); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(mt); o.parent = e
        if c is not None: colours(o, c)
        fix(o); shade(o); o['layer'] = 'serpent'; return o
    raw('skull', Z['head_v'], Z['head_f'], m, Z['head_c']); j = raw('jaw', Z['jaw_v'], Z['jaw_f'], m, Z['jaw_c'])
    teeth = mat('teeth', '#f4efe0', rough=.3); t = raw('teeth', Z['teeth_v'], Z['teeth_f'], teeth)
    if 'under_v' in Z: raw('under', Z['under_v'], Z['under_f'], teeth)
    dark = mat('mouth', '#2a0d0a', rough=.6); s = np.linspace(0, 1, 13)
    def ball_(c, r, mt, sc=(1, 1, 1), n=32, cap=1., ax=None):
        """a ball, or only the cap of it around the direction ax"""
        v = []; f = []; a = np.array(ax if ax is not None else (0, 1, 0), float); a /= np.linalg.norm(a); u = np.cross(a, (.3, .2, 1)); u /= np.linalg.norm(u); w = np.cross(a, u); k = n//2
        for i in range(k+1):
            q = i/k*math.pi*cap
            for l in range(n): g = l/n*2*math.pi; v.append(np.array(c)+r*(a*math.cos(q)+math.sin(q)*(u*math.cos(g)*1.0+w*math.sin(g)))*np.array(sc))
        f = [(i*n+l, i*n+(l+1) % n, (i+1)*n+(l+1) % n, (i+1)*n+l) for i in range(k) for l in range(n)]; return raw('ball', v, f, mt)
    ball_((18, -17, 0), 1, dark, (26, 5, 17)); white = mat('eye', '#f2c593', rough=.25, spec=.5); black = mat('pupil', '#0b0909', rough=.12, spec=.6); shine = mat('shine', '#ffffff', rough=.2, emit='#ffffff')
    for z in (1, -1) if 'blind' not in Z else ():
        E = Z['eye'] if 'eye' in Z else (21., -4., 22., 13.); c = np.array((E[0], E[1], z*E[2])); r = E[3]; a = np.array((.66, .20, z*.86)) if 'eye' not in Z else np.array((.50, .40, z*.78)); q = (1, 1.14 if 'eye' not in Z else 1.34, 1); ball_(c, r, white, q); ball_(c, r*1.03, black, q, 32, .18 if 'eye' not in Z else .205, a); g = a+np.array((.20, .22 if "eye" not in Z else .02, 0)); g /= np.linalg.norm(g); ball_(c+g*r*1.008, r*.16, shine, (1, 1, 1), 16)
    return e
def place(e, pos, fwd, up, scale=1.):
    """puts the head at a game position, looking along fwd with up on top"""
    f = Vector((fwd[0], fwd[2], -fwd[1])).normalized(); u = Vector((up[0], up[2], -up[1])); u = (u-f*u.dot(f)).normalized(); s = f.cross(u)
    e.matrix_world = Matrix.Translation(P(*pos)) @ Matrix((f, u, s)).transposed().to_4x4() @ Matrix.Scale(U*scale, 4)
