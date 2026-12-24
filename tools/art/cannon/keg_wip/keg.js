/* The sixth map of the cannon mode: the bridge with the two barrels. The rules only, no drawing.
   The archers shoot by themselves. One arrow that flies through the shut x99 gate really becomes 99 arrows, and every red man in the lane is one man.
   An arrow carries points (an archer's 2, a knight's 5): half a point for every red man it goes through. One that was not split hits a giant with all of them; the ninety-nine take less off his steel (PLATE), and what an arrow takes off a barrel is WOOD. */
const KEG=(()=>{
const clamp=(v,a,b)=>v<a?a:v>b?b:v,lerp=(a,b,k)=>a+(b-a)*k;
const GZ=-5.95,HW=1.62,XL=-2.95,XR=2.4,DIV=-1.7,          // where the gate stands, half the width of the middle lane, how far the squad can go, the rail between the left and the middle lane
 NC=12,ROW=.27,FRONT=-16.6,BACK=-100,V0=3.05,V1=.075,CALM=19,        // red men side by side, room between two of a file, where the first row stands at the start, how far back they are kept; how fast they walk, and how much faster with every second once the calm is over. Thrown far back, behind the others of their line, or when the gate is open, they run
 FREE=-22,HASTE=1.1,LEAP=.62,
 MAN=.5,DEPTH=9.3,FAR=-33,SHADE=8,SPEED=12.5,TIMES=99,LANE=.8,    // points a red man costs; how deep an arrow gets into the horde: that far beyond the line where it stood when the arrow came through the gate, where arrows drop, how far behind a giant who is near the gate they still get, how fast they are, what one becomes in the gate, and the room between two rows of those
 DMG=[2,5],COOL=[1.07,.75],LIFE=[1,3],MAX=[12,30],              // an archer and a knight: points of an arrow, seconds between two shots, red men it takes to bring him down; most men in the squad before and after the knight has joined
 KEGS=[106,1726],WOOD=[2,15],KX=-3.02,KZ=[-7.9,-18.1],KING=-8.45,HOP=2.7,      // the barrels: points, what an archer's and a knight's arrow takes off the wood, where they stand, where the second one ends up when the first is gone, how long that takes: one hop, then it glides
 HP=[6737,13529],BZ=[-36.65,-72.7],BW=[.93,1.15],PLATE=[[.16,7.5],[.3,.65]],GV=[1.95,1.85],RUSH=6.5,SLOW=[1.25,1.70],STAND=[1.55,2.9],WIND=.5,REACH=2.3,   // the giants: points, where they start, half their width, points that one of the ninety-nine arrows takes off their steel, an archer's and a knight's (an arrow that was not split counts in full), how fast they walk behind the gate (the men overtake them), how fast the second one comes when he hears that the king is free, how fast they walk on the square, how far from the gate they strike, how long they lift their arms, how near they come
 PRESS=2.2,HEAL=.5,AJAR=1.2,OUT=1.5,                                // seconds the gate holds when the horde leans on it, seconds until it is whole again, seconds it stays open; how fast they squeeze through the open gate
 PX=2.6,PGAP=2.03,PV=3.7,PULL=16.5,PEND=12,                  // the +1 boards: where they roll, room between two, how fast they roll by themselves and when somebody takes them, where they are gone
 SWING=1.3,WAVE=15,CUT=9,KDMG=320,PARRY=2,BACK2=2.4,DAZE=.9;                         // the king: seconds between two blows, how fast the golden wave flies, how deep it cuts, points it takes off a giant; how many blows of the giant he parries, how far that throws him back, how long he staggers
// places in the squad, from the middle outwards like the seeds of a sunflower
const SLOT=Array.from({length:MAX[1]+4},(_,i)=>{const r=.19*Math.sqrt(i+(i?.35:0)),a=i*2.39996+.6;return[r*Math.cos(a),r*Math.sin(a)*1.02]});
const CAP=24000;
class Keg{
 constructor(rnd=Math.random){Object.assign(this,{rnd,t:0,state:'play',ev:[],dead:[],x:0,tx:0,lv:1,end:0,slain:0,volley:1.36,vx:0,k:0,hp:KEGS[0],kz:KZ[0],kz2:KZ[1],hop:-1,leap:-1,free:-1,king:null,waves:[],loose:[],pull:0,taken:0,kills:0});
  this.squad=[this.recruit(0)];this.gate={on:true,s:1,gone:false,clear:0,open:0,press:0};this.boss=HP.map((hp,i)=>({i,hp,max:hp,x:0,z:BZ[i],a:-1,hit:0,past:false,push:0,daze:0}));
  this.X=new Float32Array(CAP);this.Z=new Float32Array(CAP);this.P=new Float32Array(CAP);this.F=new Float32Array(CAP);this.J=new Float32Array(CAP);this.K=new Uint8Array(CAP);this.L=new Uint8Array(CAP);this.S=new Uint8Array(CAP);this.B=new Float32Array(CAP);this.N=0;
  this.files=Array.from({length:NC},(_,c)=>{const q=[];for(let z=FRONT-rnd()*ROW*.8;z>BACK;z-=ROW)this.join(q,c,z);return{q,h:0}});
  this.boards=[];for(let z=6.2+2*PGAP;z>-96;z-=PGAP)this.boards.push({z,j:rnd()});
  // the end of a volley is just arriving, the next one has just come through the gate
  for(let i=0;i<15;i++)this.arrow(-1.54+i*.22,-16,1,0);this.fan(0,-7.9,0,2.8)}
 get n(){return this.squad.length}
 get wide(){return this.lv>1?.86:.80}   // archers stand closer together than knights
 get max(){return MAX[this.lv-1]}
 recruit(i){const w=this.wide*.6;return{x:this.x+SLOT[i][0]*w,z:SLOT[i][1]*w,c:this.rnd()*COOL[1],hp:LIFE[this.lv-1],j:this.rnd(),t:0}}
 join(q,c,z){const r=this.rnd;q.push({x:-HW+(c+.5+(r()-.5)*.42)/NC*2*HW,z,j:r()})}
 arrow(x,z,k,l,p=DMG[l],f=FAR){if(this.N>=CAP)return;const i=this.N++;this.X[i]=x;this.Z[i]=this.B[i]=z;this.K[i]=k;this.L[i]=l;this.S[i]=k;this.P[i]=p;this.F[i]=f;this.J[i]=this.rnd()}
 // one arrow becomes ninety-nine, fifteen side by side
 fan(l,z,o,p=DMG[l]){const sx=(this.rnd()-.5)*.2,f=this.front()-DEPTH;for(let q=0;q<TIMES;q++)this.arrow(-1.54+(q%15)*.22+sx,z-o-(q/15|0)*LANE,1,l,p,f)}
 drop(i){const l=--this.N;if(i<l){this.X[i]=this.X[l];this.Z[i]=this.Z[l];this.K[i]=this.K[l];this.L[i]=this.L[l];this.S[i]=this.S[l];this.P[i]=this.P[l];this.F[i]=this.F[l];this.J[i]=this.J[l];this.B[i]=this.B[l]}}
 die(m,red,hard=0,dx=0,dz=red?-1:1){this.dead.push({x:m.x,z:m.z,red,hard,dx,dz})}
 update(dt){this.t+=dt;if(this.state==='win'||this.state==='lose')return;const V=V0+V1*Math.max(0,this.t-CALM),play=this.state==='play';
  if(this.state==='overrun'){for(const b of this.boss)if(b.a>=0)b.a=Math.min(WIND+.3,b.a+dt);if((this.end-=dt)<=0){this.state='lose';this.ev.push({k:'lose'})}}
  if(this.state==='flood'){this.end-=dt;this.sweep-=17*dt;for(const f of this.files)while(f.h<f.q.length&&f.q[f.h].z>this.sweep){this.die(f.q[f.h++],true,1,(this.rnd()-.5)*1.4,-1)}for(const r of this.loose)this.die(r,true,1,0,-1);this.loose.length=0;if(this.end<=0){this.state='win';this.ev.push({k:'win'})}}
  const x0=this.x;this.x+=clamp(this.tx-this.x,-14*dt,14*dt);this.vx=(this.x-x0)/dt;const S=this.squad;
  S.forEach((m,i)=>{m.t+=dt;const j=this.king?i+3:i,s=SLOT[Math.min(j,SLOT.length-1)],k=Math.min(1,dt*13),w=this.wide;m.x+=(clamp(this.x+s[0]*w,-4.05,3.42)-m.x)*k;m.z+=(s[1]*w-m.z)*k});
  if(play||this.state==='flood')this.shoot(dt);this.fly(dt);if(play)this.barrels(dt);this.roll(dt);
  if(this.state!=='flood')this.march(dt,V);if(play)this.giants(dt);if(play)this.watch(dt);if(this.king)this.blade(dt);
  if(play&&!this.n){this.state='overrun';this.end=1.3;this.ev.push({k:'overrun'})}}
 // archers let go together, knights one after the other. Nobody shoots into the +1 boards; on the way back they start a little sooner
 shoot(dt){if(this.x>(this.vx<-1?1.7:1.35))return;const S=this.squad;let n=0;const let_=m=>{let x=m.x;x=x<DIV?Math.min(x,DIV-.2):clamp(x,DIV+.25,1.45);if(x<DIV&&this.k>=KEGS.length)return;this.arrow(x,m.z-.35,0,this.lv-1);m.c=COOL[this.lv-1];m.s=.2;n++};
  if(this.lv<2){if((this.volley-=dt)<=0){this.volley+=COOL[0];S.forEach(let_)}}else for(const m of S)if((m.c-=dt)<=0)let_(m);if(n)this.ev.push({k:'shot',n})}
 hitFile(i){const x=this.X[i],f=this.files[clamp((x+HW)/(2*HW)*NC|0,0,NC-1)];while(f.h<f.q.length&&this.P[i]>0){const m=f.q[f.h];if(m.z<this.Z[i]-.1)break;f.h++;this.P[i]-=MAN;this.kills++;this.die(m,true,1,(this.rnd()-.5)*.8,-1)}}
 fly(dt){const s=SPEED*dt,{X,Z,K,L,P,F}=this,g=this.gate,near=this.boss.find(b=>b.hp>0&&b.z>-17),far=near?Math.max(FAR,near.z-SHADE):FAR;
  for(let i=this.N-1;i>=0;i--){Z[i]-=s;const x=X[i],k=K[i];
   if(!k){let off=false;if(this.loose.length)for(let q=this.loose.length-1;q>=0;q--){const r=this.loose[q];if(Math.abs(r.x-x)<.2&&r.z>=Z[i]-.1&&r.z<=Z[i]+s+.2){this.loose.splice(q,1);this.die(r,true,1,0,-1);this.kills++;if((P[i]-=MAN)<=0){off=true;break}}}
    if(!off)for(const b of this.boss)if(b.hp>0&&b.z>GZ-.4&&Math.abs(x-b.x)<BW[b.i]&&Z[i]<=b.z+.45){this.hurt(b,DMG[L[i]],x);this.ev.push({k:'bite',x,z:b.z+.5});off=true;break}
    if(off){this.drop(i);continue}
    if(x<DIV){if(Z[i]<=GZ)K[i]=2;continue}
    if(Z[i]>GZ)continue;
    if(!g.on){K[i]=1;F[i]=this.front()-DEPTH;continue}
    const p=P[i],l=L[i];this.drop(i);this.ev.push({k:'gate',x});this.fan(l,GZ-.2,this.rnd()*.4,p);continue}
   if(k===2){if(P[i]<=0)this.drop(i);else if(this.k<KEGS.length&&Z[i]<=this.kz+(this.k?1.15:.75)){this.split(L[i],x);this.drop(i)}else if(Z[i]<(this.k<KEGS.length?-30:-18.8))this.drop(i);continue}
   this.hitFile(i);if(P[i]<=0||Z[i]<Math.max(F[i],far)){this.drop(i);continue}
   // a giant covers the men behind him: no arrow gets past the line he stands on, so the front stays straight
   for(const b of this.boss)if(b.hp>0&&Z[i]<=b.z+.35&&Z[i]>b.z-1.5){const at=Math.abs(x-b.x)<BW[b.i];if(!at&&b.z>GZ-.3)continue;if(at)this.hurt(b,this.S[i]?PLATE[b.i][L[i]]:DMG[L[i]],x);this.drop(i);break}}}
 hurt(b,p,x){b.hp-=p;b.hit=1;if(b.hp<=0){b.hp=0;this.slain++;this.ev.push({k:'down',i:b.i,x:b.x,z:b.z});if(this.boss.every(q=>q.hp<=0)&&this.state==='play'){this.state='flood';this.end=3.2;this.sweep=Math.max(GZ,b.z)+1;this.gate.on=!this.gate.gone;this.ev.push({k:'flood'})}}}
 // the barrels on the left: the first one hides a knight, who makes knights of all the archers, the second one the king
 split(l,x){this.hp-=this.k&&this.hop<1.25?[1,1.5][l]:WOOD[l];this.ev.push({k:'hit',x,i:this.k});if(this.hp>0)return;this.hp=0;const i=this.k++;this.ev.push({k:'break',i});for(let q=0;q<this.N;q++)if(this.K[q]===2)this.P[q]=0;if(!i){this.hp=KEGS[1];this.leap=LEAP;this.hop=0;this.kz=KZ[1]}else this.free=.95}
 barrels(dt){if(this.k===1&&this.hop<1.25){this.hop=Math.min(1.25,this.hop+dt/HOP);const t=Math.min(1,this.hop)*HOP;this.kz=t<.65?lerp(KZ[1],-15.25,1-(1-t/.65)**2):lerp(-15.25,KING,(t-.65)/(HOP-.65))}
  if(this.leap>0&&(this.leap-=dt)<=0){this.lv=2;for(let q=this.N-1;q>=0;q--)if(!this.K[q]){if(this.rnd()<.15)this.L[q]=1,this.P[q]=DMG[1];else this.drop(q)}for(const m of this.squad)m.hp=LIFE[1],m.c=.1+this.rnd()*COOL[1];this.ev.push({k:'level'})}
  if(this.free>0&&(this.free-=dt)<=0){this.king={c:.5,s:0,p:0};this.ev.push({k:'king'})}}
 // the king's blow: a golden wave as wide as the squad, as wide as the lane beyond the gate
 blade(dt){const K=this.king;K.s=Math.max(0,K.s-dt);if((this.state==='play'||this.state==='flood')&&(K.c-=dt)<=0&&this.x<1.4&&this.x>DIV){K.c=SWING;K.s=.55;this.waves.push({x:clamp(this.x,-.5,.5),z:-.6,f:0,w:1.1});this.ev.push({k:'swing'})}
  for(let i=this.waves.length-1;i>=0;i--){const w=this.waves[i];w.z-=WAVE*dt;if(w.z<GZ)w.w=HW,w.x=0;let gone=w.z<FAR||w.f&&w.z<w.f-CUT;
   for(let q=this.loose.length-1;q>=0;q--){const r=this.loose[q];if(Math.abs(r.x-w.x)<w.w+.2&&r.z>w.z-.2){this.loose.splice(q,1);this.die(r,true,2,(r.x-w.x)*.8,-1)}}
   if(w.z<GZ)for(const f of this.files)while(f.h<f.q.length&&f.q[f.h].z>w.z){if(!w.f)w.f=f.q[f.h].z;this.kills++;this.die(f.q[f.h++],true,2,(this.rnd()-.5)*1.2,-1)}
   for(const b of this.boss)if(!gone&&b.hp>0&&w.z<b.z+.4&&w.z>b.z-1.5){gone=true;this.ev.push({k:'cut',x:b.x,z:b.z});this.hurt(b,KDMG,b.x)}
   if(gone)this.waves.splice(i,1)}}
 // the +1 boards roll down the right lane, faster while somebody takes them
 roll(dt){const B=this.boards,S=this.squad,mine=this.state==='play'&&this.x>.95,go=mine&&S.length<this.max;this.pull+=((go&&this.x>1.1?PULL:PV)-this.pull)*Math.min(1,dt*11);for(const b of B)b.z+=this.pull*dt;while(B.length&&B[0].z>PEND)B.shift();while(B[B.length-1].z>-96+PGAP)B.push({z:B[B.length-1].z-PGAP,j:this.rnd()});
  if(mine)for(let i=0;i<B.length&&B[i].z>-2.5;i++){const b=B[i];let who=null;for(const m of S)if(m.x>PX-1.12&&Math.abs(b.z-m.z+.25)<.32){who=m;break}if(!who)continue;if(S.length>=this.max){if(!b.full){b.full=true;this.ev.push({k:'full',z:b.z})}continue}
   B.splice(i--,1);const m=this.recruit(S.length);m.x=who.x+(this.rnd()-.5)*.5;m.z=who.z-.2;S.push(m);this.taken++;this.ev.push({k:'plus',m,z:b.z})}}
 // the horde: twelve files, each man behind the one before him. The shut gate holds them; through the open one they run at the squad
 march(dt,V){const g=this.gate,front=this.front(),lead=this.boss.find(b=>b.hp>0&&b.z>GZ-STAND[b.i]-.4),stop=g.on||lead?GZ-.28:1e9;let at=0;
  for(let c=0;c<NC;c++){const f=this.files[c],q=f.q,z0=f.h<q.length?q[f.h].z:BACK,run=V*(1+HASTE*(g.on?clamp(Math.max((FREE-z0)/12,(front-z0)/1.5),0,1):1));let lim=stop;if(f.h>400){q.splice(0,f.h);f.h=0}
   for(let i=f.h;i<q.length;i++){const m=q[i];const v=stop>1e8&&m.z>GZ-.45?OUT:run;if(m.z<lim)m.z=Math.min(m.z+v*dt,lim);lim=m.z-ROW*(.86+.28*m.j)}
   while(f.h<q.length&&q[f.h].z>GZ&&stop>1e8)this.loose.push(q[f.h++]);if(f.h<q.length&&q[f.h].z>GZ-.6)at++;
   while(!q.length||q[q.length-1].z>BACK+ROW){const z=(q.length?q[q.length-1].z:BACK)-ROW*(.86+.28*this.rnd()),l=q.length;this.join(q,c,z);if(q.length===l)break}}
  g.press=at/NC;const S=this.squad;
  for(let i=this.loose.length-1;i>=0;i--){const r=this.loose[i];let d=9,o=null;for(const m of S){const l=Math.hypot(m.x-r.x,m.z-r.z);if(l<d)d=l,o=m}if(!o){r.z+=V*1.4*dt;if(r.z>9)this.loose.splice(i,1);continue}
   const far=clamp(((o.z-r.z)-.9)/1.6,0,1),X=lerp(o.x,r.x+(o.x-r.x)*.22,far),l=Math.hypot(X-r.x,o.z-r.z),v=V*(r.z<GZ+1?.6:1.1)*dt/Math.max(.01,l);r.x+=(X-r.x)*v;r.z+=(o.z-r.z)*v;if(d<.36){this.loose.splice(i,1);this.die(r,true,1,0,-1);if(--o.hp<=0){S.splice(S.indexOf(o),1);this.die(o,false);this.ev.push({k:'lost',x:o.x,z:o.z})}else this.ev.push({k:'clash',x:o.x,z:o.z})}}}
 // the gate: it turns grey while they lean on it and gives way in the end; when a giant smashes it, what it has made of the arrows is gone too. It swings shut again after AJAR seconds, sooner when nobody stands in it; a giant holds it open. What the second giant smashes stays smashed
 watch(dt){const g=this.gate;if(g.gone)return;if(g.on){if(g.press>.3){g.s-=dt/PRESS*g.press;if(g.s<=0)this.burst('press')}else g.s=Math.min(1,g.s+dt/HEAL);return}
  g.open+=dt;if(this.boss.some(b=>b.hp>0&&b.z>GZ-STAND[b.i]-.4)){g.clear=0;return}g.clear+=dt*(this.loose.some(r=>r.z<GZ+1)||this.files.some(f=>f.h<f.q.length&&f.q[f.h].z>GZ-.75)?1:AJAR/.5);
  if(g.clear>AJAR){g.on=true;g.s=1;g.clear=0;for(const f of this.files)for(let i=f.h;i<f.q.length&&f.q[i].z>GZ-.28;i++)f.q[i].z=GZ-.28;this.ev.push({k:'shut'})}}
 burst(by,gone=false){const g=this.gate;g.on=false;g.open=0;g.clear=0;g.s=0;g.gone=gone;if(by==='giant')for(let i=this.N-1;i>=0;i--)if(this.S[i])this.drop(i);this.ev.push({k:'open',by,gone,f:this.front()})}
 giants(dt){for(const b of this.boss){if(b.hp<=0)continue;b.hit=Math.max(0,b.hit-dt*5);const g=this.gate;if(b.push>0){b.push-=dt;b.z=Math.max(GZ+.6,b.z-BACK2/.3*dt);continue}if((b.daze=Math.max(0,b.daze-dt))>0)continue;
   if(b.a>=0){const was=b.a;b.a+=dt;if(was<WIND&&b.a>=WIND){if(!b.past){b.past=true;this.ev.push({k:'slam',x:b.x,z:b.z,i:b.i,gate:true});if(g.on||b.i&&!g.gone)this.burst('giant',b.i===HP.length-1)}
      else if(this.king&&this.king.p<PARRY){this.king.p++;b.push=.3;b.a=-1;b.daze=DAZE;this.king.s=.55;this.king.c=.5;this.ev.push({k:'parry',x:b.x,z:b.z+1.2,i:b.i});this.hurt(b,KDMG,b.x);continue}
      else{this.ev.push({k:'slam',x:b.x,z:b.z,i:b.i});for(const m of this.squad)this.die(m,false,2,(m.x-b.x)*.7,1);this.squad.length=0;this.crushed=true;this.state='overrun';this.end=1.9;this.ev.push({k:'overrun'});return}}
    if(b.a>(b.i?1.5:1.15))b.a=-1;continue}
   if(!b.past){b.z+=(b.i&&this.king&&b.z<-14?RUSH:GV[b.i])*dt;if(b.z>=GZ-STAND[b.i]){b.z=GZ-STAND[b.i];b.a=0;this.ev.push({k:'wind',i:b.i,z:b.z})}}
   else{b.z+=SLOW[b.i]*dt;b.x+=clamp(this.x-b.x,-.8*dt,.8*dt);if(b.z>=-REACH){b.a=0;this.ev.push({k:'wind',i:b.i,z:b.z})}}}}
 front(){let z=-1e9;for(const f of this.files)if(f.h<f.q.length)z=Math.max(z,f.q[f.h].z);return z}
}
/* Plays by itself: a dozen archers, the knight, then whatever the horde leaves time for. */
const BOT=g=>{const f=g.front(),b=g.boss.find(b=>b.hp>0),near=b&&b.z>-30&&b.z<GZ,sway=Math.sin(g.t*1.4)*.35;if(g.t<.9)return 0;if(!g.gate.on||g.loose.length)return sway;
 if(g.n<12&&f<-9)return 2.3;if(g.k<1)return f>-8.6||near&&b.z>-13?sway:KX;if(near||f>-9.5||g.gate.s<.9)g.stay=g.t+1.1;if(g.t<(g.stay||0))return sway;if(g.n<26)return 2.3;return g.k<2?KX+.1:sway};
// what the player of the ad did, second by second
const AD=[[0,.08],[.5,.06],[1,.75],[1.5,1.79],[2,2.32],[2.5,2.25],[3,1.2],[3.5,.14],[4,.07],[4.5,-.11],[5,-1.35],[5.5,-2.7],[6,-2.9],[12.6,-2.95],[13,-2.8],[13.5,-1.62],[14,-.63],[14.5,-.3],[15.5,-.37],[16,-.29],[16.5,.1],[17,.41],[18,.41],[18.5,.1],[19,-.62],[19.5,-.62],[20,-.78],[20.5,-2.28],[21,-2.95],[26.5,-2.95],[27,-2.6],[27.15,-1.6],[27.5,-1.0],[28,0],[28.5,.37],[30,.42],[30.5,1.23],[31,2.33],[32.5,2.24],[33,1.32],[33.5,.17],[34,-.16],[34.5,-.6],[35,-.7],[36,-.1],[60,0]],
 adPlay=t=>{let i=1;while(i<AD.length-1&&t>AD[i][0])i++;const[a,x]=AD[i-1],[b,y]=AD[i];return lerp(x,y,clamp((t-a)/(b-a),0,1))};
return{LEAP,HOP,GZ,HW,XL,XR,DIV,NC,ROW,V0,MAN,TIMES,DMG,COOL,MAX,KEGS,KX,KZ,KING,HP,BW,WIND,STAND,REACH,PX,PGAP,PEND,SLOT,SWING,Keg,BOT,adPlay}})();
