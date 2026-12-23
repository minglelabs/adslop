
/* ---------- The forked road (map 5 of the cannon mode). The left branch is full of small red rubber men with three yellow giants among them, the right one of gates, and a wire door shuts one of the two.
   Boards that give one more cannon roll down the left lane; containers with a better cannon and a jet come up in the right one. The camera slides along with the cannons.
   Camera, places, colours and times were measured on the ad's frames. The men, the giants and the things on the road are models of their own (mob.py and fork.py in tools/art/cannon). ---------- */
const forkRoad=()=>{
const{LINE,XL,XR,ZC,NUM,GZ,HP,WIND,BOX,BOXZ,PX,PGAP,PZ,SLOT,MAX,mid,left,right,Fork,BOT}=FORK;
const scene=new THREE.Scene();scene.background=new THREE.Color(0xe5be94);
/* The ad's camera: 9.54 above the road, 8.17 behind the cannon, looking 33 degrees down; its frame is .4366 up and down and .2456 to both sides, in slopes.
   A phone is taller: it sees the same width and more of the street below. A wider screen keeps the ad's height. */
const EY=9.54,EZ=8.17,LZ=-6.41,camera=new THREE.PerspectiveCamera();lens(camera,3,110);
const resize=a=>{let x,y0,y1;if(a<.5626){x=Math.min(.2456,.555*a);y0=Math.max(-.655,.4366-2*x/a);y1=y0+2*x/a}else{x=Math.min(.4366*a,.97);y1=x/a;y0=-y1}camera.win=[-x,x,y0,y1];camera.updateProjectionMatrix();G.use(a)};

/* ---- the ground, and the low curbs that stand up out of it ---- */
const CURB=[[-1.50,-3.3],[-1.52,-5.5],[-1.65,-6.5],[-1.80,-7],[-2.15,-8],[-2.60,-9],[-3.05,-10],[-3.40,-11],[-3.65,-12],[-3.82,-13],[-3.95,-14],[-4,-16],[-4,-90]],WEDGE=[[0,-10.72],[-.35,-11.3],[-.6,-11.8],[-.85,-12.6],[-1,-13.4],[-1.1,-15],[-1.1,-90]],mir=L=>L.map(([x,z])=>[-x,z]),
 curb=(L,h=.28,w=.0625)=>{const c=new THREE.CatmullRomCurve3(L.flatMap(([x,z],i)=>{if(!i)return[new THREE.Vector3(x,0,z)];const[a,b]=L[i-1],n=Math.max(1,Math.hypot(x-a,z-b)/.5|0);return Array.from({length:n},(_,q)=>new THREE.Vector3(lerp(a,x,(q+1)/n),0,lerp(b,z,(q+1)/n)))})),P=c.getSpacedPoints(400),v=[],ix=[];
  P.forEach((p,i)=>{const a=P[Math.max(0,i-1)],b=P[Math.min(P.length-1,i+1)],l=Math.hypot(b.x-a.x,b.z-a.z),nx=(b.z-a.z)/l*w,nz=-(b.x-a.x)/l*w;v.push(p.x-nx,0,p.z-nz,p.x-nx,h,p.z-nz,p.x+nx,h,p.z+nz,p.x+nx,0,p.z+nz);if(i)for(let q=0;q<3;q++){const o=i*4-4+q;ix.push(o,o+1,o+5,o,o+5,o+4)}});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(v,3));g.setIndex(ix.concat(0,2,1,0,3,2));g.computeVertexNormals();return g};
const G=land(scene,'fork',{eye:[0,EY,EZ],at:[0,0,LZ],cuts:{tall:[-.56,.56,-.66,.46],wide:[-1.26,1.26,-.46,.46]},shade:[.587,.667,.805],solids:[[-3.3525,-3.2675,0,.24,-3.36,40],[4.0675,4.1525,0,.24,-3.36,40]]});G.m.side=THREE.DoubleSide;
for(const L of[CURB,mir(CURB),WEDGE,mir(WEDGE)])G.add(curb(L));
sunLamp(scene,{x:0,z:-6.5,r:11.5,far:80});
// plain ground in one colour that still takes shadows: the strip under the +1 boards
const plain=h=>{const m=G.m.clone(),t=new THREE.DataTexture(new Uint8Array([h>>16,h>>8&255,h&255,255]),1,1,THREE.RGBAFormat);t.needsUpdate=true;m.uniforms.map.value=t;m.uniforms.LV=G.m.uniforms.LV;return m},
 strip=new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape([[0,3.3],[-1.74,3.3],[-1.74,4.8],[-1.5,6],[-1.0,7.4],[-.36,7.4],[-.2,7],[-.09,6.5],[-.02,5.5]].map(([x,y])=>new THREE.Vector2(x,y)))).rotateX(-Math.PI/2),plain(0xb8a298)),kerb=new THREE.Mesh(curb([[-3.30,-3.3],[-3.30,-4.8],[-3.06,-6],[-2.5,-7.4]],.2,.04),new THREE.MeshLambertMaterial({color:0x8f8799,side:THREE.DoubleSide}));
strip.position.set(-1.56,.012,0);strip.receiveShadow=true;scene.add(strip,kerb);
// the striped barriers across the two side lanes
const bar=(x0,x1,a,b)=>{const w=x1-x0,tex=k=>ctex(512,80,(t,W,H)=>{t.fillStyle=a;t.fillRect(0,0,W,H);t.fillStyle=b;const p=W/w*.48;for(let x=-H*1.6;x<W+p;x+=p){t.beginPath();t.moveTo(x,H);t.lineTo(x+p*.5,H);t.lineTo(x+p*.5+H*1.05,0);t.lineTo(x+H*1.05,0);t.fill()}if(k){t.fillStyle=`rgba(12,8,14,${k})`;t.fillRect(0,0,W,H)}}),B=c=>new THREE.MeshBasicMaterial({map:tex(c)}),top=B(0),front=B(.62),o=new THREE.Mesh(new THREE.BoxGeometry(w,.16,.35),[front,front,top,front,front,front]);
 o.position.set((x0+x1)/2,.08,-3.125);o.castShadow=true;scene.add(o);return o},barL=bar(-3.25,-1.6,'#4c557a','#c4a767'),barR=bar(1.6,4.05,'#33211f','#dfb93f');

