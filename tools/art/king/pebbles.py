"""The pebbles: 64 different river stones. pile() lays the game's own stones in the scene; sprites() renders each one alone."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *
import json
N = 64; ZS = 50.7                       # how far behind the wall's face they lie
def shape(i):
    """a smooth, slightly flat and uneven stone of radius 1, already turned"""
    r = rng(100+i); me = bpy.data.meshes.new('peb'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1)
    n = 9; a0 = r.uniform(0, 2*math.pi); k = []; h = []                   # a few soft planes cut the ball, so it is a stone and not an egg
    for j in range(n):
        q = a0+j*2*math.pi/n+r.uniform(-.25, .25); t = r.uniform(-.15, .55); k.append([math.cos(q)*math.cos(t), -math.sin(t), math.sin(q)*math.cos(t)]); h.append(r.uniform(.76, 1.02))
    k.append([r.uniform(-.2, .2), -1, r.uniform(-.2, .2)]); h.append(r.uniform(.78, .95)); k = np.array(k); k /= np.linalg.norm(k, axis=1)[:, None]; h = np.array(h)
    ax = np.array([r.uniform(1.04, 1.26), .8, r.uniform(.84, .98)]); a = r.uniform(0, math.pi)
    for v in b.verts:
        p = np.array(v.co); d = np.maximum(p@k.T, 1e-3); e = h/d; m = (np.sum(e**-7.)+1.02**-7.)**(-1/7.); x, y, z = p*m*ax
        v.co = (x*math.cos(a)-z*math.sin(a), y, x*math.sin(a)+z*math.cos(a))
    b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); return me
def stone_mat(i, glow=0.):
    r = rng(900+i); g = r.choice([r.uniform(200, 224), r.uniform(160, 192), r.uniform(120, 150)], p=[.34, .38, .28]); t = r.uniform(-3, 3)
    m = mat('peb%d' % i, (g+t, g, g-t+3), rough=.5, spec=.4)
    x = node(m, 'ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 1.5; x.inputs['Detail'].default_value = 5; c = node(m, 'ShaderNodeTexCoord'); link(m, c.outputs['Object'], x.inputs['Vector'])
    b = node(m, 'ShaderNodeBump'); b.inputs['Strength'].default_value = .25; b.inputs['Distance'].default_value = .08; link(m, x.outputs['Fac'], b.inputs['Height']); link(m, b.outputs[0], bsdf(m).inputs['Normal'])
    k = node(m, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); k.inputs[0].default_value = 1; q = node(m, 'ShaderNodeMapRange'); q.inputs[3].default_value = .78; q.inputs[4].default_value = 1.18
    link(m, x.outputs['Fac'], q.inputs[0]); k.inputs[6].default_value = bsdf(m).inputs['Base Color'].default_value; cc = node(m, 'ShaderNodeCombineColor'); [link(m, q.outputs[0], cc.inputs[j]) for j in range(3)]
    link(m, cc.outputs[0], k.inputs[7]); link(m, k.outputs[2], bsdf(m).inputs['Base Color'])
    if glow: link(m, k.outputs[2], bsdf(m).inputs['Emission Color']); bsdf(m).inputs['Emission Strength'].default_value = glow
    return m
def shapes(glow=0.):
    L = []
    for i in range(N): me = shape(i); me.materials.append(stone_mat(i, glow)); L.append(me)
    return L
def put(me, x, y, z, r, sc=1.12):
    o = bpy.data.objects.new('stone', me); bpy.context.scene.collection.objects.link(o); o.location = P(x, y, z); o.scale = (r*sc*U,)*3; o['layer'] = 'stones'; return o
def pile(path, L, back=True):
    """the settled stones; rules' places are already as seen, so they are pushed out to where they lie in depth"""
    J = json.load(open(path)); k = 1/.957; o = []
    for x, y, r, i in J['stones']: o.append(put(L[i % N], CX+(x-CX)*k, CY+(y-CY)*k, ZS+((i*37) % 11-5)*.5, r*k))
    if back:                            # a second, looser layer behind, so no hole shows
        for x, y, r, i in J['stones']: o.append(put(L[(i*7+3) % N], CX+(x-CX)*k+r*.8, CY+(y-CY)*k+r*.5, ZS+13, r*k*1.05))
    return J, o

def sprites(path, cell=64, cols=8):
    """every stone alone on a clear ground; a black ring nobody sees darkens its rim as its neighbours would"""
    s = reset(128); L = shapes(); g = 3.0; black = mat('black', '#050505', rough=1, spec=0)
    for i, me in enumerate(L):
        x, y = (i % cols+.5)*g, (i//cols+.5)*g; o = bpy.data.objects.new('s', me); s.collection.objects.link(o); o.location = (x, 0, -y)
        t = lathe([(1.36, .5), (1.36, -.35), (1.62, -.35), (1.62, .5)], black, 40, (x/U, y/U, 0)); 
        for v in t.data.vertices: v.co = (x+(v.co.x-x)/U, v.co.y/U, -y+(v.co.z+y)/U)
        t.visible_camera = False; b = box(0, 0, 0, 1, 1, 1, black); 
        for v, c in zip(b.data.vertices, [(p, q, r) for p in (-1.5, 1.5) for r in (1.5, -1.5) for q in (.75, .8)]): v.co = (x+c[0], c[1], -y+c[2])
        b.visible_camera = False
    world('#eef2ff', .40, .5); sun(.55, .74, .75, 3.6, 24, '#fffaf4')
    c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); c.type = 'ORTHO'; n = (N+cols-1)//cols
    c.ortho_scale = g*max(cols, n); o.location = (g*cols/2, -20, -g*n/2); o.rotation_euler = (math.pi/2, 0, 0); s.camera = o; s.render.resolution_x = cell*cols; s.render.resolution_y = cell*n
    render(path, transparent=True)
if __name__ == '__main__' and args() and args()[0] == 'sprites': sprites(args()[1])
