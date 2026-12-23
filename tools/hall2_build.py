"""第二章 铜人堂：柱梁椽、千佛墙、花窗、佛坛、月洞、门扇、后山的塔。python tools/hall2_build.py → build/hall2.pkl"""
import sys,time,pickle; sys.path.insert(0,'tools')
from kit import *
t0=time.time(); H=Kit(); S=Kit(); X=10.2; ZF=15.; ZB=-22.4; CZ=[12.5,7.5,2.5,-2.5,-7.5,-12.5,-17.5]; CX=6.4; CH=7.3; BAY=[ZF]+CZ+[ZB]
DR=(.30,.045,.035); DK=(.085,.055,.040); OCH=(.42,.27,.10); I=np.eye(3)
Rx=lambda a: np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); Ry=lambda a: np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
# 地
H.quad('brick',(-X,0,ZF+.3),(X,0,ZF+.3),(X,0,ZB),(-X,0,ZB),uvs=4.8,sub=.38)
# 柱：红漆，柱头一段彩画，两道金箍
for sx in (-1,1):
    for z in CZ:
        x=sx*CX; column(H,x,0,z,CH,.35,'lacq',(.50,.055,.038)); H.lathe('paint',(x,5.35,z),[(.349,0),(.345,1.05)],20,uvs=1.,sub=.6)
        for y,r in ((1.02,.372),(5.30,.366),(6.42,.360)): H.lathe('gold',(x,y,z),[(r-.02,-.045),(r,-.03),(r+.008,0),(r,.03),(r-.02,.045)],20,GOLDC)
        dougong(H,(x,CH-.12,z),-sx*np.pi/2,.80)
    for z in CZ+[ZF-.05,ZB+.1]: H.lathe('lacq',(sx*(X-.02),0,z),[(.30,0),(.29,3.4),(.27,6.9)],14,(.42,.05,.035),uvs=2.,sub=.8); H.lathe('block',(sx*(X-.02),0,z),[(.46,0),(.46,.10),(.34,.24),(.31,.30)],14,uvs=3.)
# 梁：柱间额枋，过堂大梁，上面再叠一道
def painted(a,b,w,h,n=1):
    """四面盒梁，两侧贴彩画"""
    a=V(*a);b=V(*b); d=nz(b-a); s=nz(np.cross([0,1,0],d)); L=np.linalg.norm(b-a); H.beam('lacq',a,b,w,h,TEAL,uvs=2.,sub=1.1)
    for k in (1,-1): p=s*(w/2+.006)*k; y=V(0,h/2-.02,0); q=[a+p-y,b+p-y,b+p+y,a+p+y]; q=q if k<0 else [q[1],q[0],q[3],q[2]]; H.quad('paint',*q,fit=(L/h/2.0,1),sub=.9)
for sx in (-1,1):
    zz=[ZF]+CZ+[ZB]
    for a,b in zip(zz[:-1],zz[1:]): painted((sx*CX,CH-.32,a),(sx*CX,CH-.32,b),.26,.52); H.beam('lacq',(sx*CX,CH-.02,a),(sx*CX,CH-.02,b),.46,.10,BLUE,uvs=2.,sub=1.2)
    for z in CZ: painted((sx*CX,5.95,z),(sx*X,5.95,z),.22,.40)
for z in CZ:
    painted((-CX,8.02,z),(CX,8.02,z),.40,.66)
    for sx in (-1,1): H.box('lacq',(sx*3.2,8.82,z),(.17,.48,.17),col=DR,uvs=2.); H.box('lacq',(sx*3.2,8.46,z),(.34,.10,.24),col=BLUE,uvs=2.); H.box('lacq',(sx*3.2,9.22,z),(.34,.08,.22),col=TEAL,uvs=2.)
    painted((-3.7,9.50,z),(3.7,9.50,z),.32,.48); H.box('lacq',(0,10.25,z),(.15,.55,.15),col=DR,uvs=2.); H.beam('lacq',(-.9,9.75,z),(0,10.7,z),.12,.16,DR,uvs=2.); H.beam('lacq',(.9,9.75,z),(0,10.7,z),.12,.16,DR,uvs=2.)
