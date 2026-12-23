# 手机用的减半贴图：web/assets/s/。2048 的大图缩到 1024，下载少一截，显存省一半。python tools/half.py
import os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
N=['statue_n','statue_cb','statue_ca','props_n','props_c','people_n','people_c','head_n','head_c','floor_n','floor_c','demon_n','demon_c','brick_n','brick_c','qian_n','qian_c','props2_n','props2_c','bronze_n','bronze_c']
def go(n):
    a=np.asarray(Image.open(f'web/assets/{n}.webp').convert('RGB')).astype('f4')/255; col=not n.endswith('_n'); assert a.shape==(2048,2048,3),(n,a.shape)
    if col: a=np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)          # 颜色在线性空间里平均
    a=a.reshape(1024,2,1024,2,3).mean((1,3))
    if col: a=np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
    f=f'web/assets/s/{n}.webp'; Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(f,quality=91 if col else 93,method=6); return n,os.path.getsize(f'web/assets/{n}.webp'),os.path.getsize(f)
if __name__=='__main__':
    import sys; N=sys.argv[1:] or [n for n in N if os.path.exists(f'web/assets/{n}.webp')]; os.makedirs('web/assets/s',exist_ok=True); L=list(ProcessPoolExecutor(4).map(go,N))
    for r in L: print(*r)
    print('合计',sum(r[1] for r in L),'→',sum(r[2] for r in L))
