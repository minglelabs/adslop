// headless check of game logic: node sim.js
const s=require('fs').readFileSync('site/index.html','utf8').match(/<script>([\s\S]*)<\/script>/)[1].split('/* ---------- Shell')[0];
new Function(s+`
const step=(g,t)=>{for(let i=0;i<t*60;i++)g.update(1/60)};
const pin=(l,order)=>{const g=new Pin(l);step(g,1);for(const i of order){if(g.state==='play')g.pins[i].out=.01;step(g,3)}return g.state+' gold='+g.got+' '+(g.msg||'')};
for(const[l,o]of[[0,[]],[0,[0]],[0,[1,0]],[1,[]],[1,[1,0,2]],[1,[0]],[1,[2,1,0]],[2,[]],[2,[2,0,1]],[2,[0]],[2,[1,2,0]]])console.log('pin',l,JSON.stringify(o),pin(l,o));
const tower=(l,order)=>{const g=new Tower(l);for(const v of order){const f=g.t[g.i].findIndex(x=>x.v===v);g.down(250,g.floorY(f)-40);if(!g.job)return'NOJOB '+v;step(g,1.5)}return g.state+' '+g.n};
console.log('tower',tower(0,[3,7,12,20,40]),tower(1,[8,15,'×2',50,45,160]),tower(1,[8,'×2',15,50,45,160]),tower(2,[11,20,30,'×2',140,200,'×3',1400]),tower(2,[11,20,30,'×2',140,'×3',200,1400]));
for(const mode of['best','random','worst'])for(const l of[0,3]){let w=0;for(let i=0;i<300;i++){const g=new Run(l);for(let k=0;k<3600&&g.state==='play';k++){const r=g.rows.find(r=>r.pair&&!r.done);if(r){if(r.c==null){const v=r.pair.map(([o,v])=>OP[o](g.n,v)),b=v[0]>v[1]?0:1;r.c=mode==='best'?b:mode==='worst'?1-b:+(Math.random()<.5)}g.tx=r.c?.55:-.55}g.update(1/60)}w+=g.state==='win'}console.log('run lvl',l,mode,w+'/300')}
`)();
// ice river runs in its own page: a bot breaks ice, gets steaks cut and feeds the crowd until the gate opens
{const s=require('fs').readFileSync('site/ice.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
for(let k=0;k<3;k++){const g=new River();let t=0;while(g.state==='play'&&t<600){BOT(g);g.update(1/60);t+=1/60}
 console.log('ice run',k,g.state,'t='+t.toFixed(0)+'s','fed',g.fed,'bought',g.pads.filter(q=>q.done).map(q=>q.id).join(','))}
`)()}
// save the king: a bot swaps the tiles that open the cheapest way down; doing nothing must lose
{const s=require('fs').readFileSync('site/king.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
for(let l=0;l<3;l++)for(const bot of[true,false]){const g=new Board(l);let t=0,cd=1;while(g.state==='play'&&t<120){if(bot&&(cd-=1/60)<=0){cd=.8;const m=g.best();if(m)g.swap(m.a,m.b)}g.update(1/60);g.ev.length=0;t+=1/60}
 console.log('king',l,bot?'bot':'idle',g.state,'t='+t.toFixed(0)+'s','taps',g.taps);if(g.state!==(bot?'win':'lose'))throw new Error('king level '+l+' broken')}
`)()}
// castle runs in its own page: a bot picks up coins and buys every pad in order; the late game is meant to be close, so the bot only has to win some runs; standing still must lose
{const s=require('fs').readFileSync('site/castle.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
const R=Math.random;let wins=0;for(let k=0;k<5;k++){let sd=k*977+11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const g=new Castle();let t=0;while(g.state==='play'&&t<600){BOT(g);g.update(1/60);t+=1/60}
 console.log('castle run',k,g.state,'t='+t.toFixed(0)+'s','towers',g.towers.length,'hp',g.hp,'kills',g.kills);wins+=g.state==='win'}Math.random=R;if(!wins)throw new Error('castle bot never won')
{const g=new Castle();let t=0;while(g.state==='play'&&t<400){g.update(1/60);t+=1/60}console.log('castle idle',g.state,'t='+t.toFixed(0)+'s','towers',g.towers.length,'hp',g.hp);if(g.state!=='lose')throw new Error('castle must be lost without towers')}
`)()}
// car jam: the hint bot clears every lot in time, also at an easy pace, and doing nothing runs out of time; the lot is built so the hinted order always works
{const s=require('fs').readFileSync('site/carjam.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
for(const pace of[.5,1.1,0])for(let l=0;l<4;l++){const g=new Lot(l);let t=0,cd=0;while(g.state==='play'&&t<400){if(pace&&(cd-=1/60)<=0){cd=pace;const id=g.next();if(id>=0)g.tap(id)}g.update(1/60);g.ev.length=0;t+=1/60}
 console.log('carjam',l,pace?'a car every '+pace+'s':'idle',g.state,'left',g.time.toFixed(0),'t='+t.toFixed(0)+'s','cars',g.cars.length,'people',g.queue.length);if(g.state!==(pace?'win':'lose')||!pace&&!g.late)throw new Error('carjam level '+l+' broken')}
`)()}
// archer squad runs in its own page: a bot grabs flowing +1 boxes, fights behind the damage gates, breaks the gate for +99 and beats the army; doing nothing must lose
{const s=require('fs').readFileSync('site/army.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
function bestAmp(L){const a=L.amps,w=(MID[1]-MID[0])/a.length;let bi=0;a.forEach((v,i)=>{if(v>a[bi])bi=i});return MID[0]+w*(bi+.5)}
function bot(g){const p=g.p;if(g.L.kind==='day'){const q=g.nextPair();if(q)g.tx=apply(...q.r,p.n)>=apply(...q.l,p.n)?2.5:-2.5;return}
 // grab +1s, meet the army behind the biggest number gate before it gets close, break the gate, take the +99s
 const b=g.boss;let f=-99;for(const e of g.reds)if(e.z>f)f=e.z;
 if(b.hp>0&&b.z>-13&&p.n>150)g.tx=bestAmp(g.L);
 else if(!g.gate.up&&g.right.length&&f<-3.5)g.tx=RIGHT;
 else if(f>-5.8||g.hold&&f>-7.6){g.hold=true;g.tx=bestAmp(g.L)}
 else{g.hold=false;g.tx=p.n<40?LEFT:g.gate.up?3.5:bestAmp(g.L)}}
for(let l=0;l<LEVELS.length;l++)for(const play of[true,false]){const g=new Army(l);let t=0;while(g.state==='play'&&t<240){if(play)bot(g);g.update(1/60);g.ev.length=0;t+=1/60}
 console.log('army',l,play?'bot':'idle',g.state,'t='+t.toFixed(0)+'s','n',g.p.n,'kills',g.kills);if(g.state!==(play?'win':'lose'))throw new Error('army level '+l+' broken')}
`)()}

// save the king in the pumpkin: same rules as king on its own levels; the bot must win, doing nothing must lose
{const s=require('fs').readFileSync('site/pumpkin.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
for(let l=0;l<3;l++)for(const bot of[true,false]){const g=new Board(l);let t=0,cd=1;while(g.state==='play'&&t<120){if(bot&&(cd-=1/60)<=0){cd=.8;const m=g.best();if(m)g.swap(m.a,m.b)}g.update(1/60);g.ev.length=0;t+=1/60}
 console.log('pumpkin',l,bot?'bot':'idle',g.state,'t='+t.toFixed(0)+'s','taps',g.taps);if(g.state!==(bot?'win':'lose'))throw new Error('pumpkin level '+l+' broken')}
`)()}
// horde runs in its own page: a bot pays for each pad as soon as it can, picks up coins it can reach and waits behind the gate; it must win most runs, a slow bot still some; standing still must lose, and so must a bot that never gets the last weapon
{const s=require('fs').readFileSync('site/horde.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Horde,BOT}=new Function(s+';return{Horde,BOT}')();
 const R=Math.random;for(const[skill,need]of[[1,3],[.55,1]]){let wins=0;for(let k=0;k<4;k++){let sd=k*977+11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const g=new Horde();let t=0;
  while(g.state==='play'&&t<400){BOT(g,skill);g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('horde skill',skill,'run',k,g.state,'t='+t.toFixed(0)+'s','towers',g.towers.length,'hp',g.hp,'kills',g.kills);wins+=g.state==='win'}if(wins<need)throw new Error('horde bot at skill '+skill+' won only '+wins)}
 Math.random=R;const g=new Horde();let t=0;while(g.state==='play'&&t<400){g.update(1/60);g.ev.length=0;t+=1/60}console.log('horde idle',g.state,'t='+t.toFixed(0)+'s');if(g.state!=='lose')throw new Error('horde must be lost without towers');
 for(let k=0;k<4;k++){let sd=k*977+11;Math.random=()=>(sd=sd*16807%2147483647)/2147483647;const g=new Horde();let t=0;g.pads.find(q=>q.bow).cost=1e9;while(g.state==='play'&&t<400){BOT(g);g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('horde without the great crossbow',g.state,'t='+t.toFixed(0)+'s','second giant',g.boss&&g.boss.i?Math.ceil(g.boss.hp):'-');if(g.state!=='lose')throw new Error('the second giant must stand without the great crossbow')}Math.random=R}
// the cannon shooter runs in its own page (site/shooter.html), each map's rules in one object.
// sand road map: the bot shoots the 10 box, keeps the line fed while it works the 300 box down, and beats both bosses; the second one is meant to be close, so it only has to win some runs; a cannon left in the middle must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Cannon,BOT}=new Function(s+';return CANNON')();
 const seeded=k=>()=>(k=k*16807%2147483647)/2147483647;let wins=0;
 for(const k of[0,11,977,4021,55]){const g=new Cannon(seeded(k||7));BOT.c=false;let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<200){if(k)g.tx=BOT(g);g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('cannon',k?'bot':'idle',g.state,'t='+t.toFixed(0)+'s','gun',g.gun,'box',g.box.R);if(k)wins+=g.state==='win';else if(g.state!=='lose')throw new Error('cannon must be lost by standing still')}if(!wins)throw new Error('cannon bot never won')}
// cliff road map: the bot levels up on the 10 crate, pushes blue up the path and keeps the gate fed until the boss is down; a cannon left in the middle must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Cliff,BOT}=new Function(s+';return CLIFF')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;let wins=0;
 for(const k of[0,11,977,4021]){const g=new Cliff(seeded(k||7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<200){if(k&&g.state==='play')g.tx=BOT(g);g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('cliff',k?'bot':'idle',g.state,'t='+t.toFixed(0)+'s','gun',g.gun,'box',g.box.R);if(k)wins+=g.state==='win';else if(g.state!=='lose')throw new Error('cliff must be lost by standing still')}if(wins<2)throw new Error('cliff bot hardly wins')}
// snow fort map: the bot stocks the corridor, digs out the x99 room, then digs toward x999 and tops up x99 when the open ground runs low; a cannon left where it starts, or played the way the ad's player does, must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Snow,BOT,CX,ROOM}=new Function(s+';return SNOW')(),xl=ROOM.L.pts[0][0],xr=ROOM.R.pts[0][0];
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>null,'lose'],['ad',g=>g.t<8?CX:!g.room.L.out?xl:g.t<27?xr:g.t<33?CX:xr,'lose'],['x99 only',g=>g.room.L.out?xl:BOT(g),'lose'],['ten squads dig, then x99 only',g=>!g.room.L.out?BOT(g):(g.sent=g.sent||0,g.room.R.n+g.room.R.walk.length>=10&&(g.sent=1),g.sent?xl:xr),'lose']]){const g=new Snow();BOT.mid=BOT.left=false;let t=0;
  while(g.state!=='win'&&g.state!=='lose'&&t<300){const x=g.state==='play'?ctl(g):null;if(x!=null)g.tx=x;g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('snow',name,g.state,'t='+t.toFixed(0)+'s','trenches',g.room.L.d.toFixed(1),g.room.R.d.toFixed(1));if(g.state!==want)throw new Error('snow broken')}}
