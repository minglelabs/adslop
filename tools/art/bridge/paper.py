"""Torn sheets of paper that fly off the columns: four sheets, each turning over in ten pictures.  blender -b --factory-startup -P paper.py -- <out folder> [samples]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import *
a = args(); reset(int(a[1]) if len(a) > 1 else 48); world('#dfe8ff', .62); sun((-.78, -.86, -.34), 2.6, 6, '#fff6ea'); os.makedirs(a[0], exist_ok=True); BOOK = {}
m = mat('paper', '#f6f5f6', .8, 0, .2); b = bsdf(m)
for k in range(4):
    r = np.random.default_rng(k+3); n, q = 72, 18; hole = (.30, .46, .12, .55)[k]; span = (2*math.pi*.94, 2*math.pi*.55, 2*math.pi*.42, 2*math.pi*.80)[k]; v, f = [], []; jag = np.cumsum(r.normal(0, .016, n+1)); jag -= np.linspace(jag[0], jag[-1], n+1)
    for i in range(n+1):
        t = i/n*span; R1 = .93+.07*abs(math.sin(t*13)); R0 = max(.02, hole+jag[i]*1.6+.03*math.sin(t*5+k))
        for j in range(q+1):
            u = j/q; e = R0+(R1-R0)*u; x, z = e*math.cos(t), e*math.sin(t); c = (1.5, 2.1, 1.2, 1.8)[k]; w = x*math.cos(k)+z*math.sin(k); l = -x*math.sin(k)+z*math.cos(k); v.append((math.sin(w*c)/c*math.cos(k)-l*math.sin(k), (1-math.cos(w*c))/c*.9+.10*math.sin(l*3+k)*w, math.sin(w*c)/c*math.sin(k)+l*math.cos(k)))
    f = [(i*(q+1)+j, i*(q+1)+j+1, (i+1)*(q+1)+j+1, (i+1)*(q+1)+j) for i in range(n) for j in range(q)]; root = bone('sheet'); o = solid(mesh(v, f, m, root, smooth=60), .008)
    for i in range(10):
        d = i*36; place(root, R('y', d*.7+k*50)@R('x', d+k*30)@R('z', 24*math.sin(math.radians(d)))); [bpy.data.objects.remove(o_) for o_ in list(bpy.data.objects) if o_.type == 'CAMERA']; name = 's_%d_%d' % (k, i); shot('%s/%s.png' % (a[0], name), 34, 2.3, 2.3, 84, (0, 0, 0)); BOOK[name] = [84, 2.3*42, 2.3*42]
    bpy.data.objects.remove(o)
json.dump(BOOK, open(a[0]+'/paper.json', 'w'))
