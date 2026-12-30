/* The button that starts a round over in the middle of a game. It must not go off by accident (the owner's wish): it has to be held for HOLD ms while a ring
   fills up around it; a short tap only says so. server.js puts this file at the top of the home page, which has the button in the strip below the game, and of every
   game page opened on its own, which gets one in the corner. A game page offers one function for it, replay(): the same level or map again, without its opening. */
{
const HOLD=800,SAY={en:'Hold to restart',ko:'꾹 누르면 다시 시작해요',ja:'長押しでやり直し','zh-Hans':'长按重新开始','zh-Hant':'長按重新開始',vi:'Nhấn giữ để chơi lại',th:'กดค้างเพื่อเริ่มใหม่',id:'Tahan untuk mengulang',tl:'Pindutin nang matagal para umulit',ar:'اضغط مطولًا لإعادة اللعب',arz:'دوس مطوّل عشان تعيد'};
const css=document.createElement('style');
css.textContent=`.redo{position:absolute;width:44px;height:44px;padding:0;border:0;border-radius:50%;background:rgba(20,23,32,.62);color:#fff;touch-action:none;user-select:none;-webkit-user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent;cursor:pointer}
.redo svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.redo circle{stroke-dasharray:126;stroke-dashoffset:126}
.redo.on circle{stroke-dashoffset:0;transition:stroke-dashoffset ${HOLD}ms linear!important}
.redo span{position:absolute;inset-inline-end:0;width:max-content;max-width:70vw;padding:8px 13px;border-radius:10px;background:#141720;color:#fff;font:700 15px/1.3 "Pretendard Variable",Pretendard,-apple-system,"Apple SD Gothic Neo",system-ui,sans-serif;opacity:0;visibility:hidden;pointer-events:none;transition:opacity .15s}
.redo.say span{opacity:1;visibility:visible}`;
document.head.append(css);
window.redoButton=(b,run)=>{
 const text=SAY[LANG]||SAY.en;b.type='button';b.classList.add('redo');b.setAttribute('aria-label',text);
 b.innerHTML=`<svg viewBox="0 0 44 44" fill="none" stroke-linecap="round" aria-hidden="true"><path d="M30 17.6A9.2 9.2 0 1 0 31.2 22M30.6 12.4v5.6H25" stroke="currentColor" stroke-width="2.8" stroke-linejoin="round"/><circle cx="22" cy="22" r="20" stroke="#f7cf52" stroke-width="4" transform="rotate(-90 22 22)"/></svg><span>${text}</span>`;
 let t=0,hush=0,at=null;
 const stop=()=>{clearTimeout(t);t=0;at=null;b.classList.remove('on')},say=()=>{b.classList.add('say');clearTimeout(hush);hush=setTimeout(()=>b.classList.remove('say'),1600)};
 const go=()=>{stop();say();t=setTimeout(()=>{stop();b.classList.remove('say');navigator.vibrate?.(25);run()},HOLD);b.classList.add('on')};
 b.addEventListener('pointerdown',e=>{e.stopPropagation();if(e.button)return;go();at=[e.clientX,e.clientY]});
 b.addEventListener('pointermove',e=>{if(at&&Math.hypot(e.clientX-at[0],e.clientY-at[1])>24)stop()});
 for(const n of['pointerup','pointercancel','pointerleave','blur'])b.addEventListener(n,stop);
 b.addEventListener('keydown',e=>{if(e.key!=='Enter'&&e.key!==' ')return;e.preventDefault();e.stopPropagation();if(!e.repeat)go()});b.addEventListener('keyup',stop);
 b.addEventListener('contextmenu',e=>e.preventDefault());b.addEventListener('click',e=>e.stopPropagation())};
// a game page on its own: in the corner, only while a round is being played
addEventListener('DOMContentLoaded',()=>{if(typeof replay!=='function')return;
 const b=document.createElement('button');b.style.cssText='position:fixed;top:70px;right:12px;z-index:3;display:none';document.body.append(b);redoButton(b,()=>replay());b.lastElementChild.style.top='50px';
 const over=['start','end','pick'].map(i=>document.getElementById(i)).filter(e=>e&&!e.closest('#start #pick')),see=()=>{b.style.display=over.some(e=>getComputedStyle(e).display!=='none')?'none':'block'};
 const o=new MutationObserver(see);for(const e of over)o.observe(e,{attributes:true,attributeFilter:['style','class']});see()});
}
