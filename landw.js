// 后台线程：一块一块算地形
import { Core } from './landc.js';
let C=null; const N=33*33*2*4, M=65*65*8;
onmessage=async e=>{ const m=e.data; if(m.init){ const V=m.init; C=new Core(n=>{ const p='assets/w/'+n, q=n[0]==='.'?'assets/'+n.slice(3):p, v=V.ver?.[q]; return V.base+q+(v?'?v='+v:''); }); await C.load(); postMessage({ ok:1 }); return; }
  try{ if(m.S<=8192) await C.want(C.need(m.x,m.z,m.x+m.S,m.z+m.S)); C.e.chunk(m.x,m.z,m.S); const B=C.m.buffer, h=B.slice(C.e.buf(0),C.e.buf(0)+N), n=B.slice(C.e.buf(1),C.e.buf(1)+M), mm=new Float32Array(B,C.e.buf(2),2); postMessage({ k:m.k,h,n,lo:mm[0],hi:mm[1] },[h,n]); }catch(x){ postMessage({ k:m.k,err:String(x) }); } };
