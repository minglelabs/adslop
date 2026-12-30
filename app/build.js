// Puts the whole site into app/www so the phone app needs no server: node app/build.js [--ads]
// --ads also packs the ad films from data/ads/feed. Without it every slot shows our own game playing by itself, as the site does where a film is missing.
const fs=require('node:fs'),path=require('node:path');
const R=path.join(__dirname,'..'),S=path.join(R,'site'),W=path.join(__dirname,'www'),ads=process.argv.includes('--ads');
fs.rmSync(W,{recursive:true,force:true});for(const d of['p','feed','ads'])fs.mkdirSync(path.join(W,d),{recursive:true});
const read=f=>fs.readFileSync(path.join(S,f),'utf8'),frame=read('frame.js'),again=read('again.js'),top=(p,js)=>p.replace('<head>',()=>`<head><script>${js}</script>`);
// three.js travels in the app when it is there (app/vendor, not downloaded by this script); otherwise the pages fetch it from the CDN as the site does
const T=path.join(__dirname,'vendor/three.min.js'),CDN=/https:\/\/cdnjs\.cloudflare\.com\/ajax\/libs\/three\.js\/r128\/three\.min\.js/g,three=fs.existsSync(T);
if(three)fs.copyFileSync(T,path.join(W,'three.min.js'));
const local=h=>three?h.replace(CDN,'/three.min.js').replace(/(<script[^>]*src="\/three\.min\.js"[^>]*?) integrity="[^"]*"/g,'$1'):h;
// the two things the site asks its server for: usage events (dropped, the app has no server) and which game fits an ad (the keyword search of match.js, run on the phone)
const m=fs.readFileSync(path.join(R,'match.js'),'utf8'),cut=(a,b)=>{const i=m.indexOf(a),j=m.indexOf(b,i);if(i<0||j<0)throw new Error('match.js changed: '+a);return m.slice(i,j)};
fs.writeFileSync(path.join(W,'match.js'),`(()=>{const process={env:{}},require=()=>({}),module={};${cut('const MODEL=','module.exports')}
const real=window.fetch.bind(window),json=(o,s=200)=>Promise.resolve(new Response(JSON.stringify(o),{status:s,headers:{'Content-Type':'application/json'}}));
window.fetch=async(u,o)=>{if(u==='/e')return new Response(null,{status:204});
 if(u==='/match'){const a=JSON.parse(o.body),text=String(a.text||''),url=findLink(text),r=place({game:byKeyword(text.replace(url||'','')),same:true,summary:''});return json({id:'',game:r.game,mode:r.mode,same:r.same,canMake:false,via:'keyword',summary:'',linkSeen:url?false:null,pictureUnread:(a.images||[]).length>0})}
 if(String(u).startsWith('/make'))return json({},503);return real(u,o)}})()`);
const films=ads?fs.readdirSync(path.join(R,'data/ads/feed')).filter(f=>/^[a-z]+\.(mp4|jpg)$/.test(f)):[];
for(const f of films)fs.copyFileSync(path.join(R,'data/ads/feed',f),path.join(W,'ads',f));
fs.writeFileSync(path.join(W,'index.html'),local(top(read('index.html'),again).replace('[]/*films*/',()=>JSON.stringify(films.filter(f=>f.endsWith('.mp4')).map(f=>f.slice(0,-4)))).replace('<head>','<head><script src="/match.js"></script>')));
const games=fs.readdirSync(S).filter(f=>f.endsWith('.html')&&f!=='index.html');
for(const f of games){const p=read(f);fs.writeFileSync(path.join(W,'p',f),local(top(p,frame+'\n'+again)));fs.writeFileSync(path.join(W,'feed',f),local(top(p,frame)))}
fs.cpSync(path.join(S,'assets'),path.join(W,'assets'),{recursive:true});
const size=d=>fs.readdirSync(d,{withFileTypes:true}).reduce((s,e)=>s+(e.isDirectory()?size(path.join(d,e.name)):fs.statSync(path.join(d,e.name)).size),0);
console.log(`${games.length} game pages, ${films.length} ad files, three.js ${three?'inside':'FROM THE CDN (put it in app/vendor)'}, ${(size(W)/1e6).toFixed(0)} MB`);
