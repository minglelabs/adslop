// Photographs the edit frame by frame:  node tools/promo/cut.mjs <folder> 0/4        one of four equal parts, all of them side by side
//                                       node tools/promo/cut.mjs <folder> at 0 45 90  single frames into <folder>/look
import{open,sleep}from'./service.mjs';import fs from'node:fs';import path from'node:path';
const[D,a,...at]=process.argv.slice(2);fs.copyFileSync(new URL('cut.html',import.meta.url),path.join(D,'cut.html'));
const M=fs.readFileSync(new URL('times.json',import.meta.url),'utf8'),LEN=Math.round(JSON.parse(M).len*30);fs.writeFileSync(path.join(D,'times.js'),'window.TIMES='+M);
let list,out;if(a==='at'){list=at.map(Number);out='look'}else{const[i,n]=a.split('/').map(Number),k=Math.ceil(LEN/n);list=[...Array(LEN).keys()].slice(i*k,(i+1)*k);out='out'}
fs.mkdirSync(path.join(D,out),{recursive:true});const p=await open({w:1080,h:1920,dpr:1,url:'file://'+path.join(D,'cut.html'),film:97});await p.until("document.readyState==='complete'");await p.js('document.fonts.ready.then(()=>1)');
for(const f of list){await p.js(`at(${f})`);await p.shot(path.join(D,out,String(f).padStart(4,'0')+'.jpg'))}
await p.close();process.exit()
