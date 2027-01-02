// Serves the game, stores anonymous usage events and matches ads to games.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const{match}=require('./match.js'),maker=require('./make.js'),ranking=require('./ranks.js');
const DIR=process.env.DATA_DIR||path.join(__dirname,'data'),LOG=path.join(DIR,'events.jsonl'),ASKS=path.join(DIR,'requests.jsonl'),KEY=process.env.STATS_KEY||'';
const MAPS={shooter:['모랫길','절벽길','눈 성','공성 협곡','갈림길','나무통 다리','망루길','해골길','기둥 다리','끊어진 길','얼음 성벽','울타리 정원','황금 벽','밀밭 광장'],wool:['','','언덕길','바다']};   // of the cannon game, and the boards of the wool game with a slot of their own on the home page
const MAX_LOG=100*1024*1024,NAMES=new Set(['share','seen','ending','all','rank','hall','book','addshow','addtap','added','visit','start','win','lose','screenshot','link','unsupported','submit','yes','no','none','make','made','makefail','leave']),GAMES=new Set(['ice','pin','run','tower','king','pumpkin','castle','carjam','shooter','army','bridge','horde','wool','net','pour','cart','gear','hole','oil']),OLD={cannon:'shooter'},NAME={shooter:'대포 부대 돌파',army:'궁수 부대 돌파',bridge:'좀비 다리 사수',net:'그물로 참치 잡기',wool:'털실 뱀 풀기',pour:'종이컵 포대',cart:'동굴 대포',gear:'톱니바퀴 원시인',hole:'구멍으로 도시 삼키기',oil:'기름 막아 돈 벌기',carjam:'주차장 탈출',horde:'붉은 군단 막기',ice:'얼음 마을 살리기',castle:'벚꽃 성 지키기',pin:'핀 뽑기',run:'숫자 문 달리기',tower:'숫자 탑 오르기',king:'임금님 구하기',pumpkin:'호박 속 임금님 구하기'};
fs.mkdirSync(DIR,{recursive:true});
// again.js (the button that starts a round over) goes on top of every page of site/, and frame.js (holds a game, lets it go) on top of every game page. In the home page's feed (?feed=1) a game has no button of its own
let page;const pages={},feeds={};
let words={};   // the home page's texts in every language, for the preview of a shared link
let levels={};   // how many levels each ad's game has and the fastest a level can be: written down once, in the home page
const load=()=>{const read=f=>fs.readFileSync(path.join(__dirname,'site',f)),frame=read('frame.js'),top=(p,js)=>Buffer.from(p.toString().replace('<head>',()=>`<head><script>${js}</script>`)),again=read('again.js');page=top(read('index.html'),again);words=require('node:vm').runInNewContext(page.toString().match(/const I18N=\{[\s\S]*?(?=\nconst LANG=)/)[0]+';I18N');Object.assign(levels,JSON.parse(page.toString().match(/const LEVELS=(\{.*?\});/)[1]));
  for(const k of GAMES)if(fs.existsSync(path.join(__dirname,'site',k+'.html'))){const p=read(k+'.html');pages[k]=top(p,frame+'\n'+again);feeds[k]=top(p,frame)}};load();
// a page edited while the server runs is served on the next reload, without a restart
{let t;fs.watch(path.join(__dirname,'site'),()=>{clearTimeout(t);t=setTimeout(()=>{try{load()}catch(e){console.error('reload',e.message)}},300)}).on('error',()=>{}).unref()}
// What a visitor sent stays in memory for 15 minutes so a game can be built from it.
const recent=new Map();setInterval(()=>{for(const[k,c]of recent)if(Date.now()-c.t>9e5)recent.delete(k)},60000).unref();
let hits=new Map(),asks=new Map(),puts=new Map();setInterval(()=>puts=new Map(),600000).unref();setInterval(()=>hits=new Map(),60000).unref();setInterval(()=>asks=new Map(),600000).unref();

function parse(body){
  let e;try{e=JSON.parse(body)}catch{return null}
  if(!e||!NAMES.has(e.n)||typeof e.v!=='string'||!/^[a-z0-9-]{8,40}$/.test(e.v))return null;
  const r={t:Date.now(),n:e.n,v:e.v};
  const k=OLD[e.k]||e.k;if(GAMES.has(k))r.k=k;
  if(Number.isInteger(e.l)&&e.l>=0&&e.l<1000)r.l=e.l;
  if(MAPS[e.k]?.[e.m-1])r.m=e.m;
  if(typeof e.r==='string'&&/^[\w.-]{1,60}$/.test(e.r))r.r=e.r;
  return r}

// one row per game; the maps of the cannon game (e.m) have rows of their own. leave: the player went on to another game (or closed the page) in the middle of a round, l is how many seconds they had played
function summarize(lines){
  const V=new Map(),fit={yes:0,no:0,none:0,make:0,made:0,makefail:0},games={};
  for(const s of lines){let e;try{e=JSON.parse(s)}catch{continue}
    const v=V.get(e.v)||{starts:0,did:new Set(),add:0,saw:new Set(),attach:false,ref:'direct',t:e.t};V.set(e.v,v);
    if(e.n==='visit'&&e.r&&v.ref==='direct')v.ref=e.r;
    if(e.n==='start')v.starts++;
    if(e.n==='screenshot'||e.n==='link'||e.n==='submit')v.attach=true;
    if(['win','ending','all','rank','hall','book','share'].includes(e.n))v.did.add(e.n);
    if(e.n==='addshow')v.add=Math.max(v.add,1);if(e.n==='addtap')v.add=2;
    if(e.n in fit)fit[e.n]++;
    const k=OLD[e.k]||e.k;if(!GAMES.has(k)||!['seen','start','win','lose','leave'].includes(e.n))continue;
    const g=games[e.m&&MAPS[k]?k+'.'+e.m:k]||=({start:0,win:0,lose:0,leave:0,sec:[],saw:new Set(),began:new Set()});if(e.n==='seen'){g.saw.add(e.v);v.saw.add(k+'.'+e.m);continue}
    g[e.n]++;if(e.n==='start')g.began.add(e.v);if(e.n==='leave')g.sec.push(e.l||0)}
  const group=f=>{const o={};for(const v of V.values()){const k=f(v),g=o[k]||=({visitors:0,started:0,two:0,attach:0});g.visitors++;g.started+=v.starts>0;g.two+=v.starts>1;g.attach+=v.attach}return o};
  const deep=[...V.values()].map(v=>v.saw.size).filter(Boolean).sort((a,b)=>a-b);
  const adds=[...V.values()].map(v=>v.add);
  const did=n=>[...V.values()].filter(v=>v.did.has(n)).length;
  return{did:{win:did('win'),ending:did('ending'),all:did('all'),rank:did('rank'),hall:did('hall'),book:did('book'),share:did('share')},add:[adds.filter(Boolean).length,adds.filter(a=>a>1).length],deep:deep.length?deep[deep.length>>1]:0,all:group(()=>'all').all||{visitors:0,started:0,two:0,attach:0},refs:group(v=>v.ref),days:group(v=>new Date(v.t+9*36e5).toISOString().slice(0,10)),games,fit}}

function parseAsk(body){
  let a;try{a=JSON.parse(body)}catch{return null}
  if(!a||typeof a.text!=='string'||!Array.isArray(a.images)||a.images.length>8)return null;
  const images=[];for(const d of a.images){if(typeof d!=='string'||d.length<100||!/^\/9j\/[A-Za-z0-9+/]+=*$/.test(d))return null;images.push({type:'image/jpeg',data:d})}
  const text=a.text.trim().slice(0,1000);
  return text||images.length?{text,images,kind:a.kind==='video'?'영상':images.length?'사진':'',lang:typeof a.lang==='string'?a.lang:'',save:a.count===true}:null}

function statsPage(s,wanted,names){
  const pct=(a,b)=>b?Math.round(a/b*100)+'%':'-',esc=x=>String(x).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`);
  const rows=o=>Object.entries(o).sort((a,b)=>b[1].visitors-a[1].visitors).map(([k,g])=>`<tr><th>${esc(k)}<td>${g.visitors}<td>${pct(g.started,g.visitors)}<td>${pct(g.two,g.visitors)}<td>${pct(g.attach,g.visitors)}`).join('');
  const head='<tr><th><th>방문자<th>시작<th>두 판 이상<th>광고 입력';
  const goal=(name,a,target)=>`<tr><th>${name}<td>${a} / ${s.all.visitors}명<td>${pct(a,s.all.visitors)}<td>${target}%<td>${s.all.visitors<100?'표본 부족':a/s.all.visitors*100>=target?'달성':'미달'}`;
  return`<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>AdSlop 통계</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:680px;margin:0 auto;padding:20px 16px;color:#13232f;background:#f4f8fa}h1{font-size:26px;margin:0}h2{font-size:18px;margin:28px 0 8px}div{overflow-x:auto}table{border-collapse:collapse;width:100%;background:#fff;font-variant-numeric:tabular-nums}td,th{padding:9px 10px;border-bottom:1px solid #dce6ec;text-align:right;white-space:nowrap}th:first-child{text-align:left}.w{white-space:normal;overflow-wrap:anywhere;font-weight:400;min-width:220px}</style>
<h1>방문자 ${s.all.visitors}명</h1><p>판단에는 100명 이상이 필요합니다. 방문자는 브라우저 기준입니다.</p>
<h2>검증 기준</h2><div><table><tr><th><th>인원<th>비율<th>목표<th>결과${goal('게임 시작',s.all.started,50)}${goal('두 판 이상 시작',s.all.two,30)}${goal('광고 입력',s.all.attach,10)}</table></div>
<h2>광고 요청 (최근 100건)</h2><p>추천에 "맞아요" ${s.fit.yes}번, "아니에요" ${s.fit.no}번. "이 중에 없어요" ${s.fit.none}번. 즉석 제작 ${s.fit.make}번 시작, ${s.fit.made}번 완성, ${s.fit.makefail}번 실패</p><div><table><tr><th>광고<th>첨부<th>찾은 게임${wanted.map(w=>`<tr><th class="w">${esc(w.text||'')}${w.summary?`<br><small>AI: ${esc(w.summary)}</small>`:''}<td>${esc(w.kind||'-')}<td>${esc(w.game?NAME[OLD[w.game]||w.game]:'없음')}`).join('')}</table></div>
<h2>랭킹과 콜렉션</h2><p>한 레벨이라도 깬 사람 ${s.did.win}명, 엔딩을 본 사람 ${s.did.ending}명, 28개를 모두 깬 사람 ${s.did.all}명. 랭킹 이름을 직접 정한 사람 ${s.did.rank}명(나머지는 깨면 저절로 붙는 이름), 명예의 전당에 새긴 사람 ${s.did.hall}명, 콜렉션을 열어 본 사람 ${s.did.book}명. 친구에게 링크를 공유한 사람 ${s.did.share}명(그 링크로 온 사람은 유입 경로의 share).</p>
${names.length?`<details><summary>올라온 이름 ${names.length}개 (지우기)</summary><div><table><tr><th>이름<th>어디<th>기록<th>날짜<th>${names.slice(0,300).map(x=>`<tr><th>${esc(x.n)}<td>${esc(x.v==='hall'?'명예의 전당 '+x.no+'번':x.v+' '+x.l+'레벨')}<td>${x.t}초<td>${x.d}<td><form method="post" action="/stats/remove"><input type="hidden" name="v" value="${esc(x.v)}"><input type="hidden" name="id" value="${x.id}"><button>지우기</button></form>`).join('')}</table></div></details>`:''}
<h2>홈 화면에 추가</h2><p>권유를 본 사람 ${s.add[0]}명, 누른 사람 ${s.add[1]}명. 추가한 아이콘으로 들어온 사람은 아래 유입 경로에 home으로 나옵니다.</p>
<h2>유입 경로별</h2><div><table>${head}${rows(s.refs)}</table></div>
<h2>첫 방문일별 (한국 시간)</h2><div><table>${head}${rows(s.days)}</table></div>
<h2>게임별</h2><p>"넘김"은 하던 판을 끝내지 않고 다른 게임으로 갔거나 닫은 횟수, "몇 초"는 그때까지 한 시간의 중간값입니다. "본 사람"은 그 광고에 1초 이상 머문 사람, "누른 비율"은 그중 게임을 시작한 사람입니다. 한 사람이 본 광고 수의 중간값은 ${s.deep}개입니다.</p><div><table><tr><th><th>본 사람<th>누른 비율<th>시작<th>승리<th>패배<th>넘김<th>몇 초${Object.entries(s.games).sort((a,b)=>b[1].start-a[1].start).map(([k,g])=>{const[n,m]=k.split('.');return`<tr><th>${NAME[n]}${m?' · '+MAPS[n][m-1]:''}<td>${g.saw.size}<td>${pct([...g.saw].filter(v=>g.began.has(v)).length,g.saw.size)}<td>${g.start}<td>${g.win}<td>${g.lose}<td>${g.leave}<td>${g.sec.length?g.sec.sort((a,b)=>a-b)[g.sec.length>>1]+'초':'-'}`}).join('')}</table></div></html>`}

// the visitor's address. Behind the Cloudflare tunnel every request comes from the tunnel itself, and Cloudflare writes the real one into this header (the port is not open to anybody else)
const who=req=>req.headers['cf-connecting-ip']||req.headers['x-real-ip']||req.socket.remoteAddress;
function allowed(req){
  if(!KEY)return false;
  const given=Buffer.from((req.headers.authorization||'').replace(/^Basic /,''),'base64').toString().replace(/^[^:]*:/,''),h=x=>crypto.createHash('sha256').update(x).digest();
  return crypto.timingSafeEqual(h(given),h(KEY))}

const ranks=ranking(DIR,levels);
// how often each ad's game was tried, for everybody to see: {'castle':[won, lost],'shooter.7':[…]}. Read from the log once and kept up to date. Giving up in the middle counts as lost, unless it was within the first 10 seconds
const tally={},count=e=>{const k=OLD[e.k]||e.k,i=e.n==='win'?0:e.n==='lose'||e.n==='leave'&&e.l>=10?1:-1;if(i<0||!GAMES.has(k))return;(tally[e.m&&MAPS[k]?k+'.'+e.m:k]||=[0,0])[i]++};
try{for(const l of fs.readFileSync(LOG,'utf8').split('\n'))if(l)try{count(JSON.parse(l))}catch{}}catch{}
const server=http.createServer((req,res)=>{
  const url=req.url.split('?')[0],send=(c,b='',h={})=>{res.writeHead(c,{'X-Content-Type-Options':'nosniff',...h});res.end(req.method==='HEAD'?undefined:b)},html={'Content-Type':'text/html; charset=utf-8'};
  // our own games run with our origin and may load their pictures and films from this server; games made from an ad (/g/...) stay in the sandbox and may load nothing
  const own=maker.HEADERS['Content-Security-Policy'].replace('sandbox allow-scripts; ','').replace('img-src',"img-src 'self'").replace('media-src',"media-src 'self'")+"; connect-src 'self'",game=page=>send(200,page,{...maker.HEADERS,'Content-Security-Policy':own});
  // a file from the disk. Safari only plays video that answers byte ranges
  const file=(f,h)=>fs.stat(f,(e,st)=>{if(e||!st.isFile())return send(404);
    const r=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range||''),a=r?+r[1]:0,b=r&&r[2]?Math.min(+r[2],st.size-1):st.size-1;
    if(a>b)return send(416,'',{'Content-Range':'bytes */'+st.size});
    res.writeHead(r?206:200,{'X-Content-Type-Options':'nosniff','Accept-Ranges':'bytes',...h,'Content-Length':b-a+1,...(r?{'Content-Range':`bytes ${a}-${b}/${st.size}`}:{})});
    if(req.method==='HEAD')return res.end();fs.createReadStream(f,{start:a,end:b}).on('error',()=>res.destroy()).pipe(res)});
  if(req.method==='POST'&&url==='/e'){
    const ip=who(req),n=(hits.get(ip)||0)+1;hits.set(ip,n);
    if(n>240){req.resume();return send(429)}
    let body='',big=false;
    req.on('data',d=>{if(body.length+d.length>500)big=true;else body+=d});
    req.on('end',()=>{const e=big?null:parse(body);if(!e)return send(400);
      fs.stat(LOG,(_,st)=>{if(st&&st.size>MAX_LOG)return send(507);fs.appendFile(LOG,JSON.stringify(e)+'\n',err=>{if(err)console.error('event write failed',err.code);else count(e);send(err?500:204)})})});
    return}
  if(req.method==='POST'&&/^\/(ranks|(rank|hall)(\/add)?)$/.test(url)){
    const ip=who(req),add=url.endsWith('/add'),M=add?puts:hits,n=(M.get(ip)||0)+1;M.set(ip,n);if(n>(add?60:240)){req.resume();return send(429)}
    let body='',big=false;req.on('data',d=>{if(body.length+d.length>6000)big=true;else body+=d});
    req.on('end',()=>{let a=null;try{a=big?null:JSON.parse(body)}catch{}const r=a&&ranks.handle(url,a);if(!r)return send(400);if(url==='/ranks')r._=tally;send(r.error?422:200,JSON.stringify(r),{'Content-Type':'application/json','Cache-Control':'no-store'})});
    return}
  // the owner takes a name away. The form is only taken from our own page
  if(req.method==='POST'&&url==='/stats/remove'){
    if(!allowed(req))return send(401,'',{'WWW-Authenticate':'Basic realm="stats"'});if(req.headers['sec-fetch-site']!=='same-origin')return send(403);
    let body='';req.on('data',d=>{if(body.length<500)body+=d});req.on('end',()=>{const f=new URLSearchParams(body);ranks.remove(f.get('v'),f.get('id'));send(303,'',{Location:'/stats'})});return}
  if(req.method==='POST'&&url==='/match'){
    const ip=who(req),n=(asks.get(ip)||0)+1;asks.set(ip,n);
    if(n>20){req.resume();return send(429)}
    const parts=[];let size=0;
    req.on('data',d=>{size+=d.length;if(size<=6e6)parts.push(d)});
    req.on('end',async()=>{if(size>6e6)return send(413);
      const a=parseAsk(Buffer.concat(parts).toString());if(!a)return send(400);
      try{const r=await match(a);
        if(a.save)fs.stat(ASKS,(_,st)=>{if(!st||st.size<MAX_LOG)fs.appendFile(ASKS,JSON.stringify({t:Date.now(),text:a.text,kind:a.kind,game:r.game,via:r.via,summary:r.summary})+'\n',e=>e&&console.error('request write failed',e.code))});
        const id=crypto.randomBytes(9).toString('hex');
        if(r.via==='ai'){if(recent.size>=60)recent.delete(recent.keys().next().value);recent.set(id,{...r.context,summary:r.summary,t:Date.now()})}
        send(200,JSON.stringify({id,game:r.game,mode:r.mode,same:r.same,canMake:r.via==='ai'&&!!r.summary&&maker.canMake(),via:r.via,summary:r.summary,linkSeen:r.linkSeen,pictureUnread:!!r.pictureUnread}),{'Content-Type':'application/json','Cache-Control':'no-store'})
      }catch(e){console.error('match failed',e.message);send(500)}});
    return}
  if(req.method==='POST'&&url==='/make'){
    const ip=who(req),n=(asks.get('m'+ip)||0)+1;asks.set('m'+ip,n);let body='';
    req.on('data',d=>{if(body.length<200)body+=d});
    req.on('end',()=>{const c=recent.get(body);if(!c)return send(404);if(n>3)return send(429);
      const r=maker.begin(c);if(r.error)return send(503);recent.delete(body);send(200,JSON.stringify(r),{'Content-Type':'application/json'})});
    return}
  if(req.method!=='GET'&&req.method!=='HEAD')return send(405);
  const g=url.match(/^\/(make|g)\/([a-f0-9]{18})$/);
  if(g&&g[1]==='make')return send(200,JSON.stringify({state:maker.status(g[2])}),{'Content-Type':'application/json','Cache-Control':'no-store'});
  if(g)return fs.readFile(maker.file(g[2]),(e,d)=>e?send(404):send(200,d,maker.HEADERS));
  // the cannon game is now /p/shooter (its maps are the cannon ads); its old address still opens it
  if(url==='/p/cannon'){const q=req.url.split('?')[1];return send(302,'',{Location:'/p/shooter?m=cannon'+(q?'&'+q:'')})}
  const p=url.match(/^\/p\/([a-z]+)$/)?.[1];if(p&&Object.hasOwn(pages,p))return game((/[?&]feed=1(&|$)/.test(req.url)?feeds:pages)[p]);
  // pictures, films and models of the games: site/assets/<game>/<file>, made by the scripts in tools/art
  const art=url.match(/^\/assets\/([a-z]+\/[\w.-]+\.(webp|png|jpg|mp4|bin|json))$/);
  if(art)return file(path.join(__dirname,'site/assets',art[1]),{'Content-Type':{mp4:'video/mp4',bin:'application/octet-stream',json:'application/json',jpg:'image/jpeg'}[art[2]]||'image/'+art[2],'Cache-Control':req.url.includes('?v=')?'max-age=31536000, immutable':'no-cache'});
  if(url==='/health')return send(200,'ok');
  // the ads themselves: other people's work, so they live outside the repository (data/ads/feed, made by tools/art/feed/ads.sh). The home page is told which there are
  const ad=url.match(/^\/ads\/([a-z]+\.(mp4|jpg))$/);if(ad)return file(path.join(DIR,'ads/feed',ad[1]),{'Content-Type':ad[2]==='mp4'?'video/mp4':'image/jpeg','Cache-Control':'public, max-age=86400'});
  // a player's record in one game (/r/<id>/<slot>) or their collection (/r/<id>), as a link for a friend. ?l= is the sender's language: only the preview in the chat is in it, the page speaks the friend's
  const sh=url.match(/^\/r\/([a-f0-9]{16})(?:\/([a-z]+))?$/),c=sh&&ranks.card(sh[1]);if(sh&&!c)return send(302,'',{Location:'/','Cache-Control':'no-store'});
  if(url==='/'||c){let have=[];try{have=fs.readdirSync(path.join(DIR,'ads/feed')).filter(f=>/^[a-z]+\.mp4$/.test(f)).map(f=>f.slice(0,-4))}catch{}
    let out=page.toString().replace('[]/*films*/',()=>JSON.stringify(have));
    if(c){const v=sh[2]&&Object.hasOwn(c.got,sh[2])?sh[2]:'',g=c.got[v],l=new URLSearchParams(req.url.split('?')[1]).get('l'),W=Object.hasOwn(words,l)?words[l]:words.en,say=(k,o={})=>(W[k]??words.en[k]).replace(/\{(\w+)\}/g,(_,n)=>o[n]??''),all=Object.keys(levels),full=all.filter(x=>c.got[x]?.l>=levels[x][0]).length,safe=s=>s.replace(/[&<>"]/g,x=>'&#'+x.charCodeAt(0)+';');
      const d=Math.round((g?.t||0)*10),time=Math.floor(d/600)+':'+((d%600)/10).toFixed(1).padStart(4,'0'),T={title:v?say('shT',{name:c.n})+' · '+say(v+'Name')+' '+time:say('shB',{name:c.n})+' · '+full+'/'+all.length,description:v?say('place',{n:g.at,m:g.of})+' · '+say('shQ'):say('shQ2'),url:'https://adslop.minglelabs.app'+url,...(v?{image:'https://adslop.minglelabs.app/assets/feed/share_'+v+'.jpg?v=1'}:{})};
      for(const k in T)out=out.replace(new RegExp('(property="og:'+k+'" content=")[^"]*'),(_,a)=>a+safe(T[k]));
      out=out.replace('null/*shared*/',()=>JSON.stringify({...c,v}).replace(/</g,'\\u003c'))}
    return send(200,out,{...html,'Cache-Control':c?'no-store':'no-cache',...(c?{'X-Robots-Tag':'noindex'}:{})})}
  if(url==='/stats'){
    if(!allowed(req))return send(401,'비밀번호가 필요합니다.',{'Content-Type':'text/plain; charset=utf-8','WWW-Authenticate':'Basic realm="stats"'});
    const read=f=>{try{return fs.readFileSync(f,'utf8').split('\n').filter(Boolean)}catch(e){if(e.code==='ENOENT')return[];throw e}};
    try{return send(200,statsPage(summarize(read(LOG)),read(ASKS).slice(-100).reverse().map(x=>JSON.parse(x)),ranks.all()),{...html,'Cache-Control':'no-store'})}catch(e){console.error('stats failed',e.message);return send(500)}}
  send(404)});
server.listen(process.env.PORT||4173,()=>console.log('listening',server.address().port));
process.on('SIGTERM',()=>{ranks.flush();server.close(()=>process.exit(0))});
