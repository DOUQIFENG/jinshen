// 在大世界里走：四爪着地跑、腾空、爬坡、下水。打斗沿用铜人堂那一套
import * as T from 'three';
import { V, clamp, mix, ss, damp } from './gfx.js';
import { Fight, angd } from './fight.js';
import { Fight2 } from './fight2.js';
import { O as OR } from './land.js';
import { GR } from './pipe.js';
const R=Math.random, rr=(a,b)=>a+(b-a)*R(), TAU=Math.PI*2;
const _a=V(),_b=V(),_o={ x:0,z:0 },_q=new T.Quaternion(),_r=new T.Quaternion(),_up=V(0,1,0),_ax=V(1,0,0);
const G=22;                                             // 重力：比真的大一点，跳起来不飘
// 脚下扬起来的东西：雪、草屑土、沙、灰
const DUST=[[.84,.90,1],[.40,.36,.28],[.55,.50,.42],[.72,.58,.42],[.80,.70,.52],[.34,.33,.35]];
export class Trek extends Fight2{
  constructor(x){ super(x); this.wild=true; this.at_=new Float32Array(10); this.gk=0; this.cl=0; this.rt=0; this.tl={ q:new T.Quaternion() }; this.wet=0; this.fx.dust.gy=this.fx.bits.gy=this.fx.sparks.gy=(a,b)=>this.gy(a,b); this.hero.tilt=this.tl; this.ph.lo=-1e5; this.hf=null; }
  gy(x,z,ref){ let y=this.land.gy(x,z); if(this.flora) y=this.flora.top(x,z,y); return this.sites?this.sites.top(x,z,y,ref??this.P?.p.y??1e9):y; }
  slope(x,z,o,r=.8){ const a=this.gy(x-r,z),b=this.gy(x+r,z),c=this.gy(x,z-r),d=this.gy(x,z+r); o.x=(b-a)/(2*r); o.z=(d-c)/(2*r); return o; }
  fence(q){ return q; }
  // 脚下是什么：高、水面、岩、路、冰、底图高、坡、哪一洲、草木、雪
  feel(){ const p=this.P.p; this.at_.set(this.land.at(p.x,p.z)); const a=this.at_; this.zn=a[7]|0; this.snowy=a[9]>.45||this.zn===0; this.dustC=DUST[a[9]>.45?0:this.zn]; this.dpt=this.zn===0&&a[4]>.3?0:Math.max(0,a[1]-this.gy(p.x,p.z)); return a; }
  // 放到一个地方
  place2(x,z,yaw){ const P=this.P; P.p.set(x,this.gy(x,z),z); P.yaw=yaw; P.v.set(0,0,0); P.y=P.p.y; P.gv=0; P.air=false; P.vy=yaw; this.gk=this.cl=this.rt=0; this.hero.feet.reset(); this.hero.root.position.copy(P.p); this.hero.root.rotation.y=yaw; }
  setup(){ const P=this.P,h=this.hero; h.gy=this.hgy||(this.hgy=(x,z)=>this.gy(x,z)); h.feet.reset(); P.vy=null; P.lp=P.go=P.hm=null; this.late.length=0; this.owe=0; this.ph.clear(); this.fx.clear(); this.hot.length=0; this.items.length=0; this.waves.length=0; Object.assign(P,{ hp:P.max,st:'free',inv:0,buf:null,combo:0,item:null,heat:0,brace:0,lift:null,kb:null,cm:null,air:false,gv:0 }); P.v.set(0,0,0); h.carry=0; h.bat=0; h.stop(.01); this.lock=null; this.slow=1; this.hs=0; GR.red.value=0; }
  foe(){ return this.men.length?super.foe():null; }
  // 跑多快：推满了跑一会儿就四爪着地；上坡慢，下坡快；太陡就爬
  pace(gm,dt){ const P=this.P,it=P.item,base=(it?(it.bat?5.4:4.7):7.3)*(this.walk||1)*clamp(gm*1.15), sp=Math.hypot(P.v.x,P.v.z)||1; const l=Math.hypot(P.wx,P.wz)||1,ux=P.wx/l,uz=P.wz/l, g=this.slope(P.p.x,P.p.z,_o,.9), up=g.x*ux+g.z*uz; this.up=up; if(this.dpt>1.15) return 4.6;
    const steep=Math.hypot(g.x,g.z), can=!it&&!this.walk&&!this.lock&&!this.cut; this.wantC=can&&steep>1.15&&Math.abs(up)>.7; this.rt=can&&gm>.8&&!this.wantC?this.rt+dt:0; const run=mix(base,mix(17,25,ss(1,5,this.rt)),this.gk);
    const f=up>0?1/(1+1.15*up*up+.35*up):Math.min(1.18,1-up*.35); return mix(run*f*(1-.6*ss(.5,1.1,this.dpt)),6.4/Math.sqrt(1+up*up),this.cl); }
  get acc(){ return this.P?.air?1.2:mix(11,2.6,this.gk*(1-this.cl)); } set acc(v){}
  get brk(){ return this.P?.air?.4:mix(14,3.4,this.gk*(1-this.cl)); } set brk(v){}
  get trn(){ return this.P?.air?2:mix(13,5.2,this.gk*(1-this.cl)); } set trn(v){}
  // 站多高：贴着地走，坎下得太急就腾空
  alt(dt){ const P=this.P,h=this.hero,p=P.p; let g=this.gy(p.x,p.z); const wet=this.dpt>1.15; if(wet) g=Math.max(g,this.at_[1]-1.02); if(P.y===undefined||dt<=0||P.st==='script'){ P.y=g; P.gv=0; return g; } const free=!h.clip||h.name==='roll';
    if(P.air){ P.gv-=G*dt; P.y+=P.gv*dt; P.at=(P.at||0)+dt; if(P.y<=g){ const v=-P.gv; P.y=g; P.air=false; P.gv=0; this.land_(v,P.at); P.at=0; } return P.y; }
    if(this.sites&&g-P.y>.1){ this.gy(p.x,p.z); if(this.sites.ont) g=Math.min(g,P.y+dt*Math.max(5.5,Math.hypot(P.v.x,P.v.z)*.8)); }
    const v=(g-P.y)/dt; P.lf=Math.max(0,(P.lf||0)+(P.gv-v)*dt*.5-.5*G*dt*dt); const by=P.y+P.gv*dt-.5*G*dt*dt, gap=by-g+P.lf; if(free&&!wet&&this.cl<.3&&gap>(this.gk>.6?.30:.55)){ P.air=true; P.at=0; P.lf=0; P.y=Math.max(by,g); P.gv-=G*dt; return P.y; } P.gv=clamp(mix(P.gv,v,1-Math.exp(-dt*22)),-30,Math.max(4,.42*Math.hypot(P.v.x,P.v.z))); P.y=g; return g; }
  // 落地：越高越重
  land_(v,t){ const P=this.P,c=this.dustC,k=clamp((v-4)/16); if(t<.12&&v<7) return; if(this.dpt>.45){ this.splash(P.p,.35+k); return; } this.fx.puffs(_a.set(P.p.x,P.p.y+.2,P.p.z),4+10*k,.35+.5*k,1.6+3*k,c,.5,.9+.5*k); this.W.trail.stamp(P.p.x,P.p.z,.5+.9*k,{ blast:1,a:.8 }); this.cam.shake(.15+.6*k); this.snd.step(6+6*k,0); if(k>.35){ this.snd.fx('land',.4+.6*k); this.fx.ring(V(P.p.x,P.p.y,P.p.z),.8+1.4*k,.35+.5*k,c); } if(v>26){ P.kb=null; this.hurtFall?.(v); } }
  // 砸进水里：水花、水柱、一圈波
  splash(p,k){ const y=this.at_[1]+.05,w=[.80,.90,1]; for(let i=0;i<26*k+8;i++){ const a=R()*TAU,s=rr(1.2,5.5)*(.5+k); this.fx.sparks.add(p.x+Math.cos(a)*.4,y+.1,p.z+Math.sin(a)*.4,Math.cos(a)*s,rr(2.5,7.5)*(.55+k*.6),Math.sin(a)*s,rr(.016,.038),rr(.45,.95),[.38,.46,.55],11,.5,.03); } this.fx.puffs(_a.set(p.x,y+.3,p.z),5+8*k,.45+.4*k,2+3*k,w,.42,.7); this.fx.ring(V(p.x,y,p.z),1.2+1.6*k,.30,w); this.snd.fx(k>.25?'splash':'splash2',.40+.6*k,rr(.9,1.08)); this.cam.shake(.12+.3*k); }
  // 四爪着地的时候，闪就是往前一跃
  dodge(f){ const P=this.P; if(this.gk>.55&&!this.cl&&!P.air&&!P.item){ this.leapUp(); return; } if(this.dpt>1.15||this.cl>.5||P.air) return; super.dodge(f); }
  leapUp(){ const P=this.P; P.air=true; P.at=0; P.gv=Math.max(2,P.gv*.6)+8.2; P.y=P.p.y+.02; const s=Math.hypot(P.v.x,P.v.z)||1,k=Math.min(27,s+3)/s; P.v.x*=k; P.v.z*=k; P.inv=Math.max(P.inv,.3); this.snd.voice('eff',.45); this.snd.fx('roll',.4); this.fx.puffs(_a.set(P.p.x,P.p.y+.2,P.p.z),5,.4,2.2,this.dustC,.5,.9); }
  can(a){ if(this.P.air&&a!=='atk') return false; if(this.P.air||this.dpt>1.15) return false; return super.can(a); }
  // 树干、立石、墙挡路：贴着滑过去
  block(p,r){ const x0=p.x,z0=p.z,F=this.flora; if(F){ F.close(p.x,p.z); for(const s of F.stem){ if(p.y>s.y+(s.k===22?2.2*s.s:4)) continue; const dx=p.x-s.x,dz=p.z-s.z,d=Math.hypot(dx,dz)||1e-3,R=s.r+r*.85; if(d<R){ this.bump?.(s); p.x+=dx/d*(R-d); p.z+=dz/d*(R-d); } } } this.solid?.(p,r); if(p===this.P?.p){ const dx=p.x-x0,dz=p.z-z0,l=Math.hypot(dx,dz); if(l>1e-4){ const v=this.P.v,k=(v.x*dx+v.z*dz)/l; if(k<0){ v.x-=dx/l*k; v.z-=dz/l*k; } } } }
  steps(dt,sp){ const P=this.P,h=this.hero,tr=this.W.trail,c=this.dustC; if(this.gk<.5||h.clip||P.air||this.dpt>.9){ if(!P.air&&this.dpt<.2) super.steps(dt,sp); if(this.dpt>.25&&sp>1){ this.wake=(this.wake||0)+dt*sp; if(this.wake>(this.dpt>1.15?2.6:.8)){ this.wake=0; this.fx.puffs(_a.set(P.p.x,this.at_[1]+.05,P.p.z),2,.3,1.4,[.9,.95,1],.45,.6); if(this.dpt>1.15) this.snd.fx(R()<.5?'swim1':'swim2',.34+.03*sp,rr(.88,1.1)); else this.snd.fx('splash2',.10+.02*sp,rr(.9,1.25)); } } return; }
    h.feet.ev.length=0; const a=this.lph??h.ph; this.lph=h.ph; const st=o=>((h.ph+o+1)%1)<((a+o+1)%1),sy=Math.sin(P.vy??P.yaw),cy=Math.cos(P.vy??P.yaw),A=1-this.cl; for(const [o,x,z] of [[-(this.cl?.5:0),.21,.30],[-.08*A,-.21,.30],[-(.55+.09)*A,.27,1.15],[-.55*A-.5*this.cl,-.27,1.15]]) if(st(o)){ const X=P.p.x+cy*x+sy*z,Z=P.p.z-sy*x+cy*z,y=this.gy(X,Z); tr.stamp(X,Z,.19,{ r2:.36,rot:P.yaw,a:.9 }); this.snd.step(sp*.45+2,0); if(o<-.3||this.cl) this.snd.fx(R()<.5?'paw1':'paw2',.16+.016*sp,rr(.9,1.12)); const k=this.snowy?1:.6; this.fx.dust.puff(X,y+.12,Z,-sy*sp*.16+rr(-.6,.6),rr(1.2,2.6)*k,-cy*sp*.16+rr(-.6,.6),.20,1.3*k,.55,.40*k,c); if(this.snowy&&sp>12) for(let i=0;i<2;i++) this.fx.bits.add(X,y+.1,Z,-sy*sp*rr(.05,.3)+rr(-1.5,1.5),rr(1.5,4.5),-cy*sp*rr(.05,.3)+rr(-1.5,1.5),rr(.03,.075),[.80,.86,.95]); }
    if(this.snowy&&!this.cl) tr.stamp(P.p.x+sy*.4,P.p.z+cy*.4,.30,{ r2:.5,rot:P.yaw,a:.16 }); }
  update(rdt){ const P=this.P,h=this.hero, fr=this.clock(rdt), dt=this.dt; this.lens(rdt,fr); this.feel(); const wet=this.dpt>1.15;
    const go=!this.cut&&this.in.m>.12&&P.st==='free'&&P.hp>0; this.wantC=go&&this.wantC; if(!go) this.rt=0; const hold=!go&&this.cl>.5&&this.slope(P.p.x,P.p.z,_o,.9)&&Math.hypot(_o.x,_o.z)>1.0; this.cl=damp(this.cl,this.wantC||hold?1:0,this.wantC?9:6,dt); if(this.cl<.01) this.cl=0; const gt=(this.rt>.75||P.air&&this.gk>.3)&&!this.lock?1:0; this.gk+=clamp(gt-this.gk,-dt*2.6,dt*1.5); const ga=Math.max(ss(.15,.75,this.gk),this.cl,wet?1:0);
    h.gal=damp(h.gal,h.clip?0:ga,wet?7:14,dt); h.crawl=damp(h.crawl||0,wet?1:this.cl>.5&&this.gk<.6?1:this.cl,8,dt); h.fly=P.air&&P.at>.06; h.airK=damp(h.airK||0,h.fly?1:0,10,dt);
    { const g=this.slope(P.p.x,P.p.z,_o,.75),y=P.vy??P.yaw,s=Math.sin(y),c=Math.cos(y),k=wet?0:P.air?clamp(1-P.at*1.5):1,f=P.air?clamp(P.gv*.045,-.7,.45):0; const fw=(g.x*s+g.z*c)*k,sd=(g.x*c-g.z*s)*k*.9; _a.set(-sd,1,-fw).normalize(); _q.setFromUnitVectors(_up,_a); if(f) _q.multiply(_r.setFromAxisAngle(_ax,-f)); this.tl.q.slerp(_q,1-Math.exp(-(this.cl>.3?13:11)*dt)); }
    this.player(dt,rdt); if(this.men.length){ for(const m of this.men) this.man(m,dt,rdt); this.look2(rdt); } this.wave(dt); this.bed(); this.debris(dt,rdt,fr); }
  // 碎块滚的地：人走到哪，底下垫一块
  bed(){ if(!this.ph.L.length) return; const c=8,x=Math.round(this.P.p.x/c)*c,z=Math.round(this.P.p.z/c)*c,q=this.hf; if(q&&q.x===x&&q.z===z&&q.ox===OR.x&&q.oz===OR.z) return; const n=40,H=new Float32Array((n+1)*(n+1)),RP=this.ph.R; for(let j=0;j<=n;j++) for(let i=0;i<=n;i++) H[i*(n+1)+j]=this.gy(x-n/2+i,z-n/2+j); if(q) this.ph.w.removeCollider(q.c,false); this.hf={ x,z,ox:OR.x,oz:OR.z,c:this.ph.w.createCollider(RP.ColliderDesc.heightfield(n,n,H,{ x:n,y:1,z:n }).setTranslation(x,0,z).setFriction(.85).setCollisionGroups(0x0001ffff),this.ph.fx) }; }
  // 场景原点挪了：所有记着坐标的东西一起挪
  shift(x,z){ const P=this.P,s=p=>{ if(p){ p.x+=x; p.z+=z; } }; s(P.p); s(P.land); if(P.vx0!==undefined){ P.vx0+=x; P.vz0+=z; } const h=this.hero; h.root.position.x+=x; h.root.position.z+=z; h.lr.x+=x; h.lr.z+=z; if(h.hp0) s(h.hp0); for(const q of h.hair) q.shift(x,0,z); for(const c of [h.con.L,h.con.R]) s(c.p); s(h.feet.p); for(const f of h.feet.f){ f.x+=x; f.z+=z; f.sx+=x; f.sz+=z; } for(const it of this.items){ it.x+=x; it.z+=z; s(it.p); this.place(it); } for(const o of this.ph.L) if(o.body){ const t=o.body.translation(); o.body.setTranslation({ x:t.x+x,y:t.y,z:t.z+z },true); o.still=false; if(o.t3){ o.t3.x+=x; o.t3.z+=z; } } for(const k of this.ph.kin){ k.q.x+=x; k.q.z+=z; k.b.setTranslation(k.q,true); } for(const m of this.men){ s(m.pos); s(m.f); s(m.g); s(m.home); m.root?.position&&s(m.root.position); } s(this.fop); if(this.sk0) s(this.sk0.p); s(this.fl.position); s(this.tgt); for(const w of this.waves) s(w.p); this.hf&&(this.ph.w.removeCollider(this.hf.c,false),this.hf=null); }
}
