# 从天上看一眼地形细节。python tools/land_prev.py 输出名 x,z,每格米数 ...（公里坐标）
import sys,time,numpy as np
from PIL import Image,ImageDraw
sys.path.insert(0,'tools')
from landpy import Land
LD=Land(); r=np.load('build/world/rivers.npz'); P=r['P']; T=np.zeros(len(P),'u1'); T[r['off'][1:]-1]=128
try: z=np.load('build/world/net.npz'); LD.net(z['P'],z['T'],z['O'],z['K'])
except Exception: LD.net(P,T)
N=520; ims=[]
for a in sys.argv[2:]:
    x,z_,s=map(float,a.split(',')); t=time.time(); h=LD.grid(x*1e3-N*s/2,z_*1e3-N*s/2,s,N,N); t=time.time()-t; gz,gx=np.gradient(h,s); n=np.stack([-gx,np.ones_like(h),-gz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); l=np.array([-.6,.5,-.62]); l/=np.linalg.norm(l); d=np.clip(n@l,0,1); st=np.hypot(gx,gz); r=np.clip((st-.72)/.28,0,1)[...,None]; c=(np.array([.90,.91,.94])*(1-r)+np.array([.25,.23,.22])*r)*(d*.95+.13)[...,None]; im=Image.fromarray((np.clip(c,0,1)**.8*255).astype('u1')); ImageDraw.Draw(im).text((6,4),f'{a} m/px  {h.min():.0f}..{h.max():.0f}  {t/N/N*1e6:.2f}us',fill=(255,60,30)); ims.append(im)
c=min(3,len(ims)); o=Image.new('RGB',(N*c,N*((len(ims)+c-1)//c))); [o.paste(m,(i%c*N,i//c*N)) for i,m in enumerate(ims)]; o.save('build/world/'+sys.argv[1]+'.png')
