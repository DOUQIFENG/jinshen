// node test/strip.mjs 模块 宽 高 名字 '[clip,n,opts]' ...   每段一张图
import { createRequire } from 'module'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [m,w,h,...jobs]=process.argv.slice(2), b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}), p=await b.newPage({viewport:{width:+w,height:+h}});
p.on('console',e=>{ if(!/GL Driver/.test(e.text())) console.log(e.type(),e.text().slice(0,900)); }); p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,900)));
await p.goto(`http://localhost:8123/test/view.html?m=${m}`); await p.waitForFunction('window.ready',null,{timeout:40000});
for(let i=0;i<jobs.length;i+=2){ await p.evaluate(j=>{ const [a,n,o]=JSON.parse(j); window.strip(a,n,o); },jobs[i+1]); await p.screenshot({path:`build/s_${jobs[i]}.png`}); } await b.close();
