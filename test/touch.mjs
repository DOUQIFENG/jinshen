// 真实触摸事件：左手拖摇杆、右手按键、空白处转视角、两指同时。node test/touch.mjs [W H out 附加hash]，附加 ,c2 就是第二章
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [W=844,H=390,out='to',tag='']=process.argv.slice(2), w=+W, h=+H;
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']});
const cx=await b.newContext({viewport:{width:w,height:h},deviceScaleFactor:1,hasTouch:true,isMobile:true}), p=await cx.newPage(), errs=[];
p.on('pageerror',e=>errs.push('ERR '+e.message)); p.on('console',m=>{ if(m.type()==='error') errs.push('错误 '+m.text().slice(0,200)); });
const c=await cx.newCDPSession(p); let pts=[];
const send=async(type,L=pts)=>{ await c.send('Input.dispatchTouchEvent',{type,touchPoints:L.map(q=>({x:q.x,y:q.y,id:q.id,radiusX:8,radiusY:8,force:1}))}); await p.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))); };
const down=async(id,x,y)=>{ pts.push({id,x,y}); await send('touchStart'); }, move=async(id,x,y)=>{ const q=pts.find(q=>q.id===id); q.x=x; q.y=y; await send('touchMove'); }, up=async id=>{ const q=pts.filter(q=>q.id===id); pts=pts.filter(q=>q.id!==id); await send('touchEnd',q); };
const step=s=>p.evaluate(s=>{ const n=Math.round(s*60); for(let i=0;i<n;i++) game.step(1/60); },s);
const st=()=>p.evaluate(()=>{ const G=game,P=G.F.P,I=G.input||{}; return { m:G.mode,x:+P.p.x.toFixed(2),z:+P.p.z.toFixed(2),yaw:+G.cam.yaw.toFixed(3),off:+G.cam.off.toFixed(3),st:P.st,clip:G.hero.clip?G.hero.name:null,hits:G.F.cnt.hits,stick:!!I.j,sx:+(I.x||0).toFixed(2),sy:+(I.y||0).toFixed(2),touch:document.body.classList.contains('touch') }; });
const box=s=>p.evaluate(s=>{ const r=document.querySelector(s).getBoundingClientRect(); return [r.left,r.top,r.width,r.height].map(v=>Math.round(v)); },s), mid=async s=>{ const r=await box(s); return [r[0]+r[2]/2,r[1]+r[3]/2]; };
const log=(n,o)=>console.log(n.padEnd(12),JSON.stringify(o));
await p.addInitScript(()=>{ globalThis.PE=[]; for(const t of ['pointerdown','pointerup','pointercancel']) addEventListener(t,e=>PE.push(t.slice(7)+e.pointerId+'@'+(e.target.id||e.target.className||e.target.dataset?.a||e.target.tagName)),true); });
await p.goto('http://localhost:8123/web/index.html#test,low'+tag); await p.waitForFunction('globalThis.ready===true',null,{timeout:90000}); log('菜单',await st());
await step(1); await p.evaluate(()=>game.render(.016)); await p.screenshot({path:`build/${out}_menu.png`});
const tap=async s=>{ const [x,y]=await mid(s); await down(1,x,y); await p.waitForTimeout(40); await up(1); await p.waitForTimeout(700); }; for(const s of ['#tap','#list [data-k=pick]',`#page [data-s="${tag.includes('c2')?2:1}-1"]`]){ await tap(s); await step(.6); log('点 '+s,await p.evaluate(()=>game.front.p)); } await p.waitForTimeout(500); await step(1.2); log('进去了',await st());
log('zone',{zone:await box('#zone'),atk:await box('#btns .main'),grab:await box('#btns [data-a=grab]'),dodge:await box('#btns [data-a=dodge]'),pau:await box('#pau')});
{ const a=await st(); const sx=w*.18,sy=h*.72; await down(1,sx,sy); await move(1,sx,sy-20); await move(1,sx,sy-46); await step(.9); const m=await st(); log('摇杆往前',{dz:+(m.z-a.z).toFixed(2),...m}); await p.evaluate(()=>game.render(.016)); await p.screenshot({path:`build/${out}_stick.png`});
  await move(1,sx+46,sy); await step(.6); const r=await st(); log('摇杆往右',{dx:+(r.x-m.x).toFixed(2),...r});
  await move(1,sx,sy-46); const [ax,ay]=await mid('#btns .main'); await down(2,ax,ay); await step(.12); const k=await st(); await up(2); log('边走边打',k); await step(.6);
  const [dx,dy]=await mid('#btns [data-a=dodge]'); const z0=(await st()).z; await down(2,dx,dy); await step(.15); const d=await st(); await up(2); await step(.5); log('边走边闪',{dz:+((await st()).z-z0).toFixed(2),st:d.st,clip:d.clip});
  await up(1); await step(.6); const e=await st(); await step(.5); const f=await st(); log('松开停住',{stick:f.stick,dz:+(f.z-e.z).toFixed(3)}); }
{ const a=await st(); const vx=w*.62,vy=h*.35; await down(3,vx,vy); for(let i=1;i<=6;i++) await move(3,vx-i*14,vy); await step(.1); const m=await st(); await up(3); log('空白处拖',{dyaw:+((m.yaw+m.off)-(a.yaw+a.off)).toFixed(3),hits:m.hits,clip:m.clip}); }
{ const [gx,gy]=await mid('#btns [data-a=grab]'); await down(2,gx,gy); await step(.1); const m=await st(); await up(2); log('抓',{st:m.st,clip:m.clip}); await step(1); }
{ const [px,py]=await mid('#pau'); await down(4,px,py); await p.waitForTimeout(40); await up(4); await p.waitForTimeout(300); log('停',{pause:await p.evaluate(()=>!!game.paused)}); const [rx,ry]=await mid('#list [data-k=res]'); await down(4,rx,ry); await p.waitForTimeout(40); await up(4); await p.waitForTimeout(300); log('继续',{pause:await p.evaluate(()=>!!game.paused)}); }
log('指针事件',await p.evaluate(()=>PE.join(' '))); log('页面有没有被拖动或缩放',await p.evaluate(()=>({sx:scrollX,sy:scrollY,scale:visualViewport.scale,sw:document.documentElement.scrollWidth,iw:innerWidth})));
for(const e of [...new Set(errs)].slice(0,8)) console.log(e); await b.close();
