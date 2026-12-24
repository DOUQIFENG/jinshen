// 画面：模型读取、材质、后期
import * as T from 'three';
import { MeshoptDecoder as MD } from './vendor/meshopt_decoder.js';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, mix=(a,b,t)=>a+(b-a)*t, ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a)); return t*t*(3-2*t); }, damp=(a,b,k,dt)=>mix(b,a,Math.exp(-k*dt));
// 贴图：优先 AVIF（assets/x/，由 tools/tex.py 生成），浏览器不认就用 WebP；手机读减半的大图（x/s/ 或 s/）。
// 能用 createImageBitmap 就在后台线程解码，传进显存后立刻放掉内存里的那份。
const BIG=new Set(['statue_n','statue_cb','statue_ca','props_n','props_c','people_n','people_c','head_n','head_c','floor_n','floor_c','demon_n','demon_c','brick_n','brick_c','qian_n','qian_c','props2_n','props2_c','bronze_n','bronze_c','signs']), RAW=new Set(['title','plaque','pine','puff','crack','sky','fan','signs']); let small=false, smallG=false; export const useSmall=(t,g=t)=>{ small=t; smallG=g; };
const OPT={ imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none' }, PNG='iVBORw0KGgoAAAANSUhEUgAAABAAAAAQCAIAAACQkWg2AAAAGUlEQVR42mP8//8/AymAiYFEMKphFAwdAABHpQMNTJRQiAAAAABJRU5ErkJggg==', AVF='AAAAIGZ0eXBhdmlmAAAAAGF2aWZtaWYxbWlhZk1BMUEAAADrbWV0YQAAAAAAAAAhaGRscgAAAAAAAAAAcGljdAAAAAAAAAAAAAAAAAAAAAAOcGl0bQAAAAAAAQAAAB5pbG9jAAAAAEQAAAEAAQAAAAEAAAETAAAAJAAAAChpaW5mAAAAAAABAAAAGmluZmUCAAAAAAEAAGF2MDFDb2xvcgAAAABqaXBycAAAAEtpcGNvAAAAFGlzcGUAAAAAAAAAEAAAABAAAAAQcGl4aQAAAAADCAgIAAAADGF2MUOBIAAAAAAAE2NvbHJuY2x4AAEADQAGgAAAABdpcG1hAAAAAAAAAAEAAQQBAoMEAAAALG1kYXQSAAoIOAz/2kBDQaQyFkXgmMEwkkkkygAAAQA61v5073o9s8A=';
// 拿上白下黑的小图试一遍：AVIF 能不能解，翻转管不管用
let PR=null; const probe=()=>PR||(PR=(async()=>{ const two=i=>{ const c=document.createElement('canvas'); c.width=c.height=16; const x=c.getContext('2d'); x.drawImage(i,0,0); const g=y=>x.getImageData(8,y,1,1).data[0]; return g(3)-g(12); }, img=s=>new Promise((ok,no)=>{ const i=new Image(); i.onload=()=>ok(i); i.onerror=no; i.src=s; }); let av=false,bm=false; try{ av=two(await img('data:image/avif;base64,'+AVF))>150; }catch{} try{ const s=atob(PNG),u=new Uint8Array(s.length); for(let i=0;i<u.length;i++) u[i]=s.charCodeAt(i); bm=two(await createImageBitmap(new Blob([u],{ type:'image/png' }),OPT))<-150; }catch{} return { av,bm }; })());
// 文件地址带上内容指纹（推送时由 tools/stamp.py 写进页面，本地没有就照旧）
export const at=u=>{ const v=globalThis.VER?.[u.replace(/^\.\//,'')]; return v?u+'?v='+v:u; };
// 载入进度：每个文件算一份
export const LD={ n:0,d:0,on:null }; const track=p=>{ LD.n++; return p.then(x=>{ LD.d++; LD.on?.(LD.d/LD.n); return x; }); };
const TL=new T.TextureLoader();
export const tex=(...a)=>track(tex0(...a)), unpack=u=>track(unpack0(u));
// 做一件事，断了隔一会儿自己再试，四次都不行才算断网
export async function again4(f,u){ for(let i=0;;i++) try{ return await f(); }catch(e){ if(i>2) throw new Error('载入失败 '+u,{ cause:e }); await new Promise(r=>setTimeout(r,700*3**i)); } }
export const get=(u,k)=>again4(async()=>{ const r=await fetch(at(u)); if(!r.ok) throw new Error(r.status); return r[k](); },u);
// 先把文件下到浏览器缓存里，不解码：给下一章用。四个一起，低优先级，不跟正在打的这一章抢
export async function ahead(T_,J,X=[]){ const {av}=await probe(), L=[...T_.map(n=>{ const sm=small&&BIG.has(n)?'s/':''; return './assets/'+(RAW.has(n)||n==='title2'?sm+n+'.webp':av?`x/${sm}${n}.avif`:sm+n+'.webp'); }),...J.map(n=>'./assets/'+(smallG?'s/':'')+n+'.json'),...X]; let i=0; const lane=async()=>{ while(i<L.length) await fetch(at(L[i++]),{ priority:'low' }).then(r=>r.arrayBuffer()).catch(()=>{}); }; await Promise.all([lane(),lane(),lane(),lane()]); return L; }
async function tex0(u,srgb=false,rep=0,an=4){ const {av,bm}=await probe(), n=u.match(/([^/]+)\.webp$/)[1], sm=small&&BIG.has(n)?'s/':''; u=RAW.has(n)?u.replace(/[^/]+$/,sm+'$&'):u.replace(/[^/]+$/,av?`x/${sm}${n}.avif`:sm+'$&'); let t;
  if(bm){ const b=await createImageBitmap(await get(u,'blob'),OPT); t=new T.Texture(b); t.flipY=false; t.needsUpdate=true; t.onUpdate=()=>{ t.onUpdate=null; b.close(); }; } else t=await again4(()=>new Promise((ok,no)=>TL.load(at(u),ok,undefined,no)),u);
  t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace; t.anisotropy=an; if(rep){ t.wrapS=t.wrapT=T.RepeatWrapping; t.repeat.set(rep,rep); } return t; }
// 同一张图换个平铺方式再用一次：共用显存里那份，不重新上传
export const again=t=>{ const q=t.clone(); q.onUpdate=null; q.version=1; return q; };
// 读一个几何包：base64 → 解压 → meshopt 解码，摊成一整块，偏移写回目录（打包见 tools/mesh.mjs）。手机读 assets/s/ 里的减面版
const AT={ p:8,nr:4,u:4,u2:4,si:4,sw:4,co:4,ba:4,bl:4 };
async function unpack0(url){ if(smallG) url=url.replace(/[^/]+$/,'s/$&'); const [j]=await Promise.all([get(url,'json'),MD.ready]), z=j._bin; delete j._bin; const s=atob(z.d),u=new Uint8Array(s.length); for(let i=0;i<u.length;i++) u[i]=s.charCodeAt(i); const a=new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
  let n=0; const L=[]; for(const [k,d] of Object.entries(j)){ if(k[0]==='_') continue; for(const q in AT) if(d[q]){ L.push([d,q,n,d.n,AT[q]]); n+=d.n*AT[q]; } const w=d.n>65535?4:2; L.push([d,'ix',n,d.i,w]); n+=d.i*w+3&~3; if(d.sx){ L.push([d,'sx',n,d.sn,w]); n+=d.sn*w+3&~3; } }
  const o=new Uint8Array(n); for(const [d,q,at,c,w] of L){ const [f,l]=d[q], src=a.subarray(f,f+l), dst=o.subarray(at,at+c*w); if(q==='ix'||q==='sx') MD.decodeIndexBuffer(dst,c,w,src); else MD.decodeVertexBuffer(dst,c,w,src); d[q]=at; } return [j,o.buffer]; }
export async function pack(base){
  const [j,b]=await unpack(base+'.json'), out={};
  for(const [k,d] of Object.entries(j)){ if(k[0]==='_'){ out[k]=d; continue; }
    const g=new T.BufferGeometry(),q=new Int16Array(b,d.p,d.n*4),p=new Float32Array(d.n*3); for(let i=0;i<d.n;i++) for(let c=0;c<3;c++) p[i*3+c]=q[i*4+c]/32767*d.s+d.c[c];
    g.setAttribute('position',new T.BufferAttribute(p,3)); const nr=new Int8Array(b,d.nr,d.n*4),n3=new Int8Array(d.n*3); for(let i=0;i<d.n;i++) for(let c=0;c<3;c++) n3[i*3+c]=nr[i*4+c]; g.setAttribute('normal',new T.BufferAttribute(n3,3,true));
    g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(b,d.u,d.n*2),2,true)); if(d.u2!==undefined) g.setAttribute('uv1',new T.BufferAttribute(new Uint16Array(b,d.u2,d.n*2),2,true));
    if(d.si!==undefined){ g.setAttribute('skinIndex',new T.BufferAttribute(new Uint8Array(b,d.si,d.n*4),4)); g.setAttribute('skinWeight',new T.BufferAttribute(new Uint8Array(b,d.sw,d.n*4),4,true)); }
    if(d.co!==undefined) g.setAttribute('color',new T.BufferAttribute(new Uint8Array(b,d.co,d.n*4),4,true));
    g.setIndex(new T.BufferAttribute(d.n>65535?new Uint32Array(b,d.ix,d.i):new Uint16Array(b,d.ix,d.i),1)); g.computeBoundingSphere(); g.computeBoundingBox(); g.userData=d; if(d.sx!==undefined) d.cx=d.n>65535?new Uint32Array(b,d.sx,d.sn):new Uint16Array(b,d.sx,d.sn); out[k]=g; }
  return out; }
// 只留粗索引用到的顶点，做成一个小几何体（投影子用）
export function coarse(g,flip=false){ const x=g.userData.cx; if(!x) return null; const M=new Map(),L=[],ix=new Uint16Array(x.length); for(let i=0;i<x.length;i++){ let t=M.get(x[i]); if(t===undefined){ M.set(x[i],t=L.length); L.push(x[i]); } ix[i]=t; } if(flip) for(let i=0;i<ix.length;i+=3){ const t=ix[i+1]; ix[i+1]=ix[i+2]; ix[i+2]=t; } const q=new T.BufferGeometry(); for(const [k,a] of Object.entries(g.attributes)){ const s=a.itemSize,v=new a.array.constructor(L.length*s); L.forEach((o,i)=>{ for(let c=0;c<s;c++) v[i*s+c]=a.array[o*s+c]; }); q.setAttribute(k,new T.BufferAttribute(v,s,a.normalized)); } q.setIndex(new T.BufferAttribute(ix,1)); return q; }
// 左右镜像的几何体：批次里不能用负缩放
export function mirror(g){ const q=g.clone(); q.userData=g.userData; for(const k of ['position','normal']){ const a=q.attributes[k].array; for(let i=0;i<a.length;i+=3) a[i]=-a[i]; } const x=q.index.array; for(let i=0;i<x.length;i+=3){ const t=x[i+1]; x[i+1]=x[i+2]; x[i+2]=t; } q.computeBoundingSphere(); q.computeBoundingBox(); q.flip=true; return q; }
export const geos=(p,mir=[])=>{ const o={}; for(const [k,g] of Object.entries(p)){ if(k[0]==='_') continue; o[k]=g; if(mir.includes(k.split('#')[0])) o[k+'-']=mirror(g); } return o; };
// 金刚像、石件通用材质：每个实例用颜色传 (裂纹进度, 积雪, 受击发亮, 溶解)
export const U={ time:{value:0}, fill:{value:.05}, snow:{value:1}, glow:{value:new T.Color(2.6,1.15,.22)} };
// 挡在镜头前的东西打成细网点：a 是主角，b 是正在挨打的那个（w 是力度）。贴着镜头的也化开
export const HE={ a:{ value:new T.Vector4() },b:{ value:new T.Vector4() } };
export const PEEKD='bool peekD(float k){ return k<.99&&fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))>k*.90+.09; }';
export const PEEK=PEEKD+'uniform vec4 uHe,uHf; float peekL(vec3 P,vec4 h,float g,float a,float b){ if(h.w<.02) return 1.; vec3 ab=h.xyz-cameraPosition; float L=length(ab); vec3 d=ab/L,p=P-cameraPosition; float t=dot(p,d); return t<L-g?mix(1.,smoothstep(a,b,length(p-d*max(t,0.))),min(1.,h.w)):1.; } float peekN(vec3 P,float a,float b){ return uHe.w<.02?1.:smoothstep(a,b,length(P-cameraPosition)); }';
export function peek(m,near=[1.1,2.7],r=[.46,1.0]){ const ob=m.onBeforeCompile, key=m.customProgramCacheKey(); m.onBeforeCompile=s=>{ ob(s); s.uniforms.uHe=HE.a; s.uniforms.uHf=HE.b; s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\n'+PEEK).replace('#include <clipping_planes_fragment>',`if(uHe.w>.02&&peekD(min(peekN(vWp,${near.map(v=>v.toFixed(2))}),min(peekL(vWp,uHe,1.,${r.map(v=>v.toFixed(2))}),peekL(vWp,uHf,1.,.40,.80))))) discard;\n#include <clipping_planes_fragment>`); }; m.customProgramCacheKey=()=>'peek5'+near+r+key; return m; }
// 防止个别像素亮到溢出
export function cap(m,v=40,key=''){ const f=m.onBeforeCompile, k='cap'+v+key+(Object.hasOwn(m,'customProgramCacheKey')?m.customProgramCacheKey():f?f.toString():''); m.customProgramCacheKey=()=>k; m.onBeforeCompile=(s,r)=>{ if(f) f.call(m,s,r); s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`outgoingLight=min(max(outgoingLight,vec3(0.)),vec3(${v.toFixed(1)}));\n#include <opaque_fragment>`); }; return m; }
export function clay({map,normalMap,orm,glow,rough=1,env=1,scars=0}){
  const m=new T.MeshStandardMaterial({map,normalMap,roughnessMap:orm,metalnessMap:orm,aoMap:orm,metalness:1,roughness:rough,envMapIntensity:env}); m.userData.glow=glow||U.glow; if(scars) m.userData.sc=new Scars(scars);
  m.onBeforeCompile=s=>{ s.uniforms.uT=U.time; s.uniforms.uG=m.userData.glow; s.uniforms.uSn=U.snow; const K=m.userData.sc; if(K){ s.uniforms.uSc=K.u; s.uniforms.uSi=K.v; }
    s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nvarying vec3 vWp,vWn;${K?' varying vec3 vLp; flat varying float vId;':''}`).replace('#include <worldpos_vertex>',`#include <worldpos_vertex>
${K?'      vLp=position; vId=getIndirectIndex(gl_DrawID);\n':''}      vec4 wq=vec4(transformed,1.); vec3 wn=objectNormal;
      #ifdef USE_BATCHING
        wq=batchingMatrix*wq; wn=mat3(batchingMatrix)*wn;
      #endif
      vWp=(modelMatrix*wq).xyz; vWn=mat3(modelMatrix)*wn;`);
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec3 vWp,vWn; uniform float uT,uSn; uniform vec3 uG; float snowK,crk,scM=0.,scH=0.,scC=0.,scE=0.,scR=0.;${K?` varying vec3 vLp; flat varying float vId; uniform vec4 uSc[${K.n}],uSi[${K.n}];`:''}
      float h3(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
      vec3 hitGlow(float b,float r){ return b>=2.?vec3(.22,.62,1.)*(b-2.)*(.10+1.5*r*r):b<.4?vec3(1.,.62,.30)*b*(.10+1.35*pow(r,2.2)):vec3(1.,.58,.26)*min(b,1.)*(.012+.85*pow(r,4.))+vec3(1.,.70,.42)*smoothstep(1.15,1.9,b)*(.16+.9*pow(r,1.6)); } // 小值：石件能抓的提示；中间：被打中；2 以上：这一掌能接
      vec3 bmp(vec3 p,vec3 N,float h){ vec3 dx=dFdx(p),dy=dFdy(p),a=cross(dy,N),b=cross(N,dx); float t=dot(dx,a); return normalize(abs(t)*N-sign(t)*(dFdx(h)*a+dFdy(h)*b)+vec3(1e-7)); }`)
     .replace('#include <color_fragment>',`float al=vColor.a*smoothstep(.75,2.1,vViewPosition.z); if(al<.99){ float ig=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(ig>al) discard; }`)
     .replace('#include <normal_fragment_maps>',T.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;','crk=mapN.z*.5+.5; mapN.z=sqrt(max(.02,1.-dot(mapN.xy,mapN.xy))); mapN.xy*=normalScale;')+`
        vec3 wN=normalize(inverseTransformDirection(normal,viewMatrix)); float sn=n3(vWp*3.)*.5+n3(vWp*9.)*.3+n3(vWp*31.)*.2;
        snowK=vColor.g*uSn*smoothstep(.42,.70,wN.y*.8+normalize(vWn).y*.35+sn*.42-.16); normal=normalize(mix(normal,normalize((viewMatrix*vec4(normalize(vWn),0.)).xyz),snowK*.75));
        ${K?`{ float nz=-1.; for(int i=0;i<${K.n};i++){ if(abs(vId-uSi[i].x)>.5) continue; float R=uSc[i].w; vec3 ev=vLp-uSc[i].xyz; float d=length(ev); if(d>R*3.4) continue; if(nz<0.) nz=n3(vLp*6.5)*.55+n3(vLp*17.)*.30+n3(vLp*41.)*.15; float cw=uSi[i].w; if(cw>.5){ float yy=floor(cw/1024.); vec2 f=vec2(cw-1.-yy*1024.,yy)/511.5-1.; vec3 b=vec3(f,1.-abs(f.x)-abs(f.y)); if(b.z<0.) b.xy=(1.-abs(b.yx))*vec2(b.x<0.?-1.:1.,b.y<0.?-1.:1.); float q=d/(R*1.15), x=dot(ev,normalize(b))/(R*.40)+(nz-.5)*.7+.3*q*q, c=floor(x), s=abs(x-c-.5), w=max(0.,.36-.34*q*q)*(.75+.5*h3(vec3(c,3.,7.))); if(q<1.05&&abs(x)<2.&&w>.02){ float k=smoothstep(w+.05,w-.05,s); scM=max(scM,k); scE=max(scE,k*smoothstep(w,w*.25,s)); scR=max(scR,k*smoothstep(w*.55,w*.9,s)); } } else { float e=d/R+(nz-.5)*1.5, k=1.-smoothstep(.72,.86,e); scM=max(scM,k); scE=max(scE,k*(1.-smoothstep(.25,.78,e))); scR=max(scR,smoothstep(.60,.70,e)*k); } float far=1.-smoothstep(.4,3.2,d/R+(nz-.5)*.8); scC=max(scC,far*uSi[i].z); scH=max(scH,uSi[i].y*far); }
          if(scM>.001){ float g=n3(vLp*23.); scR*=1.-smoothstep(.12,.30,scE); normal=bmp(-vViewPosition,normal,-.034*scM-.055*scE+.020*g*scM); vec3 cl=mix(vec3(.20,.115,.062),vec3(.44,.29,.165),nz)*(.50+.85*g)*(1.-.62*scE); cl=mix(cl,vec3(.66,.58,.46),scR*.85); diffuseColor.rgb=mix(diffuseColor.rgb,cl,scM); snowK*=1.-scM; } diffuseColor.rgb*=1.-.80*(1.-scM)*smoothstep(1.02-.95*scC-.08,1.02-.95*scC+.05,crk)*step(.02,scC); }`:''}
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.86,.94),snowK);`)
     .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n').replace('#include <lights_physical_fragment>','roughnessFactor=max(mix(roughnessFactor,.9,max(snowK,scM)),.26); metalnessFactor*=1.-max(snowK,scM);\n#include <lights_physical_fragment>')
     .replace('#include <emissivemap_fragment>',`float cR=max(vColor.r,min(.97,scH*.95)), th=1.04-.92*cR, gl=smoothstep(th-.10,th+.06,crk)*step(.004,cR)*(1.-snowK); float fl=.78+.22*sin(uT*5.+vWp.y*2.+vWp.x*3.)*sin(uT*2.3+vWp.z*2.);
        totalEmissiveRadiance=uG*gl*(.35+1.3*vColor.r+2.4*scH)*fl+uG*scH*scH*(.62*scM+.030)+hitGlow(vColor.b,max(0.,1.-abs(dot(normalize(vViewPosition),normal))));`); };
  return cap(m,40,'clay'+scars); }
// 命中留下的坑：每块石胎的局部坐标，跟着那一段走。u=(x,y,z,半径) v=(实例号,余热,裂纹,爪痕的横向：0 是砸出来的坑)
export class Scars{ constructor(n){ this.n=n; this.i=0; const f=()=>({ value:Array.from({ length:n },()=>new T.Vector4(0,0,0,0)) }); this.u=f(); this.v=f(); for(const q of this.v.value) q.x=-9; }
  add(id,p,r,crack=.5,heat=1,cw=0){ const u=this.u.value,v=this.v.value; for(let k=0;k<this.n;k++) if(v[k].x===id&&Math.hypot(u[k].x-p.x,u[k].y-p.y,u[k].z-p.z)<u[k].w*.75){ u[k].w=Math.min(Math.max(u[k].w,r)*1.12,r*1.7); if(v[k].w){ v[k].w=0; u[k].w*=.72; } v[k].y=heat; v[k].z=Math.min(.9,v[k].z+crack*.4); return; } const k=this.i=(this.i+1)%this.n; u[k].set(p.x,p.y,p.z,r); v[k].set(id,heat,crack,cw); }
  del(id){ for(const q of this.v.value) if(q.x===id) q.x=-9; } clear(){ for(const q of this.v.value) q.x=-9; } update(dt){ for(const q of this.v.value) if(q.y>0) q.y=Math.max(0,q.y-dt*(.5+q.y*2.6)); } }
// 一个大批次：若干几何体，每个实例自己的矩阵和颜色参数。投影子时临时换成粗模
export class Batch{
  constructor(geos,mat,maxInst){ let v=0,i=0; const C={}; for(const [k,g] of Object.entries(geos)){ v+=g.attributes.position.count; i+=g.index.count; const c=coarse(g,g.flip); if(c){ C[k]=c; v+=c.attributes.position.count; i+=c.index.count; } } const M=this.m=new T.BatchedMesh(maxInst,v,i,mat); M.castShadow=M.receiveShadow=true; M.frustumCulled=false; M.sortObjects=false; this.g={}; this.src=geos; this.sc=mat.userData.sc||null; const lo=[]; for(const [k,g] of Object.entries(geos)){ const id=this.g[k]=M.addGeometry(g); lo[id]=C[k]?M.addGeometry(C[k]):id; } this.free=[]; this.n=0; this.max=maxInst; M._initColorsTexture();   // 还没有实例也先带上颜色，不然着色器编译时缺一项
    const I=M._instanceInfo, sv=[], f=M.onBeforeShadow; M.onBeforeShadow=function(...a){ for(let i=0;i<I.length;i++){ const q=I[i]; sv[i]=q.geometryIndex; q.geometryIndex=lo[sv[i]]??sv[i]; } f.apply(M,a); for(let i=0;i<I.length;i++) I[i].geometryIndex=sv[i]; }; }
  add(k,r=0,g=0,b=0,a=1){ let i; if(this.free.length){ i=this.free.pop(); this.m.setGeometryIdAt(i,this.g[k]); this.m.setVisibleAt(i,true); } else { if(this.n>=this.max) return -1; i=this.m.addInstance(this.g[k]); this.n++; } this.set(i,r,g,b,a); return i; }
  geo(i,k){ this.m.setGeometryIdAt(i,this.g[k]); } set(i,r,g,b,a=1){ this.m.setColorAt(i,Batch.c.set(r,g,b,a)); } mat(i,m){ this.m.setMatrixAt(i,m); } show(i,v){ this.m.setVisibleAt(i,v); } del(i){ if(i<0) return; this.m.setVisibleAt(i,false); this.free.push(i); this.sc?.del(i); } }
Batch.c=new T.Vector4();
// 只在投影子那一遍出现的网格：正常画面里一个三角形也不画
export function shadowOnly(m){ const o=m.geometry,g=m.geometry=new T.BufferGeometry(); for(const k in o.attributes) g.setAttribute(k,o.attributes[k]); g.setIndex(o.index); g.boundingSphere=o.boundingSphere; m.castShadow=true; m.onBeforeShadow=()=>g.setDrawRange(0,Infinity); m.onBeforeRender=()=>g.setDrawRange(0,0); return m; }
// 细模和粗模的索引接成一条，正常画面用前半，影子用后半（蒙皮模型用）
export function twoIndex(m){ const g=m.geometry,c=g.userData.cx; if(!c) return m; let n=g.userData.n0; if(n===undefined){ const a=g.index.array,x=new a.constructor((n=g.userData.n0=a.length)+c.length); x.set(a); x.set(c,n); g.setIndex(new T.BufferAttribute(x,1)); g.setDrawRange(0,n); } m.onBeforeShadow=()=>g.setDrawRange(n,c.length); m.onAfterShadow=()=>g.setDrawRange(0,n); return m; }
// 影子图换个大小
export function shadowSize(l,n){ const s=l.shadow; if(s.mapSize.x===n) return; s.mapSize.set(n,n); s.map?.dispose(); s.map=null; }
// 几块摆在一起的几何体拼成一块：L=[[几何体,x,y,z],…]
export function join(L){ let n=0,m=0; for(const [g] of L){ n+=g.attributes.position.count; m+=g.index.count; } const o=new T.BufferGeometry(), x=n>65535?new Uint32Array(m):new Uint16Array(m); for(const [k,a] of Object.entries(L[0][0].attributes)) o.setAttribute(k,new T.BufferAttribute(new a.array.constructor(n*a.itemSize),a.itemSize,a.normalized)); let v=0,i=0; for(const [g,dx,dy,dz] of L){ for(const k in g.attributes) o.attributes[k].array.set(g.attributes[k].array,v*g.attributes[k].itemSize); const p=o.attributes.position.array,c=g.attributes.position.count; for(let j=v;j<v+c;j++){ p[j*3]+=dx; p[j*3+1]+=dy; p[j*3+2]+=dz; } for(let j=0;j<g.index.count;j++) x[i++]=g.index.array[j]+v; v+=c; } o.setIndex(new T.BufferAttribute(x,1)); o.computeBoundingSphere(); return o; }
