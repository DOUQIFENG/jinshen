"""山门殿、台基、院墙、栏杆、台阶、影壁：几何。python hall_build.py"""
import sys,time; sys.path.insert(0,'tools')
from kit import *; import kit; from sdf import hexc; import pickle
FAR=kit.FAR; DOOR=[]; t0=time.time(); H=Kit(); W=Kit(); FZ=-17.; BZ=-27.; CX=[-13,-8,-3.2,3.2,8,13]; Y0=.95; CH=7.0
# 台基
H.box('block',(0,Y0/2-.05,-21.6),(15.6,Y0/2+.05,7.4),uvs=3.,bev=.04,sub=.8); H.box('block',(0,Y0-.07,-21.6),(15.8,.09,7.6),uvs=3.,bev=.03,sub=.8)
for sx in (0,):
    for i in range(6): H.box('block',(sx,.075+.15*i,-13.98+.36*(5-i)-.0),(3.6,.078,.36),uvs=3.,bev=.02,sub=.9)
    for x in (-3.95,3.95): H.beam('block',(x,.18,-11.75),(x,.98,-14.3),.55,.34,uvs=3.,bev=.03)
# 柱、墙、门框
for x in CX:
    for z in (FZ,-22,BZ): column(H,x,Y0,z,CH)
for a,b in ((-13,-8),(-8,-3.2),(3.2,8),(8,13)):
    H.box('wall',((a+b)/2,Y0+CH/2+.35,FZ-.02),((b-a)/2-.2,CH/2-.35,.22),uvs=4.,sub=6. if FAR else .6,skip='s'); H.box('block',((a+b)/2,Y0+.38,FZ),((b-a)/2-.25,.38,.30),uvs=3.,bev=.03,sub=.8)
    H.box('wall',((a+b)/2,Y0+CH/2,BZ),((b-a)/2,CH/2,.22),uvs=4.,sub=1.); m=(a+b)/2                                                      # 圆窗
    H.lathe('block',(m,Y0+4.1,FZ+.20),[(1.18,0),(1.18,.10),(1.02,.13),(.98,.02)],28,uvs=3.,R=np.array([[1,0,0],[0,0,-1],[0,1,0]])); H.raw('glow',np.vstack([[m,Y0+4.1,FZ+.215]]+[[m+1.0*np.cos(t),Y0+4.1+1.0*np.sin(t),FZ+.215] for t in np.linspace(0,2*np.pi,25)]),np.tile([0,0,1.],(26,1)),np.zeros((26,2)),[[0,i+1,i+2] for i in range(24)])
    for k in range(-3,4) if not FAR else (): H.box('lacq',(m+k*.27,Y0+4.1,FZ+.24),(.028,np.sqrt(max(.01,1-(k*.27)**2)),.028),col=RED2,uvs=2.); H.box('lacq',(m,Y0+4.1+k*.27,FZ+.25),(np.sqrt(max(.01,1-(k*.27)**2)),.028,.028),col=RED2,uvs=2.)
for x in (-13,13): H.box('wall',(x,Y0+CH/2,(FZ+BZ)/2),(.22,CH/2,5),uvs=4.,sub=.8)
for x in (-2.98,2.98): H.box('lacq',(x,Y0+3.15,FZ+.05),(.14,3.15,.24),col=RED2,uvs=2.,bev=.02,sub=.8)
H.box('lacq',(0,Y0+6.42,FZ+.05),(3.1,.16,.24),col=RED2,uvs=2.,bev=.02,sub=.8); H.box('block',(0,Y0+.09,FZ+.05),(3.0,.10,.26),uvs=3.,bev=.02); H.box('lacq',(0,Y0+6.75,FZ),(2.95,.24,.12),col=RED,uvs=2.,sub=.8)
for x in (-1.9,-.64,.64,1.9): H.lathe('gold',(x,Y0+6.42,FZ+.27),[(.19,0),(.19,.10),(.12,.16),(0,.17)],10,GOLDC,R=np.array([[1,0,0],[0,0,-1],[0,1,0]]))
# 额枋、平板枋、斗栱
def frieze(y,hz,hx,cz,n,nd,sc=1.):
    for z,a in ((cz+hz,0),(cz-hz,np.pi)):
        s=1 if a==0 else -1; H.quad('paint',(-hx*s,y,z+.24*s),(hx*s,y,z+.24*s),(hx*s,y+.62,z+.24*s),(-hx*s,y+.62,z+.24*s),fit=(hx*2/2.48/2,1),sub=.62); H.box('lacq',(0,y+.31,z),(hx,.31,.23),col=TEAL,uvs=2.); H.box('lacq',(0,y+.72,z),(hx+.2,.10,.33),col=BLUE,uvs=2.,sub=1.2)
        for i in range(n): x=-hx+2*hx*i/(n-1); dougong(H,(x,y+.82,z),a,sc)
    for x,a in ((hx,np.pi/2),(-hx,-np.pi/2)):
        s=1 if a>0 else -1; H.quad('paint',(x+.24*s,y,cz+hz*s),(x+.24*s,y,cz-hz*s),(x+.24*s,y+.62,cz-hz*s),(x+.24*s,y+.62,cz+hz*s),fit=(hz*2/2.48/2,1),sub=.62); H.box('lacq',(x,y+.31,cz),(.23,.31,hz),col=TEAL,uvs=2.); H.box('lacq',(x,y+.72,cz),(.33,.10,hz+.2),col=BLUE,uvs=2.,sub=1.2)
        for i in range(1,nd-1): dougong(H,(x,y+.82,cz-hz+2*hz*i/(nd-1)),a,sc)
