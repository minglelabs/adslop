"""Shared helpers for the art scripts. They run inside Blender:  blender -b --factory-startup -P tools/art/<script>.py -- <args>
Lengths are the game's units (the king game: the ad's frame is 650 x 813). x goes right, y goes DOWN, z goes INTO the picture.
Blender's own axes are x right, y away, z up, and one Blender unit is 100 game units, so everything passes through P()."""
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, Quaternion

U = .01
def P(x, y, z=0.): return Vector((x*U, z*U, -y*U))
def PA(a):
    a = np.asarray(a, float); return np.stack([a[:, 0]*U, a[:, 2]*U, -a[:, 1]*U], 1)
def lin(c):
    """'#rrggbb' or 0..255 triple -> linear rgba"""
    if isinstance(c, str): c = [int(c[i:i+2], 16) for i in (1, 3, 5)]
    v = np.asarray(c, float)/255.
    v = np.where(v <= .04045, v/12.92, ((v+.055)/1.055)**2.4)
    return (*v.tolist(), 1.)

# GPU=0 in the environment: render on the processor, with four cores left free. Slower, but a long render on the GPU has frozen the whole Mac
def reset(samples=64, gpu=os.environ.get('GPU') != '0'):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    p = bpy.context.preferences.addons['cycles'].preferences
    try: p.compute_device_type = 'METAL'; p.get_devices()
    except TypeError: gpu = False                # not a Mac: the processor does it
    for d in p.devices: d.use = d.type == 'METAL'
    try: p.kernel_optimization_level = 'OFF'   # a changed material must not cost minutes of kernel building
    except Exception as e: print('kernels', e)
    s.cycles.device = 'GPU' if gpu else 'CPU'
    if not gpu: s.render.threads_mode = 'FIXED'; s.render.threads = max(4, (os.cpu_count() or 8)-4)
    s.cycles.samples = samples; s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'
    try: s.cycles.denoising_use_gpu = gpu
    except Exception: pass
    s.cycles.max_bounces = 6; s.cycles.diffuse_bounces = 4; s.cycles.glossy_bounces = 3; s.cycles.transparent_max_bounces = 12
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.view_settings.view_transform = 'Standard'; s.view_settings.look = 'None'
    s.render.use_persistent_data = True
    s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True
    return s

def world(color='#ffffff', strength=.5, gloss=.12):
    """light from everywhere. Shiny things see only `gloss` of it, so colours stay deep and highlights come from the lamps"""
    t = bpy.context.scene.world.node_tree; n = t.nodes; n.clear(); b = n.new('ShaderNodeBackground'); o = n.new('ShaderNodeOutputWorld'); p = n.new('ShaderNodeLightPath'); m = n.new('ShaderNodeMapRange')
    b.inputs[0].default_value = lin(color); m.inputs[3].default_value = strength; m.inputs[4].default_value = strength*gloss
    t.links.new(p.outputs['Is Glossy Ray'], m.inputs[0]); t.links.new(m.outputs[0], b.inputs[1]); t.links.new(b.outputs[0], o.inputs[0])

def camera(cx, cy, w, h, dist, px):
    """looks straight at (cx, cy); a frame of w x h units at z 0, px pictures points per unit"""
    s = bpy.context.scene; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o)
    c.sensor_fit = 'VERTICAL'; c.angle = 2*math.atan(h/2/dist); c.clip_start = .1; c.clip_end = 400
    o.location = P(cx, cy, -dist); o.rotation_euler = (math.pi/2, 0, 0); s.camera = o
    s.render.resolution_x = round(w*px); s.render.resolution_y = round(h*px); s.render.resolution_percentage = 100
    return o

def area(x, y, z, w, h, power, color='#ffffff', to=(0, 0, 0), spread=math.pi):
    l = bpy.data.lights.new('area', 'AREA'); l.shape = 'RECTANGLE'; l.size = w*U; l.size_y = h*U; l.energy = power; l.color = lin(color)[:3]; l.spread = spread
    o = bpy.data.objects.new('area', l); bpy.context.scene.collection.objects.link(o); o.location = P(x, y, z)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = (P(*to)-o.location).to_track_quat('-Z', 'Y'); return o
def sun(dx, dy, dz, strength, angle=20, color='#ffffff'):
    """light travelling along (dx, dy, dz) in game axes"""
    l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.angle = math.radians(angle); l.color = lin(color)[:3]
    o = bpy.data.objects.new('sun', l); bpy.context.scene.collection.objects.link(o)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((dx, dz, -dy)).to_track_quat('-Z', 'Y'); return o

# ---- pictures
def image(name, rgb, srgb=True):
    """rgb: H x W x 3 or H x W, 0..1, first row on top"""
    a = np.asarray(rgb, np.float32)
    if a.ndim == 2: a = np.repeat(a[..., None], 3, 2)
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, float_buffer=not srgb)
    im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    out = np.ones((h, w, 4), np.float32); out[..., :3] = a[::-1]; im.pixels.foreach_set(out.ravel()); im.pack(); return im
