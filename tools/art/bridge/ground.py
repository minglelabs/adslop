"""Everything of the bridge that is a flat picture: the road, its beams, the two paper columns with the drawings on them, the sky and the haze behind the city, fire and tracers.
  python3 tools/art/bridge/ground.py <city.png> <folder of film.py's pictures> <out folder>      (needs numpy, scipy and Pillow)"""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter as blur, map_coordinates
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from atlas import webp
def hexc(c): return np.array([int(c[i:i+2], 16) for i in (1, 3, 5)], np.float32)/255
def ss(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def mix(a, b, k): k = np.asarray(k)[..., None] if np.ndim(k) else k; return a*(1-k)+b*k
def cloud(h, w, seed, beta=2., lo=1., hi=1e9, ax=1.):
    """noise that repeats at all four edges: beta = how much the large shapes prevail, lo and hi = the waves per picture that count, ax = drawn out along x. Mean 0, spread 1"""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.standard_normal((h, w))); fy = np.fft.fftfreq(h)[:, None]*h; fx = np.fft.rfftfreq(w)[None]*w*(h/w)*ax; k = np.hypot(fy, fx); k[0, 0] = 1
    f *= k**(-beta/2)*(k >= lo)*(k <= hi); f[0, 0] = 0; o = np.fft.irfft2(f, (h, w)); return ((o-o.mean())/o.std()).astype(np.float32)
