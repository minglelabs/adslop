"""The red werewolf with his fur and the butcher with cap and cleaver (runs inside Blender, see cast.py)."""
from cast import *
class Fur:
    """hair curves that follow the skin. bend: how much every hair droops"""
    def __init__(s, b, m, K=5):
        z = b.z; s.n = len(z['hr']); s.K = K; s.w = np.einsum('hi,hij->hj', z['hb'], z['w'][z['ht']]); L = z['hl'][:, None]; t = np.linspace(0, 1, K); r = z['hr']-z['hn']*.002; d, n = z['hd'], z['hn']; q = np.random.default_rng(3).normal(size=(s.n, 3)); q /= np.linalg.norm(q, axis=1)[:, None]; g = np.array((0, -1, 0.))
        s.p = np.stack([r+L*(d*k+(d-n*(d*n).sum(1, keepdims=True))*.35*k*k-n*.10*k*k+g*.16*k*k+q*.07*k*k) for k in t], 1)
        c = bpy.data.hair_curves.new('fur'); c.add_curves([K]*s.n); s.c = c; R_ = np.tile((np.array((1, .92, .75, .45, .06)))[None], (s.n, 1))*(.0014+.0008*np.minimum(z['hl']/.1, 1))[:, None]; c.points.foreach_set('radius', R_.astype(np.float32).ravel()); a = c.attributes.new('skinny', 'FLOAT', 'CURVE'); a.data.foreach_set('value', z['hk']); a = c.attributes.new('seed', 'FLOAT', 'CURVE'); a.data.foreach_set('value', z['hs'])
        o = bpy.data.objects.new('fur', c); bpy.context.scene.collection.objects.link(o); o.parent = b.root; c.materials.append(m); s.o = o
    def pose(s, b):
        Rm = np.einsum('hb,bij->hij', s.w, b.R); T_ = s.w@b.T; P = np.einsum('hij,hkj->hki', Rm, s.p)+T_[:, None]; s.c.points.foreach_set('position', (P[..., [0, 2, 1]]*(1, -1, 1)).astype(np.float32).ravel()); s.c.update_tag()
