/* The button that starts a round over in the middle of a game. It must not go off by accident (the owner's wish), so a tap on it only holds the game and puts up
   two buttons, as on the screen after a loss: start over, or play on. server.js puts this file at the top of the home page, which has the button in the strip below
   the game, and of every game page opened on its own, which gets one in the corner. A game page offers one function for it, replay(): the same level or map again,
   without its opening; frame.js holds the game and lets it go. */
{
const SAY={en:['Restart','Keep playing'],ko:['다시 하기','계속하기'],ja:['やり直す','続ける'],'zh-Hans':['重新开始','继续'],'zh-Hant':['重新開始','繼續'],vi:['Chơi lại từ đầu','Chơi tiếp'],th:['เริ่มใหม่','เล่นต่อ'],id:['Ulangi','Lanjut main'],tl:['Ulitin','Ituloy'],ar:['إعادة اللعب','متابعة'],arz:['العب من الأول','كمّل']};
const css=document.createElement('style');
css.textContent=`.redo{position:absolute;width:44px;height:44px;padding:0;border:0;border-radius:50%;background:rgba(20,23,32,.62);color:#fff;touch-action:manipulation;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;cursor:pointer}
.redo svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.redoBox{position:fixed;inset:0;z-index:60;display:none;flex-direction:column;align-items:center;justify-content:center;gap:14px;padding:20px;background:rgba(18,20,30,.62);touch-action:none;user-select:none;-webkit-user-select:none}.redoBox.on{display:flex}
.redoBox button{width:min(250px,76vw);min-height:60px;padding:10px 18px;border:0;border-bottom:5px solid #c86a08;border-radius:16px;background:#ff9a1f;color:#fff;font:800 22px/1.25 "Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo",system-ui,sans-serif;cursor:pointer;touch-action:manipulation;-webkit-tap-highlight-color:transparent}
.redoBox button+button{border-color:#b9c0cf;background:#fff;color:#1b2030}.redoBox button:active{transform:translateY(2px)}`;
document.head.append(css);
// b: the button; box: what the two buttons are put into; can(): is there a round to start over; hold(), go(): the game stands still, goes on; run(): over from its start.
// Returns close(): the two buttons away, the game left as it is
window.redoButton=(b,{box,can,hold,go,run})=>{
 const text=SAY[LANG]||SAY.en,D=document.createElement('div'),R=document.createElement('button'),K=document.createElement('button');
 b.type=R.type=K.type='button';b.classList.add('redo');b.setAttribute('aria-label',text[0]);
 b.innerHTML='<svg viewBox="0 0 44 44" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M30 17.6A9.2 9.2 0 1 0 31.2 22M30.6 12.4v5.6H25"/></svg>';
 D.className='redoBox';D.setAttribute('role','dialog');R.textContent=text[0];K.textContent=text[1];D.append(R,K);box.append(D);
 const me={open:false,close(){me.open=false;D.classList.remove('on')}},on=()=>{if(!me.open)return;me.close();go()};
 b.addEventListener('click',e=>{e.stopPropagation();if(me.open)return on();if(!can())return;hold();me.open=true;D.classList.add('on');R.focus({preventScroll:true})});
 R.addEventListener('click',e=>{e.stopPropagation();if(me.open){me.close();run()}});K.addEventListener('click',e=>{e.stopPropagation();on()});
 // nothing of a touch or a key gets through to the game while it is held
 for(const t of[b,D])for(const n of['pointerdown','pointermove','pointerup','touchstart','touchmove','touchend','mousedown','mouseup','wheel'])t.addEventListener(n,e=>e.stopPropagation(),{passive:true});
 D.addEventListener('click',e=>e.stopPropagation());
 addEventListener('keydown',e=>{if(!me.open)return;e.stopImmediatePropagation();if(e.key==='Escape')on()},true);
 return me};
// a game page on its own: in the corner, only while a round is being played
addEventListener('DOMContentLoaded',()=>{if(typeof replay!=='function')return;
 const b=document.createElement('button');b.style.cssText='position:fixed;top:70px;right:12px;z-index:3;display:none';document.body.append(b);
 redoButton(b,{box:document.body,can:()=>true,hold:()=>adslop.pause(),go:()=>adslop.go(),run:()=>{adslop.go();replay()}});
 const over=['start','end','pick'].map(i=>document.getElementById(i)).filter(e=>e&&!e.closest('#start #pick')),see=()=>{b.style.display=over.some(e=>getComputedStyle(e).display!=='none')?'none':'block'};
 const o=new MutationObserver(see);for(const e of over)o.observe(e,{attributes:true,attributeFilter:['style','class']});see()});
}