frieze(Y0+CH-.62,5.0,13.0,-22,15,6); YE=Y0+CH+1.02
def boards(y0,y1,hx,hz):
    H.box('lacq',(0,(y0+y1)/2,-22),(hx-.02,(y1-y0)/2,hz-.02),col=(.30,.045,.035),uvs=2.,sub=1.2,skip='tb')
boards(Y0+CH+.1,YE+2.2,13.0,5.0)
E=3.4; roof(H,0,-22,[(0,(YE+3.0,3.6,11.4,YE+.05,5+E,13+E,.75,.45)),(np.pi,(YE+3.0,3.6,11.4,YE+.05,5+E,13+E,.75,.45)),(np.pi/2,(YE+3.0,11.4,3.6,YE+.05,13+E,5+E,.75,.45)),(-np.pi/2,(YE+3.0,11.4,3.6,YE+.05,13+E,5+E,.75,.45))],over=2.9)
Y2=YE+2.7; H.box('wall',(0,Y2+.45,-22),(11.3,.55,3.5),uvs=4.,sub=1.0); frieze(Y2+.75,3.5,11.2,-22,13,4,.95); YF=Y2+.75+1.70; E2=3.1
ry=YF+5.0; boards(Y2+1.4,YF+1.6,11.2,3.5)
roof(H,0,-22,[(0,(ry,.0,10.2,YF,3.5+E2,11.2+E2,.80,.45)),(np.pi,(ry,.0,10.2,YF,3.5+E2,11.2+E2,.80,.45))],over=2.7)
roof(H,0,-22,[(np.pi/2,(YF+2.35,9.6,2.6,YF,11.2+E2,3.5+E2,.80,.45)),(-np.pi/2,(YF+2.35,9.6,2.6,YF,11.2+E2,3.5+E2,.80,.45))],over=2.7)
for s in (1,-1): H.raw('wall',[(9.9*s,YF+2.2,-22+2.9),(9.9*s,YF+2.2,-22-2.9),(9.9*s,ry-.1,-22)],np.tile([s,0,0.],(3,1)),[(0,0),(1.4,0),(.7,.8)],[[0,1,2]] if s>0 else [[0,2,1]]); H.box('gold',(9.95*s,YF+3.3,-22),(.03,.36,.30),col=GOLDC)
ridge(H,(-10.4,ry+.25,-22),(10.4,ry+.25,-22),.42,.62,.12)
for s in (1,-1):
    ridge(H,(10.2*s,ry+.1,-22+.2),(10.2*s,YF+2.45,-22+3.0),.30,.36); ridge(H,(10.2*s,ry+.1,-22-.2),(10.2*s,YF+2.45,-22-3.0),.30,.36)
    x=10.55*s                                                                                                                    # 鸱吻
    for i,(dx,dy,r) in enumerate(((0,0,.42),(.02,.45,.40),(-.08,.90,.34),(-.30,1.25,.26),(-.62,1.42,.18),(-.86,1.32,.10))): H.box('tile',(x+dx*s,ry+.45+dy,-22),(r,r*.72,r*.55),uvs=2.,bev=.06)
    for z in (1,-1):
        a=slope(YE+3.0,3.6,11.4,YE+.05,5+E,13+E,.75,.45); P=a(np.ones(9),np.linspace(0,1,9))*V(s,1,z)+V(0,.12,-22)
        for i in range(8): H.beam('tile',P[i],P[i+1],.26,.30,uvs=2.)
        for i in range(5): H.box('tile',P[8]-(P[8]-P[7])*(.05+.42*i)+V(0,.28,0),(.09,.18,.09),uvs=2.,bev=.03)
        b=slope(YF+2.35,9.6,2.6,YF,11.2+E2,3.5+E2,.80,.45); P=b(np.ones(9),np.linspace(0,1,9)); P=np.stack([P[:,2]*s,P[:,1]+.12,P[:,0]*z-22],1)
        for i in range(8): H.beam('tile',P[i],P[i+1],.26,.30,uvs=2.)
        for i in range(5): H.box('tile',P[8]-(P[8]-P[7])*(.05+.42*i)+V(0,.28,0),(.09,.18,.09),uvs=2.,bev=.03)
