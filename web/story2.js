// 第二章的过场：进殿、照镜子、木鱼响；叠罗汉；壳里的小和尚；砸了镜子出去
import * as T from 'three';
import { V, clamp, mix, ss, damp } from './gfx.js';
import { W as WU } from './world.js';
import { GR } from './pipe.js';
import { CLIPS, STAND, CALM0 } from './hero.js';
import { Clip, OF } from './rig.js';
import { POSE, MAN, REST, THUMP } from './crew.js';
import { angd } from './fight.js';
const R=Math.random, rr=(a,b)=>a+(b-a)*R(), PI=Math.PI, arr=v=>[v.x,v.y,v.z];
// 抬手摸角根那圈红绳
CLIPS.feel=new Clip(CALM0,[[.5,{}],[1.7,{L:[.36,2.36,.16],le:[1,-.1,.2],lf:.25,lh:[-60,-10,0],n:[2,6,9],s:[10,-6,0]},'s'],[2.5,{L:[.30,2.40,.10],lf:.45,n:[4,8,11]},'s'],[3.6,{L:[.33,2.36,.14],lf:.3},'s'],[4.8,{L:[.62,1.35,.34],lf:.4,n:[8,0,0]},'s'],[5.8,CALM0,'s'],[99,{},'l']],{ len2:99 });
// 蹲下来，伸手接过馒头，揣进怀里
CLIPS.accept=new Clip(CALM0,[[.4,{}],[1.5,{h:[0,-.52,-.02],hr:[10,0,0],s:[26,0,0],n:[-6,0,0],R:[-.10,.92,.86],re:[-1,-.5,-.3],rf:.14,rh:[0,-90,24],L:[.40,.62,.42],le:[1,-.2,-.5],lf:.4,FL:[.30,.12,.34],FR:[-.30,.14,-.40],fr:[40,-10,0]},'s'],[2.3,{R:[-.06,.96,.98],rf:.10},'s'],[2.9,{rf:.42},'s'],[3.5,{},'l'],[4.7,{h:[0,-.50,-.04],s:[30,0,0],n:[14,0,0],R:[-.10,1.16,.46],rf:.55,rh:[0,-70,30]},'s'],[5.7,{R:[-.02,1.16,.26],rf:.6,rh:[0,-20,40]},'s'],[99,{},'l']],{ len2:99,ev:[[2.75,'take']] });
export class Tale{
  constructor(g){ this.g=g; this.on=false; this.shots=[]; this.i=-1; this.st=0; this.sp=0; const h=g.W.props; this.bun=g.W.put('mantou',0,-9,0,0,1,0,{ a:60 }); this.lampA={ p:V(),c:[.45,.66,1],i:0,d:20 }; }
  // ---------- 时间轴 ----------
  play(kind,shots){ this.kind=kind; this.shots=shots; this.on=true; this.i=-1; this.g.fx.clear(); return new Promise(r=>this.res=r); }
  prologue(){ return this.play('pro',this.pro()); } tower(){ return this.play('stk',this.stk()); } monk(){ return this.play('monk',this.mon()); } outro(){ return this.play('out',this.out()); }
  seek(i,t=0,dt=1/30){ this.go(i); while(this.st<t) this.g.step(dt); }
  go(i){ const o=this.shots[this.i]; if(o&&o.leave) o.leave(); this.i=i; this.st=0; this.sb=0; this.cu=0; const s=this.shots[i]; if(!s){ this.on=false; const h=this.g.hero.root,P=this.g.F.P; P.p.copy(h.position); P.yaw=h.rotation.y; const r=this.res; this.res=null; r&&r(); return; } this.g.ui.hush(); this.base(); s.enter&&s.enter(); this.g.cam.play(s.cam); if(s.shake) this.g.cam.cine.shake=s.shake; for(const x of this.g.hero.hair) x.fresh=true; }
  base(){ const g=this.g,h=g.hero,M=g.W.mirror; h.stop(.01); h.fade=1; h.bow=0; h.body.look=null; h.body.lookW=0; h.sh=0; h.crad=0; h.calm=1; h.root.visible=true; h.u.glow.value=.14; g.W.over.length=0; M.u.uR.value=0; GR.blur.value=0; this.sp=0; this.lp=undefined; g.W.lampK=1; g.S.environmentIntensity=1; g.W.car.material.uniforms.uH.value.set(0,30); }
  leave(){ this.on=false; this.base(); const g=this.g; g.hero.calm=0; GR.fade.value=1; g.ui.hush(); $t(false); this.off(); }
  quiet(t=.5){ if(this.mus) this.g.snd.fadeOut(this.mus,t); this.mus=null; }
  abort(){ this.quiet(); const o=this.shots[this.i]; if(this.on&&o&&o.leave) o.leave(); this.res=null; this.i=-1; this.on=false; }
  // 收拾过场里临时摆的东西
  off(){ const g=this.g,F=g.F; this.bunAt(null); if(g.W.doorK<1) g.W.setDoor(1); if(F.monk){ F.monk.root.visible=true; } }
  update(dt){ const g=this.g,h=g.hero; if(this.i<0) this.go(0); let s=this.shots[this.i]; if(!s) return; if(s.k) dt*=typeof s.k==='function'?s.k(this.st):s.k; this.dt=dt; this.st+=dt; if(this.st>=s.len){ this.go(this.i+1); s=this.shots[this.i]; if(!s) return; } const t=this.st; if(s.subs) while(this.sb<s.subs.length&&t>=s.subs[this.sb][0]){ const q=s.subs[this.sb++]; g.ui.show(q[1],q[2],q[3]||''); } if(s.cues) while(this.cu<s.cues.length&&t>=s.cues[this.cu][0]) s.cues[this.cu++][1](); s.tick&&s.tick(t,dt); g.F.stage2&&g.F.stage2(dt); g.ph.update(dt,false); h.update(dt,this.sp); for(const e of h.ev) this.ev(e,s); GR.fade.value=ss(0,s.fi??.5,t)*(1-ss(s.len-(s.fo??.5),s.len-.03,t)); g.cam.follow(dt,h.root.position,null,{}); }
  ev(e,s){ if(s.ev) s.ev(e); }
  hero(x,y,z,yaw){ const h=this.g.hero; h.root.position.set(x,y,z); h.root.rotation.y=yaw; }
  // 走路：步子声、扬一点灰
  walk(dt,v,yaw){ const g=this.g,h=g.hero; this.sp=v; const a=this.lp??h.ph; this.lp=h.ph; if(v>.2) for(const o of [0,.5]) if(((h.ph+o)%1)<((a+o)%1)) g.snd.step(v,0); }
  bunAt(p,yaw=0,s=1){ const m=new T.Matrix4(); if(p) m.compose(p,new T.Quaternion().setFromAxisAngle(V(0,1,0),yaw),V(s,s,s)); else m.makeScale(0,0,0); this.g.W.props.mat(this.bun.i,m); }
  // 镜子里照他：正面，稍微低一点
  reflect(dx=.35,y=2.02,d=2.9,ly=2.02,f=34){ const h=this.g.hero.root,s=Math.sin(h.rotation.y),c=Math.cos(h.rotation.y),p=h.position; this.g.W.mirror.shoot(this.g.hero,V(p.x+s*d+c*dx,p.y+y,p.z+c*d-s*dx),V(p.x,p.y+ly,p.z),f); }
  // 木鱼自己敲一下
  knock(v=1){ const g=this.g,F=g.F; F.tok(3,0); g.W.gust(.5*v); g.W.mirror.u.uW.value=1; const K=F.monk; if(K&&K.st==='fish'){ K.to(MAN.beat1,.001); K.then(MAN.beat0,.5,'s',.12); } }
  // ---------- 进殿 ----------
  pro(){ const g=this.g,h=g.hero,W=g.W,F=g.F,sn=g.snd,L=F.men, lamp=this.lampA;
    return [
    { // 一 殿门推开，雪光把他照成一个黑影子
      len:8.0, fi:1.4, fo:.10, cam:[{ t:0,p:[1.15,.52,2.6],l:[.0,1.75,15],f:44 },{ t:8,p:[.95,.60,4.2],l:[0,1.85,15],f:41 }], subs:[[3.0,'殿里没有人。',2.6]],
      cues:[[1.0,()=>sn.play('doorA',.9,1)],[6.75,()=>{ sn.play('doorB',1,1); }],[7.05,()=>{ g.cam.shake(.7); W.gust(1,0,-1); g.fx.puffs(V(0,.4,14),16,.9,2.6,null,.6,2); }]],
      enter:()=>{ F.setup(1); F.monk.inn.visible=false; F.hideHam(); W.setDoor(1); this.hz=18.2; this.hero(0,0,this.hz,PI); W.over.push(lamp); lamp.p.set(0,2.6,14.9); lamp.i=0; W.lampK=.16; g.S.environmentIntensity=.30; sn.music({ wind:1,drone:.35 },1); h.u.glow.value=.6; },
      tick:(t,dt)=>{ const k=t<6.6?1-ss(1.0,2.9,t):ss(6.75,7.08,t); W.setDoor(k); lamp.i=95*(1-k); const v=1.55*ss(2.5,2.9,t); this.hz-=v*dt; this.hero(0,0,this.hz,PI); W.car.material.uniforms.uH.value.set(0,this.hz); this.walk(dt,v); } },
    { // 二 两排铜人，尽头一面大镜子
      len:7.4, fi:.10, cam:[{ t:0,p:[1.25,.92,13.4],l:[-.35,2.35,-4],f:46 },{ t:7.4,p:[.95,1.05,8.2],l:[-.15,2.55,-8],f:43 }], subs:[[.7,'只有十八个铜的。',2.7],[4.3,'尽头挂着一面镜子。',2.6]],
      enter:()=>{ this.hz=10.2; sn.music({ wind:.45,drone:.55 },1); }, tick:(t,dt)=>{ const v=1.02; this.hz-=v*dt; this.hero(0,0,this.hz,PI); this.walk(dt,v); } },
    { // 三 镜子里的他：角又长了，角根上一圈红绳
      len:8.6, cam:[{ t:0,p:[.62,3.02,-16.6],l:[.02,3.46,-22.3],f:41 },{ t:8.6,p:[.22,3.30,-18.6],l:[0,3.52,-22.3],f:36 }], subs:[[1.0,'角又长了。',2.4],[4.7,'她还认得出你吗。',3.0]],
      enter:()=>{ this.hero(0,0,3.4,PI); h.play('feel'); h.ct=0; h.u.glow.value=.75; W.mirror.u.uR.value=1.15; sn.music({ wind:.3,drone:.75 },1); },
      tick:(t,dt)=>{ W.mirror.u.uR.value=1.15*ss(.2,1.6,t); this.rf=!this.rf; if(this.rf||g.snap) this.reflect(mix(.42,.30,t/8.6),1.95,mix(3.3,2.75,ss(0,8,t)),2.02,32); } },
    { // 四 木鱼响了：敲木鱼的，十八个头一齐拧过来，十八根棍一齐顿地
      len:8.9, fo:.35, cam:[{ t:0,p:[-2.55,1.78,-16.2],l:[-3.15,1.92,-20.2],f:38 },{ t:1.95,p:[-2.62,1.80,-16.5],l:[-3.10,1.92,-20.2],f:37 },{ t:2.0,cut:true,p:[0,1.50,1.2],l:[0,1.95,-22],f:36 },{ t:4.3,p:[0,1.50,.5],l:[0,1.95,-22],f:33 },{ t:4.35,cut:true,p:[1.15,.62,8.4],l:[-.2,2.1,-6],f:49 },{ t:8.9,p:[.95,.72,7.2],l:[-.2,2.2,-6],f:45 }],
      cues:[[.55,()=>{ const K=F.monk; K.to(MAN.beat1,.12,'i'); }],[.68,()=>this.knock()],[2.95,()=>{ this.knock(); for(const m of L){ m.gaze(0,1.2); m.eye=1; m.mv=true; } sn.play('heads',1,1); }],[4.95,()=>{ for(const m of L){ m.to(THUMP,.30,'o'); m.then(REST,.10,'i'); } }],[5.36,()=>{ this.knock(); sn.play('thump18',1,1); sn.music({ wind:.2,drone:.4,chant:.42 },.3); g.cam.shake(.9); W.gust(1); for(const m of L){ g.fx.puffs(m.tip(0,V()).setY(.06),2,.3,1.3,null,.5,1); } }],[5.75,()=>{ $t(true); sn.once('gong',.75); }],[8.35,()=>$t(false)]],
      enter:()=>{ this.nw=false; this.hero(0,0,3.4,PI); F.monkSet('fish'); for(const m of L){ m.set(REST); m.gaze(0,0,0); m.hy=0; m.eye=0; m.u.uEy.value=0; } sn.music({ wind:.2,drone:.4 },.4); },
      tick:(t,dt)=>{ const q=t>2&&t<4.35; if(q!==this.nw){ this.nw=q; W.over.length=0; if(q) W.over.push({ p:V(0,2.7,-3.5),c:[1,.60,.28],i:26,d:16 }); for(const m of L){ m.pos.x=q?Math.sign(m.home.x)*2.35:m.home.x; if(q){ m.hy=0; m.gaze(0,1.2,t<2.9?0:1); } m.mv=true; } } for(const m of L) m.update(dt); F.monk.update(dt); F.hammer(); } }
    ]; }
  // ---------- 叠罗汉 ----------
  stk(){ const g=this.g,h=g.hero,W=g.W,F=g.F,sn=g.snd,O=F.order().slice(12).map(i=>F.men[i]);
    return [
    { // 一 换了大鼓
      len:2.7, fi:.35, fo:.03, cam:[{ t:0,p:[1.02,2.10,-17.25],l:[2.95,1.98,-20.2],f:49 },{ t:2.7,p:[1.22,2.02,-17.45],l:[3.0,2.0,-20.2],f:46 }],
      cues:[[1.25,()=>F.monk.to(MAN.beat1,.13,'i')],[1.40,()=>{ const K=F.monk; sn.play('dagu',1.1,1); g.cam.shake(.5); W.gust(.8); K.to(MAN.beat1,.001); K.then(MAN.beat0,.4,'s',.08); }],[2.05,()=>F.monk.to(MAN.beat1,.13,'i')],[2.20,()=>{ const K=F.monk; sn.play('dagu',1.1,1); g.cam.shake(.6); W.gust(.8); K.to(MAN.beat1,.001); K.then(MAN.beat0,.4,'s',.08); }]],
      enter:()=>{ F.monkSet('drum'); F.fish=false; W.lift(1.45); this.hero(0,0,1.6,PI); h.calm=0; for(const m of O) if(m.st==='rest'){ m.gaze(0,1); m.eye=1; } }, tick:(t,dt)=>{ F.monk.update(dt); F.hammer(); for(const m of O) m.update(dt); } },
    { // 二 鼓一响跳一层：贴着地往上看
      len:9.0, fi:.03, fo:.03, cam:[{ t:0,p:[2.55,.42,-4.9],l:[-.35,1.25,-9.6],f:52 },{ t:2.2,p:[2.35,.40,-5.1],l:[-.1,1.9,-9.5],f:54 },{ t:4.2,p:[2.15,.38,-5.3],l:[0,3.0,-9.45],f:60 }],
      enter:()=>{ this.hero(0,0,1.6,PI); h.calm=0; F.wv=4; F.phase=3; F.cut=true; F.show=true; F.P.p.set(0,0,1.6); const B=F.beat; Object.assign(B,{ on:true,T:.64,t:0,n:3,src:'drum',sc:true }); O.forEach((m,i)=>{ m.st='ring'; m.stun=0; m.hyT=0; m.eye=1; const s=i&1?1:-1; m.pos.set(s*(2.0+.7*(i>>1)),0,-8.2-1.3*(i>>1)); m.yaw=0; m.md=0; }); F.form(O); F.fm.c.set(0,0,-9.4); F.fm.yaw=0; F.fm.L.forEach(e=>{ e.tx=e.x*.884; e.tz=-9.4; }); this.done=0; W.over.push({ p:V(1.2,2.6,-6.2),c:[1,.58,.26],i:34,d:15 }); },
      tick:(t,dt)=>{ F.beatRun(dt); if(F.tw&&!this.done){ this.done=t; g.cam.shake(.8); W.gust(1); } if(this.done&&t>this.done+.30) this.st=99; } },
    { // 三 他站在底下，抬头看
      len:2.7, fi:.03, fo:.10, cam:[{ t:0,p:[2.45,.55,9.2],l:[.35,2.62,-9.4],f:23 },{ t:2.7,p:[2.25,.60,8.6],l:[.35,2.62,-9.4],f:23 }],
      cues:[[.55,()=>{ for(const e of F.tw.L){ if(e.l) e.m.to(POSE.chop2,.30,'o'); else e.m.to(POSE.baseLow0,.3,'o'); } }],[.98,()=>{ sn.play('thump18',.9,.8); g.cam.shake(.9); W.gust(1.1); for(const e of F.tw.L) e.m.to(e.l?POSE.up:POSE.base,.09,'i'); for(const x of [-1.3,-.4,.5,1.3]) g.fx.puffs(V(x,.06,-8.7),2,.4,1.9,null,.5,1.2); }]],
      enter:()=>{ F.beat.on=false; h.calm=.0; h.u.glow.value=.5; if(!F.tw) F.raise(O); W.over.push({ p:V(1.6,3.6,-5.6),c:[1,.58,.26],i:62,d:16 }); }, tick:(t,dt)=>{ F.beatRun(dt); } }
    ]; }
  // ---------- 壳里的小和尚 ----------
  mon(){ const g=this.g,h=g.hero,W=g.W,F=g.F,sn=g.snd,m=this.lad=F.lastM||F.men[17], MX=-3.55,MZ=-1.95,HX=-2.05,HZ=-1.15, yw=Math.atan2(MX-HX,MZ-HZ), D=V(Math.sin(yw),0,Math.cos(yw)), S=V(D.z,0,-D.x), at=(d,s,y)=>[HX+D.x*d+S.x*s,y,HZ+D.z*d+S.z*s], lit=(d,s,y,c,i,r=7)=>W.over.push({ p:V(...at(d,s,y)),c,i,d:r });
    // 壳里是个半大孩子：个头小一号，头显得大
    const lad=p=>{ m.st='out'; m.sg=9; m.pos.set(MX,0,MZ); m.rq=null; m.yaw=yw+PI; m.mesh.visible=false; m.inn.visible=true; m.root.visible=true; m.has=false; m.root.scale.setScalar(.88); m.sk.b.head.scale.setScalar(1.17); m.set(p); }, tick=(t,dt)=>m.update(dt), D1=1.70, stand=(d=0)=>this.hero(HX+D.x*d,0,HZ+D.z*d,yw);
    // 他身边一地碎铜
    const strew=()=>{ g.ph.sweep(HX,HZ,3.4); m.update(.001); m.u.uBk.value=0; for(let r=0;r<18;r++) m.shed(r,V(rr(-1,1),0,rr(-1,1)).normalize(),1.1,g.ph,null); for(let i=0;i<50;i++) g.ph.update(1/30,false); };
    return [
    { // 一 最后一个壳里，是个半大孩子
      len:3.5, fi:.9, fo:.03, cam:[{ t:0,p:at(.30,-.34,2.30),l:at(1.70,.02,.58),f:43 },{ t:3.5,p:at(.42,-.28,2.12),l:at(1.72,.02,.62),f:39 }], subs:[[.9,'最后一个，还是个半大孩子。',2.5]],
      enter:()=>{ F.beat.on=false; F.monk.root.visible=false; F.hideHam(); lad(MAN.look); strew(); lad(MAN.look); stand(); h.calm=.35; h.u.glow.value=.8; W.lampK=.7; lit(.6,-1.0,2.4,[.55,.72,1],9); sn.music({ wind:.35,drone:.5 },1); }, tick:(t,dt)=>{ if(t>2.2&&m.b===MAN.look) m.to(MAN.cower,.3,'o'); tick(t,dt); } },
    { // 二 他从底下往上看
      len:3.3, fi:.03, cam:[{ t:0,p:at(2.42,.60,.50),l:at(.05,.04,1.66),f:45 },{ t:3.3,p:at(2.28,.60,.47),l:at(.05,.04,1.70),f:42 }], cues:[[.5,()=>sn.once('heart',.8)],[1.5,()=>sn.once('heart',1)],[2.4,()=>sn.once('heart',1.1)]],
      enter:()=>{ lad(MAN.cower); stand(); h.calm=.6; h.u.glow.value=1; W.lampK=.45; lit(1.0,.7,.35,[1,.36,.12],7,5); lit(-1.6,-.9,2.6,[.40,.58,1],26,7); }, tick:(t,dt)=>{ h.bow=mix(4,16,ss(.3,3,t)); tick(t,dt); } },
    { // 三 饿：和那天夜里窗纸上一样的姿势
      len:7.0, fo:.05, cam:[{ t:0,p:at(.75,-3.55,.95),l:at(.95,0,.86),f:35 },{ t:4.6,p:at(.90,-2.95,.90),l:at(1.05,0,.84),f:32 },{ t:7.0,p:at(.85,-3.05,.92),l:at(.8,0,.92),f:33 }], subs:[[2.0,'饿。',1.8]],
      cues:[[.6,()=>sn.once('heart',.9)],[1.5,()=>sn.once('heart',1.1)],[2.0,()=>sn.play('belly',1,1)],[2.4,()=>sn.once('heart',1.2)],[3.1,()=>sn.once('heart',1.35)],[3.7,()=>sn.once('heart',1.5)],[4.2,()=>sn.once('heart',1.6)]],
      ev:e=>{ if(e==='startle'){ g.cam.shake(.5); sn.fx('cloth',.6,1.2); sn.voice('eff',.4); m.to(MAN.cower,.2,'o'); } },
      enter:()=>{ lad(MAN.look); stand(D1-1.62); h.calm=0; h.play('loom',.94); h.ct=0; h.u.glow.value=.95; W.lampK=.35; h.body.look=V(0,.80,1.66); lit(1.9,-1.2,1.5,[.50,.68,1],7,6); sn.music({ drone:.9,wind:.1 },.6); }, tick:(t,dt)=>{ h.sh=h.ct>3.3&&h.ct<4.6?.012:0; h.body.lookW=ss(.3,1.6,h.ct)*(1-ss(4.62,4.9,h.ct))*.9; tick(t,dt); } },
    { // 四 你不吃我？
      len:3.4, fo:.03, cam:[{ t:0,p:at(.62,-.46,1.02),l:at(1.74,.03,.70),f:37 },{ t:3.4,p:at(.72,-.42,.98),l:at(1.74,.03,.72),f:34 }], subs:[[.7,'你……不吃我？',2.3,'小和尚']],
      enter:()=>{ lad(MAN.cower); stand(-.35); h.calm=.8; h.u.glow.value=.3; W.lampK=.8; lit(.5,-1.1,1.9,[.55,.72,1],6); lit(.9,.9,.9,[1,.52,.22],3,5); sn.music({ wind:.3,drone:.3 },1); }, tick:(t,dt)=>{ if(t>.35&&m.b===MAN.cower) m.to(MAN.look,.7,'s'); tick(t,dt); } },
    { // 五 不饿。肚子可不这么说
      len:4.3, fo:.03, cam:[{ t:0,p:at(1.35,-.72,.80),l:at(-.28,.02,.98),f:41 },{ t:4.3,p:at(1.25,-.66,.82),l:at(-.28,.02,1.0),f:38 }], subs:[[.7,'不饿。',1.7,'魔']], cues:[[2.6,()=>sn.play('belly',1.15,.92)]],
      enter:()=>{ lad(MAN.look); stand(-.30); h.play('loom'); h.ct=6.5; h.u.glow.value=.35; W.lampK=.75; lit(1.0,-1.1,.9,[1,.50,.20],7,6); lit(-1.4,1.0,2.3,[.42,.60,1],18,6); }, tick:(t,dt)=>{ h.bow=mix(0,-30,ss(.2,.7,t)*(1-ss(2.6,2.85,t)))+14*ss(2.7,3.0,t); tick(t,dt); } },
    { // 六 从怀里摸出一个馒头
      len:3.9, fo:.03, cam:[{ t:0,p:at(.42,-.72,1.28),l:at(1.64,.03,.84),f:37 },{ t:3.9,p:at(.52,-.64,1.24),l:at(1.62,.03,.86),f:33 }], subs:[[2.2,'凉的。',1.5,'小和尚']], cues:[[.35,()=>{ m.to(MAN.tuck,.5,'s'); sn.fx('cloth',.4); }],[1.35,()=>{ m.to(MAN.give,.6,'s'); this.bunOn=1; }]],
      enter:()=>{ this.mus=sn.once('lullB',.52); lad(MAN.kneel); this.bunOn=0; stand(-.35); h.calm=1; h.u.glow.value=.25; W.lampK=.85; lit(.5,-1.1,1.7,[.60,.74,1],5); lit(1.0,.9,1.0,[1,.54,.24],4,5); }, tick:(t,dt)=>{ tick(t,dt); this.bunHold(m); } },
    { // 七 留给她。
      len:7.6, cam:[{ t:0,p:at(.92,-2.75,1.05),l:at(.92,0,.92),f:31 },{ t:3.4,p:at(.82,-2.45,1.05),l:at(.86,0,.95),f:29 },{ t:7.6,p:at(.55,-2.35,1.15),l:at(.52,0,1.06),f:30 }], subs:[[4.8,'留给她。',2.2,'魔']],
      ev:e=>{ if(e==='take'){ this.bunOn=2; m.to(MAN.kneel,.7,'s'); sn.fx('cloth',.4,1.1); } },
      enter:()=>{ lad(MAN.give); this.bunOn=1; stand(.16); h.calm=1; h.play('accept'); h.ct=.35; h.u.glow.value=.2; W.lampK=.9; lit(1.2,-1.8,1.9,[1,.58,.28],7,7); lit(-.9,1.2,2.2,[.42,.60,1],14,6); }, tick:(t,dt)=>{ tick(t,dt); if(this.bunOn===2){ h.root.updateMatrixWorld(true); const p=h.handPos(V(),'R'); p.y+=.055; p.addScaledVector(D,.105); this.bunAt(h.ct>5.5?null:p,yw,1.15); } else this.bunHold(m); } },
    { // 八 塔里。天亮就封。镜子后头。
      len:6.6, cam:[{ t:0,p:at(.36,-.78,1.35),l:at(1.70,.06,.86),f:37 },{ t:3.3,p:at(.44,-.72,1.32),l:at(1.70,.06,.88),f:34 },{ t:3.35,cut:true,p:[-2.3,1.75,-9.5],l:[.1,3.1,-22.3],f:36 },{ t:6.6,p:[-1.9,1.85,-11.0],l:[.1,3.3,-22.3],f:33 }], subs:[[.4,'你闺女在塔里。天一亮就封。',2.9,'小和尚'],[3.7,'镜子后头有路。',2.4,'小和尚']],
      cues:[[2.1,()=>m.to(MAN.point,.45,'s')]],
      enter:()=>{ lad(MAN.kneel); stand(-.35); h.calm=1; h.u.glow.value=.3; W.lampK=1; lit(.5,-1.1,1.8,[.60,.74,1],5); lit(1.0,.9,1.1,[1,.54,.24],4,5); }, tick },
    { // 九 梁要断了，和尚们往雪地里跑
      len:5.4, fo:.35, cam:[{ t:0,p:[-1.7,1.05,-3.6],l:[.15,1.75,15],f:42 },{ t:5.4,p:[-1.4,1.15,-1.6],l:[.1,1.85,15],f:39 }],
      cues:[[.15,()=>{ sn.play('crackbeam',1,1); g.cam.shake(.5); this.rain(14); }],[1.6,()=>{ sn.play('crackbeam',.9,.85); g.cam.shake(.35); this.rain(10); }],[3.4,()=>{ g.cam.shake(.3); this.rain(10); }]],
      enter:()=>{ this.quiet(1.4); W.setDoor(0); W.over.push(this.lampA); this.lampA.p.set(0,2.6,14.9); this.lampA.i=95; this.hero(-6.5,0,-10,0); h.root.visible=false; F.men.forEach((q,i)=>{ q.st='out'; q.sg=9; q.mesh.visible=false; q.inn.visible=true; q.root.visible=true; q.has=false; q.rq=null; q.eye=0; q.pos.set((i%3-1)*1.25+rr(-.3,.3),0,12.5-i*.95+rr(-.3,.3)); q.yaw=0; q.leg=i&1; q.live=true; q.set(i&1?MAN.run1:MAN.run2); }); sn.play('steps18',.8,1); sn.music({ wind:1,drone:.5 },.8); },
      tick:(t,dt)=>{ F.men.forEach((q,i)=>{ const v=3.0+(i*7%5)*.12; q.pos.z+=v*dt; q.pos.x+=(clamp(q.pos.x,-1.5,1.5)-q.pos.x)*dt; if(!q.busy()){ q.leg^=1; q.to(q.leg?MAN.run1:MAN.run2,.21,'s'); } if(q.pos.z>15.6) q.root.visible=false; q.update(dt); }); }, leave:()=>{ h.root.visible=true; for(const q of F.men){ q.root.visible=false; q.live=false; } } }
    ]; }
  // 馒头捧在小和尚手里
  bunHold(m){ if(!this.bunOn){ this.bunAt(null); return; } const p=m.point('handL',0,0,0,V()).lerp(m.point('handR',0,0,0,V()),.5); p.y+=.05; p.x+=Math.sin(m.yaw)*.075; p.z+=Math.cos(m.yaw)*.075; this.bunAt(p,m.yaw,1.15); }
  // 梁上往下掉灰
  rain(n){ const g=this.g; for(let i=0;i<n;i++) g.fx.dust.puff(rr(-6,6),rr(5.4,6.6),rr(-14,12),0,-1.2,0,.35,1.2,2.2,.5); g.fx.chips(V(rr(-3,3),6.2,rr(-6,8)),V(0,-1,0),24,2,[[.30,.05,.03],[.24,.18,.12],[.20,.18,.16]],.09); }
  // ---------- 砸了镜子 ----------
  out(){ const g=this.g,h=g.hero,W=g.W,sn=g.snd,F=g.F,M=W.mirror,lamp=this.lampA;
    return [
    { // 一 镜子里的他先碎
      len:2.5, fi:.02, fo:.05, k:t=>t<.35?.55:.42, cam:[{ t:0,p:[3.1,3.35,-18.3],l:[-.05,3.35,-21.9],f:44 },{ t:2.5,p:[2.6,3.15,-17.6],l:[-.1,3.30,-22.0],f:46 }],
      enter:()=>{ W.out.visible=true; h.calm=0; h.play('leap',1); h.ct=.52; this.hero(0,1.45,-21.05,PI); M.u.uMo.value=1; if(!M.broken) M.smash(); M.u.uB.value=.03; W.over.push(lamp); lamp.p.set(0,3.6,-22.9); lamp.i=120; h.u.glow.value=.8; g.S.fog.density=.004; sn.music({ wind:1,drone:.4 },1); this.sn=0; },
      tick:(t,dt)=>{ this.hero(0,mix(2.2,1.37,ss(.12,.75,t)),-21.05,PI); lamp.i=mix(150,60,ss(0,1.5,t)); this.flurry(dt,40); } },
    { // 二 墙上一个圆洞，洞外雪夜，塔顶亮着一扇窗
      len:7.2, cam:[{ t:0,p:[-1.25,2.05,-15.2],l:[.30,3.55,-24],f:38 },{ t:7.2,p:[-.85,2.35,-17.0],l:[.55,3.85,-26],f:35 }], subs:[[1.6,'塔顶上，亮着一扇窗。',3.4]],
      enter:()=>{ this.mus=sn.once('choir',.5); W.out.visible=true; M.m.visible=false; this.hero(.52,2.06,-22.35,PI); h.calm=1; h.u.glow.value=.12; W.over.push(lamp); lamp.p.set(0,4.2,-24.5); lamp.i=70; W.lampK=.4; g.S.fog.density=.004; }, tick:(t,dt)=>{ this.flurry(dt,16); } },
    { // 三 他跳出去，殿在身后塌
      len:6.6, fi:.05, fo:1.6, cam:[{ t:0,p:[.9,1.55,-10.5],l:[0,3.3,-22.4],f:42 },{ t:1.2,p:[.9,1.55,-10.0],l:[0,3.3,-22.4],f:42 },{ t:3.0,p:[.8,1.75,-8.2],l:[0,3.3,-22.4],f:44 },{ t:6.6,p:[.6,2.35,-5.2],l:[0,3.35,-22.4],f:48 }],
      cues:[[.30,()=>sn.play('crackbeam',1,.9)],[.75,()=>{ WU.fall.value=1; WU.ft.value=0; sn.play('collapse',1.1,1); g.cam.shake(1.2); }],[2.35,()=>{ for(const q of W.sh) q.castShadow=false; W.moon.intensity=2.7; W.wheels(false); g.fx.sharp.push(g.fx.snow); }],[2.1,()=>g.cam.shake(1.3)],[3.2,()=>g.cam.shake(1)]],
      enter:()=>{ W.out.visible=true; M.m.visible=false; this.jz=-22.35; this.da=0; this.hero(.30,2.04,this.jz,PI); h.calm=.6; W.over.push(lamp); lamp.p.set(0,4.2,-24.5); lamp.i=70; W.lampK=.8; g.S.fog.density=.004; WU.fall.value=0; WU.ft.value=0; },
      tick:(t,dt)=>{ const u=clamp(t-.25,0,1.1); if(t>1.3&&h.root.visible) for(const x of h.hair) x.m.visible=false; this.hero(.30,2.04+1.3*u-4.9*u*u*.8,this.jz-2.6*u,PI); h.root.visible=t<1.3; if(WU.fall.value){ WU.ft.value+=dt; const f=WU.ft.value; if(f<2.4) this.da+=dt*34; while(this.da>1){ this.da--; g.fx.dust.puff(rr(-8,8),rr(.1,2.4),rr(-19,-6),rr(-.6,.6),rr(.2,1.1),rr(.2,1.2),rr(.6,1.2),1.6,rr(1.2,2.0),.5); } this.flurry(dt,f>1.4?46:10); W.lampK=Math.max(0,.8-f*.5); WU.lamp.value=Math.max(.05,1-f*.35); for(const c of W.stands||[]) if(f>1.1&&c.up&&R()<dt*2) c.c.set(false); } }, leave:()=>{ for(const q of W.sh) q.castShadow=true; W.moon.intensity=5.2; W.wheels(true); g.fx.sharp=g.fx.sharp.filter(x=>x!==g.fx.snow); h.root.visible=true; for(const x of h.hair) x.m.visible=true; } }
    ]; }
  // 雪从洞里灌进来
  flurry(dt,n){ const g=this.g; this.fl=(this.fl||0)+dt*n; while(this.fl>1){ this.fl--; const a=rr(0,6.28),r=Math.sqrt(R())*1.4; g.fx.dust.puff(Math.cos(a)*r,3.55+Math.sin(a)*r,-22.6,rr(-.5,.5),rr(-.6,.3),rr(1.5,4.2),rr(.10,.30),.9,rr(.7,1.4),.35,[.62,.80,1.25]); } }
}
const $t=v=>document.querySelector('#title').classList.toggle('on',v);
