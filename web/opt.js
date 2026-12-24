// 玩家自己定的：画质、光影、帧率、声音、手感。记在这台设备上
export const store={ get(k){ try{ return localStorage.getItem('jinshen.'+k); }catch{ return null; } },set(k,v){ try{ localStorage.setItem('jinshen.'+k,v); }catch{} } };
export const coarse=matchMedia('(pointer:coarse)').matches;
export const QN=['流畅','标准','高清','极致'], LN=['低','中','高'];
// q 画质、l 光影：-1 自动。fps：0 不限。mus sfx sen：0 到 1。cam 镜头晃动、btn 按键大小：0 1 2
const DEF={ q:-1,l:-1,fps:coarse?60:0,mus:.8,sfx:1,sen:.5,cam:2,vib:1,btn:1,full:coarse?1:0,meter:0 };
export const SET={ ...DEF }; try{ const o=JSON.parse(store.get('set')||'{}'); for(const k in DEF) if(typeof o[k]==='number'&&isFinite(o[k])) SET[k]=o[k]; }catch{}
export const save=()=>store.set('set',JSON.stringify(SET));
// 现在用的档位。tex 原尺寸贴图，geo 细模型，aq al 是自动挑出来的
export const O={ q:1,l:1,aq:1,al:1,tex:false,geo:false,gpu:'' };
const FORCE=/\blow\b/.test(location.hash)?[1,1]:null;
// 手机显卡大概什么档次：0 弱，1 中，2 强。认不出来算中
export function rank(n){ let m; if(m=/Adreno\D*(\d{3})/i.exec(n)){ const k=+m[1]; return k>=820||k>=725&&k<800?2:k>=640?1:0; }
  if(/Immortalis/i.test(n)) return 2; if(m=/Mali-G(\d+)/i.exec(n)){ const k=+m[1]; return k>=710?2:k>=76&&k<100||k>=610?1:0; }
  if(m=/Xclipse\s*(\d+)/i.exec(n)) return +m[1]>=900?2:1; if(/Apple/i.test(n)) return 2; if(/PowerVR|Mali-T|Mali-4|Vivante|VideoCore/i.test(n)) return 0; return 1; }
// 认出显卡，定下自动该用哪一档
export function decide(gl){ try{ const x=gl.getExtension('WEBGL_debug_renderer_info'); O.gpu=String(gl.getParameter(x?x.UNMASKED_RENDERER_WEBGL:gl.RENDERER)); }catch{}
  if(FORCE) [O.aq,O.al]=FORCE; else if(coarse){ const r=rank(O.gpu); O.aq=r; O.al=Math.min(1,r); } else if((navigator.deviceMemory||8)<4) O.aq=O.al=1; else O.aq=O.al=2; use(); O.tex=O.q>1; O.geo=O.q>(coarse?2:1); O.fine=O.q>1; return O; }
export function use(){ O.q=SET.q<0?O.aq:SET.q; O.l=SET.l<0?O.al:SET.l; }
// 贴图和模型跟着画质走，但得重新载入才换
export const stale=()=>(O.q>1)!==O.tex||(O.q>(coarse?2:1))!==O.geo;
// 画布：每个屏幕点最多画几个像素，总共最多多少像素
const RES=coarse?[[1,.75e6],[1.5,1.5e6],[2,2.5e6],[3,4.4e6]]:[[1,1e6],[1,2.1e6],[1.6,3.2e6],[3,8.3e6]];
export function ratio(w,h){ const [m,p]=RES[O.q], d=devicePixelRatio||1; return Math.min(O.q>2?Math.max(d,1.35):d,m,Math.sqrt(p/(w*h))); }
