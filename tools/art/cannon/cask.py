"""The two barrels, one picture each as seen from the bridge:  blender -b --factory-startup -P cask.py -- <folder of hero.py's staves> <out folder>     -> cask_king.png, cask_knight.png
The game lays the picture over a barrel built of loose pieces of its staves (see casks() in site/shooter.html), so bulge(), CASKS and TILT must be the same there. y 0 is the floor under it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
CASKS = dict(knight=(.755, 1.50, 20, 1.24, .083, 420), king=(1.375, 3.10, 26, 2.55, .30, 300))     # radius, height, staves, width of the painted figure, how high its lower edge is, points per unit
TILT = 14.
def bulge(t): return 1-.6*(t-.55)**2
if __name__ == '__main__':
    from kit import *
    d, out = args()
    for n, (r, h, k, _, _, px) in CASKS.items():
        reset(96); world('#d2d2f0', .40, .35); sun((-.42, -1, -.75), 3.35, 3, '#fff3e6')
        W = mat('wood', '#ffffff', .55, 0, .3); im = bpy.data.images.load(os.path.abspath('%s/staves_%s.png' % (d, n))); t = W.node_tree; q = t.nodes.new('ShaderNodeTexImage'); q.image = im; t.links.new(q.outputs[0], bsdf(W).inputs['Base Color'])
        N = 208; m = 40; v = []; uv = []
        for i in range(N+1):
            g = 2*math.pi*(i/N-.5); f = (i/N*k) % 1; groove = .012*math.exp(-(min(f, 1-f)*2*math.pi*r/k/.016)**2)
            for j in range(m+1): y = j/m; c = r*bulge(y)-groove; v.append((c*math.sin(g), y*h, c*math.cos(g))); uv.append((i/N, y))
        mesh(v, [(i*(m+1)+j, (i+1)*(m+1)+j, (i+1)*(m+1)+j+1, i*(m+1)+j+1) for i in range(N) for j in range(m)], W, None, None, 60, 'staves', uv)
        L = mat('lid', '#d99a45', .6, 0, .3); w = 2*r*.84/9; [box(w*.985, .04, 2*math.sqrt((r*.915)**2-(abs(b-4)*w+w/2)**2), L, None, T((b-4)*w, h-.012*r, 0), .008, 1) for b in range(9)]   # the lid: its corners stay under the hoop
        I_ = mat('iron', '#8f97b0', .42, .30, .5, coat=.15); D = mat('dark', '#4a4148', .45, .3, .5); R1 = r*bulge(1); lathe([(R1*.935, h-.03*r), (R1*.940, h+.040*r), (R1*.97, h+.055*r), (R1*1.045, h+.045*r), (R1*1.060, h+.02*r), (R1*1.080, h-.15*r), (R1*1.065, h-.175*r), (R1*.99, h-.18*r)], I_, None, None, 72, 40)
        b0 = r*bulge(.035); lathe([(b0*.95, .0), (b0*1.045, .0), (b0*1.055, .015*r), (b0*1.065, .13*r), (b0*1.045, .145*r), (b0*.98, .15*r)], D, None, None, 72, 40); [ball(.030*r, I_, None, T(math.sin(g)*R1*1.07, h-.065*r, math.cos(g)*R1*1.07)@S(1, 1, .8), 12) for g in [math.radians(22.5+45*i) for i in range(8)]]; [ball(.032*r, I_, None, T(math.sin(g)*b0*1.06, .07*r, math.cos(g)*b0*1.06)@S(1, 1, .8), 12) for g in [math.radians(22.5+45*i) for i in range(8)]]
        w = 2*r*1.16; hh = h*math.cos(math.radians(TILT))+2*r*math.sin(math.radians(TILT))+.24*r; catcher(0, 60, '#b98a63'); ortho(TILT, w, hh, px, (0, h/2, 0)); render('%s/cask_%s.png' % (out, n), transparent=True); print('FRAME', n, round(w, 4), round(hh, 4))
