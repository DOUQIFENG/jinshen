// 十八铜人：外形、骨骼、握棍、姿势、碎壳，和壳里的人
import * as T from 'three';
import { PEEKD, V, clamp, mix, ss, damp, pack, tex, cap, clay, Batch, twoIndex, U } from './gfx.js';
import { Skel, Body, P, lerpP, PN, OF, EASE, Feet, arc } from './rig.js';
const D=Math.PI/180, TAU=Math.PI*2, R=Math.random, rr=(a,b)=>a+(b-a)*R(), UP=V(0,1,0), Z=V(0,0,1);
const _a=V(),_b=V(),_c=V(),_d=V(),_e=V(),_f=V(),_s=V(1,1,1),_q=new T.Quaternion(),_r=new T.Quaternion(),_m=new T.Matrix4(),_n=new T.Matrix4();
export const NR=18, STAFF=1.92;
// 一根棍上的两只手：右手在 r，左手沿 d 方向隔 g 米，右手离棍尾 s 米
const K=(r,d,g=.56,s=.45)=>{ const l=Math.hypot(...d); return { R:r,L:r.map((v,i)=>v+d[i]/l*g),w:d.map(v=>v/l),lf:s,rf:0 }; }, ONE=(r,d,s,L,le=[1,-.5,-.6])=>({ R:r,w:d,lf:s,rf:1,L,le });
const RE=[-.75,-.55,-.8], LE=[.75,-.6,-.45];
export const REST=P(null,{ h:[0,-.02,0],hr:[0,0,0],s:[3,0,0],n:[-2,0,0],le:LE,re:RE,lh:[0,0,0],rh:[0,0,0],FL:[.135,.095,.03],FR:[-.135,.095,-.01],fl:[0,12,0],fr:[0,-12,0],...ONE([-.36,1.10,.13],[0,1,0],1.10,[.035,1.24,.26]) });
// 端着棍围上来：左脚在前，棍尖对着人
export const THUMP=P(REST,{ h:[0,-.03,0],...ONE([-.36,1.30,.13],[0,1,0],1.10,[.035,1.44,.26]) });
export const GUARD=P(REST,{ h:[0,-.13,-.02],hr:[8,-22,0],s:[12,-16,0],n:[-14,34,0],FL:[.15,.095,.26],FR:[-.21,.095,-.24],fl:[0,8,0],fr:[0,-52,0],...K([-.22,.98,.04],[.30,.20,.92],.58,.42) });
const G=(o,b=GUARD)=>P(b,o);
export const POSE={
  rest:REST, guard:GUARD,
  // 走一步时的中间样子：一条腿提起来
  stepL:G({ h:[.02,-.07,.02],FL:[.14,.30,.20],fl:[24,8,0] }), stepR:G({ h:[-.02,-.07,.02],FR:[-.17,.30,.04],fr:[24,-30,0] }),
  // 劈：举起来，仰到底，砸下去
  chop1:G({ h:[0,-.07,-.05],hr:[2,-14,0],s:[-2,-14,0],n:[-4,26,0],FL:[.15,.095,.24],...K([-.20,1.34,.10],[.18,.95,-.26],.46,.30) }),
  chop2:G({ h:[0,-.03,-.10],hr:[-8,-6,0],s:[-22,-8,0],n:[14,10,0],FL:[.15,.16,.30],fl:[-6,8,0],...K([-.10,1.86,-.08],[.16,.36,-.92],.44,.26) }),
  lock:G({ h:[0,-.22,-.06],hr:[4,0,0],s:[-6,8,0],n:[-6,0,0],FL:[.17,.095,.46],FR:[-.21,.095,-.36],fl:[0,6,0],fr:[22,-40,0],...K([-.08,1.20,.34],[.04,.42,.91],.42,.30) }),
  chop3:G({ h:[0,-.30,.18],hr:[26,0,0],s:[36,4,0],n:[-38,0,0],FL:[.17,.095,.56],FR:[-.21,.095,-.34],fl:[0,6,0],fr:[22,-40,0],...K([-.07,.86,.42],[.10,-.34,.93],.42,.28) }),
  // 扫腿：拧到右后，贴着地抡过来
  sweep1:G({ h:[-.03,-.22,-.04],hr:[10,-34,0],s:[16,-40,0],n:[-10,58,0],...K([-.18,.98,.10],[-.84,-.34,-.42],.44,.30) }),
  sweep2:G({ h:[-.05,-.32,-.05],hr:[12,-46,0],s:[20,-50,0],n:[-12,74,0],...K([-.24,.92,.00],[-.70,-.34,-.62],.44,.28) }),
  sweep3:G({ h:[0,-.40,.10],hr:[20,-4,0],s:[28,-4,0],n:[-22,8,0],FL:[.20,.095,.42],FR:[-.24,.095,-.30],...K([-.08,.82,.36],[-.10,-.44,.89],.44,.28) }),
  sweep4:G({ h:[.05,-.36,.08],hr:[14,34,0],s:[20,44,0],n:[-10,-46,0],FL:[.20,.095,.42],FR:[-.24,.095,-.30],...K([.18,.90,.26],[.88,-.30,.36],.44,.28) }),
  // 捅：抽回来，送出去
  jab1:G({ h:[-.02,-.16,-.10],hr:[6,-34,0],s:[10,-32,0],n:[-8,58,0],...K([-.30,1.10,-.24],[.34,.10,.93],.58,.50) }),
  jab2:G({ h:[-.03,-.22,-.16],hr:[4,-42,0],s:[6,-38,0],n:[-4,72,0],FL:[.15,.12,.24],...K([-.34,1.12,-.36],[.36,.06,.93],.60,.42) }),
  jab3:G({ h:[.02,-.26,.24],hr:[16,14,0],s:[18,20,0],n:[-24,-26,0],FL:[.16,.095,.64],FR:[-.20,.095,-.42],fr:[26,-34,0],...K([-.04,1.16,.46],[.02,.02,1],.26,.24) }),
  // 架住、压下去：四个人把棍插到一处
  pin1:G({ h:[0,-.05,-.06],hr:[-2,-20,0],s:[-6,-20,0],n:[0,36,0],...K([-.24,1.42,-.10],[.24,.34,.90],.52,.36) }),
  pin3:G({ h:[0,-.34,.18],hr:[24,0,0],s:[30,4,0],n:[-34,0,0],FL:[.17,.095,.52],FR:[-.21,.095,-.36],fr:[20,-40,0],...K([-.06,1.04,.40],[.04,-.30,.95],.36,.24) }),
  // 横棍挡在身前
  block:G({ h:[0,-.16,-.06],hr:[2,-6,0],s:[4,-6,0],n:[-4,8,0],...K([-.40,1.22,.34],[.98,.18,.06],.72,.58) }),
  // 挨打
  hitA:G({ h:[.10,-.16,-.18],hr:[-8,26,-10],s:[-14,52,-16],n:[10,24,-26],FL:[.20,.095,.16],FR:[-.26,.095,-.46],...ONE([.02,1.10,.40],[.80,.50,.30],.8,[.74,1.42,-.02],[.6,-.3,-1]) }),
  hitB:G({ h:[-.10,-.16,-.18],hr:[-8,-30,10],s:[-14,-54,16],n:[10,-24,26],FL:[.20,.095,.30],FR:[-.30,.095,-.40],...ONE([-.78,1.30,-.10],[-.50,.80,-.20],.8,[.10,1.06,.42],[1,-.4,-.5]) }),
  hitC:G({ h:[0,-.26,-.24],hr:[30,0,0],s:[56,0,0],n:[10,0,0],FL:[.18,.095,.24],FR:[-.24,.095,-.50],...K([-.22,.74,.36],[.86,.42,.22],.46,.42) }),
  // 一拳捣在肚子上，整个人折起来；从下往上一爪，下巴朝天
  fold:G({ h:[0,-.06,-.26],hr:[34,0,0],s:[62,0,0],n:[22,0,0],FL:[.18,.24,.40],FR:[-.18,.18,.28],fl:[-34,8,0],fr:[-28,-8,0],...ONE([-.44,1.00,.66],[-.5,.5,.6],.8,[.42,1.04,.70],[1,-.4,-.4]) }),
  upper:G({ h:[0,.06,-.16],hr:[-26,8,0],s:[-34,10,0],n:[-36,0,0],FL:[.18,.24,.30],FR:[-.18,.16,-.04],fl:[26,8,0],fr:[38,-10,0],...ONE([-.70,1.42,.20],[-.6,.7,-.1],.8,[.70,1.50,.16],[.7,-.2,-1]) }),
  // 飞出去、仰面躺着、趴着、爬起来
  fly:G({ h:[0,-.16,-.10],hr:[-40,0,0],s:[-20,0,0],n:[22,0,0],FL:[.22,.40,.52],FR:[-.20,.52,.34],fl:[-34,8,0],fr:[-30,-8,0],...ONE([-.62,1.42,.06],[-.4,.2,.9],.9,[.62,1.40,.10],[.5,-.2,-1]) }),
  lie:G({ h:[0,-.82,-.10],hr:[-86,0,0],s:[-4,0,0],n:[6,14,0],FL:[.20,.14,.72],FR:[-.17,.30,.50],fl:[-64,18,0],fr:[-44,-10,0],...ONE([-.62,.16,-.46],[-.2,.02,1],.9,[.64,.14,-.58],[.6,.6,-.3]) }),
  face:G({ h:[0,-.83,.02],hr:[84,0,0],s:[4,0,0],n:[-14,30,0],FL:[.18,.14,-.78],FR:[-.16,.14,-.80],fl:[76,0,0],fr:[76,0,0],...ONE([-.52,.13,.86],[-.6,.02,.8],.9,[.40,.12,.96],[.8,.3,-.4]) }),
  knee:G({ h:[0,-.46,-.02],hr:[14,-8,0],s:[26,-6,0],n:[-18,8,0],FL:[.17,.095,.28],FR:[-.16,.11,-.36],fr:[62,-6,0],...ONE([-.36,.98,.30],[.06,1,-.06],1.0,[.20,.66,.36],[.8,.1,-.5]) }),
  // 被人攥着脚脖子提起来：直挺挺一根
  stiff:P(REST,{ h:[0,0,0],hr:[0,0,0],s:[-3,0,0],n:[4,0,0],FL:[.075,.070,.0],FR:[-.075,.070,.0],fl:[34,0,0],fr:[34,0,0],L:[.24,.92,.05],R:[-.24,.92,.05],le:[1,-.1,-.6],re:[-1,-.1,-.6],lf:0,rf:2 }),
  // 叠罗汉：底下的扎马步，上头的踩在肩上
  base:G({ h:[0,-.30,0],hr:[4,0,0],s:[6,0,0],n:[-6,0,0],FL:[.34,.095,.06],FR:[-.34,.095,.06],fl:[0,30,0],fr:[0,-30,0],...K([-.36,.98,.30],[.99,.04,.10],.72,.58) }),
  baseLow:G({ h:[0,-.42,.06],hr:[14,18,0],s:[20,26,0],n:[-16,-30,0],FL:[.36,.095,.10],FR:[-.36,.095,.02],fl:[0,30,0],fr:[0,-30,0],...K([.10,.82,.32],[.82,-.32,.46],.46,.28) }),
  baseLow0:G({ h:[0,-.38,-.02],hr:[8,-22,0],s:[12,-34,0],n:[-8,44,0],FL:[.36,.095,.06],FR:[-.36,.095,.06],fl:[0,30,0],fr:[0,-30,0],...K([-.20,.92,.06],[-.72,-.36,-.58],.46,.28) }),
  up:G({ h:[0,-.10,0],hr:[4,-10,0],s:[8,-10,0],n:[-2,18,0],FL:[.22,.095,.05],FR:[-.22,.095,-.02],fl:[0,20,0],fr:[0,-20,0],...K([-.24,1.02,.08],[.30,.10,.94],.58,.42) }),
  upJab:G({ h:[0,-.20,.14],hr:[20,12,0],s:[28,16,0],n:[-20,-18,0],FL:[.22,.095,.05],FR:[-.22,.095,-.02],fl:[0,20,0],fr:[0,-20,0],...K([-.06,1.02,.46],[.02,-.46,.89],.28,.24) }),
  upJab0:G({ h:[0,-.06,-.08],hr:[-4,-26,0],s:[-4,-30,0],n:[6,48,0],FL:[.22,.095,.05],FR:[-.22,.095,-.02],fl:[0,20,0],fr:[0,-20,0],...K([-.32,1.22,-.28],[.32,-.12,.93],.58,.46) }),
  upChop:G({ h:[0,-.42,.20],hr:[42,0,0],s:[50,4,0],n:[-34,0,0],FL:[.22,.095,.05],FR:[-.22,.095,-.02],fl:[0,20,0],fr:[0,-20,0],...K([-.07,.52,.62],[.04,-.88,.47],.40,.24) }),
  // 塔尖那个蹲下蓄劲，被底下的人掷出来，半空里举着棍
  coil:G({ h:[0,-.44,-.04],hr:[30,0,0],s:[36,-10,0],n:[-30,8,0],FL:[.20,.095,.05],FR:[-.20,.095,-.02],fl:[0,20,0],fr:[0,-20,0],...K([-.26,.86,.02],[.30,.30,.90],.55,.40) }),
  dive:G({ h:[0,-.10,-.06],hr:[-10,0,0],s:[-26,-6,0],n:[22,0,0],FL:[.16,.52,.36],FR:[-.16,.62,-.10],fl:[20,8,0],fr:[50,-8,0],...K([-.10,1.92,-.10],[.12,.30,-.94],.44,.26) }),
  // 底下的人兜起手往上送
  heave:G({ h:[0,-.16,.04],hr:[-6,0,0],s:[-16,0,0],n:[14,0,0],FL:[.34,.095,.06],FR:[-.34,.095,.06],fl:[0,30,0],fr:[0,-30,0],...K([-.36,1.62,.40],[.99,.04,.10],.72,.58) }),
  // 倒了以后的散架样
  tumble:G({ h:[0,-.20,0],hr:[20,0,10],s:[30,20,0],n:[10,-20,0],FL:[.26,.55,.34],FR:[-.24,.62,.05],fl:[10,0,0],fr:[30,0,0],...ONE([-.60,1.30,.36],[-.6,.5,.6],.9,[.62,1.50,-.10],[.4,-.2,-1]) }),
};
// 壳里的人：跪下喘、爬、坐着、合十
const H0={ lf:0,rf:2,lh:[0,0,0],rh:[0,0,0] };
export const MAN={
  drop:P(REST,{ ...H0,h:[0,-.50,-.04],hr:[24,0,0],s:[48,0,0],n:[6,0,0],FL:[.12,.10,-.34],FR:[-.12,.10,-.38],fl:[66,0,0],fr:[66,0,0],L:[.22,.13,.44],R:[-.20,.13,.42],le:[1,.1,-.4],re:[-1,.1,-.4],lh:[62,0,0],rh:[62,0,0] }),
  crawlA:P(REST,{ ...H0,h:[.03,-.50,.0],hr:[62,6,0],s:[20,8,0],n:[-34,0,0],FL:[.11,.09,-.62],FR:[-.12,.10,-.30],fl:[74,0,0],fr:[70,0,0],L:[.18,.10,.44],R:[-.22,.10,.74],le:[1,.1,-.3],re:[-1,.1,-.3],lh:[66,0,0],rh:[66,0,0] }),
  crawlB:P(REST,{ ...H0,h:[-.03,-.50,.0],hr:[62,-6,0],s:[20,-8,0],n:[-34,0,0],FL:[.12,.10,-.30],FR:[-.11,.09,-.62],fl:[70,0,0],fr:[74,0,0],L:[.22,.10,.74],R:[-.18,.10,.44],le:[1,.1,-.3],re:[-1,.1,-.3],lh:[66,0,0],rh:[66,0,0] }),
  // 靠墙缩着坐
  sit:P(REST,{ ...H0,h:[0,-.80,-.12],hr:[-8,0,0],s:[44,0,0],n:[22,0,0],FL:[.085,.05,.26],FR:[-.080,.05,.22],fl:[0,4,0],fr:[0,-4,0],L:[-.02,.36,.40],R:[.02,.31,.40],le:[1,-.2,.2],re:[-1,-.2,.2] }),
  look:P(REST,{ ...H0,h:[0,-.80,-.14],hr:[-16,0,0],s:[8,0,0],n:[-16,0,0],FL:[.10,.05,.36],FR:[-.13,.05,.24],fl:[0,8,0],fr:[0,-8,0],L:[.26,.06,-.34],R:[-.28,.06,-.36],le:[.8,.1,-1],re:[-.8,.1,-1],lh:[40,0,0],rh:[40,0,0] }),
  // 往后缩，拿胳膊挡
  cower:P(REST,{ ...H0,h:[0,-.80,-.18],hr:[-20,8,0],s:[14,10,0],n:[6,16,0],FL:[.10,.05,.30],FR:[-.13,.05,.20],fl:[0,8,0],fr:[0,-8,0],L:[.10,.98,.36],R:[-.28,.06,-.40],le:[1,-.3,-.1],re:[-.8,.1,-1],rh:[40,0,0] }),
  // 指给他看
  point:P(REST,{ ...H0,h:[0,-.55,-.02],hr:[2,6,0],s:[6,14,0],n:[-6,30,0],FL:[.13,.10,-.32],FR:[-.12,.10,-.36],fl:[66,0,0],fr:[66,0,0],R:[-.14,.52,.24],L:[.62,1.28,.30],re:[-1,-.3,-.4],le:[1,-.4,-.3],lh:[0,-40,0] }),
  // 递馒头
  give:P(REST,{ ...H0,h:[0,-.55,.02],hr:[6,0,0],s:[12,0,0],n:[-14,0,0],FL:[.13,.10,-.28],FR:[-.12,.10,-.32],fl:[66,0,0],fr:[66,0,0],L:[.052,.84,.50],R:[-.052,.84,.50],le:[.8,-.7,-.2],re:[-.8,-.7,-.2],lh:[0,-80,16],rh:[0,-80,16] }),
  kneel:P(REST,{ ...H0,h:[0,-.55,-.02],hr:[2,0,0],s:[14,0,0],n:[4,0,0],FL:[.13,.10,-.32],FR:[-.12,.10,-.36],fl:[66,0,0],fr:[66,0,0],L:[.14,.52,.26],R:[-.14,.52,.26],le:[1,-.3,-.4],re:[-1,-.3,-.4] }),
  tuck:P(REST,{ ...H0,h:[0,-.55,-.02],hr:[2,0,0],s:[20,8,0],n:[10,8,0],FL:[.13,.10,-.32],FR:[-.12,.10,-.36],fl:[66,0,0],fr:[66,0,0],L:[.04,.96,.14],R:[-.10,.94,.16],le:[1,-.5,-.1],re:[-1,-.5,-.1] }),
  run1:P(REST,{ ...H0,h:[0,-.10,.02],hr:[16,-10,0],s:[18,-12,0],n:[-18,14,0],FL:[.10,.12,.52],FR:[-.10,.36,-.50],fl:[-14,0,0],fr:[64,0,0],L:[.26,1.02,-.26],R:[-.20,1.16,.38],le:[.5,-.3,-1],re:[-.5,-.6,-.6] }),
  run2:P(REST,{ ...H0,h:[0,-.10,.02],hr:[16,10,0],s:[18,12,0],n:[-18,-14,0],FL:[.10,.36,-.50],FR:[-.10,.12,.52],fl:[64,0,0],fr:[-14,0,0],L:[.20,1.16,.38],R:[-.26,1.02,-.26],le:[.5,-.6,-.6],re:[-.5,-.3,-1] }),
  stand:P(REST,{ ...H0,h:[0,-.03,0],s:[10,0,0],n:[4,0,0],L:[.24,.92,.08],R:[-.24,.92,.08],le:[1,-.1,-.7],re:[-1,-.1,-.7] }),
  // 双手抡槌：举起来、敲下去；吓得仰面一跌
  beat0:P(REST,{ h:[0,-.06,-.02],hr:[0,-8,0],s:[-4,-16,0],n:[2,22,0],FL:[.16,.095,.20],FR:[-.18,.095,-.18],fl:[0,8,0],fr:[0,-36,0],...K([-.17,1.44,.14],[.10,.70,-.70],.18,.10),le:[.7,-.6,.2],re:[-1,-.3,-.2] }),
  beat1:P(REST,{ h:[0,-.12,.08],hr:[8,4,0],s:[18,6,0],n:[-12,-6,0],FL:[.16,.095,.26],FR:[-.18,.095,-.18],fl:[0,8,0],fr:[8,-36,0],...K([-.07,1.04,.42],[.06,.24,.97],.18,.10),le:[.7,-.8,-.2],re:[-.9,-.5,-.4] }),
  flop:P(REST,{ ...H0,h:[0,-.80,-.22],hr:[-48,0,0],s:[4,0,0],n:[30,0,0],FL:[.20,.10,.50],FR:[-.17,.22,.46],fl:[-24,14,0],fr:[-30,-10,0],L:[.34,.10,-.52],R:[-.36,.12,-.48],le:[1,.1,-.6],re:[-1,.1,-.6] }),
  // 坐在蒲团上敲木鱼
  fish0:P(REST,{ ...H0,h:[0,-.80,-.02],hr:[-4,0,0],s:[14,0,0],n:[10,0,0],FL:[-.12,.07,.30],FR:[.12,.09,.24],fl:[0,60,0],fr:[0,-60,0],L:[.12,.52,.30],R:[-.16,1.02,.40],le:[1,-.5,-.2],re:[-1,-.3,-.3] }),
  fish1:P(REST,{ ...H0,h:[0,-.80,-.02],hr:[-4,0,0],s:[17,4,0],n:[12,0,0],FL:[-.12,.07,.30],FR:[.12,.09,.24],fl:[0,60,0],fr:[0,-60,0],L:[.12,.52,.30],R:[-.13,.70,.50],le:[1,-.5,-.2],re:[-1,-.3,-.3] }),
};
const SHO={ L:V(.222,1.505,-.015),R:V(-.222,1.505,-.015) };
// 两只手都落在棍上：手心对准握点，拳头顺着棍转
class Arms extends Body{
  constructor(r,g,ef){ super(r,{ spine:['spine','chest'],neck:['neck','head'] }); this.kup=true; this.g=V(...g); this.ef=V(...ef); const n=V(this.ef.y,-this.ef.x,0).normalize(); this.H={}; for(const s of ['L','R']){ const x=s==='L'?1:-1, e=V(this.ef.x*x,this.ef.y,this.ef.z).normalize(), gg=V(this.g.x*x,this.g.y,this.g.z); const z=Z.clone(), y=e.clone().addScaledVector(z,-e.dot(z)).normalize(), X=V().crossVectors(y,z); this.H[s]={ g:gg,inv:new T.Matrix4().makeBasis(X,y,z).invert(),e }; } this.S0=V(); this.S1=V(); }
  solve(p){ super.solve(p); const one=p[OF.rf], A=this.S0, B=this.S1; if(one>1.5) return; const w=OF.w, L=_a.set(p[OF.L],p[OF.L+1],p[OF.L+2]).clone(), Rg=_b.set(p[OF.R],p[OF.R+1],p[OF.R+2]).clone(), k=clamp(one), ax=V().copy(L).sub(Rg); const l=ax.length(); const wv=V(p[w],p[w+1],p[w+2]); if(l<.05) ax.copy(wv); else ax.divideScalar(l); if(k>0) ax.multiplyScalar(1-k).addScaledVector(wv,k); if(ax.lengthSq()<1e-6) ax.set(0,1,0); ax.normalize();
    this.hold('R',Rg,ax); if(k<.5) this.hold('L',L,ax); A.copy(Rg).addScaledVector(ax,-p[OF.lf]); B.copy(ax); const f=this.floor??.03; if(f>-9){ const e=A.y+ax.y*STAFF; if(A.y<f&&ax.y>.35) A.addScaledVector(ax,(f-A.y)/ax.y); else if(e<f&&ax.y<-.35) A.addScaledVector(ax,-(f-e)/-ax.y); else if(A.y<f||e<f) A.y+=f-Math.min(A.y,e); } }
  hold(s,G,ax){ const l=this.limb['a'+s],S=this.p['arm'+s],h=this.H[s],po=OF[s==='L'?'le':'re'], pole=V(this.pp[po],this.pp[po+1],this.pp[po+2]), q=this.q['hand'+s], f=V(); for(let i=0;i<2;i++){ f.copy(this.p['hand'+s]).sub(this.p['fore'+s]).normalize(); const y=_c.copy(f).addScaledVector(ax,-f.dot(ax)); if(y.lengthSq()<.02) y.copy(pole).addScaledVector(ax,-pole.dot(ax)); y.normalize(); const X=_d.crossVectors(y,ax); q.setFromRotationMatrix(_m.makeBasis(X,y,ax).multiply(h.inv)); const W=_e.copy(h.g).applyQuaternion(q); this.ik(l,S,_f.copy(G).sub(W),pole.clone()); } const k='hand'+s; q.setFromRotationMatrix(_m.makeBasis(_d.crossVectors(_c.copy(f.copy(this.p[k]).sub(this.p['fore'+s]).normalize()).addScaledVector(ax,-f.dot(ax)).normalize(),ax),_c,ax).multiply(h.inv)); }
  run(p){ this.pp=p; this.solve(p); } }
