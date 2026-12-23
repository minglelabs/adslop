/* The fifth map of the cannon mode: a road that forks. The rules only, no drawing.
   Every little man is one man here: a shot that runs through x2, x3 and x4 really becomes 24 men, and each of them takes one red man, one point of a giant or one point of a container with him. */
const FORK=(()=>{
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,k)=>a+(b-a)*k;
const LINE=1.5,XL=-2.45,XR=2.7,ZC=-3.3,       // the middle lane is 3 wide; how far the cannons can go; where the corridor starts
 NUM=[2,3,4],GZ=[-3.6,-4.55,-5.55],GS=[-10.51,-11.47,-12.51],DOWN=1.1,   // the gates in the corridor, where they wait at first, how long they take to roll down
 HP=[500,600,1500],BZ=[-11.25,-16.4,-25.3],REACH=1.05,WIND=.3,   // the giants, where they stand at first, how far they strike, how long they lift their arms
 OPEN=1.12,SWING=.2,V0=.65,V1=.006,          // when the door swings over and how long it takes; how fast the horde walks, and how much faster with every second
 NR=8,ROW=.36,BACK=-46,                       // red men side by side, room between two rows, how far up the road they are kept
 RUN=4.4,DASH=13,COOL=[.35,.225],             // how fast a man runs, how much faster he leaves the muzzle; seconds between two volleys of a cannon of the first and of the second kind
 PT=2.35,PGAP=.85,PV=1.28,PULL=4,STOCK=9,PZ=-9.2,PX=-2.42,   // the +1 boards: when they come, room between two, how fast they roll by themselves and when somebody takes them, how many are waiting, where they come out
 BOX=[38,189,768],BT=10,BOXZ=-3.35,           // the containers, when they come up, where the first one stands
 MAX=10,HITS=180,ROOM=26,DUEL=.2,BLOW=1.0,SX=1.35,SZ=1.2,HALF=.35,BURST=1.3,TOUCH=.6;                     // most cannons side by side; most men who can strike a giant in one second; most men in a quarter unit of the corridor
// where the cannons of the group stand: the first in the middle, the others around it
const SLOT=[[0,0],[.44,.03],[-.44,.03],[-.22,.45],[.22,.45],[-.22,-.42],[.22,-.42],[-.66,.45],[.66,.45],[0,.87]];
// the walls left and right of the fighting: the curb of the left branch, and the door with the curb behind it. As CURB and WEDGE in tools/art/cannon/land.py
const LW=[[-3.3,-1.42],[-5.5,-1.44],[-6.5,-1.57],[-7,-1.72],[-8,-2.07],[-9,-2.52],[-10,-2.97],[-11,-3.32],[-12,-3.57],[-13,-3.74],[-14,-3.86],[-16,-3.92],[-90,-3.92]],
 RW=[[-3.3,1.42],[-6,1.46],[-7,1.66],[-7.7,1.79],[-8,1.61],[-9,.99],[-10,.38],[-10.75,-.08],[-11.3,-.38],[-11.8,-.63],[-12.6,-.88],[-13.4,-1.03],[-15,-1.13],[-90,-1.13]];
const table=T=>{const a=new Float32Array(1000);for(let i=0;i<1000;i++){const z=-i/16;let k=1;while(k<T.length-1&&z<T[k][0])k++;const[p,x]=T[k-1],[q,y]=T[k];a[i]=lerp(x,y,clamp((z-p)/(q-p),0,1))}return a},LA=table(LW),RA=table(RW),
 at=(A,z)=>{const v=clamp(-z*16,0,998),i=v|0;return A[i]+(A[i+1]-A[i])*(v-i)},left=z=>at(LA,z),right=z=>at(RA,z),mid=z=>(left(z)+right(z))/2;
// a net of small squares over the road, to find who stands near whom
class Net{constructor(s){this.s=s;this.w=Math.ceil(9/s);this.h=Math.ceil(56/s);this.a=new Int32Array(this.w*this.h);this.nx=new Int32Array(4096)}
 of(x,z){const i=clamp((x+4.5)/this.s|0,0,this.w-1),j=clamp((4-z)/this.s|0,0,this.h-1);return j*this.w+i}
 fill(L){this.a.fill(-1);if(this.nx.length<L.length)this.nx=new Int32Array(L.length*2);for(let i=0;i<L.length;i++){const c=this.of(L[i].x,L[i].z);this.nx[i]=this.a[c];this.a[c]=i}}}
class Fork{
 constructor(rnd=Math.random){this.rnd=rnd;this.t=0;this.state='play';this.ev=[];this.dead=[];this.end=0;this.x=0;this.tx=0;this.n=1;this.lv=1;this.cool=.2;
  this.blue=[];this.red=[];this.boss=HP.map((hp,i)=>({i,hp,max:hp,x:mid(BZ[i]),z:BZ[i],a:-1,room:0,hit:0}));this.gates=NUM.map((n,i)=>({n,at:GZ[i],z:GS[i],was:GS[i],on:true}));this.f=BZ[0];
  this.panels=[];this.stock=STOCK;this.out=0;this.k=0;this.hp=BOX[0];this.wait=BT;this.gift=-1;this.jet=-1;this.slain=0;this.made=0;this.near=new Net(.25);this.foe=new Net(.5);this.fill=new Int16Array(64);
  for(let z=-9.66;z>BACK;z-=ROW)this.row(z);this.tail=BACK}
 row(z){for(let i=0;i<NR;i++){const y=z+(this.rnd()-.5)*ROW*.8,u0=(i+.5+(this.rnd()-.5)*.5)/NR,x=y>-10.75?lerp(left(y)+.1,(y+10.75)*-.613-.22,u0):lerp(left(y),right(y),u0),u=clamp((x-left(y))/(right(y)-left(y)),0,1);if(this.boss.some(b=>b.hp>0&&((x-b.x)/.62)**2+((y-b.z)/.34)**2<1))continue;this.red.push({x,z:y,u,j:this.rnd(),f:0,m:null})}}
 // where the i-th cannon is
 gun(i){return[this.x+SLOT[i][0],SLOT[i][1]]}
 die(m,red,hard=0,dx=0,dz=red?-1:1){this.dead.push({x:m.x,z:m.z,red,hard,dx,dz})}
 add(x,z,lane,k){this.blue.push({x,z,lane,k,t:k<0?0:1,u:-1,f:0,m:null,b:null,j:this.rnd()});this.made++}
 update(dt){this.t+=dt;const t=this.t,V=V0+V1*t;
  if(this.state==='win'||this.state==='lose')return;
  if(this.state==='overrun'){if((this.end-=dt)<=0){this.state='lose';this.ev.push({k:'lose'})}}
  if(this.state==='flood'){this.end-=dt;this.wave-=15*dt;for(let i=this.red.length-1;i>=0;i--)if(this.red[i].z>this.wave){this.die(this.red[i],true,2,(this.rnd()-.5)*1.4,-1);this.red.splice(i,1)}if(this.end<=0){this.state='win';this.ev.push({k:'win'})}}
  this.x+=clamp(this.tx-this.x,-14*dt,14*dt);
  {const u=clamp(t/DOWN,0,1),v=u*.72+.28*u*u*(3-2*u);this.gates.forEach((g,i)=>{g.was=g.z;g.z=lerp(GS[i],GZ[i],v)})}
  if(!this.open&&t>=OPEN){this.open=true;this.ev.push({k:'door'})}
  if(this.state!=='overrun')this.shoot(dt);this.boards(dt);this.boxes(dt);
  if(this.state==='play'||this.state==='overrun')this.march(dt,V);if(this.state==='play')this.giants(dt,V);
  this.run(dt);if(this.jet>=0)this.fly(dt);
  if(this.state==='play'&&!this.n){this.state='overrun';this.end=1.1;this.ev.push({k:'overrun'})}}
 // a volley: every cannon with something ahead of it fires. Nobody shoots into the +1 boards, nor at an empty right lane
 shoot(dt){if((this.cool-=dt)>0)return;this.cool+=COOL[this.lv-1];const jam=this.fill[2]>ROOM*1.5;let n=0;
  for(let i=0;i<this.n;i++){const[x,z]=this.gun(i),lane=x<-LINE?-1:x>LINE+.05?1:0;if(lane<0||lane&&(this.k>=BOX.length||this.wait>.4)||!lane&&jam)continue;n++;
   for(let q=0;q<(this.lv>1?3:1);q++)this.add(x+(this.lv>1?(q-1)*(i?.105:.13):0),z-(i?.42:.55)-(q===1?.16:0),lane,-1)}
  if(n)this.ev.push({k:'shot',n});this.cool=Math.max(this.cool,0)}
 // the +1 boards roll down the left lane, faster when somebody is taking them; whoever touches one gets one more cannon
 boards(dt){if(this.t<PT)return;const P=this.panels,mine=this.x<-LINE+.35,go=mine&&this.n<MAX;if(!P.length&&this.t<PT+.1){for(let i=0;i<7;i++)P.push({z:PZ+(6-i)*PGAP,j:this.k});this.stock-=7;this.ev.push({k:'boards'})}
  this.pv=(this.pv||0)+((go?PULL:this.t<PT+1.6?PV*.55:PV)-(this.pv||0))*Math.min(1,dt*9);this.stock+=PV/PGAP*dt*(this.stock<STOCK?1:0);for(const p of P)p.z+=this.pv*dt;
  if(this.stock>=1&&(!P.length||P[P.length-1].z>PZ+PGAP)){P.push({z:P.length?Math.min(P[P.length-1].z-PGAP,PZ+PGAP):PZ});this.stock--}
  while(P.length&&P[0].z>6)P.shift();
  if(this.state==='play')for(let i=0;i<P.length;i++){const p=P[i];if(p.off||p.z<-1.5)continue;let hit=-1;for(let q=0;q<this.n;q++){const[x,z]=this.gun(q);if(Math.abs(x-PX)<1.0&&Math.abs(p.z-z+.45)<.3){hit=q;break}}
   if(hit<0)continue;if(this.n>=MAX){if(!p.full){p.full=true;this.ev.push({k:'full'})}continue}P.splice(i--,1);this.n++;this.ev.push({k:'plus',i:this.n-1,z:p.z})}}
 // the containers come up out of the ground; the first one hides a better cannon, the last one carries the jet
 boxes(dt){if(this.wait>0&&(this.wait-=dt)<=0&&!this.k)this.ev.push({k:'up'});if(this.gift>=0&&(this.gift-=dt)<0){this.lv=2;this.cool=Math.min(this.cool,.1);this.ev.push({k:'level'})}}
 strike(x){if(this.k>=BOX.length||this.wait>0)return false;this.hp--;this.ev.push({k:'hit',x});if(this.hp<=0){const i=this.k++;this.ev.push({k:'break',i});if(i===0)this.gift=.3;if(this.k<BOX.length){this.hp=BOX[this.k];this.wait=.3}else{this.jet=0;this.ev.push({k:'jet'})}}return true}
 // the red men walk down the left branch, side by side, and straight at the cannons once they are out of the corridor
 march(dt,V){const R=this.red;if(this.open){for(const r of R){if(r.f)continue;if(r.z<ZC){r.z+=V*dt*(r.fast||1);r.x=lerp(left(r.z),right(r.z),r.u);if(r.z>=ZC)r.out=true}
    // nobody is left to stop them: they run on, past the player
    else if(!this.n)r.z+=(V*2.2+3*(r.j+.5))*dt;
    else{let bx=this.x,bz=0,d=9;for(let i=0;i<this.n;i++){const[x,z]=this.gun(i),q=Math.hypot(x-r.x,z-r.z);if(q<d)d=q,bx=x,bz=z}const v=V*2.2*dt,l=Math.max(.01,d);r.x+=(bx-r.x)/l*v;r.z+=(bz-r.z)/l*v;if(d<.42&&this.n>0){r.gone=true;this.n--;this.die(r,true);this.ev.push({k:'lost',i:this.n,x:bx,z:bz})}}}
   this.tail+=V*dt;while(this.tail>BACK+ROW){this.tail-=ROW;this.row(this.tail)}
   for(let i=R.length-1;i>=0;i--)if(R[i].gone)R.splice(i,1)}}
 giants(dt,V){let lead=null;for(const b of this.boss){if(b.hp<=0)continue;if(!lead)lead=b;b.room=Math.min(14,b.room+HITS*dt);b.hit=Math.max(0,b.hit-dt*5);
   if(b.a>=0){const was=b.a;b.a+=dt;if(was<WIND&&b.a>=WIND){const g=b.g;this.ev.push({k:'slam',x:b.x,z:b.z,i:b.i,gate:g?g.n:0});if(g)g.on=false;
      for(let i=this.blue.length-1;i>=0;i--){const m=this.blue[i],x=(m.x-b.x)/SX,z=(m.z-b.z-.6)/SZ;if(m.lane===0&&x*x+z*z<1&&this.rnd()<HALF){const l=Math.hypot(x,z)||1;this.die(m,false,2,x/l,z/l);if(m.m)m.m.f=0,m.m.m=null;this.blue.splice(i,1)}}
      if(!g){this.n=0;this.state='overrun';this.end=1.2;this.ev.push({k:'overrun'});return}}
    if(b.a>.75)b.a=-1;continue}
   if(this.open)b.z+=V*dt;b.x=b.z<ZC?mid(b.z):b.x+clamp(this.x-b.x,-1.2*dt,1.2*dt);
   const g=this.gates.filter(g=>g.on&&b.z<g.at).pop();if(g&&b.z>=g.at-REACH){b.a=0;b.g=g;this.ev.push({k:'wind',z:b.z,i:b.i})}else if(b.z>=-1.75){b.a=0;b.g=null;this.ev.push({k:'wind',z:b.z,i:b.i})}}
  this.lead=lead;if(!lead){this.state='flood';this.end=2.9;this.wave=this.f+.5;for(const g of this.gates)g.on=true;this.ev.push({k:'flood'})}}
 hurt(b,n){if(b.hp<=0)return;b.hp-=n;b.hit=1;if(b.hp<=0){b.hp=0;this.slain++;this.ev.push({k:'down',i:b.i,x:b.x,z:b.z});for(const m of this.blue)if(m.b===b)m.b=null,m.f=0;
   // he takes the men around him with him
   for(const r of this.red){const x=r.x-b.x,z=r.z-b.z,l=Math.hypot(x,z);if(!r.gone&&l<BURST){r.gone=true;if(r.m)r.m.m=null,r.m.f=0;this.die(r,true,2,x/(l||1),z/(l||1))}}}}
 run(dt){const B=this.blue,R=this.red,N=this.near,F=this.foe,H=this.fill,flood=this.state==='flood';let f=BACK;for(const r of R)if(r.z>f)f=r.z;for(const b of this.boss)if(b.hp>0&&b.z>f)f=b.z;this.f=f;
  N.fill(B);F.fill(R);H.fill(0);for(const m of B)if(m.lane===0&&m.z<.1)H[Math.min(63,-m.z*4|0)]++;
  for(let i=0;i<B.length;i++){const m=B[i];m.t+=dt;
   // the blow: both men are gone after a moment, a giant or a container loses one
   if(m.f>0){if((m.f-=dt)<=0){m.gone=true;if(m.m){m.m.gone=true;this.die(m,false);this.die(m.m,true)}else if(m.b){this.hurt(m.b,1);this.die(m,false,0,0,1)}}continue}
   let v=(flood?7.5:RUN)+(m.k<0?DASH*Math.exp(-m.t/.12):0),dx=0,dz=-1;
   if(m.lane){if(f>-4){let o=null;for(const e of R)if(!e.f&&!e.gone&&e.out&&Math.hypot(e.x-m.x,e.z-m.z)<.36){o=e;break}if(o){o.f=1;o.m=m;m.m=o;m.f=DUEL;continue}}m.z-=v*dt;if(m.z<=BOXZ+.25){if(this.strike(m.x))m.gone=true;else m.z=BOXZ+.25}m.x=clamp(m.x,1.72,3.95);continue}
   // the nearest enemy within reach: he runs at him
   if(m.z<f+1.5&&!flood){let d=1.5,o=null,b=null;const c0=((m.x+4.5)/.5|0),r0=((4-m.z)/.5|0);
    for(let r=Math.max(0,r0-2);r<=Math.min(F.h-1,r0+3);r++)for(let c=Math.max(0,c0-3);c<=Math.min(F.w-1,c0+3);c++)for(let q=F.a[r*F.w+c];q>=0;q=F.nx[q]){const e=R[q];if(e.f>0||e.gone)continue;const l=Math.hypot(e.x-m.x,e.z-m.z);if(l<d)d=l,o=e}
    for(const g of this.boss){if(g.hp<=0)continue;const l=Math.hypot(Math.max(0,Math.abs(g.x-m.x)-.8),m.z-g.z-.35)+.1;if(l<d)d=l,o=null,b=g}
    if(b){if(d<TOUCH){if(b.room>=1){b.room--;m.f=BLOW*(.7+.6*m.j);m.b=b;continue}if(d<.2)v=0}const ex=b.x+clamp(m.x-b.x,-.8,.8),l=Math.hypot(ex-m.x,b.z+.35-m.z)||1;dx=(ex-m.x)/l;dz=(b.z+.35-m.z)/l}
    else if(o){if(d<.34){o.f=1;o.m=m;m.m=o;m.f=DUEL*(.7+.6*m.j);continue}dx=(o.x-m.x)/d;dz=(o.z-m.z)/d}}
   if(m.f>0)continue;
   // room between men: whoever stands too close is pushed aside, and nobody runs into the back of the man ahead
   let px=0,pz=0;{const c0=((m.x+4.5)/.25|0),r0=((4-m.z)/.25|0);for(let r=Math.max(0,r0-1);r<=Math.min(N.h-1,r0+1);r++)for(let c=Math.max(0,c0-1);c<=Math.min(N.w-1,c0+1);c++)for(let q=N.a[r*N.w+c];q>=0;q=N.nx[q]){if(q===i)continue;const o=B[q],ax=m.x-o.x,az=m.z-o.z,l=ax*ax+az*az;if(l<.0324&&l>1e-6){const s=Math.sqrt(l),w=(.18-s)/s;px+=ax*w;pz+=az*w;if(az>.05&&Math.abs(ax)<.1&&o.v<v)v=Math.max(o.v,v*.25)}}}
   const was=m.z;let z=m.z+dz*v*dt+clamp(pz*.28,-.05,.05),x=m.x+dx*v*dt+clamp(px*.28,-.05,.05);m.v=v;
   // through the gates: one man becomes two, three, four, if there is room behind the gate
   for(let q=0;q<3;q++){const g=this.gates[q];if(m.k>=q||was<g.was||z>=g.z)continue;if(!g.on){m.k=q;continue}
    if(H[Math.min(63,-g.z*4+1|0)]>(flood?ROOM*1.5:ROOM)-g.n){z=g.z+.02;m.v=0;break}
    m.k=q;H[Math.min(63,-g.z*4+1|0)]+=g.n;for(let c=1;c<g.n;c++)this.add(clamp(x+(this.rnd()-.5)*.62,-1.3,1.3),z-this.rnd()*.22,0,q);this.ev.push({k:'gate',i:q,x})}
   const a=z<ZC?left(z)+.1:-LINE+.06,b=z<ZC?right(z)-.1:LINE-.06;
   // up the road he keeps his place between the two curbs
   if(z<-6.2&&dz<-.99){const w0=left(was)+.1,w1=right(was)-.1,u=clamp((m.x-w0)/(w1-w0),0,1);x+=lerp(a,b,u)-m.x}
   m.x=clamp(x,a,b);m.z=z;if(z<BACK+2)m.gone=true}
  let k=0;for(let i=0;i<B.length;i++)if(!B[i].gone)B[k++]=B[i];B.length=k;k=0;for(let i=0;i<R.length;i++)if(!R[i].gone){const r=R[i];if(r.f>0&&(!r.m||r.m.gone))r.f=0,r.m=null;R[k++]=r}R.length=k}
 // the jet: pass after pass along the horde, six bombs each time
 fly(dt){const was=this.jet;this.jet+=dt;const T=3.4,p=this.jet-1.6;if(p<0||this.state!=='play')return;const a=p%T,b=a-dt;if(b<0){this.aim=this.f;this.ev.push({k:'pass',z:this.f})}
  for(let i=0;i<6;i++){const s=.55+i*.09;if(b<s&&a>=s){const z=this.aim-.4-i*1.15,x=mid(z)+(i%2?.5:-.5);this.ev.push({k:'bomb',x,z});for(const r of this.red)if(!r.gone&&Math.hypot(r.x-x,(r.z-z)*.9)<.95){r.gone=true;if(r.m)r.m.m=null,r.m.f=0;const l=Math.hypot(r.x-x,r.z-z)||1;this.die(r,true,2,(r.x-x)/l,(r.z-z)/l)}
    for(const g of this.boss)if(g.hp>0&&Math.hypot(g.x-x,g.z-z)<1.5)this.hurt(g,60)}}}}
/* Plays by itself: cannons first, then the horde, the containers as soon as a giant is down, and back before the next one is at the gates. */
const BOT=g=>{const b=g.lead||g.boss[0],near=b.hp>0&&b.z>-8.2;if(g.t<2.6)return 0;if(g.t<6.4&&g.n<7)return-2.3;if(g.t<BT-.3)return Math.sin(g.t*1.3)*.6;
 if(g.k<BOX.length&&(!near||g.k<1&&g.hp<30))return 2.56;return Math.sin(g.t*1.3)*.6};
// what the player of the ad did, second by second
const AD=[[0,-.06],[1.2,.54],[1.5,.24],[2.25,-.22],[3.25,-.06],[3.7,-.3],[4.2,-2.04],[4.8,-2.26],[5.2,-1.94],[5.6,-.84],[6.2,-.66],[7.2,.76],[8.4,-.44],[8.8,.28],[9.2,.64],[10.2,.78],[10.6,1.74],[10.7,2.18],[11.2,2.6],[12.8,2.54],[13.25,2.38],[13.7,2.5],[14.3,.40],[14.4,.16],[15.2,-.2],[16.2,-.22],[17.2,-.06],[17.7,.14],[18.4,2.56],[19.2,2.44],[20.7,2.64],[21.5,2.54],[22,1.8],[22.3,.64],[23.6,-.64],[24.5,-1.36],[25,-.6],[26,.2],[60,0]],
 adPlay=t=>{let i=1;while(i<AD.length-1&&t>AD[i][0])i++;const[a,x]=AD[i-1],[b,y]=AD[i];return lerp(x,y,clamp((t-a)/(b-a),0,1))};
return{LINE,XL,XR,ZC,NUM,GZ,HP,WIND,SWING,BOX,BOXZ,BT,PX,PGAP,PT,PZ,SLOT,MAX,LW,RW,left,right,mid,Fork,BOT,adPlay}})();