/* ---- the wire door ---- */
const door=model('fence',0xc9ab8c,{}),wire=new THREE.Mesh(new THREE.PlaneGeometry(3.52,1.72),new THREE.MeshBasicMaterial({map:ctex(64,64,(t,w,h)=>{t.clearRect(0,0,w,h);t.lineWidth=9;t.strokeStyle='rgba(80,72,84,.75)';const x=()=>{t.beginPath();for(const d of[-w,0,w]){t.moveTo(d,0);t.lineTo(d+w,h);t.moveTo(d+w,0);t.lineTo(d,h)}t.stroke()};t.save();t.translate(3,3);x();t.restore();t.lineWidth=7.5;t.strokeStyle='#dcd2d3';x()}),transparent:true,depthWrite:false,side:THREE.DoubleSide}));
wire.material.map.wrapS=wire.material.map.wrapT=THREE.RepeatWrapping;wire.material.map.repeat.set(36,15);wire.material.map.anisotropy=8;wire.position.set(1.8,.92,0);wire.castShadow=true;wire.renderOrder=4.5;door.g.add(wire);door.g.position.set(0,0,-10.75);scene.add(door.g);
const SHUT=-120.8*DEG,WIDE=-58.5*DEG;

/* ---- gates and boards: a thin bright pane with a number between two posts. All of one kind are drawn at once, the farthest first ---- */
function panes(n,w,paint,[cols,rows],[cw,ch],draw){const m=model('post',0xbba59a,{}),O=new THREE.Object3D(),A=new THREE.Matrix4(),T=new THREE.Matrix4(),TURN=new THREE.Matrix4().makeRotationY(Math.PI),parts=[];for(const k in paint)m.paint(k,...paint[k]);
 m.g.updateMatrixWorld(true);m.g.traverse(o=>{if(!o.isMesh)return;const two=o.parent.name==='post',I=new THREE.InstancedMesh(o.geometry,m.mat,two?n*2:n);I.castShadow=I.receiveShadow=true;I.frustumCulled=false;I.count=0;scene.add(I);parts.push({I,two,at:o.matrixWorld.clone()})});
 const map=ctex(cols*cw,rows*ch,t=>{for(let i=0;i<cols*rows;i++){t.save();t.translate(i%cols*cw,(i/cols|0)*ch);t.beginPath();t.rect(0,0,cw,ch);t.clip();draw(t,cw,ch,i);t.restore()}}),geo=new THREE.PlaneGeometry(1,1),cell=new THREE.InstancedBufferAttribute(new Float32Array(n*4),4);cell.setUsage(THREE.DynamicDrawUsage);geo.setAttribute('cell',cell);const part=new THREE.InstancedBufferAttribute(new Float32Array(n).fill(1),1);part.setUsage(THREE.DynamicDrawUsage);geo.setAttribute('part',part);
 const P=new THREE.InstancedMesh(geo,new THREE.ShaderMaterial({uniforms:{map:{value:map},D:{value:new THREE.Vector2(cols,rows)}},transparent:true,depthWrite:false,side:THREE.DoubleSide,
  vertexShader:'attribute vec4 cell;attribute float part;uniform vec2 D;varying vec2 u,g;void main(){u=vec2((cell.x+uv.x*part)/D.x,1.-(cell.y+1.-uv.y)/D.y);g=cell.zw;gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}',
  fragmentShader:'uniform sampler2D map;varying vec2 u,g;void main(){vec4 t=texture2D(map,u);gl_FragColor=vec4(mix(t.rgb,vec3(1.),g.x),t.a*g.y);}'}),n);P.castShadow=true;P.frustumCulled=false;P.renderOrder=4;P.count=0;scene.add(P);let k=0;
 return{begin(){k=0},
  // i = which number, glow = how white it is, show = how much of its width is out from behind the curb, seen from its left end
  put(x,z,yaw,i,{glow=0,s=1,sy=1,a=1,show=1}={}){if(k>=n)return;const c=(show-1)*w/2;O.position.set(x,0,z);O.rotation.set(0,yaw,0);O.scale.set(s,s*sy,s);O.updateMatrix();
   for(const p of parts)if(p.two)for(const q of[0,1]){A.copy(O.matrix).multiply(T.makeTranslation((q?-.5:.5)*w,0,0));if(q)A.multiply(TURN);else if(show<.98)A.multiply(T.makeScale(0,0,0));p.I.setMatrixAt(k*2+q,A.multiply(p.at))}else p.I.setMatrixAt(k,A.copy(O.matrix).multiply(T.makeTranslation(c,0,0)).multiply(T.makeScale(w*show,1,1)).multiply(p.at));
   P.setMatrixAt(k,A.copy(O.matrix).multiply(T.makeTranslation(c,.52,0)).multiply(T.makeScale((w-.06)*show,.79,1)));cell.setXYZW(k,i%cols,i/cols|0,glow,a);part.setX(k,show);k++},
  end(){for(const p of parts){p.I.count=p.two?k*2:k;p.I.instanceMatrix.needsUpdate=true}P.count=k;P.instanceMatrix.needsUpdate=true;cell.needsUpdate=part.needsUpdate=true}}}
// a pane: deep in colour along its top, paler and thinner inside
const pane=(t,w,h,edge,inner,s,k,air)=>{t.fillStyle=edge;t.fillRect(0,0,w,h);t.save();t.globalCompositeOperation='destination-out';let g=t.createLinearGradient(0,h*.12,0,h);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(.16,'rgba(0,0,0,.30)');g.addColorStop(.72,'rgba(0,0,0,.30)');g.addColorStop(1,'rgba(0,0,0,.05)');t.fillStyle=g;t.fillRect(w*.055,0,w*.89,h);t.restore();
  g=t.createLinearGradient(0,h*.10,0,h);g.addColorStop(0,inner+',0)');g.addColorStop(.2,inner+',.62)');g.addColorStop(.7,inner+',.62)');g.addColorStop(1,inner+',0)');t.fillStyle=g;t.fillRect(w*.055,0,w*.89,h);digits(t,s,w/2,h*.53,h*k,air)},
 WG=2.31,WB=1.42,NG=40,gates=panes(NG,WG,{post:['#b81fa0'],rim:['#c77ddb']},[5,8],[336,116],(t,w,h,i)=>pane(t,w,h,'rgba(150,36,186,.95)','rgba(176,104,190','x'+(i+1),.80,.06)),
 boards=panes(24,WB,{post:['#6f86ee'],rim:['#a2d2f8']},[1,1],[336,188],(t,w,h)=>pane(t,w,h,'rgba(52,152,240,.95)','rgba(118,160,226','+1',.62,.10));
/* Where a gate is after it has rolled u units: down the middle of the right branch, over to the corridor and down to its place. The waiting ones stand in one long row. */
const TRACK=(()=>{const P=[[2.54,-60],[2.60,-26],[2.68,-20],[2.65,-17],[2.62,-15.5],[2.53,-13.6],[2.39,-12.5],[2.12,-11.45],[1.73,-10.5],[1.18,-9.4],[.62,-8.1],[.22,-6.9],[.03,-5.9],[0,-5],[0,-3],[0,0]],c=new THREE.CatmullRomCurve3(P.map(([x,z])=>new THREE.Vector3(x,0,z)),false,'centripetal'),S=c.getSpacedPoints(1200),n=S.length-1;
 return{at(z){let a=0,b=n;while(b-a>1){const m=a+b>>1;if(S[m].z<z)a=m;else b=m}const p=S[a],q=S[b],k=clamp((z-p.z)/(q.z-p.z||1),0,1);return[lerp(p.x,q.x,k),Math.atan2(q.x-p.x,q.z-p.z)]}}})();

