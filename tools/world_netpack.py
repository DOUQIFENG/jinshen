# 河、路、地点、湖 → web/assets/w/net.bin；离线工具用 build/world/net.npz
import sys,zlib,os,numpy as np
sys.path.insert(0,'tools')
from world_shape import *
import world_build as WB
r=np.load('build/world/rivers.npz'); P=[r['P']]; T=[np.zeros(len(r['P']),'u1')]; T[0][r['off'][1:]-1]=128
RD='build/world/roads2.npz' if os.path.exists('build/world/roads2.npz') and os.path.getmtime('build/world/roads2.npz')>os.path.getmtime('build/world/roads.npz') else 'build/world/roads.npz'
if os.path.exists(RD): q=np.load(RD); P.append(q['P']); T.append(q['T'])
P=np.concatenate(P).astype('f8'); T=np.concatenate(T)
ST='build/world/sites2.npy' if RD.endswith('roads2.npz') else 'build/world/sites.npy'
O=np.load(ST) if os.path.exists(ST) else np.zeros((0,8))
# 湖：每个湖 32 个方向各量一下岸在哪
K=[]
from landpy import Land; LD=Land()
for k in 'NSEW':
    for lx,lz,lr,ly in WB.CFG[k]['lake']:
        cx,cz=lx*km,lz*km; R=[]
        for i in range(32):
            t=i/8.; X=1-abs(t-2) if t<=4 else 0; q=i/8; 
            # 和 land.c 里的走法一致：t=X/(|X|+|Z|)，前半圈 Z>0，后半圈 Z<0
            if q<2: X=q-1; Z=1-abs(X)
            else: X=3-q; Z=-(1-abs(X))
            n=np.hypot(X,Z); ux,uz=X/n,Z/n; d=np.arange(0,lr*km*2.4,64.); x=(cx+ux*d).astype('f4'); z=(cz+uz*d).astype('f4'); m=np.hypot(x/km-lx,z/km-lz)+fbm(x,z,2.6*km,3,35)*lr*.55<lr; j=np.where(~m)[0]; R.append(d[j[0]] if len(j) else d[-1])
        def dirn(i): q=(i/8.)%4; X,Z=(q-1,1-abs(q-1)) if q<2 else (3-q,-(1-abs(3-q))); n=np.hypot(X,Z); return X/n,Z/n
        def edge(i):                                                                # 这个方向上湖盆到哪为止
            X,Z=dirn(i); d=np.arange(0,lr*km*2.4,64.); x=(cx+X*d).astype('f4'); z=(cz+Z*d).astype('f4'); j=np.where(~(np.hypot(x/km-lx,z/km-lz)+fbm(x,z,2.6*km,3,35)*lr*.55<lr))[0]; return d[j[0]] if len(j) else d[-1]
        for i in range(32):                                                        # 岸外头要是陡坡或者河谷，湖就往里缩
            E=[(dirn(i+u),edge(i+u)) for u in (-.75,-.5,-.25,0,.25,.5,.75)]
            for _ in range(9):
                if not any(R[i]+150+d>e+20 and LD.at(cx+X*(R[i]+150+d),cz+Z*(R[i]+150+d),40.)[5]<ly-16 for (X,Z),e in E for d in (30,80,140)): break
                R[i]-=96
        K.append([cx,cz,ly,max(R)+400]+[float(v) for v in R])
K=np.array(K,'f8'); np.savez('build/world/net.npz',P=P.astype('f4'),T=T,O=O,K=K.astype('f4'))
def pl(a): a=np.asarray(a,'i8'); d=np.diff(a,prepend=0).astype('i4'); z=((d<<1)^(d>>31)).astype('u4'); return b''.join(((z>>(8*i))&255).astype('u1').tobytes() for i in range(4))
n,m,k=len(P),len(O),len(K); b=np.array([n,m,k],'u4').tobytes()+pl(np.round(P[:,0]*4))+pl(np.round(P[:,1]*4))+pl(np.round(P[:,2]*8))+np.clip(np.round(P[:,3]*2),0,255).astype('u1').tobytes()+T.tobytes()
b+=pl(np.round(O[:,0]*4))+pl(np.round(O[:,1]*4))+pl(np.round(O[:,2]*8))+pl(np.round(O[:,3]*4))+pl(np.round(O[:,4]*1e4))+pl(np.round(O[:,5]*1e3))+O[:,6].astype('u1').tobytes()+pl(O[:,7]) if m else b''
b+=np.pad(np.zeros(0,'u1'),(0,(-len(b))%4)).tobytes()+K.astype('f4').tobytes(); z=zlib.compress(b,9); open('web/assets/w/net.bin','wb').write(z); print('点',n,'地点',m,'湖',k,'字节',len(z))
