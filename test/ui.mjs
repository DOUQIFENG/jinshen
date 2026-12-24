// 测试共用：从标题画面点进去
export const FAIL='/重试/.test(document.querySelector("#go")?.textContent)';
// 只查流程不看画面：载好以后不再真画，软件渲染的机器上快很多
export const fast=p=>p.addInitScript(()=>{ const t=setInterval(()=>{ if(globalThis.ready===true&&globalThis.game){ clearInterval(t); game.render0=game.render; game.render=()=>{}; } },4); });
// 标题 → 主菜单
export async function home(p){ if(await p.evaluate('game.front.p')==='title') await p.click('#tap'); await p.waitForFunction("game.front.p==='home'",null,{timeout:8000}); await p.waitForTimeout(700); }
// 主菜单 → 选章 → 某一段（'1-1' 是第一章第一段，0 是剧情）
export async function pick(p,s){ await home(p); await p.click('#list [data-k=pick]'); await p.waitForTimeout(350); await p.click(`#page [data-s="${s}"]`); }
// 换了一章以后，载入画面上的“点一下继续”
export async function resume(p){ await p.waitForSelector('#go:not([hidden])',{timeout:60000}); await p.click('#go'); }
export const playing=(p,ms=30000)=>p.waitForFunction("game.mode==='play'",null,{timeout:ms});