// siege gorge map: the bot holds with horses and fills the war tower once for each giant; a cannon left in the middle, on the tower only or on the horses only must lose; one full tower must take at least 8000 men; the horde (its front on the field and its head in the road) may never stand still for 5 s
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Siege,BOT,ZN}=new Function(s+';return SIEGE')();
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>0,'lose'],['tower only',()=>2.2,'lose'],['horses only',()=>-1.9,'lose']]){const g=new Siege();BOT.mid=false;let t=0,at=0,f0=0,still=0,out=0,bulge=0;
  while(g.state!=='win'&&g.state!=='lose'&&t<200){g.tx=ctl(g);g.update(1/60);for(const e of g.ev)if(e.k==='burnt'&&e.n<8000)throw new Error('siege tower took only '+e.n);g.ev.length=0;t+=1/60;if(g.state==='play'){for(const F of g.files)for(const m of F.men)if(m.z>(m.in?ZN+.02:-4.9))out++;if(g.neck<-6.2)bulge=Math.max(bulge,g.at(0,8)-Math.max(g.at(-3.5,8),g.at(3.5,8)))}const f=g.f+g.neck;if(Math.abs(f-f0)>.1){f0=f;at=t}still=Math.max(still,t-at)}
  if(g.made!==g.count+g.lost+g.wait.length||g.files.reduce((n,F)=>n+F.men.length,0)!==g.count)throw new Error('siege soldiers do not add up');
  if(out)throw new Error('siege soldiers outside the field: '+out);if(bulge>1)throw new Error('siege line broken through only in the middle: '+bulge.toFixed(2));
  if(still>5)throw new Error('siege front stood still for '+still.toFixed(1)+'s');
  console.log('siege',name,g.state,'t='+t.toFixed(0)+'s','towers',g.fired);if(g.state!==want)throw new Error('siege broken')}}