/* ---- the men ---- */
const MAN=.60,men=crowd(scene,camera,MAN,0,.30,{art:MOB,fallen:2600,n:9000,deep:1,plain:[0xe8443a,0,0x58b2f4,0,0xffffff,.35,[.06,.50,.62]],sun:[.62,-.64],dark:.50,ink:[.157,.235,.373],under:.34,flash:2,thrown:1,pale:.55,stand:.35}),fx=dust(scene,1800),fire=dust(scene,2600,true);

/* ---- the giants ---- */
const barOf=(w,max)=>{const c=document.createElement('canvas');c.width=320;c.height=60;const t=new THREE.CanvasTexture(c),s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,depthTest:false,transparent:true}));s.scale.set(w,w*60/320,1);s.renderOrder=11;s.visible=false;scene.add(s);let was=-1;
 return{s,set(hp){const v=Math.ceil(hp);if(v===was)return;was=v;const q=c.getContext('2d');q.clearRect(0,0,320,60);q.fillStyle='#17090b';q.fillRect(0,21,320,29);q.fillStyle='#e2362f';q.fillRect(3,24,314*clamp(hp/max,0,1),23);q.fillStyle='rgba(255,255,255,.18)';q.fillRect(3,24,314*clamp(hp/max,0,1),7);digits(q,String(v),160,28,46);t.needsUpdate=true}}};
const bosses=HP.map((hp,i)=>{const m=model('brute',0xc89a80,{});m.g.visible=false;scene.add(m.g);for(const n in m.b)m.b[n].rotation.order='ZYX';return{...m,bar:barOf(2.36,hp),u:i*.37+.2,s:1}});
/* A pose: how he leans, how high he stands and where each arm is: [forward, out, forearm forward, forearm out]. He walks on his knuckles, one arm after the other; for the blow both go up and come down together. */
const mixP=(a,b,k)=>a.map((v,i)=>Array.isArray(v)?mixP(v,b[i],k):v+(b[i]-v)*k),
 strideP=u=>{const s=Math.sin(u*TAU),c=Math.cos(u*TAU);return[[.02+.035*Math.abs(c),16,9*s,4*s],[12,-14*s,-3*s,0],[-14+36*s,52,-20-10*Math.max(0,-s),-26],[-14-36*s,52,-20-10*Math.max(0,s),-26],[30*c,-30*c]]},
 LIFT=[[.13,-16,0,0],[-20,0,0,0],[-158,30,-28,-20],[-158,30,-28,-20],[14,-8]],HITP=[[-.05,30,0,0],[34,0,0,0],[-52,26,-8,-12],[-52,26,-8,-12],[-20,18]],
 poseB=(b,[h,c,l,r,g])=>{const R=(o,x,y,z)=>o.rotation.set(x*DEG,y*DEG,z*DEG),B=b.b;B.hip.position.y=.52+h[0];R(B.hip,h[1],h[2],h[3]);R(B.chest,c[0],c[1],c[2]);for(const[n,k,a]of[['l',1,l],['r',-1,r]]){R(B['arm'+n],a[0],0,k*a[1]);R(B['fore'+n],a[2],0,k*a[3]);R(B['hand'+n],0,0,-k*16)}R(B.legl,g[0]-h[1],0,8);R(B.legr,g[1]-h[1],0,-8);R(B.shinl,Math.max(0,-g[0])*1.1,0,0);R(B.shinr,Math.max(0,-g[1])*1.1,0,0)},
 blowP=(a,idle)=>a<WIND?mixP(idle,LIFT,easeIO(Math.min(1,a/(WIND*.72)))):a<WIND+.07?mixP(LIFT,HITP,(a-WIND)/.07):mixP(HITP,idle,easeIO(clamp((a-WIND-.17)/.3,0,1)));

/* ---- solid little things that fly, fall, lie and shrink away: lumps of clay, plates, splinters ---- */
function bits(geo,n,mat){const I=new THREE.InstancedMesh(geo,mat,n),A=Array.from({length:n},()=>({t:1,T:0})),O=new THREE.Object3D(),c=new THREE.Color(),e=new THREE.Color();I.instanceColor=new THREE.InstancedBufferAttribute(new Float32Array(n*3),3);I.castShadow=true;I.frustumCulled=false;I.count=0;scene.add(I);let i=0;
 return{add(o){Object.assign(A[i++%n],{t:0,T:1,vx:0,vy:0,vz:0,g:14,s:1,s1:0,a:rnd(0,6),b:rnd(0,6),w:rnd(-9,9),floor:.06,col:0xffffff,to:null,keep:.75},o)},
  step(dt){let k=0;for(const q of A){if(q.t>=q.T)continue;q.t+=dt;if(q.t>=q.T||q.t<0)continue;q.vy-=q.g*dt;q.x+=q.vx*dt;q.y+=q.vy*dt;q.z+=q.vz*dt;if(q.y<q.floor*q.s&&q.vy<0){q.y=q.floor*q.s;q.vy=q.vy<-3?-q.vy*.25:0;const f=Math.exp(-9*dt);q.vx*=f;q.vz*=f;q.w*=.6}q.a+=q.w*dt;q.b+=q.w*.7*dt;const u=q.t/q.T,z=q.s*Math.min(1,q.t*14)*(u>q.keep?1-(u-q.keep)/(1-q.keep):1);O.position.set(q.x,q.y,q.z);O.rotation.set(q.a,q.b,0);O.scale.setScalar(Math.max(.001,z));O.updateMatrix();O.matrix.toArray(I.instanceMatrix.array,k*16);c.set(q.col);if(q.to!==null)c.lerp(e.set(q.to),Math.min(1,u*1.6));c.toArray(I.instanceColor.array,k*3);k++}
   I.count=k;I.instanceMatrix.needsUpdate=I.instanceColor.needsUpdate=true},
  clear(){for(const q of A)q.t=q.T=0;I.count=0}}}
const lumpG=new THREE.IcosahedronGeometry(1,2);{const p=lumpG.attributes.position;for(let i=0;i<p.count;i++){const x=p.getX(i),y=p.getY(i),z=p.getZ(i),k=.86+.16*Math.sin(x*4+1)*Math.cos(y*3.6+z*2)+.10*Math.sin(z*6.3+y*5);p.setXYZ(i,x*k,y*k*.92,z*k)}lumpG.computeVertexNormals()}
const lumps=bits(lumpG,420,new THREE.MeshPhongMaterial({color:0xffffff,shininess:22,specular:0x333333})),plates=bits(new THREE.BoxGeometry(1,1,.09),260,new THREE.MeshLambertMaterial({color:0xffffff}));

