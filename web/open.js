// 大世界：载入、流程、主循环
import * as T from 'three';
import { V, clamp, mix, ss, damp, tex, U, HE, twoIndex, at, pack } from './gfx.js';
import { Sky, patch, NEAR, FAR, noiseTex, SKY, UW } from './sky.js';
import { Land, O as OR } from './land.js';
import { Wild } from './wild.js';
import { Flora } from './flora.js';
import { Grass } from './grass.js';
import { Trek } from './trek.js';
import { Sites } from './site.js';
import { Pipe, GR } from './pipe.js';
import { FX } from './fx.js';
import { Hero } from './hero.js';
import { Phys, loadPhys } from './phys.js';
import { Cam } from './cam.js';
import { Snd } from './snd.js';
import { UI, Input } from './ui.js';
import { O, SET, store } from './opt.js';
// 远处的深度换了算法，环境光遮蔽里认天空的那句也要跟着换
const deep=ao=>{ const fix=()=>{ for(const q of [ao.effectShaderQuad?.material,ao.poissonBlurQuad?.material,ao.effectCompositerQuad?.material,ao.depthDownsampleQuad?.material,ao.standardDenoiseMaterial,ao.standardCompositerMaterial]) if(q&&!q.dp9){ q.dp9=true; q.fragmentShader=q.fragmentShader.replace(/depth == 1\.0/g,'depth >= .9'); q.needsUpdate=true; } }; for(const k of ['configureAOPass','configureDenoisePass','configureEffectCompositer','configureHalfResTargets']){ const f=ao[k].bind(ao); ao[k]=(...a)=>{ f(...a); fix(); }; } fix(); };
// 出生的地方（世界坐标，米）和朝向
export const BIRTH=[-10390,-191480,2.4];
export const make=(Game,{ $,B,TEST })=>class Game3 extends Game{
  get no(){ return 3; }
  async load(){ patch(this.low); const canvas=this.base(NEAR,FAR), {R,S,C}=this, b='./assets/', lo=!O.geo, lp=this.low, nz=noiseTex(256); this.sky=new Sky(R,S,{ low:lp,nz }); const land=this.land=new Land({ S,low:lp,nz,...(lp?{ K:1.5,leaf:32,cap:860 }:{ K:1.9,leaf:32,cap:1400 }) }); land.cap=Math.min(land.cap,R.capabilities.maxArrayTextureLayers||R.getContext().getParameter(35071)||256);
    const [HA,P,prc,prn,pro,puff,crack,RP]=await Promise.all([Hero.load(b),pack(b+'props'),tex(b+'props_c.webp',true),tex(b+'props_n.webp'),tex(b+'props_o.webp'),tex(b+'puff.webp'),tex(b+'crack.webp'),loadPhys(),land.init().then(()=>Promise.all([(this.flora=new Flora({ S,land,low:lp,nz })).load(),(this.sites=new Sites({ S,land,low:lp,nz })).load()]))]); this.flora.plant=(i,j)=>this.sites.trees(i,j); land.u.uWa.value.x=this.flora.R[2]; this.grass=new Grass({ S,land,low:lp });
    this.fx=new FX({ puff,crack },S,lp); this.pipe=new Pipe(R,S,C,this.fx,lp); deep(this.pipe.ao); const W=this.W=new Wild({ P,prc,prn,pro },R,S,land,{ low:lp }); this.sites.Wd=W; this.hero=new Hero(HA,{ hat:W.solo('hat',.75),low:lo }); this.hero.addTo(S); twoIndex(this.hero.sk.mesh); this.cam=new Cam(C); this.ph=new Phys(RP,{ cap:lp?90:180,walls(){} }); this.ui=new UI(); this.st=[];
    const F=this.F=new Trek({ S,C,W,land,fx:this.fx,ph:this.ph,hero:this.hero,crew:{ L:[] },cam:this.cam,snd:this.snd,ui:this.ui,say:k=>this.line(k),vib:ms=>this.vib(ms) }); F.gl0=.10; F.flora=this.flora; F.sites=this.sites; F.solid=(p,r)=>this.sites.solid(p,r); F.onDie=()=>this.died(); F.onEv=()=>{};
    this.story={ on:false,leave(){},abort(){} }; this.input=new Input(canvas,this.ui,{ active:()=>this.mode==='play'&&!this.paused,press:a=>F.press(a),look:(x,y)=>{ if(this.mode==='play'&&!F.cut) this.cam.look(x,y); },pause:()=>this.pause(),any:()=>this.any() });
    this.hr=10; this.day=.012; F.setup(); await this.go(BIRTH[0],BIRTH[1],BIRTH[2],9000); if(TEST&&location.hash.includes('cam')){ globalThis.ready=true; this.light(); this.size(); GR.fade.value=1; return; } this.up(); }
  light(){ this.pipe.light(O.l); this.W.light(O.l); }
  // 到一个地方：挪原点，等脚下和眼前的地长出来
  async go(X,Z,yaw=0,wait=4000){ const F=this.F,L=this.land; const ox=OR.x,oz=OR.z; OR.x=Math.round(X/1024)*1024; OR.z=Math.round(Z/1024)*1024; if(this.fx) this.fx.shift(ox-OR.x,oz-OR.z); await L.core.want(L.core.need(X-300,Z-300,X+300,Z+300)); F.place2(X-OR.x,Z-OR.z,yaw); for(const h of this.hero.hair) h.fresh=true; this.cam.yaw=yaw; this.cam.wp=.13; this.cam.roam(.016,F.P.p,null,{ gy:(a,b)=>F.gy(a,b),v:F.P.v,k:0,snap:1 }); this.air(true); this.F.feel(); if(this.fx) this.fx.snow.u.am.value=this.F.zn===0?.75:0; await this.fill(wait); }
  async fill(ms,at){ const t=performance.now(),L=this.land,Fl=this.flora; for(let n=0;performance.now()-t<ms;n++){ L.update(this.C,40); this.town(.016,at||this.F.P.p,4); Fl.update(this.C,.016,at||this.F.P.p,null,60); if(L.idle&&Fl.full&&this.sites.full&&n>3) return true; await new Promise(r=>setTimeout(r,4)); } return false; }
  // 天色跟着时辰和所在的方位走
  air(force){ const K=this.sky,p=this.F.P.p,X=p.x+OR.x,Z=p.z+OR.z,i=this.land.at(p.x,p.z),zn=i[7]|0; this.zn=zn; K.set(this.hr,this.C,zn,this.C.position.y,X,Z); K.meru(X,Z,zn); const s=i[9]>.45||zn===0?[.78,.84,.95]:zn===3?[.62,.46,.30]:[.22,.26,.14]; const g=this.gnd||(this.gnd=[...s]); for(let j=0;j<3;j++) g[j]=force?s[j]:damp(g[j],s[j],1.5,this.dtl||.016); K.light(p,g); K.env(force); UW.uT.value=this.t; const dk=1-clamp((K.o.am-.3)/.55); this.dark=dk; this.W.night=mix(.25,1,dk); }
  town(dt,p,budget=1){ this.sites.update(this.C,dt,p,{ night:this.dark||0,hr:this.sky.t??12,wi:this.flora.wi,budget,hb:this.sky.hb }); }
  recenter(){ const p=this.F.P.p; if(Math.abs(p.x)<760&&Math.abs(p.z)<760) return; const x=-Math.round(p.x/1024)*1024,z=-Math.round(p.z/1024)*1024; if(!x&&!z) return; OR.x-=x; OR.z-=z; this.F.shift(x,z); this.fx.shift(x,z); this.cam.shift(x,z); this.W.shift(x,z); this.onShift?.(x,z); this.shifts=(this.shifts||0)+1; }
  rest(){ const h=this.hero; h.hat.visible=false; h.setHorn(.42); h.cape.hide('cape'); this.F.calm=true; h.calm=1; this.sht=null; this.cam.stopCine(); this.cam.bl=0; }
  get shots(){ const p=this.F.P.p,y=this.F.P.yaw,q=(f,r,u)=>{ const x=p.x+Math.sin(y)*f-Math.cos(y)*r,z=p.z+Math.cos(y)*f+Math.sin(y)*r; return [x,Math.max(p.y+u,this.F.gy(x,z)+.5),z]; }; return { title:[{ p:q(-5.4,1.6,1.7),l:q(14,-1.5,2.4),f:50,x:.10,y:.03 },{ p:q(-6.2,.8,2.0),l:q(14,-1.5,2.6),f:48 }],home:[{ p:q(3.4,2.2,1.6),l:q(0,.3,1.6),f:42,x:.17,y:.12 },{ p:q(3.6,1.4,1.9),l:q(0,.3,1.6),f:40 }],set:[{ p:q(-6,2.6,2.2),l:q(10,-2,2.2),f:50,x:.27,y:.2 },{ p:q(-6.6,1.8,2.0),l:q(10,-2,2.2),f:50 }],how:[{ p:q(4.6,2.0,1.6),l:q(0,.2,1.4),f:46,x:.26,y:.3 },{ p:q(4.9,1.2,1.7),l:q(0,.2,1.4),f:46 }] }; }
  prologue(){ this.begin(1); }
  begin(stage=1,keep=false,again=false){ const F=this.F,P=F.P,h=this.hero; this.stage=stage; this.story.leave(); F.calm=false; F.on=true; F.cut=false; F.hold=false; h.calm=0; if(again){ F.setup(); F.place2(P.p.x,P.p.z,P.yaw); } this.cam.stopCine(); this.cam.bl=0; this.cam.yaw=P.yaw; this.cam.off=this.cam.offP=0; this.cam.wp=.13; this.cam.roam(.016,P.p,null,{ gy:(a,b)=>F.gy(a,b),v:P.v,k:0,snap:1 }); this.ui.cine(false); this.ui.hud(true); B.classList.remove('skippable','black'); $('#dead').classList.remove('on'); this.mode='play'; this.snd.muffle(false); this.snd.music({ wind:.6 }); this.t00??=this.t; }
  line(){} still(){}
  step(dt){ this.t+=dt; this.dtl=dt; const F=this.F,P=F.P,h=this.hero,u=this.ui; this.hr=(this.hr+dt*this.day)%24; const I=this.input.poll(); F.in=this.mode==='play'&&!F.cut?I:{ x:0,y:0,m:0 };
    if(this.story.on){ this.story.update(dt); F.dt=dt; F.fdt=dt; } else F.update(dt); this.recenter(); u.update(dt,P.hp,null);
    const k=F.gk, wet=F.dpt>1.15; if(!this.story.on){ const tg=F.lock?(this.tg||(this.tg=V())).set(F.lock.pos.x,F.lock.pos.y+1.2,F.lock.pos.z):null; if(this.mode==='play') this.cam.roam(dt,P.p,tg,{ gy:(a,b)=>F.gy(a,b),v:P.v,k:Math.max(k*(1-F.cl),0),up:F.cl*.6 }); else this.cam.follow(dt,P.p,null,{ vel:P.v,free:true }); HE.a.value.set(P.p.x,P.p.y+mix(1.15,.8,h.gal),P.p.z,this.mode==='play'&&!this.cam.cine?1:0); }
    this.air(); U.fill.value=damp(U.fill.value,this.mode==='play'?mix(.02,.10,this.dark):.03,1.5,dt); h.u.rim.value=damp(h.u.rim.value,mix(.65,1.3,this.dark),3,dt); const g=this.fx,sn=F.snowy; for(const q of h.hair) q.fy=P.p.y; g.snow.u.uG.value=-1e5; g.snow.u.am.value=damp(g.snow.u.am.value,F.zn===0?.75:F.at_[9]>.6?.5:0,1,dt); h.wind.x=g.wind.x*1.4; h.wind.z=g.wind.y*1.4;
    h.hairStep(Math.max(F.dt,.0005),this.C.position); g.update(F.fdt,this.C,F.hs>0?dt*.6:dt); this.W.update(F.dt,this.t,this.C.position,P.p); this.land.update(this.C,this.low?5:8); this.town(dt,P.p); this.flora.update(this.C,dt,P.p,g.wind,3); this.grass.update(this.C,this.flora.wi,g.wind); this.snd.listen(this.C); this.snd.slow=F.slow<1?.72:1; }
  // 拍照：世界坐标（公里）、离地几米、朝向（0 朝北，顺时针）、俯仰、视角、几点钟
  async view(x,z,h=2,yaw=0,pit=0,fov=56,hr=10,w={}){ const {C,land:L,sky:K}=this; const X=x*1000,Z=z*1000; OR.x=Math.round(X/1024)*1024; OR.z=Math.round(Z/1024)*1024; await L.core.want(L.core.need(X-1,Z-1,X+1,Z+1)); const g=Math.max(L.hy(X,Z),L.core.at(X,Z)[1]); C.fov=fov; C.updateProjectionMatrix(); C.position.set(X-OR.x,g+h,Z-OR.z); const a=yaw*Math.PI/180,p=pit*Math.PI/180; C.lookAt(C.position.x+Math.sin(a)*Math.cos(p),C.position.y+Math.sin(p),C.position.z-Math.cos(a)*Math.cos(p)); Object.assign(K.w,w); const i=L.core.at(X,Z), zn=i[7]; K.set(hr-12*Math.atan2(X,Z)/Math.PI,C,zn,C.position.y,X,Z); K.meru(X,Z,zn); K.light(new T.Vector3(X-OR.x,g,Z-OR.z),[.5,.5,.5]); K.env(true); { const k=1-clamp((K.o.am-.3)/.55); this.dark=k; this.W.night=mix(.25,1,k); } GR.fade.value=1; const t0=performance.now(), k0=L.kn||0; this.hero.root.visible=false; for(const q of this.hero.hair) (q.m||q.mesh||{}).visible=false; await this.fill(12000,C.position); this.grass.update(C,this.flora.wi,null); const t1=performance.now(); this.pipe.render(.016,1); return { h:+g.toFixed(1),zn,made:(L.kn||0)-k0,ms:Math.round(t1-t0),rd:Math.round(performance.now()-t1),nd:L.nd,free:L.free.length,use:L.use,K:+L.Kv.toFixed(2),short:L.short,tree:this.flora.tri,tdc:this.flora.dc,site:this.sites.tri,sdc:this.sites.dc,on:this.sites.on.length,grass:this.grass.tri,land:L.tri,info:Array.from(i).map(v=>+v.toFixed(2)) }; }
};