// forked road map: the bot gathers cannons, holds the gates and breaks the containers; a cannon left in the middle must lose, and so must six cannons that never touch a container, and so must a player who breaks two of them but never gets the jet
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Fork,BOT}=new Function(s+';return FORK')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>0,'lose'],['no box',g=>g.t>2.6&&g.t<9&&g.n<6?-2.3:0,'lose'],['no jet',g=>g.k>1&&BOT(g)>2?0:BOT(g),'lose']]){const g=new Fork(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<120){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('fork',name,g.state,'t='+t.toFixed(0)+'s','cannons',g.n,'boxes',g.k);if(g.state!==want)throw new Error('fork broken')}}
// barrel bridge map: the bot gathers archers, frees the knight and the king and holds the gate; a squad left in the middle must lose, and so must one that only shoots at the barrels
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Keg,BOT}=new Function(s+';return KEG')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>0,'lose'],['left',()=>-2.6,'lose']]){const g=new Keg(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<120){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('keg',name,g.state,'t='+t.toFixed(0)+'s','men',g.n,'barrels',g.k,'giants',g.slain);if(g.state!==want)throw new Error('keg broken')}}
// watchtower road map: the bot gathers cannons, raises the tower, holds the gate and steps out of the way of the lance; a cannon left in the middle must lose, and so must a squad that never feeds the tower
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Watch,BOT}=new Function(s+';return WATCH')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>0,'lose'],['no tower',g=>g.t<.9?0:g.n<14&&g.front()<-7.5?-2.6:0,'lose']]){const g=new Watch(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('watch',name,g.state,'t='+t.toFixed(0)+'s','cannons',g.n,'tower',g.k);if(g.state!==want)throw new Error('watch broken')}}
// skeleton road map: the bot breaks the first box, gathers cannons, frees the pirate and the giant and comes back to the gates in time, then steps out of the way of the grown skeleton's sword; a cannon left in the middle must lose, and so must one that stays on either side or stands still in the last fight
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Skull,BOT}=new Function(s+';return SKULL')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>0,'lose'],['left',()=>-2.4,'lose'],['right',()=>2.2,'lose'],['still at the end',g=>g.part===3?0:BOT(g),'lose']]){const g=new Skull(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('skull',name,g.state,'t='+t.toFixed(0)+'s','squad',g.n,'gorillas left',g.boss.filter(b=>b.hp>0).length);if(g.state!==want)throw new Error('skull broken')}}
// pillar bridge map: the bot fells the left pillar, gathers cannons, gets out of the gorillas' way, fells the right one and takes its +99; a cannon that stays anywhere must lose. The third gorilla cannot be beaten without a +99, not even by somebody who shoots at nothing but him
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Pier,BOT}=new Function(s+';return PIER')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',()=>-.1,'lose'],['left',()=>-2.1,'lose'],['right',()=>1.8,'lose'],['never a +99',g=>{const b=BOT(g);return b>1?-.1:b},'lose']]){const g=new Pier(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('pier',name,g.state,'t='+t.toFixed(0)+'s','cannons',g.n,'gorillas',g.boss.map(b=>Math.ceil(Math.max(0,b.hp))).join('/'));if(g.state!==want||name==='never a +99'&&g.boss[2].hp<2000)throw new Error('pier broken')}}
// broken road map: after the bridge, the skeleton and the flight the bot breaks the bomb, gathers cannons, opens the pot and the box and fells both gorillas and then the grown skeleton; a cannon that never moves, stays at the boards, or stands still in the last fight must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Rift,BOT}=new Function(s+';return RIFT')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',g=>g.x,'lose'],['left',()=>-1.9,'lose'],['right',()=>2.2,'lose'],['still at the end',g=>g.part===4?0:BOT(g),'lose']]){const g=new Rift(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('rift',name,g.state,'t='+t.toFixed(0)+'s','cannons',g.n,'gorillas left',g.boss.filter(b=>b.hp>0).length);if(g.state!==want)throw new Error('rift broken')}}
// ice wall map: the bot frees the cannons one by one, keeps a dome of the x99 standing in the yard and opens the x999; a cannon that never moves, stays at one gate, or never opens the x999 must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Burg,BOT}=new Function(s+';return BURG')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',g=>g.x,'lose'],['left',()=>-2.1,'lose'],['right',()=>2.5,'lose'],['without x999',g=>{const x=BOT(g);return x>1&&g.slab[1].length<3?g.t%6<3?-2.1:.04:x},'lose']]){const g=new Burg(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('burg',name,g.state,'t='+t.toFixed(0)+'s','cannons',g.n,'ice left',g.slab[1].length,'giants down',g.downs);if(g.state!==want)throw new Error('burg broken')}}
// hedge garden map: the bot holds the middle, opens the right hedge (x20 twice) and then the left one (x99 three times); a cannon that never moves, or stays at one gate, must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Hedge,BOT}=new Function(s+';return HEDGE')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',g=>g.x,'lose'],['left',()=>-2.54,'lose'],['right',()=>2.54,'lose']]){const g=new Hedge(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('hedge',name,g.state,'t='+t.toFixed(0)+'s','open (left, middle, right)',g.open.map(o=>+!!o).join(''),'giants down',g.downs);if(g.state!==want)throw new Error('hedge broken')}}
// golden wall map: the bot opens the left bar for more cannons, sends its men through x100, wears down the 700 bar for +99 and keeps out of the gorilla's rings; a cannon that never moves or keeps to one side must lose, and so must the ad's own play. The last gorilla cannot be beaten without a +99, not even by somebody who stands in the middle with every small cannon there is
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Gold,BOT,adPlay,adHush}=new Function(s+';return GOLD')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',g=>g.x,'lose'],['left',()=>-2.6,'lose'],['right',()=>2.4,'lose'],['ad',g=>{g.hush=adHush(g.t);return adPlay(g.t)},'lose'],['never a +99',g=>g.boss[1].act==='wait'?BOT(g):g.n<22&&g.boss[1].act==='die'&&g.boss[2].act==='wait'?-2.8:0,'lose']]){const g=new Gold(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('gold',name,g.state,'t='+t.toFixed(0)+'s','cannons',g.n,'bars',g.bar.join('/'),'gorillas',g.boss.map(b=>Math.ceil(Math.max(0,b.hp))).join('/'));if(g.state!==want||name==='never a +99'&&g.boss[2].hp<2000)throw new Error('gold broken')}}
// wheat plaza map: the bot feeds x50 and sends men into the wheat when the red army is far, which opens both x99 boards; a cannon that never moves, or stays on one side, must lose
{const s=require('fs').readFileSync('site/shooter.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Wheat,BOT}=new Function(s+';return WHEAT')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[name,ctl,want]of[['bot',g=>BOT(g),'win'],['idle',g=>g.x,'lose'],['left',()=>-1.2,'lose'],['right',()=>1.2,'lose']]){const g=new Wheat(seeded(7));let t=0;while(g.state!=='win'&&g.state!=='lose'&&t<150){g.tx=ctl(g);g.update(1/60);g.ev.length=g.dead.length=0;t+=1/60}
  console.log('wheat',name,g.state,'t='+t.toFixed(0)+'s','boards open',g.opened?2:g.open[0]?1:0,'giants down',g.downs);if(g.state!==want)throw new Error('wheat broken')}}