/* ---- light on the ground: a golden ring round a new cannon ---- */
const ringT=ctex(256,256,(t,w)=>{const c=w/2;t.translate(c,c);const g=t.createRadialGradient(0,0,c*.45,0,0,c);g.addColorStop(0,'rgba(255,226,140,0)');g.addColorStop(.55,'rgba(255,224,130,.20)');g.addColorStop(.86,'rgba(255,238,180,.62)');g.addColorStop(1,'rgba(255,240,190,0)');t.fillStyle=g;t.fillRect(-c,-c,w,w);for(const[r,l,a]of[[.90,3.4,1],[.80,2,.85],[.62,1.6,.6]]){t.strokeStyle=`rgba(255,250,224,${a})`;t.lineWidth=l;t.beginPath();t.arc(0,0,c*r,0,TAU);t.stroke()}t.fillStyle='rgba(255,252,235,.95)';for(let i=0;i<26;i++){const a=i/26*TAU;t.beginPath();t.arc(Math.cos(a)*c*.85,Math.sin(a)*c*.85,2.6,0,TAU);t.fill()}}),
 rings=Array.from({length:18},()=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(2,2).rotateX(-Math.PI/2),new THREE.MeshBasicMaterial({map:ringT,transparent:true,depthWrite:false}));m.visible=false;m.renderOrder=1.2;scene.add(m);return{m,t:9,T:1}});let ringI=0;
const ring=(o)=>Object.assign(rings[ringI++%rings.length],{t:0,T:.9,r0:.3,r1:.55,x:0,z:0,gun:-1,spin:rnd(-1,1)},o);

/* ---- the cannons: the first kind has one bell, the second kind three barrels ---- */
const BELL=model('bell',0xbba59a,{}),TRIO=model('trio',0xbba59a,{}),find=(g,n)=>{let r;g.traverse(o=>{if(o.name===n)r=o});return r},
 guns=Array.from({length:MAX},(_,i)=>{const g=new THREE.Group(),a=BELL.g.clone(true),b=TRIO.g.clone(true);g.add(a,b);g.visible=false;scene.add(g);return{g,a,b,ga:find(a,'gun'),gb:find(b,'gun'),i,on:false,pop:0,kick:0,ox:0,oz:0}});

/* ---- the containers, what stands on them, and the number on the front of the first one ---- */
const crate=model('crate',0xbba59a,{}),crates=BOX.map((_,i)=>{const g=i?crate.g.clone(true):crate.g;scene.add(g);g.visible=false;return{g,x:(1.65+4.05)/2,z:0,y:0,hit:0}}),numC=document.createElement('canvas');numC.width=512;numC.height=160;
const numT=new THREE.CanvasTexture(numC),num=new THREE.Mesh(new THREE.PlaneGeometry(2.3,2.3*160/512),new THREE.MeshBasicMaterial({map:numT,transparent:true}));numT.anisotropy=4;num.renderOrder=3;scene.add(num);let numWas='';
const setNum=v=>{v=String(v);if(v===numWas)return;numWas=v;const q=numC.getContext('2d');q.clearRect(0,0,512,160);digits(q,v,256,80,150,.02);numT.needsUpdate=true};
const prize=TRIO.g.clone(true),jet=model('jet',0xbba59a,{});scene.add(prize,jet.g);

/* ---- sounds ---- */
const BUF={},play=(n,v,r,at)=>playBuf(BUF[n],v,r,at);
sounds(()=>{
 BUF.pop=mkBuf(.14,(a,sr)=>{let ph=0;for(let i=0;i<a.length;i++){const t=i/sr;ph+=TAU*(260+520*Math.exp(-t*34)+180*t/.14)/sr;a[i]=Math.sin(ph)*Math.min(1,t/.002)*Math.exp(-t*26)}});
 BUF.ding=mkBuf(.24,(a,sr)=>{for(let i=0;i<a.length;i++){const t=i/sr;a[i]=(Math.sin(TAU*1175*t)*.5+Math.sin(TAU*1760*t)*.28+Math.sin(TAU*2640*t)*.1)*Math.min(1,t/.003)*Math.exp(-t*17)}});
 BUF.tok=mkBuf(.12,(a,sr)=>{let lp=0;for(let i=0;i<a.length;i++){const t=i/sr;lp+=.35*(Math.random()*2-1-lp);a[i]=(Math.sin(TAU*(168-300*t)*t)*.8+lp*.7*Math.exp(-t*60)+Math.sin(TAU*910*t)*.18*Math.exp(-t*40))*Math.exp(-t*30)}});
 BUF.squish=mkBuf(.12,(a,sr)=>{let lp=0,ph=0;for(let i=0;i<a.length;i++){const t=i/sr;lp+=.2*(Math.random()*2-1-lp);ph+=TAU*(420-1900*t)/sr;a[i]=(Math.sin(ph)*.5+lp)*Math.min(1,t/.004)*Math.exp(-t*34)}});
 BUF.boom=mkBuf(.7,(a,sr)=>{let lp=0,ph=0;for(let i=0;i<a.length;i++){const t=i/sr;lp+=.07*(Math.random()*2-1-lp);ph+=TAU*(80*Math.exp(-t*5)+30)/sr;a[i]=(Math.sin(ph)*.9+lp*2.2*Math.exp(-t*7))*Math.min(1,t/.003)*Math.exp(-t*5.5)}});
 BUF.crash=mkBuf(.55,(a,sr)=>{let lp=0;for(let i=0;i<a.length;i++){const t=i/sr;lp+=.45*(Math.random()*2-1-lp);a[i]=(lp*.9+(Math.sin(TAU*523*t)+Math.sin(TAU*741*t)+Math.sin(TAU*1187*t))*.13)*Math.min(1,t/.002)*Math.exp(-t*8)*(.75+.25*Math.sin(t*160))}});
 BUF.gate=mkBuf(.5,(a,sr)=>{for(let i=0;i<a.length;i++){const t=i/sr;a[i]=(Math.sin(TAU*(230+40*Math.sin(t*22))*t)*.35+Math.sin(TAU*1440*t)*.12*Math.exp(-t*12)+(Math.random()*2-1)*.10)*Math.min(1,t/.02)*Math.exp(-t*6)}});
 BUF.jet=mkBuf(1.5,(a,sr)=>{let lp=0,l2=0;for(let i=0;i<a.length;i++){const t=i/sr,k=Math.exp(-(((t-.62)/.30)**2));lp+=(.06+.30*k)*(Math.random()*2-1-lp);l2+=.5*(lp-l2);a[i]=l2*2.4*k+Math.sin(TAU*(520-190*t)*t)*.05*k}})});

