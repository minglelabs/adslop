// How hard is a game? The same three people play all of them, and the share of rounds they win can be compared with the cherry blossom castle, the yardstick (about 55, 40 and 27 of 100).
//   node scripts/level.js <game>[,<game>…] [rounds each, 24] ["old ~> new"…]     e.g. node scripts/level.js castle,horde 40     node scripts/level.js HEDGE 30 "HOUR=17 ~> HOUR=14"
// Games: castle bridge horde army0-2 carjam0-3 king0-2 pumpkin0-2 wool0-4 pour0-2 cart0-2 gear0-2 hole oil0-2 and the maps of the cannon game: CANNON CLIFF SNOW SIEGE FORK KEG WATCH SKULL PIER RIFT BURG HEDGE GOLD WHEAT.
// For most of the cannon maps the last line says when the round ends if the squad stands where the ad's player stood at every second: about as in the ad (AD_DIFF.md), whatever else is changed.
// "old ~> new" tries a value without touching the page. MINUTES=3 stops after so long (default 5), WORKERS=4 uses fewer processes.
const fs=require('fs'),path=require('path'),{fork}=require('child_process');
// think: seconds between two looks at the screen; slip: how often he does something else until the next look; shake: how far off he aims; plan: how far his idea of when to go is off, for the whole round; pick: how many moves of a puzzle he looks at before he takes the best of them
const P={good:{think:.35,slip:.04,shake:.12,plan:.08,pick:8},fair:{think:.75,slip:.12,shake:.2,plan:.18,pick:5},poor:{think:1.25,slip:.22,shake:.3,plan:.32,pick:3}};
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const logic=f=>fs.readFileSync(path.join(__dirname,'../site',f),'utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
const edit=(s,E,key)=>{for(const p of E){const i=p.indexOf(' ~> '),a=p.slice(0,i),b=p.slice(i+4),c=s.split(a).length-1;if(c!==1)throw Error(c+' times in '+key+': '+a);s=s.replace(a,()=>b)}return s};
// every number the built-in player (BOT) compares with, loosened, so that each person decides a little too early or too late; flags and levels (whole numbers up to 3) stay as they are
const loosen=code=>{let n=0;const out=code.replace(/([<>]=?\s*)(-?\d*\.?\d+)(?![\d.]|\s*=>)/g,(m,a,b)=>{const v=+b;return Number.isInteger(v)&&Math.abs(v)<=3?m:`${a}(${b}*(globalThis.PLAN?globalThis.PLAN[${n++}]:1))`});return{code:out,n}};
const plan=(n,s,r)=>Array.from({length:n},()=>Math.exp(s*Math.sqrt(-2*Math.log(1-r()))*Math.cos(6.2832*r())));
const R0=Math.random;let DT=1/60;   // as long as a step of the rules in the page (`advance`)
const CLS={CANNON:'Cannon',CLIFF:'Cliff',SNOW:'Snow',SIEGE:'Siege',FORK:'Fork',KEG:'Keg',WATCH:'Watch',SKULL:'Skull',PIER:'Pier',RIFT:'Rift',BURG:'Burg',HEDGE:'Hedge',GOLD:'Gold',WHEAT:'Wheat'};
// one round: g the game, act(g,t) what the person does before every step
const run=(g,act,lim=200)=>{let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<lim){act(g,t);if(g.tick&&!g.update)g.tick(DT);else g.update(DT);if(g.ev)g.ev.length=0;if(g.dead)g.dead.length=0;t+=DT}return{win:g.state==='win',end:g.state!=='win'&&g.state!=='lose',t}};
// form: nobody plays every round equally fast; the same spread as his plans have
const form=(K,r)=>K?Math.exp(K.plan*(r()+r()+r()-1.5)*2):1;
const gap=(K,r)=>K.think*(.6+.8*r()),move=(K,r)=>(.6+1.2*K.think)*(.7+.6*r());
// a map of the cannon game
function cannon(key,E){let src=logic('shooter.html');const from=src.indexOf(`\nconst ${key}=`),keys=Object.keys(CLS),next=keys[keys.indexOf(key)+1],to=next?src.indexOf(`\nconst ${next}=`):src.length;
 const all=E.filter(p=>p.startsWith('ALL ')).map(p=>p.slice(4));let mine=edit(src.slice(from,to),E.filter(p=>!p.startsWith('ALL ')),key);
 const b0=mine.lastIndexOf('const BOT='),b1=mine.indexOf('\nreturn{',b0);let bot=mine.slice(b0,b1),ad='';const cut=bot.search(/\n(\/\/ what the player|const AD=)/);if(cut>0){ad=bot.slice(cut);bot=bot.slice(0,cut)}
 const Q=loosen(bot);src=edit(src.slice(0,from),all,'the shared part')+mine.slice(0,b0)+Q.code+ad+mine.slice(b1);const S=new Function(src+`;return ${key}`)(),C=S[CLS[key]];
 return(w,seed)=>{const r=rng(seed*7919+13);Math.random=rng(seed*31+5);const g=new C(rng(seed*7+1));for(const k in S.BOT)delete S.BOT[k];const K=P[w];globalThis.PLAN=K?plan(Q.n,K.plan,r):null;let nx=.6,tx=g.x;const ph=r()*6;
  // what the ad's player does; the snow fort has no list of it: middle, left room until the x99 opens, right room, middle, right room
  const ad=key==='SNOW'?(g,t)=>g.t<8||g.t>=27&&g.t<33&&!!g.room.L.out?S.CX:!g.room.L.out?S.ROOM.L.pts[0][0]:S.ROOM.R.pts[0][0]:S.adPlay&&((g,t)=>S.adPlay(t));if(w==='ad'&&!ad){Math.random=R0;return{none:true}}
  const o=run(g,(g,t)=>{let x=null;if(w==='ad'){x=ad(g,t);if(S.adHush)g.hush=S.adHush(t)}else if(w!=='idle'){x=S.BOT(g);if(K){if(t>=nx){nx=t+gap(K,r);tx=r()<K.slip?-2.8+5.6*r():x==null?g.x:x}x=tx+Math.sin(t*2.1+ph)*K.shake}}else x=['PIER','RIFT','BURG','HEDGE','GOLD','SNOW','WHEAT'].includes(key)?null:0;
   if(x!=null&&(g.state==='play'||key!=='CLIFF'&&key!=='SNOW'))g.tx=x});Math.random=R0;return o}}