PUR=[(0,11.0),(3.2,9.95),(CX,8.55),(X+.25,6.95)]
for x,y in PUR:
    for sx in ((-1,1) if x else (1,)):
        for a,b in zip(BAY[:-1],BAY[1:]): H.beam('lacq',(sx*x,y,a),(sx*x,y,b),.24,.26,DR,uvs=2.,sub=1.6)
for (xa,ya),(xb,yb) in zip(PUR[:-1],PUR[1:]):
    for sx in (-1,1):
        n=int((ZF-ZB)/.46)
        for i in range(n): z=ZB+(i+.5)*(ZF-ZB)/n; H.beam('lacq',(sx*xa,ya+.20,z),(sx*xb,yb+.20,z),.09,.10,(.26,.06,.045),uvs=2.,skip='tns')
        for za,zb in zip(BAY[:-1],BAY[1:]):                                   # 望板一间一块：塌的时候一块块掉
            for zu,zv in ((za,(za+zb)/2),((za+zb)/2,zb)): q=[(sx*xa,ya+.27,zu),(sx*xb,yb+.27,zu),(sx*xb,yb+.27,zv),(sx*xa,ya+.27,zv)]; q=q if sx<0 else [q[1],q[0],q[3],q[2]]; H.quad('lacq',*q,col=DK,uvs=2.,sub=1.6)
# 两侧墙：石脚、千佛、楣板、花窗。左边的窗透月光
WIN=[]; WY0,WY1,WH=4.72,6.62,1.36
for sx in (-1,1):
    fc=lambda a,b,y0,y1,x: [(x,y0,a),(x,y0,b),(x,y1,b),(x,y1,a)] if sx>0 else [(x,y0,b),(x,y0,a),(x,y1,a),(x,y1,b)]
    for a,b in zip(BAY[:-1],BAY[1:]):
        x=sx*X; m=(a+b)/2; L=(a-b)/2; H.box('block',(sx*(X+.05),.40,m),(.25,.40,L),uvs=3.,bev=.02,sub=.7); H.box('block',(sx*(X+.02),.86,m),(.30,.06,L),uvs=3.,bev=.02,sub=.9)
        H.quad('qian',*fc(b,a,.92,4.32,x),uvs=1.7,sub=.62,uv0=(.37*(a>0),0)); H.box('lacq',(sx*(X+.0),4.40,m),(.12,.08,L),col=(.45,.05,.035),uvs=2.,sub=1.2); H.box('gold',(sx*(X-.02),4.315,m),(.12,.022,L),col=GOLDC,uvs=2.); H.box('gold',(sx*(X-.02),4.49,m),(.12,.018,L),col=GOLDC,uvs=2.)
        if L>1.8:
            for p,q in ((a,m+WH),(m-WH,b)): H.quad('wall',*fc(q,p,4.5,7.0,x),uvs=4.,sub=.6)
            H.quad('wall',*fc(m-WH,m+WH,4.5,WY0,x),uvs=4.,sub=.6); H.quad('wall',*fc(m-WH,m+WH,WY1,7.0,x),uvs=4.,sub=.6)
            cy=(WY0+WY1)/2; hh=(WY1-WY0)/2; cx=sx*(X+.06)
            for s in (1,-1): H.box('lacq',(cx,cy,m+s*WH),(.14,hh+.08,.07),col=(.40,.05,.035),uvs=2.); H.box('lacq',(cx,cy+s*hh,m),(.14,.07,WH),col=(.40,.05,.035),uvs=2.)
            for i in range(1,8): H.box('lacq',(cx,cy,m-WH+i*WH/4),(.022,hh,.020),col=DR,uvs=2.,skip='tb')
            for i in range(1,6): H.box('lacq',(cx,cy-hh+i*hh/3,m),(.026,.020,WH),col=DR,uvs=2.,skip='ns')
            H.quad('pane' if sx<0 else 'pane2',*fc(m-WH,m+WH,WY0,WY1,sx*(X+.10)),fit=(1,1)); 
            if sx<0: WIN.append((m,WH,WY0,WY1))
        else: H.quad('wall',*fc(b,a,4.5,7.0,x),uvs=4.,sub=.8)