/* ---- what bursts, splashes and shines ---- */
const CYAN=[0x9ff6fb,0xd6fdff,0x6fe3f6,0xffffff];
// men who run through a gate: foam and light, and a thin bubble round it
function splash(x,z,k,big){fire.glow(x,.45,z+.05,0x7ceefc,1.1*big,.18,.75);for(let i=0;i<k;i++)fx.one({x:x+rnd(-.45,.45)*big,y:rnd(.05,.5),z:z+rnd(.02,.22),vx:rnd(-1.2,1.2),vy:rnd(.6,2.2),vz:rnd(-.3,.9),s:rnd(.22,.40)*big,s1:rnd(.45,.75)*big,T:rnd(.18,.34),w:rnd(-3,3),col:CYAN[i&3],al:1.15});if(big>1)fire.flames(x,.45,z+.1,7,.5*big,2.2,[0xa8f6ff,0xffffff],.22)}
const bubble=(x,y,z,s,T=.3,col=0xb6f3ff,al=.6)=>fire.one({x,y,z,s:s*.55,s1:s,T,kind:7,r:rnd(0,6),add:.25,col,al});
const clay=(x,y,z,k,v=1)=>{for(let i=0;i<k;i++)lumps.add({x:x+rnd(-.2,.2),y:y+rnd(0,.35),z:z+rnd(0,.16),vx:rnd(-.8,.8)*v,vy:rnd(.2,2.2)*v,vz:rnd(.1,1.1)*v,g:9,s:rnd(.11,.21),T:rnd(.35,.75),col:[0xcdb096,0xb59377,0xe6d8c8,0xa58268][i+(Math.random()*4|0)&3]})},
 splinter=(x,y,z,k,s=.09,v=1,T=1.1)=>{for(let i=0;i<k;i++)plates.add({x:x+rnd(-.3,.3)*v,y,z:z+rnd(0,.2),vx:rnd(-2.4,2.4)*v,vy:rnd(1,4.4)*v,vz:rnd(.3,3)*v,s:s*rnd(.6,1.5),T:T*rnd(.7,1.4),col:[0x1f4a86,0x173a6c,0x2d6aa6,0x3b86ae][i&3]})};
// a giant bursts: yellow and white lumps, his two arms flung up and out, black pieces that rise in white smoke
function burstBoss(x,z){for(let i=0;i<46;i++){const a=rnd(0,TAU),v=rnd(.6,3.2);lumps.add({x:x+Math.cos(a)*.3,y:rnd(.4,1.2),z:z+Math.sin(a)*.25,vx:Math.cos(a)*v,vy:rnd(1,5),vz:Math.sin(a)*v*.7+.5,s:rnd(.08,.24),T:rnd(.7,1.3),col:[0xf6d92a,0xffffff,0xf09a22,0xffee7a,0xe2541f][i%5]})}
 for(const k of[-1,1])for(let i=0;i<7;i++){const d=.25+i*.17;lumps.add({x:x+k*d*.75,y:.55+d*.95,z:z+.1,vx:k*(1+i*.28),vy:2.2+i*.42,vz:0,g:6.5,s:.17-i*.006,T:1.1+i*.05,col:0xa51d1b,to:0x2a1414,w:rnd(-3,3)})}
 for(let i=0;i<9;i++)lumps.add({x:x+rnd(-.35,.35),y:.5+i*.17,z:z-.1+rnd(-.2,.2),vx:rnd(-.4,.4),vy:rnd(1.2,2.4),vz:rnd(-.5,.1),g:2.6,s:rnd(.12,.22),T:rnd(1,1.6),col:0x7a6a22,to:0x23212a,w:rnd(-4,4)});
 for(let i=0;i<20;i++)fx.one({x:x+rnd(-.8,.8),y:rnd(.7,1.9),z:z-.35+rnd(-.3,.2),vx:rnd(-.9,.9),vy:rnd(.4,1.6),vz:rnd(-.6,0),s:rnd(.5,.9),s1:rnd(1.0,1.6),T:rnd(.5,1.0),w:rnd(-1,1),col:i%4?0xffffff:0xf0e6e0,al:1.9});
 for(let i=0;i<16;i++)fire.one({x:x+rnd(-1,1),y:rnd(.6,1.6),z,vx:rnd(-3,3),vy:rnd(1,4),vz:rnd(-1,1),g:6,s:.13,s1:.05,T:rnd(.5,.9),kind:2,add:.8,col:0xffe23a,al:1.3});fire.glow(x,.9,z,0xfff0a0,4.6,.34,1)}

let game,clock=0,shake=0,lvT=9,shotT=0,tokT=0,squT=0,rise=0,roll=0,doorA=0,doorHot=0,hotT=0,stripK=0,barY=0,prizeT=-1,jetA=0,hitK=0,broke=0,spl=[0,0,0],bub=0;
function build(){game=new Fork();clock=shake=shotT=tokT=squT=rise=roll=doorA=doorHot=hotT=stripK=barY=jetA=hitK=broke=bub=0;spl=[0,0,0];lvT=9;prizeT=-1;men.clear();fx.clear();fire.clear();lumps.clear();plates.clear();for(const r of rings)r.t=9;for(const u of guns)u.on=false;for(const b of bosses){b.gone=false;b.g.visible=true}camera.updateProjectionMatrix();built(4)}
function finish(win){showEnd({win,text:tr(win?'cannonWin5':'cannonLose5'),main:tr(win?'again':'retry')});if(!win)cv.classList.add('gray')}

