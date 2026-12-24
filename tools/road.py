"""山道的走向和地形：从山脚牌坊到山门前的台阶。地形、石阶、摆设、运行时的落脚高度都按这里算。
坐标和院子是同一套：院子地面 y=0，山门朝南（+z），往下走 z 变大。"""
import numpy as np
from sdf import fbm,ss
# 平台：名字, 中心 x z, 半宽 半深, 转角（度）, 高度
AREAS=[('foot',-27.,223.5,13.,10.5,6.,-47.),('rest',-32.5,194.,6.,5.6,8.,-40.5),('mouth',13.2,139.5,7.6,7.4,0.,-37.),('mid',-.25,110.3,3.5,2.35,-27.8,-26.25),('half',-15.5,81.,8.6,7.6,0.,-15.5),('fore',0.,43.3,11.6,10.3,0.,-4.5),('tomb',-38.5,106.,11.5,10.,-4.,-25.5),('turn',-28.6,74.9,4.8,2.7,0.,-15.5)]
WALLED=('fore','half','mid','mouth','tomb','turn')                                                         # 四周砌了护墙的
# 石阶：名字, 下端 x z y, 上端 x z y, 半宽
FLY=[('f1',(-28.6,213.2,-47.),(-31.2,199.5,-40.5),3.1),('f2a',(11.4,132.3,-37.),(.75,112.15,-26.25),3.1),('f2b',(-1.25,108.4,-26.25),(-11.9,88.2,-15.5),3.1),('f3',(-10.9,73.6,-15.5),(-4.,53.4,-4.5),3.1),('f4',(-31.2,95.9,-25.5),(-31.2,77.5,-15.5),2.0),('f5',(17.,158.9,-43.2),(17.,147.05,-37.),1.7)]
# 林子里踩出来的小路，和两头接平台
WOOD=np.array([(-31.2,189.5,-40.5),(-29.6,184.5,-40.35),(-25.5,179.,-40.),(-20.2,174.4,-39.4),(-15.2,169.6,-38.7),(-10.6,164.6,-38.0),(-6.9,160.4,-37.55)],float)
BRIDGE=((-6.9,160.4,-37.5),(8.6,146.4,-37.),1.95,1.15)                                  # 两头，半宽，拱起多高
# 溪：从上游到下游（床面高度）；中间那一跌是冻住的瀑布
BROOK=np.array([(-20.,126.,-33.6),(-17.,130.,-34.5),(-10.5,139.5,-37.2),(-8.6,142.2,-41.9),(1.0,153.4,-42.9),(9.,164.,-44.),(14.,170.5,-44.6),(20.5,176.,-47.5),(24.,186.,-53.),(36.,197.,-60.)],float)
CLEAR=(-22.5,176.5,9.5)                                                                    # 林间空地：圆
GLADE=[(-40.5,175.,7.6,-40.35),(13.2,169.6,5.6,-44.55)]                                    # 另两块空地：林子西头的小屋、溪下游的冰潭
# 岔路：名字, 折线, 半宽
EAST=np.array([(-20.2,174.4,-39.4),(-12.,179.2,-40.3),(-3.,179.,-41.7),(4.5,174.2,-43.2),(9.5,169.5,-44.4)],float)      # 林子东头下到溪里
BED=np.array([(-8.0,143.1,-41.8),(1.0,153.4,-42.75),(9.,164.,-43.9),(13.,169.5,-44.5)],float)                         # 冻住的溪面
BANK=np.array([(7.5,161.5,-43.7),(12.5,161.6,-43.4),(17.,160.4,-43.2)],float)
WLINK=np.array([(-29.6,178.5,-40.1),(-36.,176.,-40.3)],float)
CLIFF=np.array([(-44.5,169.5,-40.2),(-49.2,162.5,-38.9),(-51.6,152.,-36.6),(-50.2,141.,-34.0),(-52.2,130.,-31.2),(-50.4,122.6,-28.4),(-46.4,117.4,-25.9),(-44.,115.4,-25.5)],float)   # 崖上的栈道
TOMBP=np.array([(-3.0,111.8,-26.25),(-9.,114.6,-26.5),(-17.5,113.6,-26.3),(-24.5,109.9,-25.8),(-27.8,107.6,-25.5)],float)  # 长阶半腰拐去塔林
PATHS=[('wood',WOOD,3.2),('east',EAST,2.6),('bed',BED,2.3),('bank',BANK,2.1),('wlink',WLINK,3.2),('cliff',CLIFF,1.4),('tombp',TOMBP,1.9)]
def rot(a): a=np.radians(a); return np.cos(a),np.sin(a)
def rect(X,Z,A):
    """到平台边的距离，里面是负的"""
    _,cx,cz,hx,hz,a,_y=A; c,s=rot(a); x,z=X-cx,Z-cz; u=np.abs(x*c-z*s)-hx; v=np.abs(x*s+z*c)-hz; return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)