const seeded=(seed,f)=>{const r=rng(seed*7919+13);Math.random=rng(seed*31+5);const o=f(r);Math.random=R0;return o};
const M={
 castle(l,E){const{Castle,WALL}=new Function('module',edit(logic('castle.html'),E,'castle')+';return{Castle,WALL}')(undefined);
  const goal=(g,m,d,K)=>{const p=g.p,q=g.pads.filter(q=>!q.done&&q.vis)[0];let T=null;if(q&&g.coins>=q.cost-q.paid){m.can+=d;if(m.can>=K.think)T=q}else m.can=0;
   if(!T){let b=null,bd=1e9;for(const c of g.drops)if(c.t>.45){const e=Math.hypot(p.x-c.x,p.z-c.z);if(e<bd){bd=e;b=c}}T=b||{x:-1.5,z:3.6}}
   const[a,b]=WALL,side=o=>Math.sign((b[0]-a[0])*(o.z-a[1])-(b[1]-a[1])*(o.x-a[0]));if(side(p)!==side(T)&&(p.x<-1.4||T.x<-1.4)&&Math.hypot(p.x+1.2,p.z-1.9)>.7)T={x:-1.2,z:1.9};return T};
  return(w,seed)=>seeded(seed,r=>{const g=new Castle(),K=P[w],m={can:0};let nx=0,T=null;return run(g,(g,t)=>{if(!K)return;if(t>=nx){const d=gap(K,r);nx=t+d;T=goal(g,m,d,K);if(r()<K.slip)T={x:-9+13*r(),z:-4+10*r()}}const p=g.p,dx=T.x-p.x,dz=T.z-p.z,d=Math.hypot(dx,dz);if(d>.3){g.jx=dx/d;g.jz=dz/d}else g.jx=g.jz=0},400)})},
 horde(l,E){const{Horde,sea,GC,GN}=new Function('module',edit(logic('horde.html'),E,'horde')+';return{Horde,sea,GC,GN}')(undefined);
  const goal=(g,m,d,K)=>{const p=g.p,q=g.pads.find(q=>q.vis&&!q.done);let T=null;if(q&&g.coins>=q.cost-q.paid){m.can+=d;if(m.can>=K.think)T=q}else m.can=0;
   return T||g.drops.filter(c=>c.t>.4&&!sea(c.x,c.z)&&c.x<5).sort((a,b)=>Math.hypot(p.x-a.x,p.z-a.z)-Math.hypot(p.x-b.x,p.z-b.z))[0]||{x:-2.4,z:-4.4}};
  return(w,seed)=>seeded(seed,r=>{const g=new Horde(),K=P[w],m={can:0};let nx=0,T=null;return run(g,(g,t)=>{if(!K)return;if(t>=nx){const d=gap(K,r);nx=t+d;T=goal(g,m,d,K);if(r()<K.slip)T={x:-9+13*r(),z:-9+13*r()}}
   const p=g.p,side=o=>(o.x-GC[0])*GN[0]+(o.z-GC[1])*GN[1]>0;let A=T;if(side(p)!==side(A)&&Math.hypot(p.x-GC[0],p.z-GC[1])>1)A={x:GC[0],z:GC[1]};const dx=A.x-p.x,dz=A.z-p.z,d=Math.hypot(dx,dz);if(d>.3){g.jx=dx/d;g.jz=dz/d}else g.jx=g.jz=0},400)})},
 army(l,E){const Q=loosen(`function BOT(g){const p=g.p;if(g.L.kind==='day'){const q=g.nextPair();return q?(apply(...q.r,p.n)>=apply(...q.l,p.n)?2.5:-2.5):0}
   const b=g.boss;let f=-99;for(const e of g.reds)if(e.z>f)f=e.z;if(b.hp>0&&b.z>-13&&p.n>150)return bestAmp(g.L);if(!g.gate.up&&g.right.length&&f<-3.5)return RIGHT;
   if(f>-5.8||g.hold&&f>-7.6){g.hold=true;return bestAmp(g.L)}g.hold=false;return p.n<40?LEFT:g.gate.up?3.5:bestAmp(g.L)}`);
  const{Army,BOT}=new Function(edit(logic('army.html'),E,'army')+`\nfunction bestAmp(L){const a=L.amps,w=(MID[1]-MID[0])/a.length;let bi=0;a.forEach((v,i)=>{if(v>a[bi])bi=i});return MID[0]+w*(bi+.5)}\n${Q.code};return{Army,BOT}`)();
  return(w,seed)=>seeded(seed,r=>{const g=new Army(l),K=P[w];globalThis.PLAN=K?plan(Q.n,K.plan,r):null;let nx=.3,tx=0;const ph=r()*6;return run(g,(g,t)=>{if(w==='idle')return;if(!K){g.tx=BOT(g);return}if(t>=nx){nx=t+gap(K,r);tx=r()<K.slip?-3.6+7.2*r():BOT(g)}g.tx=tx+Math.sin(t*2.1+ph)*K.shake})})},
 bridge(l,E){let s=edit(logic('bridge.html'),E,'bridge');const i=s.lastIndexOf('const BOT='),Q=loosen(s.slice(i));const{Bridge,BOT}=new Function(s.slice(0,i)+Q.code+';return{Bridge,BOT}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Bridge(),K=P[w];globalThis.PLAN=K?plan(Q.n,K.plan,r):null;let nx=.3,tx=0;const ph=r()*6;return run(g,(g,t)=>{if(w==='idle')return;if(!K){g.tx=BOT(g);return}if(t>=nx){nx=t+gap(K,r);tx=r()<K.slip?-2.9+5.8*r():BOT(g)}g.tx=tx+Math.sin(t*2.1+ph)*K.shake})})},
 // the sliding gate is followed all the time, a little off; what to go for is decided at every look
 pour(l,E){const{Pour,XMIN,X1}=new Function(edit(logic('pour.html'),E,'pour')+';return{Pour,XMIN,X1}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Pour(l,rng(seed*7+1)),K=P[w];let nx=.3,go='gate';const ph=r()*6,off=form(K,r);return run(g,(g,t)=>{if(w==='idle')return;const near=Math.min(999,...g.foes.map(f=>f.x-(f.kind==='boss'?20:0)));
   if(!K||t>=nx){if(K)nx=t+gap(K,r);go=K&&r()<K.slip?XMIN+(X1-14-XMIN)*r():g.need-g.net<=(near-105)/17*off?'net':'gate'}
   if(go==='net')g.tx=XMIN+2;else if(go==='gate'){const lead=.72+Math.max(0,g.cool),x=g.bigAt(g.t+lead*(1+(K?Math.sin(t*1.3+ph)*K.shake:0)));g.tx=(x<151?181:x)+(K?Math.sin(t*2.1+ph)*K.shake*45:0)}else g.tx=go})})},
 cart(l,E){const{Cart}=new Function(edit(logic('cart.html'),E,'cart')+';return{Cart}')(),lim=(v,a,b)=>v<a?a:v>b?b:v,CREW=66;
  return(w,seed)=>seeded(seed,r=>{const g=new Cart(l,rng(seed*7+1)),K=P[w],pl=()=>form(K,r),A=[pl(),pl(),pl(),pl()];let nx=.3,go='start',mode=0;const ph=r()*6;
   const want=()=>{let near=999;for(const f of g.foes)near=Math.min(near,(f.x-f.w-CREW)/f.v);if(!g.wall)return'room';if(g.t<1)return'start';if(g.bar>0||g.key<0){if(near>(mode===1?1.6*A[0]:3.2*A[1])){mode=1;return'bar'}}else if(g.open&&near>(mode===2?1.9*A[2]:6*A[3])){mode=2;return'room'}mode=0;return g.t<6?'start':'gate'};
   return run(g,(g,t)=>{if(w==='idle')return;if(!K||t>=nx){if(K)nx=t+gap(K,r);go=K&&r()<K.slip?40+(g.open?271:189)*r():want()}const e=K?Math.sin(t*2.1+ph)*K.shake*45:0;
    g.tx=go==='room'?303+e*.3:go==='start'?215+e*.5:go==='bar'?52+e*.5:go==='gate'?lim(g.bigAt(g.t+.26*(1+(K?Math.sin(t*1.3+ph)*K.shake*2:0))),70,186)+e*.6:go})})},
 carjam(l,E){const{Lot}=new Function(edit(logic('carjam.html'),E,'carjam')+';return{Lot}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Lot(l),K=P[w],F=form(K,r);let nx=1;return run(g,(g,t)=>{if(w==='idle')return;if(t<nx)return;if(!K){nx=t+.5;const id=g.next();if(id>=0)g.tap(id);return}
   const free=g.slots.filter(s=>s<0).length;if(!free){nx=t+.3;return}nx=t+move(K,r)*F;const lot=g.cars.filter(c=>c.st==='lot');if(!lot.length)return;if(r()<K.slip){g.tap(lot[Math.floor(r()*lot.length)].id);return}
   // the colour of the first person nobody can take yet
   const room=[0,0];for(const c of g.cars)if(c.st==='drive'||c.st==='park')room[c.col]+=c.cap-c.seats-c.pend;let q=g.qi;while(q<g.queue.length&&room[g.queue[q]]>0)room[g.queue[q++]]--;const wcol=g.queue[Math.min(q,g.queue.length-1)];
   const can=lot.filter(c=>!g.blocker(c)),see=[];for(let i=0;i<K.pick&&can.length;i++)see.push(can.splice(Math.floor(r()*can.length),1)[0]);if(!see.length)return;
   const val=c=>{let v=c.col===wcol?10:0;if(c.col!==wcol){g.put(c,-1);if(lot.some(o=>o!==c&&o.col===wcol&&!g.blocker(o)))v+=1;g.put(c,c.id)}return v+c.cap*.1};let b=null,bv=-1;for(const c of see){const v=val(c);if(v>bv){bv=v;b=c}}
   if(bv<10&&free<=2&&r()<(w==='good'?.95:w==='fair'?.8:.6)){nx=t+.5+K.think*.5;return}g.tap(b.id)},400)})},
 king(l,E,key='king'){const{Board,B,near,routeCost}=new Function(edit(logic(key+'.html'),E,key)+';return{Board,B,near,routeCost}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Board(l),K=P[w],F=form(K,r);let nx=1;return run(g,(g,t)=>{if(w==='idle'||t<nx)return;if(!K){nx=t+.8;const m=g.best();if(m)g.swap(m.a,m.b);return}nx=t+move(K,r)*F;if(r()<K.slip)return;
   const T=g.tiles,A=[];for(let a=0;a<T.length;a++)for(const b of[a+1,a+B.c])if(near(a,b)){const m=g.test(a,b);if(m.length)A.push([a,b,m])}let top=null;for(let i=0;i<K.pick&&A.length;i++){const[a,b,m]=A.splice(Math.floor(r()*A.length),1)[0];
    [T[a],T[b]]=[T[b],T[a]];const keep=m.map(i=>T[i]);for(const i of m)T[i]=0;const cost=routeCost(T);m.forEach((i,k)=>T[i]=keep[k]);[T[a],T[b]]=[T[b],T[a]];const sc=cost*10-m.length-m.reduce((s,i)=>s+(i/B.c|0),0)*.05;if(!top||sc<top.sc)top={a,b,sc}}
   if(top)g.swap(top.a,top.b)})})},
 pumpkin(l,E){return M.king(l,E,'pumpkin')},
 wool(l,E){const{newGame}=new Function(edit(logic('wool.html'),E,'wool')+';return{newGame}')();
  return(w,seed)=>seeded(seed,r=>{const g=newGame(l),K=P[w],F=form(K,r);if(K)g.R=rng(seed*7+1);let nx=.8;return run(g,(g,t)=>{if(w==='idle'||t<nx)return;if(!K){nx=t+.7;const h=g.hint();if(h>=0)g.tap(h);return}
   if(g.slots.indexOf(-1)<0||g.mixing>0){nx=t+.25;return}nx=t+move(K,r)*F;const lot=g.blocks.filter(b=>b.st==='lot');if(!lot.length)return;if(r()<K.slip){g.tap(lot[Math.floor(r()*lot.length)].id);return}
   const n=g.seg.length,wild=n<=8,near=Array(8).fill(0),lim=-(g.L.hide!==undefined?-g.L.hide:g.L.reach);for(let i=0;i<n&&g.p-i-.5>=lim;i++)near[g.seg[i]]++;for(const b of g.blocks)if(b.st==='fly'||b.st==='slot')near[b.col]-=b.left;
   const can=lot.filter(b=>g.blocker(b)<0);let best=-1,bs=-1e9;for(let i=0;i<K.pick&&can.length;i++){const b=can.splice(Math.floor(r()*can.length),1)[0],s=wild?b.cap:Math.min(b.cap,near[b.col])-.4*Math.max(0,b.cap-near[b.col]);if(s>bs){bs=s;best=b.id}}
   if(best>=0&&(bs>0||r()<.3+K.slip))g.tap(best);else nx=t+.4},300)})},
 hole(l,E){const{Town,BOT}=new Function(edit(logic('hole.html'),E,'hole')+';return{Town,BOT}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Town(rng(seed*7+1)),K=P[w];let nx=.3,a=null;return run(g,(g,t)=>{if(w==='idle')return;if(!K)return BOT(g);
   if(t>=nx){nx=t+gap(K,r);if(r()<K.slip)a=r()*6.2832;else{g.aim=null;BOT(g);a=Math.atan2(g.dy,g.dx)+(r()+r()-1)*K.shake*2.2}}if(a!==null){g.dx=Math.cos(a);g.dy=Math.sin(a)}})})},
 // he walks to where he thinks he is needed next, and stands a little off
 oil(l,E){const s=edit(logic('oil.html'),E,'oil'),i=s.lastIndexOf('const plan='),Q=loosen(s.slice(i));const{Yard,BOT,plan:next}=new Function(s.slice(0,i)+Q.code+';return{Yard,BOT,plan}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Yard(l,rng(seed*7+1)),K=P[w];globalThis.PLAN=K?plan(Q.n,K.plan,r):null;let nx=.8,T=null;const ph=r()*6;return run(g,(g,t)=>{if(w==='idle')return;if(!K)return BOT(g);
   if(t>=nx){nx=t+gap(K,r);T=r()<K.slip?{x:1+7.6*r(),z:g.zb+1+(g.len-2)*r()}:next(g)}if(!T)return;const dx=T.x+Math.sin(t*1.7+ph)*K.shake-g.x,dz=T.z+Math.cos(t*1.3+ph)*K.shake-g.z,d=Math.hypot(dx,dz);if(d>.3){g.dx=dx/d;g.dz=dz/d}else g.dx=g.dz=0})})},
 gear(l,E){const{Gears,best,PX,PY}=new Function(edit(logic('gear.html'),E,'gear')+';return{Gears,best,PX,PY}')();
  return(w,seed)=>seeded(seed,r=>{const g=new Gears(l,rng(seed*7+1)),K=P[w],F=form(K,r);let nx=.6;return run(g,(g,t)=>{if(w==='idle'||t<nx)return;if(!K){const m=best(g);if(m){g.grab(m.x,m.y);g.release(PX[m.c],PY[m.r])}nx=t+(m?1.1:.2);return}
   nx=t+(1+1.4*K.think)*(.7+.6*r())*F;
   if(r()<K.slip*2){const o=g.loose.filter(o=>o.t>.75);if(!o.length)return;const a=o[Math.floor(r()*o.length)],free=[];for(let c=0;c<5;c++)for(let q=0;q<5;q++)if(!g.at(c,q))free.push([c,q]);if(!free.length)return;const[c,q]=free[Math.floor(r()*free.length)];g.grab(a.x,a.y);g.release(PX[c],PY[q]);return}
   // he looks at some of the places a gear could go to and takes the best of them
   if(g.held)return;const G=g.grid,A=[],src=[];for(const o of g.loose)if(o.t>.75)src.push({o,x:o.x,y:o.y});for(let c=0;c<5;c++)for(let q=0;q<5;q++)if(G[c][q])src.push({c,r:q,x:PX[c],y:PY[q]});
   for(const s of src)for(let c=0;c<5;c++)for(let q=0;q<5;q++){const at=g.at(c,q);if(typeof at==='string'||(s.c===c&&s.r===q))continue;const e=s.o?s.o.g:G[s.c][s.r];if(!at||at.k==='num'&&e.k==='num'&&at.n===e.n)A.push([s,c,q,at,e])}
   const val=()=>(g.link(),g.rate()),was=val();let b=null,top=was+.03;for(let i=0;i<K.pick*3&&A.length;i++){const[s,c,q,at,e]=A.splice(Math.floor(r()*A.length),1)[0];if(!s.o)G[s.c][s.r]=null;let v;if(!at){G[c][q]=e;v=val();G[c][q]=null}else{at.n*=2;v=val()+.02;at.n/=2}if(!s.o){G[s.c][s.r]=e;v-=.06}else v+=.031;if(v>top){top=v;b={x:s.x,y:s.y,c,r:q}}}
   g.link();if(b){g.grab(b.x,b.y);g.release(PX[b.c],PY[b.r])}})})}};
