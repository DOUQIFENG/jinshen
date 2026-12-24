// 界面：字幕、血条、按键、触屏
const $=q=>document.querySelector(q);
export class UI{
  constructor(){ this.mice(); this.sub=$('#sub'); this.sp=$('#sub .t'); this.who=$('#sub .w'); this.t=0; this.q=[]; this.touch=matchMedia('(pointer:coarse)').matches||'ontouchstart' in window; document.body.classList.toggle('touch',this.touch); this.hpv=100; this.bv=1; }
  // 字幕：who 可空
  say(text,sec=3,who='',big=false){ this.q.length=0; this.show(text,sec,who,big); } add(text,sec=3,who=''){ if(this.t<=0) this.show(text,sec,who); else this.q.push([text,sec,who]); }
  show(text,sec,who='',big=false){ this.who.textContent=who; this.sp.textContent=text; this.sub.classList.toggle('big',big); this.sub.classList.remove('on'); void this.sub.offsetWidth; this.sub.classList.add('on'); this.t=sec; }
  hush(){ this.q.length=0; this.t=0; this.sub.classList.remove('on'); }
  // 连击数：两下起显示，越打越红
  combo(n,lv=0){ const e=this.ce||(this.ce=$('#combo')), b=this.cn||(this.cn=e.firstElementChild); if(n<2){ e.classList.remove('on'); return; } b.textContent=n; e.classList.toggle('hot',n>=8); e.classList.toggle('max',n>=20); e.classList.add('on'); this.again(e,'pop'); }
  again(e,c){ e.classList.remove(c); void e.offsetWidth; e.classList.add(c); }
  bump(){ this.again($('#boss'),'bump'); }
  tip(h){ const e=$('#tip'); if(this.tp===h) return; this.tp=h; e.classList.toggle('on',!!h); if(h) e.innerHTML=h; }
  key(a){ return this.touch?{ atk:'打',grab:'抓',dodge:'闪' }[a]:{ atk:'左键 / J',grab:'右键 / K',dodge:'空格' }[a]; }
  // 过场里鼠标不动就藏起来
  mice(){ let t=0; addEventListener('mousemove',()=>{ const c=document.body.classList; if(!c.contains('cine')) return; c.add('mv'); clearTimeout(t); t=setTimeout(()=>c.remove('mv'),1800); }); }
  hud(v){ document.body.classList.toggle('hud',v); } cine(v){ document.body.classList.toggle('cine',v); }
  update(dt,hp,boss){ if(this.t>0){ this.t-=dt; if(this.t<=0){ const n=this.q.shift(); if(n) this.show(...n); else this.sub.classList.remove('on'); } } const k=Math.max(0,hp); if(k!==this.hpv){ if(k<this.hpv){ const e=$('#hp'); e.classList.remove('hurt'); void e.offsetWidth; e.classList.add('hurt'); } this.hpv=k; $('#hp .cord').style.clipPath=`inset(-6px ${100-k}% -6px -4px)`; $('#hp').classList.toggle('low',k<30); }
    const B=$('#boss'); B.classList.toggle('on',!!boss); if(boss){ if(boss.name!==this.bn){ this.bn=boss.name; B.querySelector('.n').textContent=boss.name; } const f=Math.max(0,Math.min(1,boss.v)); if(Math.abs(f-this.bv)>.002){ this.bv=f; B.querySelector('.f').style.transform=`scaleX(${f})`; B.querySelector('.g').style.transform=`scaleX(${f})`; } B.classList.toggle('open',!!boss.open); } }
}
export class Input{
  constructor(el,ui,cb){ this.k={}; this.x=0; this.y=0; this.m=0; this.ui=ui; this.cb=cb; this.j=null; const K={ KeyJ:'atk',KeyK:'grab',Space:'dodge',KeyL:'dodge',ShiftLeft:'dodge' }; const act=a=>{ if(cb.active()) cb.press(a); };
    addEventListener('keydown',e=>{ if(e.metaKey||e.ctrlKey||e.altKey) return; const c=e.code; if(/^(Arrow|Space|Key[WASDJKL])/.test(c)) e.preventDefault(); if(this.k[c]) return; this.k[c]=1; if(K[c]) act(K[c]); if(c==='Escape'||c==='KeyP') cb.pause(); if(c==='Enter'||c==='Space') cb.any(); }); addEventListener('keyup',e=>{ this.k[e.code]=0; }); addEventListener('blur',()=>{ this.k={}; }); addEventListener('contextmenu',e=>e.preventDefault());
    let drag=null; el.addEventListener('pointerdown',e=>{ cb.any(e); if(!cb.active()) return; if(e.pointerType==='mouse'){ if(e.button===0) act('atk'); if(e.button===2) act('grab'); if(!document.pointerLockElement&&el.requestPointerLock){ try{ const p=el.requestPointerLock(); p&&p.catch&&p.catch(()=>{}); }catch{} } } else { if(!drag) drag={ id:e.pointerId,x:e.clientX,y:e.clientY }; } });
    addEventListener('pointermove',e=>{ if(e.pointerType==='mouse'){ if(document.pointerLockElement||(e.buttons&&cb.active())) cb.look(e.movementX,e.movementY); } else if(drag&&e.pointerId===drag.id){ cb.look((e.clientX-drag.x)*1.5,(e.clientY-drag.y)*1.5); drag.x=e.clientX; drag.y=e.clientY; } }); const up=e=>{ if(drag&&e.pointerId===drag.id) drag=null; }; addEventListener('pointerup',up); addEventListener('pointercancel',up); el.addEventListener('mousedown',e=>{ if(e.button===1) e.preventDefault(); });
    const st=$('#stick'),kn=$('#stick i'); const mv=e=>{ const r=this.j,dx=e.clientX-r.x,dy=e.clientY-r.y,d=Math.hypot(dx,dy)||1,m=Math.min(1,d/r.r); r.dx=dx/d*m; r.dy=dy/d*m; kn.style.transform=`translate(${r.dx*r.r}px,${r.dy*r.r}px)`; }; const zone=$('#zone'); zone.addEventListener('pointerdown',e=>{ e.preventDefault(); cb.any(e); zone.setPointerCapture(e.pointerId); const w=st.offsetWidth/2; this.j={ id:e.pointerId,x:e.clientX,y:e.clientY,r:w*.62,dx:0,dy:0 }; st.style.left=e.clientX-w+'px'; st.style.top=e.clientY-w+'px'; st.style.bottom='auto'; st.classList.add('on'); }); zone.addEventListener('pointermove',e=>{ if(this.j&&e.pointerId===this.j.id) mv(e); }); const ju=e=>{ if(this.j&&e.pointerId===this.j.id){ this.j=null; kn.style.transform=''; st.classList.remove('on'); } }; zone.addEventListener('pointerup',ju); zone.addEventListener('pointercancel',ju);
    for(const b of document.querySelectorAll('#btns button')) b.addEventListener('pointerdown',e=>{ e.preventDefault(); e.stopPropagation(); cb.any(e); act(b.dataset.a); b.classList.add('dn'); setTimeout(()=>b.classList.remove('dn'),110); }); }
  poll(){ const k=this.k; let x=(k.KeyD||k.ArrowRight?1:0)-(k.KeyA||k.ArrowLeft?1:0),y=(k.KeyW||k.ArrowUp?1:0)-(k.KeyS||k.ArrowDown?1:0); if(this.j){ x=this.j.dx; y=-this.j.dy; } const m=Math.hypot(x,y); if(m>1){ x/=m; y/=m; } this.x=x; this.y=y; this.m=Math.min(1,m); return this; }
}
