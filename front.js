// 开始界面：载入、标题、主菜单、选章、设置、怎么打、暂停。一根红绳从屏幕顶上垂下来，绳结停在选中的那一项旁边
import { O, SET, QN, LN, save, use, stale, store, coarse } from './opt.js';
const $=q=>document.querySelector(q), el=(t,c='',h='')=>{ const e=document.createElement(t); if(c) e.className=c; if(h) e.innerHTML=h; return e; };
// 每一章能从哪几处开打。0 是开头那段剧情
export const CH=[
  { no:1,n:'第一章',name:'山门',seg:[['雪夜',0],['第一尊金刚',1],['第二尊金刚',2]] },
  { no:2,n:'第二章',name:'铜人堂',seg:[['进殿',0],['十八铜人',1],['叠罗汉',2],['那面镜子',3]] },
  { no:3,n:'第三章',name:'塔前' }];
// 大世界自己一份
export const WILD={ no:9,n:'四大部洲',name:'大世界' };
const HINT={ 1:['连着按打，第三下最重。','巨掌落下来的时候按抓，能接住。','石狮子、香炉、断下来的胳膊，举起来都能砸。','金刚跪下了，就上去砸它的头。'],
  2:['重的那一声落棍，听着点。','棍子落下来的时候按抓，连人一起甩出去。','站不稳的铜人能拎起来，当兵器抡。','木鱼不响，他们就不动。'],
  9:['跑起来四只爪子一起用，比马快。','望得见的地方都走得到。','峭壁也能爬，慢一点。','地图上点哪儿，就去哪儿。','须弥山在正中间，哪儿都望得见。'] };
// 上次打到哪：st 是第几段，9 表示这一章打完了
export const last=()=>{ try{ const o=JSON.parse(store.get('last')); if(o&&(o.ch===9||CH[o.ch-1]?.seg)) return o; }catch{} return store.get('done2')?{ ch:2,st:9 }:store.get('done')?{ ch:2,st:0 }:store.get('stage')?{ ch:1,st:2 }:null; };
export const mark=(ch,st)=>{ store.set('last',JSON.stringify({ ch,st })); const k='c'+ch; if(st>+(store.get(k)||0)) store.set(k,st); };
const where=o=>{ if(o.ch===9) return `${WILD.n}${o.nm?'　'+o.nm:''}`; const c=CH[o.ch-1], s=c.seg.find(q=>q[1]===o.st); return `${c.n}　${c.name}${s&&o.st?'　'+s[0]:''}`; };

