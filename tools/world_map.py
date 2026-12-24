# 从天上看：地形加城、村、路 → build/map_<洲>.jpg
import sys,numpy as np; sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
from world_shape import HALF
h=np.load('build/world/h.npy',mmap_mode='r'); O=np.load('build/world/sites.npy'); q=np.load('build/world/roads.npz'); r=np.load('build/world/rivers.npz')
COL={0:'#ff3030',1:'#ffffff',2:'#ffe060',3:'#ffb040',4:'#c08040',5:'#ff60ff',6:'#d0a0ff',7:'#80ffff',8:'#40a0ff',9:'#a00000',10:'#600000',11:'#909090',12:'#40ffff',13:'#e0e0a0',14:'#ff90c0',15:'#ffff00',16:'#404040',17:'#ff0000',18:'#ff00a0',20:'#ffffff'}
for k in sys.argv[1]:
    c=dict(N=(0,-164e3),S=(0,164e3),E=(164e3,0),W=(-164e3,0))[k]; w=140e3; n=int(w/128); i0=int((c[0]-w/2+HALF)/128); j0=int((c[1]-w/2+HALF)/128); i0=max(0,min(4096-n,i0)); j0=max(0,min(4096-n,j0)); H=np.array(h[j0:j0+n,i0:i0+n]); gz,gx=np.gradient(H,128.); s=np.clip(.62+(-gx-gz)*.55,.15,1.2); C=np.where((H>0)[...,None],np.array([.42,.46,.34])*(1-np.clip(H/2600,0,1))[...,None]+np.array([.8,.8,.8])*np.clip(H/2600,0,1)[...,None],np.array([.12,.22,.34]))*s[...,None]; im=Image.fromarray((np.clip(C,0,1)*255).astype('u1')).resize((1600,1600),Image.LANCZOS); d=ImageDraw.Draw(im); f=1600/(n*128.); p=lambda x,z:((x+HALF-i0*128)*f,(z+HALF-j0*128)*f)
    a=0
    for e in r['off'][1:]: P=r['P'][a:e]; a=e; d.line([p(x,z) for x,z in P[:,:2]],fill='#5080c0',width=1)
    a=0
    for e in np.nonzero(q['T']&128)[0]+1: P=q['P'][a:e]; a=e; d.line([p(x,z) for x,z in P[:,:2]],fill='#e8d8a0' if P[0,3]>4 else '#b09868',width=2 if P[0,3]>4 else 1)
    for x,z,y,R,A,S,t,_ in O:
        u,v=p(x,z); t=int(t)
        if t==20 or not(0<u<1600 and 0<v<1600): continue
        z_=6 if t in (1,17) else 4 if t in (2,18) else 2.4 if t in (3,8,5,9,15) else 1.5; d.ellipse([u-z_,v-z_,u+z_,v+z_],fill=COL[t])
    im.save(f'build/map_{k}.jpg',quality=88)