# 匾
H.box('lacq',(0,YE+.62,-13.62),(1.75,.66,.07),R=np.array([[1,0,0],[0,.968,.25],[0,-.25,.968]]),col=(.03,.05,.09),uvs=2.,bev=.02); R=np.array([[1,0,0],[0,.968,.25],[0,-.25,.968]])
for c,h in (((0,.70,.05),(1.92,.10,.10)),((0,-.70,.05),(1.92,.10,.10)),((1.84,0,.05),(.10,.78,.10)),((-1.84,0,.05),(.10,.78,.10))): H.box('gold',V(0,YE+.62,-13.62)+R@V(*c),h,R,GOLDC,bev=.03)
# 室内：门洞两侧和地
H.box('dark',(0,Y0+4,-26.6),(12.7,4,.05),skip='s') if 0 else None
# 院墙
def yard_wall(a,b,h=4.3):
    a=V(*a);b=V(*b); d=nz(b-a); L=np.linalg.norm(b-a); n=np.cross(d,[0,1,0]); m=(a+b)/2; R=np.stack([d,[0,1,0],n],1); W.box('block',m+V(0,.40,0),(L/2,.42,.42),R,uvs=3.,bev=.03,sub=.8); W.box('wall',m+V(0,h/2+.4,0),(L/2,h/2-.4,.32),R,uvs=4.,sub=.6); W.box('lacq',m+V(0,h+.05,0),(L/2,.09,.40),R,col=TEAL,uvs=2.,sub=1.2)
    for s in (1,-1):
        f=lambda u,v,s=s: a+np.outer(u*L,d)+np.outer(v*.92*s,n)+np.stack([u*0,h+.72-.60*(1-(1-v)**1.25),u*0],1); W.surf('tile',f,max(4,int(L/1.0)),3,uvf=lambda u,v,p: np.stack([u*L/1.28,-v*1.1/1.28],1),up=1)
        k=int(L/.32); us=(np.arange(k)+.5)/k; e=f(us,np.ones(k)); e0=f(us,np.full(k,.8))
        for i in range(k):
            q=nz(e[i]-e0[i]); up=nz(np.cross(np.cross(q,[0,1,0]),q)); x=np.cross(up,q); t=np.linspace(0,np.pi,5); A=np.array([x*np.cos(o)*.08+up*np.sin(o)*.085 for o in t]); W.raw('tile',np.vstack([e0[i]+A,e[i]+q*.05+A,[e[i]+q*.05-up*.07]]),np.vstack([A,A,[q]])/.08,np.tile([[.125,.5]],(11,1)),[[j,j+5,j+6] for j in range(4)]+[[j,j+6,j+1] for j in range(4)]+[[10,j+6,j+5] for j in range(4)])
        W.surf('lacq',lambda u,v,f=f: f(u,.35+.65*v)-V(0,.10,0),max(4,int(L/1.0)),1,col=RED2,uvf=lambda u,v,p: np.stack([u*L/2,v],1),up=-1)
    ridge(W,a+V(0,h+.80,0),b+V(0,h+.80,0),.26,.24)