# 前脸：两扇门、四樘格扇
def lattice(x0,x1,z,s):
    m=(x0+x1)/2; w=(x1-x0)/2; n=max(1,int(round(w*2/1.05)))
    for i in range(n):
        a=x0+(x1-x0)*i/n; b=x0+(x1-x0)*(i+1)/n; c=(a+b)/2; h=(b-a)/2
        for q in (a+.05,b-.05): H.box('lacq',(q,2.5,z),(.055,2.5,.06),col=(.44,.05,.035),uvs=2.,sub=1.2)
        for y in (.06,1.42,1.60,4.94): H.box('lacq',(c,y,z),(h,.06,.06),col=(.44,.05,.035),uvs=2.)
        H.box('lacq',(c,.74,z),(h,.66,.035),col=(.36,.045,.03),uvs=2.); H.box('gold',(c,.74,z+.036*s),(h*.62,.40,.010),col=(.50,.33,.12),uvs=2.); H.box('lacq',(c,.74,z+.040*s),(h*.55,.34,.012),col=(.34,.04,.03),uvs=2.)
        for k in range(1,6): H.box('lacq',(a+(b-a)*k/6,3.27,z),(.016,1.62,.02),col=DR,uvs=2.,skip='tb')
        for k in range(1,12): H.box('lacq',(c,1.66+3.24*k/12,z),(h-.06,.016,.022),col=DR,uvs=2.,skip='ew')
        q=[(a,1.6,z-.03*s),(b,1.6,z-.03*s),(b,4.9,z-.03*s),(a,4.9,z-.03*s)]; H.quad('pane2',*(q if s>0 else [q[1],q[0],q[3],q[2]]),fit=(1,1.6))
for a,b in ((-X+.25,-CX-.1),(-CX+.1,-2.42),(2.42,CX-.1),(CX+.1,X-.25)): lattice(a,b,ZF,-1)
for x in (-2.32,2.32): H.box('lacq',(x,2.55,ZF),(.10,2.55,.16),col=(.40,.05,.035),uvs=2.,sub=1.)
H.box('lacq',(0,5.10,ZF),(X,.12,.16),col=(.40,.05,.035),uvs=2.,sub=1.2); H.quad('wall',(X,5.2,ZF),(-X,5.2,ZF),(-X,7.2,ZF),(X,7.2,ZF),uvs=4.,sub=.9); H.raw('wall',[(-X,7.2,ZF),(X,7.2,ZF),(0,11.2,ZF)],np.tile([0,0,-1.],(3,1)),[(0,0),(5,0),(2.5,1)],[[0,2,1]]); H.box('block',(0,.05,ZF),(2.4,.07,.28),uvs=3.,bev=.02)
DOOR={}
for i,sx in enumerate((-1,1)):                                         # 门扇：铰链在原点，朝里开
    K=Kit(); w=1.10; K.box('lacq',(-sx*w,2.50,0),(w-.01,2.44,.055),col=(.48,.05,.035),uvs=2.,bev=.012,sub=.9)
    for y in np.arange(.5,4.9,.62):
        for x in (.36,.86,1.36,1.86):
            for s in (1,-1): K.lathe('gold',(-sx*x,y,.054*s),[(.062,0),(.062,.016),(.050,.036),(.024,.052),(.004,.056)],8,GOLDC,R=np.array([[1,0,0],[0,0,-s],[0,s,0]],float))
    DOOR[i]=dict(p=[sx*2.22,.06,ZF],m=K.get())
# 后墙：中间开一个圆洞，镜子挂在洞口上
HC=V(0,3.55,0); HR=1.50; t=np.linspace(0,2*np.pi,49)
def ring_wall(mat,x0,x1,y0,y1,z,uvs,sub):
    """中间带圆洞的方墙，朝 +z"""
    def edge(a):
        c,s=np.cos(a),np.sin(a); k=[]
        if c>1e-6: k.append((x1-HC[0])/c)
        if c<-1e-6: k.append((x0-HC[0])/c)
        if s>1e-6: k.append((y1-HC[1])/s)
        if s<-1e-6: k.append((y0-HC[1])/s)
        return min(k)
    cs=[np.arctan2(y-HC[1],x-HC[0])%(2*np.pi) for x in (x0,x1) for y in (y0,y1)]; T=np.unique(np.round(np.concatenate([t,cs]),5)); r=max(3,int(3/sub)); v=[]
    for a in T:
        e=edge(a)
        for j in range(r+1): q=HR+(e-HR)*j/r; v.append((HC[0]+q*np.cos(a),HC[1]+q*np.sin(a),z))
    v=np.array(v); f=[]
    for i in range(len(T)-1):
        for j in range(r): p=i*(r+1)+j; f+=[[p,p+1,p+r+2],[p,p+r+2,p+r+1]]
    H.raw(mat,v,np.tile([0,0,1.],(len(v),1)),np.stack([v[:,0],v[:,1]],1)/uvs,f)
