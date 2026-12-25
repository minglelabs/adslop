"""The knitted cats of site/wool.html's newer boards, as soft shapes: ordinary Python with scikit-image (not Blender).  python cat.py <out folder>
One unit is about half the cat's height; x to its left, y up from the ground, z forward. cat.bin (see soft.py) holds three parts: the head, the sitting body, the running body; hat.bin the head and body of the
crying cat with the straw hat. A piece's number is the bone it hangs on (running: 1 2 front legs, 3 4 hind legs, 5 tail; sitting: 5 tail). Eyes, mouths, whiskers and tears are not here: the page paints them on the face."""
import sys
from soft import *
C = {k: rgb(v) for k, v in dict(fur='#f3a24c', dark='#ad5a20', cream='#fff0d6', pink='#ffbdb4', collar='#8e1713', gold='#f0b22a', nose='#e8776c', straw='#f6dc80', straw2='#d9b04c', shirt='#f7c53c', jean='#4a78c8', jean2='#2f56a4', pad='#f58f86').items()}
SW = .098
def one(k): return lambda p, n: np.broadcast_to(C[k], p.shape).copy()
def st_up(p, n): a = np.where(np.abs(n[..., 0]) > .75, p[..., 2], p[..., 0]); return a/SW, -p[..., 1]/(SW*.82)
def st_along(p, n): a = np.where(np.abs(n[..., 0]) > .7, p[..., 1], p[..., 0]); return a/SW, p[..., 2]/(SW*.82)
def band(v, c, w, soft=.018): return ss(w+soft, w-soft, np.abs(v-c))
# ---- the head, its middle at 0, 1.30, 0
def head(p):
    q = flip(p); d = many(.16, ell(p, (0, 1.32, 0), (.665, .555, .520)), ell(q, (.30, 1.13, .16), (.345, .270, .315))); return many(.07, d, ell(q, (.105, 1.100, .475), (.150, .115, .105)), ell(p, (0, 1.00, .42), (.15, .09, .10)))
def ear(p):
    q = flip(p); a, b = V(.40, 1.62, -.02), V(.565, 2.16, -.06); return ear_shape(q, a, b, (.23, -.02, .97))
def ear_shape(q, a, b, face, w=.235):
    ax = (b-a)/np.linalg.norm(b-a); L = np.linalg.norm(b-a); f = V(*face); s = np.cross(ax, f); s /= np.linalg.norm(s); f = np.cross(s, ax); r = q-a; l = r@ax; u = np.clip(l/L, -.4, 1); k = w*np.clip(1-u, .0, 1.4)**.80
    d = np.maximum(np.abs(r@s)-k, np.abs((r@f)+.10*np.clip(1-u, 0, 1))-.085)*.8; d = smax(d, np.maximum(l-L, -.25-l), .06); return smax(d, -(np.linalg.norm(np.stack([(r@s)/(w*.72), (l-.10*L)/(L*.72), ((r@f)-.115)/.13], -1), axis=-1)-1)*.10, .02)
def c_head(p, n):
    q = flip(p); c = np.broadcast_to(C['fur'], p.shape).copy(); x, y, z = q[..., 0], p[..., 1], p[..., 2]
    muzzle = ss(1.03, .93, np.hypot((x-.085)/.250, (y-1.080)/.168))*ss(.25, .35, z); blaze = ss(1.05, .85, np.hypot(x/.052, (y-1.27)/.17))*ss(.2, .35, z); chin = ss(1.0, .92, y)*ss(.1, .3, z); c = mix(c, C['cream'], np.maximum(np.maximum(muzzle, blaze), chin))
    top = ss(1.50, 1.56, y)*ss(-.30, -.20, z); s = np.maximum(band(x, 0, .030), band(x, .150-.10*(y-1.6), .028)*ss(1.55, 1.62, y)); s = s*top*ss(.80, .55, x)
    side = np.maximum(band(y-.30*(x-.5), 1.245, .021), band(y-.10*(x-.5), 1.115, .021))*ss(.455, .50, x)*ss(-.25, -.12, z); back = band(np.mod(y*2.6, 1), .5, .16, .05)*ss(-.18, -.28, z)
    return mix(c, C['dark'], np.maximum(np.maximum(s, side), back)*.9)
