"""Puts the forked road into the page: reads the live page, writes new.html (and with "trial" the trial page's JSON)."""
import sys,json,os
H=os.path.dirname(os.path.abspath(__file__))+'/'; R=os.path.abspath(H+'../../../..')+'/'
s=open(R+'site/shooter.html').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
# ---- the rules, after the siege
i=s.index('const SIEGE='); j=s.index('</script>',i); s=s[:j]+'\n'+open(H+'fork.js').read().rstrip()+'\n'+s[j:]
# ---- the page
r("with CLIFF, SNOW and SIEGE for its second, third and fourth maps","with CLIFF, SNOW, SIEGE and FORK for its other four maps")
r("(sand, cliff, snow or gorge in the style sheet)","(sand, cliff, snow, gorge or fork in the style sheet)")
r("maps:['sand','cliff','snow','gorge']","maps:['sand','cliff','snow','gorge','fork']")
r(".map i{position:absolute",".map.fork{background:#22323f url(/assets/cannon/pick_fork.webp?v=1) center/cover}\n.map i{position:absolute")
r("Art shared by the four maps","Art shared by the maps")
r("men_<slant>.webp, <map>_tall|wide.webp","men_<slant>.webp and mob_<slant>.webp, <map>_tall|wide.webp")
r("AV='?v=3'","AV='?v=4'")
r("const need=l=>[...SHEETS,'digits.webp','giant',...['small gun6 big standL standR pack drum','small gun6 big standL standR pack drum','small','small horse tower'][l].split(' '),...land_(l,cut(innerWidth/innerHeight))];\nconst LANDS=['sand','cliff','snow','siege']",
  "const need=l=>['digits.webp',...(l<4?MEN:MOB).sheets,...['giant small gun6 big standL standR pack drum','giant small gun6 big standL standR pack drum','giant small','giant small horse tower','brute bell trio crate jet fence post'][l].split(' '),...land_(l,cut(innerWidth/innerHeight))];\nconst LANDS=['sand','cliff','snow','siege','fork']")
r("SUNS=[[-.62,1,.28],[-.62,1,.28],[-.62,1,.62],[-.66,1,.34]]","SUNS=[[-.62,1,.28],[-.62,1,.28],[-.62,1,.62],[-.66,1,.34],[-.70,1,.72]]")
r("// what the gold guns turn into: the same plates in blue","// the desert has a yellower sun and a bluer sky than the other maps: what the sun lights keeps its own colour, what lies in the shade turns blue\nconst DAY=[LIGHT.sunC.value.toArray(),LIGHT.sky.value.toArray()],HUES=[DAY,DAY,DAY,DAY,[[.978,.836,.538],[.31,.41,.62]]];\n// what the gold guns turn into: the same plates in blue")
# ---- the men: a second set of sheets
r("""const TILT=[40,52,64],ROWS=17,COLS=20,SHEETS=TILT.map(t=>'men_'+t+'.webp'),MANY=30000;""",
"""const TILT=[40,52,64],ROWS=17,COLS=20,SHEETS=TILT.map(t=>'men_'+t+'.webp'),MANY=30000;
/* The two sets of sheets: the soldiers, and the little rubber men of the forked road (mob.py), who are seen from much lower. cut = the part of a cell a running man fills, in the columns up to upto;
   even = how dark the darkest man of a crowd is, and how much lighter the lightest; tone = the tint of red and blue, and how much of one flat colour the men of a crowd take on. */
const MEN={tilts:TILT,sheets:SHEETS,rows:ROWS,cut:[.2,.17,.79,.89],upto:13.5,even:[.80,.32],tone:[[.90,.62,.56,.35],[.84,.94,1.03,.35]]},
 MOB={tilts:[12,22,34,48],sheets:[12,22,34,48].map(t=>'mob_'+t+'.webp'),rows:16,cut:[.2,.16,.8,.95],upto:7.5,even:[.95,.08],tone:[[1,1,1,0],[1,1,1,0]]};""")