// bucket battery runs in its own page: on every level the bot, which fills the net and times drops on the sliding gate, must win at least two runs of three (the last levels are meant to be close); a bucket left where it starts must always lose; beans hit for exactly what they promise
{const s=require('fs').readFileSync('site/pour.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Pour,BOT}=new Function(s+';return{Pour,BOT}')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const[ammo,dmg]of[[9e4,60],[2e5,1e3],[2e8,1e6]]){const g=new Pour(0,seeded(5));g.foes=[{id:0,kind:'boss',x:300,y:190,hp:1e9,max:1e9,v:0,hit:0,seen:true}];g.ammo=ammo;g.burn=.12;g.fire=0;g.spawn=99;g.sent=99;g.update(1/60);if(1e9-g.foes[0].hp!==dmg)throw new Error('pour bean damage at '+ammo+': '+(1e9-g.foes[0].hp))}
 for(const l of[0,1,2])for(const play of[true,false]){let won=0;for(const k of[11,977,4021]){const g=new Pour(l,seeded(k));while(g.state==='play'&&g.t<200){if(play){const x=BOT(g);if(x!=null)g.tx=x}g.update(1/60);g.ev.length=0}
  console.log('pour',l,play?'bot':'idle',g.state,'t='+g.t.toFixed(0)+'s','chiefs',g.down+'/'+g.L.boss.length);won+=g.state==='win'}if(play?won<2:won)throw new Error('pour level '+l+' broken')}}
// cave cannon runs in its own page: on every level the bot, which leads the sliding x555, takes the key and then breaks the white bar, must win at least two runs of three; a cannon left where it starts must always lose; x555 must make 555 real rounds
{const s=require('fs').readFileSync('site/cart.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Cart,BOT}=new Function(s+';return{Cart,BOT}')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 {const g=new Cart(0,seeded(5)),to=[],b={x:120,y:339,vx:0,vy:-600,n:1,g:0};g.shots=[];g.balls=[];g.born=0;g.mult(b,555,false,to);const n=b.n+to.reduce((a,o)=>a+o.n,0);if(n!==555||to.length!==554)throw new Error('cart x555 made '+n+' rounds in '+(to.length+1)+' pieces')}
 for(const l of[0,1,2])for(const play of[true,false]){let won=0;for(const k of[11,977,4021]){const g=new Cart(l,seeded(k));while(g.state==='play'&&g.t<200){if(play){const x=BOT(g);if(x!=null)g.tx=x}g.update(1/60);g.ev.length=0}
  console.log('cart',l,play?'bot':'idle',g.state,'t='+g.t.toFixed(0)+'s','bosses',g.down+'/'+g.L.boss.length);won+=g.state==='win'}if(play?won<2:won)throw new Error('cart level '+l+' broken')}}
// the hole runs in its own page: the built-in player must win all three runs, a hole nobody moves must lose, a house must not fall into a small hole and the glass column must let its balls go
{const s=require('fs').readFileSync('site/hole.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Town,BOT,HOUSES}=new Function(s+';return{Town,BOT,HOUSES}')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 {const g=new Town(seeded(3)),h=g.things.find(o=>o.k==='red');g.x=h.x;g.y=h.y;g.update(1/60);if(h.gone)throw new Error('hole takes a house too early');g.R=g.R0=3.25;g.update(1/60);if(!h.gone)throw new Error('hole takes no house');const c=g.things.find(o=>o.k==='column');g.x=c.x;g.y=c.y;g.update(1/60);if(!c.gone||g.balls.length<100)throw new Error('hole column broken')}
 for(const play of[true,false])for(const k of play?[11,977,4021]:[11]){const g=new Town(seeded(k));while(g.state==='play'){if(play)BOT(g);g.update(1/60);g.ev.length=0}console.log('hole',play?'bot':'idle',g.state,'t='+g.t.toFixed(0)+'s','points',g.score);if((g.state==='win')!==play)throw new Error('hole broken')}}
// the oil yard runs in its own page: in every yard the built-in player must win at least two runs of three, and a worker who stands still must always lose to the film
{const s=require('fs').readFileSync('site/oil.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Yard,BOT}=new Function(s+';return{Yard,BOT}')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 for(const l of[0,1,2])for(const play of[true,false]){let won=0;for(const k of[11,977,4021]){const g=new Yard(l,seeded(k));while(g.state==='play'&&g.t<200){if(play)BOT(g);g.update(1/60);g.ev.length=0}
  console.log('oil',l,play?'bot':'idle',g.state,'t='+g.t.toFixed(0)+'s','sold',g.sold,g.why);won+=g.state==='win'}if(play?won<2:won)throw new Error('oil level '+l+' broken')}}
// caveman gears runs in its own page: on every level a player who moves the most useful gear every 1.1 s must win at least two runs of three and a board nobody touches must always lose; two equal gears must become one with their sum, and a place without a peg must take nothing
{const s=require('fs').readFileSync('site/gear.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Gears,best,PX,PY}=new Function(s+';return{Gears,best,PX,PY}')(),seeded=k=>()=>(k=k*16807%2147483647)/2147483647;
 {const g=new Gears(1,seeded(5));g.grid[1][1]={k:'num',n:1};g.link();g.grab(PX[1],PY[1]);g.release(PX[2],PY[1]);if(g.grid[2][1].n!==2||g.grid[1][1])throw new Error('gear merge broken');g.grab(PX[2],PY[1]);if(g.release(PX[0],PY[0])||g.grid[2][1].n!==2)throw new Error('gear gap takes a gear')}
 for(const l of[0,1,2])for(const play of[true,false]){let won=0;for(const k of[11,977,4021]){const g=new Gears(l,seeded(k));let next=.6;while(g.state==='play'&&g.t<200){if(play&&g.t>=next){const m=best(g);if(m){g.grab(m.x,m.y);g.release(PX[m.c],PY[m.r])}next=g.t+(m?1.1:.2)}g.tick();g.ev.length=0}
  console.log('gear',l,play?'bot':'idle',g.state,'t='+g.t.toFixed(0)+'s','beaten',g.kills,'flags',g.flag.map(v=>Math.max(0,v)).join('/'));won+=g.state==='win'}if(play?won<2:won)throw new Error('gear level '+l+' broken')}}
// wool runs in its own page: a bot that taps the hinted block every 0.8 s must unravel all five boards (coil, island, hill, sea, desert); one that taps every 4 s must lose
{const s=require('fs').readFileSync('site/wool.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{newGame,BOARDS}=new Function(s+';return{newGame,BOARDS}')();
 for(let l=0;l<BOARDS.length;l++)for(const T of[.8,4]){const g=newGame(l);let t=0,c=0;while(g.state==='play'&&t<300){if((c+=1/60)>=T){c=0;const h=g.hint();if(h>=0)g.tap(h)}g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('wool',l,'tap every',T,g.state,'t='+t.toFixed(0)+'s','taps',g.taps,'left',g.seg.length);if(g.state!==(T<1?'win':'lose'))throw new Error('wool level '+l+' broken')}}
// net-the-tuna runs in its own page: a bot nets fish, grinds them, serves steaks, buys the big net, two helpers and the gate, collects the belt's cash, then fills the soup pot; like the ad there is no way to lose, so doing nothing just goes on
{const s=require('fs').readFileSync('site/net.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
new Function(s+`
for(let k=0;k<3;k++){const g=new Catch();let t=0;while(g.state==='play'&&t<900){BOT(g);g.update(1/60);g.ev.length=0;t+=1/60}
 console.log('net bot',k,g.state,'t='+t.toFixed(0)+'s','fed',g.fed,'soup',g.soup,'cash',g.cash);if(g.state!=='win')throw new Error('net bot broken')}
{const g=new Catch();let t=0;while(g.state==='play'&&t<300){g.update(1/60);g.ev.length=0;t+=1/60}console.log('net idle',g.state,'t='+t.toFixed(0)+'s');if(g.state!=='play')throw new Error('net idle broken')}
`)()}
// bridge runs in its own page: the bot frees the ally, turns gates blue, frees the wolf and beats the giant; standing still, or shooting only one side, must lose
{const s=require('fs').readFileSync('site/bridge.html','utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
 const{Bridge,BOT,CX}=new Function(s+';return{Bridge,BOT,CX}')();
 for(const[name,play]of[['bot',BOT],['idle',()=>0],['left only',g=>g.phase==='stand'?CX:BOT(g)],['right only',g=>g.phase==='stand'?2:BOT(g)]]){const g=new Bridge();let t=0;
  while(!/win|lose/.test(g.state)&&t<300){g.tx=play(g);g.update(1/60);g.ev.length=0;t+=1/60}
  console.log('bridge',name,g.state,g.why,'t='+t.toFixed(0)+'s','squad',g.n,'wolf',g.wolf);if(g.state!==(name==='bot'?'win':'lose'))throw new Error('bridge broken')}}