/* ---- one frame: step the game, play what happened, draw everybody ---- */
function frame(dt){const g=game;clock+=dt;
 if(playing){if(DEMO)g.tx=BOT(g);else{const d=(keys.has('ArrowRight')||keys.has('d')?1:0)-(keys.has('ArrowLeft')||keys.has('a')?1:0);if(d)g.tx=clamp(g.tx+d*6.5*dt,XL,XR)}g.update(dt)}
 const over=g.state==='overrun'||g.state==='lose',flood=g.state==='flood'||g.state==='win';shotT-=dt;tokT-=dt;squT-=dt;bub-=dt;for(let i=0;i<3;i++)spl[i]-=dt;
 for(const e of g.ev){
  if(e.k==='shot'){for(const u of guns)if(u.on)u.kick=1;play('pop',Math.min(.34,.16+e.n*.02),(g.lv>1?.86:1)*rnd(.95,1.06));if(g.lv<2)fire.glow(g.x,.55,-.55,0xdff8ff,1.0,.09,.6)}
  else if(e.k==='gate'){const z=g.gates[e.i].z;if(spl[e.i]<=0){spl[e.i]=.045;splash(e.x,z,3,1);g.gates[e.i].glow=Math.min(.5,(g.gates[e.i].glow||0)+.12)}if(bub<=0){bub=.16;splash(e.x,z,5,1.3);bubble(e.x,.55,z+.1,2.3,.34);play('ding',.10,[1,1.19,1.34][e.i]*rnd(.98,1.02))}}
  else if(e.k==='door'){play('gate',.5,1);sfx(180,.22,'sawtooth',.03,.6)}
  else if(e.k==='boards'){noise(.12,.3,900);sfx(300,.3,'triangle',.05,2)}
  else if(e.k==='plus'){const u=guns[e.i],[x,z]=g.gun(e.i);tune([784,1047,1319],'triangle',.08,.05,.14);fire.glow(x,.5,z,0xfff2b0,2.5,.34,1.2);fire.glow(x,.5,z,0xffffff,1.5,.22,1);ring({gun:e.i,r0:.35,r1:.62,T:1.15});for(let i=0;i<14;i++){const a=i/14*TAU;fire.one({x:x+Math.cos(a)*.3,y:.3,z:z+Math.sin(a)*.3,vx:Math.cos(a)*2.4,vy:rnd(.6,2.2),vz:Math.sin(a)*2.4,g:5,s:.22,s1:.06,T:rnd(.35,.6),kind:2,add:.7,col:0xffe07a,al:1.4})}
   lumps.add({x:x-.3,y:.4,z,vx:-1.4,vy:2,vz:.6,s:.07,T:.5,col:0xffd84a});lumps.add({x:x+.3,y:.4,z,vx:1.4,vy:2,vz:.6,s:.07,T:.5,col:0xffd84a});for(let i=0;i<8;i++)fx.one({x:PX+rnd(-.6,.6),y:rnd(.1,.9),z:e.z,vx:rnd(-1,1),vy:rnd(.4,1.6),vz:rnd(-.5,1),s:rnd(.2,.35),s1:.6,T:.3,col:i&1?0x9fd8ff:0xffffff,al:1})}
  else if(e.k==='full'){sfx(300,.12,'triangle',.05,.8)}
  else if(e.k==='up'){rise=.0001;play('boom',.6,.8);noise(.12,.4,300);for(let i=0;i<14;i++)fx.puff(rnd(1.7,4),.1,BOXZ-rnd(-.2,3),1,.6,.1,0xeadccb,.9)}
  else if(e.k==='hit'){hitK=1;if(tokT<=0){tokT=.045;play('tok',.26,rnd(.9,1.15))}clay(e.x,.15,BOXZ+.12,g.lv>1&&Math.random()<.5?1:2);if(Math.random()<.5)splinter(e.x,.4,BOXZ+.1,1,.08,.7,.8);if(Math.random()<.35)fx.one({x:e.x+rnd(-.2,.2),y:rnd(.2,.6),z:BOXZ+.3,s:.3,s1:.55,T:.2,col:0xffffff,al:1.6})}
  else if(e.k==='break'){const x=crates[e.i].x;shake=Math.max(shake,.45);play('crash',.8,e.i?.85:1);play('boom',.6,1.1);splinter(x,.7,BOXZ-.1,44,.2,1.25,1.5);splinter(x+.9,.9,BOXZ-.3,16,.24,1.1,1.6);clay(x,.2,BOXZ+.1,12,1.4);for(let i=0;i<14;i++)lumps.add({x:x+rnd(-.9,.9),y:rnd(.3,1),z:BOXZ+.1,vx:rnd(-2,2),vy:rnd(1.5,4),vz:rnd(.3,2),s:rnd(.10,.20),T:rnd(.5,.9),col:i&1?0xf2cf2e:0xfff2a8});bubble(x,.7,BOXZ+.35,3.6,.30,0xff7a4a,.9);fire.glow(x,.7,BOXZ+.3,0xffb060,3.6,.26,.8);crates[e.i].g.visible=false;roll=1;if(e.i===0)prizeT=0;else tune([523,659,784],'triangle',.08,.06,.16)}
  else if(e.k==='level'){prizeT=-1;lvT=0;shake=Math.max(shake,.25);tune([523,659,784,1047,1319],'triangle',.1,.06,.2);fire.glow(g.x,.5,0,0xffffff,4.4,.34,1.2);ring({x:0,z:.05,gun:-2,r0:.7,r1:1.5,T:.5});for(let i=0;i<g.n;i++)ring({gun:i,r0:.4,r1:i?.55:.7,T:1.3});for(let i=0;i<3;i++)fire.rays(g.x,.1,0,9,1.6,2.4,[0xfff2b0,0xffffff],.4)}
  else if(e.k==='jet'){jetA=0;play('jet',.6,.8);tune([523,659,784,1047],'triangle',.1,.06,.2)}
  else if(e.k==='pass'){play('jet',.9,1)}
  else if(e.k==='bomb'){shake=Math.max(shake,.4);play('boom',.6,rnd(.9,1.2));fire.glow(e.x,.5,e.z,0xffd060,3.2,.28,1);fire.flames(e.x,.5,e.z,9,1.1,2.6,[0xffe45a,0xffa21e,0xff6a18],.36);fx.puff(e.x,.4,e.z,6,.7,.5,0xfff2e2);for(let i=0;i<7;i++)lumps.add({x:e.x,y:.3,z:e.z,vx:rnd(-3,3),vy:rnd(2,5),vz:rnd(-3,3),s:rnd(.06,.13),T:.7,col:i&1?0x4a3a34:0xffc23a})}
  else if(e.k==='wind'){sfx(150,.3,'sawtooth',.05,1.7)}
  else if(e.k==='slam'){shake=1;play('boom',1,.62);play('crash',.4,.7);const z=e.z+1;fire.glow(e.x,.5,z,0xffffff,5,.36,1);fire.glow(e.x,.4,z,0xffa6e6,6,.42,.8);for(let i=0;i<26;i++){const a=rnd(0,TAU);fx.one({x:e.x+Math.cos(a)*rnd(.2,1.2),y:rnd(.1,.8),z:z+Math.sin(a)*rnd(.1,.7),vx:Math.cos(a)*2.4,vy:rnd(.5,2),vz:Math.sin(a)*1.8,s:rnd(.4,.7),s1:rnd(.9,1.4),T:rnd(.3,.6),w:rnd(-2,2),col:[0xffffff,0xffe0f6,0xdff6ff][i%3],al:1.6})}
   for(const k of[-.8,.8])ring({x:e.x+k,z:z,gun:-3,r0:.4,r1:1.5,T:.4});if(e.gate)for(let i=0;i<34;i++)plates.add({x:e.x+rnd(-1.1,1.1),y:rnd(.2,.95),z,vx:rnd(-3,3),vy:rnd(1.5,5),vz:rnd(.5,4),s:rnd(.10,.24),T:rnd(.7,1.3),col:[0xa53bc0,0xc77ddb,0xb81fa0][i%3]})}
  else if(e.k==='down'){bosses[e.i].gone=true;bosses[e.i].g.visible=false;shake=Math.max(shake,.7);burstBoss(e.x,e.z);play('boom',.9,.8);play('squish',.6,.5);tune([523,659,784],'triangle',.1,.08,.2)}
  else if(e.k==='lost'){const u=guns[e.i];if(u.on){u.on=false;u.g.visible=false}shake=Math.max(shake,.4);play('squish',.6,.7);sfx(240,.2,'square',.04,.5);fx.puff(e.x,.3,e.z,7,.5,.3,0xffffff,1);for(let i=0;i<12;i++)lumps.add({x:e.x,y:.3,z:e.z,vx:rnd(-2.4,2.4),vy:rnd(1.5,4.5),vz:rnd(-2,2),s:rnd(.05,.12),T:.8,col:[0x3f86f3,0x8fe9fb,0x191417][i%3]})}
  else if(e.k==='overrun'){shake=1;play('boom',.9,.8);sfx(90,1.1,'sawtooth',.08,.5);for(const u of guns)if(u.on){u.on=false;u.g.visible=false;const x=u.g.position.x,z=u.g.position.z;fx.puff(x,.3,z,7,.6,.3,0xffffff,1);for(let i=0;i<9;i++)lumps.add({x,y:.3,z,vx:rnd(-3,3),vy:rnd(2,5.5),vz:rnd(-1,3),s:rnd(.06,.15),T:1,col:[0x3f86f3,0x8fe9fb,0x191417][i%3]})}}
  else if(e.k==='flood'){play('boom',.8,.7);tune([523,659,784,1047,1319,1568],'triangle',.11,.09,.3)}
  else if(e.k==='win'){tune([784,988,1175,1568],'square',.06,.13,.3);finish(true)}
  else if(e.k==='lose'){tune([392,349,294,220],'triangle',.1,.2,.4);finish(false)}}
 g.ev.length=0;

 /* the door: shut on the left first, then it swings over to the right. It glows red while the horde pushes against it */
 doorA=g.open?Math.min(1,doorA+dt/FORK.SWING):0;const hot=!g.open&&g.t>.74||((hotT-=dt)<0&&g.open&&!flood);if(hotT<-.45)hotT=rnd(3.4,7);doorHot+=((hot&&(g.t*7%1<.7)?1:0)-doorHot)*Math.min(1,dt*14);
 {const k=doorA<1?easeIO(doorA):1;door.g.rotation.y=lerp(SHUT,WIDE,k)+(g.open?0:Math.sin(clock*40)*.006*doorHot);door.flash(0xff3b2c,doorHot*.75);wire.material.color.setRGB(1,1-.62*doorHot,1-.68*doorHot);wire.material.opacity=.92}

 /* the gates: three roll down to the corridor in the first second, the others move up behind them */
 gates.begin();{const u=clamp(g.t/1.1,0,1),v=Math.min(1,u*.72+.28*easeIO(u));for(let n=NG;n>=2;n--){const q=n-2;let z,o={};if(q<3){const a=g.gates[q];if(!a.on){a.gone=true;continue}if(a.gone&&flood){a.gone=false;a.back=0}a.back=Math.min(1,(a.back===undefined?1:a.back)+dt*4);z=a.z;a.glow=Math.max(0,(a.glow||0)-dt*2.4);o={glow:a.glow*.7,sy:1+a.glow*.10,s:a.back}}else z=lerp(-13.53-1.075*(n-5),-10.5-1.28*(n-5)-(n>5?.14:0),v);
   if(z<-52)continue;const[x,yaw]=TRACK.at(z);gates.put(x,z,yaw,n-1,o)}}gates.end();
 /* The +1 boards slide out from behind the curb, all at once, and roll down. The ones farther up still stand half behind it, closer together */
 boards.begin();{const a=g.t-FORK.PT,P=g.panels;if(a>=0)for(let i=P.length-1;i>=0;i--){const p=P[i];if(p.z>7)continue;const k=easeIO(clamp((a-.02*Math.min(5,P.length-1-i))/.20,0,1)),z=p.z>-4.6?p.z:-4.6+(p.z+4.6)*.5,all=clamp((z+7.15)/2.4,0,1),L=lerp(-2.92,PX-WB/2+.01,clamp((z+5.6)/1,0,1)),show=all*k;if(show<.02)continue;p.w=Math.max(0,(p.w||0)-dt*4);if(p.full&&!p.rung){p.rung=true;p.w=1}boards.put(L+all*WB*(1-k)+WB/2,z,0,0,{glow:p.w*.5,a:p.full?.55:1,show})}
  stripK=a>0?Math.min(1,a/.27):0;strip.visible=kerb.visible=stripK>0;strip.scale.set(easeIO(stripK),1,1);kerb.visible=stripK>=1;const lead=P.length?P[0].z:-9;if(a>0&&lead>-3.6)barY=Math.min(1,barY+dt*4);barL.position.y=.08-.2*barY;barL.visible=barY<1}boards.end();

 /* the containers rise out of the ground; when one is gone the others roll up */
 if(rise>0)rise=Math.min(1,rise+dt/.38);roll=Math.max(0,roll-dt/.3);hitK=Math.max(0,hitK-dt*8);{const e=1-(1-rise)**3,y=lerp(-3.1,0,e)+Math.sin(rise*Math.PI)*.10;crates.forEach((c,i)=>{const on=rise>0&&i>=g.k&&g.state!=='lose';c.g.visible=on;if(!on)return;c.z=BOXZ-.55-1.1*(i-g.k+easeIO(roll));const f=i===g.k;c.g.position.set(c.x,y+(f?.03:0),c.z);c.g.scale.set(1+(f?hitK*.018:0),1-(f?hitK*.02:0),1);if(f){num.position.set(c.x,y+.90,c.z+.565);num.scale.setScalar(1+hitK*.07)}});
  num.visible=rise>0&&g.k<BOX.length&&!over;if(num.visible)setNum(g.k?Math.max(1,Math.round(g.hp*(1-.5*clamp(g.wait/.3,0,1)))):rise<1&&g.hp===BOX[0]?39:g.hp);
  // the better cannon stands on the first one; when that breaks it flies to the player and grows on the way
  const c=crates[0];prize.visible=rise>0&&(g.k===0||prizeT>=0);if(prizeT>=0){prizeT=Math.min(1,prizeT+dt/.3);const k=prizeT,q=k*k*(3-2*k);prize.position.set(lerp(c.x,g.x,q),lerp(1.8,.35,q)+Math.sin(k*Math.PI)*1.5,lerp(-3.9,-.1,q));prize.scale.setScalar(1.05+1.5*Math.sin(Math.min(1,k*1.25)*Math.PI*.5));prize.rotation.set(.25*Math.sin(k*3),2.5+k*.5,0)}else{prize.position.set(c.x-.1,y+1.76,-3.98);prize.scale.setScalar(1.05);prize.rotation.set(0,2.5+Math.sin(clock*1.6)*.05,0)}
  // the jet waits on the last one. Then it flies pass after pass up the road
  const j=jet.g;if(g.k<3||g.jet<0){j.visible=rise>0&&g.k<3;const c=crates[2];j.position.set(c.x+.06,y+1.86,c.z);j.rotation.set(-.04,-.80,.03);j.scale.setScalar(1)}else{const p=g.jet-1.6,a0=((p%3.4)+3.4)%3.4,a=p<0?p:a0>2.55?a0-3.4:a0,aim=a<0||g.aim===undefined?g.f:g.aim;if(p<-.75){const k=clamp((p+1.6)/.85,0,1);j.visible=true;j.position.set(lerp(2.9,1.2,k),1.9+k*k*7,lerp(-3.9,-12-k*20,k*k));j.rotation.set(-.5*k,lerp(-.8,Math.PI,Math.min(1,k*2)),.4*k)}
    else{const z=aim-.4-(a-.55)*12.8,x=mid(clamp(z,-60,-3.3)),x2=mid(clamp(z-1.5,-60,-3.3));j.visible=z>-52&&z<9&&!over;j.position.set(x,2.9+Math.max(0,z+1)*.12,z);j.rotation.set(-.03,Math.atan2(x2-x,-1.5),clamp((x-x2)*.6,-.5,.5));if(j.visible&&playing){for(const k of[-.35,.35])fire.one({x:x+k,y:2.9,z:z+1.1,s:.5,s1:.2,T:.16,kind:2,add:.8,col:0xffc060,al:1})}}}}

 /* the cannons */
 lvT+=dt;guns.forEach((u,i)=>{const on=i<g.n&&!over;if(on&&!u.on){u.on=true;u.g.visible=true;u.pop=g.t<.05?1:0;[u.ox,u.oz]=[SLOT[i][0]*.6,SLOT[i][1]*.6]}if(!on){if(u.on){u.on=false;u.g.visible=false}return}
  u.pop=Math.min(1,u.pop+dt*4.5);u.kick=Math.max(0,u.kick-dt*(g.lv>1?8:6));const wide=lvT<.9?1+.45*Math.sin(Math.min(1,lvT/.9)*Math.PI):1,f=Math.min(1,dt*12);u.ox+=(SLOT[i][0]*wide-u.ox)*f;u.oz+=(SLOT[i][1]*wide-u.oz)*f;const k=u.pop,s=(i?.77:1)*(k<1?k*(1+.5*Math.sin(k*Math.PI)):1)*(lvT<.3?1+.35*Math.sin(lvT/.3*Math.PI):1);
  u.g.position.set(g.x+u.ox,k<1?Math.sin(k*Math.PI)*.35:0,u.oz+u.kick*.05);u.g.scale.setScalar(s);u.a.visible=g.lv<2;u.b.visible=g.lv>1;const q=u.kick,w=Math.sin(q*Math.PI)*.16+(q>.8?.10:0);u.ga.scale.set(1+w,1-w*1.1,1+w);u.gb.scale.set(1+w*.4,1-w*.9,1+w*.4)});
 if(lvT<.75&&playing&&Math.random()<dt*70){const u=guns[Math.random()*g.n|0],p=u.g.position;fire.one({x:p.x+rnd(-.15,.15),y:.9,z:p.z,vy:2.5,s:rnd(1.2,2.4),s1:2.6,r:Math.PI/2+rnd(-.05,.05),T:rnd(.2,.4),kind:5,add:.7,col:Math.random()<.5?0xffe9a0:0xffffff,al:1.3})}
 for(const r of rings){const on=r.t<r.T;if(on)r.t+=dt;r.m.visible=on&&r.t<r.T;if(!r.m.visible)continue;const k=r.t/r.T,e=1-(1-Math.min(1,k*3))**3,u=r.gun>=0?guns[r.gun].g.position:null;if(u&&!guns[r.gun].on){r.t=9;r.m.visible=false;continue}r.m.position.set(u?u.x:r.gun===-2?g.x:r.x,.02,u?u.z:r.z);r.m.scale.setScalar(lerp(r.r0,r.r1,e));r.m.rotation.y+=r.spin*dt;r.m.material.opacity=Math.min(1,(1-k)*2.2)}

 /* the giants: walking, striking, white when hit */
 bosses.forEach((b,i)=>{const o=g.boss[i],up=o.hp>0&&!b.gone;b.bar.s.visible=up&&o.z<2.5;b.g.visible=up;if(!up)return;const walk=playing&&(g.open||g.t<1)&&o.a<0;b.u+=dt*(walk?.69:.12);const idle=strideP(b.u);poseB(b,o.a>=0?blowP(o.a,idle):idle);const S=1.06;b.g.scale.setScalar(S);b.g.position.set(o.x,0,o.z);b.g.rotation.y=o.z<ZC?Math.atan2(mid(Math.min(-3.3,o.z+1))-o.x,1)*.7:Math.atan2(g.x-o.x,1.5-o.z)*.6;b.flash(0xfffaf4,Math.min(.82,o.hit*.95)*(.75+.25*Math.sin(clock*38)));
  b.bar.s.position.set(o.x,1.92,o.z-.2);b.bar.set(o.hp)});

 /* the men */
 const x0=camera.position.x,M=men;M.begin(clock,-50,4);
 for(const m of g.blue){if(m.kw!==m.k){if(m.kw!==undefined||m.k>=0)m.w=.85;m.kw=m.k}m.w=Math.max(0,(m.w||0)-dt*2.6);const fresh=m.k<0,a=m.t,s=fresh?.55+.5*Math.min(1,a*9):1;M.man(true,m.x,m.z,m.j,fresh?clamp((a-.07)*5,0,.62):m.w*.8,{one:fresh||m.lane>0,s,y:fresh?Math.max(0,.34-a*2.6):0,fight:m.f>0,run:2.7})}
 for(const r of g.red)M.man(false,r.x,r.z,r.j,0,{fight:r.f>0,run:over?2.6:1.5,one:r.z>ZC});
 if(g.dead.length&&squT<=0){squT=.07;play('squish',.10,rnd(.9,1.4))}
 M.fallen(g.dead);M.end(dt);
 lumps.step(dt);plates.step(dt);fx.step(dt);fire.step(dt);
 shake=Math.max(0,shake-dt*1.4);const sh=shake*.10;camera.position.set(g.x+rnd(-sh,sh),EY+rnd(-sh,sh),EZ);camera.lookAt(camera.position.x,camera.position.y-EY,LZ);camera.updateMatrixWorld()}
return{scene,camera,build,frame,resize,grab:()=>game.x,steer:(tx,d)=>{if(game.state==='play')game.tx=clamp(tx+d*6.4*Math.max(1,innerWidth/innerHeight/.8),XL,XR)},again:()=>build()}};