r("uniform vec2 T;uniform float N;varying vec2 vU;varying vec3 vK;varying vec2 vH;varying float vT,vB;\nvoid main(){vec2 q=b.x<13.5&&b.y<15.5?mix(vec2(.2,.17),vec2(.79,.89),corner):corner;vT=step(7.5,b.y);vB=mix(1.,.80+.32*fract(a.w*613.7),b.w>=2.?0.:b.w);",
  "uniform vec2 T;uniform float N;uniform vec4 W,Q;varying vec2 vU;varying vec3 vK;varying vec2 vH;varying float vT,vB;\nvoid main(){vec2 q=b.x<Q.w&&b.y<15.5?mix(W.xy,W.zw,corner):corner;vT=step(7.5,b.y);vB=mix(1.,Q.y+Q.z*fract(a.w*613.7),b.w>=2.?0.:b.w);")
r("c.z=d.z/d.w*c.w;gl_Position=c;vU=vec2((b.x+q.x)/${COLS}.,1.-(b.y+1.-q.y)/${ROWS}.);","c.z=d.z/d.w*c.w;gl_Position=c;vU=vec2((b.x+q.x)/${COLS}.,1.-(b.y+1.-q.y)/Q.x);")
r("MENF=`uniform sampler2D map;uniform vec4 F0,F1,F2;","MENF=`uniform sampler2D map;uniform vec4 F0,F1,F2,H0,H1;")
r("c*=mix(vec3(.90,.62,.56),vec3(.84,.94,1.03),vT);float l=","c*=mix(H0.rgb,H1.rgb,vT);float l=")
r("vec3(.24,.43,.91),vT)*(.45+l*1.3),.35*vK.z);","vec3(.24,.43,.91),vT)*(.45+l*1.3),mix(H0.a,H1.a,vT)*vK.z);")
r("SHF=`uniform float k,kc;","SHF=`uniform float k,kc;uniform vec3 I;"); r("float o;vec3 c=vec3(.06,.035,.05);if(vK.x>.5)","float o;vec3 c=I;if(vK.x>.5)")
r("const FLAT=(p=[0xa02a2b,0,0x3d6ce4,0,0xffffff,0])=>","const FLAT=(p=[0xa02a2b,0,0x3d6ce4,0,0xffffff,0],tone=MEN.tone)=>")
r(".concat([['G',{value:new THREE.Vector3(...(p[6]||[.14,.66,.16]))}]]));",".concat([['G',{value:new THREE.Vector3(...(p[6]||[.14,.66,.16]))}],...[0,1].map(i=>['H'+i,{value:new THREE.Vector4(...tone[i])}])]));")
r("under = how dark the ground under a crowd is, near = the far sheet is not used, so no line shows where the slant changes","under = how dark the ground under a crowd is, ink = the colour of a single man's shadow, near = the far sheet is not used, so no line shows where the slant changes, art = which men")
r("function menArt(scene,camera,{n=MANY,dark=.42,sun=[.62,-.28],plain,slim=1,under=.56,near=false}={}){","function menArt(scene,camera,{n=MANY,dark=.42,sun=[.62,-.28],plain,slim=1,under=.56,near=false,ink=[.06,.035,.05],art=MEN}={}){")
r("uniforms:{k:{value:dark},kc:{value:under},D:{value:new THREE.Vector2(...sun)}}","uniforms:{k:{value:dark},kc:{value:under},I:{value:new THREE.Vector3(...ink)},D:{value:new THREE.Vector2(...sun)}}")
r("const L=TILT.map((t,i)=>{const p=geo(),map=PICS[SHEETS[i]];map.premultiplyAlpha=true;","const L=art.tilts.map((t,i)=>{const p=geo(),map=PICS[art.sheets[i]];map.premultiplyAlpha=true;")
r("N:{value:slim},T:{value:new THREE.Vector2(Math.cos(t*DEG),Math.sin(t*DEG))},...FLAT(plain)},vertexShader:MENV","N:{value:slim},T:{value:new THREE.Vector2(Math.cos(t*DEG),Math.sin(t*DEG))},W:{value:new THREE.Vector4(...art.cut)},Q:{value:new THREE.Vector4(art.rows,...art.even,art.upto)},...FLAT(plain,art.tone)},vertexShader:MENV")
r("const NB=4096,cnt=","// from which depth on the next sheet is the better one\n const MID=art.tilts.slice(1).map((t,i)=>Math.tan((t+art.tilts[i])/2*DEG)),EDGE=MID.map(()=>0);\n const NB=4096,cnt=")
r("const cy=camera.position.y,cz=camera.position.z,z1=near?-1e9:cz-cy/Math.tan(46*DEG),z2=cz-cy/Math.tan(58*DEG);","const cy=camera.position.y,cz=camera.position.z;MID.forEach((t,i)=>EDGE[i]=near&&!i?-1e9:cz-cy/t);")
r("const i=ord[j]*4,z=A[i+2],l=L[z<z1?0:z<z2?1:2],o=l.k++*4,","const i=ord[j]*4,z=A[i+2];let w=0;while(w<EDGE.length&&z>=EDGE[w])w++;const l=L[w],o=l.k++*4,")
# ---- one more kind of particle: a thin bubble
r("const PUFF=ctex(448,64,(t)=>{   // a cloud, a second cloud, a soft light, a hard little chip; a tongue of fire, a ray and a flame that point to the right","const PUFF=ctex(512,64,(t)=>{   // a cloud, a second cloud, a soft light, a hard little chip; a tongue of fire, a ray and a flame that point to the right; a thin bubble")
r("(x0+x1)/2+3,(y0+y1)/2+w*k*.7+b,x0+4,y0+w*k*1.25,x0,y0);t.fill()}}});","(x0+x1)/2+3,(y0+y1)/2+w*k*.7+b,x0+4,y0+w*k*1.25,x0,y0);t.fill()}}\n g=t.createRadialGradient(480,32,0,480,32,30);g.addColorStop(0,'rgba(255,255,255,.16)');g.addColorStop(.72,'rgba(255,255,255,.22)');g.addColorStop(.90,'rgba(255,255,255,.85)');g.addColorStop(1,'rgba(255,255,255,0)');t.fillStyle=g;t.fillRect(448,0,64,64);t.strokeStyle='rgba(255,255,255,.8)';t.lineWidth=2.4;t.lineCap='round';t.beginPath();t.arc(480,32,22,3.5,4.5);t.stroke()});")
r("vU=vec2((k.x+corner.x)/7.,corner.y)","vU=vec2((k.x+corner.x)/8.,corner.y)")
# ---- the scene
i=s.index("// the cannon mode's four maps are four scenes of their own"); s=s[:i]+open(H+'road.js').read().strip()+'\n\n'+s[i:]
r("// the cannon mode's four maps are four scenes of their own, each made the first time it is picked: 1 the sand road, 2 the cliff road, 3 the snow fort, 4 the siege gorge","// the cannon mode's five maps are five scenes of their own, each made the first time it is picked: 1 the sand road, 2 the cliff road, 3 the snow fort, 4 the siege gorge, 5 the forked road")
r("const maps=[MODES.cannon,cliffRoad,snowFort,siegeGorge]","const maps=[MODES.cannon,cliffRoad,snowFort,siegeGorge,forkRoad]")
r("SUN.set(...SUNS[l]).normalize();c=made[l]","SUN.set(...SUNS[l]).normalize();LIGHT.sunC.value.fromArray(HUES[l][0]);LIGHT.sky.value.fromArray(HUES[l][1]);c=made[l]")
# ---- the texts
T=json.load(open(H+'texts.json'))
for k,v in T.items():
    key=k if '-' not in k else "'"+k+"'"; i=s.index('\n'+key+':{title:'); e=s.index('\n',i+1); line=s[i:e]; m=line.rindex('}'); line=line[:m]+''.join(',%s:%s'%(a,json.dumps(b,ensure_ascii=False)) for a,b in v.items())+line[m:]; s=s[:i]+line+s[e:]
open(H+'new.html','w').write(s); print('page',len(s))
if 'trial' in sys.argv:
    t=s.replace("if(DEMO)g.tx=BOT(g);else{const d=(keys.has('ArrowRight')||keys.has('d')?1:0)-(keys.has('ArrowLeft')||keys.has('a')?1:0);if(d)g.tx=clamp(g.tx+d*6.5*dt,XL,XR)}","if(DEMO)g.tx=window.__play?window.__play(g,FORK):BOT(g);")
    assert t!=s; t=t.replace("game=new Fork();","game=window.__g=new Fork();")
    json.dump({'html':t},open(R+'site/assets/cannon/zz_trial.json','w'))
