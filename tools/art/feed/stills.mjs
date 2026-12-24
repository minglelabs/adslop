// the still of every game for the cards of the home feed: its first moment while it plays by itself, in three shapes, without words
//   node tools/art/feed/stills.mjs [castle,ice,... | all] [ms into the game]      (the server must be running; SITE and CHROME change where it looks)
import{spawn}from'node:child_process';import fs from'node:fs';import os from'node:os';import path from'node:path';
const SITE=process.env.SITE||'http://localhost:4173',CHROME=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const ROOT=new URL('../../../',import.meta.url),OUT=new URL('site/assets/feed/',ROOT),sleep=ms=>new Promise(r=>setTimeout(r,ms));fs.mkdirSync(OUT,{recursive:true});
const all=fs.readFileSync(new URL('site/index.html',ROOT),'utf8').match(/const slots='([a-z ]+)'/)[1].split(' '),pick=process.argv[2]&&process.argv[2]!=='all'?process.argv[2].split(','):all,MS=+(process.argv[3]||350);
const STRIP=56,SHAPES={tall:[390,836,1.2,76],mid:[390,666,1.2,76],wide:[1400,800,.78,74]};   // window, pixels per point, quality; the strip under the game is cut off

// a Chrome of its own with an empty profile, one per shape: only the tab in front draws
async function open(w,h,dpr,touch){const dir=fs.mkdtempSync(path.join(os.tmpdir(),'stills-')),p=spawn(CHROME,['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'--no-first-run','--no-default-browser-check','--hide-scrollbars','--mute-audio','--ignore-gpu-blocklist','about:blank'],{stdio:'ignore'}),f=path.join(dir,'DevToolsActivePort');
 for(let i=0;i<100&&!fs.existsSync(f);i++)await sleep(100);
 const port=fs.readFileSync(f,'utf8').split('\n')[0],tab=await(await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(),ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
 let id=0;const wait=new Map();ws.onmessage=m=>{const d=JSON.parse(m.data),q=wait.get(d.id);if(q){wait.delete(d.id);d.error?q[1](Error(d.error.message)):q[0](d.result)}};
 const cmd=(method,params={})=>new Promise((y,n)=>{wait.set(++id,[y,n]);ws.send(JSON.stringify({id,method,params}))});
 await cmd('Page.enable');await cmd('Runtime.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:dpr,mobile:touch});if(touch)await cmd('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
 const js=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value};
 return{cmd,js,until:async(e,ms)=>{for(const t=Date.now();Date.now()-t<ms;await sleep(100))try{if(await js(e))return true}catch{}return false},close:async()=>{ws.close();p.kill();await sleep(600);fs.rmSync(dir,{recursive:true,force:true})}}}

for(const[shape,[w,h,dpr,q]]of Object.entries(SHAPES)){const p=await open(w,h,dpr,shape!=='wide');
 for(const v of pick){await p.cmd('Page.navigate',{url:`${SITE}/?lang=en&me=1&g=${v}`});await sleep(500);
  if(!await p.until("slots[0].ready&&slots[0].el.classList.contains('live')",25000)){console.log(v,shape,'did not open');continue}
  // the game alone on the screen as if it were being played, started over by itself, stopped after MS, its words hidden
  await p.js(`(async()=>{const st=document.createElement('style');st.textContent='#top,#steps,.hit{display:none!important}.slot:not(.at){visibility:hidden}#home *{transition:none!important}.at .stage{transform:translateY(var(--up))!important;border-radius:0!important}';document.head.append(st);
   const w=slots[0].frame.contentWindow,g=w.adslop;g.demo();await new Promise(r=>setTimeout(r,${MS}));g.pause();
   for(const e of w.document.body.querySelectorAll('*'))if(!e.children.length&&!/SCRIPT|STYLE/.test(e.tagName)&&/\\p{L}/u.test(e.textContent))e.style.visibility='hidden';
   await new Promise(r=>setTimeout(r,120))})()`);
  const r=await p.cmd('Page.captureScreenshot',{format:'webp',quality:q,clip:{x:0,y:0,width:w,height:h-STRIP,scale:1}});fs.writeFileSync(new URL(`${v}_${shape}.webp`,OUT),Buffer.from(r.data,'base64'));console.log(v,shape)}
 await p.close()}
process.exit();
