"""The puzzle's parts: the blocks as each place on the board sees them, and the three pictures (gem, clover, helmet)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *

def grid(n=300, s=1.12):
    y, x = np.mgrid[0:n, 0:n]/(n-1)*2*s-s; return x, y
def smin(a, b, k): h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def smax(a, b, k): return -smin(-a, -b, k)
def dome(d, w, h, p=2.2): return h*(1-np.clip(1-d/w, 0, 1)**p)**(1/p)         # d: how deep inside the outline
def relief(name, x, y, d, z, m, scale, cols=None):
    """a height field cut along d = 0, standing on z 0 and rising towards the viewer"""
    n = x.shape[0]; X, Y = x*scale, y*scale; Z = -np.where(d > 0, z, 0)*scale
    keep = d > 0; near = np.zeros_like(keep); near[:-1, :-1] = keep[:-1, :-1] | keep[1:, :-1] | keep[:-1, 1:] | keep[1:, 1:]
    # points just outside slide onto the outline, so the edge is smooth
    gy, gx = np.gradient(d, y[:, 0], x[0]); l = np.maximum(gx*gx+gy*gy, 1e-6); out = ~keep; t = np.clip(-d/l, -.05, .05)
    X = np.where(out, X+gx*t*scale, X); Y = np.where(out, Y+gy*t*scale, Y)
    i, j = np.where(near[:-1, :-1]); a = i*n+j; f = np.stack([a, a+n, a+n+1, a+1], 1); u, inv = np.unique(f, return_inverse=True); inv = inv.reshape(f.shape)
    v = np.stack([X.ravel()[u], Y.ravel()[u], Z.ravel()[u]], 1); o = mesh(name, v, inv.tolist(), m)
    if cols is not None:
        c = o.data.color_attributes.new('col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(u), 4), np.float32); q[:, :3] = cols.reshape(-1, 3)[u]; c.data.foreach_set('color', q.ravel())
        a = node(m, 'ShaderNodeVertexColor', layer_name='col'); link(m, a.outputs[0], bsdf(m).inputs['Base Color'])
    shade(fix(o))
    for q in o.data.polygons:
        if q.normal.y > .3: q.flip()
    return o
L3 = lambda c: np.array(lin(c)[:3])
def paint(shape, base): return np.broadcast_to(L3(base), shape+(3,)).copy()
def over(c, k, col): k = np.clip(k, 0, 1)[..., None]; return c*(1-k)+L3(col)*k

def gem(s):
    x, y = grid(); r = .11
    P = [(-.40, -.74), (.40, -.74), (.80, -.24), (0, .74), (-.80, -.24)]; d = np.full_like(x, 9.)
    for (ax, ay), (bx, by) in zip(P, P[1:]+P[:1]): l = math.hypot(bx-ax, by-ay); d = smin(d, ((x-ax)*-(by-ay)+(y-ay)*(bx-ax))/l, r*2.4)
    d = d+.11; ax = np.abs(x)
    G = -.24; top = .34+(y-G)*.62; mid = .335-(y-G)*.22; side = .335-(ax-.36+np.clip(G-y, 0, 1)*.06)*.62; low = .335-(ax*.92+(y-G)*.46-.34)*.42   # planes of the cut
    h = np.minimum(np.minimum(top, np.where(y < G, 9, mid)), np.where(y < G, side, np.minimum(low, side+.02)))
    z = np.minimum(h, dome(d, .12, .5)); up = np.clip((G-y)/.03+.5, 0, 1)
    c = paint(x.shape, '#e0060f'); c = over(c, up*.85, '#ff5558'); c = over(c, up*np.clip((.385-(G-y)*.06-ax)/.03+.5, 0, 1)*.55, '#ff9896')
    c = over(c, (1-up)*np.clip((.02-x)/.05+.5, 0, 1)*np.clip((.36-(ax*.92+(y-G)*.46))/.03+.5, 0, 1)*.45, '#ff2a2c'); c = over(c, (1-up)*np.clip((x-.05)/.5, 0, 1)*.5, '#b8020c')
    return relief('gem', x, y, d, z, mat('gem', rough=.28, spec=.5), s, c)
def clover(s):
    x, y = grid(); d = -9*np.ones_like(x); hs = np.zeros_like(x)
    for cx, cy, a, b, t in ((.16, -.36, .55, .54, 0), (-.37, .04, .50, .49, 0), (.40, .27, .50, .50, 0)):
        e = 1-np.hypot((x-cx)/a, (y-cy)/b); e *= .42; hs = np.maximum(hs, np.maximum(e, 0)); d = smax(d, e, .03)
    d = smax(d, .20-np.hypot(x-.03, y+.03), .06)
    st = 9.*np.ones_like(x); q = spline([(.03, -.02), (-.02, .24), (-.13, .54), (-.19, .74)], 12)
    for i in range(len(q)-1):
        (ax, ay), (bx, by) = q[i], q[i+1]; k = np.clip(((x-ax)*(bx-ax)+(y-ay)*(by-ay))/((bx-ax)**2+(by-ay)**2), 0, 1); st = np.minimum(st, np.hypot(x-ax-(bx-ax)*k, y-ay-(by-ay)*k)-(.045+.06*((i+k)/len(q))**1.6))
    z = dome(np.maximum(d, 0), .36, .32, 2.); zs = dome(np.maximum(-st, 0), .085, .10, 2.)+np.where(st < 0, np.maximum(z*.82, .05), 0); z = np.where(st < 0, np.maximum(z*.86, zs), z*(1-.30*np.exp(-(np.maximum(st, 0)/.045)**2)))
    d = smax(d, -st, .03); c = paint(x.shape, '#04b012'); c = over(c, np.clip(1-hs/.12, 0, 1)*.35, '#03860c'); c = over(c, np.clip((-st)/.04, 0, 1)*.4, '#28c62c')
    return relief('clover', x, y, d, z, mat('clover', rough=.36, spec=.45), s, c)
def helmet(s):
    x, y = grid(); ax = np.abs(x); w = .80+.06*np.sin(np.clip((y+.2)/.9, 0, 1)*math.pi)-.12*np.clip((y-.40)/.4, 0, 1)**2
    e = np.where(y < .05, 1-np.hypot(x/.80, (y-.05)/.90), 1-ax/w)*.8; d = smin(e, .76-y, .18)
    z = dome(np.maximum(d, 0), .55, .40, 2.); arch = -.50+ax**1.35*.46; brow = y-arch; band = y-(.50-.05*(x/.8)**2); front = np.clip(brow/.035+.5, 0, 1)
    z = z*(1-.07*(1-front))+front*np.clip(1-ax/.62, 0, 1)*.13*np.clip((.60-y)/.5, 0, 1); z = z+.035*np.clip(band/.03+.5, 0, 1)*np.clip(d/.05, 0, 1); z = z-.03*np.exp(-(band/.02)**2)-.02*np.exp(-(brow/.022)**2)
    c = paint(x.shape, '#fdb714'); c = over(c, (1-front)*.4, '#f49d08'); c = over(c, front*np.clip(-x/.02+.5, 0, 1)*np.clip(-band/.03, 0, 1)*np.clip((.55-ax)/.3, 0, 1)*.55, '#ffdf6c')
    c = over(c, np.exp(-(band/.022)**2)*.55+np.exp(-(brow/.022)**2)*.6, '#c96f04'); c = over(c, np.clip(1-d/.10, 0, 1)*.4, '#d98207')
    return relief('helmet', x, y, d, z, mat('helmet', rough=.34, spec=.45), s, c)
PIECES = (gem, clover, helmet)

def tile_mat():
    m = mat('tile', '#d9d2d6', rough=.5, spec=.35); return m
def block(m, x0, y0, t, gap=.35, depth=46): return box(x0+gap, y0+gap, 0, x0+t-gap, y0+t-gap, depth, m, 1.0, 3)

def lit(): world('#fff8f2', .62); sun(.30, .66, .85, 1.75, 34, '#fffdf8')
def pieces(path, px=132):
    """gem, clover, helmet side by side, each with the soft shadow it throws on its block"""
    s = reset(192); lit(); t = 40.; c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.collection.objects.link(o); c.type = 'ORTHO'; c.ortho_scale = 3*t*U
    for i, f in enumerate(PIECES):
        k = f(35.25/2*1.03); k.location = P((i+.5)*t, t/2, 0)
    p = mesh('ground', [(0, 0, 0), (3*t, 0, 0), (3*t, t, 0), (0, t, 0)], [(0, 1, 2, 3)], tile_mat()); p.is_shadow_catcher = True
    o.location = P(1.5*t, t/2, -300); o.rotation_euler = (math.pi/2, 0, 0); s.camera = o; s.render.resolution_x = 3*px; s.render.resolution_y = px; render(path, transparent=True)
def blocks(path, ppu=2.2):
    """the board in four goes, every other block at a time, so each shows its own sides"""
    b = BOARD; m = 12; w, h = b['c']*b['t']+2*m, b['r']*b['t']+2*m
    for q in range(4):
        s = reset(96); lit(); tm = tile_mat()
        for r in range(b['r']):
            for c in range(b['c']):
                if (r % 2)*2+c % 2 == q: block(tm, b['x']+c*b['t'], b['y']+r*b['t'], b['t'])
        cam = camera(CX, CY, 650, 813, DIST, ppu); s.render.use_border = s.render.use_crop_to_border = True
        X0, Y0 = CX-325, CY-406.5; s.render.border_min_x = (b['x']-m-X0)/650; s.render.border_max_x = (b['x']-m-X0+w)/650; s.render.border_min_y = 1-(b['y']-m-Y0+h)/813; s.render.border_max_y = 1-(b['y']-m-Y0)/813
        render(path % q, transparent=True)
if __name__ == '__main__' and args():
    if args()[0] == 'pieces': pieces(args()[1])
    if args()[0] == 'blocks': blocks(args()[1])