yard_wall((-24,0,-19),(-14.2,0,-19)); yard_wall((14.2,0,-19),(24,0,-19)); yard_wall((-24,0,23),(-24,0,-19)); yard_wall((24,0,-19),(24,0,23))
for x in (-24,24): W.box('block',(x,2.4,23.2),(.75,2.4,.75),uvs=3.,bev=.05,sub=.8); W.box('tile',(x,4.95,23.2),(.95,.14,.95),uvs=2.,bev=.05); W.box('tile',(x,5.2,23.2),(.55,.16,.55),uvs=2.,bev=.08)
# 南面石栏杆，中间留台阶口
def rail(a,b):
    a=V(*a);b=V(*b); L=np.linalg.norm(b-a); d=(b-a)/L; n=int(round(L/2.1)); R=np.stack([d,[0,1,0],np.cross(d,[0,1,0])],1)
    for i in range(n+1): p=a+d*L*i/n; W.box('block',p+V(0,.62,0),(.14,.62,.14),R,uvs=3.,bev=.02); W.lathe('block',p+V(0,1.24,0),[(.10,0),(.15,.05),(.10,.10),(.16,.20),(.15,.32),(.05,.42),(0,.44)],10,uvs=3.)
    for i in range(n): p=a+d*L*(i+.5)/n; h=L/n/2-.13; W.box('block',p+V(0,.95,0),(h,.075,.09),R,uvs=3.,bev=.02); W.box('block',p+V(0,.42,0),(h,.30,.055),R,uvs=3.,bev=.02); W.box('block',p+V(0,.42,0),(h*.78,.19,.075),R,uvs=3.,bev=.02); W.box('block',p+V(0,.80,0),(.10,.08,.07),R,uvs=3.,bev=.02)
    W.box('block',(a+b)/2+V(0,.06,0),(L/2+.2,.08,.26),R,uvs=3.,bev=.02,sub=.9)
rail((-23.2,0,23.2),(-4.6,0,23.2)); rail((4.6,0,23.2),(23.2,0,23.2))
for i in range(26): W.box('block',(0,-.08-.17*i,23.7+.38*i),(4.4,.09,.22),uvs=3.,bev=.015,sub=1.1)
for x in (-4.85,4.85): W.beam('block',(x,.10,23.3),(x,-4.3,33.3),.5,.5,uvs=3.,bev=.03,sub=.9)
W.box('block',(-14.5,-3.0,24.0),(9.7,3.05,.5),uvs=3.,sub=1.2); W.box('block',(14.5,-3.0,24.0),(9.7,3.05,.5),uvs=3.,sub=1.2)
r_=np.random.default_rng(7)
for sx in (-1,1):                                                       # 两扇门：每扇四块板，每块断成三截，带门钉和铺首
    for i in range(4):
        x0=sx*(.02+.708*i); cx=x0+sx*.354; ys=[0,1.95+r_.uniform(-.25,.25),4.1+r_.uniform(-.25,.25),6.22]
        for j in range(3):
            K=Kit(); a,b=ys[j],ys[j+1]; c=V(cx,Y0+.19+(a+b)/2,FZ+.12); h=(b-a)/2; K.box('lacq',(0,0,0),(.350,h-.004,.085),col=(.50,.05,.035),uvs=2.,bev=.012)
            for q in np.arange(.42,6.1,.60):
                if a<q-.05 and q+.05<b:
                    for dx in (-.17,.17):
                        for s in (1,-1): K.lathe('gold',(dx,q-(a+b)/2,.083*s),[(.074,0),(.074,.02),(.060,.045),(.030,.066),(.004,.072)],8,GOLDC,R=np.array([[1,0,0],[0,0,-s],[0,s,0]],float))
            if j==1 and i==0:
                q=2.72-(a+b)/2; K.lathe('gold',(sx*.02,q,.085),[(.21,0),(.21,.03),(.15,.07),(.08,.12),(0,.13)],14,GOLDC,R=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)); t=np.linspace(0,6.283,15); P=[V(sx*.02+.15*np.sin(u),q-.17+.17*np.cos(u),.15) for u in t]
                for k in range(14): K.beam('gold',P[k],P[k+1],.036,.036,GOLDC)
            DOOR.append(dict(c=[float(v) for v in c],h=[.35,float(h),.085],m=K.get()))
if not FAR: pickle.dump(DOOR,open('build/door.pkl','wb'))
pickle.dump(dict(hall=H.get()) if FAR else dict(hall=H.get(),yard=W.get()),open('build/hall_far.pkl' if FAR else 'build/hall.pkl','wb'))
for n,k in (('hall',H),('yard',W)): print(n,{m:(len(q[0]),len(q[3])) for m,q in k.get().items()})
print(round(time.time()-t0,1),'s')
