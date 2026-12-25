// Writes the cameras, roads and holders of the dragon game's boards to a file for land.py, straight from the rules in site/wool.html:  node tools/art/wool/roads.mjs <out.json>
import {readFileSync,writeFileSync} from 'node:fs';
const s=readFileSync(new URL('../../../site/wool.html',import.meta.url),'utf8').match(/<script id="logic">([\s\S]*?)<\/script>/)[1],M=new Function(s+';return MORE')();
writeFileSync(process.argv[2],JSON.stringify(Object.fromEntries(M.map(L=>[L.key,{cam:[L.CAM,L.CT,L.ST],W:L.W,d:L.d,R:L.R,stop:L.stop*L.d,hide:L.hide&&L.hide*L.d,pads:L.pads.map(([x,y])=>L.ground(x,y,0)),road:L.road.filter((_,i)=>i%2===0).map(p=>p.map(v=>+v.toFixed(2)))}]))));
