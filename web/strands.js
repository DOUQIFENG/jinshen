// 鬃毛、蓑衣、破布、红绳：引导线在处理器上按物理甩动，发丝和草叶在显卡上沿引导线铺开
import * as T from 'three';
import { U } from './gfx.js';
const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z), a=V(), d=V();
export const seeded=s=>()=>(s=(s*16807)%2147483647)/2147483647;
// ---------- 贴图：红色通道是明暗，透明通道是形状 ----------
export function strandTex(kind){ const W=256,H=512,cv=document.createElement('canvas'); cv.width=W; cv.height=H; const g=cv.getContext('2d'), R=seeded(7); g.lineCap='round'; g.lineJoin='round';
  // 一根从上到下、越来越细的丝
  const hairline=(x,L,sw,w,k,x0=0,x1=W)=>{ const n=9; let px=x,py=-6; for(let i=1;i<=n;i++){ const t=i/n, q=x+sw*t*t+Math.sin(t*5+x)*1.6*t, y=L*t; g.strokeStyle=`rgb(${k},${k},${k})`; g.lineWidth=Math.max(.5,w*(1-.75*t*t)); g.beginPath(); g.moveTo(px,py); g.lineTo(q,y); g.stroke(); px=q; py=y; } };
  if(kind==='hair') for(let i=0;i<170;i++) hairline(W*(.02+.96*R()),H*(.55+.45*Math.sqrt(R())),(R()-.5)*30,1.5+2.1*R(),70+185*R()|0);
  if(kind==='straw') for(let i=0;i<112;i++){ const x=W*(.02+.96*R()), L=H*(.42+.58*Math.pow(R(),.6)), w=2.4+5.2*R()*R(), k=40+215*R()|0; hairline(x,L,(R()-.5)*26,w,k); if(w>3.4){ g.globalAlpha=.55; hairline(x+w*.22,L*.9,(R()-.5)*8,.9,Math.max(0,k-80)); g.globalAlpha=1; } }
  if(kind==='cord'){ g.fillStyle='#777'; g.fillRect(0,0,56,H); g.lineWidth=5; for(let y=-60;y<H+60;y+=11){ g.strokeStyle='#e8e8e8'; g.beginPath(); g.moveTo(-4,y); g.lineTo(60,y+26); g.stroke(); g.strokeStyle='#3a3a3a'; g.lineWidth=2.5; g.beginPath(); g.moveTo(-4,y+5.5); g.lineTo(60,y+31.5); g.stroke(); g.lineWidth=5; } for(let i=0;i<90;i++) hairline(68+184*R(),H*(.6+.4*R()),(R()-.5)*18,1.6+1.8*R(),110+145*R()|0); }
  if(kind==='rag'){ const im=g.createImageData(W,H), D=im.data, n1=[],n2=[]; for(let i=0;i<=64;i++){ n1.push(R()); n2.push(R()); } const nz=(A,x)=>{ const i=Math.floor(x)%64,f=x-Math.floor(x),u=f*f*(3-2*f); return A[i]*(1-u)+A[i+1]*u; }; const holes=[...Array(6)].map(()=>[W*R(),H*(.40+.4*R()),2+7*R()*R(),10+34*R()*R()]), slits=[...Array(9)].map((_,i)=>[W*(i+.2+.6*R())/9,H*(.42+.45*R()),1+5*R(),R()*2-1]);
    for(let y=0;y<H;y++) for(let x=0;x<W;x++){ const q=(y*W+x)*4, v=y/H, hem=.80+.14*nz(n1,x/W*9)+.055*nz(n2,x/W*30)+.02*((x*7919)%5<2?1:0); let al=v<hem?255:0; for(const [sx,sy,sw,sl] of slits) if(y>sy){ const q=(y-sy)/(H-sy); if(Math.abs(x-sx-sl*14*q+2.5*nz(n2,y*.12))<sw*q*2.4) al=0; } for(const [hx,hy,rx,ry] of holes){ const u=(x-hx)/rx,w=(y-hy)/ry; if(u*u+w*w<.8+.4*nz(n1,Math.atan2(w,u)*4+20)) al=0; } const wv=((x>>1)+(y>>1))%2?.92:1.05, th=.86+.28*nz(n2,(x*.5)%64)*nz(n1,(y*.31)%64)*2; let k=165*wv*th*(.45+1.0*nz(n1,x/W*5+y/H*7))*(.62+.6*nz(n2,y/H*11+x/W*2))*(1-.6*Math.max(0,1-(hem-v)/.16)); D[q]=D[q+1]=D[q+2]=Math.max(0,Math.min(255,k)); D[q+3]=al; }
    g.putImageData(im,0,0); }
  const t=new T.CanvasTexture(cv); t.colorSpace=T.NoColorSpace; t.anisotropy=4; return t; }