const make=(key,E)=>{if(CLS[key])return cannon(key,E);const m=/^([a-z]+)(\d*)$/.exec(key);if(!m||!M[m[1]])throw Error('no game '+key);return M[m[1]](+(m[2]||0),E)};
if(process.argv[2]==='worker'){const G={};process.on('message',m=>{let o;try{DT=m.key==='castle'?1/120:1/60;o=(G[m.key]||(G[m.key]=make(m.key,m.edits)))(m.who,m.seed)}catch(e){o={err:String(e.message).slice(0,200)}}process.send({...m,edits:0,o})});process.send({ready:1})}
else{const[,,what='castle',...rest]=process.argv,rounds=/^\d+$/.test(rest[0])?+rest.shift():24,names=what.split(','),W=['good','fair','poor','idle'],res={},q=[],t0=Date.now();
 for(let i=1;i<=rounds;i++)for(const who of W)if(who!=='idle'||i<=2)for(const key of names)q.push({key,edits:rest,who,seed:i});
 for(let i=1;i<=8;i++)for(const key of names)if(CLS[key])q.push({key,edits:rest,who:'ad',seed:i+2});
 const kids=[];let busy=0,over=false;const med=a=>{a=a.sort((x,y)=>x-y);return a.length?a[a.length>>1].toFixed(0):'-'};
 const show=()=>{for(const key of names){const R=res[key]||{},rate=w=>{const a=R[w]||[];return a.length?a.filter(o=>o.win).length/a.length:NaN},A=W.slice(0,3),all=A.flatMap(w=>R[w]||[]),err=Object.values(R).flat().find(o=>o.err);
   console.log(key.padEnd(9),A.map(w=>`${w} ${(100*rate(w)).toFixed(0).padStart(3)}%`).join('  '),`mean ${(100*A.reduce((s,w)=>s+rate(w),0)/3).toFixed(0)}  rounds ${Math.min(...A.map(w=>(R[w]||[]).length))}  won at ${med(all.filter(o=>o.win).map(o=>o.t))} s  lost at ${med(all.filter(o=>!o.win).map(o=>o.t))} s  nobody there: ${(R.idle||[]).some(o=>o.win)?'WINS':'lost'} at ${med((R.idle||[]).map(o=>o.t))} s`,all.some(o=>o.end)?'SOME ROUNDS NEVER END':'',err?'ERROR '+err.err:'');
   const ad=(R.ad||[]).filter(o=>!o.none);if(ad.length)console.log('          as the ad\'s player: '+ad.map(o=>(o.win?'won ':'lost ')+o.t.toFixed(0)).join(', '))}
  console.log(`${((Date.now()-t0)/1000).toFixed(0)} s${q.length?`, ${q.length} rounds left out`:''}`)};
 const stop=()=>{if(over)return;over=true;for(const k of kids)k.kill();show();process.exit()};setTimeout(stop,60e3*(process.env.MINUTES||5));
 for(let i=0;i<Math.min(+(process.env.WORKERS||6),q.length);i++){const k=fork(__filename,['worker']);kids.push(k);k.on('message',m=>{if(over)return;if(!m.ready){busy--;const R=res[m.key]=res[m.key]||{};(R[m.who]=R[m.who]||[]).push(m.o)}const j=q.shift();if(j){busy++;k.send(j)}else if(!busy)stop()})}}
