// 镜头：锁定跟随、绕看、震动、顿推、过场
import * as T from 'three';
import { V, clamp, mix, damp, ss } from './gfx.js';
import { SET } from './opt.js';
const _a=V(),_b=V(),_c=V(),_d=V();
export class Cam{
  constructor(C){ this.C=C; this.yaw=Math.PI; this.off=0; this.offP=0; this.dist=6.7; this.p=V(0,3,18); this.l=V(0,3,0); this.tr=0; this.pk=V(); this.pv=V(); this.fk=0; this.t=0; this.roll=0; this.cine=null; this.idle=9; this.fov=56; this.port=false; this.sp=1; this.zoom=0; this.rd=0; this.bx=22.6; this.z1=31; this.jx=this.jy=this.jz=this.vx=this.vy=this.vz=0; }
  // 院子里镜头能站到哪
  lim(x){ const a=Math.abs(x); return -10.6+3.1*ss(4.6,6.8,a)*(1-ss(12.8,14.6,a)); }
  over(H,ya,d){ const x=H.x-Math.sin(ya)*d,z=H.z-Math.cos(ya)*d; return Math.max(0,Math.abs(x)-this.bx)+Math.max(0,this.lim(x)-z)+Math.max(0,z-this.z1); }
  // 背后是墙就绕到旁边去：挑离正后方最近、又站得下的角度
  round(H,ya,d){ let best=0,bc=1e9; for(let i=0;i<=16;i++) for(let s=1;s>=(i?-1:1);s-=2){ const a=i*.1*s,c=this.over(H,ya+a,d)*1.5+Math.abs(a)+(this.rd*a<0?.6:0); if(c<bc-1e-6){ bc=c; best=a; } } return best; }
  shake(a){ this.tr=Math.min(1.25,Math.max(this.tr,this.tr*.6+a)); }
  // 顺着受力方向踢一下镜头
  punch(d,a,f=0){ this.pv.addScaledVector(d,a*14); this.fk=Math.max(this.fk,f); }
  // 甩头：d 是世界方向，a 是角度（度）。当帧就偏过去，再弹回来
  jerk(d,a,z=0){ const e=this.C.matrixWorldInverse.elements, k=SET.cam*.5*a*.01745; let x=e[0]*d.x+e[4]*d.y+e[8]*d.z,y=e[1]*d.x+e[5]*d.y+e[9]*d.z; const l=Math.hypot(x,y); if(l<.25){ x=.35*(this.jf=-(this.jf||1)); y=-.95; } else { x/=l; y/=l; } this.jx=x*k*.72; this.jy=y*k*.72; this.vx=x*k*13; this.vy=y*k*13; this.jz=z*k*.5; this.vz=z*k*9; }
  look(dx,dy){ const k=.35+1.3*SET.sen; this.off-=dx*.0045*k; this.offP=clamp(this.offP+dy*.003*k,-.45,.75); this.idle=0; }
  // 过场：[{t,p,l,f,e}]，p/l 可以是函数
  play(keys,o={}){ this.cine={ k:keys,t:0,...o }; } stopCine(){ if(this.cine){ this.cine=null; this.bl=1; this.bp=this.C.position.clone(); this.bq=this.C.quaternion.clone(); this.bf=this.C.fov; } }
  follow(dt,H,Tg,o={}){ this.t+=dt; const C=this.C; this.idle+=dt;
    if(this.cine){ const c=this.cine; c.t+=dt; if(c.loop&&c.t>c.loop[1]) c.t-=c.loop[1]-c.loop[0]; const k=c.k; let i=0; while(i<k.length-1&&c.t>=k[i+1].t) i++; const A=k[i],B=k[Math.min(i+1,k.length-1)], u=A===B?0:clamp((c.t-A.t)/(B.t-A.t)), e=B.cut?0:(B.e==='l'?u:u*u*(3-2*u)), g=(x,v)=>typeof x==='function'?v.copy(x(c.t)):v.set(...x); g(A.p,_a); g(B.p,_b); this.p.copy(_a).lerp(_b,e); g(A.l,_c); g(B.l,_d); this.l.copy(_c).lerp(_d,e); this.fov=mix(A.f,B.f,e); this.apply(dt,this.fov,c.shake||0); if(c.end&&c.t>=c.end){ const f=c.done; this.stopCine(); f&&f(); } return; }
    // 目标在前方：镜头在主角背后，略偏一侧
    let want=this.yaw; if(!Tg||o.free) this.rd=0; if(Tg){ want=Math.atan2(Tg.x-H.x,Tg.z-H.z); if(!o.free){ const r=o.snap?this.round(H,want+this.off,this.ld||6):damp(this.rd,this.round(H,want+this.off,this.ld||6),3.2,dt); this.yaw+=r-this.rd; this.rd=r; want+=r; } const d=Math.hypot(Tg.x-H.x,Tg.z-H.z); const w=clamp((d-1.2)/3); if(this.idle>1.2) this.off=damp(this.off,0,w*1.6,dt); let dy=want-this.yaw; dy=Math.atan2(Math.sin(dy),Math.cos(dy)); this.yaw+=dy*(1-Math.exp(-dt*(2.4*w+.05)*(o.k||1))); } else if(o.vel&&this.idle>1.5){ const s=Math.hypot(o.vel.x,o.vel.z); if(s>1.5){ let dy=Math.atan2(o.vel.x,o.vel.z)-this.yaw; dy=Math.atan2(Math.sin(dy),Math.cos(dy)); if(Math.abs(dy)<2.3) this.yaw+=dy*(1-Math.exp(-dt*.9)); } this.off=damp(this.off,0,.6,dt); }
    if(this.idle>2) this.offP=damp(this.offP,0,1.0,dt); const ya=this.yaw+this.off, D=Tg?Math.hypot(Tg.x-H.x,Tg.z-H.z):9, port=this.port, dist=((Tg&&Tg.top?4.5+clamp((D-6)*.17,0,2):o.dist||this.dist)+(port?2.0:0)+clamp((5-D)*.30,0,.8)+(o.far||0))*(1-this.zoom*.35); this.ld=dist*.97; const pit=.17+this.offP+(o.pit||0), side=(o.side??.9)*(port?.3:1);
    _a.set(H.x-Math.sin(ya)*dist*Math.cos(pit)-Math.cos(ya)*side,H.y+1.35+dist*Math.sin(pit),H.z-Math.cos(ya)*dist*Math.cos(pit)+Math.sin(ya)*side); const over=Math.max(0,Math.abs(_a.x)-this.bx); _a.x=clamp(_a.x,-this.bx,this.bx); _a.y+=over*.35; const zl=this.lim(_a.x); if(_a.z<zl&&!o.free){ _a.y+=(zl-_a.z)*.55; _a.z=zl; } _a.z=Math.min(_a.z,this.z1); _a.y=Math.max(_a.y,.5);
    const h=Tg?clamp(Tg.y*.52+D*.03,1.7,4.6):1.9; if(Tg) _b.set(mix(H.x,Tg.x,.42),h,mix(H.z,Tg.z,.42)); else _b.set(H.x+Math.sin(ya)*3,H.y+h,H.z+Math.cos(ya)*3); if(Math.abs(this.off)>.02||this.idle<2){ _c.set(H.x+Math.sin(ya)*4,H.y+h*.8+.3-this.offP*2,H.z+Math.cos(ya)*4); _b.lerp(_c,clamp(Math.abs(this.off)*1.4)); }
    // 锁定巨像：近、低，主角的脚和巨像的头都留在画面里，视角不够就先保住主角
    let ff=port?68:56; if(Tg&&Tg.top){ this.tp=o.snap||!this.tp?Tg.top:damp(this.tp,Tg.top,2.2,dt); const dh=Math.hypot(H.x-_a.x,H.z-_a.z), db=Math.hypot(Tg.x-_a.x,Tg.z-_a.z), a1=Math.atan2(_a.y-H.y+.25,dh), a2=Math.atan2(this.tp+.45-_a.y,Math.max(2,db)), D2=57.2958, tot=(a1+a2)*D2+3; ff=clamp(tot,port?64:52,port?72:66); const c=(tot<=ff?(a2-a1)/2:-a1+(ff/2-1.5)/D2)+(port?.05:.028); _b.y=_a.y+Math.tan(c-this.offP*.6)*Math.hypot(_b.x-_a.x,_b.z-_a.z); this.ff=ff; }
    const kp=(o.snap?1:1-Math.exp(-dt*7.5)), kl=(o.snap?1:1-Math.exp(-dt*6.5)); this.p.lerp(_a,kp); this.l.lerp(_b,kl); this.fov=o.snap?ff:damp(this.fov,ff-this.zoom*12+(o.fov||0),5,dt);
    // 跟得再慢，主角的脚也不掉出画面
    if(!o.free){ const dl=Math.hypot(this.l.x-this.p.x,this.l.z-this.p.z)||.01, hi=(this.fov/2-(port?6:2))/57.2958-Math.atan2(this.p.y-H.y-.1,Math.hypot(H.x-this.p.x,H.z-this.p.z)); if(Math.atan2(this.l.y-this.p.y,dl)>hi) this.l.y=this.p.y+Math.tan(Math.max(-1.45,hi))*dl; } this.apply(dt,this.fov,0);
    if(this.bl>0){ this.bl=Math.max(0,this.bl-dt/.7); const u=this.bl*this.bl*(3-2*this.bl); C.position.lerp(this.bp,u); C.quaternion.slerp(this.bq,u); C.fov=mix(C.fov,this.bf,u); C.updateProjectionMatrix(); } }
  apply(dt,f,s0){ const C=this.C,P=this.pk,Q=this.pv; Q.addScaledVector(P,-260*dt); Q.multiplyScalar(Math.exp(-15*dt)); P.addScaledVector(Q,dt); this.tr=Math.max(0,this.tr-dt*(1.5+this.tr*1.1)); { const q=Math.exp(-13*dt),n=Math.max(1,Math.ceil(dt/.009)),h=dt/n; for(let i=0;i<n;i++) for(const [p,v] of [['jx','vx'],['jy','vy'],['jz','vz']]){ this[v]-=620*this[p]*h; this[p]+=this[v]*h; } this.vx*=q; this.vy*=q; this.vz*=q; } const s=(this.tr**1.6+s0)*SET.cam*.5,t=this.t*31; const n=(a,b)=>Math.sin(t*a+b)*.6+Math.sin(t*a*1.93+b*2.7)*.4; C.position.copy(this.p).add(P); C.position.x+=n(1,1)*s*.20; C.position.y+=n(1.13,5)*s*.20; C.position.z+=n(.91,9)*s*.12; C.lookAt(_d.copy(this.l).addScaledVector(P,.35)); C.rotateZ(n(.8,3)*s*.030+this.roll+this.jz); C.rotateX(n(1.2,7)*s*.026+this.jy); C.rotateY(n(1.07,2)*s*.026-this.jx); this.fk=Math.max(0,this.fk-dt*this.fk*9-dt*.2); const fv=f-this.fk*9; if(Math.abs(C.fov-fv)>.01){ C.fov=fv; C.updateProjectionMatrix(); } C.updateMatrixWorld(); }
}