ring_wall('qian',-5.1,5.1,.92,6.02,ZB,1.7,.6); H.quad('wall',(-X,.8,ZB),(-5.1,.8,ZB),(-5.1,7.2,ZB),(-X,7.2,ZB),uvs=4.,sub=.6); H.quad('wall',(5.1,.8,ZB),(X,.8,ZB),(X,7.2,ZB),(5.1,7.2,ZB),uvs=4.,sub=.6); H.quad('wall',(-5.1,6.02,ZB),(5.1,6.02,ZB),(5.1,7.2,ZB),(-5.1,7.2,ZB),uvs=4.,sub=.8); H.raw('wall',[(-X,7.2,ZB),(X,7.2,ZB),(0,11.2,ZB)],np.tile([0,0,1.],(3,1)),[(0,0),(5,0),(2.5,1)],[[0,1,2]]); H.box('block',(0,.45,ZB-.02),(X,.47,.14),uvs=3.,sub=.8)
for x0,x1,y0,y1 in ((-5.25,-5.05,.92,6.1),(5.05,5.25,.92,6.1),(-5.25,5.25,6.0,6.2)): H.box('gold',((x0+x1)/2,(y0+y1)/2,ZB+.05),((x1-x0)/2,(y1-y0)/2,.09),col=GOLDC,uvs=2.,sub=1.,bev=.03)
R_=np.array([[1,0,0],[0,0,-1],[0,1,0]],float); H.lathe('block',(0,HC[1],ZB+.02),[(HR-.02,-.55),(HR-.02,.05),(HR+.16,.10),(HR+.20,.03),(HR+.20,-.02)],48,uvs=3.,R=R_,sub=.3)
# 佛坛：须弥座
def altar(x,z0,z1,h):
    m=(z0+z1)/2; d=(z0-z1)/2
    for y,hy,o,mt,c in ((.07,.07,.16,'block',(1,1,1)),(.19,.05,.08,'block',(1,1,1)),(.42,.18,-.04,'lacq',(.20,.035,.03)),(.65,.05,.08,'block',(1,1,1)),(.77,.07,.18,'block',(1,1,1)),(h-.02,.05,.22,'block',(1,1,1))): H.box(mt,(0,y,m),(x+o,hy,d+o),col=c,uvs=3.,bev=.02,sub=.6,skip='b')
    n=int(x*2/.62)
    for i in range(n): cx=-x+(i+.5)*2*x/n; H.box('gold',(cx,.42,z0+.0),(.23,.12,.02),col=(.55,.36,.13),uvs=2.,bev=.01); H.lathe('gold',(cx,.42,z0+.02),[(.10,0),(.10,.02),(.05,.045),(0,.05)],10,GOLDC,R=R_)
    for i in range(n*2): cx=-x+(i+.5)*x/n; H.surf('gold',lambda u,v,cx=cx: np.stack([cx+(u-.5)*.30*np.sin(np.pi*np.clip(v*.86+.10,0,1))**.7,.60+.13*v,z0+.09+.10*np.sin(v*1.9)-.12*(u-.5)**2],1),4,3,col=(.62,.42,.15),flip=False)
