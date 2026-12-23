// node test/look.mjs 宽 高 '[["名",[cam],[at],fov],…]' [先执行的代码]
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [w,h,js,pre]=process.argv.slice(2), b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}), p=await b.newPage({viewport:{width:+w,height:+h}});
p.on('console',e=>{ if(!/GPU|swiftshader|GL Driver/i.test(e.text())) console.log(e.type(),e.text().slice(0,900)); }); p.on('pageerror',e=>console.log('ERR',(e.stack||String(e)).slice(0,900))); const t=Date.now();
await p.goto('http://localhost:8123/test/look.html'); await p.waitForFunction('window.ready',null,{timeout:70000}); console.log('载入',Date.now()-t); if(pre) await p.evaluate(pre);
for(const [n,c,a,f] of JSON.parse(js)){ const q=Date.now(), r=await p.evaluate(([c,a,f])=>window.shot(c,a,f),[c,a,f]); await p.screenshot({path:`build/l_${n}.png`}); console.log(n,r,Date.now()-q); } await b.close();
