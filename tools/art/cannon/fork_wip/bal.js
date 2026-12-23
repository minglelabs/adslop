// how other ways of playing end, for a few settings at once
const fs=require('fs');const SRC=fs.readFileSync(__dirname+'/fork.js','utf8');
const mul=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const lag=(f,d)=>{const q=[];return g=>{q.push([g.t,f(g)]);while(q.length>1&&q[1][0]<=g.t-d)q.shift();return q[0][1]}};
for(const a of process.argv.slice(2)){const over=JSON.parse(a);let src=SRC;for(const k in over){const re=new RegExp('([ ,;(]|const )'+k+'=(-?[\\d.]+)');if(!re.test(src))throw k;src=src.replace(re,(m,p)=>p+k+'='+over[k])}
 const FORK=new Function(src+';return FORK')();
 // a person: looks up every .35 s, is off by a little, goes back to the middle a bit late
 const human=(seed,skill)=>{const r=mul(seed+99);let next=0,aim=0,stay=0;return g=>{if(g.t>=next){next=g.t+.25+.35*r()*(2-skill);const b=g.lead||g.boss[0],near=b.hp>0&&b.z>-7.6-skill;let w=0;if(g.t<2.4)w=0;else if(g.n<4+skill*3&&g.t<9&&!(b.z>-7.2))w=-2.2;else if(g.t>10.4&&g.k<1&&!near)w=2.5;else if(g.k<3&&g.k>0&&!near&&g.gates.filter(q=>q.on).length&&r()<.5+skill*.2)w=2.5;else if(g.n<9&&!near&&r()<.25)w=-2.2;aim=w+(r()-.5)*(.9-.4*skill)}return aim}};
 const P={ad:()=>g=>FORK.adPlay(g.t),bot:()=>FORK.BOT,slow:()=>lag(FORK.BOT,.5),guns6:()=>g=>g.t<2.6?0:g.n<6&&g.t<9?-2.3:0,greedy:()=>g=>g.t<2.6?0:g.n<10?-2.3:g.t>10&&g.k<1?2.56:0,late:()=>g=>g.t<5?0:g.n<6&&g.t<9?-2.3:g.t>11&&g.k<1?2.56:0,good:s=>human(s,1),fair:s=>human(s,.5),weak:s=>human(s,0),idle:()=>()=>0};
 console.log(a);for(const n in P){const N=n==='good'||n==='fair'||n==='weak'?16:3,o=[];let w=0;for(let s=1;s<=N;s++){const g=new FORK.Fork(mul(s)),f=P[n](s);let sl=0;while(g.t<80&&g.state!=='win'&&g.state!=='lose'){g.tx=f(g);g.update(1/60);for(const e of g.ev)if(e.k==='slam')sl++;g.ev.length=0;g.dead.length=0}if(g.state==='win')w++;o.push((g.state==='win'?'':'-')+g.t.toFixed(0)+'/'+sl)}console.log('  '+n.padEnd(7),w+'/'+N,o.join(' '))}}