def c_ear(p, n):
    q = flip(p); inside = ss(-.115, -.045, 0-(q[..., 2]*.0))*0; a = V(.40, 1.62, -.02); b = V(.565, 2.16, -.06); ax = (b-a)/np.linalg.norm(b-a); f = V(.23, -.02, .97); s = np.cross(ax, f); s /= np.linalg.norm(s); f = np.cross(s, ax); r = q-a; l = (r@ax)/np.linalg.norm(b-a)
    k = ss(1.0, .86, np.hypot((r@s)/.150, (l-.12)/.60))*ss(.1, .4, n[..., 2]); return mix(np.broadcast_to(C['fur'], p.shape).copy(), C['pink'], k)
def nose(p): return ell(p, (0, 1.185, .578), (.062, .040, .040))
# ---- sitting
def torso(p):
    q = flip(p); return many(.14, cap(p, (0, .30, -.10), (0, .84, -.02), .335, .235), ell(q, (.31, .27, .00), (.235, .270, .345)), ell(p, (0, .52, .13), (.23, .33, .20)))
def legs(p): return cap(flip(p), (.135, .66, .17), (.150, .10, .33), .112, .098)
def paws(p): return ell(flip(p), (.155, .070, .395), (.118, .078, .150))
def feet(p): return ell(flip(p), (.415, .070, .300), (.122, .076, .170))
TAIL = [(.24, .13, -.26), (.52, .12, -.24), (.74, .20, -.14), (.83, .40, -.06), (.77, .62, -.02)]
def tail(p): return path(p, TAIL, [.095, .100, .108, .112, .100], .05)
def c_tail(p, n): t = np.clip((p[..., 1]-.12)/.5, 0, 1); c = mix(np.broadcast_to(C['fur'], p.shape).copy(), C['dark'], np.maximum(band(p[..., 0], .45, .035), band(p[..., 1], .27, .030)*(p[..., 0] > .6))*.9); return mix(c, C['cream'], ss(.42, .50, p[..., 1])*ss(.55, .62, p[..., 0]))
def c_torso(p, n):
    x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; c = np.broadcast_to(C['fur'], p.shape).copy(); c = mix(c, C['cream'], ss(1.05, .85, np.hypot(x/.150, (y-.52)/.33))*ss(.02, .12, z)); s = np.maximum.reduce([band(y+.35*z, v, .030) for v in (.16, .34, .52, .70)])*ss(.26, .34, x+.3*(z < -.1)); return mix(c, C['dark'], s*.85)
def ring(p, c, R, r, m=None): q = p-V(*c); q = q if m is None else q@np.asarray(m, np.float32); return np.hypot(np.hypot(q[..., 0], q[..., 2])-R, q[..., 1]*.8)-r
def collar(p): return ring(p, (0, .835, .015), .262, .050)
def tag(p): q = p-V(0, .690, .335); return smax(np.hypot(q[..., 0], q[..., 1])-.082, np.abs(q[..., 2]-.05*q[..., 1])-.022, .015)
# ---- running, seen from the side
def r_body(p): return many(.13, cap(p, (0, .62, -.52), (0, .66, .22), .245, .255), ell(p, (0, .60, -.50), (.265, .270, .270)), cap(p, (0, .70, .22), (0, .98, .42), .230, .190))
def leg(x, y, z, fz): return lambda p: cap(p, (x, y, z), (x, .135, fz), .125, .088)
def paw(x, fz): return lambda p: ell(p, (x, .080, fz+.045), (.098, .078, .140))
def r_tail(p): return path(p, [(0, .70, -.68), (0, .74, -.92), (0, .92, -1.08), (0, 1.16, -1.10), (0, 1.36, -1.00)], [.080, .088, .096, .106, .100], .05)
def c_rtail(p, n): c = mix(np.broadcast_to(C['fur'], p.shape).copy(), C['dark'], np.maximum(band(p[..., 1], .90, .035), band(p[..., 1], 1.06, .030))*.9); return mix(c, C['cream'], ss(1.15, 1.22, p[..., 1]))
def c_rbody(p, n): x, y, z = np.abs(p[..., 0]), p[..., 1], p[..., 2]; c = mix(np.broadcast_to(C['fur'], p.shape).copy(), C['cream'], ss(.47, .41, y)*ss(.95, .75, y)); s = np.maximum.reduce([band(z+.22*(y-.7), v, .034) for v in (-.58, -.38, -.18, .02)])*ss(.56, .64, y); return mix(c, C['dark'], s*.9)
def r_collar(p): return ring(p, (0, .955, .400), .215, .050, rot('x', .55))
# ---- the crying one: ears that hang, a hat with a flower, a shirt, dungarees, feet towards us
def h_ear(p): return ear_shape(flip(p), V(.50, 1.52, -.01), V(1.00, 1.36, .04), (.0, .35, .94), .215)
def c_hear(p, n): q = flip(p); return mix(np.broadcast_to(C['fur'], p.shape).copy(), C['pink'], ss(1, .8, np.hypot((q[..., 0]-.66)/.20, (q[..., 1]-1.455)/.085))*ss(.2, .5, n[..., 2])*.8)
TILT = rot('z', .21); HM = V(0, 1.56, 0)     # the hat sits aslant, lower on the left of the picture
def on_hat(p): return (p-HM)@TILT+HM
def hat(p):
    p = on_hat(p); x, y, z = p[..., 0], p[..., 1], p[..., 2]; r = np.hypot(x/.775, z/.70); by = 1.690-.235*np.clip(r, 0, 1.3)**2.0+.02*np.sin(np.arctan2(z, x)*3); brim = np.maximum(np.abs(y-by)-.042, (r-1)*.7)
    crown = smax(ell(p, (0, 1.63, -.03), (.545, .470, .500)), 1.58-y, .04); d = smin(brim*.8, crown, .10); return smax(d, -ell(p, (0, 1.36, -.02), (.62, .42, .50)), .03)