def fly(X,Z,F):
    """石阶：沿坡走了几分之几、横向离中线多远、长度"""
    _,a,b,hw=F; dx,dz=b[0]-a[0],b[1]-a[1]; L=np.hypot(dx,dz); dx/=L; dz/=L; x,z=X-a[0],Z-a[1]; return (x*dx+z*dz)/L,-x*dz+z*dx,L
def flyd(X,Z,F): t,o,L=fly(X,Z,F); u=np.maximum(-t,t-1)*L; v=np.abs(o)-F[3]; return np.hypot(np.maximum(u,0),np.maximum(v,0))+np.minimum(np.maximum(u,v),0)
def line(X,Z,P):
    """到折线的距离、折线上最近点的高度、走到第几米、在左边还是右边"""
    sh=X.shape; X=X.ravel(); Z=Z.ravel(); D=np.full(X.size,1e9); Y=np.zeros(X.size); S=np.zeros(X.size); O=np.zeros(X.size); l0=0.
    for a,b in zip(P[:-1],P[1:]):
        dx,dz=b[0]-a[0],b[1]-a[1]; L=np.hypot(dx,dz); x,z=X-a[0],Z-a[1]; t=np.clip((x*dx+z*dz)/L/L,0,1); d=np.hypot(x-dx*t,z-dz*t); k=d<D; D[k]=d[k]; Y[k]=(a[2]+(b[2]-a[2])*t)[k]; S[k]=(l0+t*L)[k]; O[k]=np.sign(-x*dz+z*dx)[k]; l0+=L
    return D.reshape(sh),Y.reshape(sh),S.reshape(sh),O.reshape(sh)
def noise(X,Z,f,o=4,s=0.): return fbm(np.stack([X.ravel(),np.full(X.size,s*1.),Z.ravel()],1),f,o).reshape(X.shape)
# 天然山形：在路两旁按坡度撒控制点，薄板样条穿过去
SIDE={'foot':(-.10,-.55,.05,.30),'f1':(-.35,-.50,.26,.45),'rest':(-.28,-.50,.24,.45),'wood':(.16,.42,-.20,-.62),'bridge':(-.1,.2,-.3,-.5),'mouth':(-.5,-.4,.45,.62),'f2a':(-.50,-.42,.62,.70),'mid':(-.5,-.5,.62,.72),'f2b':(-.48,-.52,.62,.74),'half':(-.72,-.80,.55,.70),'f3':(-.75,-.82,.52,.68),'fore':(-.78,-.85,.48,.66),'east':(-.05,-.12,.10,.05),'bed':(.4,.5,.4,.5),'bank':(.2,.4,-.1,.2),'cliff':(-1.7,-1.0,1.3,.55),'tombp':(-.32,-.42,.34,.36),'tomb':(-1.1,-1.0,.30,.42),'f4':(-.9,-.9,.10,.30),'turn':(-.8,-.8,.2,.3),'f5':(.3,.5,.3,.45),'glade':(.25,.4,-.1,-.3)}
def spine():
    """整条路的中线：[x,z,y,段名]，从山脚到山门"""
    A={a[0]:a for a in AREAS}; P=[]
    def seg(a,b,n):
        m=max(1,int(round(np.hypot(b[0]-a[0],b[1]-a[1])/3.5)))
        for i in range(m): t=(i+.5)/m; P.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,n))
    ar=lambda n: P.append((A[n][1],A[n][2],A[n][6],n)); P.append((-26.4,231.,-47.,'foot')); ar('foot'); F={f[0]:f for f in FLY}
    seg(F['f1'][1],F['f1'][2],'f1'); ar('rest')
    for a,b in zip(WOOD[:-1],WOOD[1:]): seg(a,b,'wood')
    seg(BRIDGE[0],BRIDGE[1],'bridge'); ar('mouth'); seg(F['f2a'][1],F['f2a'][2],'f2a'); ar('mid'); seg(F['f2b'][1],F['f2b'][2],'f2b'); ar('half'); seg(F['f3'][1],F['f3'][2],'f3'); ar('fore'); P.append((0.,36.,-4.5,'fore')); return P
