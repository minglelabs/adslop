"""The soft shapes of the wheat plaza's two giants. Ordinary Python with scikit-image (not Blender):  python plaza_soft.py <out folder> [name ...]
Writes one .npz per piece (corners and triangles; x right, y up, z towards the one who looks him in the face). plaza.py puts the pieces together.
Lengths are the game's. The ogre stands 2.45 high, the knight 2.75 without his spikes. Arms and legs hang straight down from their joint at the origin."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sdf import *
def flip(p): q = p.copy(); q[..., 0] = np.abs(q[..., 0]); return q
def many(k, *d):
    o = d[0]
    for e in d[1:]: o = smin(o, e, k)
    return o
def shell(d, a, b): return np.maximum(a-d, d-b)                     # a layer that lies between a and b outside the surface d
# ---------------------------------------------------------------- the ogre
def body(p):
    q = flip(p); d = many(.20, ell(p, (0, 1.10, .07), (.545, .46, .485)), ell(p, (0, 1.56, .0), (.60, .36, .40)), ell(q, (.52, 1.70, -.03), (.27, .23, .27)), ell(p, (0, 1.80, -.06), (.36, .22, .28)))
    d = smin(d, ell(q, (.24, 1.56, .25), (.28, .17, .20)), .07)                                  # the chest
    d = smin(d, ell(q, (.40, 1.02, -.02), (.22, .22, .30)), .10)                                 # the hips spill over the belt
    d = smax(d, -ell(p, (0, 1.36, .56), (.03, .20, .06)), .05); return d
def shorts(p):
    q = flip(p); d = many(.12, ell(p, (0, .82, .04), (.535, .26, .475)), cap(q, (.24, .78, .02), (.255, .56, .03), .255, .25)); d = smax(d, p[..., 1]-.94, .03); return d+.010*np.sin(26*p[..., 1]+6*p[..., 0]+3*np.sin(5*p[..., 2]))*ss(.60, .72, p[..., 1])
def vest(p):
    """a tan leather bib: from both shoulders down to a point on the belly"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; d = shell(body(p), .004, .038); w = np.interp(y, [.98, 1.10, 1.40, 1.72, 1.95], [.05, .12, .27, .43, .50]); d = smax(d, x-w, .02); d = smax(d, -.0-z, .02); return smax(d, .98-y, .02)
def straps(p):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; b = body(p); w = np.interp(y, [.98, 1.10, 1.40, 1.72, 1.95], [.05, .12, .27, .43, .50]); d = smax(shell(b, .004, .062), np.abs(x-w)-.040, .016); d = smax(d, -.02-z, .02); d = smax(d, .99-y, .02)
    k = smax(shell(b, .004, .050), np.abs(y-1.66+z*.55)-.050, .016); k = smax(k, z-.02, .02); return np.minimum(d, k)           # and one band across his back
def belt(p):
    y = p[..., 1]+.03*np.sin(3*p[..., 0]); s = shorts(p*np.float32([1, 1, 1])); return smax(shell(np.minimum(s, body(p)), .0, .045), np.abs(y-.875)-.050, .02)
def skull(p): return many(.08, ell(p, (0, .16, 0), (.262, .30, .285)), ell(p, (0, .0, .07), (.225, .22, .235)))
def helm(p):
    """the red cap above the brow"""
    return smax(shell(skull(p), .010, .060), .150-.10*np.clip(-p[..., 2]/.28, 0, 1)*2-p[..., 1], .02)
def brow(p):
    """steel: a band round the brow that dips to a point between the eyes, and a strap over the crown"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; s = skull(p); line = .175-.10*np.clip(-z/.28, 0, 1)*2-.075*np.clip(1-x/.10, 0, 1)*(z > 0)
    a = smax(shell(s, .0, .090), np.abs(y-line)-.042, .018); b = smax(shell(s, .02, .095), x-.040, .014); b = smax(b, .15-y, .01); return np.minimum(a, b)
def visor(p):
    """the red plate before his face: a shield with a pointed chin, eye slits and square holes"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; s = many(.10, skull(p), ell(p, (0, -.10, .17), (.16, .22, .15))); d = shell(s, .024, .078); w = np.interp(y, [-.42, -.34, -.10, .10, .17], [.0, .07, .235, .30, .31])
    d = smax(d, (x-w)*.8, .015); d = smax(d, y-.155, .012); d = smax(d, .02-z, .01); cut = np.minimum(rbox(flip(p), (.105, .070, .30), (.060, .026, .16), .012, rot('z', .28)), np.minimum(rbox(flip(p), (.125, -.075, .28), (.030, .030, .16), .008), rbox(flip(p), (.055, -.150, .28), (.026, .026, .18), .008))); return smax(d, -cut, .008)
