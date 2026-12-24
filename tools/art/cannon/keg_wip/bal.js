// how other ways of playing end, for a few settings at once: node bal.js '{"PRESS":2.4}' '{}' ...
const fs=require('fs');const SRC=fs.readFileSync(__dirname+'/keg.js','utf8');
const mul=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
const lag=(f,d)=>{const q=[];return g=>{q.push([g.t,f(g)]);while(q.length>1&&q[1][0]<=g.t-d)q.shift();return q[0][1]}};
const only=process.env.ONLY&&process.env.ONLY.split(',');
for(const a of process.argv.slice(2)){const over=JSON.parse(a);let src=SRC;for(const k in over){const re=new RegExp('([ ,;(]|const )'+k+'=(\\[(?:[^\\[\\]]|\\[[^\\]]*\\])*\\]|-?[\\d.]+)');if(!re.test(src))throw k;src=src.replace(re,(m,p)=>p+k+'='+JSON.stringify(over[k]))}
 const KEG=new Function(src+';return KEG')(),GZ=KEG.GZ;
 // a person: looks up every .25 to .9 s, is off by a little, comes back to the middle late, does not always choose the best order
 const human=(seed,skill)=>{const r=mul(seed+99);let next=0,aim=0,goal='mid',hold=0;const first=.8+r()*(1.8-skill),want1=Math.round(6+skill*6+r()*(6-6*skill)),want2=Math.round(14+16*skill*r()+8*skill),order=r()<.35+skill*.6?'right':'left';
  return g=>{if(g.t>=next){next=g.t+.22+(.15+.5*r())*(1.5-skill);const f=g.front(),b=g.boss.find(b=>b.hp>0),on=b&&b.z>GZ-1,due=b&&!b.past?(GZ-2-b.z)/1.9:9,need=g.k<1?g.hp/(g.n*1.8):0;
   let danger=!g.gate.on||g.loose.length>0||on||g.gate.s<.35+skill*.5||f>GZ-.6-skill*1.6;if(g.lv>1&&due<1.2+skill*2.6)danger=true;if(g.k<1&&g.n>4&&need<1.2+skill)danger=!g.gate.on;
   if(danger)hold=g.t+.6+skill*.5;const mid=g.t<first||g.t<hold||goal==='mid'&&f>-10-skill*9&&g.t>3;
   if(mid)goal='mid';else{const cap=g.max,w=Math.min(cap,g.lv<2?want1:want2);if(g.k<1)goal=g.n<w?'right':'left';else if(g.k<2)goal=order==='right'?(g.n<w?'right':'left'):'left';else goal=g.n<cap&&due>4?'right':'mid'}
   aim=(goal==='mid'?0:goal==='right'?2.3:-2.95)+(r()-.5)*(.9-.4*skill)}return aim}};
 const P={ad:()=>g=>KEG.adPlay(g.t),bot:()=>KEG.BOT,slow:()=>lag(KEG.BOT,.5),mid:()=>g=>g.t<1?0:g.n<12&&g.t<5?2.3:0,left:()=>g=>g.t<1?0:g.n<12&&g.t<5?2.3:g.k<2?-2.95:0,king1st:()=>g=>{const f=g.front(),b=g.boss.find(b=>b.hp>0);return g.t<1?0:g.n<12&&g.lv<2&&f<-9?2.3:f>-8||b&&b.z>-12?0:g.k<2?-2.95:0},good:s=>human(s,1),fair:s=>human(s,.5),weak:s=>human(s,0),idle:()=>()=>0};
 console.log(a);for(const n in P){if(only&&!only.includes(n))continue;const N=n==='good'||n==='fair'||n==='weak'?16:3,o=[];let w=0;for(let s=1;s<=N;s++){const g=new KEG.Keg(mul(s)),f=P[n](s);let tag='';while(g.t<120&&g.state!=='win'&&g.state!=='lose'){g.tx=f(g);g.update(1/60);for(const e of g.ev){if(e.k==='king')tag+='K'+g.t.toFixed(0);if(e.k==='down')tag+='d'+(e.i+1);if(e.k==='open')tag+=e.by==='press'?'p':'!'}g.ev.length=0;g.dead.length=0}if(g.state==='win')w++;o.push((g.state==='win'?'':'-')+g.t.toFixed(0)+tag+(g.crushed?'x':''))}console.log('  '+n.padEnd(8),w+'/'+N,o.join(' '))}}
