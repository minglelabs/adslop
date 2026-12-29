// Films the real service frame by frame: a headless Chrome whose clock only moves when it is told to, so that a slow picture is never a dropped frame.
//   const p=await open({w,h,dpr,url,seed}); await p.hold(); await p.skip(seconds); await p.film(folder,seconds,each); await p.close()
import{spawn}from'node:child_process';import fs from'node:fs';import os from'node:os';import path from'node:path';
export const SITE=process.env.SITE||'http://localhost:4173',CHROME=process.env.CHROME||'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',FPS=30;
export const sleep=ms=>new Promise(r=>setTimeout(r,ms));

// runs at the very top of every page and frame, before frame.js
const CLOCK=seed=>{try{window.parent.document}catch{return}   // the empty sandboxed frame of the home page
 const W=window,own=n=>W[n].bind(W),raf=own('requestAnimationFrame'),set=own('setTimeout'),D=Date.now(),real=performance.now.bind(performance),M=HTMLMediaElement.prototype,play=M.play,pause=M.pause;
 let s=seed;Math.random=()=>{s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 let T=0,id=0,held=false;const frames=new Map,timers=new Map,anims=new Map,run=f=>{try{typeof f==='function'?f():W.eval(f)}catch(e){console.error(e)}};
 performance.now=()=>T;Date.now=()=>D+T;W.requestAnimationFrame=f=>{frames.set(++id,f);return id};W.cancelAnimationFrame=i=>frames.delete(i);
 const add=(f,ms,a,every)=>{timers.set(++id,{at:T+Math.max(every?4:0,+ms||0),f:()=>typeof f==='function'?f(...a):W.eval(f),every:every&&Math.max(4,+ms||0)});return id};
 W.setTimeout=(f,ms,...a)=>add(f,ms,a);W.setInterval=(f,ms,...a)=>add(f,ms,a,true);W.clearTimeout=W.clearInterval=i=>timers.delete(i);
 M.play=function(){if(!held)return play.call(this);this.__on=true;return Promise.resolve()};M.pause=function(){this.__on=false;return pause.call(this)};
 const kids=()=>[...document.querySelectorAll('iframe')].map(f=>{try{return f.contentWindow.__clk}catch{}}).filter(Boolean);
 const me=W.__clk={
  tick(t){T=t;for(let n=0;n<200;n++){let q=null;for(const[i,x]of timers)if(x.at<=T&&(!q||x.at<q[1].at))q=[i,x];if(!q)break;const[i,x]=q;if(x.every)x.at+=x.every;else timers.delete(i);run(x.f)}
   const fs=[...frames];for(const[i,f]of fs){if(!frames.has(i))continue;frames.delete(i);run(()=>f(T))}for(const k of kids())k.tick(t)},
  hold(){held=true;for(const m of document.querySelectorAll('video'))if(!m.paused){pause.call(m);m.__on=true}for(const k of kids())k.hold()},
  isHeld:()=>held,
  async media(dt){const w=[];for(const m of document.querySelectorAll('video'))if(m.__on&&m.readyState>1&&m.duration){let t=m.currentTime+dt;if(t>=m.duration-.02){if(m.loop)t=0;else{m.__on=false;t=m.duration-.02;set(()=>m.dispatchEvent(new Event('ended')))}}w.push(new Promise(r=>{const d=()=>{m.removeEventListener('seeked',d);r()};m.addEventListener('seeked',d);set(d,2500);m.currentTime=t}))}
   for(const a of document.getAnimations()){if(!anims.has(a)){a.pause();anims.set(a,a.currentTime||0)}else{const t=anims.get(a)+dt*1000,e=a.effect?.getComputedTiming().endTime??1e9;anims.set(a,t);if(t>=e)a.finish();else a.currentTime=t}}
   await Promise.all([...w,...kids().map(k=>k.media(dt))])},
  real:()=>new Promise(r=>raf(()=>raf(r)))};
 // until it is held, time goes by as usual
 if(W.parent===W){let last=real();const go=()=>{if(held)return;const n=real();me.tick(T+Math.min(60,n-last));last=n;set(go,8)};go()}else{T=W.parent.__clk?.now?.()||0}
 me.now=()=>T;
 // a frame that comes after the clock was stopped
 if(W.parent!==W&&W.parent.__clk?.isHeld())held=true};

export async function open({w,h,dpr=1,url,seed=1,patch,film=95}){
 const dir=fs.mkdtempSync(path.join(os.tmpdir(),'promo-')),p=spawn(CHROME,['--headless=new','--remote-debugging-port=0','--user-data-dir='+dir,'--no-first-run','--no-default-browser-check','--hide-scrollbars','--mute-audio','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required','--disable-background-timer-throttling','--force-color-profile=srgb','about:blank'],{stdio:'ignore'}),f=path.join(dir,'DevToolsActivePort');
 for(let i=0;i<450&&!fs.existsSync(f);i++)await sleep(100);await sleep(100);
 const port=fs.readFileSync(f,'utf8').split('\n')[0],tab=await(await fetch(`http://127.0.0.1:${port}/json/new?about:blank`,{method:'PUT'})).json(),ws=new WebSocket(tab.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
 let id=0;const wait=new Map(),cmd=(method,params={})=>new Promise((y,n)=>{wait.set(++id,[y,n]);ws.send(JSON.stringify({id,method,params}))});
 ws.onmessage=async m=>{const d=JSON.parse(m.data),q=wait.get(d.id);if(q){wait.delete(d.id);d.error?q[1](Error(d.error.message)):q[0](d.result);return}
  if(d.method==='Runtime.exceptionThrown')console.log('page:',d.params.exceptionDetails.exception?.description?.slice(0,300));
  if(d.method==='Runtime.consoleAPICalled'&&d.params.type==='error')console.log('page error:',d.params.args.map(a=>a.description||a.value).join(' ').slice(0,300));
  if(d.method==='Fetch.requestPaused'){const r=d.params.requestId,b=await cmd('Fetch.getResponseBody',{requestId:r});let t=b.base64Encoded?Buffer.from(b.body,'base64').toString():b.body;t=patch(t);
   cmd('Fetch.fulfillRequest',{requestId:r,responseCode:200,responseHeaders:[{name:'content-type',value:'text/html; charset=utf-8'}],body:Buffer.from(t).toString('base64')})}};
 await cmd('Page.enable');await cmd('Page.setBypassCSP',{enabled:true});await cmd('Runtime.enable');await cmd('Emulation.setDeviceMetricsOverride',{width:w,height:h,deviceScaleFactor:dpr,mobile:true});await cmd('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
 await cmd('Page.addScriptToEvaluateOnNewDocument',{source:`(${CLOCK})(${seed})`});if(patch)await cmd('Fetch.enable',{patterns:[{urlPattern:'*/?*',resourceType:'Document',requestStage:'Response'}]});
 const js=async e=>{const r=await cmd('Runtime.evaluate',{expression:e,awaitPromise:true,returnByValue:true,userGesture:true});if(r.exceptionDetails)throw Error((r.exceptionDetails.exception?.description||r.exceptionDetails.text)+'\n'+e.slice(0,200));return r.result.value};
 await cmd('Page.navigate',{url:/^\w+:/.test(url)?url:SITE+url});await sleep(400);
 const me={cmd,js,T:0,
  until:async(e,ms=20000)=>{for(const t=Date.now();Date.now()-t<ms;await sleep(60))try{if(await js(e))return true}catch{}throw Error('never: '+e)},
  // from here on nothing moves by itself
  hold:async()=>{await js('__clk.hold()');me.T=await js('__clk.now()')},
  step:async(dt=1/FPS)=>{me.T+=dt*1000;await js(`(async()=>{await __clk.media(${dt});__clk.tick(${me.T})})()`)},
  skip:async(s,dt=1/FPS)=>{for(let i=0,n=Math.round(s/dt);i<n;i+=30)await js(`(async()=>{for(let k=0;k<${Math.min(30,n-i)};k++){await __clk.media(${dt});__clk.tick(${me.T}+${dt*1000}*(k+1))}})()`),me.T+=dt*1000*Math.min(30,n-i)},
  shot:async file=>{await js('__clk.real()');const r=await cmd('Page.captureScreenshot',{format:'jpeg',quality:film});fs.writeFileSync(file,Buffer.from(r.data,'base64'))},
  // films so many seconds; each(i,t) may act before a frame; speed 2 = twice as fast
  n:0,film:async(dir,s,each,speed=1)=>{fs.mkdirSync(dir,{recursive:true});for(let i=0;i<Math.round(s*FPS);i++){await each?.(i,i/FPS);await me.step(speed/FPS);await me.shot(path.join(dir,String(me.n++).padStart(4,'0')+'.jpg'))}},
  close:async()=>{ws.close();p.kill();await sleep(500);fs.rmSync(dir,{recursive:true,force:true})}};
 return me}
