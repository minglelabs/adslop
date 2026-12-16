// Serves the game and stores anonymous usage events. No dependencies.
const http=require('node:http'),fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto');
const DIR=process.env.DATA_DIR||path.join(__dirname,'data'),LOG=path.join(DIR,'events.jsonl'),KEY=process.env.STATS_KEY||'';
const MAX_LOG=100*1024*1024,NAMES=new Set(['visit','start','win','lose','screenshot','link','unsupported']),GAMES=new Set(['pin','run','tower']);
fs.mkdirSync(DIR,{recursive:true});
const page=fs.readFileSync(path.join(__dirname,'site/index.html'));
let hits=new Map();setInterval(()=>hits=new Map(),60000).unref();

function parse(body){
  let e;try{e=JSON.parse(body)}catch{return null}
  if(!e||!NAMES.has(e.n)||typeof e.v!=='string'||!/^[a-z0-9-]{8,40}$/.test(e.v))return null;
  const r={t:Date.now(),n:e.n,v:e.v};
  if(GAMES.has(e.k))r.k=e.k;
  if(Number.isInteger(e.l)&&e.l>=0&&e.l<1000)r.l=e.l;
  if(typeof e.r==='string'&&/^[\w.-]{1,60}$/.test(e.r))r.r=e.r;
  return r}

function summarize(lines){
  const V=new Map(),games={pin:{start:0,win:0,lose:0},run:{start:0,win:0,lose:0},tower:{start:0,win:0,lose:0}};
  for(const s of lines){let e;try{e=JSON.parse(s)}catch{continue}
    const v=V.get(e.v)||{starts:0,attach:false,ref:'direct',t:e.t};V.set(e.v,v);
    if(e.n==='visit'&&e.r&&v.ref==='direct')v.ref=e.r;
    if(e.n==='start')v.starts++;
    if(e.n==='screenshot'||e.n==='link')v.attach=true;
    if(e.k&&games[e.k]&&e.n in games[e.k])games[e.k][e.n]++}
  const group=f=>{const o={};for(const v of V.values()){const k=f(v),g=o[k]||=({visitors:0,started:0,two:0,attach:0});g.visitors++;g.started+=v.starts>0;g.two+=v.starts>1;g.attach+=v.attach}return o};
  return{all:group(()=>'all').all||{visitors:0,started:0,two:0,attach:0},refs:group(v=>v.ref),days:group(v=>new Date(v.t+9*36e5).toISOString().slice(0,10)),games}}

function statsPage(s){
  const pct=(a,b)=>b?Math.round(a/b*100)+'%':'-',esc=x=>String(x).replace(/[&<>"]/g,c=>`&#${c.charCodeAt(0)};`);
  const rows=o=>Object.entries(o).sort((a,b)=>b[1].visitors-a[1].visitors).map(([k,g])=>`<tr><th>${esc(k)}<td>${g.visitors}<td>${pct(g.started,g.visitors)}<td>${pct(g.two,g.visitors)}<td>${pct(g.attach,g.visitors)}`).join('');
  const head='<tr><th><th>방문자<th>시작<th>두 판 이상<th>첨부';
  const goal=(name,a,target)=>`<tr><th>${name}<td>${a} / ${s.all.visitors}명<td>${pct(a,s.all.visitors)}<td>${target}%<td>${s.all.visitors<100?'표본 부족':a/s.all.visitors*100>=target?'달성':'미달'}`;
  return`<!DOCTYPE html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>AdSlop 통계</title>
<style>body{font:16px/1.5 system-ui,sans-serif;max-width:680px;margin:0 auto;padding:20px 16px;color:#13232f;background:#f4f8fa}h1{font-size:26px;margin:0}h2{font-size:18px;margin:28px 0 8px}div{overflow-x:auto}table{border-collapse:collapse;width:100%;background:#fff;font-variant-numeric:tabular-nums}td,th{padding:9px 10px;border-bottom:1px solid #dce6ec;text-align:right;white-space:nowrap}th:first-child{text-align:left}</style>
<h1>방문자 ${s.all.visitors}명</h1><p>판단에는 100명 이상이 필요합니다. 방문자는 브라우저 기준입니다.</p>
<h2>검증 기준</h2><div><table><tr><th><th>인원<th>비율<th>목표<th>결과${goal('게임 시작',s.all.started,50)}${goal('두 판 이상 시작',s.all.two,30)}${goal('스크린샷·링크 첨부',s.all.attach,10)}</table></div>
<h2>유입 경로별</h2><div><table>${head}${rows(s.refs)}</table></div>
<h2>첫 방문일별 (한국 시간)</h2><div><table>${head}${rows(s.days)}</table></div>
<h2>게임별</h2><div><table><tr><th><th>시작<th>승리<th>패배${Object.entries(s.games).map(([k,g])=>`<tr><th>${({pin:'핀 뽑기',run:'숫자 문 달리기',tower:'숫자 탑 오르기'})[k]}<td>${g.start}<td>${g.win}<td>${g.lose}`).join('')}</table></div></html>`}

function allowed(req){
  if(!KEY)return false;
  const given=Buffer.from((req.headers.authorization||'').replace(/^Basic /,''),'base64').toString().replace(/^[^:]*:/,''),h=x=>crypto.createHash('sha256').update(x).digest();
  return crypto.timingSafeEqual(h(given),h(KEY))}

const server=http.createServer((req,res)=>{
  const url=req.url.split('?')[0],send=(c,b='',h={})=>{res.writeHead(c,{'X-Content-Type-Options':'nosniff',...h});res.end(req.method==='HEAD'?undefined:b)},html={'Content-Type':'text/html; charset=utf-8'};
  if(req.method==='POST'&&url==='/e'){
    const ip=req.headers['x-real-ip']||req.socket.remoteAddress,n=(hits.get(ip)||0)+1;hits.set(ip,n);
    if(n>240){req.resume();return send(429)}
    let body='',big=false;
    req.on('data',d=>{if(body.length+d.length>500)big=true;else body+=d});
    req.on('end',()=>{const e=big?null:parse(body);if(!e)return send(400);
      fs.stat(LOG,(_,st)=>{if(st&&st.size>MAX_LOG)return send(507);fs.appendFile(LOG,JSON.stringify(e)+'\n',err=>{if(err)console.error('event write failed',err.code);send(err?500:204)})})});
    return}
  if(req.method!=='GET'&&req.method!=='HEAD')return send(405);
  if(url==='/health')return send(200,'ok');
  if(url==='/')return send(200,page,{...html,'Cache-Control':'no-cache'});
  if(url==='/stats'){
    if(!allowed(req))return send(401,'비밀번호가 필요합니다.',{'Content-Type':'text/plain; charset=utf-8','WWW-Authenticate':'Basic realm="stats"'});
    return fs.readFile(LOG,'utf8',(err,d)=>err&&err.code!=='ENOENT'?send(500):send(200,statsPage(summarize((d||'').split('\n').filter(Boolean))),{...html,'Cache-Control':'no-store'}))}
  send(404)});
server.listen(process.env.PORT||4173,()=>console.log('listening',server.address().port));
process.on('SIGTERM',()=>server.close(()=>process.exit(0)));
