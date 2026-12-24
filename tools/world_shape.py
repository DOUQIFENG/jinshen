# 世界的样子：须弥山在中间，七重金山围着，四大部洲在四面，最外一圈铁围山。x 往东，z 往南，单位米
import numpy as np
from scipy.ndimage import zoom,gaussian_filter,map_coordinates
SIZE=524288.; HALF=SIZE/2
ss=lambda a,b,x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def grid(n,box=None):                                                                    # [z,x]；box=(x0,z0,边长)
    x0,z0,s=box or (-HALF,-HALF,SIZE); c=((np.arange(n)+.5)*s/n).astype('f8'); return tuple(a.astype('f4') for a in np.meshgrid(c+x0,c+z0,indexing='xy'))
import ctypes,os
_L=ctypes.CDLL('build/erode.so'); _f=np.ctypeslib.ndpointer('f4',flags='C')
for _n in ('fbm','ridge'): getattr(_L,_n).argtypes=[ctypes.c_long,_f,_f,_f,ctypes.c_double,ctypes.c_int,ctypes.c_int]
def _call(n,X,Z,w,o,k): X=np.ascontiguousarray(X,'f4'); Z=np.ascontiguousarray(Z,'f4'); r=np.empty(X.shape,'f4'); getattr(_L,n)(X.size,X,Z,r,w,o,k); return r
fbm=lambda X,Z,w,o,k: _call('fbm',X,Z,w,o,k)                                               # 波长 w 米，o 层，第 k 组种子
ridge=lambda X,Z,w,o,k: _call('ridge',X,Z,w,o,k)
km=4000.      # 图上的一格：整个世界放大四倍，下面都按这个写
KM=1000.
def seg(X,Z,P):                                                                          # 到折线的距离，和走到了哪（0..1）
    P=np.array(P,float)*km; L=np.r_[0,np.cumsum(np.hypot(*(P[1:]-P[:-1]).T))]; b=np.full(X.shape,1e12); at=np.zeros(X.shape)
    for i in range(len(P)-1):
        a=P[i]; d=P[i+1]-a; l=(d**2).sum(); t=np.clip(((X-a[0])*d[0]+(Z-a[1])*d[1])/l,0,1); q=(X-a[0]-t*d[0])**2+(Z-a[1]-t*d[1])**2; m=q<b; b=np.where(m,q,b); at=np.where(m,(L[i]+t*np.sqrt(l))/L[-1],at)
    return np.sqrt(b),at
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
CEN=dict(N=(0,-41),S=(0,41),E=(41,0),W=(-41,0))
def lands(X,Z):                                                                          # 四洲各自离海岸多远（米，里头为正）
    x,z=X/km,Z/km; w=fbm(X,Z,15*km,3,3)*2.9+fbm(X,Z,4.2*km,3,9)*1.0; w2=fbm(X,Z,1.3*km,3,14)*.30
    N=smin(smin(16.2-np.abs(x),13.6-np.abs(z+41.3),3.),(27.5-np.abs(x)-np.abs(z+41.3))*.72,3.)
    S=smin(smin(16.8-(z-26)*.31-np.abs(x),z-26.4,3.),57.2-z,3.)
    E=smin(16.2-np.hypot(x-40.5,z),np.hypot(x-55.5,z*.92)-10.6,2.6)
    W=15.8-np.hypot(x+41,z)
    return {k:(v+w+w2)*km for k,v in dict(N=N,S=S,E=E,W=W).items()}
# 山脉的脊：点、半宽（公里）、多高
SPINE=dict(
 N=[([(-14,-50.5),(-9,-53),(-2,-52),(5,-53.2),(12,-51)],4.2,1.05),([(12,-51),(14.2,-46),(12.2,-40),(13.8,-34)],3.0,.85),([(-14,-50.5),(-13.2,-43),(-14.4,-35)],2.6,.62),([(-6.5,-39.5),(-4.2,-41.2),(-1.8,-40.4)],1.9,.60),([(4.5,-45.5),(6.5,-43.6)],1.5,.42)],
 S=[([(-11,32.5),(-5.5,31.2),(0,33.2),(5,32.2),(10.5,35)],3.3,.95),([(4,35),(6.2,41),(3.5,47),(1,52)],2.5,.48),([(-9,36),(-7.6,43)],2.2,.38)],
 E=[([(47.5,-12.5),(39,-11.5),(32.6,-6.5),(30.6,0),(32.4,6.8),(38.8,11.7),(47.2,12.6)],2.9,.55),([(36.5,-3),(38.5,2.5)],2.0,.35)],
 W=[([(-52.5,-6.5),(-54,0),(-51,7.5),(-44.5,12)],3.0,.72),([(-46,-12.5),(-38,-13),(-31,-9.5)],2.6,.50),([(-41.5,-1.5),(-38.5,1)],1.4,.40)])
MID=[(24.5,-31.6,2.9),(31.4,-24.4,2.5),(31.2,24.6,2.7),(24.2,31.8,2.4),(-24.6,31.4,2.8),(-31.6,24.2,2.3),(-31.2,-24.8,2.6),(-24.2,-31.6,2.5)]   # 八中洲
def shape(n,box=None):
    X,Z=grid(n,box); x,z=X/km,Z/km; r=np.hypot(x,z); D=lands(X,Z); O={}
    land=np.maximum.reduce(list(D.values())); own=np.argmax(np.stack(list(D.values())),0)                          # N S E W 的号
    isl=np.max([(R-np.hypot(x-a,z-b))*km for a,b,R in MID],0)+fbm(X,Z,3.4*km,4,21)*1.5*km
    # 须弥山：四方，一层层收上去，腰细顶宽；七金山一圈圈矮下去；铁围山
    an=np.arctan2(z,x); sq=(np.abs(x)**5+np.abs(z)**5)**.2; wob=fbm(X,Z,2.4*km,4,27)
    dr=r+fbm(X,Z,5.5*km,3,33)*.62; O['x'],O['z'],O['r'],O['sq'],O['wob'],O['dr'],O['an']=x,z,r,sq,wob,dr,an
    U=np.zeros_like(x); warp=(fbm(X,Z,6.*km,3,5)*1.5*km,fbm(X,Z,6.*km,3,11)*1.5*km)
    for i,k in enumerate('NSEW'):
        m=np.zeros_like(x)
        for P,w,s in SPINE[k]: d,_=seg(X+warp[0],Z+warp[1],P); m=np.maximum(m,s*np.exp(-(d/km/w/1.22)**2*1.15))
        U=np.where(own==i,m,U)
    O.update(D=D,land=land,own=own,isl=isl,U=U); return X,Z,O