def c_hat(p, n): p = on_hat(p); y = p[..., 1]; return mix(np.broadcast_to(C['straw'], p.shape).copy(), C['straw2'], np.clip(band(y, 1.665, .030)*ss(.66, .58, np.hypot(p[..., 0], p[..., 2]))*.55+ss(1.62, 1.48, y)*.35, 0, 1))
FL = ['#e8392f', '#f58a1f', '#f8cf2e', '#6cc23c', '#3f8fe0', '#9a4fd8', '#ee6fb4']
def petals(k): a = np.radians(90+k*360/7); m = V(-.40, 1.715, .375); return lambda p: ell(on_hat(p), m+V(np.cos(a)*.105, np.sin(a)*.105, .0), (.066, .066, .040))
def eye_of(p): return ell(on_hat(p), (-.40, 1.715, .400), (.055, .055, .045))
def s_top(p): q = flip(p); return many(.08, cap(p, (0, .44, -.06), (0, .86, -.02), .310, .235), cap(q, (.235, .80, .02), (.315, .55, .16), .125, .118))
def s_pants(p): q = flip(p); return many(.10, ell(p, (0, .28, -.06), (.375, .300, .330)), cap(q, (.18, .23, .06), (.36, .20, .36), .175, .155), cap(q, (.16, .50, .21), (.17, .80, .17), .052, .045), rbox(p, (0, .50, .215), (.175, .135, .05), .04))
def c_pants(p, n): return mix(np.broadcast_to(C['jean'], p.shape).copy(), C['jean2'], np.maximum(band(p[..., 1], .375, .016)*(p[..., 2] > .1)*(np.abs(p[..., 0]) < .19), 0))
RB = ['#e8392f', '#f8cf2e', '#6cc23c', '#3f8fe0', '#9a4fd8']
def c_shirt(p, n):
    c = np.broadcast_to(C['shirt'], p.shape).copy()
    for i, k in enumerate(RB): c = mix(c, rgb(k), band(p[..., 1], .755-.030*i, .013, .006)*(p[..., 2] > .05)*(np.abs(p[..., 0]) < .17))
    return c
def s_arms(p): return cap(flip(p), (.310, .56, .16), (.140, .17, .42), .096, .088)
def c_arm(p, n): return mix(np.broadcast_to(C['fur'], p.shape).copy(), C['dark'], np.maximum.reduce([band(p[..., 1], v, .022) for v in (.25, .35, .45)])*.85)
def s_paws(p): return ell(flip(p), (.128, .105, .465), (.100, .095, .115))
def s_shins(p): return cap(flip(p), (.36, .19, .36), (.46, .17, .50), .118, .115)
def s_feet(p): return ell(flip(p), (.485, .190, .590), (.155, .185, .105))
def c_feet(p, n):
    q = flip(p); x, y = q[..., 0]-.485, p[..., 1]-.190; k = ss(1.1, .9, np.hypot(x/.068, (y+.045)/.058))
    for a in (-.085, -.030, .030, .085): k = np.maximum(k, ss(1.15, .85, np.hypot((x-a)/.026, (y-.080+abs(a)*.35)/.032)))
    return mix(np.broadcast_to(C['cream'], p.shape).copy(), C['pad'], k*ss(.3, .6, n[..., 2]))
