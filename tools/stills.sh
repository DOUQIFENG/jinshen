# 开始界面用的三张剧照：sh tools/stills.sh（要先开着本地服务器）。从游戏里现摆现拍，存到 web/assets/ui/
cd "$(dirname "$0")/.."
SEED="Math.random=(s=>()=>{ s=(s*16807)%2147483647; return (s-1)/2147483646; })(-7); const P=F.P,inp={x:0,y:0,m:0}; G.input.poll=()=>inp;"
# 一：单手托住金刚的巨掌
A="$SEED const s=F.st[0]; G.begin(1,false,true); s.pos.set(-1.2,0,-5.2); s.yaw=0; P.p.set(-1.2,0,-.6); P.yaw=Math.PI; run(.6); F.tn=2; s.cd=.02; let k=0; run(6,()=>{ if(s.name==='palm'&&(1.14-s.ct)/s.rate<.30&&!k){ k=1; F.press('grab'); } if(P.st==='catch'&&F.hero.ct>.42) return false; }); run(.05);"
# 二：攥着一个铜人抡另一个
B="$SEED G.begin(1,false,true); F.beat.on=false; F.hush(); P.p.set(0,0,-1.5); P.yaw=0; [[0,0],[-3.1,-1.2],[-3.4,-3.4],[-2,-4.4],[-.3,-4.6],[-4.6,-2.2],[-1.2,-6.4],[-4,-5.6],[1.6,-5]].forEach(([x,z],i)=>{ const m=F.men[i]; m.st='ring'; m.pos.set(x,0,z); m.yaw=Math.atan2(P.p.x-x,P.p.z-z); m.eye=1; m.md=0; m.root.visible=true; m.live=true; }); run(.35); F.press('grab'); run(1.05); F.press('atk'); run(1.2,()=>{ if(F.hero.name.startsWith('swing')&&F.hero.ct>.34) return false; }); F.hero.u.rim.value=1.25;"
# 三：雪地里望着塔
C="$SEED const W=G.W,h=G.hero; G.begin(3); run(.3); F.on=false; F.free=()=>{}; W.out.visible=true; W.mirror.smash(); G.S.fog.density=.0085; G.S.fog.color.setRGB(.030,.045,.085); G.waits=()=>{}; W.out.traverse(o=>{ if(o.material&&o.material.color&&o.material.roughness===.95) o.material.color.setRGB(.060,.082,.150); }); G.fx.sharp.push(G.fx.snow); P.p.set(1.3,-.42,-33); P.yaw=Math.PI*1.02; F.calm=true; h.calm=1; F.gy=()=>-.42; F.block=()=>{}; F.fence=()=>{}; run(1.6);"
node test/near.mjs u1 1600 1000 "$A" '[["a",[-1.6,0.4,-4.3],[0.3,3.1,2.4],60,"hero"]]' test,nomenu &
node test/near.mjs u2 1600 1000 "$B" '[["a",[3.6,0.8,2.2],[-0.2,1.6,-0.3],52,"hero"]]' test,nomenu,c2 &
node test/near.mjs u3 1600 1000 "$C" '[["a",[-0.2,0.0,-27.6],[1.9,10.5,-86],42,"world"]]' test,nomenu,c2 & wait
. .venv/bin/activate; python tools/stills.py
