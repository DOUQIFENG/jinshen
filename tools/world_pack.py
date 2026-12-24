# 底图打包：样条系数、压成小块；湖的形状。web/assets/w/{low,t??}.bin
import sys,zlib,time,os,numpy as np
from scipy.ndimage import spline_filter
sys.path.insert(0,'tools')
from world_shape import *; from landpy import enc,BN,TN,TB,LN
t0=time.time(); h=np.load('build/world/hb.npy').astype('f8'); h=np.maximum(h,-4000)
q=enc(spline_filter(h,3,mode='nearest')); q=np.pad(q,((1,7),(1,7)),mode='edge'); np.save('build/world/q.npy',q)
l=h.reshape(LN,4,LN,4).mean((1,3)); ql=np.pad(enc(spline_filter(l,3,mode='nearest')),((1,3),(1,3)),mode='edge'); np.save('build/world/ql.npy',ql)
def pk(a):
    a=a.astype('i4'); r=a.copy(); r[:,1:]-=a[:,:-1]; r[1:]-=a[:-1]; r[1:,1:]+=a[:-1,:-1]; r=r.astype('i2').astype('i4'); z=((r<<1)^(r>>31))&0xffff; return zlib.compress((z&255).astype('u1').tobytes()+(z>>8).astype('u1').tobytes(),9)
os.makedirs('web/assets/w',exist_ok=True); n=len(open('web/assets/w/low.bin','wb').write(b'') and b'' or b''); b=pk(ql); open('web/assets/w/low.bin','wb').write(b); T=0; S=[]
from multiprocessing import Pool
def one(k): tz,tx=k//8,k%8; b_=pk(q[tz*TN:tz*TN+TB,tx*TN:tx*TN+TB]); open(f'web/assets/w/t{tz}{tx}.bin','wb').write(b_); return len(b_)
with Pool(4) as p: S=p.map(one,range(64)); T=sum(S)
print('低清',len(b),'全部小块',T,'最大一块',max(S),round(time.time()-t0,1))