def s_tail(p): q = p*V(-1, 1, 1); return path(q, [(.24, .13, -.26), (.60, .13, -.20), (.84, .26, -.10), (.92, .48, -.04), (.86, .68, .0)], [.105, .115, .130, .135, .115], .05)
def c_stail(p, n): c = mix(np.broadcast_to(C['fur'], p.shape).copy(), C['dark'], np.maximum(band(p[..., 0], -.55, .035), band(p[..., 1], .33, .030)*(p[..., 0] < -.7))*.9); return mix(c, C['cream'], ss(.48, .56, p[..., 1]))
B = lambda lo, hi: (lo, hi)
def P(f, lo, hi, step, col, st=st_up, knit=.62, num=0): return (f, lo, hi, step, one(col) if isinstance(col, str) else col, st, knit, num)
HEAD = dict(head=P(head, (-.74, .72, -.62), (.74, 1.94, .68), .040, c_head), ear=P(ear, (-.92, 1.28, -.30), (.92, 2.26, .22), .034, c_ear, knit=.5), nose=P(nose, (-.1, 1.12, .5), (.1, 1.25, .65), .020, 'nose', knit=0))
SIT = dict(torso=P(torso, (-.62, -.05, -.52), (.62, 1.12, .46), .045, c_torso), legs=P(legs, (-.30, -.02, .0), (.30, .82, .48), .038, 'fur'), paws=P(paws, (-.32, -.04, .2), (.32, .18, .60), .032, 'cream'), feet=P(feet, (-.58, -.04, .08), (.58, .18, .52), .032, 'cream'), tail=P(tail, (.08, -.02, -.42), (1.0, .78, .12), .034, c_tail, num=5),
    collar=P(collar, (-.36, .74, -.36), (.36, .94, .38), .026, 'collar', knit=.4), tag=P(tag, (-.12, .58, .26), (.12, .80, .40), .018, 'gold', knit=0))
RUN = dict(body=P(r_body, (-.36, .28, -.86), (.36, 1.26, .70), .045, c_rbody, st_along), tail=P(r_tail, (-.14, .56, -1.26), (.14, 1.50, -.56), .034, c_rtail, num=5), collar=P(r_collar, (-.32, .68, .08), (.32, 1.22, .72), .028, 'collar', knit=.4))
for i, (x, y, z, fz) in enumerate(((-.15, .56, .20, .26), (.15, .56, .20, .26), (-.16, .54, -.50, -.54), (.16, .54, -.50, -.54))): RUN['leg%d' % i] = P(leg(x, y, z, fz), (x-.16, 0, min(z, fz)-.18), (x+.16, .72, max(z, fz)+.18), .036, 'fur', num=i+1); RUN['paw%d' % i] = P(paw(x, fz), (x-.12, -.03, fz-.14), (x+.12, .18, fz+.22), .032, 'cream', num=i+1)
HHEAD = dict(head=HEAD['head'], nose=HEAD['nose'], ear=P(h_ear, (-1.10, 1.06, -.20), (1.10, 1.76, .24), .034, c_hear, knit=.5), hat=P(hat, (-.98, 1.30, -.88), (.98, 2.16, .84), .040, c_hat, knit=.75), eye=P(eye_of, (-.55, 1.50, .32), (-.25, 1.78, .47), .020, 'gold', knit=.2))
for k in range(7): HHEAD['petal%d' % k] = P(petals(k), (-.66, 1.40, .28), (-.14, 1.88, .46), .024, lambda p, n, c=rgb(FL[k]): np.broadcast_to(c, p.shape).copy(), knit=.3)
HSIT = dict(top=P(s_top, (-.48, .10, -.42), (.48, 1.12, .34), .040, c_shirt), pants=P(s_pants, (-.56, -.06, -.44), (.56, .88, .56), .040, c_pants, knit=.45), arms=P(s_arms, (-.44, .06, .04), (.44, .68, .54), .034, c_arm), paws=P(s_paws, (-.26, -.02, .32), (.26, .22, .60), .030, 'cream'), shins=P(s_shins, (-.60, .02, .20), (.60, .34, .66), .034, 'fur'), feet=P(s_feet, (-.68, -.02, .46), (.68, .40, .72), .026, c_feet, knit=.35), tail=P(s_tail, (-1.10, -.02, -.42), (-.08, .84, .16), .036, c_stail, num=5))
if __name__ == '__main__': write(sys.argv[1]+'/cat.bin', *[build(b) for b in (HEAD, SIT, RUN)]); write(sys.argv[1]+'/hat.bin', *[build(b) for b in (HHEAD, HSIT)])
