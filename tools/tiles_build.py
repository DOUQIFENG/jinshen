"""铺地、墙、木、瓦、雪、石块这些可平铺贴图 → build/t/*.webp。python tools/tiles_build.py"""
# 可无缝平铺的贴图：石板地、条石、红墙、木、瓦、雪地
import numpy as np, sys, time; sys.path.insert(0,'tools')
from sdf import savewebp,srgb,hexc,mix,ss
from scipy.spatial import cKDTree
import os; os.makedirs('build/t',exist_ok=True); t0=time.time()
def noise(n,lo,hi,beta,seed):
    r=np.random.default_rng(seed); f=np.fft.fftfreq(n)*n; fx,fy=np.meshgrid(f,f[:n//2+1],indexing='ij'); k=np.hypot(fx,fy); a=np.where((k>=lo)&(k<=hi),1/np.maximum(k,1)**beta,0); z=np.fft.irfft2(a*np.exp(1j*r.uniform(0,2*np.pi,a.shape)),s=(n,n)); return (z/z.std()).astype('f4')
def cells(n,m,seed,jit=.9,asp=1):
    r=np.random.default_rng(seed); g=np.stack(np.meshgrid(np.arange(m),np.arange(m),indexing='ij'),-1).reshape(-1,2); p=((g+.5+(r.random((m*m,2))-.5)*jit)/m)%1; t=cKDTree(p,boxsize=1); y,x=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij'); d,i=t.query(np.stack([y.ravel(),x.ravel()],1),k=2,workers=4); return d[:,0].reshape(n,n)*m,d[:,1].reshape(n,n)*m,i[:,0].reshape(n,n),r.random(m*m)
def normal(h,size):
    n=h.shape[0]; s=n/size; dx=(np.roll(h,-1,1)-np.roll(h,1,1))*s/2; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*s/2; v=np.stack([-dx,dy,np.ones_like(h)],-1); v/=np.linalg.norm(v,axis=-1,keepdims=True); return v*.5+.5
def cav(h,k,s): from_=h-__import__('scipy.ndimage',fromlist=['x']).uniform_filter(h,k,mode='wrap'); return np.clip(from_/s,-1,1)
def save(nm,c,h,ro,size,ao=None,met=None,q=86):
    ao=ao if ao is not None else np.clip(1+cav(h,25,h.std()*2)*.5,.3,1); savewebp(f'build/t/{nm}_c.webp',srgb(np.clip(c,0,1)),q); savewebp(f'build/t/{nm}_n.webp',normal(h,size),88); savewebp(f'build/t/{nm}_o.webp',np.stack([ao,np.clip(ro,0,1),met if met is not None else ao*0],-1)[::2,::2],85); print(nm,round(time.time()-t0,1),flush=True)
N=2048
# 石板：6 米一铺，错缝大板
y,x=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij'); S=6.; rows=8; warp=noise(N,1,8,1.2,5)*.0016; v=(y+warp)*rows; r=np.floor(v).astype(int)%rows; rng=np.random.default_rng(2); cols=np.array([5,4,5,6,4,5,4,6]); off=rng.random(rows); w=cols[r]; u=(x+noise(N,1,8,1.2,6)*.0016+off[r])*w; cj=rng.uniform(-.14,.14,(rows,8)); ci=np.floor(u).astype(int); fu=u-ci; ci%=w; e0=cj[r,ci]; e1=cj[r,(ci+1)%w]; fu2=(fu-e0*.0); d=np.minimum(np.minimum(fu,1-fu)*S/w,np.minimum(v-np.floor(v),1-(v-np.floor(v)))*S/rows); idn=rng.random((rows,8))[r,ci]; tilt=(rng.uniform(-1,1,(rows,8))[r,ci]*(fu-.5)+rng.uniform(-1,1,(rows,8))[r,ci]*(v-np.floor(v)-.5))*.008; d=d+noise(N,8,90,1.0,7)*.0035
f1,f2,ci2,_=cells(N,9,4); crk=np.where(idn>.72,1-ss(0,.035,f2-f1+noise(N,10,120,1,8)*.012),0); h=ss(.004,.032,d)*.022+tilt+(idn-.5)*.008+noise(N,3,60,1.1,9)*.0016+noise(N,60,500,.8,10)*.0006-crk*.008; h-=.004*ss(.6,1.6,noise(N,12,120,1.0,11)); n1=noise(N,2,30,1,12); n2=noise(N,20,300,.9,13); c=mix(np.broadcast_to(hexc('#5c5f60'),(N,N,3)),hexc('#7f807b'),ss(-1.4,1.4,n1*.7+(idn-.5)*3)); c=mix(c,hexc('#3d4243'),ss(.2,2,n2)*.5); c=mix(c,hexc('#4b5341'),ss(.6,1.8,n1+n2*.4)*.45); gap=1-ss(.006,.030,d); c=mix(c,hexc('#1f2122'),np.maximum(gap,crk)*.9); save('floor',c,h,.72+.10*n2*.3-.18*ss(.0,1.5,-n1),S)
np.save('build/t/floor_h.npy',h.astype('f4'))
N=1024
def grid(n): return np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij')
# 条石 3 米
y,x=grid(N); S=3.; rows=6; v=(y+noise(N,1,6,1.2,25)*.002)*rows; r=np.floor(v).astype(int)%rows; w=np.array([3,2,3,2,3,2])[r]; u=(x+np.array([0,.17,.4,.05,.62,.3])[r])*w; ci=np.floor(u).astype(int)%w; fu=u%1; fv=v%1; d=np.minimum(np.minimum(fu,1-fu)*S/w,np.minimum(fv,1-fv)*S/rows)+noise(N,8,80,1,26)*.003; idn=np.random.default_rng(3).random((rows,3))[r,ci]; ch=np.sin((x*1.0+y*.25)*S*170+noise(N,4,30,1,27)*2)*.0009; h=ss(.003,.03,d)*.018+(idn-.5)*.01+ch*ss(.02,.06,d)+noise(N,6,200,1,28)*.0014; n1=noise(N,2,30,1,29); c=mix(np.broadcast_to(hexc('#6b6c69'),(N,N,3)),hexc('#8b8a82'),ss(-1.5,1.5,n1+(idn-.5)*3)); c=mix(c,hexc('#454a42'),ss(.3,1.8,noise(N,4,60,1,30))*.5); c=mix(c,hexc('#252627'),(1-ss(.004,.028,d))*.85); save('block',c,h,.84+n1*.03,S)
# 红墙 4 米：粉皮、雨痕、剥落见灰
y,x=grid(N); S=4.; n1=noise(N,1,20,1.1,40); n2=noise(N,10,200,.9,41); fl=ss(1.35,1.6,noise(N,3,60,1.25,42)+n2*.15); h=noise(N,2,40,1.2,43)*.003+n2*.0007-fl*.006; c=mix(np.broadcast_to(hexc('#7c2418'),(N,N,3)),hexc('#9c3a26'),ss(-1.5,1.5,n1)); drip=np.fft.irfft2(np.fft.rfft2(noise(N,1,300,.4,44))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/2.2)**2),s=(N,N)); drip/=drip.std(); c=mix(c,hexc('#4a1a14'),ss(.2,2,drip)*.6); c=mix(c,hexc('#a08c78'),fl*.85); c=mix(c,hexc('#5d1c14'),ss(0,2,n2)*.4); save('wall',c,h,.88+n2*.02,S)
# 木头 2 米：竖纹；红漆在材质里调色
y,x=grid(N); S=2.; g=np.fft.irfft2(np.fft.rfft2(noise(N,1,400,.5,50))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/3.)**2),s=(N,N)); g/=g.std(); n1=noise(N,1,20,1.2,51); wear=ss(.7,1.5,noise(N,3,80,1.1,52)+g*.4); h=g*.0011*(1+1.5*wear)-wear*.0012; c=mix(np.broadcast_to(hexc('#8a1f15'),(N,N,3)),hexc('#6d1610'),ss(-1,1.5,n1)); c=mix(c,mix(np.broadcast_to(hexc('#6a4b33'),(N,N,3)),hexc('#8f6b49'),ss(-1,1.5,g)),wear*.85); c=mix(c,hexc('#2b0d0a'),ss(.6,2.2,g)*.5); save('wood',c,h,.42+.4*wear+.05*n1,S)
# 灰瓦面 1.28 米：四垄筒瓦，瓦节 .32
y,x=grid(N); S=1.28; a=(x*4)%1; yy=(y*4)%1; tube=np.sqrt(np.clip(1-((a-.5)/.27)**2,0,1)); pan=-np.sqrt(np.clip(1-((np.abs(a-.5)-.5)/.26)**2,0,1))*.35; h=np.where(np.abs(a-.5)<.27,tube*.085,pan*.07)+yy*.014-(1-ss(0,.04,yy))*.01; n1=noise(N,2,40,1,60); idn=np.random.default_rng(5).random((4,8))[np.floor(y*4).astype(int),np.floor(x*8).astype(int)]; c=mix(np.broadcast_to(hexc('#2f3436'),(N,N,3)),hexc('#4c5251'),ss(-1.5,1.5,n1+(idn-.5)*2.5)); c=mix(c,hexc('#141617'),(1-ss(.0,.05,yy))*.8+(np.abs(np.abs(a-.5)-.28)<.03)*.6); h=h+noise(N,20,300,1,61)*.001; save('tile',c,h,.62+.08*n1,S)
# 雪 5 米
y,x=grid(N); S=5.; n1=noise(N,1,14,1.5,70); n2=noise(N,20,500,.55,71); h=n1*.018+noise(N,8,60,1.3,72)*.004+n2*.0009; c=mix(np.broadcast_to(hexc('#dfe6ee'),(N,N,3)),hexc('#c6d2e0'),ss(-1.5,1.5,-n1)); save('snow',c,h,.80+.05*n2,S,q=80)
# 彩画：额枋的青绿金，1 高 x 4 宽，平铺
H,W=256,1024; y,x=np.meshgrid((np.arange(H)+.5)/H,(np.arange(W)+.5)/W*4,indexing='ij'); u=x%2; c=np.broadcast_to(hexc('#1d5a57'),(H,W,3)).copy(); blue=np.broadcast_to(hexc('#1c3f7a'),(H,W,3)); c=np.where(((u>1))[...,None],blue,c); cu=np.abs(u%1-.5); dd=np.abs(y-.5)*1.0+cu*.9; 
for r0,cl in ((.62,'#d8b25a'),(.58,'#8b2318'),(.44,'#e0c27a'),(.41,'#174a48'),(.26,'#d8b25a'),(.23,'#7c1f16'),(.11,'#e8cf8c')): c=np.where((dd<r0)[...,None],hexc(cl),c)
edge=(y<.10)|(y>.90); c=np.where(edge[...,None],hexc('#c99a45'),c); c=np.where(((np.abs(y-.10)<.018)|(np.abs(y-.90)<.018))[...,None],hexc('#1a1412'),c); n=np.tile(noise(256,2,100,1,80),(1,4)); c=mix(c,hexc('#3b2f28'),ss(.5,1.6,n)*.75); c=c*(1-.18*ss(0,2,np.tile(noise(256,20,120,.6,81),(1,4))))[...,None]; savewebp('build/t/paint_c.webp',srgb(c),88); print('done',time.time()-t0)
