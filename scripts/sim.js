// headless check of game logic: node sim.js
const s=require('fs').readFileSync('site/index.html','utf8').match(/<script>([\s\S]*)<\/script>/)[1].split('/* ---------- Shell')[0];
new Function(s+`
const step=(g,t)=>{for(let i=0;i<t*60;i++)g.update(1/60)};
const pin=(l,order)=>{const g=new Pin(l);step(g,1);for(const i of order){if(g.state==='play')g.pins[i].out=.01;step(g,3)}return g.state+' gold='+g.got+' '+(g.msg||'')};
for(const[l,o]of[[0,[]],[0,[0]],[0,[1,0]],[1,[]],[1,[1,0,2]],[1,[0]],[1,[2,1,0]],[2,[]],[2,[2,0,1]],[2,[0]],[2,[1,2,0]]])console.log('pin',l,JSON.stringify(o),pin(l,o));
const tower=(l,order)=>{const g=new Tower(l);for(const v of order){const f=g.t[g.i].findIndex(x=>x.v===v);g.down(250,g.floorY(f)-40);if(!g.job)return'NOJOB '+v;step(g,1.5)}return g.state+' '+g.n};
console.log('tower',tower(0,[3,7,12,20,40]),tower(1,[8,15,'×2',50,45,160]),tower(1,[8,'×2',15,50,45,160]),tower(2,[11,20,30,'×2',140,200,'×3',1400]),tower(2,[11,20,30,'×2',140,'×3',200,1400]));
for(const mode of['best','random','worst'])for(const l of[0,3]){let w=0;for(let i=0;i<300;i++){const g=new Run(l);for(let k=0;k<3600&&g.state==='play';k++){const r=g.rows.find(r=>r.pair&&!r.done);if(r){if(r.c==null){const v=r.pair.map(([o,v])=>OP[o](g.n,v)),b=v[0]>v[1]?0:1;r.c=mode==='best'?b:mode==='worst'?1-b:+(Math.random()<.5)}g.tx=r.c?.55:-.55}g.update(1/60)}w+=g.state==='win'}console.log('run lvl',l,mode,w+'/300')}
`)();