def extra():
    """岔路的中线，每条一串"""
    A={a[0]:a for a in AREAS}; F={f[0]:f for f in FLY}; out=[]
    def seg(a,b,n,P,st=3.5):
        m=max(1,int(round(np.hypot(b[0]-a[0],b[1]-a[1])/st)))
        for i in range(m): t=(i+.5)/m; P.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t,a[2]+(b[2]-a[2])*t,n))
    for n,L in (('east',EAST[1:]),('bank',BANK),('cliff',CLIFF[:-1]),('tombp',TOMBP[1:])):
        P=[]; [seg(a,b,n,P) for a,b in zip(L[:-1],L[1:])]; out.append(P)
    for n in ('f4','f5'): P=[]; seg(F[n][1],F[n][2],n,P); out.append(P)
    T=A['tomb']; out.append([(T[1],T[2]+6,T[6],'tomb'),(T[1],T[2],T[6],'tomb'),(T[1],T[2]-6,T[6],'tomb')]); x,z,_r,y=GLADE[0]; out.append([(x+4,z+3,y,'glade'),(x,z,y,'glade'),(x-3,z-4,y,'glade')]); return out
_R=None
def nature(X,Z,old):
    """没修路之前的山。old：原来那座山的高度函数"""
    global _R
    if _R is None:
        from scipy.interpolate import RBFInterpolator
        CH=[spine()]+extra(); C=[(p[0],p[1],p[2]) for c in CH for p in c]; Q=np.array(C)
        for SP in CH:
            for i,p in enumerate(SP):
                a=SP[max(0,i-1)]; b=SP[min(len(SP)-1,i+1)]; dx,dz=b[0]-a[0],b[1]-a[1]; L=np.hypot(dx,dz) or 1; rx,rz=-dz/L,dx/L; s=SIDE[p[3]]; ar=next((q for q in AREAS if q[0]==p[3]),None); w=ar[3]+1 if ar else 8.5 if p[3]=='glade' else 2.6 if p[3] in ('cliff','east','bank','tombp','f5') else 4.2 if p[3]!='wood' else 5.
                for sg,s1,s2 in ((-1,s[0],s[1]),(1,s[2],s[3])):
                    for d,h in ((w+7,s1*7),(w+20,s1*7+s2*13),(w+40,s1*7+s2*33)):
                        x,z=p[0]+rx*sg*d,p[1]+rz*sg*d; q=np.hypot(Q[:,0]-x,Q[:,1]-z).min()
                        if q>d*.72 and q>w+3 and z>30: C.append((x,z,p[2]+h))
        # 四周接回原来的山
        for x in np.arange(-150,171,20.):
            for z in (26.,33.): 
                if abs(x)>24: C.append((x,z,float(old(np.array([[x]]),np.array([[z]]))[0,0])))
        for x,z,y in ((-90,60,-62),(-120,110,-88),(-110,170,-96),(-95,230,-92),(-75,270,-84),(-30,275,-66),(20,270,-70),(60,240,-66),(80,200,-40),(70,160,-8),(64,120,14),(60,80,26),(110,120,46),(120,180,10),(130,240,-40),(-70,130,-72),(-68,95,-66),(-62,200,-62),(-67,150,-70),(-33,143,-25),(-35,130,-21.5),(-32,120,-22),(-30,154,-31),(40,60,18),(-28,262,-54),(-23,246,-49.5),(0,215,-55),(12,190,-56),(30,150,-26)): C.append((x,z,y))
        C=np.array(C,float); k=np.unique(np.round(C[:,:2]),axis=0,return_index=True)[1]; C=C[k]; _R=RBFInterpolator(C[:,:2],C[:,2],kernel='thin_plate_spline',smoothing=6.)
        # 控制点高矮不一会顶出一个个尖包：离路远的地方抹平
        from scipy.ndimage import gaussian_filter; from scipy.interpolate import RegularGridInterpolator
        gx=np.arange(-170,192,2.); gz=np.arange(4,312,2.); GX,GZ=np.meshgrid(gx,gz,indexing='ij'); N=_R(np.stack([GX.ravel(),GZ.ravel()],1)).reshape(GX.shape); _R=(_R,RegularGridInterpolator((gx,gz),gaussian_filter(N,4.5),bounds_error=False,fill_value=None))
    Q=np.stack([X.ravel(),Z.ravel()],1); k=ss(2.,13.,reach(X,Z)); return _R[0](Q).reshape(X.shape)*(1-k)+_R[1](Q).reshape(X.shape)*k