def edge(p):
    """steel round the visor"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; s = many(.10, skull(p), ell(p, (0, -.10, .17), (.16, .22, .15))); w = np.interp(y, [-.42, -.34, -.10, .10, .17], [.0, .07, .235, .30, .31]); d = smax(shell(s, .010, .092), np.abs(x-w)*.8-.022, .012); d = smax(d, y-.16, .012); return smax(smax(d, .0-z, .01), -.44-y, .01)
def upper(p): return many(.10, cap(p, (0, .02, 0), (0, -.38, 0), .205, .165), ell(p, (.02, -.13, .045), (.185, .17, .175)))
def fore(p): return many(.08, cap(p, (0, 0, 0), (0, -.36, .01), .165, .135), ell(p, (.01, -.14, .0), (.190, .20, .180)))
def fist(p):
    """knuckles to the front, thumb inside"""
    d = many(.05, ell(p, (0, -.02, .0), (.140, .12, .125)), rbox(p, (0, -.10, .02), (.135, .095, .115), .07))
    for i in range(4): x = -.100+i*.066; d = smin(d, path(p, [(x, -.07, .095), (x, -.175, .105), (x, -.215, .02), (x, -.165, -.05)], [.044, .046, .042, .036], .01), .018)
    return smin(d, path(p, [(-.12, -.02, .06), (-.165, -.09, .09), (-.10, -.155, .145)], [.050, .050, .042], .02), .02)
def thigh(p): return cap(p, (0, .02, 0), (0, -.28, 0), .215, .165)
def shin(p):
    d = many(.06, cap(p, (0, 0, 0), (0, -.25, -.01), .160, .115), ell(p, (0, -.10, -.035), (.145, .15, .15)), ell(p, (0, -.305, .055), (.135, .085, .20)), ell(p, (0, -.315, -.08), (.105, .075, .10)))
    for i, (x, r, z) in enumerate(((-.085, .058, .235), (-.018, .046, .255), (.040, .042, .250), (.088, .038, .232), (.126, .034, .205))): d = smin(d, ell(p, (x, -.335, z), (r, r*.95, r*1.35)), .016)
    return smax(d, -.385-p[..., 1], .02)
def glove(p):
    """a bracer of brown hide wound round arm and hand, ring over ring"""
    d = many(.06, cap(p, (0, .0, 0), (0, -.38, .01), .195, .170), ell(p, (0, -.17, 0), (.205, .20, .20))); return d+.017*np.cos(2*np.pi*(p[..., 1]+.10*p[..., 0])/.083)
# ---------------------------------------------------------------- the knight
def k_chest(p):
    """a round breastplate with a ridge, a high collar, and the waist under it"""
    q = flip(p); x, y, z = q[..., 0], p[..., 1], p[..., 2]; d = many(.16, ell(p, (0, .44, .02), (.545, .44, .46)), ell(p, (0, .70, -.02), (.50, .26, .36)), ell(p, (0, .10, .0), (.41, .20, .34)))
    d = smin(d, cap(p, (0, .70, .385), (0, .12, .395), .035, .02), .10); return smax(d, .0-y, .02)
def k_collar(p): d = np.abs(np.hypot(p[..., 0], (p[..., 2]-.05)*1.08)-np.interp(p[..., 1], [.78, .90, 1.06], [.37, .36, .41]))-.032; return smax(smax(d, p[..., 1]-1.06+.05*np.clip(p[..., 2]/.3, -1, 1), .02), .76-p[..., 1], .02)
def k_face(p): return ell(p, (0, .0, .0), (.205, .25, .215))
def k_dome(p):
    """the helmet: a tall steel dome that comes down behind the ears and ends above the eyes"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; d = shell(many(.10, ell(p, (0, .09, -.02), (.262, .335, .285)), ell(p, (0, -.10, -.06), (.245, .22, .235))), -.012, .030); low = np.interp(z, [-.1, .05, .16, .30], [-.36, -.30, .045, .035]); return smax(d, low-y, .02)
def k_visor(p):
    """its front part: a second plate with four upright slits, its lower edge drawn to a brow"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; d = shell(ell(p, (0, .09, -.01), (.285, .300, .300)), -.005, .045); d = smax(d, y-.325, .02); d = smax(d, (.095-.05*np.clip(1-x/.16, 0, 1))-y, .016); d = smax(d, .03-z, .02)
    a = np.arctan2(p[..., 0], p[..., 2]+.01); c = np.abs(np.abs(np.abs(a)-.37)-.19)*.30-.020; return smax(d, -np.maximum(c, np.abs(y-.215)-.072), .010)
def k_jaw(p):
    """the chin guard: a steel cup like a beard, drawn to a point, its upper edge a grin"""
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; s = many(.10, ell(p, (0, -.10, .03), (.222, .22, .245)), ell(p, (0, -.27, .15), (.11, .17, .12))); d = shell(s, .0, .045); top = -.165+.225*np.clip((x-.03)/.21, 0, 1)**1.25; return smax(smax(d, y-top, .016), -.02-z, .02)
def k_pad(p):
    """a shoulder: half a barrel of plate that hangs over the arm. Its outer side is +x"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; r = np.hypot(y+.08, z); s = many(.14, ell(p, (.02, -.06, 0), (.37, .46, .44)), ell(p, (.18, -.14, 0), (.30, .42, .42))); d = shell(s, -.055, .0); return smax(smax(d, -.34-y-.16*np.clip(x/.4, -1, 1), .02), -.17-x, .02)