def rng(seed): return np.random.default_rng(seed)
def noise2(h, w, cells, seed, octaves=1):
    """smooth noise that repeats at the edges, 0..1"""
    r = rng(seed); out = np.zeros((h, w)); amp = 1.; tot = 0
    for o in range(octaves):
        cy, cx = (cells if isinstance(cells, tuple) else (cells, cells)); cy <<= o; cx <<= o
        g = r.random((cy, cx)); y = np.arange(h)/h*cy; x = np.arange(w)/w*cx
        i = y.astype(int); j = x.astype(int); fy = y-i; fx = x-j; fy = fy*fy*(3-2*fy); fx = fx*fx*(3-2*fx)
        a = g[i % cy][:, j % cx]; b = g[i % cy][:, (j+1) % cx]; c = g[(i+1) % cy][:, j % cx]; d = g[(i+1) % cy][:, (j+1) % cx]
        out += amp*((a*(1-fx)+b*fx).T*(1-fy)+(c*(1-fx)+d*fx).T*fy).T; tot += amp; amp *= .5
    return out/tot

# ---- materials
def mat(name, color='#808080', rough=.5, metal=0., spec=.5, coat=0., sheen=0., sss=0., emit=None, bump=None, bump_h=.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(color); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .12
    if sheen: b.inputs['Sheen Weight'].default_value = sheen; b.inputs['Sheen Roughness'].default_value = .5
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (1., .35, .2); b.inputs['Subsurface Scale'].default_value = .03
    if emit: b.inputs['Emission Color'].default_value = lin(emit); b.inputs['Emission Strength'].default_value = 1.
    return m
def node(m, kind, **kw):
    n = m.node_tree.nodes.new(kind)
    for k, v in kw.items(): setattr(n, k, v)
    return n
def link(m, a, b): m.node_tree.links.new(a, b)
def bsdf(m): return m.node_tree.nodes['Principled BSDF']
def tiled(m, im, w, h, x0=0, y0=0, plane='xy', height=None, depth=.6):
    """paints a repeating picture w x h units on a material by position; plane says which two game axes it runs along"""
    g = node(m, 'ShaderNodeNewGeometry'); s = node(m, 'ShaderNodeSeparateXYZ'); link(m, g.outputs['Position'], s.inputs[0]); ax = {'x': 'X', 'y': 'Z', 'z': 'Y'}
    c = node(m, 'ShaderNodeCombineXYZ')
    for k, (n, size, off, sign) in enumerate(((plane[0], w, x0, 1), (plane[1], h, y0, -1 if plane[1] == 'y' else 1))):
        a = node(m, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = sign/(size*U); a.inputs[2].default_value = -off/size
        link(m, s.outputs[ax[n]], a.inputs[0])
        if k == 1:  # pictures run downwards
            f = node(m, 'ShaderNodeMath', operation='SUBTRACT'); f.inputs[0].default_value = 1; link(m, a.outputs[0], f.inputs[1]); a = f
        link(m, a.outputs[0], c.inputs[k])
    t = node(m, 'ShaderNodeTexImage', image=im, interpolation='Cubic'); link(m, c.outputs[0], t.inputs[0]); link(m, t.outputs[0], bsdf(m).inputs['Base Color'])
    if height is not None:
        q = node(m, 'ShaderNodeTexImage', image=height, interpolation='Cubic'); link(m, c.outputs[0], q.inputs[0])
        b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = 1; b.inputs['Distance'].default_value = depth*U; link(m, q.outputs[0], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal'])
    return t

# ---- meshes
def mesh(name, verts, faces, m=None, smooth=False, angle=None, uv=None):
    """verts in game units"""
    me = bpy.data.meshes.new(name); me.from_pydata(PA(verts).tolist(), [], [list(map(int, f)) for f in faces]); me.update()
    if uv is not None:
        l = me.uv_layers.new(); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth or angle: shade(o, angle)
    return o
def shade(o, angle=None):
    me = o.data; me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if angle:
        b = bmesh.new(); b.from_mesh(me)
        for e in b.edges:
            if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(angle): e.smooth = False
        b.to_mesh(me); b.free()
    me.update(); return o
def fix(o):
    """makes all faces look outward"""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return o
def bevel(o, w, seg=3, angle=35):
    m = o.modifiers.new('bevel', 'BEVEL'); m.width = w*U; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = math.radians(angle); m.harden_normals = False
    shade(o, 50); return o
def subsurf(o, n=2):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = m.render_levels = n; shade(o); return o
def box(x0, y0, z0, x1, y1, z1, m=None, bev=0, seg=3, name='box'):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    o = mesh(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m); fix(o)
    return bevel(o, bev, seg) if bev else o
def lathe(profile, m=None, seg=64, center=(0, 0, 0), axis='z', angle=40, name='lathe'):
    """profile: (radius, along) turned around an axis through center"""
    n = len(profile); v = []; f = []
    for i in range(seg):
        a = i/seg*2*math.pi; c, s = math.cos(a), math.sin(a)
        for r, t in profile:
            q = {'z': (r*c, r*s, t), 'y': (r*c, t, r*s), 'x': (t, r*c, r*s)}[axis]; v.append([q[k]+center[k] for k in range(3)])
    for i in range(seg):
        for k in range(n-1): a, b = i*n+k, ((i+1) % seg)*n+k; f.append((a, b, b+1, a+1))
    o = mesh(name, v, f, m)
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); shade(o, angle); return o
def ball(x, y, z, r, m=None, seg=48, sy=1, sz=1, name='ball'):
    n = seg//2; return lathe([(r*math.sin(i/n*math.pi), -r*sy*math.cos(i/n*math.pi)) for i in range(n+1)], m, seg, (x, y, z), 'y', None, name)
def tube(points, radius, m=None, seg=16, closed=False, name='tube', flat=1.):
    """a round tube through points; radius a number or one per point"""
    p = np.asarray(points, float); n = len(p); r = np.full(n, radius) if np.isscalar(radius) else np.asarray(radius, float)
    t = (np.roll(p, -1, 0)-np.roll(p, 1, 0)) if closed else np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-12
    up = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); a = np.cross(t[0], up); a /= np.linalg.norm(a); v = []
    for i in range(n):
        a = a-t[i]*np.dot(a, t[i]); a /= np.linalg.norm(a); b = np.cross(t[i], a)
        for k in range(seg): c = k/seg*2*math.pi; v.append(p[i]+r[i]*(a*math.cos(c)+b*math.sin(c)*flat))
    f = [(i*seg+k, i*seg+(k+1) % seg, ((i+1) % n)*seg+(k+1) % seg, ((i+1) % n)*seg+k) for i in range(n if closed else n-1) for k in range(seg)]
    if not closed: f += [tuple(range(seg))[::-1], tuple((n-1)*seg+k for k in range(seg))]
    o = mesh(name, v, f, m); fix(o); return shade(o, 60)
def spline(pts, n=8, closed=False):
    p = np.asarray(pts, float); k = len(p); o = []
    for i in range(k if closed else k-1):
        g = (lambda j: p[j % k]) if closed else (lambda j: p[max(0, min(k-1, j))]); a, b, c, d = g(i-1), g(i), g(i+1), g(i+2)
        for q in range(n): t = q/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    if not closed: o.append(p[-1])
    return np.array(o)

# ---- flat outlines with depth
def area2(p): p = np.asarray(p, float); q = np.roll(p, -1, 0); return float((p[:, 0]*q[:, 1]-q[:, 0]*p[:, 1]).sum()/2)
def clean(p, eps=.05):
    o = []
    for q in p:
        if not o or math.hypot(q[0]-o[-1][0], q[1]-o[-1][1]) > eps: o.append(tuple(q))
    if math.hypot(o[0][0]-o[-1][0], o[0][1]-o[-1][1]) <= eps: o.pop()
    return o
def offset(p, d, limit=2.):
    """moves a closed outline d units away from what it encloses"""
    p = np.asarray(p, float); s = 1 if area2(p) > 0 else -1; e = np.roll(p, -1, 0)-p; e /= np.linalg.norm(e, axis=1)[:, None]; n = np.stack([e[:, 1], -e[:, 0]], 1)*s
    a = np.roll(n, 1, 0); m = a+n; l = np.linalg.norm(m, axis=1)[:, None]; m = m/np.maximum(l, 1e-6); c = np.maximum((m*n).sum(1), 1/limit); return p+m*(d/c)[:, None]
def sheet(outer, holes, z, m, name='sheet'):
    """a flat face with holes, at depth z, looking at the camera"""
    from mathutils.geometry import tessellate_polygon
    loops = [[Vector((x, y, 0)) for x, y in l] for l in [outer]+list(holes)]; v = [(q.x, q.y, z) for l in loops for q in l]
    o = mesh(name, v, tessellate_polygon(loops), m)
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    for f in b.faces:
        if f.normal.y > 0: f.normal_flip()
    b.to_mesh(o.data); b.free(); return o
def sweep(outline, profile, m, air=True, angle=35, name='sweep'):
    """profile: (into the wall, depth) pairs carried along a closed outline. air: the outline encloses air, not wall"""
    p = clean(outline); n = len(p); v = []; k = len(profile)
    for d, z in profile: q = offset(p, d if air else -d); v += [(x, y, z) for x, y in q]
    f = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(k-1) for j in range(n)]
    if (area2(p) > 0) != air: f = [q[::-1] for q in f]
    o = mesh(name, v, f, m); return shade(o, angle)

def render(path, samples=None, transparent=False, fmt='PNG', alpha=True):
    s = bpy.context.scene; s.render.film_transparent = transparent
    if samples: s.cycles.samples = samples
    s.render.image_settings.file_format = fmt; s.render.image_settings.color_mode = 'RGBA' if transparent and alpha else 'RGB'
    s.render.filepath = path; bpy.ops.render.render(write_still=True)
def args(): return sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
