"""贴图转 AVIF：web/assets/*.webp → web/assets/x/*.avif（电脑）和 web/assets/x/s/*.avif（手机，2048 的减半）。
同样大小比 WebP 清楚，法线贴图不再丢半边色度。网页先试浏览器认不认 AVIF，不认就用原来的 WebP。
python tools/tex.py [名字…]   不写名字就全部重做"""
import os, sys, numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed
from PIL import Image
A='web/assets/'; SKIP={'title','plaque','pine','puff','crack','sky','fan','signs'}                         # 小图、带透明的留 WebP
def lin(a): return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def srgb(a): return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def go(n,half):
    a=np.asarray(Image.open(f'{A}{n}.webp').convert('RGB')); col='_c' in n; q=66 if col else 62 if n.endswith('_n') else 58
    if half:
        s=a.shape[0]//2; a=a.astype('f4')/255; a=lin(a) if col else a; a=a.reshape(s,2,s,2,3).mean((1,3)); a=srgb(a) if col else a; a=(np.clip(a,0,1)*255+.5).astype('u1')
    f=f'{A}x/{"s/" if half else ""}{n}.avif'; Image.fromarray(a).save(f,quality=q,subsampling='4:4:4',speed=5,max_threads=1); return n+('·小' if half else ''),os.path.getsize(f'{A}{n}.webp')//1024,os.path.getsize(f)//1024
if __name__=='__main__':
    os.makedirs(A+'x/s',exist_ok=True); names=sys.argv[1:] or sorted(f[:-5] for f in os.listdir(A) if f.endswith('.webp') and f[:-5] not in SKIP); J=[]
    for n in names:
        w=Image.open(f'{A}{n}.webp').size; J.append((n,False))
        if w==(2048,2048): J.append((n,True))
    J.sort(key=lambda j:-(Image.open(f'{A}{j[0]}.webp').size[0]*(1 if j[1] else 2)))
    with ProcessPoolExecutor(4) as P:
        for f in as_completed([P.submit(go,*j) for j in J]): print(*f.result(),flush=True)
    print('完成')