// 几个带骨骼的几何体拼成一个（壳加一张脸）
function fuse(L){ let n=0,m=0,c=0; for(const g of L){ n+=g.attributes.position.count; m+=g.index.count; c+=g.userData.cx?.length||0; } const o=new T.BufferGeometry(); for(const [k,a] of Object.entries(L[0].attributes)){ const b=new a.array.constructor(n*a.itemSize); let v=0; for(const g of L){ b.set(g.attributes[k].array,v); v+=g.attributes[k].array.length; } o.setAttribute(k,new T.BufferAttribute(b,a.itemSize,a.normalized)); } const x=new Uint16Array(m),y=new Uint16Array(c); let v=0,i=0,j=0; for(const g of L){ for(const t of g.index.array) x[i++]=t+v; for(const t of g.userData.cx||[]) y[j++]=t+v; v+=g.attributes.position.count; } o.setIndex(new T.BufferAttribute(x,1)); o.userData={ cx:c?y:null }; o.computeBoundingSphere(); o.computeBoundingBox(); return o; }
const CORE=`varying vec3 vWp,vBp; varying float vCr,vEd; varying vec3 vWn;`;
export class Crew{
  static async load(b='./assets/'){ const [p,c,n,o]=await Promise.all([pack(b+'bronze'),tex(b+'bronze_c.webp',true),tex(b+'bronze_n.webp'),tex(b+'bronze_o.webp')]); return { p,c,n,o }; }
  constructor(A,S,{ low=false,n=18,he=null }={}){ this.he=he||{ value:new T.Vector4() }; this.A=A; this.S=S; this.low=low; const p=A.p; this.geo=['headA','headB'].map(h=>{ const g=fuse([p.shell,p[h]]); g.setAttribute('aRg',g.attributes.color); g.deleteAttribute('color'); return g; }); this.inG=p.inner; this.J=p._bronze.joints; { const h=this.J.find(j=>j.n==='head').p; this.ep=V(h[0]+.0335,h[1]+.134,h[2]+.080); } this.im=new T.MeshStandardMaterial({ map:A.c,normalMap:A.n,roughnessMap:A.o,aoMap:A.o,metalness:0,roughness:1 }); this.im.color.setRGB(1.25,1.2,1.15); this.im.onBeforeCompile=s=>{ s.uniforms.uFi=U.fill; s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nuniform float uFi;').replace('#include <normal_fragment_maps>',T.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;','mapN.z=sqrt(max(.02,1.-dot(mapN.xy,mapN.xy))); mapN.xy*=normalScale;')).replace('#include <emissivemap_fragment>','totalEmissiveRadiance=diffuseColor.rgb*vec3(.86,.96,1.2)*uFi*(.2+.8*saturate(dot(normalize(vViewPosition),normal)))*.8;'); }; cap(this.im,40,'inner');
    this.sm=new T.InstancedMesh(this.staffGeo(),this.staffMat(),n+2); this.sm.castShadow=this.sm.receiveShadow=true; this.sm.frustumCulled=false; this.sm.count=n+2; for(let i=0;i<n+2;i++) this.sm.setMatrixAt(i,_m.makeScale(0,0,0)); S.add(this.sm); this.plates(); this.L=[]; for(let i=0;i<n;i++) this.L.push(new Man(this,i)); }
  staffGeo(){ const g=new T.LatheGeometry([[.0,0],[.020,.002],[.0215,.012],[.0205,.05],[.0185,.052],[.0175,.20],[.0165,.96],[.0175,1.72],[.0185,1.868],[.0205,1.870],[.0215,1.908],[.020,1.918],[.0,1.92]].map(q=>new T.Vector2(...q)),7); g.translate(0,-STAFF/2,0); return g; }
  staffMat(){ const m=new T.MeshStandardMaterial({ color:0xffffff,roughness:.6 }); m.onBeforeCompile=s=>{ s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vSp;').replace('#include <begin_vertex>','#include <begin_vertex>\nvSp=vec3(position.x,position.y+.96,position.z+float(gl_InstanceID)*3.7);'); s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\nvarying vec3 vSp; float hs(vec2 p){ return fract(sin(dot(p,vec2(12.98,78.2)))*43758.5); } float ns(vec2 x){ vec2 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y); } float fe;`).replace('#include <color_fragment>','float gr=ns(vec2(vSp.x*160.+vSp.z*90.,vSp.y*7.))*.6+ns(vec2(vSp.x*420.+vSp.z*200.,vSp.y*22.))*.4; fe=step(1.868,vSp.y)+step(vSp.y,.052); diffuseColor.rgb=mix(mix(vec3(.10,.050,.022),vec3(.30,.165,.075),gr),vec3(.55,.36,.16)*(.6+.5*gr),fe); diffuseColor.rgb*=1.-.45*smoothstep(.06,.0,abs(abs(vSp.y-.7)-.28))*(1.-fe);').replace('#include <metalnessmap_fragment>','float metalnessFactor=fe*.9;').replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.62-.2*gr,.34,fe);'); }; return cap(m,40,'staff'); }
  // 一个铜人自己的材质：哪几块碎了、裂到什么程度、挨打的地方发亮
  mat(){ const A=this.A, m=new T.MeshStandardMaterial({ map:A.c,normalMap:A.n,roughnessMap:A.o,metalnessMap:A.o,aoMap:A.o,metalness:1,roughness:1,side:T.DoubleSide }), u=m.userData.u={ uBk:{ value:0 },uCr:{ value:new Float32Array(NR) },uH:{ value:new T.Vector4() },uGl:{ value:0 },uEy:{ value:0 },uSeed:{ value:R()*9 },uGn:{ value:0 },uFl:{ value:0 },uFd:{ value:1 },uGo:{ value:[0,1,2].map(()=>new T.Vector4(0,-9,0,-1)) },uGd:{ value:[0,1,2].map(()=>V(1,0,0)) },uGb:{ value:[0,1,2].map(()=>V(0,1,0)) } }; m.color.setRGB(1.55,1.45,1.35); m.normalScale.set(1.1,1.1); m.shadowSide=T.FrontSide;
    m.onBeforeCompile=s=>{ Object.assign(s.uniforms,u); s.uniforms.uFi=U.fill;  s.uniforms.uEp={ value:this.ep }; s.vertexShader=s.vertexShader.replace('#include <common>',`#include <common>\nattribute vec4 aRg; uniform int uBk; uniform float uCr[${NR}]; ${CORE}`).replace('#include <worldpos_vertex>','#include <worldpos_vertex>\nvBp=position; vWp=(modelMatrix*vec4(transformed,1.)).xyz; vWn=mat3(modelMatrix)*objectNormal; { int rg=int(aRg.r*255.+.5),nb=int(aRg.b*255.+.5); vCr=uCr[rg]; vEd=aRg.g>.5&&((uBk>>nb)&1)==1?1.:0.; if(((uBk>>rg)&1)==1) gl_Position=vec4(2.,2.,2.,1.); }');
      s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>\n${CORE} ${PEEKD} uniform vec4 uH; uniform float uFd; uniform vec3 uEp; uniform float uGl,uEy,uFi,uSeed,uFl; uniform vec4 uGo[3]; uniform vec3 uGd[3],uGb[3]; float crk,gHot,gCut,gLip; float h3(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); } float n3(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`)
        .replace('#include <color_fragment>',`if(uFd<.99&&peekD(uFd)) discard;\n#include <color_fragment>`)
        .replace('#include <normal_fragment_maps>',T.ShaderChunk.normal_fragment_maps.replace('mapN.xy *= normalScale;','crk=mapN.z*.5+.5; mapN.z=sqrt(max(.02,1.-dot(mapN.xy,mapN.xy))); mapN.xy*=normalScale;')+`
          float ins=gl_FrontFacing?0.:1., tn=n3(vBp*7.+uSeed), line=smoothstep(1.02-.95*vCr-.07,1.02-.95*vCr+.05,crk)*step(.02,vCr), ed=smoothstep(.62,.86,vEd+(n3(vBp*60.)-.5)*.34);
          gHot=gCut=gLip=0.; for(int i=0;i<3;i++){ if(uGo[i].w<0.) continue; vec3 e=vBp-uGo[i].xyz; if(dot(e,e)>.06) continue; float x=dot(e,uGd[i])/.17,y=dot(e,uGb[i])/.038+.9*x*x-.35; if(abs(y)>2.||abs(x)>1.) continue; float k=floor(y),q=abs(y-k-.5),w=(1.-x*x)*(.17+.07*sin(k*5.+uSeed))*smoothstep(1.,.8,abs(x+.12*sin(k*3.7))); float c=smoothstep(w,w*.45,q); gCut=max(gCut,c); gLip=max(gLip,smoothstep(w+.17,w,q)*(1.-c)*step(.03,w)); gHot=max(gHot,smoothstep(w+.10,w*.2,q)*uGo[i].w); }
          diffuseColor.rgb*=mix(.74,1.22,tn); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.012,.010,.008),line*.92); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(1.15,.74,.36),max(ed,gLip*.85)); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.03,.018,.010),gCut*.9); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.045,.036,.026),ins);`)
        .replace('#include <lights_physical_fragment>','roughnessFactor=mix(roughnessFactor,.95,max(ins,line)); roughnessFactor=clamp(mix(roughnessFactor,.36,ed),.25,1.); metalnessFactor*=(1.-ins)*(1.-line);\n#include <lights_physical_fragment>')
        .replace('#include <emissivemap_fragment>',`{ float rm=max(0.,1.-abs(dot(normalize(vViewPosition),normal))), d=length(vWp-uH.xyz); totalEmissiveRadiance=vec3(1.,.55,.22)*uH.w*(1.2*exp(-d*d*16.)+.16*pow(rm,3.))+vec3(1.,.62,.30)*uGl*(.05+1.3*pow(rm,2.4))+vec3(1.,.66,.34)*uFl*(.035+.34*pow(rm,1.6))+vec3(3.4,.92,.14)*gHot*gHot*(1.-ins)+diffuseColor.rgb*vec3(.86,.96,1.22)*uFi*(.25+.75*(1.-rm))*(1.-ins)*.9; if(uEy>.01){ vec3 e=(vec3(abs(vBp.x),vBp.yz)-uEp)*vec3(1.,1.55,.8); float g=smoothstep(.0185,.004,length(e)); totalEmissiveRadiance+=mix(vec3(2.6,1.15,.34),vec3(5.,.75,.12),clamp(uGl,0.,1.))*g*g*uEy*(.8+.2*sin(uSeed*7.+uFi*0.)); } }`); }; return cap(m,40,'bronze'); }
  // 从壳上切下来的铜片：外面一层带刻字的铜皮，里头是黑的，边上有厚度
  plates(){ const g=this.A.p.shell, P0=g.attributes.position.array,N=g.attributes.normal.array,U0=g.attributes.uv.array,X=g.index.array,C=g.attributes.color.array, by=Array.from({ length:NR },()=>[]); for(const [src,off] of [[g,0]]) for(let i=0;i<X.length;i+=3) by[C[X[i]*4]].push(i/3); this.pg=[]; const G_={}; const make=(P0,N,U0,X,T0,id,rg)=>{ const M=new Map(),pos=[],nor=[],uv=[],ix=[],E=new Map(), v=(i,s)=>{ const k=i*2+(s?1:0); let t=M.get(k); if(t===undefined){ M.set(k,t=pos.length/3); const f=s?-.011:0; pos.push(P0[i*3]+N[i*3]/127*f,P0[i*3+1]+N[i*3+1]/127*f,P0[i*3+2]+N[i*3+2]/127*f); nor.push(...[0,1,2].map(c=>s?-N[i*3+c]:N[i*3+c])); uv.push(U0[i*2],U0[i*2+1]); } return t; };
        for(const t of T0){ const a=X[t*3],b=X[t*3+1],c=X[t*3+2]; ix.push(v(a),v(b),v(c),v(c,1),v(b,1),v(a,1)); for(const [p,q] of [[a,b],[b,c],[c,a]]){ const k=p<q?p*65536+q:q*65536+p; E.has(k)?E.set(k,null):E.set(k,[p,q]); } } for(const e of E.values()) if(e){ const [p,q]=e; ix.push(v(p),v(p,1),v(q),v(q),v(p,1),v(q,1)); }
        const c=[0,0,0],n=pos.length/3; for(let i=0;i<pos.length;i++) c[i%3]+=pos[i]/n; const o=new T.BufferGeometry(),f=new Float32Array(pos.length); for(let i=0;i<pos.length;i++) f[i]=pos[i]-c[i%3]; o.setAttribute('position',new T.BufferAttribute(f,3)); o.setAttribute('normal',new T.BufferAttribute(new Int8Array(nor),3,true)); o.setAttribute('uv',new T.BufferAttribute(new Uint16Array(uv),2,true)); o.setIndex(new T.BufferAttribute(new Uint16Array(ix),1)); o.computeBoundingSphere(); o.computeBoundingBox(); o.userData={}; G_[id]=o; const h=[]; for(const d of [[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1],[1,1,0],[-1,1,0],[1,-1,0],[-1,-1,0],[0,1,1],[0,-1,-1]]){ let b=-1e9,j=0; for(let i=0;i<f.length;i+=3){ const e=f[i]*d[0]+f[i+1]*d[1]+f[i+2]*d[2]; if(e>b){ b=e; j=i; } } h.push(f[j],f[j+1],f[j+2]); } this.pg.push({ id,rg,c:V(...c),h,r:o.boundingSphere.radius }); };
    const cen=t=>{ const o=[0,0,0]; for(let k=0;k<3;k++) for(let c=0;c<3;c++) o[c]+=P0[X[t*3+k]*3+c]/3; return o; }; for(let r=1;r<NR;r++){ const L=by[r]; if(!L.length) continue; const k=this.low?1:({ 3:3,4:2,6:2,7:2,16:2,17:2 }[r]||(L.length>150?2:1)), Cn=L.map(cen); let S_=[Cn[0]]; while(S_.length<k){ let b=0,bi=0; Cn.forEach((p,i)=>{ const d=Math.min(...S_.map(s=>Math.hypot(p[0]-s[0],p[1]-s[1],p[2]-s[2]))); if(d>b){ b=d; bi=i; } }); S_.push(Cn[bi]); } const Q=S_.map(()=>[]); L.forEach((t,i)=>{ let b=9,bi=0; S_.forEach((s,j)=>{ const d=Math.hypot(Cn[i][0]-s[0],Cn[i][1]-s[1],Cn[i][2]-s[2])+.03*Math.sin(Cn[i][0]*90+Cn[i][1]*70); if(d<b){ b=d; bi=j; } }); Q[bi].push(t); }); Q.forEach((q,j)=>{ if(q.length>3) make(P0,N,U0,X,q,`p${r}_${j}`,r); }); }
    // 头：整个带走一张脸
    for(const [i,h] of ['headA','headB'].entries()){ const q=this.A.p[h],Y=q.index.array,Pq=q.attributes.position.array; const F=[],Bk=[]; for(let t=0;t<Y.length/3;t++){ const z=(Pq[Y[t*3]*3+2]+Pq[Y[t*3+1]*3+2]+Pq[Y[t*3+2]*3+2])/3; (z>.012?F:Bk).push(t); } make(Pq,q.attributes.normal.array,q.attributes.uv.array,Y,F,`h${i}_0`,0); make(Pq,q.attributes.normal.array,q.attributes.uv.array,Y,Bk,`h${i}_1`,0); }
    const m=clay({ map:this.A.c,normalMap:this.A.n,orm:this.A.o,env:1.2 }); m.color.setRGB(1.5,1.4,1.3); this.pb=new Batch(G_,m,this.low?110:190); this.S.add(this.pb.m); }
  staff(i,m){ this.sm.setMatrixAt(i,m); this.sm.instanceMatrix.needsUpdate=true; }
}
export class Man{
  constructor(C,i){ this.C=C; this.i=i; this.k=i%2; this.mt=C.mat(); this.u=this.mt.userData.u; this.sk=new Skel(C.geo[this.k],this.mt,C.J); this.mesh=this.sk.mesh; twoIndex(this.mesh); const n=this.inn=new T.SkinnedMesh(C.inG,C.im); n.castShadow=n.receiveShadow=true; n.frustumCulled=false; n.visible=false; this.sk.root.add(n); n.bind(this.mesh.skeleton,this.mesh.bindMatrix); this.root=this.sk.root; C.S.add(this.root); const B=C.A.p._bronze; this.body=new Arms(this.sk.rest,B.grip,B.ef);
    const S=this.mesh.skeleton,u=S.update.bind(S); this.dirty=2; S.update=()=>{ if(this.dirty>0){ u(); this.dirty--; } };
    this.sc=.97+.075*((i*7)%5)/4; this.root.scale.setScalar(this.sc); this.pos=V(); this.yaw=0; this.cur=new Float32Array(REST); this.a=new Float32Array(REST); this.b=REST; this.out=new Float32Array(PN); this.feet=new Feet(this.body,{ h:.095,up:.035,reach:.20,turn:26,dur:.12,lift:.09,fast:4.6,lag:.30,skim:.10,lk:.8 }); this.t=1; this.d=1; this.e=EASE.s; this.q=[]; this.imp=V(); this.impV=V(); this.qd=V(); this.gone=false; this.reset(); }
  reset(){ this.hp=this.max=60; this.u.uBk.value=0; this.u.uCr.value.fill(0); this.u.uH.value.w=0; this.u.uGl.value=0; this.u.uEy.value=0; this.eye=0; this.mesh.visible=true; this.inn.visible=false; this.root.visible=true; this.has=true; this.hid=false; this.rq=null; this.q.length=0; this.imp.set(0,0,0); this.impV.set(0,0,0); this.free=false; this.snap=this.qt=this.qa=0; this.feet?.reset(); this.slack=false; this.u.uFl.value=0; this.u.uGn.value=0; for(const g of this.u.uGo.value) g.w=-1; this.hy=this.hyT=0; this.sk.b.head.scale.setScalar(1); this.set(REST); }
  // 把头扭向 (x,z)
  gaze(x,z,k=1){ let a=Math.atan2(x-this.pos.x,z-this.pos.z)-this.yaw; a=((a+Math.PI)%TAU+TAU)%TAU-Math.PI; this.hyT=clamp(a/D,-74,74)*k; }
  // 立刻摆成某个样子
  set(p){ this.cur.set(p); this.a.set(p); this.b=p; this.t=this.d=1; this.q.length=0; this.dirty=2; this.mv=true; }
  // 用 d 秒走到姿势 p；后面还可以排队
  to(p,d=.16,e='o3'){ this.q.length=0; this.go(p,d,e); } then(p,d=.16,e='s',w=0){ this.q.push([p,d,e,w]); return this; }
  go(p,d,e){ this.a.set(this.cur); this.b=p; this.t=0; this.d=Math.max(.001,d); this.e=EASE[e]||EASE.s; }
  busy(){ return this.t<this.d||this.q.length>0; }
  update(dt){ if(this.gone) return; let mv=false; if(this.t<this.d){ this.t=Math.min(this.d,this.t+dt); const u=this.e(this.t/this.d); lerpP(this.cur,this.a,this.b,u); arc(this.cur,this.a,this.b,clamp(u,0,1),SHO); mv=true; } else if(this.q.length){ const n=this.q[0]; if(n[3]>0) n[3]-=dt; else { this.q.shift(); this.go(n[0],n[1],n[2]); mv=true; } }
    const I=this.imp,W=this.impV; if(I.lengthSq()+W.lengthSq()>.004){ W.addScaledVector(I,-210*dt); W.multiplyScalar(Math.exp(-13*dt)); I.addScaledVector(W,dt); mv=true; } else if(I.x||I.z){ I.set(0,0,0); W.set(0,0,0); mv=true; } const H=this.u.uH.value; if(H.w>0) H.w=Math.max(0,H.w-dt*(1.2+H.w*7)); this.u.uGl.value=Math.max(0,this.u.uGl.value-dt*4); for(const g of this.u.uGo.value) if(g.w>0) g.w=Math.max(0,g.w-dt*1.1); { const e=this.u.uEy; e.value+=(this.eye-e.value)*Math.min(1,dt*7); }
    const hd=this.hyT-this.hy; if(Math.abs(hd)>.3){ this.hy+=hd*Math.min(1,dt*16); mv=true; } if(mv||this.mv||this.live||this.fm){ const B=this.body,o=this.out; B.add.s.set(I.x,this.hy*.16,I.z); B.add.n.set(-I.x*.5,this.hy*.84,-I.z*.5); o.set(this.cur); this.feet.s=this.sc; this.fm=this.feet.run(o,this.pos.x,this.pos.y,this.pos.z,this.yaw,dt,{ loco:!!this.live,free:!!this.rq||this.pos.y>.05||o[OF.h+1]<-.45||this.slack,low:.8 }); B.run(o); B.apply(this.sk); this.dirty=2; } this.mv=false; this.place(); }
  // 位置：平时站在地上，被拎着、飞着时由外面给四元数
  place(){ { const p=this.pos,q=this.rq,k=p.x+p.y*1.37+p.z*2.11+(q?q.x*3.1+q.y*5.3+q.z*7.7+q.w*9.1:this.yaw*4.3); if(k!==this.pk){ this.pk=k; this.dirty=2; } } this.root.position.copy(this.pos); if(this.qt>0){ const a=this.qa*Math.min(1,this.qt/.05)*(this.qf=-(this.qf||1)); this.root.position.x+=this.qd.x*a; this.root.position.y+=Math.abs(a)*.3; this.root.position.z+=this.qd.z*a; this.dirty=2; } if(!this.rq) this.root.quaternion.setFromAxisAngle(UP,this.yaw); else this.root.quaternion.copy(this.rq); this.root.updateMatrixWorld(true); this.mw=this.root.matrixWorld; if(this.has&&!this.hid&&this.root.visible){ const B=this.body; _a.copy(B.S0).addScaledVector(B.S1,STAFF/2); _q.setFromUnitVectors(UP,B.S1); this.C.staff(this.i,_m.compose(_a,_q,_s).premultiply(this.mw)); this.stk=1; } else if(this.stk){ this.stk=0; this.C.staff(this.i,_m.makeScale(0,0,0)); } }
  // 棍上离尾端 u 米的点（世界坐标）
  tip(u,o){ return o.copy(this.body.S1).multiplyScalar(u).add(this.body.S0).applyMatrix4(this.mw); }
  // 右手攥着的地方和拳眼的方向（世界坐标）
  gripR(o,d){ const B=this.body,g=B.H.R.g; o.copy(g).applyQuaternion(B.q.handR).add(B.p.handR).applyMatrix4(this.mw); d.set(0,0,1).applyQuaternion(B.q.handR).transformDirection(this.mw); return o; }
  point(b,x,y,z,o){ return o.set(x,y,z).applyQuaternion(this.body.q[b]).add(this.body.p[b]).applyMatrix4(this.mw); }
  kick(x,z,a){ this.impV.x+=z*a; this.impV.z-=x*a; }
  // 挨了一下：头几十毫秒按真时间变形，然后在顿帧里来回抖
  jolt(d,a,t,sn=.05){ this.qd.copy(d); this.qa=a; this.qt=t; this.snap=sn; }
  // 在铜皮上犁出四道沟：p、d、n 都是世界里的位置和方向，记到没动过的姿势上，人怎么动都跟着
  gouge(p,d,n){ const r=this.near(p); if(r<0) return; const S=this.mesh.skeleton, j=this.bone(this.C.pg.find(g=>g.rg===r&&(r||g.id[1]==this.k))), M=_n.multiplyMatrices(S.bones[j].matrixWorld,S.boneInverses[j]).invert(), i=this.u.uGn.value=(this.u.uGn.value+1)%3; this.u.uGo.value[i].set(p.x,p.y,p.z,1).applyMatrix4(M).w=1; const D=this.u.uGd.value[i].copy(d).transformDirection(M), N=_d.copy(n).transformDirection(M); D.addScaledVector(N,-D.dot(N)).normalize(); this.u.uGb.value[i].crossVectors(N,D).normalize(); }
  glowAt(p,w){ this.u.uH.value.set(p.x,p.y,p.z,Math.max(w,this.u.uH.value.w)); }
  broken(r){ return (this.u.uBk.value>>r)&1; }
  // 一块壳飞出去。返回这块所在的骨头，好从那里喷东西
  shed(r,dir,pw,ph,hot){ if(this.broken(r)) return false; this.u.uBk.value|=1<<r; if(!this.inn.visible){ this.inn.visible=true; this.mv=true; } const S=this.mesh.skeleton; for(const g of this.C.pg){ if(g.rg!==r||(r===0&&g.id[1]!=this.k)) continue; const j=this.bone(g), M=_n.multiplyMatrices(S.bones[j].matrixWorld,S.boneInverses[j]), p=V().copy(g.c).applyMatrix4(M), q=new T.Quaternion(),s=V(); M.decompose(_a,q,s); const i=this.C.pb.add(g.id,Math.max(.2,this.u.uCr.value[r]),0,.6,1); if(i<0) continue; const o=_b.copy(p).sub(_c.set(this.pos.x,p.y,this.pos.z)).normalize(), k=pw; const w=ph.add({ b:this.C.pb,i,h:g.h,s:[s.x,s.y,s.z],pos:p,q,cr:.2,sn:0,ht:.6,v:V(dir.x*k*rr(.5,1.2)+o.x*rr(1,3.4),rr(1.2,4.2),dir.z*k*rr(.5,1.2)+o.z*rr(1,3.4)),w:V(rr(-9,9),rr(-9,9),rr(-9,9)),big:g.r>.17,vol:.02,geo:g.id,metal:1 }); hot?.push(w); } return true; }
  bone(g){ if(g.b!==undefined) return g.b; const n=this.mesh.skeleton.bones.map(b=>b.name), m={ 0:'head',1:'chest',2:'chest',3:'chest',4:'spine',5:'spine',6:'hips',7:'hips',8:'armL',9:'armR',10:'foreL',11:'foreR',12:'handL',13:'handR',14:'thighL',15:'thighR',16:'shinL',17:'shinR' }; return g.b=n.indexOf(m[g.rg]); }
  hide(){ this.root.visible=false; this.place(); }
  // 离 p 最近的那块还没掉的壳（没有就返回 -1）
  near(p){ const S=this.mesh.skeleton; let b=-1,bd=9; for(const g of this.C.pg){ if(this.broken(g.rg)||(g.rg===0&&g.id[1]!=this.k)) continue; const j=this.bone(g); const d=_a.copy(g.c).applyMatrix4(S.boneInverses[j]).applyMatrix4(S.bones[j].matrixWorld).distanceTo(p)+(g.rg===0?.12:0); if(d<bd){ bd=d; b=g.rg; } } return b; }
}
