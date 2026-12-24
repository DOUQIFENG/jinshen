// 剧情镜头抽查：node test/story.mjs 前缀 宽 高 pro|out '[[第几镜,秒],…]' [hash] —— 每个镜头截一张，拼成一张图
import { createRequire } from 'module'; import { execFileSync } from 'child_process'; import fs from 'fs'; const { chromium } = createRequire('/opt/node-tools/node_modules/')('playwright');
const [pre='story',W='640',H='360',kind='pro',list='[[0,3]]',hash='test,nomenu',cols='4']=process.argv.slice(2), T0=Date.now(), b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}), p=await b.newPage({viewport:{width:+W,height:+H},deviceScaleFactor:1}), errs=[];
p.on('pageerror',e=>errs.push('ERR '+e.message+' '+(e.stack||'').split('\n').slice(1,4).join('|'))); p.on('console',m=>{ if(m.type()==='error') errs.push(m.text().slice(0,400)); });
await p.goto('http://localhost:8123/'+(process.env.OLD?'build/old/web':'web')+'/index.html#'+hash); await p.waitForFunction('globalThis.ready===true||/重试/.test(document.querySelector("#go")?.textContent)',null,{timeout:100000}); if(!await p.evaluate('globalThis.ready===true')){ console.log('载入失败',errs.join('\n').slice(0,1500)); process.exit(1); } await p.addStyleTag({content:'#front{display:none!important}'});
await p.evaluate(kind=>{ const G=game; if(kind==='pro') G.prologue(); else { G.mode='cine'; G.ui.cine(true); G.story.outro(); } },kind); fs.mkdirSync('build/film',{recursive:true}); const L=[];
for(const [i,t] of JSON.parse(list)){ const n=await p.evaluate(([i,t])=>{ const G=game; const n=G.story.shots.length; if(i>=n) return n; G.story.seek(i,t,1/30); G.render(.016); return n; },[i,t]); if(i>=n) continue; await p.waitForTimeout(60); const f=`build/film/${pre}_${i}_${t}.png`; await p.screenshot({path:f}); L.push([f,`${i}/${n} ${t}s`]); }
for(const e of [...new Set(errs)].slice(0,8)) console.log(e); await b.close(); fs.writeFileSync(`build/film/${pre}.json`,JSON.stringify(L));
execFileSync('.venv/bin/python',['-c',`
import json; from PIL import Image,ImageDraw
L=json.load(open('build/film/${pre}.json')); c=${cols}; W,H=${W},${H}; r=(len(L)+c-1)//c; S=Image.new('RGB',(W*c,H*r))
for i,(f,t) in enumerate(L): im=Image.open(f).convert('RGB'); d=ImageDraw.Draw(im); d.rectangle((0,0,8+len(t)*6.2,15),fill=(0,0,0)); d.text((4,2),t,fill=(255,230,150)); S.paste(im,(i%c*W,i//c*H))
S.save('build/${pre}.jpg',quality=88)`]); console.log(pre,'ok',((Date.now()-T0)/1000).toFixed(1)+'s');