// ---------- 引导线 ----------
export class Strands{
  // list: {bone,p 骨头局部位置,dir 朝向,len,k 硬度,kp 硬度往梢部怎么衰减,g 重力,dr 阻尼,wind,flut 飘,pad,grp}
  constructor(list,{nodes=6,col=[],links=[]}={}){ const K=this.K=nodes, n=this.n=list.length, N=n*K; this.L=list; this.col=col; this.x=new Float32Array(N*3); this.o=new Float32Array(N*3); this.d=new Float32Array(N*4); this.off=new Set(); this.fresh=true;
    const t=this.t=new T.DataTexture(this.d,K,n,T.RGBAFormat,T.FloatType); t.minFilter=t.magFilter=T.NearestFilter; t.generateMipmaps=false; t.needsUpdate=true; this.u={ tN:{value:t},uK:{value:K},uCen:{value:V()},uCam:{value:V()} };
    // 相邻两条线之间拉住（布）
    this.links=links.map(([i,j])=>{ const A=list[i],B=list[j],r=[]; for(let k=0;k<K;k++){ let s=0; for(let c=0;c<3;c++){ const e=A.p[c]+A.dir[c]*A.len*k/(K-1)-B.p[c]-B.dir[c]*B.len*k/(K-1); s+=e*e; } r.push(Math.sqrt(s)); } return [i,j,r]; }); }
  hide(grp){ this.off.add(grp); }
  // 整把一起挪一点（跟着身子走，不算风）
  shift(X,Y,Z){ const x=this.x,o=this.o; for(let i=0;i<x.length;i+=3){ x[i]+=X; o[i]+=X; x[i+1]+=Y; o[i+1]+=Y; x[i+2]+=Z; o[i+2]+=Z; } }
  // W: 骨头名 -> 世界矩阵；C: [{c 中心,r}]
  step(dt,W,C,wind){ const fy=(this.fy||0)+.02,K=this.K,x=this.x,o=this.o,col=this.col; dt=Math.min(dt,1/30); if(dt<1e-5) return; const q6=dt*60, vr=Math.min(2,Math.max(.2,dt/(this.ld||dt))), f2=dt*dt; this.ld=dt;
    for(let i=0;i<this.n;i++){ const l=this.L[i],M=W[l.bone],i0=i*K*3; a.set(l.p[0],l.p[1],l.p[2]).applyMatrix4(M); d.set(l.dir[0],l.dir[1],l.dir[2]).transformDirection(M); const ax=a.x,ay=a.y,az=a.z,ux=d.x,uy=d.y,uz=d.z,seg=l.len/(K-1); let dx=ax-x[i0],dy=ay-x[i0+1],dz=az-x[i0+2];
      if(this.fresh||dx*dx+dy*dy+dz*dz>4) for(let j=0;j<K;j++){ const q=i0+j*3; x[q]=o[q]=ax+ux*seg*j; x[q+1]=o[q+1]=ay+uy*seg*j-.10*seg*j*j; x[q+2]=o[q+2]=az+uz*seg*j; }
      x[i0]=o[i0]=ax; x[i0+1]=o[i0+1]=ay; x[i0+2]=o[i0+2]=az; const g=(l.g??1)*9.8*f2, dr=Math.pow(l.dr??.92,q6)*vr, ph=i*1.7, wl=(l.wind??1)*f2, wx=wind.x*(1+.6*Math.sin(wind.t*3.1+ph))*wl, wz=wind.z*(1+.6*Math.sin(wind.t*2.7+ph*1.3))*wl, wy=wind.y?wind.y*wl:0;
      for(let j=1;j<K;j++){ const q=i0+j*3; let vx=(x[q]-o[q])*dr,vy=(x[q+1]-o[q+1])*dr,vz=(x[q+2]-o[q+2])*dr; o[q]=x[q]; o[q+1]=x[q+1]; o[q+2]=x[q+2]; x[q]+=vx+wx; x[q+1]+=vy-g+wy; x[q+2]+=vz+wz; if(l.flut){ const w=wind.t*7.5-j*.85+ph,m=l.flut*j/K*f2; x[q+1]+=Math.sin(w)*m; x[q]+=Math.cos(w*.83)*m*.6; x[q+2]+=Math.sin(w*.71+1.)*m*.7; }
        const st=1-Math.pow(1-l.k*Math.pow(1-j/K,l.kp??1.2),q6); x[q]+=(ax+ux*seg*j-x[q])*st; x[q+1]+=(ay+uy*seg*j-x[q+1])*st; x[q+2]+=(az+uz*seg*j-x[q+2])*st; } }
    for(let it=0;it<2;it++){
      for(let i=0;i<this.n;i++){ const l=this.L[i],i0=i*K*3,seg=l.len/(K-1),pad=l.pad||0;
        for(let j=1;j<K;j++){ const p=i0+(j-1)*3,q=p+3; let ex=x[q]-x[p],ey=x[q+1]-x[p+1],ez=x[q+2]-x[p+2]; const L=Math.sqrt(ex*ex+ey*ey+ez*ez)||1e-6, m=(L-seg)/L; if(j===1){ x[q]-=ex*m; x[q+1]-=ey*m; x[q+2]-=ez*m; } else { ex*=m*.5; ey*=m*.5; ez*=m*.5; x[p]+=ex; x[p+1]+=ey; x[p+2]+=ez; x[q]-=ex; x[q+1]-=ey; x[q+2]-=ez; } }
        for(let c1=0;c1<col.length;c1++){ const s=C[col[c1]],cx=s.c.x,cy=s.c.y,cz=s.c.z,r=s.r+pad,r2=r*r; for(let j=1;j<K;j++){ const q=i0+j*3,ex=x[q]-cx,ey=x[q+1]-cy,ez=x[q+2]-cz,L=ex*ex+ey*ey+ez*ez; if(L<r2&&L>1e-8){ const m=r/Math.sqrt(L)-1; x[q]+=ex*m; x[q+1]+=ey*m; x[q+2]+=ez*m; } } }
        for(let j=1;j<K;j++){ const q=i0+j*3+1; if(x[q]<fy) x[q]=fy; } }
      for(const [i,j,r] of this.links) for(let k=1;k<K;k++){ const p=(i*K+k)*3,q=(j*K+k)*3; let ex=x[q]-x[p],ey=x[q+1]-x[p+1],ez=x[q+2]-x[p+2]; const L=Math.sqrt(ex*ex+ey*ey+ez*ez)||1e-6, w=L>r[k]*1.08?r[k]*1.08:L<r[k]*.62?r[k]*.62:L, m=(L-w)/L*.5; if(m){ x[p]+=ex*m; x[p+1]+=ey*m; x[p+2]+=ez*m; x[q]-=ex*m; x[q+1]-=ey*m; x[q+2]-=ez*m; } } }
    this.fresh=false; }
  // 把节点交给显卡
  draw(cam,cen){ const D=this.d,x=this.x,K=this.K; for(let i=0,q=0,p=0;i<this.n;i++){ const v=this.off.has(this.L[i].grp)?0:1; for(let j=0;j<K;j++,q+=4,p+=3){ D[q]=x[p]; D[q+1]=x[p+1]; D[q+2]=x[p+2]; D[q+3]=v; } } this.t.needsUpdate=true; this.u.uCen.value.copy(cen); this.u.uCam.value.copy(cam); }
}
// ---------- 显卡端 ----------
const NODE=`uniform highp sampler2D tN; uniform vec3 uCen,uCam; uniform float uK; varying vec3 vTg; varying vec4 vHr;
vec4 nd(float g,float k){ return texelFetch(tN,ivec2(int(k),int(g)),0); }
void guide(float g,float t,out vec3 p,out vec3 dp){ float k=clamp(floor(t),0.,uK-2.),f=t-k; vec3 b=nd(g,k).xyz,c=nd(g,k+1.).xyz,a=k<.5?2.*b-c:nd(g,k-1.).xyz,e=k>uK-2.5?2.*c-b:nd(g,k+2.).xyz,m0=(c-a)*.5,m1=(e-b)*.5; float f2=f*f,f3=f2*f; p=(2.*f3-3.*f2+1.)*b+(f3-2.*f2+f)*m0+(3.*f2-2.*f3)*c+(f3-f2)*m1; dp=(6.*f2-6.*f)*(b-c)+(3.*f2-4.*f+1.)*m0+(3.*f2-2.*f)*m1; }
`;
// 窄片：每根引导线带若干片，片上画着一把丝
const CARD=NODE+`attribute vec4 aG,aO,aU; attribute vec2 aT; uniform vec4 uWv; uniform float uClump,uFace;
void place(out vec3 P,out vec3 N){ float v=position.y,tt=mix(aT.x,aT.y,v)*(uK-1.); vec3 pa,da,pb,db; guide(aG.x,tt,pa,da); guide(aG.y,tt,pb,db); P=mix(pa,pb,aG.z); vec3 Tn=normalize(mix(da,db,aG.z)+vec3(1e-5)); vec3 o=P-uCen; o.y*=.35; o=normalize(o); if(uFace>.5) o=normalize(uCam-P);
  vec3 S=normalize(cross(Tn,o)+vec3(1e-5)),M=cross(S,Tn); float w=aG.w*6.2832, cl=mix(1.,uClump,v); P+=S*aO.x*cl+M*aO.y*mix(.5,1.,v)*cl; float am=uWv.y*v*(1.+.6*sin(w*3.)); P+=(S*sin(v*uWv.x+w)+M*cos(v*uWv.x*.8+w*1.7))*am; Tn=normalize(Tn+(S*cos(v*uWv.x+w)-M*sin(v*uWv.x*.8+w*1.7))*uWv.y*2.);
  float an=aU.w*(.35+.65*v); vec3 S2=S*cos(an)+M*sin(an),N2=M*cos(an)-S*sin(an); float hw=aO.w*.5*uWv.w*(1.-uWv.z*pow(v,1.6))*mix(.30,1.,smoothstep(0.,.16,v+aT.x*4.))*step(.5,nd(aG.x,0.).w); if(uFace>.5) hw*=max(1.,length(uCam-P)*.0036/.0135); P+=S2*position.x*hw; N=normalize(mix(N2*sign(dot(N2,M)+.001),M,.55)+S2*position.x*.55); vTg=Tn; vHr=vec4(mix(aT.x,aT.y,v),aU.z,aG.w,v); }
`;
// 整幅布：横向也按引导线插值，往下起褶
const SHEET=NODE+`attribute vec4 aS; attribute vec2 aB;
vec3 across(float u,float t){ float k=min(floor(u),aB.y-1.),f=u-k; vec3 a,b,c,e,q; guide(max(k-1.,aB.x),t,a,q); guide(k,t,b,q); guide(k+1.,t,c,q); guide(min(k+2.,aB.y),t,e,q); vec3 m0=(c-a)*.5,m1=(e-b)*.5; float f2=f*f,f3=f2*f; return (2.*f3-3.*f2+1.)*b+(f3-2.*f2+f)*m0+(3.*f2-2.*f3)*c+(f3-f2)*m1; }
vec3 fold(float u,float t){ vec3 p=across(u,t),o=p-uCen; o.y=0.; float v=t/(uK-1.),w=u*4.3+aB.x*2.1+sin(v*2.2+u)*.5; return p+normalize(o)*(.010+(sin(w)+.45*sin(w*2.3+1.))*.024*smoothstep(-.05,.75,v)); }
void place(out vec3 P,out vec3 N){ float u=aS.x,v=aS.y,t=v*(uK-1.); P=fold(u,t); vec3 du=fold(min(u+.10,aB.y),t)-fold(max(u-.10,aB.x),t),dt=fold(u,min(t+.15,uK-1.))-fold(u,max(t-.15,0.)); N=normalize(cross(dt,du)); if(dot(N,P-uCen)<0.) N=-N; vTg=normalize(dt); vHr=vec4(v,.5,fract(u*.37),v); if(nd(aB.x,0.).w<.5) P=vec3(0.,-50.,0.); }
`;
const FRAG=`uniform vec3 uC0,uC1; uniform vec4 uSp; uniform float uSnw,uFi; varying vec3 vTg; varying vec4 vHr;`;
// 沿丝走的高光 + 逆光透亮
const LIT=`
void RE_Hair( const in IncidentLight L, const in vec3 gp, const in vec3 gn, const in vec3 gv, const in vec3 gc, const in PhysicalMaterial m, inout ReflectedLight r ){
  vec3 tg=normalize(vTg+gn*(vHr.z-.5)*.35); float tl=dot(tg,L.direction),nl=dot(gn,L.direction),wr=saturate(nl*.75+.25); vec3 h=normalize(L.direction+gv); float th=dot(tg,h),sn=sqrt(max(0.,1.-th*th));
  r.directDiffuse+=L.color*wr*mix(1.,sqrt(max(0.,1.-tl*tl)),.5)*BRDF_Lambert(m.diffuseColor); r.directSpecular+=L.color*saturate(nl*.9+.35)*(pow(sn,uSp.x)*uSp.y)*mix(vec3(.5),m.diffuseColor*3.,.5);
  float bk=saturate(-dot(gv,L.direction)); r.directSpecular+=L.color*pow(bk,3.)*uSp.z*(.25+.75*vHr.x)*(m.diffuseColor*.8+.05); }
#undef RE_Direct
#define RE_Direct RE_Hair
`;
const fragCommon=(s,o)=>s.replace('#include <common>','#include <common>\n'+FRAG).replace('#include <map_fragment>',`vec4 sm=texture2D(map,vMapUv); { vec2 tx=vMapUv*vec2(256.,512.),q0=dFdx(tx),q1=dFdy(tx); float md=max(0.,.5*log2(max(dot(q0,q0),dot(q1,q1)))); diffuseColor.a*=sm.a*(1.+md*${o.sheet?'.0':'.32'}); }`);
function vert(s,V0,depth){ s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+V0).replace('#include <uv_vertex>','#include <uv_vertex>\n'+(V0===CARD?'vMapUv=vec2(aU.x+(position.x*.5+.5)*aU.y,1.-position.y);':'vMapUv=vec2(aS.z,1.-aS.y);')).replace('#include <begin_vertex>',depth?'vec3 transformed,nn_; place(transformed,nn_);':'vec3 transformed=pp_;'); if(!depth) s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>','vec3 pp_,objectNormal; place(pp_,objectNormal);'); }
// 往镜头这边挪一点点，压在头发上面也看得见（屏幕上的位置不变）
const nearer=(s,k)=>{ if(k) s.vertexShader=s.vertexShader.replace('#include <project_vertex>',`#include <project_vertex>\n{ vec3 q=mvPosition.xyz; q*=1.-${k.toFixed(3)}/max(.6,length(q)); gl_Position=projectionMatrix*vec4(q,1.); }`); };
function material(S,o){ const V0=o.sheet?SHEET:CARD, u={ ...S.u,uC0:{value:new T.Color(o.c0)},uC1:{value:new T.Color(o.c1)},uSp:{value:new T.Vector4(o.shine??40,o.spec??.2,o.back??.3,0)},uSnw:o.snow||{value:0},uFi:U.fill,uWv:{value:new T.Vector4(o.wave?.[0]??6,o.wave?.[1]??.01,o.taper??.3,1)},uClump:{value:o.clump??1},uFace:{value:o.face?1:0} };
  const m=new T.MeshStandardMaterial({ map:o.tex,alphaTest:.42,side:T.DoubleSide,roughness:o.rough??.8,metalness:0,emissive:o.glow||0,envMapIntensity:o.env??1 }), key=(o.sheet?'布':'丝')+(o.glow?'亮':'')+(o.over||'');
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,u); vert(s,V0,false); nearer(s,o.over); s.fragmentShader=fragCommon(s.fragmentShader,o).replace('#include <alphatest_fragment>',`#include <alphatest_fragment>
    { float g=saturate(vHr.x+(vHr.y-.5)*.5); vec3 hc=mix(uC0,uC1,smoothstep(.02,1.,g)); diffuseColor.rgb*=hc*(.35+1.3*sm.r)*(.72+.56*vHr.y)${o.sheet?'':'*mix('+(o.root??.35).toFixed(2)+',1.,smoothstep(0.,.42,vHr.w))'}; }`)
    .replace('#include <normal_fragment_begin>',`vec3 normal=normalize(vNormal); ${o.sheet?'if(dot(normal,vViewPosition)<0.) normal=-normal;':''} vec3 nonPerturbedNormal=normal; float faceDirection=1.; { float up=dot(normal,(viewMatrix*vec4(0.,1.,0.,0.)).xyz); float sk=uSnw*smoothstep(.45,.95,up+.5*(sm.r-.5)+.9*(vHr.z-.62))*smoothstep(.75,.15,vHr.x); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.62,.68,.78),sk*.85); }`)
    .replace('#include <lights_physical_pars_fragment>','#include <lights_physical_pars_fragment>'+(o.sheet?'':LIT)).replace('#include <emissivemap_fragment>',o.glow?'totalEmissiveRadiance*=(.5+sm.r);':'{ float nv=abs(dot(normalize(vViewPosition),normal)); totalEmissiveRadiance+=diffuseColor.rgb*vec3(.86,.96,1.22)*uFi*(.35+.65*nv)+vec3(.12,.19,.32)*pow(1.-nv,2.5)*uFi*2.2*sm.r; }'); }; m.customProgramCacheKey=()=>key+(o.root??.35);
  const dm=new T.MeshDepthMaterial({ map:o.tex,alphaTest:.42,side:T.DoubleSide }); dm.onBeforeCompile=s=>{ Object.assign(s.uniforms,S.u,{ uWv:u.uWv,uClump:u.uClump,uFace:u.uFace }); vert(s,V0,true); }; dm.customProgramCacheKey=()=>key+'影';
  // 剪影：开场纸窗上的影子戏用
  const bk=c=>{ const b=new T.MeshBasicMaterial({ color:c,map:o.tex,alphaTest:.42,side:T.DoubleSide }); b.onBeforeCompile=s=>{ Object.assign(s.uniforms,S.u,{ uWv:u.uWv,uClump:u.uClump,uFace:u.uFace }); vert(s,V0,true); s.fragmentShader=s.fragmentShader.replace('#include <map_fragment>','diffuseColor.a*=texture2D(map,vMapUv).a;'); }; b.customProgramCacheKey=()=>key+'剪'; return b; };
  return { m,dm,bk,wide:k=>{ u.uWv.value.w=k; } }; }
