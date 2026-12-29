"""The 3D shots of the promo.  blender -b -P scene.py -- <folder> <shot> [first last | still frame]
shots (their seconds are in times.json): feed (the phone comes in, the glove swipes and taps, the camera goes into the screen), wall (28 screens), end (behind the last words), farm (one picture: the other game), glove (one picture)"""
import bpy, sys, os, math, json, numpy as np
from mathutils import Vector
D, SHOT, *REST = sys.argv[sys.argv.index('--')+1:]; ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); FPS = 30; M = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/times.json'))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
lin = lambda h: tuple(((c/12.92) if c <= .04045 else ((c+.055)/1.055)**2.4) for c in (int(h[i:i+2], 16)/255 for i in (1, 3, 5)))+(1,)
YEL = '#f7cf52'

# render settings
S.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type != 'CPU'
c = S.cycles; c.device = 'GPU'; c.samples = 40; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.caustics_reflective = c.caustics_refractive = False
S.render.use_persistent_data = True
S.render.resolution_x, S.render.resolution_y, S.render.fps = 1080, 1920, FPS; S.view_settings.view_transform = 'Standard'; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 96

def mat(name, color, rough=.5, metal=0, coat=0, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(color); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04; b.inputs['Specular IOR Level'].default_value = spec; return m
def obj(name, mesh, m=None, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, mesh); S.collection.objects.link(o); o.location = loc; o.parent = parent
    if m: mesh.materials.append(m)
    return o
def outline(w, h, r, n=14):
    P = []
    for cx, cy, a in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n+1): t = math.radians(a+90*i/n); P.append((cx+r*math.cos(t), cy+r*math.sin(t)))
    return P
def slab(w, h, d, r, bevel):
    """a rounded plate, its front face at z=0"""
    import bmesh
    P = outline(w, h, r); b = bmesh.new(); f = b.faces.new([b.verts.new((x, y, -d)) for x, y in P]); g = bmesh.ops.extrude_face_region(b, geom=[f]); bmesh.ops.translate(b, verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)], vec=(0, 0, d)); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    e = [e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z) < 1e-6]; bmesh.ops.bevel(b, geom=e, offset=bevel, segments=5, profile=.5, affect='EDGES'); m = bpy.data.meshes.new('slab'); b.to_mesh(m); b.free()
    for q in m.polygons: q.use_smooth = True
    return m
def pane(w, h, r, uv=(0, 0, 1, 1)):
    P = outline(w, h, r); m = bpy.data.meshes.new('pane'); m.from_pydata([(x, y, 0) for x, y in P], [], [list(range(len(P)))]); u = m.uv_layers.new()
    for l in m.loops: x, y = P[l.vertex_index]; u.data[l.index].uv = (uv[0]+(x/w+.5)*(uv[2]-uv[0]), uv[1]+(y/h+.5)*(uv[3]-uv[1]))
    return m
