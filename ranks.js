/* The records of the games and the hall of fame. One file (ranks.json) in the data folder, held in memory.
   A player is a random code made by their browser and known to nobody else: it is never sent back to anyone. What others see is the name, the levels and the time.
   games: {slot:{player:{n:name,l:levels beaten,t:seconds, the best of each level added up,d:day}}}   hall: {player:{n,t,d,no}} for those who have beaten every game */
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const MAX=5000,TOP=50;
module.exports=(dir,levels)=>{
 const FILE=path.join(dir,'ranks.json');let D={games:{},hall:{},no:0},timer=null,sorted={};
 try{D={...D,...JSON.parse(fs.readFileSync(FILE,'utf8'))}}catch(e){if(e.code!=='ENOENT'){console.error('ranks not readable, kept aside',e.message);fs.renameSync(FILE,FILE+'.bad-'+Date.now())}}
 const write=()=>{clearTimeout(timer);timer=null;fs.writeFileSync(FILE+'.new',JSON.stringify(D));fs.renameSync(FILE+'.new',FILE)};
 const save=()=>{timer||=setTimeout(()=>{try{write()}catch(e){console.error('ranks write failed',e.code)}},400)};
 const flush=()=>{if(timer)write()};
 // a name anybody may see: up to 12 letters, no line breaks, invisible or direction-changing signs, no addresses, nothing foul
 const FOUL=/시발|씨발|씨바|ㅅㅂ|ㅆㅂ|병신|ㅂㅅ|개새|좆|좇|보지|자지|섹스|강간|창녀|느금|니애미|fuck|nigg|cunt|faggot|\brape|hitler|porn|bitch|whore|傻逼|操你|địt|kontol|memek|putangina|شرموط|كسم/i;
 const count=s=>[...new Intl.Segmenter().segment(s)].length;
 const clean=n=>{if(typeof n!=='string'||n.length>80)return null;const s=n.normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}]/gu,'').replace(/\s+/g,' ').trim();
  return s&&s.length<=48&&count(s)<=12&&!FOUL.test(s)&&!FOUL.test(s.replace(/[\s._*-]/g,''))&&!/https?:|www\.|\.(com|net|org|kr|app|io|me|gg|xyz|ly)\b|@/i.test(s)?s:null};
 const who=p=>typeof p==='string'&&/^[a-f0-9]{32}$/.test(p)?p:null;
 // the best times of the levels, first to last. Faster than anybody could be is not taken
 const times=(v,t)=>{const L=levels[v];if(!L||!Array.isArray(t)||!t.length||t.length>L[0]||!t.every(x=>Number.isFinite(x)&&x>=L[1]&&x<36000))return null;return{l:t.length,t:Math.round(t.reduce((a,b)=>a+b)*10)/10}};
 const better=(a,b)=>b.l-a.l||a.t-b.t;
 const list=v=>sorted[v]||=Object.entries(D.games[v]||{}).sort((a,b)=>better(a[1],b[1]));
 const show=(v,p)=>{const A=list(v),i=A.findIndex(x=>x[0]===p),row=(x,i)=>({at:i+1,n:x[1].n,l:x[1].l,t:x[1].t,me:x[0]===p||undefined});
  return{count:A.length,top:A.slice(0,TOP).map(row),me:i<0?null:row(A[i],i)}};
 // where a record would stand, with the rows around it, before or after a name is put to it. Whoever had the same time first stays ahead
 const would=(v,p,r)=>{const A=list(v).filter(x=>x[0]!==p).map(x=>x[1]);let i=A.findIndex(x=>better(r,x)<0);if(i<0)i=A.length;
  A.splice(i,0,{n:'',...r,me:true});const row=(x,j)=>({at:j+1,n:x.n,l:x.l,t:x.t,me:x.me});return{at:i+1,of:A.length,board:A.map(row).filter(x=>x.at<=8||Math.abs(x.at-i-1)<=5)}};
 const day=()=>new Date(Date.now()+9*36e5).toISOString().slice(0,10);
 const hall=p=>({count:Object.keys(D.hall).length,top:Object.entries(D.hall).sort((a,b)=>a[1].no-b[1].no).slice(0,500).map(([k,h])=>({no:h.no,n:h.n,t:h.t,d:h.d,me:k===p||undefined}))});
 const short=p=>crypto.createHash('sha256').update(p).digest('hex').slice(0,16);
 // what a shared link shows (/r/<id>): everything the player has beaten, under the name they have now. The id is made from the player's code and says nothing about it
 const ids=new Map();for(const G of[...Object.values(D.games),D.hall])for(const p in G)ids.set(short(p),p);
 const card=id=>{const p=ids.get(id);if(!p)return null;const got={};let n='';for(const v in levels){const A=list(v),i=A.findIndex(x=>x[0]===p);if(i>=0){const r=A[i][1];n=r.n;got[v]={l:r.l,t:r.t,at:i+1,of:A.length}}}return n?{id,n,got}:null};
 return{flush,card,
  // what a request asks for; {error} says why not
  handle(url,a){const p=who(a?.p);if(!p)return null;
   if(url==='/rank'){if(!levels[a.v])return null;const r=a.t&&times(a.v,a.t);return{...show(a.v,p),...(r?would(a.v,p,r):{})}}
   if(url==='/rank/add'){const r=times(a.v,a.t);if(!r)return null;const n=clean(a.n);if(!n)return{error:'name'};
    const G=D.games[a.v]||={},old=G[p];if(!old&&Object.keys(G).length>=MAX){const last=list(a.v).at(-1);if(better(r,last[1])>=0)return{error:'full'};delete G[last[0]]}
    ids.set(short(p),p);G[p]=old&&better(old,r)<=0?{...old,n}:{n,...r,d:day()};delete sorted[a.v];
    // one player, one name: a new one goes on all their records
    for(const v in D.games){const o=D.games[v][p];if(o&&o.n!==n){o.n=n;delete sorted[v]}}
    save();return show(a.v,p)}
   // the first three of every game, and the player's own row
   if(url==='/ranks')return{...Object.fromEntries(Object.keys(levels).map(v=>{const r=show(v,p);return[v,{count:r.count,top:r.top.slice(0,3),me:r.me}]})),id:short(p)};
   if(url==='/hall')return hall(p);
   if(url==='/hall/add'){if(D.hall[p])return{...hall(p),no:D.hall[p].no};let sum=0;
    for(const v in levels){const r=times(v,a.got?.[v]);if(!r||r.l<levels[v][0])return{error:'missing'};sum+=r.t}
    const n=clean(a.n);if(!n)return{error:'name'};if(Object.keys(D.hall).length>=MAX)return{error:'full'};
    D.hall[p]={n,t:Math.round(sum*10)/10,d:day(),no:++D.no};save();return{...hall(p),no:D.no}}
   return null},
  // for the owner's page: every name, newest first, and taking one away
  all(){const o=[];for(const[v,G]of Object.entries(D.games))for(const[p,r]of Object.entries(G))o.push({v,id:short(p),...r});for(const[p,h]of Object.entries(D.hall))o.push({v:'hall',id:short(p),...h});return o.sort((a,b)=>a.d<b.d?1:a.d>b.d?-1:0)},
  remove(v,id){const G=v==='hall'?D.hall:D.games[v];if(!G)return false;const p=Object.keys(G).find(p=>short(p)===id);if(!p)return false;delete G[p];delete sorted[v];save();return true}}};
