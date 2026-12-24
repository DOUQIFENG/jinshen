// 细杆子减面：自家的减面器碰到又细又长的东西减不下去，这种交给 meshoptimizer。python 里用 msimp()。in.bin：u32 点数 u32 角数 u32 要几个角 f32 误差 + 点 + 编号 → out.bin：u32 角数 + 编号
import fs from 'fs'; import { MeshoptSimplifier as S } from '../npm/node_modules/meshoptimizer/meshopt_simplifier.js'; await S.ready;
const [a,o]=process.argv.slice(2), b=fs.readFileSync(a), B=b.buffer.slice(b.byteOffset,b.byteOffset+b.length), [n,m,k]=new Uint32Array(B,0,3), e=new Float32Array(B,12,1)[0], P=new Float32Array(B,16,n*3), I=new Uint32Array(B,16+n*12,m);
let r=I; for(const er of [e*.25,e]){ [r]=S.simplify(r,P,3,k,er,['Prune']); if(r.length<=k*1.05) break; } if(r.length>k*1.3) [r]=S.simplifySloppy(r,P,3,null,k,e*3);
fs.writeFileSync(o,Buffer.concat([Buffer.from(new Uint32Array([r.length]).buffer),Buffer.from(r.buffer,r.byteOffset,r.byteLength)]));