def k_rim(p):
    """the steel edges of a shoulder"""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]; s = many(.14, ell(p, (.02, -.06, 0), (.37, .46, .44)), ell(p, (.18, -.14, 0), (.30, .42, .42))); a = smax(shell(s, -.065, .034), np.abs(y+.34+.16*np.clip(x/.4, -1, 1))-.045, .018); a = smax(a, -.20-x, .01); b = smax(shell(s, -.065, .034), np.abs(x+.165)-.045, .018); b = smax(b, -.38-y-.16*np.clip(x/.4, -1, 1), .01); return np.minimum(a, b)
def k_upper(p): return cap(p, (0, .02, 0), (0, -.36, 0), .165, .135)
def k_fore(p): return many(.06, cap(p, (0, -.02, 0), (0, -.12, 0), .175, .215), cap(p, (0, -.12, 0), (0, -.34, 0), .225, .175))
def k_fist(p):
    d = rbox(p, (0, -.08, .01), (.135, .115, .115), .06)
    for i in range(4): x = -.105+i*.070; d = np.minimum(d, path(p, [(x, -.02, .110), (x, -.115, .140), (x, -.195, .075), (x, -.175, -.03)], [.038, .041, .039, .034], .01))
    return np.minimum(d, path(p, [(-.13, -.01, .04), (-.175, -.08, .09), (-.12, -.145, .15)], [.046, .046, .038], .02))
def k_guard(p):
    """the big steel plate on the lance that covers the hand: a dish, hollow towards the hand, its axis the lance (y)"""
    r = np.hypot(p[..., 0], p[..., 2]); y = p[..., 1]; h = .30*(1-np.clip(r/.40, 0, 1.2)**1.7); return smax(np.abs(y-h)*.75-.022, r-.40-.03*np.cos(4*np.arctan2(p[..., 2], p[..., 0])), .02)
def k_thigh(p): return cap(p, (0, .02, 0), (0, -.34, 0), .205, .165)
def k_shin(p): return many(.05, cap(p, (0, -.02, 0), (0, -.16, .0), .165, .185), cap(p, (0, -.16, 0), (0, -.40, -.01), .185, .135))
def k_shoe(p): d = many(.05, ell(p, (0, -.02, .06), (.135, .10, .24)), cap(p, (0, -.045, .18), (0, -.07, .40), .085, .015), cap(p, (0, .04, -.03), (0, -.03, -.03), .125, .125)); return smax(d, -.11-p[..., 1], .02)
A = dict(body=((-.95, .55, -.60), (.95, 2.15, .70), .030), shorts=((-.65, .25, -.55), (.65, 1.05, .62), .026), vest=((-.60, .90, -.1), (.60, 2.08, .70), .0125), straps=((-.62, .90, -.60), (.62, 2.08, .70), .0125), belt=((-.68, .75, -.60), (.68, 1.0, .68), .0135),
 helm=((-.36, -.15, -.38), (.36, .56, .38), .014), brow=((-.40, -.12, -.42), (.40, .60, .42), .0105), visor=((-.40, -.50, -.05), (.40, .22, .45), .0095), edge=((-.42, -.48, -.05), (.42, .22, .46), .010), skull=((-.34, -.32, -.34), (.34, .52, .38), .03),
 upper=((-.28, -.60, -.28), (.28, .28, .28), .020), fore=((-.24, -.54, -.24), (.24, .20, .24), .020), fist=((-.26, -.30, -.18), (.20, .14, .22), .0115), thigh=((-.27, -.50, -.27), (.27, .28, .27), .024), shin=((-.22, -.42, -.24), (.24, .20, .36), .0125), glove=((-.27, -.60, -.27), (.27, .24, .27), .0125),
 k_chest=((-.66, -.05, -.56), (.66, 1.05, .62), .020), k_collar=((-.50, .70, -.45), (.50, 1.16, .55), .014), k_face=((-.25, -.30, -.25), (.25, .30, .25), .02), k_dome=((-.34, -.42, -.38), (.34, .50, .36), .0125), k_visor=((-.36, -.06, -.05), (.36, .38, .38), .0085), k_jaw=((-.32, -.50, -.10), (.32, .20, .36), .0105),
 k_pad=((-.40, -.68, -.52), (.56, .46, .52), .017), k_rim=((-.40, -.68, -.56), (.60, .50, .56), .0135), k_upper=((-.20, -.54, -.20), (.20, .22, .20), .022), k_fore=((-.26, -.56, -.26), (.26, .18, .26), .019), k_fist=((-.25, -.27, -.18), (.20, .10, .22), .0115), k_guard=((-.47, -.10, -.47), (.47, .37, .47), .016), k_thigh=((-.24, -.54, -.24), (.24, .26, .24), .024), k_shin=((-.22, -.57, -.22), (.22, .18, .22), .019), k_shoe=((-.18, -.16, -.22), (.18, .20, .46), .015))
if __name__ == '__main__':
    out, *names = sys.argv[1:]; os.makedirs(out, exist_ok=True)
    for n in names or A: v, t = mesh(globals()[n], *A[n]); np.savez(out+'/'+n+'.npz', v=v, t=t); print(n, len(v), len(t))
