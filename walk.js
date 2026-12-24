// 能走的地方：方台、带宽度的路、圆空地，一块块拼起来，各有各的高度。人走到边上就顺着边滑，碰到柱子石头就绕开；还会找路
const cl=(x,a,b)=>x<a?a:x>b?b:x;
export class Walk{
  constructor(gy){ this.gy=gy; this.S=[]; this.C=new Map(); this.o={ x:0,y:0,z:0 }; this.at=null; }
  // 方台：中心、半宽、半深、转角（度）、高度；m 是边上让出来的（护栏那么厚）
  rect(n,cx,cz,hw,hd,rot,y,m=0){ const a=rot*Math.PI/180; this.S.push({ n,t:0,cx,cz,hw:hw-m,hd:hd-m,c:Math.cos(a),s:Math.sin(a),y,b:Math.hypot(hw,hd) }); }
  // 路：一串点 [x,z,y]，半宽 w
  path(n,P,w){ const cx=P.reduce((a,p)=>a+p[0],0)/P.length,cz=P.reduce((a,p)=>a+p[1],0)/P.length; this.S.push({ n,t:1,cx,cz,P,w,b:Math.max(...P.map(p=>Math.hypot(p[0]-cx,p[1]-cz)))+w }); }
  disc(n,cx,cz,r,y){ this.S.push({ n,t:2,cx,cz,r,y,b:r }); }
  // 挡路的圆柱
  post(x,z,r,y,h=2.4,q=null){ const o={ x,z,r,y,h,q,on:true }; const a=Math.floor((x-r-1)/8),b=Math.floor((x+r+1)/8),c=Math.floor((z-r-1)/8),d=Math.floor((z+r+1)/8); for(let i=a;i<=b;i++) for(let j=c;j<=d;j++){ const k=i*4096+j; let L=this.C.get(k); if(!L) this.C.set(k,L=[]); L.push(o); } return o; }
  // 离形状（往里缩 r）的边多远，里头是负的；o 是缩过的形状里最近的点
  near(s,x,z,r,o){ if(s.t===0){ const X=x-s.cx,Z=z-s.cz,u=X*s.c-Z*s.s,v=X*s.s+Z*s.c,a=Math.max(.05,s.hw-r),b=Math.max(.05,s.hd-r),U=cl(u,-a,a),W=cl(v,-b,b); o.x=s.cx+U*s.c+W*s.s; o.z=s.cz-U*s.s+W*s.c; o.y=s.y; const d=Math.hypot(u-U,v-W); return d>0?d:-Math.min(a-Math.abs(u),b-Math.abs(v)); }
    if(s.t===2){ const X=x-s.cx,Z=z-s.cz,d=Math.hypot(X,Z),a=Math.max(.05,s.r-r); o.y=s.y; if(d<=a){ o.x=x; o.z=z; return d-a; } o.x=s.cx+X/d*a; o.z=s.cz+Z/d*a; return d-a; }
    let bd=1e9,bx=0,bz=0,by=0; const P=s.P; for(let i=0;i<P.length-1;i++){ const a=P[i],b=P[i+1],dx=b[0]-a[0],dz=b[1]-a[1],t=cl(((x-a[0])*dx+(z-a[1])*dz)/(dx*dx+dz*dz),0,1),px=a[0]+dx*t,pz=a[1]+dz*t,d=(x-px)**2+(z-pz)**2; if(d<bd){ bd=d; bx=px; bz=pz; by=a[2]+(b[2]-a[2])*t; } } const w=Math.max(.05,s.w-r); bd=Math.sqrt(bd); o.y=by; if(bd<=w){ o.x=x; o.z=z; return bd-w; } o.x=bx+(x-bx)/bd*w; o.z=bz+(z-bz)/bd*w; return bd-w; }
  // 站在哪些形状里（y 差太多的不算：桥上桥下）
  in(x,z,y,r=0,tol=2.6){ const L=[],o=this.o; for(const s of this.S){ const dx=x-s.cx,dz=z-s.cz; if(dx*dx+dz*dz>(s.b+.5)**2) continue; if(this.near(s,x,z,r,o)<=0&&Math.abs(o.y-y)<tol) L.push(s); } return L; }
  // 出了界就拉回最近的边上。返回拉了多远
  fit(p,r,y=p.y,tol=2.6){ const o=this.o; let b=null,bd=1e9,bx=0,bz=0; for(const s of this.S){ const dx=p.x-s.cx,dz=p.z-s.cz; if(dx*dx+dz*dz>(s.b+9)**2) continue; const d=this.near(s,p.x,p.z,r,o); if(Math.abs(o.y-y)>tol) continue; if(d<=0){ this.at=s; return 0; } if(d<bd){ bd=d; b=s; bx=o.x; bz=o.z; } } if(!b) return 0; p.x=bx; p.z=bz; this.at=b; return bd; }
  posts(x,z){ return this.C.get(Math.floor(x/8)*4096+Math.floor(z/8)); }
  // 从柱子石头上推开。返回碰到的那个
  clear(p,r,y=p.y){ const L=this.posts(p.x,p.z); let h=null; if(L) for(const o of L){ if(!o.on||y>o.y+o.h||y<o.y-2.2) continue; const dx=p.x-o.x,dz=p.z-o.z,d=Math.hypot(dx,dz),m=o.r+r; if(d<m){ h=o; if(d>1e-4){ p.x=o.x+dx/d*m; p.z=o.z+dz/d*m; } else p.x+=m; } } return h; }
  // 走不出去、也不穿柱子
  keep(p,r,y=p.y){ this.clear(p,r,y); this.fit(p,r,y); const h=this.clear(p,r,y); if(h) this.fit(p,r,y); return h; }
  // 两点之间直着走行不行
  open(a,b,r=.4){ const dx=b.x-a.x,dz=b.z-a.z,l=Math.hypot(dx,dz),n=Math.ceil(l/.9),q={ x:0,y:0,z:0 }; for(let i=1;i<n;i++){ const t=i/n; q.x=a.x+dx*t; q.z=a.z+dz*t; q.y=a.y+(b.y-a.y)*t; if(!this.in(q.x,q.z,q.y,r,3.2).length) return false; const L=this.posts(q.x,q.z); if(L) for(const o of L) if(o.on&&Math.abs(o.y-q.y)<2.4&&Math.hypot(q.x-o.x,q.z-o.z)<o.r+r*.6) return false; } return true; }
  // 形状之间的门：同时在两边里头、离边最远的点
  link(r=.55){ const S=this.S,o={ x:0,y:0,z:0 },o2={ x:0,y:0,z:0 }; this.G=S.map(()=>[]); const cand=s=>{ const L=[]; if(s.t===1){ const P=s.P; for(let i=0;i<P.length-1;i++){ const a=P[i],b=P[i+1],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.max(1,Math.ceil(l/.8)); for(let k=0;k<=n;k++) L.push([a[0]+(b[0]-a[0])*k/n,a[1]+(b[1]-a[1])*k/n]); } } else if(s.t===2){ for(let a=0;a<16;a++) for(const q of [.35,.65,.9]) L.push([s.cx+Math.sin(a*.393)*s.r*q,s.cz+Math.cos(a*.393)*s.r*q]); L.push([s.cx,s.cz]); } else for(let i=-5;i<=5;i++) for(let j=-5;j<=5;j++){ const u=i/5*s.hw*.93,v=j/5*s.hd*.93; L.push([s.cx+u*s.c+v*s.s,s.cz-u*s.s+v*s.c]); } return L; };
    const Q=S.map(cand); for(let i=0;i<S.length;i++) for(let j=i+1;j<S.length;j++){ const a=S[i],b=S[j]; if(Math.hypot(a.cx-b.cx,a.cz-b.cz)>a.b+b.b) continue; let best=null,bd=-.02; for(const [x,z] of Q[i].concat(Q[j])){ const d1=this.near(a,x,z,r,o); if(d1>0) continue; const d2=this.near(b,x,z,r,o2); if(d2>0||Math.abs(o.y-o2.y)>2.6) continue; const m=Math.max(d1,d2); if(m<bd){ bd=m; best={ x,y:(o.y+o2.y)/2,z }; } } if(best){ this.G[i].push({ j,p:best }); this.G[j].push({ j:i,p:best }); } }
    S.forEach((s,i)=>{ s.i=i; }); return this; }
  // 从 a 往 b 走，下一步该朝哪：能直走就直走，不能就去下一道门；弯路顺着中线走
  route(a,b,o){ if(Math.hypot(a.x-b.x,a.z-b.z)<1.2||Math.hypot(a.x-b.x,a.z-b.z)<16&&this.open(a,b)){ o.x=b.x; o.y=b.y; o.z=b.z; return true; } const A=this.in(a.x,a.z,a.y,0,3.2),B=this.in(b.x,b.z,b.y,0,3.2); if(!A.length||!B.length) return false; const T=new Set(B.map(s=>s.i)), D=new Map(),Q=[]; for(const s of A){ D.set(s.i,0); Q.push({ i:s.i,d:0,p:a,f:null,s:s.i }); } let hit=null; const done=new Set(); while(Q.length){ let k=0; for(let i=1;i<Q.length;i++) if(Q[i].d<Q[k].d) k=i; const c=Q.splice(k,1)[0]; if(done.has(c.i)) continue; done.add(c.i); if(T.has(c.i)){ hit=c; break; } for(const e of this.G[c.i]){ if(done.has(e.j)) continue; const d=c.d+Math.hypot(e.p.x-c.p.x,e.p.z-c.p.z)+Math.abs(e.p.y-c.p.y)*.3; if(D.has(e.j)&&D.get(e.j)<=d) continue; D.set(e.j,d); Q.push({ i:e.j,d,p:e.p,f:c.f||e.p,s:c.s,n:c.f?c.n:e.j }); } } if(!hit) return false; const g=hit.f||b, s=this.S[hit.s]; o.len=hit.d; const far=Math.hypot(g.x-a.x,g.z-a.z); if(far<1.1&&hit.f){ const s2=this.S[hit.n]; return this.along(s2,a,this.after(hit,b),o); } return this.along(s,a,g,o); }
  after(h,b){ return b; }
  // 沿着这一段走向 g：路是弯的就看前头三米的中线
  along(s,a,g,o){ if(s.t!==1||s.P.length<3){ o.x=g.x; o.y=g.y; o.z=g.z; return true; } const P=s.P; let l=0; const pr=q=>{ let b=1e9,at=0,c=0; for(let i=0;i<P.length-1;i++){ const u=P[i],v=P[i+1],dx=v[0]-u[0],dz=v[1]-u[1],L=Math.hypot(dx,dz),t=cl(((q.x-u[0])*dx+(q.z-u[1])*dz)/(L*L),0,1),d=Math.hypot(q.x-u[0]-dx*t,q.z-u[1]-dz*t); if(d<b){ b=d; at=c+t*L; } c+=L; } l=c; return at; }; const s0=pr(a),s1=pr(g),d=s1-s0; if(Math.abs(d)<3.2){ o.x=g.x; o.y=g.y; o.z=g.z; return true; } let w=cl(s0+Math.sign(d)*3,0,l); for(let i=0;i<P.length-1;i++){ const u=P[i],v=P[i+1],L=Math.hypot(v[0]-u[0],v[1]-u[1]); if(w<=L||i===P.length-2){ const t=cl(w/L,0,1); o.x=u[0]+(v[0]-u[0])*t; o.z=u[1]+(v[1]-u[1])*t; o.y=u[2]+(v[2]-u[2])*t; return true; } w-=L; } return true; }
}