def furmat():
    m = mat('fur', '#ff2a10', .42, 0, .28); h = node(m, 'ShaderNodeHairInfo'); r = node(m, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = 0; e[0].color = lin('#250302'); e[1].position = 1; e[1].color = lin('#ff3d1a'); z = e.new(.45); z.color = lin('#a81006'); link(m, h.outputs['Intercept'], r.inputs[0])
    sd = node(m, 'ShaderNodeAttribute', attribute_name='seed'); k = node(m, 'ShaderNodeMapRange'); k.inputs[3].default_value = .10; k.inputs[4].default_value = 1.40; link(m, sd.outputs['Fac'], k.inputs[0]); v = node(m, 'ShaderNodeVectorMath', operation='SCALE'); link(m, r.outputs[0], v.inputs[0]); link(m, k.outputs[0], v.inputs['Scale'])
    s = node(m, 'ShaderNodeAttribute', attribute_name='skinny'); x = node(m, 'ShaderNodeMix', data_type='RGBA'); link(m, s.outputs['Fac'], x.inputs[0]); link(m, v.outputs[0], x.inputs[6]); x.inputs[7].default_value = lin('#c9502c'); link(m, x.outputs[2], bsdf(m).inputs['Base Color']); return m
def wmats():
    eye = mat('eye', '#ff8a1c', .3, emit='#ff7a10'); bsdf(eye).inputs['Emission Strength'].default_value = 6
    return dict(skin=painted('wskin', .46, .42, sss=.06, scale=70, bump=.55, dist=.007), wrap=painted('wrap', .85, .2, scale=60, bump=.5, dist=.006, squash=(1, 2.2, 1)), rag=painted('rag', .9, .15, sheen=.2, scale=80, bump=.45, dist=.005, squash=(1, .4, 1)), claw=painted('claw', .42, .4), tooth=painted('tooth', .25, .5, sss=.1), eye=eye, cloth=painted('w', .8))
def make_wolf(src):
    b = Body(src+'/wolf.npz'); b.dress(**wmats()); b.fur = Fur(b, furmat()); return b
def wolf_pose(b, breath=0., howl=0., spread=0., turn=0):
    """standing: head low and turned to the player's right; howl 0..1 throws the head back, spread opens the arms"""
    l = lambda a, c: a+(c-a)*howl; A = {}
    for n, k in (('L', 1), ('R', -1)): s = max(spread, .0); A[n] = ('dir', (k*(.30+.62*s), -1+.18*s, .02+.10*s), (k*(.10+.45*s), -1+.12*s, .30+.12*s), (6-24*s, 0, k*(4+10*s)))
    b.pose((0, -.012+.006*breath, 0), turn, (3, 0, 0), (l(5, -7)-1.2*breath, l(3, 0), 0), (l(6, -10)-1.5*breath, l(5, 0), 0), (l(10, -26), l(10, 2), 0), (l(12, -34)+1.*breath, l(18, 6), l(-4, 3)), A, {'L': ('to', (.155, .09, .02), (.25, 0, 1)), 'R': ('to', (-.155, .09, .02), (-.25, 0, 1))}, {'jaw': ('head', (l(8, 24), 0, 0))})
# ---- the butcher
def bmats():
    return dict(skin=painted('bskin', .48, .38, sss=.06, scale=34, bump=.5, dist=.010), apron=painted('leather', .52, .38, scale=46, bump=.55, dist=.010), strap=painted('strap', .6, .3, scale=80, bump=.4, dist=.004), legs=painted('blegs', .9, .1, scale=40, bump=.4, dist=.008), cloth=painted('b', .8))
def make_butcher(src):
    b = Body(src+'/butcher.npz'); b.dress(**bmats()); W = mat('cap', '#d5d2cb', .75, 0, .2, bump=None); n = node(W, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; n.inputs['Detail'].default_value = 6; r = node(W, 'ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .30; e[0].color = lin('#6c757a'); e[1].position = .60; e[1].color = lin('#dedad2'); q = e.new(.47); q.color = lin('#a9b0b0'); tc = node(W, 'ShaderNodeTexCoord'); link(W, tc.outputs['Object'], n.inputs['Vector']); link(W, n.outputs[0], r.inputs[0]); link(W, r.outputs[0], bsdf(W).inputs['Base Color']); D = mat('band', '#6c4a42', .7); ST = mat('blade', '#a9a39c', .34, .85, .5); HN = mat('handle', '#3b2417', .5)
    c = lambda bn, o: b.carry(bn, o, o.matrix_basis and CI@o.matrix_basis@C); y = 1.705
    c('head', lathe([(0, .118), (.04, .114), (.078, .096), (.102, .062), (.110, .022), (.110, -.006), (.104, -.008), (.10, .03), (0, .10)], W, None, T(0, y, .070)@R('x', 7)@S(1.0, 1, 1.12), 40, 50)); c('head', torus(.109, .007, D, None, T(0, y-.004, .070)@R('x', 7)@S(1.0, 1, 1.12), 40, 8)); c('head', ball(.012, D, None, T(0, y+.117, .056), 12))
    v = []; f = []; m = 12
    for i in range(m+1):
        a = math.radians(-68+136*i/m)
        for k in (0, 1): R_ = .106+.092*k*math.cos(a*.9)**.7; x = math.sin(a)*(.106+.020*k); z = math.cos(a)*R_*1.12; v.append((x, -.018*k-.020*(math.sin(a)**2)*k, z))
    for i in range(m): f.append((2*i, 2*i+1, 2*i+3, 2*i+2))
    o = mesh(v, f, W, None, T(0, y-.006, .070)@R('x', 9), 60); solid(o, .010); c('head', o)
    g = bone(); bl = slab([(-.105, 0), (.105, 0), (.110, .31), (.085, .335), (-.10, .33)], .014, ST, g, T(0, .085, 0), .004, 1); cyl(.017, .017, .03, HN, g, T(.075, .375, -.02)@R('x', 90), 12); limb((0, .10, 0), (0, -.11, 0), .022, .026, HN, g); torus(.026, .007, ST, g, T(0, -.115, 0), 16, 6); g.parent = b.root; b.cleaver = g; b.big = S(1.4); return b
def cleave(b, M):
    """puts the cleaver into the right hand"""
    i = b.i['handR']; m = np.eye(4); m[:3, :3] = b.R[i]; m[:3, 3] = b.T[i]; w = b.joint('handR'); u = nrm(w-b.joint('loR')); place(b.cleaver, Matrix(m.tolist())@T(*(w+u*.105+N3((0, 0, .035))))@M@b.big)
def butch_walk(b, u, turn=0):
    s, c = math.sin(2*math.pi*u), math.cos(2*math.pi*u); L = {}
    for n, k in (('L', 1), ('R', -1)): v = u+(0 if k > 0 else .5); L[n] = ('to', (k*.185, .09+.10*max(0, math.cos(2*math.pi*v)), .02+.22*math.sin(2*math.pi*v)), (k*.5, 0, 1))
    b.pose((.035*c, .025*abs(c)-.035, 0), turn, (1, 6*s, 5*c), (2, -4*s, -3*c), (5, -8*s, -4*c), (0, 4*s, 0), (-10, 4*s, 3*c), {'L': ('dir', (.62, -1, .05-.30*s), (.20, -1, .40-.30*s), (0, 0, 6)), 'R': ('dir', (-.66, -1, .10+.30*s), (-.06, -.90, .50+.30*s), (0, 0, -6))}, L); cleave(b, R('z', -38)@R('x', 12))
def butch_slam(b, k):
    """k 0..1: both arms go up over the head (.55), then come down on the road in front of him"""
    e = lambda t: t*t*(3-2*t); up = e(min(1, k/.50)); dn = e(min(1, max(0, (k-.60)/.16))); l = lambda a, c, d: (a+(c-a)*up)+(d-(a+(c-a)*up))*dn
    b.pose((0, l(-.03, .02, -.08), l(0, -.06, .14)), 0, (l(2, -8, 18), 0, 0), (l(3, -8, 18), 0, 0), (l(6, -10, 20), 0, 0), (l(0, -6, -12), 0, 0), (l(-10, -10, -26), 0, 0), {n: ('dir', (q*l(.62, .42, .30), l(-1, 1.05, -.72), l(.1, .02, .92)), (q*l(.2, -.22, -.10), l(-1, .92, -.90), l(.45, .20, .70)), (0, 0, 0)) for n, q in (('L', 1), ('R', -1))}, {'L': ('to', (.21, .09, .10), (.5, 0, 1)), 'R': ('to', (-.21, .09, -.08), (-.5, 0, 1))}); g = [m.to_quaternion() for m in (R('z', -38)@R('x', 12), R('z', 180)@R('y', 60), R('x', 78)@R('y', 70))]; cleave(b, (g[0].slerp(g[1], up) if dn == 0 else g[1].slerp(g[2], dn)).to_matrix().to_4x4())
