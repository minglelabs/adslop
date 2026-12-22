// writes the stones and the board of a fresh first level, so that the pictures start exactly where the game does:  node tools/art/king/stones.mjs out.json [page.html]
import fs from 'node:fs';import vm from 'node:vm';
const h=fs.readFileSync(process.argv[3]||new URL('../../../site/king.html',import.meta.url),'utf8'),js=h.match(/<script id="logic">([\s\S]*?)<\/script>/)[1];
const c=vm.createContext({console,Math,performance:{now:()=>0}});vm.runInContext(js+';this.out=(()=>{const g=new Board(0),S=g.stones,o=[];for(let i=0;i<S.n;i++)o.push([+S.x[i].toFixed(2),+S.y[i].toFixed(2),+S.r[i].toFixed(2),S.id[i]]);const w=way(g.s);return{stones:o,tiles:Array.from(g.tiles),s:g.s,wall:g.wall,way:{x:w.x,y:w.y,tx:w.tx,ty:w.ty,l:w.l,r:w.r}}})()',c);
fs.writeFileSync(process.argv[2],JSON.stringify(c.out));console.log(c.out.stones.length,c.out.wall,c.out.s);
