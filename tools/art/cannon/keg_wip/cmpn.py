"""cmpn.py out.png n k t[:x0,y0,x1,y1] ...   the ad's frame at t on the left, my screenshot on the right; n = how many of the newest screenshots to use, in the order of their grey mark; a t with '=i' takes screenshot i"""
import sys,glob,os
from PIL import Image,ImageDraw
D='/Users/nam/.claude/projects/-Users-nam-adslop/baabf912-af52-455b-a4b5-88309ddba7b2/tool-results/'
out,n,k,*a=sys.argv[1:]; n=int(n); k=float(k)
S=sorted(glob.glob(D+'mcp-Claude_Browser-blob-*.jpg'),key=os.path.getmtime)[-n:]
S.sort(key=lambda f:Image.open(f).convert('L').resize((720,896)).getpixel((5,5)))
rows=[]
for i,t in enumerate(a):
    b=None
    if '=' in t: t,j=t.split('='); i=int(j)
    if ':' in t: t,b=t.split(':'); b=[int(v) for v in b.split(',')]
    b=b or [0,0,720,896]; p='h/%.1f.png'%float(t)
    if not os.path.exists(p): p='f_%.1f.png'%float(t)
    A=Image.open(p).convert('RGB').resize((720,896),Image.LANCZOS); M=Image.open(S[i]).convert('RGB').resize((720,896),Image.LANCZOS)
    w,h=int((b[2]-b[0])*k),int((b[3]-b[1])*k); R=Image.new('RGB',(w*2+6,h+6),(0,255,0))
    R.paste(A.crop(b).resize((w,h),Image.LANCZOS),(0,0)); R.paste(M.crop(b).resize((w,h),Image.LANCZOS),(w+6,0)); ImageDraw.Draw(R).text((6,6),t,fill=(255,255,0)); rows.append(R)
O=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),(0,0,0)); y=0
for r in rows: O.paste(r,(0,y)); y+=r.height
O.save(out); print(O.size)
