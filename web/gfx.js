// 画面：模型读取、材质、后期
import * as T from 'three';
export const V=(x=0,y=0,z=0)=>new T.Vector3(x,y,z);
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, mix=(a,b,t)=>a+(b-a)*t, ss=(a,b,x)=>{ const t=clamp((x-a)/(b-a)); return t*t*(3-2*t); }, damp=(a,b,k,dt)=>mix(b,a,Math.exp(-k*dt));
const TL=new T.TextureLoader();
// 手机读减半的大图（assets/s/，由 tools/half.py 生成）
const BIG=new Set(['statue_n','statue_cb','statue_ca','props_n','props_c','people_n','people_c','head_n','head_c','floor_n','floor_c','demon_n','demon_c']); let small=false; export const useSmall=v=>{ small=v; };
export const tex=(u,srgb=false,rep=0,an=4)=>new Promise((ok,no)=>TL.load(small?u.replace(/[^/]+(?=\.webp$)/,n=>BIG.has(n)?'s/'+n:n):u,t=>{ t.colorSpace=srgb?T.SRGBColorSpace:T.NoColorSpace; t.anisotropy=an; if(rep){ t.wrapS=t.wrapT=T.RepeatWrapping; t.repeat.set(rep,rep); } ok(t); },undefined,()=>no(new Error('载入失败 '+u))));
// 读一个几何包：base64 → 解压 → 把按字节平面排的数据排回去（打包见 tools/ship.py）
export async function unpack(url){ const j=await fetch(url).then(r=>{ if(!r.ok) throw new Error('载入失败 '+url); return r.json(); }), z=j._bin; delete j._bin; const s=atob(z.d),u=new Uint8Array(s.length); for(let i=0;i<u.length;i++) u[i]=s.charCodeAt(i); const a=new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); if(z.s<2) return [j,a.buffer]; const o=new Uint8Array(z.n),m=Math.floor(z.n/z.s); let p=0; for(let k=0;k<z.s;k++) for(let i=k,e=m*z.s;i<e;i+=z.s) o[i]=a[p++]; for(;p<z.n;p++) o[p]=a[p]; return [j,o.buffer]; }
export async function pack(base){
  const [j,b]=await unpack(base+'.json'), out={};
  for(const [k,d] of Object.entries(j)){ if(k[0]==='_'){ out[k]=d; continue; }
    const g=new T.BufferGeometry(),q=new Int16Array(b,d.p,d.n*4),p=new Float32Array(d.n*3); for(let i=0;i<d.n;i++) for(let c=0;c<3;c++) p[i*3+c]=q[i*4+c]/32767*d.s+d.c[c];
    g.setAttribute('position',new T.BufferAttribute(p,3)); const nr=new Int8Array(b,d.nr,d.n*4),n3=new Int8Array(d.n*3); for(let i=0;i<d.n;i++) for(let c=0;c<3;c++) n3[i*3+c]=nr[i*4+c]; g.setAttribute('normal',new T.BufferAttribute(n3,3,true));
    g.setAttribute('uv',new T.BufferAttribute(new Uint16Array(b,d.u,d.n*2),2,true)); if(d.u2!==undefined) g.setAttribute('uv1',new T.BufferAttribute(new Uint16Array(b,d.u2,d.n*2),2,true));
    if(d.si!==undefined){ g.setAttribute('skinIndex',new T.BufferAttribute(new Uint8Array(b,d.si,d.n*4),4)); g.setAttribute('skinWeight',new T.BufferAttribute(new Uint8Array(b,d.sw,d.n*4),4,true)); }
    if(d.co!==undefined) g.setAttribute('color',new T.BufferAttribute(new Uint8Array(b,d.co,d.n*4),4,true));
    g.setIndex(new T.BufferAttribute(d.n>65535?new Uint32Array(b,d.ix,d.i):new Uint16Array(b,d.ix,d.i),1)); g.computeBoundingSphere(); g.computeBoundingBox(); g.userData=d; out[k]=g; }
  return out; }