ALT=(5.4,-18.7,ZB,.92); altar(*ALT)
for i in range(5): H.box('block',(0,.09+.18*i,ALT[1]+.34*(4.6-i)),(1.5,.09,.36),uvs=3.,bev=.02,sub=.7)
for sx in (-1,1): H.beam('block',(sx*1.68,.12,ALT[1]+1.75),(sx*1.68,.98,ALT[1]-.1),.30,.30,uvs=3.,bev=.03,sub=.8)
H.box('lacq',(0,1.32,-21.2),(1.55,.05,.34),col=(.30,.04,.03),uvs=2.,bev=.02); [H.box('lacq',(sx*1.35,1.10,-21.2+k*.24),(.05,.20,.05),col=(.24,.035,.03),uvs=2.) for sx in (-1,1) for k in (-1,1)]
# 只挡月光的粗壳：左墙留出窗洞和窗棂，屋面、前后墙
def sb(c,h): S.box('sh',c,h)
xw=-(X+.16)
sb((xw,2.36,(ZF+ZB)/2),(.10,2.36,(ZF-ZB)/2)); sb((xw,7.05,(ZF+ZB)/2),(.10,.43,(ZF-ZB)/2+.4)); e=ZF+.2
for m,w,y0,y1 in WIN:
    sb((xw,(y0+y1)/2,(e+m+w)/2),(.10,(y1-y0)/2,(e-m-w)/2)); e=m-w
    for i in range(1,4): sb((xw,(y0+y1)/2,m-w+i*w/2),(.03,(y1-y0)/2,.035))
    for i in range(1,3): sb((xw,y0+i*(y1-y0)/3,m),(.03,.035,w))
sb((xw,(WY0+WY1)/2,(e+ZB)/2),(.10,(WY1-WY0)/2,(e-ZB)/2)); S.quad('sh',(-X-.6,7.45,ZF+.5),(-X-.6,7.45,ZB-.5),(0,11.9,ZB-.5),(0,11.9,ZF+.5)); S.quad('sh',(0,11.9,ZF+.5),(0,11.9,ZB-.5),(X+.6,7.45,ZB-.5),(X+.6,7.45,ZF+.5))
for z in (ZF+.15,): sb((0,5.9,z),(X+.5,6.0,.08))
for sx in (-1,1): sb((sx*6.1,5.9,ZB-.12),(4.5,6.0,.08))
sb((0,.95,ZB-.12),(1.7,1.0,.08)); sb((0,8.5,ZB-.12),(1.7,3.4,.08))
for sx in (-1,1):
    for z in CZ: S.lathe('sh',(sx*CX,0,z),[(.33,0),(.33,CH)],8)
# 后山的塔：八角九层，越上越小
P=Kit(); y=0
for k in range(9):
    r=3.3*(1-.075*k); h=2.35*(1-.05*k); a=np.pi/8
    P.lathe('wall',(0,y,0),[(r,0),(r*.985,h)],8,uvs=4.,R=Ry(a)); P.lathe('tile',(0,y+h-.12,0),[(r*1.52,.0),(r*1.40,.16),(r*1.12,.50),(r*.90,.72)],8,uvs=1.28,R=Ry(a)); P.lathe('lacq',(0,y+h-.36,0),[(r*.98,0),(r*1.46,.22)],8,TEAL,uvs=2.,R=Ry(a))
    for i in range(8):
        q=Ry(i*np.pi/4)
        if i%2==0 or k==8: P.raw('glow',(q@np.array([[-.34*(1-.06*k),h*.28,r*.935],[.34*(1-.06*k),h*.28,r*.935],[.34*(1-.06*k),h*.72,r*.935],[-.34*(1-.06*k),h*.72,r*.935]]).T).T+V(0,y,0),np.tile(q@V(0,0,1),(4,1)),[(0,0),(1,0),(1,1),(0,1)],[[0,1,2],[0,2,3]],col=(1,1,1) if k==8 else (.16,.16,.16))
    y+=h+.42
P.lathe('gold',(0,y-.1,0),[(.55,0),(.62,.22),(.30,.42),(.42,.62),(.26,.85),(.34,1.05),(.18,1.35),(.22,1.55),(.05,2.6)],10,GOLDC)
o=dict(hall=H.get(),shell=S.get(),tower=P.get(),door=DOOR,win=WIN,const=dict(X=X,ZF=ZF,ZB=ZB,CZ=CZ,CX=CX,HC=[float(v) for v in HC],HR=HR,ALT=list(ALT))); pickle.dump(o,open('build/hall2.pkl','wb'))
for g in ('hall','shell','tower'): print(g,{m:(len(q[0]),len(q[3])) for m,q in o[g].items()},'面',sum(len(q[3]) for q in o[g].values()))
print(round(time.time()-t0,1),'s')
