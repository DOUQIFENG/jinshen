// 画质自适应：每帧喂一次帧间隔，慢了就省。
// 先降分辨率，按差多少降多少；降到底也不见快，说明卡的不是像素，退回原分辨率，改省环境光遮蔽和一半的阴影更新；
// 还不见快，多半是系统锁了帧（手机省电模式锁 30 帧），全部复原，不再白白把画面弄糊。
const SLOW=21.5, FAST=17.6, N=50;
export class Tune{
  // min 最低降到几成；keep 不许动光影。玩家自己选了档位就少动
  constructor(min=.5,keep=false){ this.min=min; this.keep=keep; this.k=1; this.top=1; this.lite=false; this.ft=16; this.b=[]; this.s=0; this.t=null; this.off=0; }
  // 返回 true 表示画质有变化
  feed(ms){
    this.b.push(ms); this.s+=ms; const n=this.b.length; if(n<N&&(n<12||this.s<2500)) return false;        // 攒够五十帧，或者太慢就攒两秒半
    const b=this.b.sort((x,y)=>x-y), m=n-Math.floor(n*.08); let s=0; for(let i=0;i<m;i++) s+=b[i]; this.b=[]; this.s=0;        // 去掉最慢的几帧，偶尔卡一下不算
    const f=this.ft=s/m, t=this.t,k=this.k,l=this.lite;
    if(f<=SLOW){ this.t=null; if(f<FAST&&k<this.top) this.k=Math.min(this.top,k*1.06); }
    else if(this.off&&f<this.off*1.35) return false;
    else if(t&&t.lite){ this.t=null; if(f>t.f*.92){ this.off=f; if(t.cap) this.lite=false; } }
    else if(k>this.min+.001){ this.off=0; if(!t){ this.t={ f,k,top:this.top }; if(k<1) this.top=Math.max(this.min,k*.96); } this.k=Math.max(this.min,k*Math.min(.94,Math.max(.74,Math.sqrt(18.5/f)))); }
    else { const cap=!!t&&f>t.f*.9; if(cap){ this.k=t.k; this.top=t.top; } if(!l&&!this.keep){ this.lite=true; this.t={ lite:true,f,cap }; } else { this.t=null; this.off=f; } }
    return this.k!==k||this.lite!==l; }
}
