// 第二章 铜人堂：载入、流程
import * as T from 'three';
import { V, clamp, mix, ss, damp, tex, U, HE, twoIndex, at } from './gfx.js';
import { Hall, loadHall, DUSTL, CAND, ALTC, LUN, CZ, CX, HC, HR, ALT } from './hall.js';
import { W as WU } from './world.js';
import { Pipe, GR } from './pipe.js';
import { FX } from './fx.js';
import { Hero } from './hero.js';
import { Phys, loadPhys } from './phys.js';
import { Cam } from './cam.js';
import { Crew, POSE, MAN } from './crew.js';
import { Fight2, FISH, DRUM, DYAW } from './fight2.js';
import { Tale } from './story2.js';
import { Snd } from './snd.js';
import { UI, Input } from './ui.js';
import { O, store } from './opt.js';
import { mark } from './front.js';
// 殿里的墙、柱、佛坛
export function hallWalls(box,ph){ box(0,-1,-3.7,11.5,1,20); for(const s of [-1,1]) box(s*10.75,4,-3.7,.6,8,20); box(0,4,15.6,11,8,.6); for(const s of [-1,1]) box(s*6.1,4,-22.9,4.5,8,.45); box(0,1,-22.9,1.7,1.05,.45); box(0,8,-22.9,1.7,3,.45); box(0,.46,-20.6,5.55,.46,1.95); for(let i=0;i<5;i++) box(0,.09+.18*i,-18.7+.34*(4.6-i),1.5,.09,.36); for(const x of [-CX,CX]) for(const z of CZ) box(x,3.6,z,.33,3.6,.33); ph.pane=box(0,3.55,-22.75,1.6,1.6,.1); }
export const make=(Game,{ $,B,TEST })=>class Game2 extends Game{
  async load(){ const canvas=this.base(.10,900), {R,S,C}=this, b='./assets/', lo=!O.geo, lp=this.low; this.words(); this.snd.ch=2; this.snd.feet=['pad1','pad2','pad3'];
    const [A,HA,CA,puff,crack,RP]=await Promise.all([loadHall(b),Hero.load(b),Crew.load(b),tex(b+'puff.webp'),tex(b+'crack.webp'),loadPhys()]); this.A=A; const W=this.W=new Hall(A,R,S,{ low:lo }); S.fog=new T.FogExp2(0x0b0a10,.011);
    this.fx=new FX({ puff,crack },S,lp,{ lit:DUSTL,un:{ uL:WU.lamp,uSh:W.u.shaft },dc:[.40,.35,.30],dk:.62 }); this.fx.sharp=[...W.layers,...this.fx.sharp.filter(x=>x!==this.fx.snow)]; this.pipe=new Pipe(R,S,C,this.fx,lp); const hat=new T.Mesh(new T.BufferGeometry(),new T.MeshBasicMaterial()); this.hero=new Hero(HA,{ hat,low:lo }); this.hero.addTo(S); twoIndex(this.hero.sk.mesh); this.cam=new Cam(C); Object.assign(this.cam,{ bx:9.7,z1:14.4,lim:()=>-20.5 }); this.ph=new Phys(RP,{ cap:lp?110:200,walls:hallWalls }); this.crew=new Crew(CA,S,{ low:lo,n:19,he:W.he }); this.ui=new UI(); this.marks();
    const F=this.F=new Fight2({ S,C,W,fx:this.fx,ph:this.ph,hero:this.hero,cam:this.cam,crew:this.crew,snd:this.snd,ui:this.ui,say:k=>this.line(k),vib:ms=>this.vib(ms) }); F.gl0=.34; F.onDie=()=>this.died(); F.onWave=w=>this.wave(w); F.onOut=(m,n)=>this.fell(m,n); F.onStack=()=>this.stack(); F.onSeen=()=>this.once2('seen',()=>this.ui.add('里头是人。',2.6)); F.onFish=()=>{ F.hush(); this.mood(); this.tip(null); this.ui.say('没人报点，他们就不动了。',3.2); }; F.onDrum=()=>{ this.mood(); this.ui.say('又响了。',2.0); }; F.onTower=t=>{ if(F.twn&&!F.cut) this.line('again'); };
    this.input=new Input(canvas,this.ui,{ active:()=>this.mode==='play'&&!this.paused,press:a=>{ F.press(a); },look:(x,y)=>{ if(this.mode==='play'&&!F.cut) this.cam.look(x,y); },pause:()=>this.pause(),any:()=>this.any() });
    this.view(); this.dress(); this.tale=new Tale(this); this.story={ on:false,leave(){},abort(){} }; F.setup(1); W.bake(R); this.up(); }
  get no(){ return 2; }
  get seg(){ return Math.min(3,Math.max(1,this.stage)); }
  // 菜单和结尾上的字换成第二章的
  words(){ $('#end .e1').textContent='第二章　完'; $('#end .e2').textContent='下一章　塔前'; $('#dead p').textContent='木鱼还在响。'; const t=$('#title img'); t.src=at('./assets/title2.webp'); t.alt='铜人堂'; t.style.width='min(78vh,74vw,820px)'; }
  // 屏幕顶上十八道刻痕，碎一个灭一道
  marks(){ const e=this.mk=document.createElement('div'); e.id='men'; e.innerHTML='<i></i>'.repeat(18); B.append(e); }
  // 上山时已经撕了蓑衣，角也长了
  dress(){ const h=this.hero; h.hat.visible=false; h.cape.hide('cape'); h.setHorn(.80); h.horn1=.80; }
  view(){ const W=this.W, ring=(c,r,y,k=1)=>[[0,1.79,0],...[0,1,2,3,4].map(i=>{ const t=i*2*Math.PI/5+.3; return [r*Math.cos(t),y,r*Math.sin(t)]; })].map(t=>[c[0]+t[0]*k,c[1]+t[1]*k,c[2]+t[2]*k]); W.stands=[]; for(const c of CAND){ const o=W.put('zhutai',...c,Math.random()*6); W.stands.push({ x:c[0],z:c[2],y:0,o,up:true,c:W.candle([c[0],1.72,c[2]],ring(c,.225,1.615)) }); } for(const c of ALTC){ W.put('zhutai',...c,Math.random()*6,.88); W.candle([c[0],c[1]+1.55,c[2]],ring(c,.225,1.615,.88),.055,1.3); }
    LUN.forEach((p,i)=>W.wheel(p,i)); this.fishO=W.put('muyu',-3.9,.92,-20.1,.25); W.put('dagu',3.9,.92,-20.2,DYAW); this.F.fishO=this.fishO; this.F.ham=W.put('chui',0,-9,0); this.mirO=W.put('jingkuang',0,3.55,-22.28); for(const [x,z,r] of [[-9.55,7.5,1],[9.55,2.5,-1],[-9.55,-7.5,1],[9.55,-12.5,-1]]) W.put('bingqi',x,0,z,r*Math.PI/2); for(const x of [-3.2,3.2]) W.put('burner',x,0,-17.0); for(const x of [-.9,0,.9]) W.put('gongpin',x,1.37,-21.2); W.lampO=W.put('changming',0,7.4,-20.8); W.put('mantou',.3,1.37,-21.0); }
  get shots(){ return { title:[{ p:[2.3,1.25,14.0],l:[-.9,2.7,-8],f:50,x:.15,y:.03 },{ p:[1.2,1.5,12.9],l:[-.7,2.9,-8],f:48 }],home:[{ p:[-1.4,1.9,6.7],l:[.5,2.0,8.7],f:40,x:.17,y:.17 },{ p:[-1.7,2.1,7.2],l:[.5,2.0,8.7],f:38 }],set:[{ p:[-1.6,1.5,12.6],l:[1.7,1.9,0],f:50,x:.27,y:.25 },{ p:[-.9,1.35,12.4],l:[1.7,2.0,0],f:50 }],how:[{ p:[-2.0,1.7,12.0],l:[1.05,1.3,6.7],f:46,x:.26,y:.368 },{ p:[-1.6,1.6,12.1],l:[1.05,1.3,6.7],f:46 }] }; }
  // 第二章：拿一个铜人演
  moves(k,at){ const F=this.F,A=1.34,X=.3,Z=6.9, man=d=>{ const m=F.men[5]; m.pos.set(X+Math.sin(A)*d,0,Z+Math.cos(A)*d); m.yaw=A+Math.PI; m.live=true; return m; }; at(X,Z,A); switch(k){
    case 'atk': man(1.5); return { T:3.3,s:[[.40,'atk'],[.86,'atk'],[1.34,'atk']] };
    case 'grab': man(1.4); return { T:4.4,s:[[.40,'grab'],[1.55,'atk'],[2.55,'grab']] };
    default: return this.move1(k); } }
  still(){ const F=this.F; F.hush(); F.setup(1); F.on=false; }
  hum(){ this.snd.music({ wind:.3,drone:.34,chant:.34 }); }
  rest(){ const h=this.hero,P=this.F.P; this.dress(); this.mk.classList.remove('on','low'); P.p.set(.5,0,8.6); P.yaw=Math.PI; h.root.position.copy(P.p); h.root.rotation.y=P.yaw; this.F.calm=true; h.calm=1; this.sht=null; this.cam.stopCine(); this.cam.bl=0; }
  // ---------- 流程 ----------
  // 声音下完了才放开头那段
  later(){ return this.late||(this.late=this.snd.load('./snd/',2).then(()=>{ this.story=this.tale; }).catch(e=>{ this.late=null; throw e; })); }
  // 放一段过场；放完或者跳过，都从 after 接着走
  show(k){ this.mode='cine'; this.ui.cine(true); this.ui.hud(false); this.mk.classList.remove('on'); this.tip(null); B.classList.add('skippable'); this.cam.stopCine(); this.cam.bl=0; const s=this.story=this.tale, n=this.cn=(this.cn||0)+1; s[k]().then(()=>{ if(this.mode==='cine'&&this.cn===n) this.after(k,false); }); }
  prologue(){ mark(2,0); this.show('prologue'); }
  skipCine(){ if(!B.classList.contains('skippable')) return; B.classList.remove('skippable'); this.cn++; const s=this.tale,k={ pro:'prologue',stk:'tower',monk:'monk',out:'outro' }[s.kind]; this.mode='wait'; this.black(()=>{ s.abort(); $('#title').classList.remove('on'); this.after(k,true); },300); }
  after(k,cut){ B.classList.remove('skippable'); if(k==='prologue') this.begin(1,!cut); else if(k==='tower') cut?this.begin(2):this.resume(); else if(k==='monk') this.hunt(); else this.finish(); }
  // 回到手里：镜头、按键、血条
  hand(){ const h=this.hero,F=this.F,P=F.P; F.cut=false; F.on=true; F.calm=false; F.show=false; P.st='free'; P.v.set(0,0,0); P.item=null; h.carry=0; h.bat=0; h.calm=0; h.root.visible=true; h.pivot.position.set(0,0,0); h.pivot.rotation.set(0,0,0); for(const q of h.hair) q.fresh=true; this.cam.stopCine(); this.cam.yaw=Math.PI; this.cam.off=this.cam.offP=0; this.ui.cine(false); this.ui.hud(true); B.classList.remove('skippable','black'); $('#dead').classList.remove('on'); this.mode='play'; this.snd.muffle(false); this.tip(null); }
  begin(stage,keep=false,again=false){ mark(2,stage); if(stage>2){ this.begin(2); return this.hunt(); } const F=this.F,P=F.P,h=this.hero,W=this.W; this.stage=stage; this.t0=this.t; this.sk=this.lw=this.sm=0; this.story.leave(); WU.fall.value=0; WU.ft.value=0; WU.lamp.value=1; const kp=h.root.position.clone(),ky=h.root.rotation.y; F.gate=F.aimAt=F.free=F.aim2=F.onSmash=null; W.mirror.reset(); W.out.visible=false; this.S.fog.density=.011; F.monk.root.visible=true; for(const m of F.men) m.root.visible=true; F.setup(stage); h.setHorn(stage>1?.93:.80); if(keep){ P.p.copy(kp); P.yaw=ky; } else { P.p.set(0,0,stage>1?2:3.4); P.yaw=Math.PI; } this.hand(); F.hold=false; F.ease=this.deaths>1?.7:1; this.mk.classList.add('on'); if(stage===1&&!again||!this.lines){ this.lines=new Set(); this.cnt2={}; } this.th0=null; this.tm2=0; this.tut=stage>1?9:again?3:0; this.tick18(); if(!keep){ this.cam.bl=0; this.cam.follow(.016,P.p,null,{ snap:1 }); } this.go(stage); }
  // 木鱼一响，开打
  go(stage){ const F=this.F; F.beat.on=true; F.beat.t=0; F.beat.n=3; if(stage>=2){ this.W.lift(1.45); F.wv=4; F.tq=true; F.phase=3; F.beat.T=.64; F.beat.src='drum'; F.fish=false; F.monkSet('drum'); F.raise(F.order().slice(12).map(i=>F.men[i])); this.wave(4); } else { this.W.lift(0); F.first='chop'; F.next(1); this.once2('w1',()=>this.ui.say('木鱼响一下，他们动一下。',3.0)); } }
  // 塔已经在过场里叠好了，接着打
  resume(){ const F=this.F,P=F.P,h=this.hero; mark(2,2); this.story.leave(); this.stage=2; P.p.set(0,0,1.6); P.yaw=Math.PI; h.root.position.copy(P.p); h.root.rotation.y=P.yaw; h.stop(.01); this.hand(); this.mk.classList.add('on'); this.tick18(); this.cam.bl=0; this.cam.follow(.016,P.p,null,{ snap:1 }); this.wave(4); }
  // 换一拨：鼓点跟着紧
  wave(w){ if(this.mode==='play'&&w===2) this.once2('w2',()=>this.ui.add('木鱼不停，他们不停。',2.8)); this.mood(); if(w===4) this.stage=2; }
  // 底子：风、长音，还有压着嗓子的念经声，越往后越响
  mood(){ const F=this.F,w=F.wv, q=F.beat.src==='drum'||F.fish; this.snd.music({ wind:.2,drone:w>=4?.42:.32,chant:!q?0:w>=4?.9:[.4,.42,.56,.72][w] },q?.9:.25); }
  // 最后六个：换大鼓，叠起来
  stack(){ const F=this.F; F.beat.on=false; F.hush(); F.cut=true; this.sk=1.2; }
  fell(m,n){ if(this.dm) return; this.tick18(); this.hero.setHorn(.80+.011*n); if(n>=18) return this.last(m); if(n===5) this.once2('hot',()=>this.ui.add('热的。',2.2)); if(n===9) this.once2('hungry',()=>{ this.ui.say('饿。',2.2); this.snd.play('belly',1,1); }); }
  // 最后一个碎了：鼓停，静一会儿，换成小和尚那场
  last(m){ const F=this.F; F.cut=true; F.beat.on=false; F.lastM=m; F.tw=F.fm=null; this.lw=2.2; F.hush(); this.snd.music({ drone:.5,wind:.3 },.6); }
  // 只剩他一个人：去把镜子砸了
  hunt(){ const F=this.F,P=F.P,h=this.hero,W=this.W; mark(2,3); this.story.leave(); this.stage=3; for(const m of F.men){ m.st='out'; m.sg=9; m.root.visible=false; m.live=false; } F.monk.root.visible=false; F.monk.st='gone'; F.hideHam(); F.beat.on=false; F.hold=true; F.tw=F.fm=null; F.left=0; F.fish=false; F.free=(p,r)=>this.roam(p,r); F.aim2=()=>this.leapAt(); F.onSmash=()=>this.smash(); P.p.set(-1.6,0,-3.2); P.yaw=Math.PI; P.inv=0; P.hp=Math.max(P.hp,60); h.root.position.copy(P.p); h.root.rotation.y=P.yaw; h.stop(.01); h.setHorn(1); W.setDoor(1); W.mirror.reset(); W.out.visible=false; this.hand(); this.nr=null; this.tut=9; this.creak=1.2; this.cam.bl=0; this.cam.follow(.016,P.p,null,{ snap:1 }); this.snd.music({ wind:.6,drone:.6 },1); }
  // 佛坛可以走上去，供桌挡着
  roam(p,r){ const up=p.y>.4||Math.abs(p.x)<1.5&&p.z<-17; p.x=clamp(p.x,-9.75+r,9.75-r); p.z=clamp(p.z,-20.55,14.4-r); if(!up&&Math.abs(p.x)<5.6+r&&p.z<-18.6+r) p.z=-18.6+r; if(up&&p.z<-18.8) p.x=clamp(p.x,-2.5,2.5); else if(up) p.x=clamp(p.x,-1.45+r*.3,1.45-r*.3); this.F.pillars(p,r); }
  leapAt(){ const F=this.F,P=F.P; if(this.stage!==3||P.p.z>-14.2||Math.abs(P.p.x)>4.4) return false; F.face(0,-22.3); P.land=V(0,0,-21.05); P.top=1.36; P.lp=null; P.st='leap'; P.inv=9; this.hero.play('leap',1); this.tip(null); return true; }
  // 两只拳头砸在镜面上：先裂，再碎
  smash(){ if(this.stage!==3) return; const F=this.F,M=this.W.mirror,p=V(.1,3.33,-22.2); this.stage=4; F.cut=true; this.sm=.0001; this.story.reflect(.1,2.1,2.4,2.05,40); M.u.uR.value=1.2; F.freeze(260); this.cam.shake(1.4); this.cam.punch(V(0,0,-1),.35,4); this.snd.play('mirror',1.1,1,p,this.snd.imp); F.flash(p,4,1.5); F.impact(p,3,{ k:1.2 }); this.fx.spark(p,V(0,.3,.7),50,11); this.vib(140); }
  // 梁一直在响；走近镜子就提示砸
  haunt(dt){ const P=this.F.P; this.creak-=dt; if(this.creak<=0){ this.creak=2.2+Math.random()*2.5; this.snd.play('crackbeam',.6,.8+Math.random()*.4); this.cam.shake(.22); this.tale.rain(8); } const near=P.p.z<-13.6&&Math.abs(P.p.x)<4.6&&P.st!=='leap'; if(near!==this.nr){ this.nr=near; this.tip(near?`<b>${this.ui.key('atk')}</b>　砸了镜子`:null,99); } this.W.mirror.u.uMo.value=.10+.08*Math.sin(this.t*2.2); }
  // 几处等一会儿才换场的
  waits(dt){ const W=this.W; if(this.sk>0){ this.sk-=dt; if(this.sk<=0){ this.mode='wait'; this.black(()=>this.show('tower'),360); } } if(this.lw>0){ this.lw-=dt; if(this.lw<=0){ this.mode='wait'; this.black(()=>this.show('monk'),620); } } if(this.sm>0){ this.sm+=dt; W.mirror.u.uCr.value=Math.min(1,this.sm*2.6); if(this.sm>.62){ this.sm=0; W.mirror.smash(); this.show('outro'); } } if(this.stage===3&&this.mode==='play') this.haunt(dt); }
  tick18(){ const L=this.mk.children, n=this.F.men.filter(m=>m.st==='out').length; for(let i=0;i<18;i++) L[i].className=i<n?'x':''; }
  died(){ super.died(); this.F.hush(); }
  finish(){ super.finish(); $('#end .e3').innerHTML=`挨了 ${this.F.cnt.taken} 棍，接住 ${this.F.cnt.catch||0} 棍<br>塔前还在做，做好了还是这个网址`; store.set('done2',1); mark(2,9); }
  // 打到什么时候说什么
  once2(id,f){ if(this.dm||this.lines.has(id)) return; this.lines.add(id); f(); }
  line(k){ if(this.dm) return; const u=this.ui,K=a=>`<b>${u.key(a)}</b>`,N=this.cnt2||(this.cnt2={}),n=N[k]=(N[k]||0)+1; switch(k){ case 'pin': if(n<4) this.tip(K('dodge')+'　几根棍一起落，别站在中间',1.7); break; case 'held': if(n<4) this.tip(K('atk')+'　抡　　'+K('grab')+'　扔',2.6); break; case 'stuck': if(n<4) this.tip('棍子砸进地里了，'+K('atk')+'　打底下的',2.2); break; case 'heavy': if(n<4) this.tip('太沉，先打晃了再抽',1.7); break; case 'cast': if(n<3) this.tip(K('dodge')+'　上头那个跳下来了',1.2); break; case 'again': this.once2('again',()=>u.say('还来。',1.8,'魔')); break; } }
  tutorial(dt){ const F=this.F,P=F.P,u=this.ui,K=a=>`<b>${u.key(a)}</b>`,N=this.cnt2||(this.cnt2={}); if(this.tipT>0){ this.tipT-=dt; if(this.tipT<=0) u.tip(null); return; } if(this.stage>2||F.cut) return; const th=F.threat(), t=this.t-this.t0;
    if(th&&th!==this.th0){ this.th0=th; if(this.tut===0){ this.tut=1; this.tip(K('dodge')+'　重的那一声落棍，躲开',1.3); return; } if(!N.caught&&(N.ask||0)<4&&t>5&&this.t-(this.ak||0)>4){ N.ask=(N.ask||0)+1; this.ak=this.t; this.tip(K('grab')+'　棍子落下来那一下，抓住它',1.2); return; } } if(!th) this.th0=null;
    if(!P.item&&!N.held&&(N.near||0)<4&&t>8&&this.t-(this.nk||0)>5&&P.st==='free'&&!th&&!F.tw&&F.reachItem()){ N.near=(N.near||0)+1; this.nk=this.t; this.tip(K('grab')+'　拎起一个当兵器',1.7); return; } const fish=P.item&&F.fish&&F.wv>=2&&(N.fish||0)<3&&F.beat.src==='fish'&&P.p.z<4; const m=fish?2:0; if(m!==this.tm2){ if(this.tm2===2) N.fish=(N.fish||0)+1; this.tm2=m; u.tip(m===2?K('grab')+'　朝着木鱼扔':null); } }
  // 人塔跟着一盏灯，不然融进金墙里看不清
  towerLamp(dt,tw){ const O=this.W.over, l=this.twl||(this.twl={ p:V(),c:[1,.66,.38],i:0,d:10 }), C=this.C.position, k=O.indexOf(l); this.mk.classList.toggle('low',!!tw); if(this.story.on){ l.i=0; return; } l.i=damp(l.i,tw?46:0,tw?3:6,dt); if(tw) l.p.set(tw.p.x+(C.x-tw.p.x)*.34,4.3,tw.p.z+(C.z-tw.p.z)*.34); if(l.i>.6){ if(k<0) O.push(l); } else if(k>=0) O.splice(k,1); }
  // ---------- 循环 ----------
  step(dt){ this.t+=dt; const F=this.F,P=F.P,h=this.hero,u=this.ui,W=this.W,play=this.mode==='play'; U.fill.value=damp(U.fill.value,play?.15:.05,1.5,dt); h.u.rim.value=damp(h.u.rim.value,play?1.9:1,3,dt); const I=this.input.poll(); F.in=play&&!F.cut?I:this.demoStep(dt)||{ x:0,y:0,m:0 };
    if(this.story.on){ this.story.update(dt); F.dt=dt; F.fdt=dt; } else F.update(dt);
    this.waits(dt); if(play) this.tutorial(dt); const tw=F.tw; u.update(dt,P.hp,play&&tw?{ name:'叠罗汉',v:tw.hp/tw.max,open:tw.st==='stuck' }:null);
    if(!this.story.on){ const tg=play&&F.tgOn?F.tgt:this.focus&&play?this.focus():null; this.cam.follow(dt,P.p,tg,{ vel:P.v,free:!play,k:F.tw?.9:.5,dist:F.tw?0:innerHeight<560?5.1:5.7,far:F.tw?.9:.1,pit:F.tw?0:.07 }); W.he.value.set(P.p.x,P.p.y+1.15,P.p.z,play&&!this.cam.cine?1:0); W.focus=P.p; } else { W.he.value.w=0; HE.b.value.w=0; W.focus=null; }
    this.towerLamp(dt,play&&tw); h.hairStep(Math.max(F.dt,.0005),this.C.position); this.fx.update(F.fdt,this.C,F.hs>0?dt*.6:dt); W.update(F.dt,this.t,this.C.position); this.snd.listen(this.C); this.snd.slow=F.slow<1?.72:1; }
  look(p,l,f=50){ this.C.position.set(...p); this.C.fov=f; this.C.aspect=innerWidth/innerHeight; this.C.updateProjectionMatrix(); this.C.lookAt(...l); this.C.updateMatrixWorld(); }
};