def screen(folder, first, count, shine=.35):
    """light from a row of pictures under a thin glass"""
    im = bpy.data.images.load(f'{D}/{folder}/{first:04d}.jpg'); im.source = 'SEQUENCE'; m = bpy.data.materials.new('screen'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    t = N.new('ShaderNodeTexImage'); t.image = im; t.interpolation = 'Cubic'; t.image_user.frame_duration = count; t.image_user.frame_start = 0; t.image_user.frame_offset = first-1; t.image_user.use_auto_refresh = True
    e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .06; f = N.new('ShaderNodeFresnel'); f.inputs['IOR'].default_value = 1.35; k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = shine; x = N.new('ShaderNodeMixShader'); o = N.new('ShaderNodeOutputMaterial')
    L.new(t.outputs['Color'], e.inputs['Color']); L.new(f.outputs[0], k.inputs[0]); L.new(k.outputs[0], x.inputs[0]); L.new(e.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs['Surface']); return m
def light(loc, at, size, power, color='#ffffff', shape=None):
    l = bpy.data.lights.new('l', 'AREA'); l.energy = power; l.shape = 'RECTANGLE'; l.size, l.size_y = size; l.color = lin(color)[:3]; o = obj('light', l, loc=loc); o.rotation_euler = (Vector(at)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def world(color, s):
    w = S.world = bpy.data.worlds.new('w'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = lin(color); b.inputs[1].default_value = s
def camera(fov=28):
    k = bpy.data.cameras.new('c'); k.sensor_fit = 'VERTICAL'; k.angle = math.radians(fov); k.clip_end = 500; S.camera = obj('cam', k); return S.camera
def glove(scale=1.12):
    b = open(ROOT+'/site/assets/wool/hand.bin', 'rb').read(); h = json.loads(b[:512]); n = h['v']; o = 512; v = np.frombuffer(b, np.int16, n*4, o).reshape(n, 4)[:, :3]/8192; o += n*8; o += n*4; c = np.frombuffer(b, np.uint8, n*4, o).reshape(n, 4)[:, :3]/255; o += n*4+n*4; t = np.frombuffer(b, np.uint16, h['i'], o)
    a, k = h['parts'][0]; t = t[a:a+k].reshape(-1, 3).astype(int); top = t.max()+1; m = bpy.data.meshes.new('glove'); m.from_pydata((v[:top]*scale).tolist(), [], t.tolist())
    for q in m.polygons: q.use_smooth = True
    q = m.color_attributes.new('C', 'FLOAT_COLOR', 'POINT')
    for i in range(top): r = c[i]; q.data[i].color = (*[((x/12.92) if x <= .04045 else ((x+.055)/1.055)**2.4) for x in r*.9], 1)
    M = mat('glove', '#ffffff', .8, spec=.15); at = M.node_tree.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'C'; M.node_tree.links.new(at.outputs[0], M.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
    return obj('glove', m, M)
SH = 8+100/1080*3.9   # the screen with its status bar
def phone(m):
    e = bpy.data.objects.new('phone', None); S.collection.objects.link(e); steel = mat('steel', '#2a2d36', .28, 1); black = mat('black', '#050608', .12, 0, 1)
    obj('body', slab(4.22, SH+.32, .44, .56, .085), steel, e, (0, 0, -.012)); obj('face', slab(4.10, SH+.20, .05, .50, .02), black, e, (0, 0, .002)); obj('glass', pane(3.9, SH, .40), m, e, (0, 0, .006)); obj('eye', pane(.17, .17, .084), mat('eye', '#000000', .1), e, (0, SH/2-.19, .009))
    for y, l in ((1.5, .55), (.75, .95)): obj('key', slab(.09, l, .16, .04, .015), steel, e, (2.115, y, -.15))
    return e
def bake(o, T, F):
    """where a thing is and how it is turned at every frame"""
    for f, t in T:
        l, r = F(t); o.location = l; o.rotation_euler = r; o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
clamp = lambda x: max(0, min(1, x)); smooth = lambda x: (lambda c: c*c*(3-2*c))(clamp(x)); ease = lambda x: 1-(1-clamp(x))**3
def soft(x): c = clamp(x); return c**3*(c*(6*c-15)+10)
def spring(x, z=.32, w=9): return 0 if x < 0 else 1-math.exp(-z*w*x*1.6)*math.cos(w*x)
kick = lambda x, w=22, z=7: 0 if x < 0 else math.exp(-z*x)*math.sin(w*x)
lerp = lambda a, b, x: a+(b-a)*x; mix = lambda a, b, x: [lerp(p, q, x) for p, q in zip(a, b)]
def room(z=-3.2, k=1):
    """a yellow wall and three soft lights; k makes the lights larger for a larger thing"""
    m = bpy.data.meshes.new('back'); m.from_pydata([(-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)], [], [(0, 1, 2, 3)]); obj('back', m, mat('yellow', YEL, .9, spec=.1), loc=(0, 0, z)); world('#fff6dd', .62)
    for at, to, size, w in (((-9, 11, 13), (0, 0, 0), (9, 9), 1500), ((12, 2, 9), (0, 0, 0), (3, 14), 420), ((-13, -4, 5), (0, -1, 0), (2, 12), 260)): light([v*k for v in at], to, [v*k for v in size], w*k*k)
def go(T, blur=True):
    a, b = T[0][0], T[-1][0]; S.render.use_motion_blur = blur; S.render.motion_blur_shutter = .45; os.makedirs(f'{D}/r_{SHOT}', exist_ok=True); S.render.filepath = f'{D}/r_{SHOT}/'; S.frame_start, S.frame_end = a, b
    if REST and REST[0] == 'still':
        S.render.resolution_percentage = 50
        for f in map(int, REST[1:]): S.frame_set(f); S.render.filepath = f'{D}/still_{SHOT}_{f:04d}.jpg'; bpy.ops.render.render(write_still=True)
        return
    if REST: S.frame_start, S.frame_end = map(int, REST[:2])
    S.render.use_overwrite = False; bpy.ops.render.render(animation=True)

if SHOT == 'feed':
    T0, SW, TAP, IN = M['phone'], M['swipes'], M['tap'], M['zoom']; N = round((M['game']-T0)*FPS); T = [(i, T0+i/FPS) for i in range(N)]; room(); ph = phone(screen('screen', 0, N+60)); gl = glove(); cam = camera()
    yc = -100/1080*3.9/2   # the middle of the page below the status bar
    def P(t):
        a = spring(t-T0, .34, 7.5); k = soft((t-IN)/1.25); y = lerp(-13, 0, min(a, 1.15)); f = 1-k
        rx = lerp(-.9, -.055, a)*f+f*.02*math.sin(t*1.3)+sum(.10*kick(t-s-.02, 13, 6) for s in SW)*f-.075*kick(t-TAP, 20, 9); ry = lerp(2.4, .20, a)*f+f*(.10*math.sin((t-T0-.4)*.8)); rz = lerp(.5, -.045, a)*f
        return (0, y, -.35*kick(t-TAP, 20, 9)), (rx, ry-.12*f, rz)
    def H(t):
        away = (4.2, -8.2, 3.0); pts = []
        A = lambda s: ((.95, -1.9, .16), (.72, 2.0, .16)); X = list(away); r = 0
        for i, s in enumerate(SW):
            a, b = A(s); back = SW[i-1]+.34 if i else T0+.7
            if t < s-.03 and (i == 0 or t > SW[i-1]+.34):
                rest = (4.1, -1.6, 1.5); k = smooth((t-back)/.34) if i else 0; q = soft((t-s+.43)/.40); X = mix(mix((.72, 2.0, .16), rest, k) if i else away, a, q); X[2] += .8*math.sin(math.pi*q); r = .25*k*(1-q)   # beside the phone between two swipes, so that the screen can be read
            elif s-.03 <= t <= s+.34: X = mix(a, b, ease((t-s+.03)/.37)); r = -.10*ease((t-s)/.3)
        btn = (.35, 4+yc-6.98, .15)
        if t > SW[2]+.34:
            k = soft((t-SW[2]-.34)/.62); X = mix((.72, 2.0, .16), (1.5, btn[1]-.5, 1.2), k); X[2] += .8*math.sin(math.pi*k)
            d = smooth((t-TAP+.22)/.2)-smooth((t-TAP-.06)/.16); X = mix(X, btn, clamp(d)); X[2] += .10*math.sin(t*5)*(1-clamp(d))*k; r = -.12*clamp(d)
            q = soft((t-TAP-.12)/.55); X = mix(X, (5.5, -9.5, 6), q)
        return X, (-.42+r*.4, .30, .10+r)
    bake(ph, T, P); bake(gl, T, H); gl.parent = None
    FH = 11.9; far = FH/2/math.tan(math.radians(14)); W = 3.9*1920/1080; near = W/2/math.tan(math.radians(14))
    def C(t): k = soft((t-IN)/1.5); return (0, lerp(1.32, -SH/2+W/2, k), lerp(far-.6*smooth((t-T0-.5)/5), near+.006, k)), (0, 0, 0)
    bake(cam, T, C); go(T)

if SHOT == 'wall':
    N = round((M['end']-M['wall'])*FPS); T = [(i, i/FPS) for i in range(N)]; room(-2.4, 3); m = screen('sheet', 0, N, .25); cam = camera(30); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); n = 0; dark = mat('case', '#0b0d13', .25, 0, 1)
    for i, k in enumerate((5, 5, 4, 4, 5, 5)):
        col = bpy.data.objects.new('col', None); S.collection.objects.link(col); x = (i-2.5)*4.62; s = 1 if i % 2 else -1; bake(col, T, lambda t, x=x, s=s: ((x, s*lerp(3.6, 0, ease(t/1.5))+s*.12*(t-1.5), 0), (0, 0, 0)))
        for j in range(k):
            u, v = n % 6/6, 1-(n//6+1)/5; y = ((k-1)/2-j)*8.62; obj('case', slab(4.16, 8.26, .4, .5, .08), dark, col, (0, y, 0)); obj('pane', pane(3.9, 8.0, .38, (u+.0012, v+.0008, u+1/6-.0012, v+.2-.0008)), m, col, (0, y, .006)); n += 1
    big = 48.5/2/math.tan(math.radians(15)); small = 9.4/2/math.tan(math.radians(15))
    def C(t): k = ease(t/1.25); a = (1-k); return (lerp(-2.31, 0, soft(t/1.0)), lerp(4.31, 0, soft(t/1.0)), lerp(small, big, k)+.9*t), (0, 0, .16*a-.0*t)
    bake(cam, T, C); go(T)

if SHOT == 'end':
    N = round((M['len']-M['end'])*FPS); T = [(i, i/FPS) for i in range(N)]; room(-4); ph = phone(screen('screen', 24, N)); cam = camera()
    def P(t): a = spring(t/1.05, .36, 7); return (lerp(3, .0, min(a, 1.2)), lerp(-15, -3.05, a), 0), (lerp(-1, -.30, a)+.012*math.sin(t*1.6), lerp(-1.6, -.42, a)+.05*math.sin(t*1.1), lerp(.6, .13, a))
    bake(ph, T, P); far = 11.0/2/math.tan(math.radians(14)); bake(cam, T, lambda t: ((0, 0, far-.25*t), (0, 0, 0))); go(T)

if SHOT == 'farm':
    # the game nobody asked for: a small beige base seen from above at an angle, everything waiting
    import random, bmesh
    random.seed(5); S.render.resolution_y = 2100; world('#dfe8f2', .7); light((-14, 9, 22), (0, 0, 0), (6, 6), 5200, '#fff1d8')
    M = {k: mat(k, c, .9, spec=.1) for k, c in dict(grass='#9db36a', dirt='#c2a87c', path='#d6c39c', wood='#a5794d', dark='#6f5236', roof='#9c5a45', stone='#a9a79f', wheat='#d8b45a', leaf='#6f9150', leaf2='#7fa05a', cloth='#cbbf9f', blue='#7d93ad').items()}
    def box(x, y, z, w, d, h, m, r=0, b=.03):
        q = bmesh.new(); bmesh.ops.create_cube(q, size=1); bmesh.ops.scale(q, vec=(w, d, h), verts=q.verts); bmesh.ops.bevel(q, geom=q.edges[:], offset=min(b, w/4, d/4, h/4), segments=2, affect='EDGES'); k = bpy.data.meshes.new('box'); q.to_mesh(k); q.free(); o = obj('box', k, M[m], loc=(x, y, z+h/2)); o.rotation_euler[2] = r; return o
    def cone(x, y, z, r1, r2, h, m, n=8, turn=0):
        q = bmesh.new(); bmesh.ops.create_cone(q, cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h); k = bpy.data.meshes.new('cone'); q.to_mesh(k); q.free(); o = obj('cone', k, M[m], loc=(x, y, z+h/2)); o.rotation_euler[2] = turn; return o
    def roof(x, y, z, w, d, h, m):
        k = bpy.data.meshes.new('roof'); a, b = w/2, d/2; k.from_pydata([(-a, -b, 0), (a, -b, 0), (a, b, 0), (-a, b, 0), (0, -b, h), (0, b, h)], [], [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)]); obj('roof', k, M[m], loc=(x, y, z))
    def house(x, y, w=1.5, d=1.8, h=1, m='wood', r='roof'): box(x, y, 0, w+.5, d+.5, .08, 'dirt'); box(x, y, .08, w, d, h, m); roof(x, y, .08+h, w+.3, d+.3, w*.5, r); box(x-w/2, y-.1, .08, .06, .4, .6, 'dark')
    box(0, 0, -.5, 60, 60, .5, 'grass')
    for k in range(-14, 15, 7): box(k+1.2, 0, 0, .9, 60, .03, 'path'); box(0, k-1.0, 0, 60, .9, .032, 'path')
    house(-1.6, 1.8, 2.3, 2.8, 1.5); cone(.0+.2, 3.6, 0, .55, .55, 2.4, 'stone', 20); cone(.2, 3.6, 2.4, .62, .05, .5, 'roof', 20)
    for x, y in ((4.4, 1.6), (4.2, 4.6), (-5.4, 4.2)): house(x, y)
    for x, y in ((-2, -3.4), (4.4, -4), (-1.6, -9.6), (5, -10.2), (-8, -3.6), (10, 2.6), (3.4, 9.2), (-3.4, 9.6)):
        box(x, y, 0, 3.4, 2.8, .10, 'dirt')
        for i in range(7):
            for j in range(9): box(x-1.4+i*.47, y-1.15+j*.29, .1, .10, .10, .28+random.random()*.18, 'wheat', b=.01)
    for x, y in ((-6, -.2), (9.2, -4), (-1.8, 6.4)): cone(x, y, 0, 1.0, .06, 1.3, 'cloth', 6)
    for i in range(170):
        x, y = random.uniform(-17, 17), random.uniform(-20, 20)
        if min(abs((x-1.2) % 7), 7-abs((x-1.2) % 7)) > 2.7 and min(abs((y+1) % 7), 7-abs((y+1) % 7)) > 2.4 or max(abs(x), abs(y)) > 13: s = random.uniform(.7, 1.2); cone(x, y, 0, .10*s, .08*s, .4*s, 'dark', 6); cone(x, y, .3*s, .55*s, .02, 1.1*s, random.choice(('leaf', 'leaf2')), 7)
    for i in range(26): box(random.uniform(-9, 9), random.uniform(-12, 12), 0, .4, .3, .25, 'stone', random.random()*3)
    k = bpy.data.cameras.new('c'); k.type = 'ORTHO'; k.sensor_fit = 'VERTICAL'; k.ortho_scale = 21; S.camera = obj('cam', k, loc=(-22, -22, 25)); S.camera.rotation_euler = (Vector((0, 0, 0))-S.camera.location).to_track_quat('-Z', 'Y').to_euler(); c.samples = 64; S.render.filepath = D+'/farm.jpg'; bpy.ops.render.render(write_still=True)

if SHOT == 'glove':
    S.render.film_transparent = True; S.render.resolution_x = S.render.resolution_y = 700; S.render.image_settings.file_format = 'PNG'; S.render.image_settings.color_mode = 'RGBA'; world('#ffffff', .75); light((-6, 8, 9), (1, -1, 0), (5, 5), 700); g = glove(1); g.rotation_euler = (-.3, .25, .06); cam = camera(20); cam.location = (1.15, -1.05, 11); S.render.filepath = D+'/glove.png'; bpy.ops.render.render(write_still=True)
