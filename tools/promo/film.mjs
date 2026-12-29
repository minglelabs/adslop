// The pictures of the service for the promo:  node tools/promo/film.mjs <out folder> [feed | clips a,b | wall 0/4]
//   feed   the home page on a phone: three swipes, a tap on the king's ad, the game, the win (one take, frames numbered from the second the phone comes in; all seconds are in times.json)
//   clips  the best moments of the games, the screen filled (9:16)
//   wall   every game for two seconds, small, for the wall of 28 screens. 0/4 = the first of four equal parts
import{open,sleep,FPS}from'./service.mjs';import path from'node:path';import fs from'node:fs';
const[OUT,what,arg]=process.argv.slice(2),M=JSON.parse(fs.readFileSync(new URL('times.json',import.meta.url)));
// the hint about dragging goes away with the first touch; here nobody touches
const quiet=p=>p.js("(()=>{const d=slots[at].frame.contentDocument,s=d.createElement('style');s.textContent='#tip{display:none!important}';d.head.append(s)})()");
const bot=p=>p.js("slots[at].frame.contentWindow.eval('DEMO=true')");
const start=async(p)=>{await p.until('slots[at].ready',40000);await p.hold();await p.skip(.3);await p.js('slots[at].hit.click()');await bot(p);await quiet(p)};
const smooth=x=>x<0?0:x>1?1:x*x*(3-2*x),out=x=>1-Math.pow(1-Math.min(1,Math.max(0,x)),3);

if(what==='feed'){const T0=M.phone,SW=M.swipes,TAP=M.tap,L=.42,dir=path.join(OUT,'feed');
 const p=await open({w:390,h:800,dpr:1080/390,url:'/?lang=en&me=1',seed:4,patch:t=>t.replace("const slots='castle ice","const slots='castle skull hill king ice").replace(/(const slots='castle skull hill king [^']*?) king /,'$1 ').replace(/(const slots='castle skull hill king [^']*?) hill /,'$1 ').replace(/(const slots='castle skull hill king [^']*?) skull /,'$1 ')});
 await p.until('slots[0].vid.readyState>3');console.log(await p.js("slots.map(s=>s.v).join(' ')"));await p.js("feed.style.scrollSnapType='none';clearTimeout(timer);swiped();localStorage.setItem('adslop-swiped',1)");await p.hold();
 let king=false;
 await p.film(dir,TAP-T0,async i=>{const t=T0+i/FPS;let y=0;SW.forEach((s,k)=>y+=out((t-s)/L));await p.js(`feed.scrollTop=${y}*pitch;__clk.real()`);await p.until('slots[at].vid.readyState>2');
  if(t>SW[2]+L&&!king){king=true;await p.js("clearTimeout(timer);shut(demo);demo=slots[at];open(slots[at])");for(let n=0;n<200&&!await p.js('slots[at].ready');n++){await p.js(`slots[at].frame.contentWindow.__clk?.hold();slots[at].frame.contentWindow.__clk?.tick(${p.T})`);await sleep(60)}console.log('king ready',await p.js('slots[at].ready'))}});
 await p.js('slots[at].hit.click()');await p.until("slots[at].frame.contentDocument.querySelector('video')?.readyState>2||true");await bot(p);await quiet(p);
 // the chase at five times the speed while the camera goes in
 await p.film(dir,M.game-TAP,null,4.7);
 const w=await p.js("slots[at].frame.contentWindow.eval('JSON.stringify({intro,st:game.state})')");console.log('after the chase',w);
 // then the puzzle: the first matches, a jump, the snake falls past the king and the win
 await p.skip(1);await p.film(dir,M.saved-M.game,null,1.7);
 for(let n=0;n<600&&!await p.js("slots[at].frame.contentWindow.eval('game.state')==='win'");n++)await p.skip(.1);
 await p.film(dir,M.games-M.saved,null,1);await p.close()}

// slot, seconds into the game, seconds of film, speed
const CLIPS={sand:[3.4,1.6,1.8],burg:[8.4,1.5,2.4],pour:[9.5,1.6,1.4],gorge:[18.3,1.6,1.4],horde:[30,.8,1.8],army99:[40.1,1.6,1.4,'skull'],bones:[47.6,.8,2,'skull'],hill:[49.8,1.3,1.2],snow:[84.4,2,1.8],castle:[82.6,.8,1.6],net:[14,.8,2.2],ice:[8,.8,2.2]};
if(what==='clips')for(const c of arg.split(',')){const[at,s,speed,v=c]=CLIPS[c];const p=await open({w:396,h:704,dpr:1080/396,url:'/?lang=en&me=1&g='+v,seed:1});await start(p);await p.skip(at);await p.film(path.join(OUT,c),s,null,speed);await p.close();console.log(c)}

const WALL={castle:20,ice:6,gorge:16,king:14,gear:40,gold:20,pour:12,hedge:20,hill:12,rift:4,carjam:12,burg:30,cart:12,pier:12,sea:12,watch:20,net:18,skull:36,army:20,keg:14,wool:16,cliff:14,bridge:14,fork:14,horde:24,sand:6,pumpkin:16,snow:20};
if(what==='wall'){const[a,b]=arg.split('/').map(Number);for(const[v,at]of Object.entries(WALL).filter((_,i)=>i%b===a)){const p=await open({w:390,h:800,dpr:.72,url:'/?lang=en&me=1&g='+v,seed:2});await start(p);await p.skip(at);await p.film(path.join(OUT,'wall',v),M.end-M.wall+.1,null,1.2);await p.close();console.log(v)}}
process.exit()
