// 地形核心：装载 wasm、底图小块、河网。主线程和后台线程共用
const HF=262144;
export const unz=async b=>new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());
const pull=async(u,k=0)=>{ for(;;k++) try{ const r=await fetch(u); if(!r.ok) throw new Error(r.status); return await r.arrayBuffer(); }catch(e){ if(k>3) throw new Error('载入失败 '+u,{ cause:e }); await new Promise(r=>setTimeout(r,600*3**k)); } };
export class Core{
  constructor(url){ this.url=url; this.T=new Map(); }     // url(名字) → 带版本号的地址
  async load(){ const [w,l,n]=await Promise.all(['../land.wasm','low.bin','net.bin'].map(k=>pull(this.url(k)))); const { instance }=await WebAssembly.instantiate(w,{}); const e=this.e=instance.exports; this.m=e.memory; e.start(); this.i16(e.mem(0),await unz(l),1028); this.net(await unz(n)); return this; }
  i16(p,u,w){ const n=w*w,d=new Int16Array(this.m.buffer,p,n); for(let i=0;i<n;i++){ const z=u[i]|u[n+i]<<8; d[i]=(z>>>1)^-(z&1); } this.e.undelta(p,w,w); }
  net(u){ const [n,m,k]=new Uint32Array(u.buffer,0,3); let o=12; const pl=(c,s)=>{ const r=new Float64Array(c); let a=0; for(let i=0;i<c;i++){ const z=(u[o+i]|u[o+c+i]<<8|u[o+2*c+i]<<16|u[o+3*c+i]<<24)>>>0; a+=(z>>>1)^-(z&1); r[i]=a*s; } o+=4*c; return r; }, by=c=>{ const r=u.subarray(o,o+c); o+=c; return r; }; const B=this.m.buffer,x=pl(n,.25),z=pl(n,.25),y=pl(n,.125),w=by(n),t=by(n),L=new Float32Array(B,this.e.mem(1),n*4); for(let i=0;i<n;i++){ L[i*4]=x[i]; L[i*4+1]=z[i]; L[i*4+2]=y[i]; L[i*4+3]=w[i]*.5; } new Uint8Array(B,this.e.mem(2),n).set(t); this.P=[]; this.line={ n,L:new Float32Array(L),t:new Uint8Array(t) };
    if(m){ const X=pl(m,.25),Z=pl(m,.25),Y=pl(m,.125),R=pl(m,.25),A=pl(m,1e-4),S=pl(m,1e-3),K=by(m),H=pl(m,1),f=new Float32Array(B,this.e.mem(3),m*8),q=new Int32Array(B,this.e.mem(3),m*8); for(let i=0;i<m;i++){ f.set([X[i],Z[i],Y[i],R[i],A[i],S[i]],i*8); q[i*8+6]=K[i]; q[i*8+7]=H[i]; this.P.push({ i,x:X[i],z:Z[i],y:Y[i],r:R[i],a:A[i],s:S[i],t:K[i],h:H[i]>>>0 }); } } o=o+3&~3; const F=new Float32Array(u.buffer.slice(o,o+k*144)); new Float32Array(B,this.e.mem(4),k*36).set(F); this.K=F; this.e.index_(n,m,k); }
  // 这一片要用到哪几块底图
  need(x0,z0,x1,z1){ const c=v=>Math.max(0,Math.min(7,Math.floor((v+HF)/65536))),L=[]; for(let b=c(z0-900);b<=c(z1+900);b++) for(let a=c(x0-900);a<=c(x1+900);a++) L.push(b*8+a); return L; }
  has(L){ const t=new Int32Array(this.m.buffer,this.e.mem(5),64); return L.every(i=>t[i]>=0); }
  async want(L){ for(;;){ const t=new Int32Array(this.m.buffer,this.e.mem(5),64), M=L.filter(i=>t[i]<0); for(const i of L) if(t[i]>=0) this.e.tuse(i); if(!M.length) return; await Promise.all(M.map(i=>{ let p=this.T.get(i); if(!p){ p=(async()=>{ const u=await unz(await pull(this.url(`t${i>>3}${i&7}.bin`))); this.i16(this.e.tslot(i),u,516); this.e.tdone(i); })().finally(()=>this.T.delete(i)); this.T.set(i,p); } return p; })); } }
  // 问一个点：高、水面、岩、路、冰、底图高、坡、哪一洲、草木、雪
  at(x,z,cut=2){ this.e.prep(x-1,z-1,x+1,z+1); const p=this.e.at(x,z,cut); return new Float32Array(this.m.buffer,p,10); }
}