const mesh=(S,g,o)=>{ const M=material(S,o), m=new T.Mesh(g,M.m); m.customDepthMaterial=M.dm; m.frustumCulled=false; m.castShadow=o.cast!==false; m.receiveShadow=true; m.matrixAutoUpdate=false; m.userData.bk=M.bk; m.userData.wide=M.wide; return m; };
// 几个小几何体并成一个
export function merge(L){ const g=new T.BufferGeometry(); L=L.map(q=>q.index?q.toNonIndexed():q); for(const [k,n] of [['position',3],['normal',3],['uv',2]]){ const v=new Float32Array(L.reduce((s,q)=>s+q.attributes[k].array.length,0)); let o=0; for(const q of L){ v.set(q.attributes[k].array,o); o+=q.attributes[k].array.length; } g.setAttribute(k,new T.BufferAttribute(v,n)); } return g; }
// cards: [{ g 引导线, h 另一根, m 混多少, s 种子, x 横偏, y 外偏, w 宽, t0, t1, u, uw, tint, tw 拧 }]
export function cardMesh(S,cards,o){ const sg=o.segs||5, R=seeded(5), g=new T.InstancedBufferGeometry(), p=[],uv=[],ix=[]; for(let i=0;i<=sg;i++){ p.push(-1,i/sg,0,1,i/sg,0); uv.push(0,0,0,0); if(i<sg){ const e=i*2; ix.push(e,e+2,e+1,e+1,e+2,e+3); } } g.setAttribute('position',new T.Float32BufferAttribute(p,3)); g.setAttribute('normal',new T.Float32BufferAttribute(p.map(()=>0),3)); g.setAttribute('uv',new T.Float32BufferAttribute(uv,2)); g.setIndex(ix);
  const L=cards.map(c=>[R(),c]).sort((q,w)=>q[0]-w[0]).map(q=>q[1]), n=L.length, G=new Float32Array(n*4),O=new Float32Array(n*4),Q=new Float32Array(n*4),Z=new Float32Array(n*2); L.forEach((c,i)=>{ G.set([c.g,c.h??c.g,c.m||0,c.s??R()],i*4); O.set([c.x||0,c.y||0,1,c.w],i*4); Q.set([c.u||0,c.uw??.15,c.tint??R(),c.tw||0],i*4); Z.set([c.t0||0,c.t1??1],i*2); });
  g.setAttribute('aG',new T.InstancedBufferAttribute(G,4)); g.setAttribute('aO',new T.InstancedBufferAttribute(O,4)); g.setAttribute('aU',new T.InstancedBufferAttribute(Q,4)); g.setAttribute('aT',new T.InstancedBufferAttribute(Z,2)); g.instanceCount=n;
  const m=mesh(S,g,o); const h=Math.ceil(n*(o.shade??.5)); m.onBeforeShadow=()=>{ g.instanceCount=h; }; m.onAfterShadow=()=>{ g.instanceCount=n; }; return m; }
// panels: [{ i0, i1, u0, u1 }]
export function sheetMesh(S,panels,o){ const g=new T.BufferGeometry(),s=[],b=[],ix=[],rw=o.rows||8,cm=o.cols||3; for(const q of panels){ const nc=(q.i1-q.i0)*cm, e0=s.length/4; for(let r=0;r<=rw;r++) for(let c=0;c<=nc;c++){ s.push(q.i0+c/cm,r/rw,q.u0+(q.u1-q.u0)*c/nc,0); b.push(q.i0,q.i1); if(r<rw&&c<nc){ const e=e0+r*(nc+1)+c; ix.push(e,e+nc+1,e+1,e+1,e+nc+1,e+nc+2); } } } const n=s.length/4; g.setAttribute('position',new T.Float32BufferAttribute(new Float32Array(n*3),3)); g.setAttribute('normal',new T.Float32BufferAttribute(new Float32Array(n*3),3)); g.setAttribute('uv',new T.Float32BufferAttribute(new Float32Array(n*2),2)); g.setAttribute('aS',new T.Float32BufferAttribute(s,4)); g.setAttribute('aB',new T.Float32BufferAttribute(b,2)); g.setIndex(ix); return mesh(S,g,{ ...o,sheet:true }); }
