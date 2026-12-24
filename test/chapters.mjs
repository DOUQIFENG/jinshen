// 两章之间：选章换章、打完进下一章、断线从原处接着打、提前下好的文件跟第二章真正要的对得上
// node test/chapters.mjs [网址，默认本地] [附加hash，比如 low]
import { createRequire } from 'module'; import { home, pick, resume, playing, fast } from './ui.mjs'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const url=(process.argv[2]||'http://localhost:8123/web/index.html')+(process.argv[3]?'#'+process.argv[3]:''), b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}); const p=await (await b.newContext({viewport:{width:400,height:225}})).newPage(); const bad=[], req=new Set(); p.on('pageerror',e=>bad.push('ERR '+e.message)); p.on('response',r=>{ if(r.status()>=400) bad.push(r.status()+' '+r.url()); }); p.on('request',r=>req.add(r.url().replace(/#.*/,''))); let n=0; const T0=Date.now(), ok=(k,v)=>{ n++; if(process.env.LOG) console.log(((Date.now()-T0)/1e3).toFixed(1)+'s',v?'对':'不对',k); if(!v) bad.push('不对：'+k); };
const ready=async(c)=>{ await p.waitForFunction(c=>globalThis.ready===true&&globalThis.game?.no===c,c,{timeout:90000}); await p.waitForFunction('game.mode==="menu"'); }, txt=s=>p.textContent(s), vis=s=>p.isVisible(s);
await fast(p); await p.goto(url); await ready(1); ok('先停在标题画面',await vis('#tap')); await home(p); ok('头一回来没有“继续”',!await p.$('#list [data-k=cont]')); await p.waitForFunction('!!game.story.play',null,{timeout:60000});
// 提前下载
const pre=await p.evaluate(async()=>{ const L=new Set(); const f=window.fetch; window.fetch=(u,o)=>{ if(o?.priority==='low') L.add(new URL(u,document.baseURI).href); return f(u,o); }; await game.next(); window.fetch=f; return [...L]; }); ok('提前下载了 '+pre.length,pre.length>40);
const c1=new Set(req);
await p.evaluate(()=>{ game.front.show('off'); game.finish(); }); await p.waitForTimeout(1300); ok('打完有下一章',await vis('#next')&&(await txt('#next')).includes('铜人堂')); req.clear(); await p.click('#next'); await ready(2); ok('载入画面写着第二章',(await txt('#boot .cap .n')).includes('铜人堂')); await p.evaluate(()=>game.later()); await p.waitForTimeout(500);
const miss=[...req].filter(u=>/\/(assets|snd)\//.test(u)&&!/\/ui\//.test(u)&&!pre.includes(u)&&!c1.has(u)); ok('第二章要的都提前下了，漏：'+miss.map(u=>u.split('/').pop()).join(' '),!miss.length); const waste=pre.filter(u=>!req.has(u)); ok('多下了：'+waste.map(u=>u.split('/').pop()).join(' '),!waste.length);
await resume(p); await p.waitForFunction('game.story.on',null,{timeout:30000}); ok('点一下就进第二章开头',true);
// 断线
for(const [st,want] of [[2,2],[3,3]]){ await p.evaluate(s=>{ game.mode='play'; game.stage=s; document.querySelector('#relo').click(); },st); await p.waitForTimeout(700); await ready(2); await resume(p); await playing(p); ok('接着打第 '+want+' 段',await p.evaluate(()=>game.stage)===want); }
// 关掉再开：记得上次到哪
await p.reload(); await ready(2); await home(p); ok('有“继续”，写着上次到哪',(await txt('#list [data-k=cont]')).includes('那面镜子')); await p.click('#list [data-k=cont]'); await playing(p); ok('继续的是那一段',await p.evaluate(()=>game.stage)===3);
// 从第二章选第一章
await p.evaluate(()=>{ game.pause(true); }); await p.waitForTimeout(500); await p.click('#list [data-k=quit]'); await p.waitForFunction("game.mode==='menu'&&game.front.p==='home'",null,{timeout:9000}); ok('暂停里能回开始界面',true); await pick(p,'1-2'); await p.waitForTimeout(700); await ready(1); await resume(p); await playing(p); ok('选章跳到第一章第二尊',await p.evaluate(()=>game.no===1&&game.stage===2));
console.log(n,'项',bad.length?bad.join('\n'):'都对'); await b.close(); process.exit(bad.length?1:0);
