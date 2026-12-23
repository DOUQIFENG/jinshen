// node test/shot.mjs 模块 宽 高 '[["名字",[cam],[at],fov],...]'
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [m,w,h,js,pre]=process.argv.slice(2), b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}), p=await b.newPage({viewport:{width:+w,height:+h}});
p.on('console',e=>{ if(e.type()!=='log'||!/GPU|swiftshader/i.test(e.text())) console.log(e.type(),e.text().slice(0,600)); }); p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,800)));
await p.goto(`http://localhost:8123/test/view.html?m=${m}`); await p.waitForFunction('window.ready',null,{timeout:60000}); if(pre) await p.evaluate(pre);
for(const [n,c,a,f] of JSON.parse(js)){ await p.evaluate(([c,a,f])=>window.shot(c,a,f),[c,a,f]); await p.screenshot({path:`build/v_${n}.png`}); } await b.close();
