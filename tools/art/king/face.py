"""The board's face at the start of the game, put together from the packed pictures just as the page does it (faces() in site/king.html): python face.py <stones.json> <root with site/> <folder>
Writes board.png, and pile.png (with pile.json: where it goes), the stones as stones() in the page draws them."""
import sys, json, re, os, numpy as np; from PIL import Image, ImageDraw
J = json.load(open(sys.argv[1])); R = sys.argv[2]; h = open(R+'/site/king.html').read(); art = json.loads(re.search(r'/\*ART\*/(.*?)/\*END\*/', h, re.S).group(1)); A = art['bits']; im = Image.open(R+'/site/assets/king/bits.webp').convert('RGBA'); W, H = im.size
C, Rw, T, K = 12, 8, 35.25, 6; o = Image.new('RGBA', (round(C*T*K), round(Rw*T*K)), (20, 14, 12, 255)); BW, BH = C*T+24, Rw*T+24
def crop(s, a, b, p, q): u = lambda i, j, t: s[i]+(s[j]-s[i])*t; return im.crop((u(0, 2, a)*W, u(1, 3, p)*H, u(0, 2, b)*W, u(1, 3, q)*H))
G = J['tiles']; at = lambda i: (i % C, i//C); box = lambda c, r: (round(c*T*K), round(r*T*K), round((c+1)*T*K), round((r+1)*T*K))
d = Image.new('RGBA', o.size); D = ImageDraw.Draw(d)
for i in range(C*Rw):
    c, r = at(i); b = box(c, r)
    if c < C-1: D.rectangle((b[2]-K, b[1], b[2]+K, b[3]), fill=(26, 18, 15, 204))
    if r < Rw-1: D.rectangle((b[0], b[3]-K, b[2], b[3]+K), fill=(26, 18, 15, 204))
o.alpha_composite(d)
for i in range(C*Rw):
    c, r = at(i); b = box(c, r); s = A['t%d' % ((r % 2)*2+c % 2)]; g = crop(s, (12+c*T)/BW, (12+c*T+T)/BW, (12+r*T)/BH, (12+r*T+T)/BH).resize((b[2]-b[0], b[3]-b[1]), Image.LANCZOS); o.alpha_composite(g, b[:2])
for i in range(C*Rw):
    c, r = at(i); s = A['p%d' % G[i]]; g = crop(s, 0, 1, 0, 1).resize((round((s[6]-s[4])*K), round((s[7]-s[5])*K)), Image.LANCZOS); x, y = round(((c+.5)*T+s[4])*K), round(((r+.5)*T+s[5])*K); t = Image.new('RGBA', o.size); t.paste(g, (x, y)); o = Image.alpha_composite(o, t)
o.convert('RGB').save(sys.argv[3]+'/board.png'); print(o.size)
# ---- the stones
CX, CY, ZF, K, M32 = 325.5, 409.4, 1.022, 4, 0xffffffff; X0, Y0, X1, Y1 = 96, -420, 560, 452
def imul(a, b): return (a*b) & M32
def hash_(i): i &= M32; i = imul(i ^ i >> 15, 0x2c1b3c6d); i = imul(i ^ i >> 12, 0x297a2d39); return (i ^ i >> 15)/4294967296
P = Image.open(R+'/site/assets/king/pebbles.webp').convert('RGBA'); c = P.width//8; L = np.asarray(Image.open(R+'/site/assets/king/light.webp').convert('RGB')).astype(np.float32)/255; l0, t0, l1, t1 = art['light']
S = [(CX+(x-CX)*ZF, CY+(y-CY)*ZF, r, i) for x, y, r, i in J['stones']]; k = K/2; o = Image.new('RGBA', (round((X1-X0)*K), round((Y1-Y0)*K))); D = ImageDraw.Draw(o)
for x, y, r, i in S: q = r*1.55; D.ellipse([(x-q-X0)*K, (y-q-Y0)*K, (x+q-X0)*K, (y+q-Y0)*K], fill=(8, 6, 8, 255))
def put(x, y, r, p, tint):
    global o
    w = round(3*r*1.25*K); g = np.asarray(P.crop(((p & 7)*c, (p >> 3)*c, (p & 7)*c+c, (p >> 3)*c+c)).resize((w, w), Image.LANCZOS)).astype(np.float32).copy()
    lx, ly = min(max((x-l0)/(l1-l0), 0), .999)*L.shape[1], min(max((y-t0)/(t1-t0), 0), .999)*L.shape[0]; g[..., :3] *= np.array(tint)*L[int(ly), int(lx)]*1.34; g = Image.fromarray(np.clip(g, 0, 255).astype(np.uint8), 'RGBA'); a, b = round((x-X0)*K-w/2), round((y-Y0)*K-w/2)
    if a > -w and b > -w and a < o.width and b < o.height: t = Image.new('RGBA', (w, w)); t.paste(o.crop((a, b, a+w, b+w))); t.alpha_composite(g); o.paste(t, (a, b))
for x, y, i, v in J['deeper']: put(CX+(x-CX)*ZF, CY+(y-CY)*ZF, 7.4/1.25, i, (v, v*.98, v*.97))      # the stones behind the stones
for x, y, r, i in S: v = .93+hash_((i & 255)+7)*.11; put(x, y, r, i & 63, (v, v*.99, v*.965))
o.save(sys.argv[3]+'/pile.png'); json.dump([X0, Y0, X1, Y1], open(sys.argv[3]+'/pile.json', 'w')); print(o.size, min(y for _, y, _, _ in S))
