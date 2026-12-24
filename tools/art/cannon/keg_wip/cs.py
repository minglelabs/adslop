# ./py.sh cs.py out.png zoom cols x0,y0,x1,y1 a56.9 mine1 ...   (a<t> = the ad at t, else shots/<name>.png turned into the ad frames' Display-P3 numbers); boxes in 720x896
import sys,os,numpy as np
from PIL import Image,ImageDraw
out,k,cols=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]); box=[float(v) for v in sys.argv[4].split(',')]; L=sys.argv[5:]
M=np.array([[.8224621,.1775380,0],[.0331941,.9668058,0],[.0170827,.0723974,.9105199]])   # linear sRGB -> linear P3
def lin(c): return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def enc(c): c=np.clip(c,0,1); return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
def ad(t):
    for p in ('f_%s.png'%t,'h/%s.png'%t):
        if os.path.exists(p): return Image.open(p).convert('RGB').resize((1440,1792),Image.LANCZOS)
    raise SystemExit('no frame '+t)
def me(n): a=np.asarray(Image.open('shots/%s.png'%n).convert('RGB'),float)/255; return Image.fromarray((enc(lin(a)@M.T)*255+.5).astype('uint8')).resize((1440,1792),Image.LANCZOS)
W=int((box[2]-box[0])*k); H=int((box[3]-box[1])*k); rows=-(-len(L)//cols); O=Image.new('RGB',(cols*W,rows*H))
for i,n in enumerate(L):
    im=ad(n[1:]) if n[0]=='a' and n[1:2].isdigit() and '.' in n else me(n); im=im.crop([int(v*2) for v in box]).resize((W,H),Image.LANCZOS); O.paste(im,(i%cols*W,i//cols*H)); ImageDraw.Draw(O).text((i%cols*W+4,i//cols*H+4),n,fill=(255,255,0))
O.save(out); print(O.size)