def reach(X,Z):
    """离能走的地方多远（负的在里面）"""
    d=np.full(X.shape,1e9)
    for A in AREAS: d=np.minimum(d,rect(X,Z,A))
    for F in FLY: d=np.minimum(d,flyd(X,Z,F))
    for _n,P,w in PATHS: d=np.minimum(d,line(X,Z,P)[0]-w)
    for x,z,q in [CLEAR]+[g[:3] for g in GLADE]: d=np.minimum(d,np.hypot(X-x,Z-z)-q)
    a,b,hw,_=BRIDGE; return np.minimum(d,line(X,Z,np.array([a,b]))[0]-hw)
def ground(X,Z,old,fine=True):
    h=nature(X,Z,old); R=reach(X,Z); far=ss(6,34,R); n=noise(X,Z,.022,4,3.); n2=noise(X,Z,.10,3,8.); rid=1-np.abs(noise(X,Z,.030,3,19.))*2.2; h=h+far*(n*9+rid*3.2-2.)+ss(1.5,9,R)*(n2*1.6)
    # 靠山那一面是凿出来的石壁
    for F,k in ((FLY[1],3.0),(FLY[2],3.6),(FLY[3],2.4)):
        t,o,L=fly(X,Z,F); w=ss(-.02,.10,t)*ss(1.04,.93,t); e=o-F[3]; c=.75+.5*noise(X,Z,.16,4,31.); h=h+w*k*c*ss(.7,3.2,e)*ss(17,6,e)
    A=AREAS[4]; e=X-(A[1]+A[3]); h=h+2.6*ss(.4,3,e)*ss(14,5,e)*ss(A[4]+1,A[4]-3,np.abs(Z-A[2]))
    d,y,s,o=line(X,Z,CLIFF); e=d*o; tot=float(np.hypot(*(CLIFF[1:,:2]-CLIFF[:-1,:2]).T).sum()); k=ss(13.,7.5,d)*ss(1.5,6.,s)*ss(tot-1.,tot-5.,s); c=.8+.5*noise(X,Z,.13,4,37.); up=y+.4+np.maximum(0,e-1.55)*2.9*c; up=np.minimum(up,np.maximum(h,y+4.5+2.5*c)+.35*np.maximum(0,e-4)); dn=y-1.0-np.maximum(0,1.75-e)*1.55*c; v=np.where(e>1.55,up,dn); h=h*(1-k)+v*k
    # 溪谷
    d,y,s,_o=line(X,Z,BROOK); bed=y-.25+.10*noise(X,Z,.9,3,5.); v=bed+np.maximum(0,d-1.9)*(1.05+.35*noise(X,Z,.2,3,13.)); k=ss(15,5,d); h=h*(1-k)+np.minimum(h,v)*k
    k=ss(27.5,24.8,np.abs(X))*ss(37,33.4,Z); h=h*(1-k)+(-5.1+.18*noise(X,Z,.35,3,51.))*k
    # 能走的地方削平
    def flat(d,y,w,soft=0.):
        nonlocal h; k=ss(w,.25,d); h=h*(1-k)+(y+soft)*k
    q=.10*noise(X,Z,.35,4,2.)+.05*noise(X,Z,1.1,3,4.); dw=line(X,Z,WOOD)[0]
    for n,P,w in PATHS:
        if n=='cliff': continue
        d,y,s,_o=line(X,Z,P); i=max(.4,w-.8); flat(np.maximum(0,d-i),y,4.2 if n=='wood' else 3.0 if n!='bed' else 1.2,(q-.05*np.exp(-(d/.9)**2)+.10*ss(1.0,2.6,d))*(.0 if n=='bed' else 1.))
    dc=np.hypot(X-CLEAR[0],Z-CLEAR[1]); u=(X-CLEAR[0])*.66-(Z-CLEAR[1])*.75; k=ss(CLEAR[2]+4.5,CLEAR[2]-1.5,dc)*ss(1.2,3.2,dw); h=h*(1-k)+(-39.6+u*.055+q*1.6+.12)*k
    for x,z,rr,y in GLADE: flat(np.maximum(0,np.hypot(X-x,Z-z)-rr+1.2),y,4.6 if y>-42 else 2.4,q*(1. if y>-42 else 0.))
    for A in AREAS:
        d=rect(X,Z,A); w=A[0] in WALLED
        for o in AREAS:
            if w and o[0]!=A[0] and o[6]==A[6] and o[0] in WALLED: d=np.minimum(d,rect(X,Z,o))
        edge=.0 if w else .16*ss(-2.2,.2,d)*(.6+.8*noise(X,Z,.5,3,7.)); flat(np.maximum(0,d+.92) if w else np.maximum(0,d-.15),A[6]+(-.02 if A[0]!='foot' else .0)+edge+.012*noise(X,Z,.6,3,1.),.80 if w else 2.4 if A[0]!='foot' else 6.)
    for F in FLY:
        t,o,L=fly(X,Z,F); y=F[1][2]+(F[2][2]-F[1][2])*np.clip(t,0,1); u=np.maximum(-t,t-1)*L; e=np.abs(o)-F[3]; ins=ss(.9,.05,np.maximum(np.maximum(u,e),0)); cut=y-.55; h=h*(1-ins)+np.minimum(h,cut)*ins; side=ss(2.2,.5,e)*ss(-.1,.35,e)*(u<0); h=h*(1-side)+np.maximum(np.minimum(h,y+1.6),y-.25)*side*1.
    # 桥底下不能顶上来；桥头垫平
    a,b,hw,ar=BRIDGE; d,y,s,_o=line(X,Z,np.array([a,b])); L=np.hypot(b[0]-a[0],b[1]-a[1]); en=np.minimum(s,L-s); k=ss(hw+1.4,hw-.2,d)*ss(2.0,3.4,en); h=np.where(k>0,h*(1-k)+np.minimum(h,y-1.6)*k,h); k=ss(hw+2.4,hw+.2,d)*ss(2.6,.9,en); h=h*(1-k)+(y-.10)*k
    return h
def rough_ground(X,Z,old):
    """远处的粗地形：路附近沉下去，让细地形盖住；溪谷只在细地形里挖"""
    h=ground(X,Z,old); R=reach(X,Z); return h-9.*ss(13.8,8.5,R)
