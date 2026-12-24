# 河网：从汇水面积里描出一条条河，弯一弯、理顺水位，再把底图在河边压出河谷。写 build/world/{hb,rivers}.npy
import sys,time,numpy as np
from multiprocessing import Pool
sys.path.insert(0,'tools')
from world_shape import *
t0=time.time(); BN=4096; CELL=SIZE/BN; KW=163840.
TH=dict(N=26e6,S=14e6,E=12e6,W=60e6); RN=dict(N=2.0,S=2.6,E=2.4,W=1.5)
# 折线磨圆：切两遍角，再把直的地方多余的点去掉
def curve(V,ang=.15,far=150.):
    V=[np.asarray(v,'f8') for v in V]
    for _ in range(3): V=[np.r_[v[0],np.stack([v[:-1]*.75+v[1:]*.25,v[:-1]*.25+v[1:]*.75],1).ravel(),v[-1]] for v in V]
    x,z=V[0],V[1]; dx,dz=np.diff(x),np.diff(z); a=np.unwrap(np.arctan2(dz,dx)); l=np.hypot(dx,dz); K=[0]; t=d=0.
    for i in range(1,len(x)-1):
        t+=abs(a[i]-a[i-1]); d+=l[i-1]
        if t>ang or d>far: K.append(i); t=d=0.
    K.append(len(x)-1); return [v[K] for v in V]
def trace(k):
    I=k.isdigit(); n=int((KW/2 if I else KW)/CELL); c=dict(CEN,**{'0':(28,-28),'1':(28,28),'2':(-28,28),'3':(-28,-28)})[k]; i0=int(round((c[0]*km-n*CELL/2+HALF)/CELL)); j0=int(round((c[1]*km-n*CELL/2+HALF)/CELL)); h=np.load('build/world/h.npy',mmap_mode='r')[j0:j0+n,i0:i0+n].astype('f8').ravel(); A=np.load('build/world/A.npy',mmap_mode='r')[j0:j0+n,i0:i0+n].astype('f8').ravel(); R=np.load(f'build/world/R{k}.npy').ravel(); fx=np.load(f'build/world/F{k}.npy').ravel(); th=TH.get(k,9e6)
    on=(A>th)&(fx==0)&(h>-2); ids=np.where(on)[0]; don=np.zeros(h.size,int); r=R[ids]; ok=(r>=0); np.add.at(don,r[ok&on[np.maximum(r,0)]],1); heads=[i for i in ids if don[i]==0]; heads.sort(key=lambda i:-A[i]); 
    # 先走最长的：从源头往下，碰到走过的就停
    ln_=np.zeros(h.size); order=ids[np.argsort(-A[ids])]; L={}
    def path(i):
        P=[i]; 
        while True:
            j=R[P[-1]]
            if j<0: break
            P.append(j)
            if not on[j] or seen[j]: break
        return P
    seen=np.zeros(h.size,bool); H2=[]
    for i in heads:
        j=i; m=0
        while j>=0 and on[j]: m+=1; j=R[j]
        H2.append((m,i))
    H2.sort(reverse=True); out=[]; N1=[NS1 for NS1 in range(3)]
    for m,i in H2:
        P=path(i)
        if len(P)<5: continue
        for q in P: seen[q]=True
        P=np.array(P); x=(i0+P%n+.5)*CELL-HALF; z=(j0+P//n+.5)*CELL-HALF; y=h[P].copy(); a=np.maximum.accumulate(np.maximum(A[P],th)); w=np.clip(RN.get(k,2.4)*(a/1e6)**.46,3,64)
        # 水位只能往下走，两头不动，中间抹顺
        y=np.minimum.accumulate(y); last=not on[P[-1]]; y[-1]=min(y[-1],y[-2]);
        if last and fx[P[-1]] and h[P[-1]]<=0: y[-1]=0
        def sm(v,s,it):
            v=v.copy()
            for _ in range(it): v[1:-1]=(v[:-2]+v[2:])*.25+v[1:-1]*.5
            return v
        x=sm(x,0,5); z=sm(z,0,5); y=np.maximum(sm(y,0,8),0 if h[P[-1]]<=0 else -1e9); y=np.minimum.accumulate(y)
        # 加密再加弯：平地上弯得厉害
        s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]; q=np.linspace(0,s[-1],max(3,int(s[-1]/82))); X,Z_,Y,W=[np.interp(q,s,v) for v in (x,z,y,w)]; tx=np.gradient(X); tz=np.gradient(Z_); l=np.hypot(tx,tz)+1e-6; sl=-np.gradient(Y)/l; amp=np.clip(W*2.2,16,95)*(1-ss(.004,.06,sl))+9; e=np.minimum(np.arange(len(q)),np.arange(len(q))[::-1]); amp=amp*ss(0,5,e); u=q/np.clip(W*13,170,760); mz=np.sin(u*5.1+2.2*np.sin(u*1.7+i))*.8+np.sin(u*8.3+i%7)*.2; X=X-tz/l*mz*amp; Z_=Z_+tx/l*mz*amp; X,Z_,Y,W=curve([X,Z_,Y,W])
        out.append(np.stack([X,Z_,Y,W],1).astype('f4'))
    return k,out
if __name__=='__main__':
    with Pool(4) as p: RV=dict(p.imap_unordered(trace,'NSEW0123'))
    allr=[r for k in 'NSEW0123' for r in RV[k]]; print({k:(len(v),int(sum(np.hypot(*np.diff(r[:,:2],axis=0).T).sum() for r in v)/1000)) for k,v in RV.items()},'公里；点',sum(map(len,allr)),round(time.time()-t0,1))
    # 底图沿河压低：离河 d 米处不高过 水位+坡
    h=np.load('build/world/h.npy').astype('f4'); cap=np.full(h.shape,1e9,'f4')
    P=np.concatenate(allr); 
    r_=5
    for dj in range(-r_,r_+1):
        for di in range(-r_,r_+1):
            i=np.floor((P[:,0]+HALF)/CELL).astype(int)+di; j=np.floor((P[:,1]+HALF)/CELL).astype(int)+dj; d=np.hypot((i+.5)*CELL-HALF-P[:,0],(j+.5)*CELL-HALF-P[:,1]); v=(P[:,2]-1.5+np.maximum(0,d-P[:,3]*.5-30)*(.10+.00045*np.maximum(d-60,0))).astype('f4'); np.minimum.at(cap,(np.clip(j,0,BN-1),np.clip(i,0,BN-1)),v)
    k_=60.; m=cap<1e8; t=np.clip(.5+.5*(h[m]-cap[m])/k_,0,1); h[m]=h[m]*(1-t)+cap[m]*t-k_*t*(1-t)*.5; np.save('build/world/hb.npy',h); off=np.cumsum([0]+[len(r) for r in allr]); from landpy import L as LL; q=np.ascontiguousarray(P[:,:2],'f8'); import ctypes; LL.unwarp.argtypes=[ctypes.c_void_p,ctypes.c_int]; LL.unwarp(q.ctypes.data,len(q)); P[:,:2]=q; np.savez('build/world/rivers.npz',P=P,off=off); print('写好',round(time.time()-t0,1))
