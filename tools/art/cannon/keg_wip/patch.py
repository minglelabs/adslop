"""Puts the barrel bridge into the page: reads base.html (the live page before it), writes new.html (and with "trial" the trial page's JSON)."""
import sys,json,os
R='/Users/nam/adslop/.claude/worktrees/deploy-analytics/'; H=os.path.dirname(os.path.abspath(__file__))+'/'
s=open(H+'base.html').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
def cut(a,b,keep=0):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]); i=s.index(a); j=s.index(b,i)+keep; t=s[i:j]; s=s[:i]+s[j:]; return t
# ---- the rules, after the fork
i=s.index('const FORK='); j=s.index('</script>',i); s=s[:j]+'\n'+open(H+'keg.js').read().rstrip()+'\n'+s[j:]
# ---- the page
r("with CLIFF, SNOW, SIEGE and FORK for its other four maps","with CLIFF, SNOW, SIEGE, FORK and KEG for its other five maps")
r("(sand, cliff, snow, gorge or fork in the style sheet)","(sand, cliff, snow, gorge, fork or keg in the style sheet)")
r("maps:['sand','cliff','snow','gorge','fork']","maps:['sand','cliff','snow','gorge','fork','keg']")
r(".map i{position:absolute",".map.keg{background:#22323f url(/assets/cannon/pick_keg.webp?v=1) center/cover}\n.map i{position:absolute")
r("men_<slant>.webp and mob_<slant>.webp, <map>_tall|wide.webp","men_, mob_ and foe_<slant>.webp, cask_<who>.webp, <map>_tall|wide.webp")
r("AV='?v=4'","AV='?v=5'")
r("...(l<4?MEN:MOB).sheets","...(l<4?MEN:l<5?MOB:FOE).sheets")
r("'brute bell trio crate jet fence post'][l]","'brute bell trio crate jet fence post','archer knight champion king ogre stake cask_king.webp cask_knight.webp'][l]")
r("const LANDS=['sand','cliff','snow','siege','fork']","const LANDS=['sand','cliff','snow','siege','fork','keg']")
r("[-.66,1,.34],[-.70,1,.72]]","[-.66,1,.34],[-.70,1,.72],[.42,1,.75]]")
r("HUES=[DAY,DAY,DAY,DAY,[[.978,.836,.538],[.31,.41,.62]]]","HUES=[DAY,DAY,DAY,DAY,[[.978,.836,.538],[.31,.41,.62]],[[1.05,.95,.84],[.35,.35,.46]]]")
r("// the desert has a yellower sun and a bluer sky than the other maps: what the sun lights keeps its own colour, what lies in the shade turns blue","// the desert has a yellower sun and a bluer sky than the other maps: what the sun lights keeps its own colour, what lies in the shade turns blue. The bridge hangs in the dark: little sky, and violet")
r("one sun over the player's left shoulder or a little behind the scene (SUNS","one sun over the player's left or right shoulder or a little behind the scene (SUNS")
r("/* The two sets of sheets: the soldiers, and the little rubber men of the forked road (mob.py), who are seen from much lower.","/* The three sets of sheets: the soldiers, the little rubber men of the forked road (mob.py), who are seen from much lower, and the red horde of the bridge (foe.py), seen from lower still.")
r("rows:16,cut:[.2,.16,.8,.95],upto:7.5,even:[.86,.16],tone:[[1,1,1,0],[1,1,1,0],.85]};","rows:16,cut:[.2,.16,.8,.95],upto:7.5,even:[.86,.16],tone:[[1,1,1,0],[1,1,1,0],.85]},\n FOE={tilts:[6,15],sheets:['foe_6.webp','foe_15.webp'],rows:8,cut:[.255,.155,.745,.91],upto:7.5,even:[.73,.24],tone:[[1,1,1,0],[1,1,1,0]]};")
# ---- the tip of a map whose heroes are no cannons
r("tip:l===3?'':tr('cannonTip')},'*')}","tip:l===3?'':tr(l===5?'cannonTip6':'cannonTip')},'*')}")
r("$('tipT').textContent=tr(k+'Tip')","$('tipT').textContent=tr(k+(l===5?'Tip6':'Tip'))")
# ---- soft things may come from a picture of their own
r("function dust(scene,n=1400,over=false){   // over = nothing on the ground hides it","function dust(scene,n=1400,over=false,pic=PUFF){   // over = nothing on the ground hides it, pic = nine little pictures in a row")
r("uniforms:{map:{value:PUFF}}","uniforms:{map:{value:pic}}")
# ---- the dead of the bridge: grey rubble, dark at the feet; how long the dead fade
r("uniform float E;varying vec2 vU;varying vec3 vK;varying vec2 vH;varying float vT,vB;\nvoid main(){vec4 t=texture2D(map,vU);","uniform float E,Y;varying vec2 vU;varying vec3 vK;varying vec2 vH;varying float vT,vB;\nfloat spot(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}float lump(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(spot(i),spot(i+vec2(1.,0.)),f.x),mix(spot(i+vec2(0.,1.)),spot(i+1.),f.x),f.y);}\nvoid main(){vec4 t=texture2D(map,vU);")
r("if(vK.y<1.5)w=mix(w,F2.rgb*(.78+l*.4),F2.a);","if(vK.y<1.5)w=mix(w,F2.rgb*(.78+l*.4),F2.a);float am=min(1.,vK.x),ru=Y>0.&&vK.y>.5&&vK.y<1.5?1.:0.;if(ru>.5){float n=lump(vU*vec2(360.,150.)+vK.x*3.),q=spot(floor(vU*vec2(1900.,760.)));if(n*.8+q*.2>vH.y*1.5)discard;am=1.;w=mix(vec3(.15,.13,.19),vec3(.93,.925,.94),clamp(vK.x*.10-.17+.50*smoothstep(.22,.98,vH.x)+.74*(smoothstep(.17,.42,l)-.28)+(n-.5)*.20*Y+(q-.5)*.10*Y,0.,1.));}")
r("c=mix(c,w,min(1.,vK.x));gl_FragColor=vec4(c,1.)*t.a*vH.y;}","c=mix(c,w,am);gl_FragColor=vec4(c,1.)*t.a*mix(vH.y,1.,ru);}")
r("else{const u=Math.min(1,Math.max(0,q.t-q.T*STAND)/.34),e=1-(1-u)*(1-u);M.put(q.x+q.dx*q.far*e,.02+Math.sin(u*Math.PI)*.12,q.z+q.dz*q.far*e,q.s,rowOf(!q.red,dir),14+Math.min(5,u*6|0),1,Math.min(1,.35+q.t*9),2+Math.max(0,f))}","else if(RISE){const e=1-Math.exp(-5*q.t),k=q.t/q.T;M.put(q.x+q.dx*e*.3,.02+RISE[0]*e*(.7+q.far),q.z+q.dz*RISE[1]*e*(.8+q.far),q.s,rowOf(!q.red,dir),14,1,clamp(1.12-k*1.25,0,1),2+Math.max(0,f))}\n    else{const u=Math.min(1,Math.max(0,q.t-q.T*STAND)/.34),e=1-(1-u)*(1-u);M.put(q.x+q.dx*q.far*e,.02+Math.sin(u*Math.PI)*.12,q.z+q.dz*q.far*e,q.s,rowOf(!q.red,dir),14+Math.min(5,u*6|0),1,Math.min(1,.35+q.t*9),2+Math.max(0,f))}")
r("['E',{value:tone[2]||0}]]));","['E',{value:tone[2]||0}],['Y',{value:p[7]||0}]]));")
r("how light it is down there. slim =","how light it is down there; and one more: the dead turn to rubble, this grainy. slim =")
r("PALE=o.pale===undefined?1:o.pale,FL=o.flash||0,STAND=o.stand||.3,","PALE=o.pale===undefined?1:o.pale,FL=o.flash||0,STAND=o.stand||.3,FADE=o.fade||.22,RISE=o.rise,")
r("q.t+=dt;const f=Math.min(1,(q.T-q.t)/.22),dir=","q.t+=dt;const f=Math.min(1,(q.T-q.t)/FADE),dir=")
r("stand = the part of his life he stays on his feet;","stand = the part of his life he stays on his feet; fade = how long he takes to vanish; rise = he does not fall but is swept this far up and back, white at first and then dark, and crumbles;")
# ---- what the forked road and the bridge share moves out of the forked road
a=cut("// the ad's numbers stand upright on the screen","\n // a pane: one deep colour",1).rstrip(); assert a.endswith('},'); numb=a[:-1]+';\n'
r(" // a pane: one deep colour, a little paler and thinner inside\n pane=","// a pane: one deep colour, a little paler and thinner inside\nconst pane=")
a=cut("const mixP=","\n strideP=",1).rstrip(); assert a.endswith(','); mixp='// two poses mixed, whatever lists they are made of\n'+a[:-1]+';\n'
r(" strideP=u=>","const strideP=u=>")
c="/* ---- solid little things that fly, fall, lie and shrink away: lumps of clay, plates, splinters ---- */\n"; r(c,"/* ---- lumps of clay, plates, splinters ---- */\n")
b=cut("function bits(geo,n,mat){","\nconst lumpG=",1); b=b.replace("function bits(geo,n,mat){","function bits(scene,geo,n,mat,heads=()=>false){",1)
r("lumps=bits(lumpG,420,new THREE.MeshPhongMaterial({color:0xffffff,shininess:22,specular:0x333333})),plates=bits(new THREE.BoxGeometry(1,1,.09),260,new THREE.MeshLambertMaterial({color:0xffffff}))","lumps=bits(scene,lumpG,420,new THREE.MeshPhongMaterial({color:0xffffff,shininess:22,specular:0x333333}),heads),plates=bits(scene,new THREE.BoxGeometry(1,1,.09),260,new THREE.MeshLambertMaterial({color:0xffffff}),heads)")
i=s.index("/* a health bar: black and rounded, red inside"); s=s[:i]+c.replace(' ---- */',". heads = whether somebody stands at a place, so that a piece may lie on his head ---- */")+b.rstrip()+'\n\n'+s[i:]
i=s.index("function ctex(w,h,draw){"); s=s[:i]+numb+s[i:]
i=s.index("const giantWalk=u=>"); s=s[:i]+mixp+s[i:]
# ---- the scene
i=s.index("// the cannon mode's five maps are five scenes of their own"); s=s[:i]+open(H+'bridge.js').read().strip()+'\n\n'+s[i:]
r("// the cannon mode's five maps are five scenes of their own, each made the first time it is picked: 1 the sand road, 2 the cliff road, 3 the snow fort, 4 the siege gorge, 5 the forked road","// the cannon mode's six maps are six scenes of their own, each made the first time it is picked: 1 the sand road, 2 the cliff road, 3 the snow fort, 4 the siege gorge, 5 the forked road, 6 the barrel bridge")
r("const maps=[MODES.cannon,cliffRoad,snowFort,siegeGorge,forkRoad]","const maps=[MODES.cannon,cliffRoad,snowFort,siegeGorge,forkRoad,barrelBridge]")
# ---- the texts
T=json.load(open(H+'texts.json')); assert len(T)==11
for k,v in T.items():
    key=k if '-' not in k else "'"+k+"'"; i=s.index('\n'+key+':{title:'); e=s.index('\n',i+1); line=s[i:e]; m=line.rindex('}'); line=line[:m]+''.join(',%s:%s'%(a,json.dumps(b,ensure_ascii=False)) for a,b in v.items())+line[m:]; s=s[:i]+line+s[e:]
open(H+'new.html','w').write(s); print('page',len(s))
if 'trial' in sys.argv:
    import random; assert s.count("AV='?v=5'")==1; s=s.replace("AV='?v=5'","AV='?v=%d'"%random.randint(1000,99999))   # fresh pictures every time
    p=s.index('const barrelBridge='); q=s.index("// the cannon mode's six maps",p); t=s[p:q]; n=t.replace("if(DEMO)g.tx=BOT(g);","if(DEMO)g.tx=window.__play?window.__play(g,KEG):BOT(g);").replace("game=new Keg();","game=window.__g=new Keg(window.__rnd||Math.random);"); assert n.count('__play')==2 and n.count('__g')==1
    json.dump({'html':s[:p]+n+s[q:]},open(R+'site/assets/cannon/zz_trial.json','w'))