export class Front{
  constructor(g){ this.g=g; this.el=$('#front'); this.list=$('#list'); this.pg=$('#page'); this.rope=$('#rope'); this.f=0; this.p='boot'; this.up='home'; this.tab='pic'; this.hi=Math.random()*4|0; this.cap(document.body.dataset.ch|0||1); $('#tap').onclick=()=>this.tap(); this.keys(); this.sizes();
    this.tips=setInterval(()=>{ if(this.p==='boot') this.cap(this.ch,++this.hi); },4200); addEventListener('resize',()=>{ if(this.on) requestAnimationFrame(()=>this.focus(this.f,true)); }); }
  get on(){ return this.p!=='off'; }
  // 载入画面上的字
  cap(ch,i=this.hi){ this.ch=ch; const c=ch===9?WILD:CH[ch-1],L=HINT[ch]||HINT[1]; document.body.dataset.ch=ch; $('#boot .cap .n').textContent=`${c.n}　${c.name}`; $('#boot .hint').textContent=L[i%L.length]; }
  progress(k){ if(this.p!=='boot') return; $('#boot .r').style.strokeDashoffset=100-100*k; $('#pc').textContent=`载入中 ${Math.round(k*100)}%`; }
  // 换画面
  show(p){ if(p!==this.p) this.at=performance.now(); this.p=p; this.el.dataset.p=p; this.g.shot?.(p); }
  // 游戏载入好了。go 是上一页留下的话：进哪一段，或者直接回主菜单
  ready(go){ this.progress(1); if(go?.home) return this.home(true); if(go){ const b=$('#go'); $('#pc').textContent=''; this.g.later().then(()=>{ $('#pc').textContent=''; b.hidden=false; b.onclick=()=>{ b.hidden=true; this.g.unlock(); this.g.start(go.st>0,go.st||1); }; b.focus({ preventScroll:true }); },()=>globalThis.oops?.()); $('#pc').textContent='载入声音'; return; } this.show('title'); setTimeout(()=>{ for(const c of CH) this.pre(c.no); this.pre(9); },900); }
  // 选章那页的图先下好
  pre(n){ const e=el('div','pic'); e.dataset.c=n; e.style.cssText='position:absolute;width:1px;height:1px;opacity:0;pointer-events:none'; this.el.append(e); setTimeout(()=>e.remove(),8000); }
  tap(){ if(this.p!=='title') return; this.g.unlock(); this.g.hum(); this.g.snd.ui('go'); this.home(); }
  // ---------- 主菜单和暂停 ----------
  home(cold=false){ const o=last(), L=[]; if(o&&o.st<9) L.push(['cont','继续',where(o)]); L.push(['new',o?'从头开始':'开始','第一章　山门']); if(o?.ch!==9||o.st>=9) L.push(['world',WILD.n,'整个世界，随便走']); if(this.g.no===9) L.push(['map','地图','']); L.push(['pick','选章',''],['set','设置',''],['how','怎么打','']); this.up='home'; this.fill(L); this.show('home'); if(cold) this.el.classList.add('cold'); this.focus(0,cold); }
  pause(v){ if(!v){ this.show('off'); return; } this.up='pause'; this.fill([...(this.g.no===9?[['res','接着走',''],['map','地图','']]:[['res','接着打',''],['redo','从这一段重来','']]),['set','设置',''],['how','怎么打',''],['quit','回到开始界面','']]); this.show('pause'); this.focus(0,true); }
  fill(L){ this.list.innerHTML=''; for(const [i,[k,t,s]] of L.entries()){ const b=el('button','',`<span>${t}</span>${s?`<small>${s}</small>`:''}`); b.dataset.k=k; b.style.setProperty('--i',i); b.onclick=()=>{ this.focus(i); this.pick(k); }; b.onpointerenter=e=>{ if(e.pointerType==='mouse') this.focus(i); }; this.list.append(b); } }
  pick(k){ const g=this.g; if(k!=='res') g.snd.ui('ok'); switch(k){ case 'cont': { const o=last(); return this.from(o.ch,o.st); } case 'new': return this.from(1,0); case 'world': return this.from(9,1); case 'res': return g.pause(false); case 'redo': return g.redo(); case 'quit': return g.quit(); default: this.open(k); } }
  // 从第几章第几段开始。是眼前这一章就直接进，不是就换一章载入
  from(ch,st){ const g=this.g; if(ch===g.no&&!stale()) return g.start(st>0,st||1); g.hop(ch,{ st }); }
  // 红绳垂到第 i 项旁边
  focus(i,now=false){ const L=this.items(); if(!L.length) return; i=(i+L.length)%L.length; this.f=i; L.forEach((b,j)=>b.classList.toggle('on',j===i)); if(this.p!=='home'&&this.p!=='pause') return; const r=L[i].getBoundingClientRect(); this.rope.classList.toggle('now',now); this.rope.style.transform=`translate(${r.left-30}px,${r.top+r.height/2-Math.max(innerHeight,innerWidth)}px)`; }
  items(){ return [...(this.p==='home'||this.p==='pause'?this.list:this.pg).querySelectorAll('button:not([hidden])')]; }
  // ---------- 选章、设置、怎么打 ----------
  open(k){ this.pg.className=k; this.pg.scrollTop=0; const h=this.pg.firstElementChild,b=this.pg.lastElementChild; h.innerHTML=''; b.innerHTML=''; const bk=el('button','bk','‹　返回'); bk.onclick=()=>this.back(); h.append(bk); ({ pick:()=>this.chapters(h,b),set:()=>this.setup(h,b),how:()=>this.how(h,b),map:()=>this.g.openMap(h,b) })[k](); this.show(k); b.scrollTop=0; }
  back(){ this.g.snd.ui('back'); this.mvL=null; if(this.p==='map'){ this.g.closeMap(); if(this.quick){ this.quick=false; this.up='pause'; return this.g.pause(false); } } this.g.demo(null); this.show(this.up); const i=[...this.list.children].findIndex(b=>b.dataset.k===this.pg.className); this.focus(i<0?0:i); }
  chapters(h,b){ const o=last(); for(const c of CH){ const d=el('div','card'+(c.seg?'':' no'),`<div class="pic" data-c="${c.no}"></div><p><i>${c.n}</i>${c.name}</p>`), top=+(store.get('c'+c.no)||0); if(!c.seg) d.append(el('em','','还在做')); else for(const [n,st] of c.seg){ const q=el('button','',n); q.dataset.s=c.no+'-'+st; if(o&&o.ch===c.no&&o.st===st) q.append(el('small','','上次到这')); q.classList.toggle('seen',st<=top&&!!o); q.onclick=()=>{ this.g.snd.ui('ok'); this.from(c.no,st); }; d.append(q); } b.append(d); } }
  how(h,b){ h.append(el('b','','怎么打')); const t=this.g.ui.touch, wd=this.g.no===9, L=wd?(t?[['左下拖动','走。一直往前推，会四爪着地跑起来'],['右边拖动','转视角'],['闪','闪。跑起来的时候按，往前一跃'],['打','出拳']]:[['W A S D','走。一直往前，会四爪着地跑起来'],['鼠标','转视角'],['空格','闪。跑起来的时候按，往前一跃'],['左键 / J','出拳']]).concat([['峭壁','冲着它走，就爬上去'],['水','深了自己会游'],[t?'图':'M','地图，点哪儿去哪儿'],[t?'停':'P','停']]):t?[['左下拖动','走','walk'],['右边拖动','转视角','look'],['打','连着按三下，第三下最重。隔着几步按，是冲过去一拳','atk'],['抓','举石狮子，拎铜人，再按一次扔出去。巨掌、棍子落到头上时按，能接住','grab'],['闪','闪的那一下谁也打不着你','dodge']]:[['W A S D','走','walk'],['鼠标','转视角','look'],['左键 / J','打。连着按三下，第三下最重。隔着几步按，是冲过去一拳','atk'],['右键 / K','抓。举石狮子，拎铜人，再按一次扔出去。巨掌、棍子落到头上时按，能接住','grab'],['空格','闪。闪的那一下谁也打不着你','dodge'],['P','停']]; const live=this.up==='home'&&!wd, M=this.mvL=live?[]:null; for(const [k,v,m] of L){ const q=el(live&&m?'button':'div','mv',`<b>${k}</b><span>${v}</span>`); if(live&&m){ q.dataset.m=m; q.onclick=()=>this.move(M.indexOf(q)); M.push(q); } b.append(q); } if(live) this.move(2); }
  // 他在旁边打第 i 样；打完自己换下一样
  move(i){ const M=this.mvL; if(!M) return; this.mi=i; M.forEach((q,j)=>q.classList.toggle('sel',j===i)); this.g.demo(M[i].dataset.m); }
  nextMove(){ if(this.p==='how'&&this.mvL) this.move((this.mi+1)%this.mvL.length); }
  setup(h,b){ const T_=[['pic','画面'],['snd','声音'],['act','手感']]; for(const [k,n] of T_){ const q=el('button','tab',n); q.classList.toggle('sel',this.tab===k); q.onclick=()=>{ this.tab=k; this.g.snd.ui('move'); for(const x of h.querySelectorAll('.tab')) x.classList.toggle('sel',x===q); this.rows(b); }; h.append(q); } this.rows(b); }
  rows(b){ b.innerHTML=''; b.scrollTop=0; const t=this.g.ui?.touch??coarse; if(this.tab==='pic'){
      this.seg(b,'q','画质',[[-1,'自动'],...QN.map((n,i)=>[i,n])],()=>[`按这台设备挑的，现在是${QN[O.q]}`,'分辨率放低，最省电','大多数手机用这一档','原尺寸贴图，画面更锐，费电','按屏幕原生分辨率画，要好显卡'][SET.q+1]);
      this.seg(b,'l','光影',[[-1,'自动'],...LN.map((n,i)=>[i,n])],()=>[`按这台设备挑的，现在是${LN[O.l]}`,'只留月光的影子，最省','墙角、脚下都有阴影','影子更细，灯火也投影子'][SET.l+1]);
      this.seg(b,'fps','帧率',[[30,'30　省电'],[60,'60'],[0,'不限']]); if(document.fullscreenEnabled) this.seg(b,'full',t?'全屏横屏':'全屏',[[1,'开'],[0,'关']]); this.seg(b,'meter','显示帧率',[[1,'开'],[0,'关']]);
      const s=el('div','stale','<span>贴图和模型要重新载入才会换</span>'), q=el('button','','现在载入'); q.onclick=()=>this.g.reload(); s.append(q); b.prepend(s); this.st=s; this.fresh(); }
    else if(this.tab==='snd'){ this.sld(b,'mus','音乐和鼓'); this.sld(b,'sfx','打击和人声'); this.seg(b,'mute','静音',[[1,'开'],[0,'关']]); }
    else { this.sld(b,'sen','转视角快慢'); this.seg(b,'cam','镜头晃动',[[0,'关'],[1,'轻'],[2,'正常']]); if(t){ this.seg(b,'vib','手机震动',[[1,'开'],[0,'关']]); this.seg(b,'btn','按键大小',[[0,'小'],[1,'中'],[2,'大']]); } } }
  fresh(){ if(this.st) this.st.hidden=!stale(); }
  val(k){ return k==='mute'?+this.g.snd.mute:SET[k]; }
  put(k,v){ if(k==='mute') this.g.mute(!!v); else { SET[k]=v; save(); use(); this.sizes(); this.g.apply?.(k); } this.fresh(); }
  // 一排选项
  seg(b,k,n,L,desc){ const r=el('div','row',`<label>${n}</label>`), s=el('div','seg'), d=desc&&el('p'); const up=()=>{ for(const q of s.children) q.classList.toggle('sel',+q.dataset.v===this.val(k)); if(d) d.textContent=desc(); }; for(const [v,t] of L){ const q=el('button','',t); q.dataset.v=v; q.onclick=()=>{ if(this.val(k)===v) return; this.put(k,v); this.g.snd.ui('move'); up(); }; s.append(q); } r.append(s); if(d) r.append(d); up(); b.append(r); }
  // 一根红绳做的滑条
  sld(b,k,n){ const r=el('div','row r',`<label>${n}</label>`), s=el('div','sld','<i></i><b></b>'), o=el('span','num'); s.tabIndex=0; s.setAttribute('role','slider'); s.setAttribute('aria-label',n); const up=()=>{ const v=SET[k]; s.style.setProperty('--v',v); o.textContent=Math.round(v*100); s.setAttribute('aria-valuenow',Math.round(v*100)); }, to=v=>{ this.put(k,Math.round(Math.max(0,Math.min(1,v))*20)/20); up(); }, mv=e=>{ const q=s.getBoundingClientRect(); to((e.clientX-q.left-12)/(q.width-24)); };
    s.onpointerdown=e=>{ e.preventDefault(); s.setPointerCapture(e.pointerId); s.dn=true; mv(e); }; s.onpointermove=e=>{ if(s.dn) mv(e); }; s.onpointerup=s.onpointercancel=()=>{ if(s.dn&&k!=='sen') this.g.snd.ui(k==='sfx'?'hit':'go'); s.dn=false; }; s.onkeydown=e=>{ const d={ ArrowLeft:-.05,ArrowRight:.05 }[e.code]; if(d){ e.preventDefault(); e.stopPropagation(); to(SET[k]+d); } }; r.append(s,o); up(); b.append(r); }
  // 按键大小、标记
  sizes(){ document.body.style.setProperty('--bk',[.84,1,1.18][SET.btn]??1); }
  // ---------- 键盘 ----------
  keys(){ addEventListener('keydown',e=>{ if(!this.on||this.p==='boot'||e.metaKey||e.ctrlKey||e.altKey) return; const c=e.code; if(this.p==='map'&&this.g.wm?.key(e)){ e.preventDefault(); return; } if(this.p==='map'&&c==='KeyM'){ this.back(); return; } if(this.p==='title'){ if(!e.repeat&&!/^(Tab|Shift|Alt|Control|Meta)/.test(c)) this.tap(); return; } const v={ ArrowUp:-1,KeyW:-1,ArrowLeft:-1,KeyA:-1,ArrowDown:1,KeyS:1,ArrowRight:1,KeyD:1 }[c]; if(v){ e.preventDefault(); this.focus(this.f+v); this.items()[this.f]?.scrollIntoView?.({ block:'nearest' }); if(!e.repeat) this.g.snd.ui('move'); } else if(c==='Enter'||c==='Space'||c==='KeyJ'){ e.preventDefault(); if(!e.repeat) this.items()[this.f]?.click(); } else if(c==='Escape'||c==='KeyK'||c==='Backspace'){ e.preventDefault(); this.esc(); } }); }
  // 返回键：里层退一层；暂停的时候等于接着打
  esc(){ if(this.p==='pause') this.g.pause(false); else if(['pick','set','how','map'].includes(this.p)) this.back(); else return false; return true; }
}
