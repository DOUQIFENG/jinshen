# 做整个世界的底图：build/world/{h,A,R}.npy（128 米一格）。四洲各算各的，同时算。python tools/world_build.py
import sys,ctypes,time,numpy as np
from multiprocessing import Pool
from PIL import Image
from scipy.ndimage import zoom,grey_closing,gaussian_filter,distance_transform_edt
sys.path.insert(0,'tools')
from world_shape import *
L=ctypes.CDLL('build/erode.so'); f32=np.ctypeslib.ndpointer('f4',flags='C'); u8=np.ctypeslib.ndpointer('u1',flags='C'); i32=np.ctypeslib.ndpointer('i4',flags='C'); cf=ctypes.c_float; ci=ctypes.c_int
L.erode.argtypes=[ci,cf,f32,u8,f32,f32,f32,f32,i32,f32,ci,cf,cf,cf,ci,cf]; L.soft.argtypes=[ci,f32,u8,f32,ci]
c4=lambda a: np.ascontiguousarray(a,dtype='f4'); t0=time.time(); BN=4096; CELL=SIZE/BN; KW=163840.
def shade(h,dx,sun=(-.6,.55,-.55),col=None):
    gz,gx=np.gradient(h,dx); n=np.stack([-gx,np.ones_like(h),-gz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); l=np.array(sun)/np.linalg.norm(sun); d=np.clip(n@l,0,1)*.85+.18*n[...,1]; c=np.where(h[...,None]<=0,np.array([.12,.2,.3])*(1+np.clip(h,-600,0)[...,None]/900),np.array([.82,.80,.76])*d[...,None]*(1 if col is None else col)); return (np.clip(c,0,1)**.8*255).astype('u1')
# 每洲：海平面比谷底高多少（淹出峡湾和岛）、山多高、最小的沟多宽、内湖 (x,z,半径公里,湖面高)
CFG=dict(N=dict(lo=-90,up=1500,ac=400,base=14,hill=40,tal=.80,lake=[(3.2,-38.6,1.5,430),(-9.0,-45.0,.7,760),(8.5,-31.5,.6,150)]),
         S=dict(lo=-22,up=1150,ac=310,base=16,hill=120,tal=.66,lake=[(-1.5,42.5,1.0,120),(4.2,36.6,.45,380)]),
         E=dict(lo=-240,up=1150,ac=290,base=34,hill=260,tal=.92,lake=[]),
         W=dict(lo=4,up=1250,ac=340,base=11,hill=60,tal=.78,lake=[(-42.5,3.6,1.7,330),(-35.4,-5.2,.35,410)]))
for i,(a_,b_) in enumerate(((28,-28),(28,28),(-28,28),(-28,-28))): CEN[str(i)]=(a_,b_); CFG[str(i)]=dict(lo=-120,up=0,ac=330,base=30,hill=420,tal=[1.0,1.05,.95,1.0][i],lake=[])
def cont(k):
    I=k.isdigit(); kw=KW/2 if I else KW; c=CEN[k]; box=(c[0]*km-kw/2,c[1]*km-kw/2,kw); C=CFG[k]; h=None; N0=int(kw/CELL)
    for n,it in ((N0//8,110),(N0//4,80),(N0//2,50),(N0,34)):
        X,Z,O=shape(n,box); dx=kw/n; d=O['isl'] if I else O['D'][k]; x,z=O['x'],O['z']; hb=C['lo']; fix=(d<=0); level=np.full_like(d,hb)+np.minimum(d,0)*.012
        for lx,lz,lr,ly in C['lake']: q=np.hypot(x-lx,z-lz)+fbm(X,Z,2.6*km,3,35)*lr*.55; m=q<lr; fix=fix|m; level=np.where(m,ly-5-np.clip(lr-q,0,1)*40,level)
        co=ss(0,7000 if not I else 3600,d); rough=.72+.55*fbm(X,Z,3.*km,3,17); hills=C['hill']*np.clip(fbm(X,Z,7.*km,3,23)*1.4+(.28 if not I else .75),0,1)**1.4
        U=(C['base']+hills+O['U']*C['up']*rough)*(.10+.90*co); K=1+.35*fbm(X,Z,1.7*km,2,29); tal=C['tal']*(1+.50*fbm(X,Z,.62*km,4,31))*(.045+.955*np.clip(U/330,0,1)**.85); fix8=fix.astype('u1'); r0=np.random.default_rng(5)
        if h is None: h=np.where(fix,level,hb+20+U*3+fbm(X,Z,4*km,4,19)*60)
        else: h=np.where(fix,level,np.maximum(zoom(h,2,order=1,mode='nearest',grid_mode=True),hb+1)+r0.normal(0,dx*.012,X.shape))
        h=c4(h); A=np.zeros_like(h); R=np.full(h.shape,-1,'i4'); W=np.zeros_like(h); L.erode(n,dx,h,fix8,c4(U),c4(K),c4(tal),A,R,W,it,1.1,.42,1e-5,7,C['ac'])
    L.soft(n,h,fix8,c4(np.full_like(h,.35)),1); return k,h,A,R,W,fix8
# 须弥山：四方台子一层层收上去；七金山七道圈，越往外越矮；铁围山
SUM=np.array([[0,42000],[1.30,41700],[1.55,38800],[2.05,33500],[2.5,30000],[2.85,22600],[3.4,20600],[3.8,13900],[4.45,12300],[4.85,7200],[5.6,5900],[6.0,2700],[6.8,1500],[7.15,120],[7.5,-120],[8.4,-400]],float)
RING=[(20.6,1100),(18.8,1550),(17.0,2100),(15.2,2850),(13.4,3800),(11.7,5000),(10.1,6600)]
def compose(parts):
    X,Z,O=shape(BN//2); r,sq,dr=O['r'],O['sq'],O['dr']; an=O['an']; f=fbm(X,Z,9*km,4,2); h=-420+f*160; rd=ridge(X,Z,2.3*km,5,6); rf=ridge(X,Z,1.0*km,4,13)
    # 海底往四洲抬
    s=sq+(fbm(X,Z,1.9*km,4,8)*.34+(rd-.5)*.42)*ss(0,2.5,sq)*(1-ss(7,9,sq)*.5); H=np.interp(s,SUM[:,0],SUM[:,1]); h=np.where(s<8.4,np.maximum(h,H+(rf-.5)*900*ss(1.2,2.4,sq)*(H>0)),h)
    for i,(R0,H0) in enumerate(RING):
        q=dr-R0-fbm(X,Z,3.1*km,3,26+i)*.20; w=.62-.02*i; g=fbm(X+i*9e3,Z,5.2*km,2,20+i); cut=ss(-.62,-.20,g); cr=.62+.62*rd; prof=np.where(q<0,np.clip(1+q/(w*.86),0,1),np.clip(1-q/w,0,1)); e=(H0*prof**1.15*cr+(rf-.5)*H0*.22*prof**.5)*(.05+.95*cut)-160*(1-ss(0,.16,prof)); h=np.where(prof>0,np.maximum(h,e),h)
    q=dr-61.6; ir=np.where(q<0,np.clip(1+q/2.3,0,1),1); out=ss(.9,3.4,q); H=8800*ir**1.1*(.60+.60*rd)+(rf-.5)*1400*ir-200*(1-ss(0,.12,ir)); h=np.where(q>-2.3,np.maximum(h,H)*(1-out)-4000*out,h)
    h=zoom(h.astype('f4'),2,order=1,mode='nearest',grid_mode=True); up=lambda a: zoom(a.astype('f4'),2,order=1,mode='nearest',grid_mode=True); O['isl']=up(O['isl']); O['D']={k:up(v) for k,v in O['D'].items()}
    A=np.zeros_like(h); own=np.zeros(h.shape,'u1')
    for k,(ph,pa,pr,pw,pf) in parts.items():
        n=ph.shape[0]; c=CEN[k]; kw=n*CELL; i0=int(round((c[0]*km-kw/2+HALF)/CELL)); j0=int(round((c[1]*km-kw/2+HALF)/CELL)); s_=np.s_[j0:j0+n,i0:i0+n]; d=O['isl'][s_] if k.isdigit() else O['D'][k][s_]; m=ss(-14000,-900,d); h[s_]=np.where(d>-14000,h[s_]*(1-m)+ph*m,h[s_]); A[s_]=np.where(d>0,pa,A[s_]); own[s_]=np.where(d>-900,(5 if k.isdigit() else 'NSEW'.index(k)+1),own[s_])
    return h,A,own
if __name__=='__main__':
    ks=sys.argv[1] if len(sys.argv)>1 else 'NSEW0123'; P={}
    with Pool(4) as p:
        for k,h,A,R,W,f in p.imap_unordered(cont,ks): P[k]=(h,A,R,W,f); print(k,'最高',round(float(h.max())),'陆地',round(float((h>0).mean()*(KW/2 if k.isdigit() else KW)**2/1e6)),'平方公里',round(time.time()-t0,1),flush=True)
    np.savez('build/world/parts.npz',**{f'{k}{i}':v for k,t in P.items() for i,v in enumerate(t)}) if ks=='NSEW0123' else None
    h,A,own=compose(P); np.save('build/world/h.npy',c4(h)); np.save('build/world/A.npy',c4(A)); np.save('build/world/own.npy',own)
    for k in P: np.save(f'build/world/R{k}.npy',P[k][2]); np.save(f'build/world/F{k}.npy',P[k][4])
    im=shade(np.where(h<-2000,-240,h*.8),CELL); Image.fromarray(im).resize((1100,1100),3).save('build/world/all.png'); a=BN//2-840; Image.fromarray(im[a:a+1680,a:a+1680]).resize((1000,1000),3).save('build/world/mid.png'); print('好了',round(time.time()-t0,1))
