"""Shared parts of the cannon game's art scripts (they run inside Blender). Lengths and axes are the game's own: x right, y UP, z towards the player; one Blender unit is one game unit.
Blender's axes are x right, y away, z up, so every place passes through V()."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, bmesh, math, json
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion
from lib import mat, lin, reset, world, node, link, bsdf, image, noise2, rng, spline, render, args, shade, fix
DETAIL = 1.          # the exporter turns this down: fewer sides on everything round
def sides(n, lo=6): return max(lo, int(round(n*DETAIL)))
C = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); CI = C.inverted()
def V(p): return Vector((p[0], -p[2], p[1]))
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def R(ax, deg): return Matrix.Rotation(math.radians(deg), 4, ax.upper())
def S(x, y=None, z=None): y = x if y is None else y; z = x if z is None else z; return Matrix.Diagonal((x, y, z, 1))
def bone(name='bone', parent=None):
    o = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(o); o.parent = parent; return o
def place(o, M): o.matrix_basis = C@M@CI
def mesh(v, f, m=None, par=None, M=None, smooth=None, name='m', uv=None):
    """v in game units. M places it inside its parent; smooth = the angle up to which edges are rounded"""
    v = np.asarray(v, float); me = bpy.data.meshes.new(name); me.from_pydata(np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], [list(map(int, q)) for q in f]); me.update()
    if uv is not None: l = me.uv_layers.new(); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    fix(o); o.parent = par
    if M is not None: place(o, M)
    if smooth: shade(o, smooth)
    return o
def bevel(o, w, seg=3, angle=30):
    seg = seg if DETAIL > .9 else max(1, seg-1); m = o.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); shade(o, 50); return o
def sub(o, n=2): m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = n; shade(o); return o
def solid(o, t, off=0.): m = o.modifiers.new('solid', 'SOLIDIFY'); m.thickness = t; m.offset = off; return o
def box(w, h, d, m=None, par=None, M=None, bev=0., seg=3, taper=1.):
    """centred on its own middle; taper narrows the top"""
    v = [(sx*w/2*(taper if sy > 0 else 1), sy*h/2, sz*d/2*(taper if sy > 0 else 1)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    o = mesh(v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, par, M); return bevel(o, bev, seg) if bev else o
def lathe(prof, m=None, par=None, M=None, seg=40, smooth=40, name='lathe', sweep=360, wave=None):
    """prof: (radius, height) turned around y. wave(a, t, r) may change the radius"""
    seg = sides(seg); n = len(prof); full = sweep >= 360; k = seg if full else seg+1; v = []; f = []
    for i in range(k):
        a = math.radians(sweep)*i/seg-(0 if full else math.radians(sweep)/2)
        for j, (r, y) in enumerate(prof): r = wave(a, j/(n-1), r) if wave else r; v.append((r*math.sin(a), y, r*math.cos(a)))
    for i in range(seg):
        for j in range(n-1): a, b = i*n+j, ((i+1) % k)*n+j; f.append((a, b, b+1, a+1))
    o = mesh(v, f, m, par, M, None, name); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); shade(o, smooth); return o
def ball(r, m=None, par=None, M=None, seg=28, cut=0.): n = max(4, sides(seg)//2); return lathe([(r*math.sin(math.pi*(1-cut)*i/n), r*math.cos(math.pi*(1-cut)*i/n)) for i in range(n+1)], m, par, M, seg, 60, 'ball')
def cyl(r0, r1, h, m=None, par=None, M=None, seg=32, bev=0.):
    """r0 at the bottom (y 0), r1 at the top (y h), rounded edges"""
    b = min(bev, h*.45, r0*.5 if r0 else h, r1*.5 if r1 else h); p = [(0, 0), (r0-b, 0), (r0-b*.3, b*.3), (r0, b), (r1, h-b), (r1-b*.3, h-b*.3), (r1-b, h), (0, h)] if b else [(0, 0), (r0, 0), (r1, h), (0, h)]
    return lathe(p, m, par, M, seg, 40 if b else 35, 'cyl')
def spike(r, h, m=None, par=None, M=None, seg=20): return lathe([(0, 0), (r, 0), (r*.94, h*.07), (r*.55, h*.5), (r*.12, h*.95), (0, h)], m, par, M, seg, 50, 'spike')
def torus(R_, r, m=None, par=None, M=None, seg=48, k=12): k = sides(k, 5); return lathe([(R_+r*math.cos(i/k*2*math.pi), r*math.sin(i/k*2*math.pi)) for i in range(k+1)], m, par, M, seg, 180, 'torus')
def tube(pts, rad, m=None, par=None, M=None, seg=14, flat=1., closed=False):
    seg = sides(seg, 5); p = np.asarray(pts, float); n = len(p); r = np.full(n, rad) if np.isscalar(rad) else np.asarray(rad, float); t = (np.roll(p, -1, 0)-np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12
    up = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); a = np.cross(t[0], up); a /= np.linalg.norm(a); v = []
    for i in range(n):
        a = a-t[i]*np.dot(a, t[i]); a /= np.linalg.norm(a); b = np.cross(t[i], a); v += [p[i]+r[i]*(a*math.cos(k/seg*2*math.pi)+b*math.sin(k/seg*2*math.pi)*flat) for k in range(seg)]
    f = [(i*seg+k, i*seg+(k+1) % seg, ((i+1) % n)*seg+(k+1) % seg, ((i+1) % n)*seg+k) for i in range(n if closed else n-1) for k in range(seg)]
    if not closed: f += [tuple(range(seg))[::-1], tuple((n-1)*seg+k for k in range(seg))]
    return mesh(v, f, m, par, M, 60, 'tube')
def limb(a, b, ra, rb, m=None, par=None, M=None, seg=16):
    """a round bar with round ends"""
    a, b = np.array(a, float), np.array(b, float); d = b-a; l = np.linalg.norm(d); d /= l; e = [0, .3, .65, .9]; k = [(-ra*math.cos(q*math.pi/2), ra*math.sin(q*math.pi/2)) for q in e]+[(0, ra), (l, rb)]+[(l+rb*math.sin((1-q)*math.pi/2), rb*math.cos((1-q)*math.pi/2)) for q in e[::-1]]
    return tube([a+d*t for t, _ in k], [max(r, 1e-4) for _, r in k], m, par, M, seg)
def slab(outline, h, m=None, par=None, M=None, bev=0., seg=3):
    """an outline in x, y made h thick along z"""
    n = len(outline); v = [(x, y, z) for z in (-h/2, h/2) for x, y in outline]; f = [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)]
    o = mesh(v, f, m, par, M); return bevel(o, bev, seg) if bev else o
# ---- light and camera
def sun(d, strength, angle=6, color='#ffffff'):
    """light travelling along d (game axes)"""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.angle = math.radians(angle); l.color = lin(color)[:3]; o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = V(d).to_track_quat('-Z', 'Y'); return o
def look(cam, at, frm, up=(0, 1, 0)):
    f = (Vector(at)-Vector(frm)).normalized(); r = f.cross(Vector(up)).normalized(); u = r.cross(f); M = Matrix((r, u, -f)).transposed().to_4x4(); M.translation = Vector(frm); cam.matrix_world = C@M
def ortho(tilt, w, h, px, at=(0, 0, 0), dist=60, yaw=0):
    """a camera without perspective, tilt degrees down from the horizon, a frame of w x h units around `at`"""
    s = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); c.type = 'ORTHO'; c.sensor_fit = 'HORIZONTAL'; c.ortho_scale = w; c.clip_end = 400; t, y = math.radians(tilt), math.radians(yaw)
    look(o, at, (at[0]+dist*math.cos(t)*math.sin(y), at[1]+dist*math.sin(t), at[2]+dist*math.cos(t)*math.cos(y))); s.camera = o; s.render.resolution_x = round(w*px); s.render.resolution_y = round(h*px); s.render.resolution_percentage = 100; return o
def catcher(y=0., size=200., color='#cdb48f'):
    o = mesh([(-size, y, -size), (size, y, -size), (size, y, size), (-size, y, size)], [(0, 3, 2, 1)], mat('ground', color, .9)); o.is_shadow_catcher = True; return o
def steel(name='steel', c='#cfd6e2', rough=.32): return mat(name, c, rough, .82, .5)
def studio(sky='#dfe8ff', strength=.72):
    """an even sky for lighting; shiny things see a bright sky overhead, a white band at the horizon and dark warm ground, which is what makes steel look like steel"""
    t = bpy.context.scene.world.node_tree; n = t.nodes; n.clear(); L = t.links.new; out = n.new('ShaderNodeOutputWorld'); p = n.new('ShaderNodeLightPath'); a = n.new('ShaderNodeBackground'); b = n.new('ShaderNodeBackground'); m = n.new('ShaderNodeMixShader'); a.inputs[0].default_value = lin(sky); a.inputs[1].default_value = strength
    c = n.new('ShaderNodeTexCoord'); x = n.new('ShaderNodeSeparateXYZ'); r = n.new('ShaderNodeValToRGB'); L(c.outputs['Generated'], x.inputs[0]); q = n.new('ShaderNodeMapRange'); q.inputs[1].default_value = -1; q.inputs[2].default_value = 1; L(x.outputs[2], q.inputs[0]); L(q.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].position = 0; e[0].color = lin('#5a4a3c'); e[1].position = 1; e[1].color = lin('#eaf2ff')
    for pos, col in ((.44, '#4a4048'), (.50, '#8c93a8'), (.56, '#ffffff'), (.66, '#cfe0ff'), (.80, '#7f9fd8'), (.92, '#ffffff')): z = e.new(pos); z.color = lin(col)
    L(r.outputs[0], b.inputs[0]); b.inputs[1].default_value = .95; L(p.outputs['Is Glossy Ray'], m.inputs[0]); L(a.outputs[0], m.inputs[1]); L(b.outputs[0], m.inputs[2]); L(m.outputs[0], out.inputs[0])