def save(a, path, q=86):
    a = np.clip(a, 0, 1); im = Image.fromarray((a*255+.5).astype(np.uint8), 'RGBA' if a.shape[2] == 4 else 'RGB'); print(os.path.basename(path), im.size, webp(im, path, q)//1024, 'KB')
# ---- the road. R picture points per unit; the picture repeats along the road
R = 1024/9.2; H, W = 2048, 1024; LEN = H/R
def cracks(h, w, n, seed, long=(6, 22), wide=1.6):
    r = np.random.default_rng(seed); k = 2; im = Image.new('L', (w*k, h*k)); d = ImageDraw.Draw(im)
    def go(x, y, a, m, b, depth):
        for i in range(m):
            a += r.normal(0, .34); l = r.uniform(5, 15)*k; X, Y = x+math.cos(a)*l, y+math.sin(a)*l; t = b*(1-i/m*.7)*r.uniform(.6, 1.2)
            for o in (-h*k, 0, h*k): d.line((x, y+o, X, Y+o), fill=int(255*min(1, .45+.4*t)), width=max(1, round(t*k)))
            x, y = X, Y
            if depth and r.random() < .16: go(x, y, a+r.choice((-1, 1))*r.uniform(.5, 1.2), m//2, b*.7, depth-1)
    for _ in range(n): go(r.uniform(.06, .94)*w*k, r.uniform(0, h)*k, r.uniform(0, 6.3), int(r.integers(*long)), wide*r.uniform(.5, 1.1), 2)
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(np.float32)/255
def asphalt(h, w, seed, n=16, base='#b3a7a2', deep='#988c86'):
    x = (np.arange(w)/w)[None]; big = cloud(h, w, seed, 2.6, 1, 40); mid = cloud(h, w, seed+1, 1.7, 5, 160); fine = cloud(h, w, seed+2, .35, 90); r = np.random.default_rng(seed+3)
    c = mix(hexc(base), hexc(deep), ss(-1.7, 2.3, big*.8+mid*.6))*np.array([1.10, 1.085, 1.075]); c = c*(1+.022*mid+.040*fine)[..., None]
    grit = r.random((h, w)); g = blur((grit > .985).astype(np.float32), .62, mode='wrap')*2.0; b = blur((grit < .020).astype(np.float32), .70, mode='wrap')*2.2; c = c*(1-.30*np.clip(b, 0, 1))[..., None]+.16*np.clip(g, 0, 1)[..., None]
    pits = ss(1.75, 2.6, cloud(h, w, seed+4, 1.0, 40, 330)); c *= (1-.20*pits)[..., None]
    k = cracks(h, w, n, seed+5); c = c*(1-.50*k)[..., None]+.05*np.roll(k, (1, 1), (0, 1))[..., None]*(1-k)[..., None]
    stain = ss(1.3, 3.6, cloud(h, w, seed+6, 3.0, 2, 40)+.25*mid); c = mix(c, c*hexc('#cfc3b6')[None]*1.02, stain*.55)
    for cx in (.25, .75): c *= (1-.045*np.exp(-((np.minimum(abs(x-cx+.085), abs(x-cx-.085)))/.030)**2)*(1+.3*mid))[..., None]
    return c, mid, fine
def wear(h, w, seed, lo=.0): return ss(-.9, .5, cloud(h, w, seed, 1.5, 6, 300)*.8+cloud(h, w, seed+1, .6, 60)*.45+lo)
def hazard(c, x0, x1, seed, flip=1):
    """the orange strip with slanting dark bars, worn"""
    h, w = c.shape[:2]; yy, xx = np.mgrid[:h, :w].astype(np.float32); n = round(h/R/.30); s = ((yy/h*n+flip*(xx-x0*R)/R*1.35) % 1); bar = ss(.02, .07, s)*(1-ss(.50, .55, s)); m = ss(x0*R-.8, x0*R+.8, xx)*(1-ss(x1*R-.8, x1*R+.8, xx)); k = wear(h, w, seed, .9); col = mix(hexc('#c5934e'), hexc('#5a4a40'), bar)*(1+.05*cloud(h, w, seed+3, 1, 20))[..., None]
    return mix(c, mix(c, col, .88), m*(.30+.70*k))
def shade(c, x, k, soft): xx = (np.arange(c.shape[1])/R)[None]; return c*(1-(1-np.array([.60, .575, .64], np.float32))*(k*ss(x-soft, x+soft, xx))[..., None])
def grime(c, x, w_, k): xx = (np.arange(c.shape[1])/R)[None]; return c*(1-k*np.exp(-np.maximum(0, (xx-x) if w_ > 0 else (x-xx))/abs(w_)))[..., None]
def road():
    c, mid, fine = asphalt(H, W, 5); xx = (np.arange(W)/R)[None]-4.6
    for s in (-1, 1): m = ss(.050, .062, abs(xx-s*.135)); c = mix(c, mix(c, hexc('#cf9c74'), .62), (1-m)*(.35+.65*wear(H, W, 40+s, .4)))
    c = grime(grime(c, .10, .34, .22), 9.1, -.34, .22); c = hazard(hazard(c, .10, .44, 21, 1), 8.76, 9.10, 27, -1); return shade(c, 9.2-.70, 1., .035)
def first():
    c, mid, fine = asphalt(H, W, 71, 12, '#b1a5a0', '#958882'); yy, xx = np.mgrid[:H, :W].astype(np.float32); xx = xx/R-4.6; yy /= R
    s = (yy % (LEN/4)); m = (1-ss(.085, .10, abs(xx)))*ss(.0, .05, s)*(1-ss(2.35, 2.42, s)); c = mix(c, mix(c, hexc('#ece6e0'), .82), m*(.14+.86*wear(H, W, 80, .15)))
    # the railing's shadow: rail, bars and posts, thrown to the left and up the road
    k = 2; im = Image.new('L', (W*k, H*k)); d = ImageDraw.Draw(im); X = lambda h: (9.05-h*.90)*R*k; n = 64
    for o in (-H*k, 0, H*k):
        for i in range(n): y = i/n*H*k+o; post = i % 8 == 0; top = 1.42 if post else 1.10; d.line((X(0), y, X(top), y-top*.40*R*k), fill=255, width=round((.13 if post else .05)*R*k))
    for h, t in ((1.12, .10), (.90, .045), (.16, .06)): d.rectangle((X(h)-t*R*k/2, 0, X(h)+t*R*k/2, H*k), fill=255)
    m = blur(np.asarray(im.resize((W, H), Image.BOX)).astype(np.float32)/255, (2.6, 2.6), mode='wrap'); m = np.maximum(m, ss(9.2-.34, 9.2-.30, xx+4.6)); c = c*(1-(1-np.array([.60, .575, .66], np.float32))*m[..., None])
    return grime(grime(c, .0, .30, .25), 9.2, -.30, .15)
def ramp():
    w = 448; c, mid, fine = asphalt(H, w, 131, 9); T = w/R; c = grime(grime(c, .0, .26, .25), T, -.26, .25); c = hazard(hazard(c, .10, .38, 141, 1), T-.38, T-.10, 147, -1); return shade(c, T-.72, 1., .035)
# ---- steel: the beams' tops and inner sides, and plate for posts and brackets
def beam_top():
    h, w = 128, 1024; g = cloud(h, w, 3, 2.2, 1, 200, 9); m = cloud(h, w, 4, 3.0, 1, 30); c = mix(hexc('#c2ad8f'), hexc('#a38c70'), ss(-1.8, 2., g*.6+m*.8)); c *= (1+.018*cloud(h, w, 6, .8, 20))[..., None]; y = (np.arange(h)/h)[:, None]
    c = mix(c, hexc('#5c4534'), ss(1.7, 3.2, cloud(h, w, 9, 2.6, 2, 60, 3))*.35); c *= (1-.42*np.exp(-np.minimum(y, 1-y)/.035))[..., None]; c = mix(c, hexc('#dfcdb0'), np.exp(-((y-.075)/.022)**2)*.45); x = (np.arange(w)/w*2 % 1)[None]; return c*(1-.35*np.exp(-(np.minimum(x, 1-x)/.006)**2))[..., None]
def beam_side():
    h, w = 192, 1024; y = (np.arange(h)/h)[:, None]; g = cloud(h, w, 13, 2.2, 1, 200, 4); c = mix(hexc('#84614e'), hexc('#5a4034'), ss(-1.5, 1.9, g)); c = mix(c, hexc('#8f5a3a'), ss(1.2, 2.6, cloud(h, w, 15, 2.4, 3, 100))*.55); c *= (1+.06*cloud(h, w, 16, .5, 50))[..., None]
    x = (np.arange(w)/w*8 % 1)[None]; rib = np.exp(-((x-.5)/.030)**2); c = c*(1+.22*np.exp(-((x-.472)/.012)**2)-.42*np.exp(-((x-.548)/.022)**2))[..., None]; c = mix(c, c*1.12, rib*.5); c *= (1-.55*ss(.60, 1.0, y)-.10*(1-ss(.0, .10, y)))[..., None]; c = mix(c, hexc('#a88a6c'), np.exp(-((y-.055)/.035)**2)*.75); c *= (1-.5*np.exp(-((y-.135)/.022)**2))[..., None]
    for u in (.43, .57):
        for v in (.24, .55): d = np.hypot((x-u)*w/8, (y-v)*h); c = c*(1-.4*np.exp(-((d-4.4)/1.7)**2))[..., None]+.16*np.exp(-(np.hypot((x-u)*w/8+1.2, (y-v)*h+1.2)/2.0)**2)[..., None]
    return c
def plate():
    h = w = 256; c = mix(hexc('#6a5347'), hexc('#3d2f29'), ss(-1.6, 1.7, cloud(h, w, 23, 1.8))); c = mix(c, hexc('#8a5c3e'), ss(1.0, 2.0, cloud(h, w, 24, 1.7, 3, 90))*.65); c *= (1+.06*cloud(h, w, 25, .5, 30))[..., None]; y, x = np.mgrid[:h, :w]/h; e = np.minimum(np.minimum(x, 1-x), np.minimum(y, 1-y)); c *= (1-.35*np.exp(-e/.05))[..., None]; c = mix(c, hexc('#c0a184'), np.exp(-((e-.03)/.010)**2)*.35)
    for u in (.16, .84):
        for v in (.16, .5, .84): d = np.hypot(x-u, y-v)*h; c = c*(1-.45*np.exp(-((d-6.5)/2.2)**2))[..., None]+.20*np.exp(-(np.hypot(x-u+.007, y-v+.007)*h/3.2)**2)[..., None]
    return c
# ---- a column: hundreds of sheets of white paper with a wavy edge, one drawing printed across the edges of all of them
RV, FL = 2.02, 28
def column(hh, h, w, art, ppu, foot, cx, scale, wide, seed, low=.05):
    """hh = its height in units. The drawing stands on the ground in the middle of the picture; art's points per unit times scale = its size"""
    y = hh*(1-(np.arange(h)+.5)/h)[:, None]; a = ((np.arange(w)+.5)/w-.5)[None]*2*np.pi; r = np.random.default_rng(seed); n = round(hh/.062); s = np.clip((y/hh*n).astype(int), 0, n-1); f = y/hh*n % 1
    slip = r.normal(0, .0028, n)[s]; fl = np.abs(np.sin((a+slip)*FL/2)); light = .80+.20*np.clip(np.sin(a+.75), -1, 1); tone = .5+.5*light*(.80+.20*ss(.0, .55, fl))*1.0; tone = tone*(1-.17*(1-ss(.0, .34, fl)))
    tone = tone*(1+r.normal(0, .016, n)[s])*(1-.17*(1-ss(.06, .22, f))*r.uniform(.4, 1.4, n)[s])*(1+.05*ss(.60, .95, f)); gap = r.random(n) < .10; tone = tone*(1-.12*gap[s]*(1-ss(.10, .34, f)))
    c = np.array([1.0, .985, .985])*np.ones((h, w, 1)); c = c*tone[..., None]; c = mix(c, c*np.array([.90, .93, 1.04]), np.clip(-np.sin(a+.4), 0, 1)*np.ones((h, 1))*.8)
    g = np.asarray(art.convert('RGBA')).astype(np.float32)/255; al = g[..., 3]; lum = g[..., :3]@np.array([.45, .40, .15], np.float32); lum = np.where(al > .02, lum/np.maximum(al, .02), 0)*1.0; mean = blur(lum*al, 34)/np.maximum(blur(al, 34), .02); loc = np.clip(.50+(lum-mean)*3.4+(mean-.32)*.9, 0, 1); loc = ss(.30, .80, loc)
    x = np.clip(np.sin(a), -1, 1)*RV/wide; px = cx+x/scale*ppu; py = foot-(y-low)/scale*ppu; front = (np.cos(a) > .05).astype(np.float32)
    wob = .012*np.sin(a*FL)*ppu/scale; A = map_coordinates(al, [np.broadcast_to(py+wob, (h, w)), np.broadcast_to(px, (h, w))], order=1, cval=0); L_ = map_coordinates(loc, [np.broadcast_to(py+wob, (h, w)), np.broadcast_to(px, (h, w))], order=1, cval=0); A = ss(.35, .65, A)*front
    dark = np.clip(1-L_, 0, 1); line = ss(.10, .30, f)*(1-ss(.93, 1., f)); ink = A*np.clip(dark*1.15, 0, .96)*(.12+.88*line); return mix(c, hexc('#2c2429')*(.9+.2*tone[..., None]), ink)
def lid():
    n = 512; y, x = np.mgrid[:n, :n]/n*2-1; r = np.hypot(x, y); a = np.arctan2(y, x); R0 = np.random.default_rng(8); c = np.ones((n, n))
    for i in range(7): k = .97-.028*i+.012*np.sin(a*(3+i)+i*2)+.014*np.abs(np.sin(a*FL/2+i*.8)); c = c*(1-.085*np.exp(-np.maximum(0, r-k)/.030)*(r > k))
    c = c*(1-.05*ss(.3, 1., x*-.7+y*-.2))*(1+.012*cloud(n, n, 31, 1.6)); return c[..., None]*np.array([1., .985, .98])
# ---- sky and haze
def sky(city):
    im = np.asarray(Image.open(city).convert('RGBA')).astype(np.float32)/255; more = round(im.shape[0]*12/62); im = np.pad(im, ((more, 0), (0, 0), (0, 0))); h, w = im.shape[:2]; el = (24-74*(np.arange(h)+.5)/h)[:, None]   # the city reaches 12 degrees up, the sky twice as far; az = (-52+104*(np.arange(w)+.5)/w)[None]
    def ramp_(stops): e = np.array([s[0] for s in stops]); C = np.stack([hexc(s[1]) for s in stops]); return np.stack([np.interp(-el[:, 0], -e, C[:, i]) for i in range(3)], 1)[:, None]
    c = ramp_([(24, '#84bfdf'), (12, '#93cbe3'), (8, '#a6d5e8'), (4, '#bfe0f1'), (0, '#d2e4f4'), (-5, '#bccfe8'), (-11, '#98acd3'), (-18, '#7c8fc0'), (-27, '#6678ae'), (-38, '#5568a0'), (-50, '#4d5f97')])*np.ones((h, w, 1), np.float32)
    n = cloud(h, w, 51, 3.9, 2, 90, .55); n2 = cloud(h, w, 52, 3.6, 3, 110, .8); q = np.stack(np.meshgrid(np.arange(h), np.arange(w), indexing='ij'), 0).astype(np.float32); warp = map_coordinates(n, [q[0]+26*n2, q[1]+44*n2], order=1, mode='wrap'); up = ss(-2, 3, el)
    # brushed white clouds above the horizon, a bank of cumulus standing on it
    c = mix(c, np.array([.985, .99, 1.]), np.clip(ss(.1, 2.1, warp)*up*.85, 0, 1)); bank = ss(.0, .9, map_coordinates(n2, [q[0]*1.6, q[1]*1.1], order=1, mode='wrap')*.9+n*.5-np.maximum(0, el-1.5)*.55)*ss(-3.5, .5, el); c = mix(c, np.array([.97, .98, 1.]), bank*.62)
    a = im[..., 3:]; rgb = np.where(a > .004, im[..., :3]/np.maximum(a, .004), 0); g = rgb.mean(2, keepdims=True); rgb = np.clip(g+(rgb-g)*.55, 0, 1)*np.array([.60, .70, .84])*(.88-.14*ss(-14, -30, el))[..., None]; k = a*.94
    c = c*(1-k)+np.clip(rgb, 0, 1)*k; fog = ss(-.4, 2.2, warp*.8+n2*.35)*ss(1, -5, el)*(.18+.20*ss(-10, -30, el)); c = mix(c, c*.55+hexc('#a9b6dc')*.45, np.clip(fog, 0, .7)); return c.astype(np.float32)
# ---- fire: light on black, the game adds it to the picture
def heat(t):
    t = np.clip(t, 0, 1)[..., None]; C = [(0, '#000000'), (.16, '#5a1206'), (.34, '#d23a10'), (.52, '#ff7a1c'), (.70, '#ffbe4a'), (.86, '#fff0b8'), (1, '#ffffff')]; e = np.array([k for k, _ in C]); V = np.stack([hexc(c) for _, c in C]); return np.stack([np.interp(t[..., 0], e, V[:, i]) for i in range(3)], -1)
def fire(n=192):
    """top two rows: a puff that bursts and fades, eight pictures each; third: tongues of flame; fourth: splashes of sparks"""
    o = np.zeros((n*4, n*8, 4), np.float32); y, x = np.mgrid[:n, :n]/n*2-1; r = np.hypot(x, y); a = np.arctan2(y, x)
    for s in range(2):
        N = [cloud(256, 256, 200+s*9+i, 3.1, 3, 40) for i in range(3)]; q = np.mgrid[:n, :n].astype(np.float32)
        for i in range(8):
            t = i/7; m = map_coordinates(N[0], [q[0]+t*26+N[1][:n, :n]*11, q[1]+N[2][:n, :n]*11], order=1, mode='wrap'); m2 = map_coordinates(N[1], [q[0]*2+t*40, q[1]*2], order=1, mode='wrap'); R1 = .42+.46*t**.6; d = 1-r/R1; v = np.clip(d*2.0+(.30*m+.18*m2)*ss(-.1, .5, d+.3)-t*.62, 0, 2)*ss(1., .80, r); hot = np.clip(v*(1.05-.55*t), 0, 1); al = ss(.02, .42, v)*(1-t**2.2)*ss(1., .84, r); c = heat(hot*(.35+.65*al))*al[..., None]; o[s*n:(s+1)*n, i*n:(i+1)*n] = np.dstack([c, al*(.18+.62*t)])
    for i in range(8):
        N1, N2 = cloud(256, 256, 260+i, 3.1, 3, 40)[:n, :n], cloud(256, 256, 280+i, 3.0, 2, 14)[:n, :n]; u = (1-y)/2; w = .46*np.sin(np.pi*np.clip(u*.86+.10, 0, 1))**.8*(1-u*.62); d = 1-np.abs(x+.16*N2*u)/np.maximum(w, .02); v = np.clip(d*1.35+.30*N1*ss(-.2, .4, d)-u*.72, 0, 1.4); al = ss(.03, .40, v)*ss(0., .22, u-.10*x*x*4)*ss(1., .90, u); c = heat(np.clip(v*1.05-.15*u, 0, 1))*al[..., None]; o[2*n:3*n, i*n:(i+1)*n] = np.dstack([c, al*.35])
        rg = np.random.default_rng(300+i); k = 3; im = Image.new('L', (n*k, n*k)); dr = ImageDraw.Draw(im); core = Image.new('L', (n*k, n*k)); dc = ImageDraw.Draw(core)
        for _ in range(34):
            b = rg.uniform(0, 6.283); r0 = rg.uniform(.05, .35); r1 = min(.96, r0+rg.uniform(.10, .55)); p = [n*k/2*(1+math.cos(b)*r0), n*k/2*(1+math.sin(b)*r0), n*k/2*(1+math.cos(b)*r1), n*k/2*(1+math.sin(b)*r1)]; wd = rg.uniform(1.2, 4.2)*k*.6; dr.line(p, fill=int(rg.uniform(120, 255)), width=round(wd)); dc.line(p, fill=255, width=max(1, round(wd*.35)))
        g = lambda q_, s_: blur(np.asarray(q_.resize((n, n), Image.BOX)).astype(np.float32)/255, s_); L_ = g(im, 1.6); C_ = g(core, .6); h_ = np.exp(-(r/.26)**2); v = np.clip(L_*.62+C_*.9+h_*1.1, 0, 1); o[3*n:, i*n:(i+1)*n] = np.dstack([heat(v)*ss(1., .9, r)[..., None], v*.15])
    return o
def bolt():
    """a tracer: a drop of white light, thick in front, thin behind, in a rosy glow"""
    h, w = 256, 64; y, x = np.mgrid[:h, :w]; v = y/h; x = (x+.5)/w*2-1; rad = np.where(v < .16, np.sqrt(np.clip(1-((.16-v)/.10)**2, 0, 1)), 1-ss(.16, .98, v)**.8); core = np.clip(1-np.abs(x)/np.maximum(.30*rad, .004), 0, 1); core = ss(0., .5, core)*(rad > .01); glow = np.exp(-(np.abs(x)/np.maximum(.34*rad+.10, .02))**2)*ss(.0, .10, v)*(1-ss(.55, 1., v)); c = core[..., None]*np.array([1., .97, .92])+glow[..., None]*np.array([1., .42, .30])*.62*(1-ss(.8, 1., abs(x)))[..., None]; return np.dstack([np.clip(c, 0, 1), np.clip(core*.9+glow*.10, 0, 1)])
if __name__ == '__main__':
    city, film, out = sys.argv[1:4]; import json; B = json.load(open(film+'/prints.json')); P = lambda n: Image.open('%s/%s.png' % (film, n)); os.makedirs(out, exist_ok=True); j = lambda n: out+'/'+n+'.webp'; only = sys.argv[4:]
    J = dict(road=lambda: save(road(), j('road'), 84), first=lambda: save(first(), j('first'), 84), ramp=lambda: save(ramp(), j('ramp'), 84), beam=lambda: (save(beam_top(), j('beam_top')), save(beam_side(), j('beam_side')), save(plate(), j('plate'))), tall=lambda: save(column(7.1, 1024, 2048, P('p_wolf'), B['p_wolf'][0], B['p_wolf'][2], B['p_wolf'][1], 3.40, .86, 5), j('tall'), 88), short=lambda: save(column(2.1, 384, 2048, P('p_man'), B['p_man'][0], B['p_man'][2], B['p_man'][1], 1.02, 1., 6), j('short'), 88), lid=lambda: save(lid(), j('lid')), sky=lambda: save(sky(city), j('sky'), 82), fire=lambda: save(fire()[..., :3], j('fire'), 90), bolt=lambda: save(bolt()[..., :3], j('bolt'), 92))
    for n in only or J: J[n]()