// 左右镜像的几何体：批次里不能用负缩放
export function mirror(g){ const q=g.clone(); q.userData=g.userData; for(const k of ['position','normal']){ const a=q.attributes[k].array; for(let i=0;i<a.length;i+=3) a[i]=-a[i]; } const x=q.index.array; for(let i=0;i<x.length;i+=3){ const t=x[i+1]; x[i+1]=x[i+2]; x[i+2]=t; } q.computeBoundingSphere(); q.computeBoundingBox(); return q; }
export const geos=(p,mir=[])=>{ const o={}; for(const [k,g] of Object.entries(p)){ if(k[0]==='_') continue; o[k]=g; if(mir.includes(k.split('#')[0])) o[k+'-']=mirror(g); } return o; };
// 金刚像、石件通用材质：每个实例用颜色传 (裂纹进度, 积雪, 受击发亮, 溶解)
export const U={ time:{value:0}, snow:{value:1}, glow:{value:new T.Color(2.6,1.15,.22)} };
// 防止个别像素亮到溢出
export function cap(m,v=40){ const f=m.onBeforeCompile; m.onBeforeCompile=(s,r)=>{ if(f) f.call(m,s,r); s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`outgoingLight=min(max(outgoingLight,vec3(0.)),vec3(${v.toFixed(1)}));\n#include <opaque_fragment>`); }; return m; }
export function clay({map,normalMap,orm,glow,rough=1,env=1}){
  const m=new T.MeshStandardMaterial({map,normalMap,roughnessMap:orm,metalnessMap:orm,aoMap:orm,metalness:1,roughness:rough,envMapIntensity:env}); m.userData.glow=glow||U.glow;
  m.onBeforeCompile=s=>{ s.uniforms.uT=U.time; s.uniforms.uG=m.userData.glow; s.uniforms.uSn=U.snow;
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vWp,vWn;').replace('#include <worldpos_vertex>',`#include <worldpos_vertex>
      vec4 wq=vec4(transformed,1.); vec3 wn=objectNormal;
      #ifdef USE_BATCHING
        wq=batchingMatrix*wq; wn=mat3(batchingMatrix)*wn;
      #endif
      vWp=(modelMatrix*wq).xyz; vWn=mat3(modelMatrix)*wn;`);
    s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
      varying vec3 vWp,vWn; uniform float uT,uSn; uniform vec3 uG; float snowK,crk;
      float h3(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
      float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
     .replace('#include <color_fragment>',`if(vColor.a<.99){ float ig=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715)))); if(ig>vColor.a) discard; }`)
     .replace('#include <normal_fragment_maps>',T.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;','crk=mapN.z*.5+.5; mapN.z=sqrt(max(.02,1.-dot(mapN.xy,mapN.xy))); mapN.xy*=normalScale;')+`
        vec3 wN=normalize(inverseTransformDirection(normal,viewMatrix)); float sn=n3(vWp*3.)*.5+n3(vWp*9.)*.3+n3(vWp*31.)*.2;
        snowK=vColor.g*uSn*smoothstep(.42,.70,wN.y*.8+normalize(vWn).y*.35+sn*.42-.16); normal=normalize(mix(normal,normalize((viewMatrix*vec4(normalize(vWn),0.)).xyz),snowK*.75));
        diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.80,.86,.94),snowK);`)
     .replace('#include <metalnessmap_fragment>','#include <metalnessmap_fragment>\n').replace('#include <lights_physical_fragment>','roughnessFactor=max(mix(roughnessFactor,.86,snowK),.26); metalnessFactor*=1.-snowK;\n#include <lights_physical_fragment>')
     .replace('#include <emissivemap_fragment>',`float th=1.04-.92*vColor.r, gl=smoothstep(th-.10,th+.06,crk)*step(.004,vColor.r)*(1.-snowK); float fl=.78+.22*sin(uT*5.+vWp.y*2.+vWp.x*3.)*sin(uT*2.3+vWp.z*2.);
        totalEmissiveRadiance=uG*gl*(.35+1.3*vColor.r)*fl+vec3(1.,.62,.30)*vColor.b*(.35+.65*pow(max(0.,1.-abs(dot(normalize(vViewPosition),normal))),1.5));`); };
  return cap(m); }
// 一个大批次：若干几何体，每个实例自己的矩阵和颜色参数
export class Batch{
  constructor(geos,mat,maxInst){ let v=0,i=0; for(const g of Object.values(geos)){ v+=g.attributes.position.count; i+=g.index.count; } this.m=new T.BatchedMesh(maxInst,v,i,mat); this.m.castShadow=this.m.receiveShadow=true; this.m.frustumCulled=false; this.m.sortObjects=false; this.g={}; for(const [k,g] of Object.entries(geos)) this.g[k]=this.m.addGeometry(g); this.free=[]; this.n=0; this.max=maxInst; }
  add(k,r=0,g=0,b=0,a=1){ let i; if(this.free.length){ i=this.free.pop(); this.m.setGeometryIdAt(i,this.g[k]); this.m.setVisibleAt(i,true); } else { if(this.n>=this.max) return -1; i=this.m.addInstance(this.g[k]); this.n++; } this.set(i,r,g,b,a); return i; }
  geo(i,k){ this.m.setGeometryIdAt(i,this.g[k]); } set(i,r,g,b,a=1){ this.m.setColorAt(i,Batch.c.set(r,g,b,a)); } mat(i,m){ this.m.setMatrixAt(i,m); } show(i,v){ this.m.setVisibleAt(i,v); } del(i){ if(i<0) return; this.m.setVisibleAt(i,false); this.free.push(i); } }
Batch.c=new T.Vector4();
