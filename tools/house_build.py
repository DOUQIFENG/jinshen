"""城镇、农村、庙、妖寨里的一切建筑和摆设 → web/assets/w/house.bin。python tools/house_build.py [名字,名字…]（只看几样时写到 build/house.bin 不覆盖）
每样三级精细度，顶点里带好遮挡；头里另写挡人的盒子、能踩的屋顶、灯、人站的地方"""
import sys,json,zlib,struct,os; sys.path.insert(0,'tools')
from house_kit import *
MD={}
def model(nm,**o): 
    def d(f): MD[nm]=(f,o); return f
    return d
eave=lambda T,yr,a,hz,pw: yr-(yr-T)/(1-(1-a/hz)**pw)                       # 檐口该多低，屋面到墙边才正好是 T
DK=(.62,.56,.50); RD=(1.1,1.05,1.0); GY=(.80,.81,.82)
# ———— 小东西 ————
def jar(s,x,z,r=.32,h=.62,col=(.55,.42,.30),y=0.,lid=True):
    if s.l==2: return
    s.lathe((x,y,z),[(r*.55,0),(r*.92,h*.35),(r,h*.62),(r*.70,h*.92),(r*.76,h)]+([(r*.74,h*1.02),(.0,h*1.10)] if lid else [(r*.62,h),(r*.55,h*.8),(0,h*.78)]),LIME if col[0]>.7 else STONE,col,n=(12,7)[s.l]); s.pole(x,z,r,y,y+h)
def basket(s,x,z,r=.3,h=.35,y=0.,fill=(.8,.55,.2)):
    if s.l>0: return
    s.lathe((x,y,z),[(r*.75,0),(r,h),(r*1.04,h+.02),(r*.92,h*.98)],STRAW,(.72,.62,.48),n=10); s.lathe((x,y,z),[(r*.93,h*.86),(r*.5,h*1.08),(0,h*1.18)],MUD,fill,n=10)
def lantern(s,x,y,z,r=.24,h=.44,col=(1.5,.16,.09),lit=1):
    if s.l<2: s.lathe((x,y-h,z),[(r*.45,0),(r*.92,h*.22),(r,h*.5),(r*.92,h*.78),(r*.45,h)],FELT,col,n=(10,6)[s.l],fl=3); s.lathe((x,y-h-.05,z),[(r*.40,0),(r*.48,.05),(r*.48,.06)],WOOD,(.5,.35,.2),n=6); s.lathe((x,y-.02,z),[(r*.48,0),(r*.40,.07)],WOOD,(.5,.35,.2),n=6)
    if s.l==0: s.beam((x,y+.03,z),(x,y+.22,z),.015,.015,WOOD,(.3,.25,.2)); s.beam((x,y-h-.05,z),(x,y-h-.32,z),.05,.05,FELT,(1.3,.12,.08),fl=1)
    s.lamp(x,y-h*.5,z,r,1)
def pile(s,x,z,L=2.,H=1.,yaw=0.,d=.42,sd=0):                                 # 劈柴垛，靠墙
    with s.at(x,0,z,yaw):
        if s.l>0: s.bx(-L/2,L/2,0,H*.9,-d/2,d/2,WOOD,(.85,.80,.72),skip='Y')
        else:
            r=np.random.default_rng(sd); w=.15; s.bx(-L/2+.1,L/2-.1,0,H*.9,-d/2+.07,d/2-.07,WOOD,(.22,.19,.16),skip='Y')
            for j in range(int(H/w)):
                n=int((L-abs(j-.5)*.05)/w)
                for i in range(n): q=r.uniform(.060,.078); X=-L/2+(i+.5+.5*(j%2))*w; Y=q+j*w*.92; p=[(X+q*np.cos(a),Y+q*np.sin(a)) for a in r.uniform(0,1)+np.arange(5)*TAU/5]; c=r.uniform(.85,1.35); e=d/2+r.uniform(-.03,.05); s.poly([(u,v,e) for u,v in p],(0,0,1),WOOD,(1.5*c,1.32*c,1.05*c)); 
        s.solid(-L/2,L/2,-d/2,d/2,0,H)
def strings(s,x,y,z,n,col,l=.75,sp=.17):                                    # 屋檐下一串串的玉米、辣椒
    if s.l>0: return
    for i in range(n):
        for j in range(5): s.lathe((x+i*sp,y-l*(j+1)/5,z+.02*(j%2)),[(.0,0),(.052,.05),(.045,.11),(0,.16)],MUD,np.array(col)*(.85+.3*((i*3+j)%4)/3),n=5)
def bench(s,x,z,yaw=0.,L=1.1):
    if s.l>0: return
    with s.at(x,0,z,yaw):
        s.box((0,.42,0),(L/2,.03,.13),WOOD)
        for a in (-1,1):
            for b in (-1,1): s.beam((a*L*.38,.40,b*.08),(a*L*.43,0,b*.13),.05,.05)
def couplet(s,x,y,z,h=1.5,w=.17):                                            # 门边的红对子
    if s.l<2: s.quad((x-w/2,y,z),(x+w/2,y,z),(x+w/2,y+h,z),(x-w/2,y+h,z),FELT,(1.35,.17,.10))
    if s.l==0:
        for i in range(5): Y=y+h*(i+.5)/5; s.quad((x-w*.27,Y-h*.06,z+.004),(x+w*.27,Y-h*.06,z+.004),(x+w*.22,Y+h*.06,z+.004),(x-w*.25,Y+h*.06,z+.004),FELT,(.07,.05,.05))
def sign(s,x,y,z,w,h,col=(.35,.22,.14),yaw=0.,gold=True):                     # 匾
    with s.at(x,y,z,yaw):
        s.box((0,0,0),(w/2,h/2,.05),WOOD,col,R=np.eye(3)); 
        if s.l==0:
            for q in ((-w/2,w/2,h/2-.03,h/2+.04),(-w/2,w/2,-h/2-.04,-h/2+.03),(-w/2-.04,-w/2+.03,-h/2-.04,h/2+.04),(w/2-.03,w/2+.04,-h/2-.04,h/2+.04)): s.bx(q[0],q[1],q[2],q[3],-.05,.085,GOLD if gold else WOOD,(.8,.75,.7) if gold else DK)
            n=max(2,int(w/h)); 
            for i in range(n):
                X=(i-(n-1)/2)*w/n*.86; k=h*.24
                for (a,b,c,d) in ((-k,k,.35*k,.62*k),(-.12*k,.14*k,-k,k),(-.9*k,.9*k,-.62*k,-.40*k),(-.95*k,-.66*k,-.9*k,.1*k),(.62*k,.90*k,-.7*k,.3*k))[:3+(i*2)%3]: s.quad((X+a,c,.053),(X+b,c,.053),(X+b,d,.053),(X+a,d,.053),GOLD if gold else FELT,(1,1,1) if gold else (.08,.06,.05))
def flagpole(s,x,z,h=6.,w=.7,l=2.6,col=(1.2,.20,.12),yaw=0.,y=0.):             # 挑出来的幌子
    with s.at(x,y,z,yaw):
        if s.l<2: s.tube([(0,0,0),(0,h,0)],[.07,.045],WOOD,DK,n=(6,4)[s.l]); s.beam((-.06,h-.25,0),(w+.25,h-.25,0),.045,.045,WOOD,DK)
        n=(5,2,1)[s.l]; s.quad((.1,h-.3-l,0),(.1+w,h-.3-l,0),(.1+w,h-.3,0),(.1,h-.3,0),FELT,col,cv=np.linspace(0,1,n+1),fl=1); s.quad((.1+w,h-.3-l,-.01),(.1,h-.3-l,-.01),(.1,h-.3,-.01),(.1+w,h-.3,-.01),FELT,np.array(col)*.9,cv=np.linspace(0,1,n+1),fl=1)
        if s.l==0:
            for i in range(2): Y=h-.3-l*(.30+.40*i); k=w*.26; X=.1+w/2; [s.quad((X+a,Y+c,.012),(X+b,Y+c,.012),(X+b,Y+d,.012),(X+a,Y+d,.012),FELT,(.10,.07,.05),fl=1) for a,b,c,d in ((-k,k,.3*k,.6*k),(-.13*k,.15*k,-k,k),(-.9*k,.9*k,-.7*k,-.42*k))]
        s.pole(0,0,.09,0,h)
def rail(s,a,b,y,h=.95,ly=WOOD,col=W1,n=None):                               # 栏杆
    a=V(a[0],y,a[1]); b=V(b[0],y,b[1]); L=np.linalg.norm(b-a); 
    s.beam(a+V(0,h,0),b+V(0,h,0),.09,.08,ly,col); 
    if s.l<2: s.beam(a+V(0,.12,0),b+V(0,.12,0),.07,.07,ly,col)
    if s.l==0:
        s.beam(a+V(0,h*.62,0),b+V(0,h*.62,0),.05,.05,ly,col); n=n or max(2,int(L/.24))
        for i in range(n+1): p=a+(b-a)*i/n; s.beam(p+V(0,.12,0),p+V(0,h*(.62 if i%4 else 1.08),0),.045 if i%4 else .10,.045 if i%4 else .10,ly,col,skip='zZ')
    elif s.l==1: q=(a+b)/2; s.quad(a+V(0,.12,0),b+V(0,.12,0),b+V(0,h*.62,0),a+V(0,h*.62,0),PLANK,np.array(col)*.6); s.quad(b+V(0,.12,0),a+V(0,.12,0),a+V(0,h*.62,0),b+V(0,h*.62,0),PLANK,np.array(col)*.6)
def steps(s,x,z,w,h,n=None,d=.32,ly=STONE,col=W1,side=True):                    # 台阶：顶在 z，往 +z 下
    n=n or max(1,int(round(h/.17))); 
    if s.l==2: s.quad((x-w/2,0,z+n*d),(x+w/2,0,z+n*d),(x+w/2,h,z),(x-w/2,h,z),ly,col)
    else:
        for i in range(n): s.bx(x-w/2,x+w/2,-.3 if i==n-1 else 0,h*(n-i)/(n+1),z+(i*d if s.l==0 else i*d),z+(i+1)*d,ly,col,skip='YZ')
        if side and h>.5:
            for q in (-1,1): X=x+q*(w/2+.14); p=[(0,h),(n*d+.12,.12),(n*d+.12,0),(0,0)]; [s.poly([(X+e*.14,v,z+u) for u,v in (p if e>0 else p[::-1])],(e,0,0),ly,col) for e in (-1,1)]; s.quad((X-.14,.12,z+n*d+.12),(X+.14,.12,z+n*d+.12),(X+.14,h,z),(X-.14,h,z),ly,col); s.quad((X-.14,0,z+n*d+.12),(X+.14,0,z+n*d+.12),(X+.14,.12,z+n*d+.12),(X-.14,.12,z+n*d+.12),ly,col)
    s.ramp(x-w/2,x+w/2,z,z+n*d,h,0)
def balus(s,a,b,y,h=.95,sp=1.6,col=W1,cap=True):                              # 石栏板
    a=V(a[0],y,a[1]); b=V(b[0],y,b[1]); L=np.linalg.norm(b-a); n=max(1,int(round(L/sp))); u=nz(b-a); yw=float(np.arctan2(u[0],u[2]))
    if s.l==2: s.beam(a+V(0,h*.45,0),b+V(0,h*.45,0),.14,h*.8,RAW,col); return
    for i in range(n+1):
        p=a+(b-a)*i/n; s.beam(p,p+V(0,h*1.12,0),.17,.17,RAW,col,up=(u[0],0,u[2]),skip='Z' if s.l else ''); 
        if s.l==0 and cap: s.lathe(p+V(0,h*1.12,0),[(.085,0),(.06,.03),(.10,.10),(.09,.20),(0,.27)],RAW,col,n=6)
        if i<n: q=a+(b-a)*(i+1)/n; m=(p+q)/2; s.beam(p+u*.08+V(0,h*.36,0),q-u*.08+V(0,h*.36,0),.09,h*.58,RAW,np.array(col)*.95); s.beam(p+u*.08+V(0,h*.88,0),q-u*.08+V(0,h*.88,0),.12,.10,RAW,col)
def dou(s,x0,x1,z,y,sz=.34,sp=1.05,col=(.55,.95,.88),yaw=0.,cx=0.,cz=0.):         # 一排斗栱（简化成三层挑出来的方木）
    n=max(1,int(round((x1-x0)/sp)))
    if s.l==2: return
    with s.at(cx,0,cz,yaw):
        if s.l==1: s.bx(x0,x1,y,y+sz*2,z-.05,z+sz*.8,RED,(.45,.62,.60),skip='ZXx'); return
        for i in range(n+1):
            x=x0+(x1-x0)*i/n; k=sz
            s.bx(x-k*.28,x+k*.28,y,y+k*.42,z-.02,z+k*.40,RED,(.30,.75,.70),skip='Z'); s.bx(x-k*.90,x+k*.90,y+k*.42,y+k*.80,z-.02,z+k*.26,RED,(.25,.42,1.),skip='Z'); s.bx(x-k*.16,x+k*.16,y+k*.42,y+k*.80,z,z+k*.95,RED,(.30,.75,.70),skip='Z')
            for q in (-.80,0,.80): s.bx(x+q*k-k*.17,x+q*k+k*.17,y+k*.80,y+k*1.10,z+(0 if q else k*.55),z+(k*.34 if q else k*1.02),RED,(.30,.75,.70),skip='Z')
            s.bx(x-k*1.02,x+k*1.02,y+k*1.10,y+k*1.45,z+k*.55,z+k*.84,RED,(.25,.42,1.),skip=''); s.bx(x-k*.16,x+k*.16,y+k*1.10,y+k*1.45,z,z+k*1.45,RED,(.30,.75,.70),skip='Z')
# ———— 一座木架房子：按开间写 ————
def hall(s,bays,D,H,front,pl=.35,pm=.45,ply=STONE,wl=LIME,wc=W1,sl=None,band=0.,wood=WOOD,woc=DK,rf='tile',rise=1.9,oh=.95,og=.65,porch=0.,frame=False,pr=.12,rcol=W1,ends=.3,lift=0.,out=0.,dg=None,pw=1.3,ridge=.28,y0=0.,win=(1.1,1.2),wsill=.95,dw=1.5,dh=2.15,step=True,back=(),sof=WOOD,sc=(.62,.55,.5),beam=None,base=True,sd=1,raft=True,rl=None,solid=True,rcap=(.75,.76,.76),lw=.42,below=.8,up=0.,upsp=1.3):
    W=sum(bays); xs=np.r_[0,np.cumsum(bays)]-W/2; T=y0+pl+H; zf=D/2-porch; sl=wl if sl is None else sl; L=s.l
    if base: s.bx(-W/2-pm,W/2+pm,y0-below,y0+pl,-D/2-pm,D/2+pm,ply,W1,skip='Y',cv=(0,1)); s.solid(-W/2-pm,W/2+pm,-D/2-pm,D/2+pm,y0-1,y0+pl)
    b=y0+pl; fr=[]
    for i,c in enumerate(front):
        w=bays[i]; a=xs[i]; m=w/2; o=[]; ly,cl=wl,wc
        if c=='w': o=[(m-w*lw/1. if w*lw<win[0] else m-win[0],m+w*lw if w*lw<win[0] else m+win[0],wsill,wsill+win[1],'win')]
        elif c=='W': o=[(.28,w-.28,.85,H-.45,'win')]; ly,cl=PLANK,(.8,.75,.7)
        elif c=='l': o=[(.22,w-.22,.12,H-.35,'win')]; ly,cl=PLANK,(.7,.62,.55)
        elif c=='d': o=[(m-dw/2,m+dw/2,.0,dh,'door')]
        elif c=='D': o=[(.35,w-.35,0,H-.5,'door')]; ly,cl=PLANK,(.7,.62,.55)
        elif c=='k': o=[(m-dw/2,m+dw/2,.0,dh,'dark')]
        elif c=='o': o=[(.12,w-.12,.02,H-.30,'open',min(2.4,D*.4))]
        elif c=='p': ly,cl=PLANK,(.85,.78,.72)
        s.wall((a,zf),(a+w,zf),b,T,ly,cl,o,frame=wood,fc=woc)
    s.wall((W/2,-D/2),(-W/2,-D/2),b,T,wl,wc,back,frame=wood,fc=woc)
    for q in (1,-1): e=((q*W/2,q*zf if q>0 else -D/2),(q*W/2,-D/2 if q>0 else zf)); s.wall(*e,b,T,sl,wc)
    if band and L<2: 
        for q in (1,-1): s.bx(q*W/2,q*(W/2+.05),b,b+band,-D/2-.04,zf+.04,BRICK if wl!=MUD else RUBBLE,GY,skip='Y'); 
        s.bx(-W/2,W/2,b,b+band,-D/2-.05,-D/2,BRICK if wl!=MUD else RUBBLE,GY,skip='YzxX')
        for i,c in enumerate(front):
            if c in 'ws': s.bx(xs[i],xs[i+1],b,b+min(band,wsill-.02),zf,zf+.05,BRICK if wl!=MUD else RUBBLE,GY,skip='YZ')
    if pr:
        for x in xs:
            for z in ([D/2] if porch else [zf])+([zf] if porch else []):
                if L==2 and z==zf and porch: continue
                s.post(x,z,b,T,pr,wood,woc,n=(10,6)[min(L,1)]); 
                if L==0: s.lathe((x,b,z),[(pr*1.9,0),(pr*1.9,.05),(pr*1.55,.16),(pr*1.05,.20)],STONE,(.9,.9,.88),n=10)
        zb=D/2 if porch else zf
        if L<2:
            s.bx(-W/2,W/2,T-.30,T-.04,zb-.07,zb+.10,wood if beam is None else beam,woc if beam is None else (1,1,1),g=0) if beam!=PAINT else s.quad((-W/2,T-.42,zb+.11),(W/2,T-.42,zb+.11),(W/2,T-.04,zb+.11),(-W/2,T-.04,zb+.11),PAINT,W1,uv=(0,.51,W/2,.99),cu=np.linspace(0,1,2))
            if porch and L==0:
                for x in xs: s.beam((x,T-.35,zf),(x,T-.35,D/2),.12,.18,wood,woc)
            if porch: s.quad((-W/2,T-.02,D/2),(W/2,T-.02,D/2),(W/2,T-.02,zf),(-W/2,T-.02,zf),PLANK,(.35,.3,.27))
    if frame and L<2:                                                        # 山墙上露出来的穿斗木架
        zz=np.linspace(-D/2,zf,5)
        for q in (1,-1):
            hz=D/2+oh; yr=T+rise; yp=s.prof(yr,eave(T+.12,yr,D/2,hz,pw),pw)
            for z in zz: s.bx(q*W/2,q*(W/2+.06),b,float(yp(abs(z)/hz))-.2,z-.075,z+.075,wood,woc,skip='yY',g=1)
            for y in (b+H*.48,T-.1,T+rise*.42): h=D/2 if y<T else D/2*(1-(y-T)/rise)*.98; s.bx(q*W/2,q*(W/2+.05),y-.08,y+.08,-h,min(h,zf),wood,woc,skip='xX' if False else '',g=2)
    dk=[i for i,c in enumerate(front) if c in 'dDl']
    if step and base and pl>.1 and dk: i=dk[len(dk)//2]; steps(s,(xs[i]+xs[i+1])/2,D/2+pm,min(bays[i],2.6 if pl>.6 else 1.7),pl+y0,ly=ply)
    if solid: s.solid(-W/2-.05,W/2+.05,-D/2-.05,zf+.05,b,T)
    T0=T
    if porch and pr: [s.pole(x,D/2,pr,b,T) for x in xs]
    if up:
        k=up/1.45*.80
        if L==2: s.bx(-W/2,W/2,T-.05,T+up,-D/2,D/2,RED,(.5,.7,.75),skip='yY')
        else: s.bx(-W/2-.02,W/2+.02,T-.05,T+up-.02,-D/2-.02,D/2+.02,RED,(.85,.85,.85),skip='yY'); [dou(s,-q,q,e+.02,T-.04,k,sp,yaw=a) for q,e,sp,a in ((W/2,D/2,upsp,0),(W/2,D/2,upsp*1.25,np.pi),(D/2,W/2,upsp*1.25,np.pi/2),(D/2,W/2,upsp*1.25,-np.pi/2))]
        T=T+up
    hx,hz,yr=W/2+og,D/2+oh,T+rise
    if rf=='tile': y=eave(T+.12,yr,D/2,hz,pw); s.roof(hx,hz,y,yr,rl=(rl if rl else hx-hz*.62) if dg is not None else None,dg=dg or 0.,lift=lift,out=out,pw=pw,col=rcol,sof=sof,sc=sc,ends=ends,ridge=ridge,gable=(sl,D/2,T) if dg is None else None,gx=W/2 if dg is None else None,gcol=wc,over=oh,rcol=rcap,raft=raft)
    elif rf in ('straw','weed'):
        y=eave(T+.22,yr,D/2,hz,1.12); yp=s.thatch(hx,hz,y,yr,STRAW if rf=='straw' else WEED,rcol,sd=sd,over=oh,th=.34 if rf=='straw' else .5)
        for q in (1,-1):
            d=np.linspace(-1,1,(9,5,3)[L]); zz=d*D/2; m=len(d); top=np.maximum(yp(np.abs(zz)/hz)-.22,T); P=np.vstack([np.stack([np.full(m,q*W/2),np.full(m,T),zz],1),np.stack([np.full(m,q*W/2),top,zz],1)]); s.add(P,np.tile(V(q,0,0),(2*m,1)),np.stack([-q*P[:,2],P[:,1]],1)/SZ[sl],sl,wc,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
    return dict(W=W,xs=xs,T=T0,b=b,zf=zf,yr=yr,hx=hx,hz=hz)
# ======================== 南洲：农村 ========================
@model('mud1')
def _(s):                                                                    # 三间土坯茅屋，带个灶披间
    q=hall(s,[2.9,3.1,2.9],4.6,2.3,'wdw',pl=.18,pm=.35,ply=RUBBLE,wl=MUD,band=.5,rf='straw',rise=2.0,oh=.75,og=.55,win=(.55,.72),wsill=1.,dw=1.05,dh=1.9,pr=.075,woc=DK)
    s.bx(4.45,6.9,-.5,.12,-2.2,1.2,RUBBLE,skip='Y'); s.wall((4.45,1.1),(6.8,1.1),.12,1.95,MUD,(.95,.93,.9),[(.7,1.5,0,1.6,'dark')]); s.wall((6.8,1.1),(6.8,-2.1),.12,1.75,MUD,(.95,.93,.9)); s.wall((6.8,-2.1),(4.45,-2.1),.12,1.95,MUD,(.95,.93,.9)); s.solid(4.45,6.85,-2.1,1.1,0,2.2)
    L=s.l; s.grid(lambda u,v: np.stack([4.35+2.75*u,2.62-.75*u+.05*np.sin(v*9+u*7)*(L==0),1.55-4.1*v],1),(4,2,1)[L],(6,2,1)[L],STRAW,(.88,.86,.82),lambda u,v,p: np.stack([p[:,2]/2,-u*1.4],1))
    if L<2: s.grid(lambda u,v: np.stack([4.35+2.70*u,2.40-.75*u,1.50-4.0*v],1),1,1,STRAW,(.4,.38,.35),flip=True); s.quad((4.35,2.40,1.55),(7.1,1.66,1.55),(7.1,1.88,1.56),(4.35,2.63,1.56),STRAW,(.7,.68,.63)); s.quad((7.1,1.66,1.55),(7.1,1.66,-2.55),(7.1,1.88,-2.55),(7.1,1.88,1.55),STRAW,(.7,.68,.63)); s.bx(5.3,5.75,1.9,3.2,-1.6,-1.15,MUD,(.75,.7,.66),skip='Y')
    pile(s,3.0,2.62,1.7,.85); jar(s,-1.15,2.75,.30,.58); jar(s,-1.75,2.85,.22,.42,(.72,.62,.50)); strings(s,-.95,2.25,2.42,3,(1.7,1.1,.25)); strings(s,.62,2.25,2.42,3,(1.5,.16,.08)); bench(s,-3.1,2.75); basket(s,-2.2,2.8); s.spot(-3.1,3.1,0,1); s.spot(.4,3.4); s.spot(5.8,1.9)
@model('mud2')
def _(s):                                                                    # 小草房
    q=hall(s,[3.0,2.6],4.0,2.2,'dw',pl=.14,pm=.3,ply=RUBBLE,wl=MUD,wc=(.93,.90,.86),band=.45,rf='straw',rise=1.75,oh=.7,og=.5,win=(.45,.62),wsill=1.,dw=1.,dh=1.85,pr=.07,sd=5,rcol=(.92,.90,.90)); pile(s,-3.15,0,2.4,1.1,np.pi/2,sd=3); jar(s,2.3,2.4,.3,.55); basket(s,1.5,2.35,.26,.3,fill=(.35,.5,.18)); strings(s,-.55,2.1,2.12,4,(1.4,.15,.08)); s.spot(-1,3); s.spot(1.6,3)
@model('mud3')
def _(s):                                                                    # 瓦顶的土墙屋，日子好过一点的
    q=hall(s,[3.1,3.3,3.1],5.4,2.6,'wdw',pl=.3,pm=.4,wl=MUD,wc=(1.05,1.02,.98),band=.7,rise=1.85,oh=.95,og=.7,win=(.7,.85),wsill=1.,dw=1.35,dh=2.1,pr=.10,frame=True); couplet(s,-.98,.75,q['zf']+.03); couplet(s,.98,.75,q['zf']+.03); strings(s,-3.9,2.75,3.0,5,(1.7,1.1,.25)); jar(s,3.2,3.5,.33,.62); jar(s,3.95,3.35,.28,.5,(.72,.6,.48)); bench(s,-3.0,3.45); s.spot(-3,3.8,0,1); s.spot(.6,4.4)
@model('white1')
def _(s):                                                                    # 白墙黑瓦
    q=hall(s,[3.3,3.6,3.3],6.0,2.95,'wDw',pl=.45,wl=LIME,band=.85,rise=2.15,oh=1.05,og=.6,win=(.95,1.15),wsill=.98,pr=.13,frame=True,ends=.34); couplet(s,-1.62,.9,q['zf']+.05,1.7,.2); couplet(s,1.62,.9,q['zf']+.05,1.7,.2); lantern(s,-1.25,q['T']-.45,q['zf']+.55); lantern(s,1.25,q['T']-.45,q['zf']+.55); jar(s,-4.2,3.4,.36,.7,(.45,.42,.38)); s.spot(0,4.8); s.spot(-3,4.2)
@model('white2')
def _(s):                                                                    # 两层，马头墙
    bays=[3.3,3.6,3.3]; W=sum(bays); D=7.; H=5.5; q=hall(s,bays,D,H,'sds',pl=.4,wl=LIME,band=.9,rise=1.9,oh=.55,og=.02,pr=0,dw=1.7,dh=2.5,ends=.1,raft=False,ridge=.26); L=s.l; T=q['T']; b=q['b']
    if L<2:
        for x in (-3.5,3.5): s.wall((x-.55,D/2+.02),(x+.55,D/2+.02),b+1.2,b+2.3,LIME,W1,[(0.05,1.05,.05,1.05,'win')],rows=None)
        for x in (-3.4,0,3.4): s.wall((x-.55,D/2+.02),(x+.55,D/2+.02),b+3.6,b+4.7,LIME,W1,[(0.05,1.05,.05,1.05,'win')],rows=None)
    with s.at(0,b+2.75,D/2-.05): s.bx(-1.35,1.35,-.18,.0,0,.12,BRICK,GY); s.bx(-1.5,1.5,.0,.12,0,.30,BRICK,GY); s.grid(lambda u,v: np.stack([(u*2-1)*1.75,.75-.62*v**.8,.05+.80*v],1),1,(3,1,1)[L],TILE,W1,lambda u,v,p: np.stack([p[:,0]/1.28,-v*.8],1)); s.quad((-1.75,.05,.85),(1.75,.05,.85),(1.75,.14,.85),(-1.75,.14,.85),TILE,(.8,.8,.8)); s.grid(lambda u,v: np.stack([(u*2-1)*1.75,.66-.62*v**.8,.05+.80*v],1),1,1,PLANK,(.5,.45,.4),flip=True); s.bx(-1.75,1.75,.68,.84,-.02,.12,BRICK,GY,skip='Z')
    for sg in (1,-1):                                                        # 一级级跌落的马头墙
        x=sg*(W/2+.06); yt=q['yr']; st=[(0.,D*.17,yt+.75),(D*.17,D*.36,yt-.10),(D*.36,D/2+.55,T+.45)]
        for a,c,top in st:
            for f in (1,-1):
                z0,z1=f*a,f*c; s.bx(x-.17,x+.17,T-.6 if c<D/2 else T-1.1,top,min(z0,z1),max(z0,z1),LIME,skip='Y'); e=.32; zc=max(abs(z0),abs(z1)); za,zb=(min(z0,z1)-(.0 if f>0 else e),max(z0,z1)+(e if f>0 else 0.))
                if L<2:
                    s.bx(x-.24,x+.24,top,top+.09,za,zb,BRICK,GY,skip='Y')
                    for g in (1,-1): s.quad(*[(x+g*.40,top+.09,za),(x+g*.40,top+.09,zb),(x,top+.38,zb),(x,top+.38,za)][::1 if g<0 else -1],TILE,W1); s.quad(*[(x+g*.40,top+.05,za),(x+g*.40,top+.05,zb),(x+g*.40,top+.12,zb),(x+g*.40,top+.12,za)][::1 if g<0 else -1],TILE,(.7,.7,.7))
                    for z in (za,zb): s.poly([(x-.40,top+.06,z),(x+.40,top+.06,z),(x,top+.38,z)][::1 if z==zb else -1],(0,0,1 if z==zb else -1),BRICK,GY); 
                    ze=zb if f>0 else za; s.tube([(x,top+.40,(za+zb)/2),(x,top+.40,ze-f*.4),(x,top+.50,ze-f*.05),(x,top+.72,ze+f*.18)],[.10,.10,.09,.03],BRICK,(.7,.71,.72),n=5)
                else: s.bx(x-.36,x+.36,top,top+.3,za,zb,TILE,(.8,.8,.8),skip='Y')
        s.solid(x-.2,x+.2,-D/2-.5,D/2+.5,T-1.1,T+.4)
    lantern(s,-1.55,b+2.6,D/2+.45); lantern(s,1.55,b+2.6,D/2+.45); s.spot(0,5.2); s.spot(-3,4.4)
@model('shop1')
def _(s):                                                                    # 两层临街铺子
    bays=[3.1,3.3,3.1]; W=sum(bays); D=7.; q=hall(s,bays,D,3.0,'olo',pl=.3,pm=.35,wl=LIME,band=.9,pr=.15,rf=None,woc=(.72,.50,.40)); T=q['T']; L=s.l; zf=q['zf']
    s.bx(-W/2-.35,W/2+.35,T,T+.16,-D/2-.1,D/2+.95,PLANK,(.8,.72,.65)); r=hall(s,bays,D-.9,2.55,'lll',pl=0,y0=T+.16,base=False,wl=LIME,pr=.12,rise=2.0,oh=1.1,og=.7,woc=(.72,.50,.40),step=False,ends=.36); rail(s,(-W/2-.25,D/2+.85),(W/2+.25,D/2+.85),T+.16,.95,WOOD,(.72,.50,.40)); [rail(s,(x*(W/2+.25),D/2+.85),(x*(W/2+.25),D/2-.4),T+.16,.95,WOOD,(.72,.50,.40)) for x in (1,-1)]
    for x in q['xs']: 
        if L<2: s.beam((x,T-.55,zf+.05),(x,T-.02,zf+.85),.12,.12,WOOD,(.72,.50,.40)); s.post(x,D/2+.80,T+.16,T+2.6,.075,WOOD,(.72,.50,.40))
    sign(s,0,T-.42,zf+.16,2.5,.55); [lantern(s,x,T-.15,D/2+.72,.27,.5) for x in (-3.1,-1.4,1.4,3.1)]
    for x in (-3.2,3.2):
        if L<2: s.bx(x-1.2,x+1.2,.3,1.12,zf-.75,zf-.15,PLANK,(.8,.7,.6)); s.bx(x-1.3,x+1.3,1.12,1.18,zf-.82,zf-.05,WOOD,W1); [jar(s,x+d,zf-.45,.14,.26,(.9,.85,.75) if d>0 else (.35,.28,.22),1.18) for d in (-.8,-.35,.2,.75)]; s.solid(x-1.2,x+1.2,zf-.75,zf-.1,.3,1.2)
    s.bx(-4.35,-1.75,.3,.62,D/2+.42,D/2+.9,WOOD,(.8,.75,.7)) if False else None; basket(s,-2.6,4.35,.34,.4,fill=(1.6,.9,.2)); basket(s,-3.4,4.35,.34,.4,fill=(.4,.6,.2)); basket(s,3.0,4.35,.34,.4,fill=(1.4,.25,.12)); flagpole(s,W/2+.2,D/2+.9,2.9,.55,2.2,(.25,.42,.75),y=.0,yaw=0); s.spot(-2.6,5.1,np.pi); s.spot(2.9,5.2,np.pi); s.spot(-3.2,2.0,0,2); s.spot(3.2,2.0,0,2)
@model('shop2')
def _(s):                                                                    # 单层铺面，挑布篷
    bays=[3.0,3.2,3.0]; W=sum(bays); D=5.6; q=hall(s,bays,D,2.85,'odo',pl=.25,pm=.3,wl=LIME,wc=(.96,.94,.9),band=.85,rise=1.85,oh=.95,og=.55,pr=.12,frame=True); T=q['T']; L=s.l; zf=q['zf']
    for sg,c in ((-1,(1.15,.30,.18)),(1,(.30,.45,.62))):
        x0,x1=sorted((sg*1.75,sg*4.55)); n=(6,3,1)[L]; f=lambda u,v: np.stack([x0+(x1-x0)*u,T-.55-.62*v-.10*np.sin(u*np.pi)*np.sin(v*np.pi),zf+.12+1.75*v],1); s.grid(f,n,(3,2,1)[L],FELT,c,fl=1); s.grid(f,n,1,FELT,np.array(c)*.55,flip=True,fl=1)
        if L<2:
            e=f(np.linspace(0,1,9),np.ones(9)); 
            for i in range(8): m=(e[i]+e[i+1])/2; s.poly([e[i],m-V(0,.24 if i%2 else .18,0),e[i+1]],(0,0,1),FELT,np.array(c)*(1. if i%2 else 1.4),fl=1)
            for x in (x0+.1,x1-.1): s.beam((x,0,zf+1.8),(x,T-1.15,zf+1.8),.07,.07,WOOD,DK); s.pole(x,zf+1.8,.06,0,2)
            s.bx(x0+.2,x1-.2,0,.82,zf+.5,zf+1.3,PLANK,(.85,.75,.65),skip='Y'); s.bx(x0+.1,x1-.1,.82,.88,zf+.4,zf+1.4,WOOD,W1); s.solid(x0+.2,x1-.2,zf+.5,zf+1.3,0,.88)
            for i in range(5): basket(s,x0+.5+i*.45,zf+.9+.12*(i%2),.19,.16,.88,((1.5,.8,.2),(.4,.62,.2),(1.5,.25,.12),(1.2,1.0,.6),(.7,.35,.5))[i])
    sign(s,0,T-.30,zf+.14,1.9,.42,(.12,.10,.09)); lantern(s,-1.35,T-.35,zf+.55); lantern(s,1.35,T-.35,zf+.55); s.spot(-3.1,zf+2.3,np.pi); s.spot(3.1,zf+2.4,np.pi); s.spot(-3,zf+.2,0,2); s.spot(3,zf+.2,0,2)
@model('inn')
def _(s):                                                                    # 五开间两层客栈
    bays=[3.,3.2,3.6,3.2,3.]; W=sum(bays); D=8.4; rc=(.85,.42,.32); q=hall(s,bays,D,3.3,'llDll',pl=.6,wl=LIME,band=.9,pr=.18,rf=None,woc=rc,porch=1.5); T=q['T']; L=s.l; zf=q['zf']
    s.bx(-W/2-.2,W/2+.2,T,T+.18,-D/2-.1,D/2+.25,PLANK,(.8,.72,.65)); y=T+.18
    s.grid(lambda u,v: np.stack([(u*2-1)*(W/2+.2+.85*v),y+.55-.95*(1-(1-v)**1.25),D/2+.15+1.05*v],1),(10,4,1)[L],(3,1,1)[L],TILE,W1,lambda u,v,p: np.stack([p[:,0]/1.28,-v],1)); 
    if L<2: s.grid(lambda u,v: np.stack([(u*2-1)*(W/2+.2+.85*v),y+.42-.95*(1-(1-v)**1.25),D/2+.15+1.05*v],1),3,1,WOOD,(.6,.5,.45),flip=True); s.quad((-W/2-1.05,y-.53,D/2+1.2),(W/2+1.05,y-.53,D/2+1.2),(W/2+1.05,y-.38,D/2+1.2),(-W/2-1.05,y-.38,D/2+1.2),TILE,(.75,.75,.75))
    with s.at(0,0,-.35): r=hall(s,bays,D-.7,2.8,'lllll',pl=.0,y0=y+.5,base=False,wl=LIME,pr=.15,rise=3.0,oh=1.35,og=1.25,woc=rc,step=False,ends=.55,dg=.45,lift=.55,out=.30,porch=1.2); rail(s,(-W/2,(D-.7)/2),(W/2,(D-.7)/2),y+.5,.95,WOOD,rc)
    if L<2: s.bx(-W/2,W/2,y,y+.5,-D/2+.02,D/2-.75,PLANK,(.7,.6,.52),skip='yY')
    sign(s,0,T-.30,D/2+.18,3.2,.75); [lantern(s,x,T-.55,D/2+.45,.32,.6) for x in q['xs'][[0,1,4,5]]]; flagpole(s,W/2+1.4,D/2+1.6,7.5,.9,3.4,(1.35,1.05,.35)); jar(s,-W/2-.2,D/2+1.6,.42,.85,(.42,.32,.24)); jar(s,-W/2-1.1,D/2+1.3,.42,.85,(.42,.32,.24)); [bench(s,x,D/2+2.6,0,1.5) for x in (-5,4.6)]; s.spot(-5,D/2+3.0,0,1); s.spot(4.6,D/2+2.9,0,1); s.spot(0,D/2+3.4); s.spot(1.8,D/2+4.,np.pi)
# ———— 院子、田头 ————
@model('shed')
def _(s):                                                                    # 牛棚
    L=s.l; [s.post(x,z,-.4,2.0 if z<0 else 2.35,.085,WOOD,DK) for x in (-2.4,0,2.4) for z in (-1.5,1.5)]; s.thatch(2.95,2.1,1.95,2.95,sd=4,over=1.2,th=.26); s.bx(-2.4,2.4,1.95,2.08,1.43,1.57,WOOD,DK); s.bx(-2.4,2.4,1.85,1.98,-1.57,-1.43,WOOD,DK)
    if L<2: s.quad((2.4,0,-1.5),(-2.4,0,-1.5),(-2.4,1.5,-1.5),(2.4,1.5,-1.5),PLANK,(.8,.76,.7)); s.quad((-2.4,0,-1.48),(2.4,0,-1.48),(2.4,1.5,-1.48),(-2.4,1.5,-1.48),PLANK,(.6,.56,.5)); [s.beam((-2.4,y,1.5),(2.4,y,1.5),.07,.07,WOOD,W1) for y in (.55,1.05)]; s.bx(-2.,-.4,.0,.5,-1.2,-.6,WOOD,(.8,.75,.7),skip='y'); s.bx(-1.92,-.48,.1,.42,-1.15,-.65,STRAW,W1); s.lathe((1.4,0,-.7),[(.85,0),(.75,.35),(.35,.62),(0,.70)],STRAW,(.9,.9,.85),n=9)
    s.solid(-2.45,2.45,-1.6,-1.4,0,1.5); s.solid(-2.4,2.4,1.42,1.58,0,1.1); s.spot(0,.2,0,5)
@model('barn')
def _(s): s.lathe((0,.45,0),[(1.25,0),(1.42,.8),(1.40,1.7),(1.30,1.95)],STRAW,(.95,.88,.74),n=(16,9,6)[s.l]); s.lathe((0,2.25,0),[(1.95,0),(1.90,.10),(1.2,.75),(.45,1.32),(.12,1.62),(0,1.75)],STRAW,W1,n=(16,9,6)[s.l]); s.lathe((0,2.05,0),[(1.3,.15),(1.92,.20)],STRAW,(.4,.38,.34),n=(12,8,6)[s.l]); s.bx(-1.1,1.1,.28,.45,-1.1,1.1,WOOD,DK); [s.bx(x-.12,x+.12,-.4,.28,z-.12,z+.12,STONE) for x in (-.8,.8) for z in (-.8,.8)]; s.l<2 and s.wall((-.38,1.44),(.38,1.44),.9,1.7,PLANK,(.8,.7,.6),rows=None); s.pole(0,0,1.45,0,2.6)
@model('hay')
def _(s): r=np.random.default_rng(3); s.lathe((0,0,0),[(1.55,-.3),(1.62,.25),(1.72,.75),(1.62,1.35),(1.20,2.0),(.62,2.55),(.18,2.9),(0,3.0)],STRAW,(1.05,1.02,.95),n=(15,9,6)[s.l]); s.l<2 and s.tube([(0,2.7,0),(0.02,3.5,0)],[.05,.03],WOOD,DK,n=4); s.pole(0,0,1.55,0,2.3)
@model('well')
def _(s):
    L=s.l; s.lathe((0,0,0),[(1.02,-.3),(1.0,.62),(.98,.70),(.70,.70),(.68,.60),(.66,-.2)],STONE,W1,n=(16,9,6)[L]); s.lathe((0,.12,0),[(.68,0),(0,0.001)],WIN if False else STONE,(.05,.07,.09),n=8); s.bx(-1.7,1.7,-.35,.06,-1.7,1.7,STONE,(.92,.92,.9),skip='Y')
    if L<2: [s.beam((x*.98,.0,0),(x*.90,2.05,0),.13,.13,WOOD,DK) for x in (-1,1)]; s.tube([(-1.05,1.55,0),(1.18,1.55,0)],.095,WOOD,W1,n=8); s.tube([(1.18,1.55,0),(1.2,1.55,.02),(1.2,1.28,.12),(1.42,1.28,.12)],.025,WOOD,DK,n=5); s.tube([(.12,1.47,.09),(.12,.95,.02)],.018,STRAW,(.7,.6,.45),n=4); s.lathe((.12,.70,.02),[(.13,0),(.17,.26)],PLANK,W1,n=8)
    s.roof(1.45,1.05,2.0,2.55,ends=.06,ridge=.14,over=.5,raft=False,th=.07); s.pole(0,0,1.02,0,.72); s.solid(-1.7,1.7,-1.7,1.7,-1,.06); s.spot(1.6,.9,-2.2,3); s.spot(-1.5,1.3,2.4)
@model('fence')
def _(s):                                                                    # 三米一段的篱笆
    L=s.l; r=np.random.default_rng(2)
    if L==2: s.quad((-1.5,0,0),(1.5,0,0),(1.5,.95,0),(-1.5,.95,0),PLANK,(.6,.55,.48)); s.quad((1.5,0,0),(-1.5,0,0),(-1.5,.95,0),(1.5,.95,0),PLANK,(.6,.55,.48))
    else:
        for i in range(12 if L==0 else 6): x=-1.5+(i+.5)*3/(12 if L==0 else 6); h=r.uniform(.85,1.18); s.beam((x,-.3,r.uniform(-.03,.03)),(x+r.uniform(-.05,.05),h,r.uniform(-.05,.05)),.055,.05,WOOD,np.array(W1)*r.uniform(.75,1.15),skip='Z')
        [s.beam((-1.52,y,q),(1.52,y+r.uniform(-.05,.05),q),.035,.045,WOOD,DK) for y,q in ((.38,.045),(.78,-.045))]
    s.solid(-1.5,1.5,-.1,.1,0,1.05)
@model('gatef')
def _(s):                                                                    # 柴门
    L=s.l; [s.post(x,0,-.4,2.35,.10,WOOD,DK) for x in (-1.0,1.0)]; s.thatch(1.45,.62,2.25,2.75,sd=7,over=.5,th=.18,sticks=False); s.bx(-1.1,1.1,2.1,2.24,-.07,.07,WOOD,DK)
    if L<2:
        with s.at(-.92,0,0,-1.1): [s.beam((x,.12,0),(x,1.55,0),.05,.045,WOOD,W1) for x in np.linspace(.08,1.6,9 if L==0 else 4)]; [s.beam((0,y,.03),(1.7,y,.03),.05,.06,WOOD,DK) for y in (.4,1.3)]
    s.pole(-1,0,.12,0,2.3); s.pole(1,0,.12,0,2.3)
@model('jars')
def _(s): [jar(s,x,z,r,h,c) for x,z,r,h,c in ((-.5,0,.40,.82,(.42,.32,.24)),(.42,.12,.36,.70,(.50,.38,.27)),(-.05,.72,.30,.52,(.68,.58,.46)),(.95,.62,.24,.42,(.40,.33,.28)))]; s.l==2 and s.lathe((0,0,.2),[(.6,0),(.7,.4),(.3,.75)],STONE,(.45,.35,.27))
@model('pile')
def _(s): pile(s,0,0,2.4,1.25,sd=4,d=.5)
@model('stall')
def _(s):                                                                    # 集市上的布篷摊子
    L=s.l; c=(.95,.88,.72); [s.beam((x,-.2,z),(x,2.5 if z<0 else 2.15,z),.07,.07,WOOD,DK) for x in (-1.5,1.5) for z in (-1.,1.1)]
    f=lambda u,v: np.stack([(u*2-1)*1.75,2.55-.45*v-.13*np.sin(u*np.pi)*np.sin(v*np.pi),-1.25+2.7*v],1); s.grid(f,(6,3,1)[L],(4,2,1)[L],FELT,c,fl=1); s.grid(f,2,1,FELT,np.array(c)*.55,flip=True,fl=1); e=f(np.linspace(0,1,9),np.ones(9))
    if L<2:
        [s.poly([e[i],(e[i]+e[i+1])/2-V(0,.26,0),e[i+1]],(0,0,1),FELT,(1.25,.28,.16) if i%2 else c,fl=1) for i in range(8)]; s.bx(-1.5,1.5,.78,.84,.05,1.0,WOOD,W1); s.bx(-1.42,1.42,0,.78,.12,.93,FELT,(.45,.40,.55),skip='Yy',fl=0)
        for i in range(6): basket(s,-1.2+i*.48,.42+.22*(i%2),.19,.15,.84,((1.5,.8,.2),(.4,.62,.2),(1.5,.25,.12),(1.2,1.0,.6),(.7,.35,.5),(.9,.6,.3))[i])
    s.solid(-1.5,1.5,.05,1.,0,.86); s.spot(0,-.5,0,2); s.spot(-.6,1.9,np.pi); s.spot(.7,2.,np.pi)
@model('lpole')
def _(s): s.tube([(0,-.4,0),(0,3.3,0)],[.075,.055],WOOD,DK,n=(7,5,4)[s.l]); s.l<2 and s.beam((-.05,3.05,0),(.75,3.05,0),.05,.05,WOOD,DK); s.l==0 and s.beam((0,2.6,0),(.42,3.02,0),.035,.035,WOOD,DK); lantern(s,.62,2.85,0,.24,.44); s.l==2 and s.bx(.45,.8,2.4,2.85,-.17,.17,FELT,(1.5,.16,.09),fl=3); s.pole(0,0,.09,0,3.2)
@model('cart')
def _(s):                                                                    # 牛车
    L=s.l; s.bx(-1.3,1.1,.72,.80,-.62,.62,PLANK,W1); [s.bx(-1.3,1.1,.8,1.12,z-.03,z+.03,PLANK,(.85,.8,.75)) for z in (-.62,.62)]; s.bx(-1.33,-1.27,.8,1.12,-.62,.62,PLANK,(.85,.8,.75)); [s.beam((1.,.74,z*.5),(3.0,.62,z*.38),.07,.07,WOOD,DK) for z in (-1,1)]
    for z in (-.80,.80):
        n=(14,8,6)[L]; t=np.linspace(0,TAU,n+1); P=np.stack([np.cos(t)*.62-.1,np.sin(t)*.62+.64,np.full(n+1,z)],1); s.tube(P,.055,WOOD,DK,n=4,cap=False); s.tube([(-.1,.64,z-.12),(-.1,.64,z+.12)],.10,WOOD,DK,n=6)
        if L==0: [s.beam((-.1,.64,z),(-.1+np.cos(a)*.6,.64+np.sin(a)*.6,z),.045,.045,WOOD,W1) for a in np.arange(8)*TAU/8]
    if L<2: [s.lathe((x,.8,z),[(.26,0),(.32,.2),(.27,.45),(.10,.55),(.13,.62)],FELT,(.95,.82,.6),n=8) for x,z in ((-.9,-.2),(-.35,.25),(-.95,.33),(.3,-.15))]
    s.solid(-1.4,1.2,-.9,.9,0,1.1)
@model('rack')
def _(s):                                                                    # 晒谷架：一层层竹匾
    L=s.l; [s.beam((x,-.2,z),(x*.96,1.75,z),.06,.06,WOOD,DK) for x in (-1.3,1.3) for z in (-.45,.45)]; [s.beam((-1.35,y,z),(1.35,y,z),.045,.045,WOOD,W1) for y in (.7,1.25,1.7) for z in (-.45,.45)] if L<2 else None
    for y,c in ((.74,(1.6,.9,.2)),(1.29,(1.5,.25,.12)),(1.74,(1.4,1.2,.7))):
        for x in (-.68,.68): s.lathe((x,y,0),[(.50,0),(.60,.08),(.56,.05),(0,.055)],STRAW,(.8,.72,.55),n=(11,7,5)[L]); L<2 and s.lathe((x,y+.055,0),[(.53,0),(0,.03)],MUD,c,n=8)
    s.solid(-1.35,1.35,-.5,.5,0,1.75)
@model('scare')
def _(s): s.beam((0,-.3,0),(0,1.9,0),.07,.07,WOOD,DK); s.beam((-.75,1.42,0),(.75,1.38,0),.055,.055,WOOD,DK); s.lathe((0,1.55,0),[(.02,0),(.15,.12),(.17,.24),(.10,.38),(0,.42)],STRAW,W1,n=(8,6,4)[s.l]); s.lathe((0,1.86,0),[(.48,0),(.10,.22),(0,.28)],STRAW,(.8,.75,.6),n=(9,6,4)[s.l]); s.lathe((0,.75,0),[(.40,0),(.30,.3),(.24,.72),(.10,.85)],FELT,(.42,.45,.58),n=(8,6,4)[s.l],fl=1); [s.quad((x*.72,1.05,.0),(x*.18,1.05,0),(x*.18,1.48,0),(x*.72,1.46,0),FELT,(.42,.45,.58),fl=1) if x>0 else s.quad((x*.72,1.05,.0),(x*.18,1.05,0),(x*.18,1.48,0),(x*.72,1.46,0),FELT,(.42,.45,.58),fl=1) for x in (-1,1)]; s.pole(0,0,.15,0,1.8)
# ======================== 南洲：城和庙 ========================
def merlons(s,a,b,y,t=.42,h=1.05,w=1.5,gap=.75,col=W1):                      # 垛口
    a=V(a[0],y,a[1]); b=V(b[0],y,b[1]); L=np.linalg.norm(b-a); u=(b-a)/L; R=np.stack([u,V(0,1,0),np.cross(u,V(0,1,0))],1); s.box((a+b)/2+V(0,.32,0),(L/2,.32,t/2),BRICK,col,R=R,skip='Y')
    if s.l==2: s.box((a+b)/2+V(0,h*.75,0),(L/2,h*.18,t/2),BRICK,np.array(col)*.9,R=R,skip='Y'); return
    n=max(1,int(round((L+gap)/(w+gap)))); w=(L+gap)/n-gap
    for i in range(n): s.box(a+u*(w/2+i*(w+gap))+V(0,.64+h*.5,0),(w/2,h*.5,t/2),BRICK,col,R=R,skip='Y')
def wallseg(s,L_,H,T,bat=.9,col=(.92,.93,.94),ends=True):                     # 一段城墙：下宽上窄
    h=H; s.quad((-L_/2,-1.5,T/2+bat),(L_/2,-1.5,T/2+bat),(L_/2,h,T/2),(-L_/2,h,T/2),BRICK,col,cv=(0,.2,.85,1)); s.quad((L_/2,-1.5,-T/2-bat),(-L_/2,-1.5,-T/2-bat),(-L_/2,h,-T/2),(L_/2,h,-T/2),BRICK,col,cv=(0,.2,.85,1)); s.quad((-L_/2,h,T/2),(L_/2,h,T/2),(L_/2,h,-T/2),(-L_/2,h,-T/2),STONE,(.86,.86,.84))
    if s.l<2: s.quad((-L_/2,-1.5,T/2+bat+.12),(L_/2,-1.5,T/2+bat+.12),(L_/2,1.1,T/2+bat*.75+.12),(-L_/2,1.1,T/2+bat*.75+.12),STONE,W1); s.quad((-L_/2,1.1,T/2+bat*.75+.12),(L_/2,1.1,T/2+bat*.75+.12),(L_/2,1.1,T/2+bat*.6),(-L_/2,1.1,T/2+bat*.6),STONE,W1); s.beam((-L_/2,h-.35,T/2+.10),(L_/2,h-.35,T/2+.10),.24,.16,BRICK,GY)
    if ends:
        for q in (1,-1): s.poly([(q*L_/2,-1.5,(T/2+bat)*q),(q*L_/2,-1.5,-(T/2+bat)*q),(q*L_/2,h,-T/2*q),(q*L_/2,h,T/2*q)],(q,0,0),BRICK,col)
@model('cwall')
def _(s): wallseg(s,16.,8.5,5.6); merlons(s,(-8,2.62),(8,2.62),8.5); s.l<2 and s.bx(-8,8,8.5,9.15,-2.78,-2.42,BRICK,GY,skip='Y'); s.solid(-8,8,-3.4,3.4,-1.5,8.5); s.solid(-8,8,2.4,2.84,8.5,9.9); s.solid(-8,8,-2.8,-2.4,8.5,9.15)
@model('cramp')
def _(s):                                                                    # 上城的马道，靠在墙里侧
    for z,q in ((1.6,1),(-1.6,-1)): s.poly([(-9,-1,z),(9,-1,z),(9,8.5,z),(7.5,8.5,z),(-9,.2,z)][::q],(0,0,q),BRICK,(.92,.93,.94))
    s.quad((-9,.2,1.6),(7.5,8.5,1.6),(7.5,8.5,-1.6),(-9,.2,-1.6),STONE,(.86,.86,.84)); s.quad((7.5,8.5,1.6),(9,8.5,1.6),(9,8.5,-1.6),(7.5,8.5,-1.6),STONE,(.86,.86,.84)); s.quad((9,-1,1.6),(9,-1,-1.6),(9,8.5,-1.6),(9,8.5,1.6),BRICK,(.92,.93,.94)); s.l<2 and s.beam((-9,.65,-1.4),(7.5,8.95,-1.4),.35,.9,BRICK,GY)
    with s.at(0,0,0,np.pi/2): s.ramp(-1.6,1.6,-9,7.5,.2,8.5)
    s.solid(7.5,9,-1.6,1.6,0,8.5); s.bx(8.65,9.,8.5,9.6,-1.6,1.6,BRICK,(.92,.93,.94)); s.solid(8.6,9.05,-1.6,1.6,8.5,9.7)
@model('ctower')
def _(s):                                                                    # 角楼
    L=s.l; H=9.2
    for a in range(4):
        with s.at(0,0,0,a*np.pi/2): s.quad((-6.9,-1.5,6.9),(6.9,-1.5,6.9),(6.,H,6.),(-6.,H,6.),BRICK,(.92,.93,.94),cv=(0,.2,.85,1)); merlons(s,(-6,5.8),(6,5.8),H); L<2 and s.quad((-7,-1.5,7.05),(7,-1.5,7.05),(6.75,1.2,6.8),(-6.75,1.2,6.8),STONE,W1); 
    s.quad((-6,H,6),(6,H,6),(6,H,-6),(-6,H,-6),STONE,(.86,.86,.84)); 
    with s.at(0,H,0): hall(s,[2.2,2.8,2.2],7.2,3.0,'WDW',pl=.35,pm=.5,wl=RED,wc=RD,band=.7,pr=.17,wood=RED,woc=RD,sof=RED,sc=(.9,.75,.7),rise=2.7,oh=1.4,og=1.4,dg=.42,lift=.7,out=.35,ends=.5,ridge=.34,step=False,below=.0,up=.42,upsp=1.1)
    s.solid(-6.5,6.5,-6.5,6.5,-1.5,H); [s.solid(*q,H,H+1.5) for q in ((-6,6,5.6,6),(-6,6,-6,-5.6),(5.6,6,-6,6),(-6,-5.6,-6,6))]
@model('cgate')
def _(s):                                                                    # 城门楼
    L=s.l; W,T,H,bat=30.,11.,10.,.8; r=2.9; y0=4.1; n=(12,6,3)[L]; th=np.linspace(0,np.pi,n+1); col=(.92,.93,.94); f=T/2+bat*.35
    for q in (1,-1):                                                          # 正反两面：中间开券洞
        z=q*f; e=lambda P: P if q>0 else P[::-1]; s.quad(*e([(-W/2,-1.5,z),(-r,-1.5,z),(-r,y0,z),(-W/2,y0,z)]),BRICK,col,cv=(0,.3,1)); s.quad(*e([(r,-1.5,z),(W/2,-1.5,z),(W/2,y0,z),(r,y0,z)]),BRICK,col,cv=(0,.3,1)); s.quad(*e([(-W/2,y0,z),(-r,y0,z),(-r,H,z),(-W/2,H,z)]),BRICK,col,cv=(0,.85,1)); s.quad(*e([(r,y0,z),(W/2,y0,z),(W/2,H,z),(r,H,z)]),BRICK,col,cv=(0,.85,1))
        for i in range(n): a,b=th[i],th[i+1]; p=[(r*np.cos(a),y0+r*np.sin(a),z),(r*np.cos(a),H,z),(r*np.cos(b),H,z),(r*np.cos(b),y0+r*np.sin(b),z)]; s.poly(p,(0,0,q),BRICK,col)
        if L<2:
            for i in range(n): a,b=th[i],th[i+1]; s.quad(*e([(r*np.cos(a),y0+r*np.sin(a),z+q*.14),((r+.55)*np.cos(a),y0+(r+.55)*np.sin(a),z+q*.14),((r+.55)*np.cos(b),y0+(r+.55)*np.sin(b),z+q*.14),(r*np.cos(b),y0+r*np.sin(b),z+q*.14)]),STONE,W1); s.quad(*e([((r+.55)*np.cos(a),y0+(r+.55)*np.sin(a),z+q*.14),((r+.55)*np.cos(a),y0+(r+.55)*np.sin(a),z),((r+.55)*np.cos(b),y0+(r+.55)*np.sin(b),z),((r+.55)*np.cos(b),y0+(r+.55)*np.sin(b),z+q*.14)]),STONE,W1)
            s.bx(-W/2-.1,-r,-1.5,1.3,min(z,z+q*.15),max(z,z+q*.15),STONE,W1,skip='Y'); s.bx(r,W/2+.1,-1.5,1.3,min(z,z+q*.15),max(z,z+q*.15),STONE,W1,skip='Y')
        sign(s,0,8.45,z+q*.18,3.6,1.05,(.10,.16,.30),yaw=0 if q>0 else np.pi) if L<2 else None
        [lantern(s,x,7.4,z+q*.8,.42,.75) for x in (-4.4,4.4)]
    for q in (1,-1): s.quad(*[(q*r,-.2,q*f),(q*r,-.2,-q*f),(q*r,y0,-q*f),(q*r,y0,q*f)][::-1],BRICK,(.72,.73,.74)); s.poly([(q*W/2,-1.5,q*f),(q*W/2,-1.5,-q*f),(q*W/2,H,-q*f),(q*W/2,H,q*f)],(q,0,0),BRICK,col)
    for i in range(n): a,b=th[i],th[i+1]; s.quad((r*np.cos(a),y0+r*np.sin(a),-f),(r*np.cos(b),y0+r*np.sin(b),-f),(r*np.cos(b),y0+r*np.sin(b),f),(r*np.cos(a),y0+r*np.sin(a),f),BRICK,(.66,.67,.68)); P=s.B[-1]; s.B[-1]=(P[0],-P[1]*np.sign((P[1]@V(np.cos((a+b)/2),np.sin((a+b)/2),0)).mean()),*P[2:6],P[6][:,::-1] if (P[1]@V(np.cos((a+b)/2),np.sin((a+b)/2),0)).mean()>0 else P[6])
    s.quad((-r,.02,f),(r,.02,f),(r,.02,-f),(-r,.02,-f),STONE,(.9,.9,.88)); s.quad((-W/2,H,f),(W/2,H,f),(W/2,H,-f),(-W/2,H,-f),STONE,(.86,.86,.84)); merlons(s,(-W/2,f-.25),(W/2,f-.25),H); merlons(s,(-W/2,-f+.25),(W/2,-f+.25),H,h=.35)
    for q in (1,-1):                                                          # 两扇包铁的大门，敞着
        with s.at(q*(r-.12),0,-1.2,q*(np.pi/2-.10)): s.box((-q*r*.48,3.3,0),(r*.48,3.3,.09),DOOR,(.95,.9,.9),g=1) if L==2 else (s.quad((-r*.98 if q>0 else 0,0,.1),(0 if q>0 else r*.98,0,.1),(0 if q>0 else r*.98,6.4,.1),(-r*.98 if q>0 else 0,6.4,.1),DOOR,(1.1,.8,.72),uv=(0,0,.495,2)),s.quad((0 if q>0 else r*.98,0,-.1),(-r*.98 if q>0 else 0,0,-.1),(-r*.98 if q>0 else 0,6.4,-.1),(0 if q>0 else r*.98,6.4,-.1),DOOR,(1.1,.8,.72),uv=(0,0,.495,2)),s.box((-q*r*.98,3.2,0),(.02,3.2,.1),WOOD,DK),s.box((-q*r*.49,6.42,0),(r*.49,.02,.1),WOOD,DK))
    with s.at(0,H,0):                                                         # 上头两层楼
        b=[3.,3.4,4.,3.4,3.]; q=hall(s,b,7.6,3.3,'WlDlW',pl=.5,pm=.6,wl=RED,wc=RD,band=.8,pr=.20,wood=RED,woc=RD,rf=None,porch=1.4,beam=PAINT,step=False,below=0); y=q['T']; X=q['W']/2
        s.roof(X+1.6,5.4,y-.45,y+1.35,rl=X-.35,dg=.0,lift=.55,out=.3,sof=RED,sc=(.9,.75,.7),ends=.05,over=1.5,raft=True) if L<2 else s.bx(-X-1.5,X+1.5,y-.3,y+.5,-5.3,5.3,TILE,W1)
        with s.at(0,0,0): hall(s,[2.8,3.4,4.,3.4,2.8],5.6,2.6,'WWWWW',pl=0,y0=y+.55,base=False,wl=RED,wc=RD,pr=.17,wood=RED,woc=RD,sof=RED,sc=(.9,.75,.7),rise=3.0,oh=1.5,og=1.5,dg=.45,lift=.8,out=.4,ends=.75,ridge=.42,step=False,up=.44,upsp=1.35)
        if L<2: sign(s,0,y+1.9,3.3,2.6,.85,(.10,.16,.30))
    s.solid(-W/2,-r,-f,f,-1.5,H); s.solid(r,W/2,-f,f,-1.5,H); s.solid(-r,r,-f,f,y0+r*.85,H); s.solid(-W/2,W/2,f-.45,f-.05,H,H+1.5); s.spot(-2.,f+2.,0,4); s.spot(2.,f+2.,0,4)
@model('paifang')
def _(s):                                                                    # 石牌坊
    L=s.l; X=[-4.6,-1.9,1.9,4.6]; Y=[4.3,6.0,6.0,4.3]
    for x,y in zip(X,Y): s.bx(x-.26,x+.26,-.6,y,-.26,.26,RAW,(1.05,1.03,.98),skip='Y',g=1); L<2 and (s.bx(x-.42,x+.42,-.6,.55,-.85,.85,RAW,(.95,.94,.9),skip='Y'),s.lathe((x,.55,.62),[(.30,0),(.34,.30),(.12,.62),(0,.66)],RAW,W1,n=7),s.lathe((x,.55,-.62),[(.30,0),(.34,.30),(.12,.62),(0,.66)],RAW,W1,n=7)); s.solid(x-.42,x+.42,-.85,.85,0,.55); s.solid(x-.28,x+.28,-.28,.28,0,y)
    for a,b,y,w in ((-1.9,1.9,5.35,.40),(-1.9,1.9,4.35,.32),(-4.6,-1.9,3.75,.34),(1.9,4.6,3.75,.34),(-4.6,-1.9,3.0,.26),(1.9,4.6,3.0,.26)): s.bx(a,b,y-w/2,y+w/2,-.17,.17,RAW,(1.02,1.,.95),g=0)
    s.bx(-1.75,1.75,4.52,5.15,-.08,.08,RAW,(.85,.83,.78)); s.l<2 and (sign(s,0,4.84,.12,2.3,.52,(.12,.18,.32)),sign(s,0,4.84,-.12,2.3,.52,(.12,.18,.32),yaw=np.pi)); [s.bx(a,b,3.14,3.58,-.07,.07,RAW,(.85,.83,.78)) for a,b in ((-4.5,-2.),(2.,4.5))] if L<2 else None
    s.roof(2.75,.95,6.05,6.75,rl=2.1,lift=.28,out=.15,ends=.34,ridge=.22,over=.8,raft=False,sof=RAW,sc=(.8,.8,.78),th=.10)
    for q in (-1,1):
        with s.at(q*3.35,0,0): s.roof(1.75,.80,4.35,4.95,rl=1.25,lift=.24,out=.12,ends=.26,ridge=.18,over=.7,raft=False,sof=RAW,sc=(.8,.8,.78),th=.09)
@model('temple')
def _(s):                                                                    # 大雄宝殿
    L=s.l; b=[3.4,3.9,4.8,3.9,3.4]; W=sum(b); P=1.35; X=W/2; pm=1.9; D=11.; s.bx(-X-pm,X+pm,-1.2,P,-D/2-pm,D/2+pm+1.2,STONE,W1,skip='Y'); s.solid(-X-pm,X+pm,-D/2-pm,D/2+pm+1.2,-1.2,P); zf=D/2+pm+1.2
    if L<2: s.bx(-X-pm-.1,X+pm+.1,P-.16,P,-D/2-pm-.1,zf+.1,STONE,(1.1,1.08,1.05),skip='Y'); s.bx(-X-pm-.12,X+pm+.12,-1.2,.22,-D/2-pm-.12,zf+.12,STONE,(1.05,1.04,1.),skip='Y')
    steps(s,0,zf+.05,4.6,P,d=.34); [balus(s,(q*2.6,zf-.12),(q*(X+pm-.12),zf-.12),P) for q in (-1,1)]; [balus(s,(q*(X+pm-.12),zf-.12),(q*(X+pm-.12),-D/2-pm+.12),P) for q in (-1,1)]
    q=hall(s,b,D,4.6,'llDll',pl=.12,pm=.3,y0=P,wl=RED,wc=(1.05,.98,.92),band=.9,pr=.26,wood=RED,woc=RD,sof=RED,sc=(.9,.75,.7),beam=PAINT,porch=2.1,rise=4.6,oh=2.1,og=2.1,dg=.48,lift=1.15,out=.55,ends=1.0,ridge=.55,step=False,below=0,dw=2.6,rcol=(3.0,1.50,.38),rcap=(2.1,1.25,.5),up=.72,upsp=1.35); sign(s,0,q['T']-1.0,D/2+.22,3.4,1.0,(.10,.16,.30)); s.spot(-3,zf+3); s.spot(2.4,zf+4,np.pi); s.spot(0,zf-1,0,6); s.lamp(0,3.2,D/2-1.4,1.4,2); s.lamp(-6,3.2,D/2-1.4,1.2,2); s.lamp(6,3.2,D/2-1.4,1.2,2)
@model('temple2')
def _(s):                                                                    # 偏殿、小庙
    q=hall(s,[3.,3.6,3.],7.4,3.3,'WDW',pl=.7,pm=.7,wl=RED,wc=(1.05,.98,.92),band=.8,pr=.18,wood=RED,woc=RD,sof=RED,sc=(.9,.75,.7),beam=PAINT,porch=1.5,rise=2.9,oh=1.35,og=1.2,dg=.48,lift=.62,out=.32,ends=.6,ridge=.38,up=.46,upsp=1.15); sign(s,0,q['T']-.75,3.9,2.2,.62,(.10,.16,.30)); lantern(s,-1.7,q['T']-.5,4.2,.3,.55); lantern(s,1.7,q['T']-.5,4.2,.3,.55); s.spot(0,6.6); s.spot(-2.5,6); s.lamp(0,2.6,1.8,1.,2)
@model('tgate')
def _(s):                                                                    # 庙门：黄墙黑瓦，三个门洞
    L=s.l; c=(1.55,1.12,.50); s.bx(-5.6,5.6,-.8,.35,-2.3,2.3,STONE,W1,skip='Y'); s.wall((-5.2,1.7),(5.2,1.7),.35,4.0,LIME,c,[(.9,2.3,0,2.4,'dark'),(4.1,6.3,0,2.9,'dark'),(8.1,9.5,0,2.4,'dark')],t=1.2); s.wall((5.2,-1.7),(-5.2,-1.7),.35,4.0,LIME,c,[(.9,2.3,0,2.4,'dark'),(4.1,6.3,0,2.9,'dark'),(8.1,9.5,0,2.4,'dark')],t=1.2); s.wall((5.2,1.7),(5.2,-1.7),.35,4.0,LIME,c); s.wall((-5.2,-1.7),(-5.2,1.7),.35,4.0,LIME,c); s.roof(6.0,2.7,3.95,5.6,ends=.45,lift=.0,ridge=.36,gable=(LIME,1.7,4.0),gx=5.2,gcol=c,og=.8) if False else s.roof(6.0,2.7,3.75,5.7,ends=.5,ridge=.36,gable=(LIME,1.7,4.0),gx=5.2,gcol=c); steps(s,0,2.3,6.,.35); s.l<2 and sign(s,0,3.55,1.78,2.4,.62,(.10,.16,.30)); s.solid(-5.2,-1.1,-1.7,1.7,0,4); s.solid(1.1,5.2,-1.7,1.7,0,4); s.solid(-1.1,1.1,-1.7,1.7,3.2,4); s.solid(-5.6,5.6,-2.3,2.3,-1,.35); s.spot(2.4,3.2,0,4)
@model('twall')
def _(s): s.bx(-3,3,-1,2.5,-.22,.22,LIME,(1.55,1.12,.50),skip='Y',cv=(0,.35,.85,1)); s.l<2 and s.bx(-3,3,-1,.5,-.28,.28,STONE,W1,skip='Y'); s.at(0,0,0); s.roof(3.02,.55,2.45,2.85,ends=.02,ridge=.16,raft=False,over=.4,th=.07); s.pop(); s.solid(-3,3,-.3,.3,-1,2.6)
@model('pagoda')
def _(s):                                                                    # 七层八角塔
    L=s.l; n=8; y=0.; s.lathe((0,-1.2,0),[(6.6,0),(6.6,2.1),(6.2,2.1)],STONE,W1,n=8,ph=np.pi/8); s.lathe((0,.9,0),[(6.2,0),(0,.01)],STONE,(.9,.9,.88),n=8,ph=np.pi/8); y=.9; R=4.5
    for f in range(7 if L<2 else 7):
        h=4.1-.28*f; ap=R*np.cos(np.pi/n); w=2*R*np.sin(np.pi/n)
        for k in range(n):
            if L==2 and False: continue
            with s.at(0,y,0,TAU*k/n): s.wall((-w/2,ap),(w/2,ap),0,h,LIME,(1.05,1.0,.92),[(w/2-.55,w/2+.55,.25 if k%2==0 else 1.0,h-1.2,'door' if k%2==0 else 'win')] if L<2 else [],frame=RED,fc=RD,t=.25,rows=(.3,.6)); L<2 and (s.bx(-w/2,w/2,h-.42,h-.08,ap,ap+.10,RED,RD,skip='Z',g=0)); L<2 and s.post(w/2,ap*.995,0,h,.14,RED,RD,n=6); L==0 and dou(s,-w*.28,w*.28,ap,h-.35,.20,w*.28)
        r1=R+1.5-.08*f; top=f==6; s.pyr(n,r1,y+h-.35,y+h+(.55 if not top else 2.6),lift=.38,out=.22,r0=(R*.92-.25) if not top else 0.,top=False,ridge=.22,sof=RED,sc=(.9,.75,.7),over=1.3); 
        if L==0:
            for k in range(n): a=TAU*(k+.5)/n; X=(r1+.18)*np.sin(a); Z=(r1+.18)*np.cos(a); s.lathe((X,y+h-.42,Z),[(.10,0),(.08,.14),(.02,.20)],GOLD,W1,n=5)
        y+=h+.35; R-=.34
    s.lathe((0,y+1.55,0),[(.75,0),(.8,.35),(.35,.55),(.55,.8),(.62,1.1),(.4,1.4),(.16,1.6),(.42,1.8),(.16,1.95),(.36,2.15),(.14,2.3),(.30,2.5),(.12,2.65),(.22,2.9),(.05,3.5),(0,4.2)],GOLD,W1,n=(12,8,5)[L]); s.pole(0,0,4.6,0,30); s.solid(-5.2,5.2,-5.2,5.2,-1,.9); s.spot(0,7.6); s.lamp(0,20,0,3,2)
@model('ting')
def _(s):                                                                    # 六角亭
    L=s.l; n=6; R=2.5; s.lathe((0,-1.,0),[(3.3,0),(3.3,1.45),(0,1.46)],STONE,W1,n=6,ph=0); steps(s,0,2.85,1.8,.45); 
    for k in range(n): a=TAU*k/n+np.pi/6; x,z=R*np.sin(a),R*np.cos(a); s.post(x,z,.45,3.35,.13,RED,RD); s.pole(x,z,.15,.45,3.4)
    for k in range(n):
        a=TAU*k/n; w=2*R*np.sin(np.pi/6); ap=R*np.cos(np.pi/6)
        with s.at(0,0,0,a):
            s.bx(-w/2,w/2,2.95,3.25,ap-.07,ap+.07,RED,RD,g=0); L==0 and dou(s,-w*.3,w*.3,ap,3.22,.17,w*.3)
            if k and L<2: s.bx(-w/2,w/2,.86,.95,ap-.32,ap+.05,WOOD,(.9,.6,.5)); s.bx(-w/2,w/2,.45,.86,ap-.05,ap+.0,PLANK,(.8,.5,.42)); L==0 and [s.beam((x,.95,ap+.03),(x,1.3,ap+.28),.04,.04,RED,RD) for x in np.linspace(-w*.42,w*.42,6)]; L==0 and s.beam((-w/2,1.32,ap+.29),(w/2,1.32,ap+.29),.07,.07,RED,RD)
    s.pyr(6,3.75,3.15,5.3,lift=.62,out=.30,over=1.2); s.solid(-2.8,2.8,-2.8,2.8,-1,.45); s.spot(0,-1.5,0,1,.95); s.spot(1.4,.8,-2.,1,.95); s.spot(0,4)
@model('belltow')
def _(s):                                                                    # 钟楼
    L=s.l; [s.wall(a,b,-1,3.6,BRICK,(.95,.96,.97),[(2.0,3.8,1.0,3.6,'dark')] if i==0 else []) for i,(a,b) in enumerate((((-2.9,2.9),(2.9,2.9)),((2.9,2.9),(2.9,-2.9)),((2.9,-2.9),(-2.9,-2.9)),((-2.9,-2.9),(-2.9,2.9))))]; s.bx(-3.3,3.3,3.6,3.85,-3.3,3.3,STONE,W1); [rail(s,a,b,3.85,.95,RED,RD) for a,b in (((-3.1,3.1),(3.1,3.1)),((3.1,3.1),(3.1,-3.1)),((3.1,-3.1),(-3.1,-3.1)),((-3.1,-3.1),(-3.1,3.1)))]
    [s.post(x,z,3.85,6.7,.16,RED,RD) for x in (-2.1,2.1) for z in (-2.1,2.1)]; [s.bx(*q,6.35,6.7,*r,RED,RD) for q,r in (((-2.2,2.2),(-2.2,-2.0)),((-2.2,2.2),(2.0,2.2)),((-2.2,-2.0),(-2.2,2.2)),((2.0,2.2),(-2.2,2.2)))]; s.lathe((0,4.5,0),[(.72,0),(.66,.15),(.60,.7),(.50,1.15),(.28,1.38),(0,1.42)],GOLD,(.55,.62,.42),n=(14,8,6)[L]); L<2 and s.beam((-2.1,6.1,0),(2.1,6.1,0),.16,.2,WOOD,DK); L<2 and s.beam((1.0,5.0,0),(2.7,5.0,0),.16,.16,WOOD,W1)
    s.roof(3.5,3.5,6.55,8.9,rl=1.1,dg=.36,lift=.7,out=.35,ends=.5,ridge=.32,sof=RED,sc=(.9,.75,.7),over=1.3); s.solid(-3.,3.,-3.,3.,-1,3.85); s.spot(0,4.4)
@model('shrine')
def _(s):                                                                    # 路边土地庙
    L=s.l; s.bx(-1.1,1.1,-.6,.4,-.9,1.1,STONE,W1,skip='Y'); s.wall((-.75,.55),(.75,.55),.4,1.65,BRICK,GY,[(.35,1.15,.1,1.0,'dark')],t=.4,rows=None); s.wall((.75,.55),(.75,-.65),.4,1.65,BRICK,GY,rows=None); s.wall((-.75,-.65),(-.75,.55),.4,1.65,BRICK,GY,rows=None); s.wall((.75,-.65),(-.75,-.65),.4,1.65,BRICK,GY,rows=None); s.roof(1.05,.98,1.58,2.25,ends=.10,ridge=.10,over=.4,raft=False,th=.07,gable=(BRICK,.6,1.65),gx=.75,gcol=GY)
    if L<2: s.lathe((0,.5,.28),[(.20,0),(.22,.2),(.17,.42),(.09,.52),(.13,.62),(.12,.74),(0,.80)],STONE,(1.15,.9,.7),n=8); s.quad((-.36,1.28,.57),(.36,1.28,.57),(.36,1.5,.57),(-.36,1.5,.57),FELT,(1.4,.15,.1),fl=1); s.lathe((0,.4,.85),[(.10,0),(.17,.05),(.18,.18),(.14,.2),(.13,.15),(0,.15)],STONE,(.6,.55,.5),n=8); [s.beam((x,.55,.85),(x*1.3,.92,.86),.012,.012,WOOD,(1.6,.3,.2)) for x in (-.05,0,.05)]
    s.solid(-.8,.8,-.7,.6,0,1.7); s.solid(-1.1,1.1,-.9,1.1,-1,.4); s.lamp(0,.95,.8,.3,3); s.spot(0,2.3,np.pi,6)
@model('censer')
def _(s): c=(.42,.50,.38); n=(14,9,6)[s.l]; s.lathe((0,.72,0),[(.35,0),(.62,.12),(.78,.45),(.72,.72),(.82,.80),(.82,.88),(.66,.86),(.62,.70),(0,.70)],GOLD,c,n=n); [s.tube([(np.sin(a)*.55,.85,np.cos(a)*.55),(np.sin(a)*.72,.5,np.cos(a)*.72),(np.sin(a)*.66,0,np.cos(a)*.66)],[.14,.10,.13],GOLD,c,n=6) for a in np.arange(3)*TAU/3]; s.l<2 and [s.tube([(x*.75,1.45,0),(x*.98,1.62,0),(x*.95,1.95,0),(x*.80,1.92,0)],.06,GOLD,c,n=5) for x in (-1,1)]; s.l==0 and [s.beam((x,1.4,z),(x*1.2,1.95,z*1.2),.018,.018,WOOD,(1.6,.3,.2)) for x,z in ((-.1,0),(.05,.1),(.12,-.08),(-.02,-.14),(0.,.0))]; s.pole(0,0,.8,0,1.6); s.lamp(0,1.9,0,.4,3); s.spot(0,2.2,np.pi,6)
@model('stele')
def _(s):                                                                    # 驮碑的石龟
    L=s.l; s.bx(-.62,.62,.62,3.1,-.16,.16,RAW,(.95,.95,.92),skip='Y',g=1); s.lathe((0,3.1,0),[(.60,0),(.62,.35),(.45,.72),(0,.85)],RAW,(.9,.9,.88),n=(10,6,5)[L]) if False else [s.poly([(x,y,q*.20) for x,y in ((-.70,3.05),(.70,3.05),(.74,3.45),(.52,3.80),(0,3.92),(-.52,3.80),(-.74,3.45))][::q],(0,0,q),RAW,(.92,.92,.9)) for q in (1,-1)]; P_=[(.70,3.05),(.74,3.45),(.52,3.80),(0,3.92),(-.52,3.80),(-.74,3.45),(-.70,3.05)]; [s.quad((*P_[i],.2),(*P_[i],-.2),(*P_[i+1],-.2),(*P_[i+1],.2),RAW,(.92,.92,.9)) for i in range(6)]; s.lathe((0,-.3,0),[(1.05,0),(1.15,.45),(1.0,.75),(.62,.98),(0,1.05)],RAW,(.85,.86,.84),n=(12,8,6)[L]); s.tube([(0,.35,.9),(0,.62,1.35),(0,.78,1.72)],[.26,.23,.20],RAW,(.85,.86,.84),n=7)
    if L<2: [s.tube([(x*.8,.25,z),(x*1.15,-.1,z*1.25)],[.22,.18],RAW,(.85,.86,.84),n=6) for x in (-1,1) for z in (-.55,.55)]; [s.quad((x-.05,1.1,.165),(x+.03,1.1,.165),(x+.03,2.8,.165),(x-.05,2.8,.165),RAW,(.45,.45,.44)) for x in np.linspace(-.42,.42,6)]
    s.solid(-.65,.65,-.2,.2,0,3.7); s.pole(0,0,1.1,0,.7); s.spot(0,2.6,np.pi)
@model('slamp')
def _(s): c=(.95,.94,.9); n=(8,6,4)[s.l]; s.lathe((0,-.2,0),[(.36,0),(.36,.32),(.16,.40),(.14,1.10),(.30,1.22),(.30,1.30)],RAW,c,n=n); s.lathe((0,1.10,0),[(.19,0),(.19,.34)],FELT,(1.5,1.1,.6),n=n,fl=3); s.l<2 and [s.beam((np.sin(a)*.22,1.1,np.cos(a)*.22),(np.sin(a)*.22,1.45,np.cos(a)*.22),.07,.07,RAW,c) for a in np.arange(4)*TAU/4+.785]; s.lathe((0,1.42,0),[(.46,0),(.40,.08),(.12,.32),(.09,.42),(.12,.50),(0,.60)],RAW,c,n=n); s.lathe((0,1.42,0),[(.1,0),(.46,.0)],RAW,(.5,.5,.48),n=n); s.pole(0,0,.32,0,1.9); s.lamp(0,1.28,0,.25,1)
# ======================== 院墙、桥、水边 ========================
@model('ywall')
def _(s): s.bx(-2,2,-1.2,2.1,-.16,.16,LIME,skip='Y',cv=(0,.35,.85,1)); s.l<2 and s.bx(-2,2,-1.2,.5,-.21,.21,BRICK,GY,skip='Y'); s.roof(2.0,.42,2.02,2.36,ends=0,ridge=.12,raft=False,over=.3,th=.06); s.solid(-2,2,-.2,.2,-1,2.2)
@model('ywall3')
def _(s): s.bx(-6,6,-1.4,2.1,-.16,.16,LIME,skip='Y',cv=(0,.35,.85,1)); s.l<2 and s.bx(-6,6,-1.4,.5,-.21,.21,BRICK,GY,skip='Y'); s.roof(6.0,.42,2.02,2.36,ends=0,ridge=.12,raft=False,over=.3,th=.06); s.solid(-6,6,-.2,.2,-1,2.2)
@model('ygate')
def _(s):                                                                    # 院门
    L=s.l; s.bx(-1.9,1.9,-1,.18,-.9,.9,STONE,W1,skip='Y'); [s.bx(x-.28,x+.28,.18,2.75,-.55,.55,BRICK,GY,skip='Y') for x in (-1.45,1.45)]; s.roof(2.15,1.15,2.68,3.6,ends=.3,ridge=.22,over=.5,gable=(BRICK,.55,2.75),gx=1.73,gcol=GY); L<2 and s.bx(-1.2,1.2,2.45,2.75,-.12,.12,WOOD,DK)
    for q in (-1,1):
        with s.at(q*1.17,.18,-.1,q*1.25): e=lambda x: x if q<0 else -x; x0,x1=sorted((0,-q*1.12)); s.quad((x0,0,.03),(x1,0,.03),(x1,2.25,.03),(x0,2.25,.03),DOOR,(1.1,.8,.72),uv=(0,0,.495,1)); s.quad((x1,0,-.03),(x0,0,-.03),(x0,2.25,-.03),(x1,2.25,-.03),DOOR,(1.1,.8,.72),uv=(0,0,.495,1)); L<2 and s.bx((x0 if q>0 else x1)-.01,(x0 if q>0 else x1)+.01,0,2.25,-.03,.03,WOOD,DK)
    couplet(s,-1.45,.7,.56,1.6,.2); couplet(s,1.45,.7,.56,1.6,.2); lantern(s,-.95,2.5,.75,.2,.38); lantern(s,.95,2.5,.75,.2,.38); [s.solid(x-.3,x+.3,-.55,.55,0,2.75) for x in (-1.45,1.45)]; s.solid(-1.9,1.9,-.9,.9,-1,.18); s.solid(-1.2,1.2,-.4,.4,2.45,3)
@model('yard')
def _(s):                                                                    # 一户的院墙：宽十二米、深十六米，院门在前头
    for x,z,a,k in ((0,-7.8,np.pi,'ywall3'),(-5.84,-1.8,-np.pi/2,'ywall3'),(5.84,-1.8,np.pi/2,'ywall3'),(-5.84,6.0,-np.pi/2,'ywall'),(5.84,6.0,np.pi/2,'ywall'),(-3.9,7.8,0,'ywall'),(3.9,7.8,0,'ywall'),(0,7.8,0,'ygate')):
        with s.at(x,0,z,a): MD[k][0](s)
    s.quad((-1.1,.06,6.9),(1.1,.06,6.9),(1.1,.06,.6),(-1.1,.06,.6),BRICK,GY)
@model('vgate')
def _(s):                                                                    # 村口的木牌楼
    L=s.l; [s.post(x,0,-.5,4.6,.17,WOOD,DK) for x in (-2.4,2.4)]; [s.bx(x-.35,x+.35,-.5,.45,-.5,.5,RAW,W1,skip='Y') for x in (-2.4,2.4)]; s.bx(-2.9,2.9,3.35,3.62,-.10,.10,WOOD,DK); s.bx(-2.6,2.6,4.1,4.32,-.10,.10,WOOD,DK); L<2 and [s.bx(x-.05,x+.05,3.6,4.12,-.05,.05,WOOD,DK) for x in (-1.6,-1.1,1.1,1.6)]; sign(s,0,3.86,.10,1.9,.46,(.25,.15,.10),gold=False); sign(s,0,3.86,-.10,1.9,.46,(.25,.15,.10),yaw=np.pi,gold=False); s.thatch(3.1,.85,4.35,5.05,sd=9,over=.6,th=.22); [s.beam((x,3.0,0),(x*.72,3.38,0),.09,.09,WOOD,DK) for x in (-2.4,2.4)] if L<2 else None; lantern(s,-1.7,3.3,0); lantern(s,1.7,3.3,0); [s.pole(x,0,.32,0,4.5) for x in (-2.4,2.4)]
def sbridge(s,w,seg=8.):                                                     # 石桥一段：一个墩、一段板、两边栏板
    L=s.l; h=.75; s.bx(-w/2-.25,w/2+.25,-h,0,-seg/2,seg/2,STONE,W1,skip='zZ'); s.bx(-w/2-.05,w/2+.05,-14,-h,-.75,.75,STONE,(.85,.85,.84),skip='yY',cv=np.linspace(0,1,3)); L<2 and [s.poly([(q*(w/2+.05),y,-.75),(q*(w/2+1.1),y,0),(q*(w/2+.05),y,.75)][::q if y>-2 else -q],(0,1,0),STONE,(.9,.9,.88)) for q in (-1,1) for y in (-1.6,)]
    for q in (-1,1): s.quad(*[(q*(w/2+.05),-14,.75),(q*(w/2+1.1),-14,0),(q*(w/2+1.1),-1.6,0),(q*(w/2+.05),-1.6,.75)][::q],STONE,(.85,.85,.84)); s.quad(*[(q*(w/2+1.1),-14,0),(q*(w/2+.05),-14,-.75),(q*(w/2+.05),-1.6,-.75),(q*(w/2+1.1),-1.6,0)][::q],STONE,(.85,.85,.84)); L<2 and s.bx(-w/2-.15,w/2+.15,-h-.35,-h,-1.1,1.1,STONE,(.9,.9,.88),skip='y')
    [balus(s,(q*(w/2+.10),-seg/2),(q*(w/2+.10),seg/2),0,.85,sp=2.) for q in (-1,1)]; s.solid(-w/2-.25,w/2+.25,-seg/2,seg/2,-h,0); [s.solid(q*(w/2+.10)-.1,q*(w/2+.10)+.1,-seg/2,seg/2,0,1.) for q in (-1,1)]
@model('sbr5')
def _(s): sbridge(s,5.4)
@model('sbr3')
def _(s): sbridge(s,3.4)
@model('wbr')
def _(s):                                                                    # 木桥一段
    L=s.l; w=2.7; seg=6.; r=np.random.default_rng(4); n=(20,8,1)[L]
    for i in range(n): z=-3+(i+.5)*6/n; j=r.uniform(-.06,.06) if L==0 else 0; s.bx(-w/2+j,w/2+j,-.10,r.uniform(-.012,.012) if L==0 else 0,z-3/n+.012*(L==0),z+3/n-.012*(L==0),PLANK,np.array(W1)*r.uniform(.8,1.12),g=0,skip='Y')
    [s.beam((x,-.24,-3),(x,-.24,3),.2,.26,WOOD,DK) for x in (-.95,.95)]; [s.tube([(x*1.18,-12,z),(x,1.02 if z==0 else -.3,z)],[.15,.12],WOOD,DK,n=(7,5,4)[L]) for x in (-w/2,w/2) for z in (0,)]; s.beam((-w/2-.2,-.45,0),(w/2+.2,-.45,0),.2,.24,WOOD,DK)
    if L<2: [s.beam((x*1.05,-2.6,0),(-x*.95,-.6,0),.09,.09,WOOD,DK) for x in (-w/2,w/2)]; [s.beam((x,.95,-3),(x,.95,3),.075,.075,WOOD,W1) for x in (-w/2,w/2)]; [s.beam((x,.5,-3),(x,.5,3),.05,.05,WOOD,W1) for x in (-w/2,w/2)]; [s.post(x,z,-.1,1.0,.055,WOOD,DK) for x in (-w/2,w/2) for z in (-2,2)]
    s.solid(-w/2,w/2,-3,3,-.4,0); [s.solid(x-.06,x+.06,-3,3,0,1.) for x in (-w/2,w/2)]
@model('jetty')
def _(s):                                                                    # 栈桥一段六米，朝 +z 伸进水里
    L=s.l; r=np.random.default_rng(6); n=(18,7,1)[L]
    for i in range(n): z=(i+.5)*6/n; j=r.uniform(-.1,.1) if L==0 else 0; s.bx(-1.05+j,1.05+j,-.09,r.uniform(-.015,.015) if L==0 else 0,z-3/n+.015*(L==0),z+3/n-.015*(L==0),PLANK,np.array((.92,.92,.9))*r.uniform(.75,1.1),g=0,skip='Y')
    [s.beam((x,-.2,0),(x,-.2,6),.14,.2,WOOD,DK) for x in (-.8,.8)]; [s.tube([(x*1.05,-7,z),(x,.55 if (z>3)==(x>0) else -.05,z)],[.12,.10],WOOD,DK,n=(7,5,4)[L]) for x in (-1.02,1.02) for z in (1.2,4.8)]; L==0 and [s.tube([(1.02,.35,4.8),(1.1,.1,5.1),(1.02,-.05,5.4)],.025,STRAW,(.75,.65,.5),n=4)]; s.solid(-1.05,1.05,0,6,-.4,0)
def hull(s,L_,W,H,D,col=(.62,.55,.48),fl=0,sheer=.5,n0=10):                      # 船壳：两头翘
    L=s.l; n=(n0,6,4)[L]; k=(6,4,2)[L]
    def f(sg,inn): 
        def g(u,v):
            t=u*2-1; w=W/2*np.sqrt(np.clip(1-np.abs(t)**3,0,1))*.98+.05; a=v*np.pi/2; y=-D+(H+D)*np.sin(a*.98)**1.5+(sheer*np.abs(t)**3)*(.35+.65*v); x=sg*w*np.sin(a)**.62*(1-.05*inn); return np.stack([x,y+.05*inn,t*L_/2*(.80+.20*v)*(1-.03*inn)],1)
        return g
    for sg in (1,-1):
        for inn in (0,1): 
            fn=f(sg,inn); us=np.linspace(0,1,n+1); vs=np.linspace(0,1,k+1); u,v=(q.ravel() for q in np.meshgrid(us,vs,indexing='ij')); p=fn(u,v); e=1e-2; a=fn(np.minimum(u+e,1),v)-fn(np.maximum(u-e,0),v); b=fn(u,np.minimum(v+e,1))-fn(u,np.maximum(v-e,0)); N_=nz(np.cross(a,b)); c=np.stack([p[:,0]*0+sg,p[:,1]*0-.4,p[:,2]*.0],1); N_*=np.sign((N_*c).sum(1))[:,None]*(1 if not inn else -1); i=(np.arange(n)[:,None]*(k+1)+np.arange(k)).ravel(); s.add(p,N_,np.stack([p[:,2]/2,p[:,1]/2],1)[:,::-1] if False else np.stack([v*1.2,p[:,2]/2],1),PLANK,np.array(col)*(1 if not inn else .7),np.vstack([np.stack([i,i+k+1,i+k+2],1),np.stack([i,i+k+2,i+1],1)]))
        t=np.linspace(0,1,n+1); e=f(sg,0)(t,np.ones(n+1)); s.l<2 and s.tube(e,.05,WOOD,DK,n=5)
@model('boat1')
def _(s):                                                                    # 乌篷船
    hull(s,6.4,1.7,.42,.38); L=s.l; s.bx(-.62,.62,.02,.08,-2.2,2.2,PLANK,(.75,.68,.6)); f=lambda u,v: np.stack([np.cos(u*np.pi)*.80,.35+np.sin(u*np.pi)*1.15,(v*2-1)*1.25],1); s.grid(f,(8,5,3)[L],1,STRAW,(.32,.30,.27),lambda u,v,p: np.stack([u*1.3,v*1.2],1)); s.grid(lambda u,v:f(u,v)*V(.95,.97,1),(6,4,3)[L],1,STRAW,(.30,.27,.22),flip=True); L<2 and [s.tube(f(np.linspace(0,1,8),np.full(8,v))*V(1.02,1.02,1),.035,WOOD,DK,n=4) for v in (0,.5,1)]; L<2 and s.tube([(.7,.7,-2.6),(1.2,.1,-4.4)],[.03,.05],WOOD,W1,n=5); lantern(s,0,1.4,1.35,.15,.28); s.solid(-.8,.8,-2.8,2.8,-.5,.1); s.spot(0,-2.2,0,5,.08)
@model('boat2')
def _(s):                                                                    # 出海的帆船
    L=s.l; hull(s,15.,4.2,1.5,1.1,sheer=1.5,n0=14,col=(.60,.44,.34)); s.bx(-1.75,1.75,.85,.95,-5.6,5.6,PLANK,(.8,.74,.66)); s.bx(-1.5,1.5,.95,2.35,-6.0,-3.4,PLANK,(.75,.6,.5)); s.bx(-1.7,1.7,2.35,2.45,-6.3,-3.1,PLANK,(.7,.62,.55)); rail(s,(-1.7,-3.1),(1.7,-3.1),2.45,.7); s.l<2 and s.quad((-.45,1.0,-3.38),(.45,1.0,-3.38),(.45,2.2,-3.38),(-.45,2.2,-3.38),DOOR,W1,uv=(0,0,.495,1))
    for z,h,w,c in ((1.2,9.6,4.6,(1.05,.52,.30)),(4.6,6.8,3.2,(1.1,.62,.36))):
        s.tube([(0,.9,z),(0,h+1.2,z)],[.15,.08],WOOD,DK,n=(8,6,4)[L]); n=(7,4,2)[L]; fr=lambda sg: (lambda u,v: np.stack([-.9+(w+.35*np.sin(v*np.pi)*w*.4)*u*(1-.18*v),1.9+(h-1.4)*v+.55*u*v,z+.12*sg+.38*np.sin(u*np.pi)+.05*np.sin(v*n*np.pi*2)*(L==0)],1))
        for sg in (1,-1): fn=fr(sg*.2); us=np.linspace(0,1,(6,4,2)[L]); vs=np.linspace(0,1,n*(4 if L==0 else 1)+1); u,v=(q.ravel() for q in np.meshgrid(us,vs,indexing='ij')); p=fn(u,v); k=len(vs); i=(np.arange(len(us)-1)[:,None]*k+np.arange(k-1)).ravel(); s.add(p,np.stack([.4*np.cos(u*np.pi)*-sg,0*u,0*u+sg],1),np.stack([u*w/2,v*h/2],1),FELT,c if sg>0 else np.array(c)*.8,np.vstack([np.stack([i,i+k,i+k+1],1),np.stack([i,i+k+1,i+1],1)]))
        if L<2: [s.tube(fr(.4)(np.linspace(0,1,5),np.full(5,v)),.035,WOOD,W1,n=4) for v in np.linspace(0,1,n+1)]
    s.solid(-1.75,1.75,-5.6,5.6,-1,.95); s.solid(-1.5,1.5,-6.,-3.4,.9,2.45); s.pole(0,1.2,.2,0,10); s.spot(.8,3.,0,0,.95); lantern(s,0,3.6,-6.2,.22,.42)
@model('mill')
def _(s):                                                                    # 水磨房
    q=hall(s,[3.2,3.2],4.6,2.8,'wd',pl=.5,pm=.35,ply=RUBBLE,wl=RUBBLE,wc=(1.05,1.02,.96),rf='straw',rise=2.2,oh=.75,og=.6,win=(.5,.7),pr=.09,below=2.5); L=s.l; R_=2.3; n=(20,12,8)[L]; x=-4.35; y=.55
    for z in (x-.42,x+.42): t=np.linspace(0,TAU,n+1); s.tube(np.stack([np.full(n+1,z),y+np.sin(t)*R_,np.cos(t)*R_],1),.07,WOOD,DK,n=4,cap=False)
    s.tube([(x-.7,y,0),(-3.1,y,0)],.16,WOOD,DK,n=7)
    if L<2:
        for a in np.arange(n if L==0 else 12)*TAU/(n if L==0 else 12): c,d=np.cos(a),np.sin(a); s.box((x,y+d*(R_-.02),c*(R_-.02)),(.40,.03,.24),PLANK,W1,R=np.stack([V(1,0,0),V(0,-c,d)*-1,V(0,d,c)],1))
        for a in np.arange(8)*TAU/8: [s.beam((z,y,0),(z,y+np.sin(a)*R_,np.cos(a)*R_),.07,.07,WOOD,W1) for z in (x-.42,x+.42)]
    s.solid(x-.6,x+.6,-2.4,2.4,-1.8,2.9); s.spot(1.6,3.6)
@model('spring')
def _(s):                                                                    # 泉眼：石头砌的池子，竹筒引水
    L=s.l; [s.bx(*q,-.6,.48,*r,RAW,W1,skip='Y') for q,r in (((-1.5,1.5),(-1.0,-.75)),((-1.5,1.5),(.75,1.0)),((-1.5,-1.25),(-.75,.75)),((1.25,1.5),(-.75,.75)))]; s.quad((-1.25,.34,.75),(1.25,.34,.75),(1.25,.34,-.75),(-1.25,.34,-.75),GOLD,(.10,.16,.19)); s.lathe((0,-.4,-1.55),[(.9,0),(1.0,.7),(.75,1.25),(.3,1.6),(0,1.68)],RUBBLE,W1,n=(11,7,5)[L]); L<2 and s.tube([(0,1.0,-1.1),(0,.86,-.15)],.06,WOOD,(.9,1.0,.6),n=6); L<2 and s.tube([(0,.84,-.16),(0,.62,-.10),(0,.34,-.08)],[.03,.035,.05],GOLD,(.35,.45,.5),n=5); s.l==0 and s.lathe((1.05,.48,.9),[(.10,0),(.15,.10),(.14,.09),(0,.04)],PLANK,W1,n=8); s.solid(-1.5,1.5,-1.,1.,-1,.48); s.pole(0,-1.5,.85,0,1.4); s.spot(0,1.7,np.pi,3); s.spot(-1.9,.3,1.6)
@model('table')
def _(s):                                                                    # 露天的方桌长凳
    L=s.l; s.bx(-.5,.5,.72,.78,-.5,.5,PLANK,(.8,.7,.62)); [s.beam((x,.72,z),(x,0,z),.07,.07,WOOD,DK) for x in (-.42,.42) for z in (-.42,.42)]; [bench(s,x,z,a) for x,z,a in ((0,.85,0),(0,-.85,0),(.85,0,np.pi/2),(-.85,0,np.pi/2))]
    if L==0: s.lathe((.05,.78,.0),[(.09,0),(.12,.06),(.10,.14),(.04,.17),(.05,.20),(0,.21)],MUD,(.55,.4,.35),n=9); s.tube([(.15,.85,0),(.24,.93,0)],.018,MUD,(.55,.4,.35),n=5); [s.lathe((x,.78,z),[(.03,0),(.05,.06),(.045,.055),(0,.03)],LIME,(1,1,.95),n=8) for x,z in ((-.28,.2),(.3,.26),(-.15,-.3))]
    s.solid(-.55,.55,-.55,.55,0,.78); s.spot(0,.88,np.pi,1); s.spot(-.88,0,np.pi/2,1); s.spot(.88,0,-np.pi/2,1)
@model('stage')
def _(s):                                                                    # 戏台
    L=s.l; s.bx(-5.2,5.2,-1,1.5,-3.8,4.0,STONE,W1,skip='Y'); s.solid(-5.2,5.2,-3.8,4.,-1,1.5); s.bx(-5.,5.,1.5,1.58,-3.6,3.8,PLANK,(.85,.72,.62),skip='Y'); s.wall((-4.4,-1.2),(4.4,-1.2),1.58,5.2,RED,RD,[(.6,1.9,0,2.3,'dark'),(6.9,8.2,0,2.3,'dark'),(2.6,6.2,.7,2.9,'win')],frame=RED,fc=RD); s.wall((4.4,-3.4),(-4.4,-3.4),1.58,5.2,LIME,W1); s.wall((4.4,-1.2),(4.4,-3.4),1.58,5.2,LIME,W1); s.wall((-4.4,-3.4),(-4.4,-1.2),1.58,5.2,LIME,W1); [s.post(x,z,1.58,5.2,.17,RED,RD) for x in (-4.4,-2.2,2.2,4.4) for z in (3.4,)]; s.bx(-4.6,4.6,4.78,5.2,3.28,3.52,PAINT,W1,g=0); [s.bx(x-.1,x+.1,4.85,5.2,-1.2,3.4,RED,RD) for x in (-4.4,4.4)]
    s.bx(-4.5,4.5,5.2,5.62,-3.5,3.5,RED,(.85,.85,.85),skip='yY'); dou(s,-4.5,4.5,3.5,5.2,.24,1.1); [dou(s,-3.5,3.5,4.5,5.2,.24,1.2,yaw=a) for a in (np.pi/2,-np.pi/2)]; s.roof(5.9,4.9,5.02,8.4,rl=3.9,dg=.45,lift=.8,out=.4,ends=.65,ridge=.38,sof=RED,sc=(.9,.75,.7),over=1.4); [rail(s,(q*4.4,3.4),(q*4.4,-1.2),1.58,.7,RED,RD) for q in (-1,1)]; sign(s,0,4.5,3.62,2.6,.62,(.10,.16,.30)); [lantern(s,x,4.7,3.75,.28,.5) for x in (-3.3,-1.8,1.8,3.3)]; steps(s,-6.0,-1.,1.2,1.5) if False else None; s.solid(-4.4,4.4,-3.4,-1.2,1.5,5.2); s.spot(0,1,0,7,1.58); s.spot(-2.,.6,.5,7,1.58); [s.spot(x,z,np.pi) for x,z in ((-3,7.5),(-1.2,8.2),(.6,7.4),(2.4,8.),(3.6,7.1),(-.4,9.6),(1.8,9.8))]
@model('grave')
def _(s): c=(.62,.55,.44); s.lathe((0,-.3,-.6),[(1.25,0),(1.15,.55),(.80,.98),(.35,1.2),(0,1.26)],MUD,c,n=(12,8,5)[s.l]); s.bx(-.32,.32,-.3,1.05,.62,.76,RAW,(.9,.9,.88),skip='Y'); s.l<2 and (s.bx(-.55,.55,-.3,.10,.55,1.15,RAW,(.85,.85,.82),skip='Y'),s.lathe((0,.1,.98),[(.10,0),(.16,.1),(.13,.12),(0,.06)],STONE,(.6,.55,.5),n=7)); s.l==0 and [s.quad((x-.04,.35,.762),(x+.02,.35,.762),(x+.02,.9,.762),(x-.04,.9,.762),RAW,(.35,.35,.34)) for x in (-.14,.02,.17)]; s.solid(-.35,.35,.6,.78,0,1.05); s.pole(0,-.6,.95,0,.8); s.spot(0,2.,np.pi,6)
@model('milest')
def _(s): s.bx(-.22,.22,-.4,.95,-.11,.11,RAW,(.95,.95,.9),skip='Y'); s.l<2 and s.bx(-.24,.24,.92,1.02,-.13,.13,RAW,(.9,.9,.88)); s.l==0 and [s.quad((-.09,y,.112),(.09,y,.112),(.09,y+.13,.112),(-.09,y+.13,.112),RAW,(.5,.12,.08)) for y in (.30,.50,.70)]; s.pole(0,0,.22,0,1)
@model('signp')
def _(s): 
    s.tube([(0,-.4,0),(.03,2.3,0)],[.075,.06],WOOD,DK,n=(7,5,4)[s.l])
    for y,a,w in ((2.0,.5,.95),(1.68,-2.2,.8),(1.36,1.7,.7)):
        with s.at(0,y,0,a): s.poly([(-.12,-.12,.07),(w-.15,-.12,.07),(w+.05,0,.07),(w-.15,.12,.07),(-.12,.12,.07)],(0,0,1),PLANK,(1.05,.95,.85)); s.poly([(-.12,-.12,.03),(w-.15,-.12,.03),(w+.05,0,.03),(w-.15,.12,.03),(-.12,.12,.03)][::-1],(0,0,-1),PLANK,(.8,.75,.68)); s.l==0 and [s.quad((x,-.05,.072),(x+.09,-.05,.072),(x+.09,.05,.072),(x,.05,.072),PLANK,(.12,.09,.07)) for x in (.12,.28,.44)]
    s.pole(0,0,.1,0,2.2)
# ======================== 东洲：海边 ========================
def fish(s,x,y,z,k=1.,col=(.75,.76,.78)): s.l==0 and s.lathe((x,y-.34*k,z),[(.0,0),(.05*k,.10*k),(.035*k,.27*k),(.055*k,.34*k),(0,.345*k)],RAW,col,n=5)
@model('weed1')
def _(s):                                                                    # 海草房
    q=hall(s,[2.8,3.0,2.8],4.6,2.2,'wdw',pl=.2,pm=.3,ply=RUBBLE,wl=RUBBLE,wc=(1.15,1.10,1.02),rf='weed',rise=2.7,oh=.55,og=.35,win=(.45,.65),wsill=.95,dw=1.05,dh=1.85,pr=0,sd=3); jar(s,-3.4,2.9,.33,.6); basket(s,-2.6,2.85,.32,.36,fill=(.7,.75,.78)); s.l<2 and (s.beam((1.6,1.95,2.75),(4.1,1.95,2.75),.05,.05,WOOD,DK),[s.beam((x,0,2.75),(x,1.95,2.75),.06,.06,WOOD,DK) for x in (1.6,4.1)]); [fish(s,x,1.93,2.75) for x in np.linspace(1.75,3.95,10)]; s.spot(-2.6,3.4,0,1); s.spot(1.0,3.5)
@model('weed2')
def _(s): q=hall(s,[2.7,2.7],4.2,2.1,'dw',pl=.2,pm=.3,ply=RUBBLE,wl=RUBBLE,wc=(1.12,1.10,1.05),rf='weed',rise=2.5,oh=.5,og=.35,win=(.42,.6),wsill=.95,dw=1.0,dh=1.8,pr=0,sd=8,rcol=(.92,.95,.95)); s.l<2 and s.grid(lambda u,v: np.stack([.3+2.3*u,1.95-1.25*v+.0*u,2.18+.05*np.sin(u*9)],1)-np.stack([0*u,.28*np.sin(u*np.pi)*(1-v)*0,0*u],1),6,3,FELT,(.24,.30,.28),fl=1); jar(s,2.2,2.6,.3,.55); s.spot(-1,3.2); s.spot(1.4,3.,0,1)
@model('stilt')
def _(s):                                                                    # 水边高脚屋
    L=s.l; y=1.9; [s.tube([(x*1.03,-6,z*1.03),(x,y,z)],[.13,.11],WOOD,DK,n=(7,5,4)[L]) for x in (-3.,0,3.) for z in (-2.4,0,2.2,4.0)]; s.bx(-3.5,3.5,y,y+.12,-2.8,4.4,PLANK,(.95,.92,.88)); L<2 and [s.beam((-3.5,y-.1,z),(3.5,y-.1,z),.14,.18,WOOD,DK) for z in (-2.4,0,2.2,4.)]
    q=hall(s,[2.9,2.9],4.6,2.15,'dw',pl=0,y0=y+.12,base=False,step=False,wl=PLANK,wc=(.95,.9,.82),rf='straw',rise=1.9,oh=.9,og=.65,win=(.5,.65),wsill=.8,dw=1.,dh=1.85,pr=.08,sd=11); [rail(s,a,b,y+.12,.9) for a,b in (((-3.4,4.3),(1.2,4.3)),((-3.4,2.4),(-3.4,4.3)),((3.4,2.4),(3.4,4.3)))]; steps(s,2.3,4.4,1.5,y+.12,d=.3,ly=PLANK,side=False); s.solid(-3.5,3.5,-2.8,4.4,y-.2,y+.12)
    if L<2: s.beam((-3.2,y+2.,3.9),(.9,y+2.,3.9),.05,.05,WOOD,DK); [s.beam((x,y+.1,3.9),(x,y+2.,3.9),.055,.055,WOOD,DK) for x in (-3.2,.9)]; [fish(s,x,y+1.98,3.9,1.1) for x in np.linspace(-3.,.7,14)]
    s.spot(-1.5,3.4,0,1,y+.12); s.spot(1.5,3.,0,0,y+.12)
@model('nets')
def _(s):                                                                    # 晾着的渔网
    L=s.l; [s.tube([(x,-.4,0),(x,2.3,0)],[.06,.045],WOOD,DK,n=5) for x in (-3.2,-1.1,1.1,3.2)]
    for x0,x1 in ((-3.2,-1.1),(-1.1,1.1),(1.1,3.2)):
        f=lambda u,v: np.stack([x0+(x1-x0)*u,2.2-.35*np.sin(u*np.pi)-(1.55-.2*np.sin(u*9))*v,.10*np.sin(u*7+v*3)+.25*v],1); s.grid(f,(6,3,1)[L],(3,2,1)[L],FELT,(.20,.25,.24),fl=1); s.grid(f,(6,3,1)[L],(3,2,1)[L],FELT,(.17,.21,.20),flip=True,fl=1); L==0 and [s.lathe(f(np.array([u]),np.array([.98]))[0],[(0,0),(.06,.05),(.06,.09),(0,.13)],PLANK,(1.4,1.1,.6),n=6) for u in np.linspace(.08,.92,5)]
    s.solid(-3.2,3.2,-.08,.3,0,2.2); s.spot(-2,1.3,np.pi); s.spot(1.4,1.4,np.pi,1)
@model('fishr')
def _(s): L=s.l; [s.beam((x,-.2,z),(x*.97,1.7,z*.3),.055,.055,WOOD,DK) for x in (-1.8,1.8) for z in (-.5,.5)]; [s.beam((-1.9,y,z),(1.9,y,z),.045,.045,WOOD,W1) for y,z in ((1.68,0),(1.15,.28),(1.15,-.28))]; [fish(s,x,1.66,0,1.1,(.78,.74,.66)) for x in np.linspace(-1.6,1.6,14)]; [fish(s,x,1.13,z,1.,(.74,.75,.76)) for x in np.linspace(-1.6,1.6,14) for z in (-.28,.28)]; L==1 and s.quad((-1.6,1.3,0),(1.6,1.3,0),(1.6,1.64,0),(-1.6,1.64,0),RAW,(.5,.5,.5)); s.solid(-1.9,1.9,-.5,.5,0,1.6)
@model('beacon')
def _(s):                                                                    # 海边石塔，顶上长年点火
    L=s.l; s.lathe((0,-1.5,0),[(3.6,0),(3.3,3.),(2.7,8.),(2.35,12.5),(2.9,12.9),(2.9,13.3)],RUBBLE,(1.1,1.06,1.0),n=(18,10,7)[L]); s.lathe((0,11.8,0),[(2.9,0),(0,.01)],STONE,W1,n=(14,9,6)[L]); s.wall((-.7,3.28),(.7,3.28),0,2.2,WOOD,(.1,.09,.08),rows=None); L<2 and [s.bx(np.sin(a)*2.72-.32,np.sin(a)*2.72+.32,11.8,12.7,np.cos(a)*2.72-.32,np.cos(a)*2.72+.32,RUBBLE,(1.05,1.02,.98)) for a in np.arange(9)*TAU/9]; s.lathe((0,11.8,0),[(.5,0),(.95,.55),(1.05,.75),(.85,.72),(0,.55)],GOLD,(.25,.25,.24),n=(12,8,6)[L]); L==0 and [s.beam((np.sin(a)*.7,12.3,np.cos(a)*.7),(-np.sin(a)*.25,13.1,-np.cos(a)*.25),.14,.14,WOOD,(.4,.35,.3)) for a in np.arange(6)*TAU/6]; s.lamp(0,13.0,0,3.5,3); s.pole(0,0,3.2,0,13.2); s.spot(0,4.6)
# ======================== 西洲：沙漠 ========================
AD=(1.12,1.02,.92)
def adobe(s,x0,x1,z0,z1,h,y0=0.,ops=None,par=.42,col=AD,beams=True,t=.35):       # 土坯方盒子：女儿墙、挑出来的木梁头
    L=s.l; f=ops or {}
    for k,a,b in (('z',(x0,z1),(x1,z1)),('x',(x1,z1),(x1,z0)),('Z',(x1,z0),(x0,z0)),('X',(x0,z0),(x0,z1))): s.wall(a,b,y0-(1.2 if y0==0 else 0),y0+h+par,MUD,col,[(u0,u1,v0+(1.2 if y0==0 else 0),v1+(1.2 if y0==0 else 0),*r) for u0,u1,v0,v1,*r in f.get(k,[])],t=t,frame=WOOD,fc=DK)
    y=y0+h; s.quad((x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),MUD,np.array(col)*.92); w=.24; c=np.array(col)*1.04
    if L<2: s.bx(x0,x1,y,y+par,z1-w,z1,MUD,c,skip='zYxX'); s.bx(x0,x1,y,y+par,z0,z0+w,MUD,c,skip='ZYxX'); s.bx(x0,x0+w,y,y+par,z0,z1,MUD,c,skip='XYzZ'); s.bx(x1-w,x1,y,y+par,z0,z1,MUD,c,skip='xYzZ')
    if beams and L<2:
        n=max(2,int((x1-x0)/.75))
        for i in range(n): x=x0+(x1-x0)*(i+.5)/n; s.tube([(x,y-.28,z1-.05),(x,y-.28,z1+.42)],.065,WOOD,DK,n=6 if L==0 else 4)
    s.solid(x0,x1,z0,z1,y0-1,y); [s.solid(*q,y,y+par) for q in ((x0,x1,z1-w,z1),(x0,x1,z0,z0+w),(x0,x0+w,z0,z1),(x1-w,x1,z0,z1))]
def awning(s,x0,x1,z0,z1,y0,y1,col,poles=True):                                # 斜搭的布篷
    L=s.l; f=lambda u,v: np.stack([x0+(x1-x0)*u,y0+(y1-y0)*v-.12*np.sin(u*np.pi)*np.sin(v*np.pi),z0+(z1-z0)*v],1); n=(5,3,1)[L]; k=n
    for i in range(k): u0,u1=i/k,(i+1)/k; c=np.array(col if i%2==0 or L>0 else (1.25,1.15,.95)); s.grid(lambda u,v:f(u0+(u1-u0)*u,v),1,(4,2,1)[L],FELT,c,fl=1)
    s.grid(f,n,2,FELT,np.array(col)*.5,flip=True,fl=1); poles and L<2 and [(s.beam((x,-.2,z1-.05),(x,y1,z1-.05),.07,.07,WOOD,DK),s.pole(x,z1-.05,.06,0,y1)) for x in (x0+.1,x1-.1)]
@model('adobe1')
def _(s):
    adobe(s,-3.6,1.4,-2.6,2.6,3.0,ops=dict(z=[(1.0,1.75,1.15,1.85,'dark'),(2.7,3.9,0,2.05,'door',(.55,.95,1.35))],x=[(2.,2.7,1.2,1.9,'dark')])); adobe(s,1.4,4.4,-2.6,.6,2.3,ops=dict(z=[(1.1,1.8,1.0,1.65,'dark')])); L=s.l; steps(s,3.55,.62,1.5,2.3,n=11,d=.3,ly=MUD,col=AD,side=False); awning(s,-3.4,.0,2.62,4.6,2.55,2.05,(1.2,.42,.22)); jar(s,-3.2,3.2,.36,.72,(.80,.55,.36)); jar(s,-2.4,3.1,.30,.58,(.72,.48,.32)); s.l==0 and s.lathe((-.6,.0,3.6),[(.35,0),(.35,.10),(.05,.12),(.05,.02)],FELT,(1.2,.35,.25),n=10); s.spot(-1.4,3.7,0,1); s.spot(2.2,2.2); jar(s,-3.0,-.4,.26,.45,(.75,.52,.35),y=3.0)
@model('adobe2')
def _(s):                                                                    # 两层，带院子
    adobe(s,-4.6,2.0,-4.2,.4,3.1,ops=dict(z=[(.9,2.0,0,2.1,'door',(.6,1.1,.75)),(3.2,3.95,1.2,1.95,'dark'),(4.9,5.65,1.2,1.95,'dark')],X=[(1.6,2.3,1.3,2.,'dark')])); adobe(s,-4.6,-.9,-4.2,-.5,2.7,y0=3.1,ops=dict(z=[(.7,1.5,1.0,1.85,'win'),(2.1,2.9,1.0,1.85,'win')],x=[(1.2,2.2,0,2.0,'dark')])); L=s.l
    for a,b in (((-4.6,.4),(-4.6,4.4)),((2.0+2.4,4.4),(4.4,-4.2)),): s.bx(min(a[0],b[0])-.18,max(a[0],b[0])+.18,-1,2.1,min(a[1],b[1]),max(a[1],b[1]),MUD,AD,skip='Y'); s.solid(min(a[0],b[0])-.2,max(a[0],b[0])+.2,min(a[1],b[1]),max(a[1],b[1]),0,2.1)
    s.bx(2.,4.4,-1,2.1,-4.38,-4.02,MUD,AD,skip='Y'); s.solid(2.,4.4,-4.4,-4.,0,2.1); [(s.bx(*q,-1,2.1,4.22,4.58,MUD,AD,skip='Y'),s.solid(*q,4.2,4.6,0,2.1)) for q in ((-4.78,-1.2),(1.2,4.58))]; [s.bx(x-.4,x+.4,-1,3.1,4.05,4.75,MUD,AD,skip='Y') for x in (-1.5,1.5)]; s.bx(-1.9,1.9,2.75,3.35,4.1,4.7,MUD,AD); awning(s,-.6,4.2,-3.6,.0,2.8,2.5,(.35,.55,.95)); [jar(s,x,z,.34,.68,(.80,.55,.36)) for x,z in ((-3.9,3.5),(-3.1,3.7),(3.7,3.4))]; s.spot(2.,-1.5,0,1); s.spot(-1.,2.4); s.spot(0,5.8)
@model('adobe3')
def _(s):                                                                    # 圆顶的
    adobe(s,-2.7,2.7,-2.7,2.7,3.0,ops=dict(z=[(2.1,3.3,0,2.1,'door',(.95,.55,.35))],x=[(2.3,3.1,1.2,2.0,'dark')],X=[(2.3,3.1,1.2,2.0,'dark')]),beams=False); L=s.l; s.lathe((0,3.0,0),[(2.3,0),(2.25,.6),(1.9,1.35),(1.2,1.98),(.45,2.28),(0,2.36)],MUD,(1.2,1.12,1.0),n=(18,10,7)[L]); s.lathe((0,5.3,0),[(.14,0),(.10,.3),(.16,.45),(0,.8)],GOLD,W1,n=(8,6,4)[L]); L<2 and [s.bx(x-.2,x+.2,3.4,4.0,z-.2,z+.2,MUD,AD) for x in (-2.5,2.5) for z in (-2.5,2.5)]; adobe(s,2.7,5.2,-1.6,1.8,2.2,ops=dict(z=[(.9,1.6,0,1.8,'dark')])); s.pole(0,0,2.0,3,5); s.spot(0,4.4); s.spot(-2.2,3.6,0,1)
@model('awall')
def _(s): L=s.l; n=(8,4,1)[L]; r=np.random.default_rng(12); s.quad((-4,-1.5,.62),(4,-1.5,.62),(4,3.3,.34),(-4,3.3,.34),MUD,AD,cu=np.linspace(0,1,n+1),cv=(0,.35,.85,1)); s.quad((4,-1.5,-.62),(-4,-1.5,-.62),(-4,3.3,-.34),(4,3.3,-.34),MUD,AD,cv=(0,.35,.85,1)); s.bx(-4,4,3.3,3.55,-.40,.40,MUD,np.array(AD)*1.06,skip='Y'); [s.lathe((x,3.5,0),[(.40,0),(.34,.35),(.16,.62),(0,.7)],MUD,np.array(AD)*1.04,n=(8,5)[L]) for x in np.arange(-3.5,3.6,1.)] if L<2 else None; s.solid(-4,4,-.5,.5,-1,3.6)
@model('agate')
def _(s):                                                                    # 土城的门：两个圆墩夹个拱门
    L=s.l
    for q in (-1,1): s.lathe((q*3.9,-1.5,0),[(2.1,0),(1.85,4.),(1.65,8.0),(1.85,8.3),(1.85,8.9)],MUD,AD,n=(16,9,7)[L]); s.lathe((q*3.9,6.9,0),[(1.7,0),(0,.01)],MUD,AD,n=(12,8,6)[L]); L<2 and [s.lathe((q*3.9+np.sin(a)*1.65,7.3,np.cos(a)*1.65),[(.32,0),(.28,.35),(.12,.62),(0,.68)],MUD,np.array(AD)*1.05,n=(7,5)[L]) for a in np.arange(8)*TAU/8]; s.pole(q*3.9,0,1.9,0,7.4); L<2 and [s.tube([(q*3.9,y,1.4),(q*3.9,y,2.35)],.07,WOOD,DK,n=5) for y in (3.2,4.6,6.0)]
    r=1.75; y0=2.6; n=(10,6,3)[L]; th=np.linspace(0,np.pi,n+1); X=2.3; H=6.4
    for q in (1,-1):
        z=q*.95; [s.quad(*[(a,-1.5,z),(b,-1.5,z),(b,y0,z),(a,y0,z)][::q],MUD,AD) for a,b in ((-X,-r),(r,X))]; [s.poly([(r*np.cos(a),y0+r*np.sin(a)*1.25,z),(X*np.sign(np.cos((a+b)/2)) if abs(np.cos((a+b)/2))>.98 and False else r*np.cos(a)*1.0,H,z),(r*np.cos(b),H,z),(r*np.cos(b),y0+r*np.sin(b)*1.25,z)],(0,0,q),MUD,AD) for a,b in zip(th[:-1],th[1:])]; [s.quad(*[(a,y0,z),(b,y0,z),(b,H,z),(a,H,z)][::q],MUD,AD) for a,b in ((-X,-r),(r,X))]
    for a,b in zip(th[:-1],th[1:]): m=(a+b)/2; P=np.array([(r*np.cos(a),y0+r*np.sin(a)*1.25,-.95),(r*np.cos(b),y0+r*np.sin(b)*1.25,-.95),(r*np.cos(b),y0+r*np.sin(b)*1.25,.95),(r*np.cos(a),y0+r*np.sin(a)*1.25,.95)]); s.add(P,np.tile(V(-np.cos(m),-np.sin(m),0),(4,1)),np.array([(0,0),(.2,0),(.2,.6),(0,.6)]),MUD,np.array(AD)*.8,[[0,1,2],[0,2,3]])
    for q in (1,-1): P=np.array([(q*r,-.5,-.95),(q*r,-.5,.95),(q*r,y0,.95),(q*r,y0,-.95)]); s.add(P,np.tile(V(-q,0,0),(4,1)),np.array([(0,0),(.6,0),(.6,1),(0,1)]),MUD,np.array(AD)*.85,[[0,1,2],[0,2,3]]); s.solid(q*r if q>0 else -X,X if q>0 else q*r,-.95,.95,0,H)
    s.bx(-X,X,H,H+.35,-1.05,1.05,MUD,np.array(AD)*1.06,skip='Y'); s.l<2 and [s.quad((x-.55,3.2,1.9),(x+.55,3.2,1.9),(x+.55,6.2,1.9),(x-.55,6.2,1.9),FELT,c,cv=(0,.33,.67,1),fl=1) for x,c in ((-3.9,(1.2,.32,.18)),(3.9,(1.2,.32,.18)))]; s.solid(-r,r,-.95,.95,y0+r*1.1,H); s.spot(-2.6,2.6,0,4); s.spot(2.6,2.6,0,4)
@model('bazaar')
def _(s):                                                                    # 街上搭的彩布凉棚
    L=s.l; C_=((1.25,.36,.20),(.30,.50,.95),(1.3,.95,.30),(.35,.75,.55)); [(s.post(x,z,-.4,3.5,.075,WOOD,DK),s.pole(x,z,.08,0,3.4)) for x in (-3.4,3.4) for z in (-3.,0.,3.)]
    for i,(z0,z1) in enumerate(((-3.,-1.),(-1.,1.),(1.,3.))):
        f=lambda u,v: np.stack([(u*2-1)*3.4,3.4-.55*np.sin(u*np.pi)-.10*np.sin(v*np.pi)+.08*np.cos(i*3+u*5),z0-.05+(z1-z0+.1)*v],1); s.grid(f,(8,4,2)[L],(3,1,1)[L],FELT,C_[i],fl=1); s.grid(f,(8,4,2)[L],1,FELT,np.array(C_[i])*.55,flip=True,fl=1)
    if L<2: [s.bx(x-.55,x+.55,0,.55,z-1.1,z+1.1,FELT,c,skip='Y') for x,z,c in ((-2.4,-1.4,(.9,.35,.22)),(2.4,1.2,(.30,.32,.55)))]; [jar(s,x,z,.24,.5,(.80,.55,.36)) for x,z in ((2.6,-1.9),(2.2,-1.5),(2.75,-1.2))]; [basket(s,-2.4+.25*(i%2),-2.1+i*.42,.18,.14,.55,((1.6,.9,.2),(1.5,.3,.12),(1.2,.9,.4),(.5,.65,.2))[i%4]) for i in range(5)]; [s.tube([(1.95+.3*i,.62,.4),(1.95+.3*i,.62,2.)],.10,FELT,C_[i%4],n=7) for i in range(4)]
    s.solid(-2.95,-1.85,-2.5,-.3,0,.6); s.solid(1.85,2.95,.1,2.3,0,.6); s.spot(-3.0,-1.4,np.pi/2,2); s.spot(3.,1.2,-np.pi/2,2); s.spot(-1.2,-1.2,-np.pi/2); s.spot(1.2,1.5,np.pi/2)
@model('stupa')
def _(s):                                                                    # 白塔
    L=s.l; c=(1.12,1.10,1.04); n=(24,14,8)[L]; [s.bx(-w,w,y0,y1,-w,w,LIME,c,skip='Y') for w,y0,y1 in ((3.6,-1.5,.9),(3.0,.9,1.6),(2.5,1.6,2.2))]; s.lathe((0,2.2,0),[(1.9,0),(2.15,.25),(1.95,.40),(2.0,.7),(2.35,1.6),(2.25,2.5),(1.65,3.15),(1.0,3.35),(.85,3.36)],LIME,c,n=n); s.bx(-.78,.78,5.5,6.3,-.78,.78,LIME,c,skip='Y'); L<2 and s.bx(-.95,.95,6.3,6.48,-.95,.95,LIME,(1.2,.9,.4)); s.lathe((0,6.45,0),[(.62,0)]+[(r,y) for i in range(9 if L==0 else 4) for r,y in ((.60-.05*i*(1 if L==0 else 2.2),.05+i*.30*(1 if L==0 else 2.2)),(.52-.05*i*(1 if L==0 else 2.2),.22+i*.30*(1 if L==0 else 2.2)))]+[(.10,2.85)],GOLD,(.95,.8,.6),n=(14,9,6)[L]); s.lathe((0,9.2,0),[(.62,0),(.70,.12),(.10,.30),(.22,.55),(.10,.8),(0,1.1)],GOLD,W1,n=(12,8,6)[L]); s.wall((-.6,2.56),(.6,2.56),2.6,4.0,GOLD,(.8,.6,.4),[(.15,1.05,.1,1.2,'dark')],rows=None) if L<2 else None; s.solid(-3.6,3.6,-3.6,3.6,-1,.9); s.solid(-3.,3.,-3.,3.,.9,1.6); s.pole(0,0,2.3,1.6,6); s.spot(0,5.2,np.pi,6); s.spot(-4.6,1,np.pi/2)
def tentrope(s,a,b): s.l==0 and (s.tube([a,b],.014,STRAW,(.8,.7,.55),n=3),s.beam(V(*b)-V(0,.25,0),V(*b)+V(0,.12,0),.05,.05,WOOD,DK))
@model('btent')
def _(s):                                                                    # 黑帐篷
    L=s.l; c=(.17,.15,.14); X,Z=3.6,2.6
    f=lambda sg: lambda u,v: np.stack([(u*2-1)*X*(1+.06*v),2.45-.22*np.cos((u*2-1)*np.pi*1.5)*(1-v)-1.55*v+.18*np.sin(v*np.pi)*-1,sg*(v*Z)],1)
    for sg in (1,-1): s.grid(f(sg),(9,5,2)[L],(4,2,1)[L],FELT,c,fl=1); s.grid(f(sg),(5,3,1)[L],2,FELT,np.array(c)*.8,flip=True,fl=1)
    s.quad((X*1.05,0,-Z),(-X*1.05,0,-Z),(-X*1.05,.9,-Z),(X*1.05,.9,-Z),FELT,c,fl=1); [s.poly([(q*X,0,-Z),(q*X,0,Z),(q*X*1.04,.9,Z),(q*X,2.42,0),(q*X*1.04,.9,-Z)][::1],(q,0,0),FELT,np.array(c)*1.15) for q in (1,-1)]
    if L<2: [s.beam((x,-.2,0),(x,2.55,0),.06,.06,WOOD,DK) for x in (-2.2,2.2)]; [s.beam((x,-.1,Z),(x,.95,Z),.05,.05,WOOD,DK) for x in (-3.2,-1.,1.,3.2)]; s.bx(-3.,3.,.0,.04,-2.3,2.,FELT,(1.1,.30,.22),skip='Y'); [s.lathe((x,.04,-1.6),[(.30,0),(.34,.2),(.25,.36),(0,.40)],FELT,q,n=8) for x,q in ((-2.2,(1.2,.8,.3)),(-1.4,(.3,.45,.9)),(1.6,(1.1,.4,.3)))]
    [tentrope(s,(x,.9*1.,z),(x*1.25,.0,z*1.55)) for x in (-3.4,3.4) for z in (-Z,Z)]; [tentrope(s,(x,.92,Z),(x,0,Z+1.7)) for x in (-1.2,1.2)]; s.solid(-3.7,3.7,-Z-.1,-Z+.1,0,1.); [s.solid(q*X-.1,q*X+.1,-Z,Z,0,1.8) for q in (-1,1)]; s.spot(-1.2,.6,0,1); s.spot(1.4,.2,0,1); s.spot(0,4.)
@model('flags')
def _(s):                                                                    # 一串串经幡
    C_=((.30,.50,1.1),(1.2,1.2,1.15),(1.3,.25,.18),(.35,.85,.45),(1.35,1.05,.30)); L=s.l; s.tube([(0,-.5,0),(0,6.2,0)],[.11,.07],WOOD,DK,n=(7,5,4)[L]); s.pole(0,0,.12,0,6)
    for k,(x,z) in enumerate(((5.5,1.),(-5.,2.5),(-1.5,-5.6),(3.,5.),(3.5,-4.6))):
        n=(12,6,3)[L]; f=lambda t: np.stack([x*t,5.9*(1-t)+.25*t-1.0*np.sin(t*np.pi),z*t],-1); L==0 and s.tube(f(np.linspace(0,1,9)),.012,STRAW,(.7,.6,.5),n=3); d=nz(V(x,0,z)); nr=V(-d[2],0,d[0])
        for i in range(n):
            t=(i+.6)/(n+.4); p=f(np.array([t]))[0]; q=f(np.array([t+.62/n]))[0]; h=.42 if L==0 else .5
            for sg in (1,-1): s.quad(*[p-V(0,h,0),q-V(0,h,0),q,p][::sg],FELT,C_[(i+k)%5],fl=1)
@model('oven')
def _(s): s.lathe((0,-.2,0),[(.85,0),(.90,.45),(.72,.9),(.40,1.12),(.36,1.05),(.30,.8)],MUD,AD,n=(14,8,6)[s.l]); s.lathe((0,.62,0),[(.32,0),(0,.0)],WOOD,(.08,.07,.06),n=8); s.l==0 and [s.lathe((x,y,1.3),[(.18,0),(.20,.03),(.10,.05),(0,.03)],MUD,(1.7,1.2,.6),n=9) for x,y in ((-.2,.62),(.25,.62),(.02,.68))]; s.l<2 and s.bx(-.6,.6,.0,.60,1.0,1.6,PLANK,W1,skip='Y'); s.pole(0,0,.85,0,.95); s.lamp(0,.9,0,.4,3); s.spot(1.4,.3,-1.4,3)
# ======================== 北洲：雪原 ========================
@model('yurt')
def _(s):                                                                    # 毡房
    L=s.l; n=(24,14,9)[L]; c=(1.12,1.06,.96); s.lathe((0,-.2,0),[(2.9,0),(2.95,1.0),(2.9,1.75)],FELT,c,n=n); s.lathe((0,1.5,0),[(3.02,0),(2.95,.12),(2.0,.85),(.85,1.42),(.62,1.5),(.55,1.42)],FELT,c,n=n); s.lathe((0,2.92,0),[(.6,0),(0,.001)],WOOD,(.14,.12,.10),n=8); L<2 and [s.lathe((0,y,0),[(2.99,0),(3.0,.06),(2.98,.09)],STRAW,(.72,.55,.4),n=n) for y in (.45,1.25)]; L==0 and [s.tube([(np.sin(a)*3.0,1.55,np.cos(a)*3.0),(np.sin(a+.12)*2.02,2.40,np.cos(a+.12)*2.02),(np.sin(a+.2)*.86,2.96,np.cos(a+.2)*.86)],.018,STRAW,(.75,.6,.45),n=3) for a in np.arange(10)*TAU/10]
    s.bx(-.72,.72,-.1,1.85,2.72,3.02,WOOD,(.95,.45,.32),skip='Z') ; s.quad((-.56,.02,3.03),(.56,.02,3.03),(.56,1.68,3.03),(-.56,1.68,3.03),DOOR,(1.1,.65,.5),uv='fit'); L<2 and s.quad((-.62,1.35,3.06),(.62,1.35,3.06),(.62,1.88,3.06),(-.62,1.88,3.06),FELT,(.95,.35,.22),fl=1); L<2 and s.tube([(.3,2.9,-.2),(.3,3.7,-.2)],.09,RAW,(.4,.38,.36),n=6); pile(s,-2.6,2.6,1.6,.7,yaw=-.7,sd=8); s.pole(0,0,2.98,0,2.6); s.lamp(0,1.0,3.3,.5,1); s.spot(1.4,4.); s.spot(-1.2,4.4,.4,1)
@model('cabin')
def _(s):                                                                    # 圆木屋
    L=s.l; X,Z,H=3.1,2.4,2.4; d=.27; n=int(H/d); c=(1.02,.92,.80)
    for i in range(n if L<2 else 0):
        y=.15+(i+.5)*d; o=.35 if i%2 else .28
        for z in (Z,-Z):
            if z>0 and y<2.0: s.tube([(-X-o,y,z),(-1.5,y,z)],d*.52,WOOD,c,n=(7,4)[L]); s.tube([(-.4,y,z),(.75,y,z)] if .85<y<1.65 else [(-.4,y,z),(X+o,y,z)],d*.52,WOOD,c,n=(7,4)[L]); .85<y<1.65 and s.tube([(1.9,y,z),(X+o,y,z)],d*.52,WOOD,c,n=(7,4)[L])
            else: s.tube([(-X-o,y,z),(X+o,y,z)],d*.52,WOOD,c,n=(7,4)[L])
        for x in (X,-X): s.tube([(x,y+d*.5,-Z-o),(x,y+d*.5,Z+o)],d*.52,WOOD,c,n=(7,4)[L])
    if L==2: s.bx(-X,X,-.5,H+.2,-Z,Z,WOOD,c,skip='yY',g=0)
    else: s.bx(-X+.05,X-.05,.1,H+.1,-Z+.08,Z-.08,PLANK,(.35,.3,.26),skip='yY')
    s.bx(-X-.4,X+.4,-.9,.15,-Z-.4,Z+.4,RUBBLE,W1,skip='Y'); s.quad((-1.5,.15,Z-.02),(-.4,.15,Z-.02),(-.4,2.0,Z-.02),(-1.5,2.0,Z-.02),DOOR,(.95,.9,.85),uv=(0,0,.495,1)); s.quad((.75,.86,Z),(1.9,.86,Z),(1.9,1.64,Z),(.75,1.64,Z),WIN,W1,uv='fit',fl=2); L<2 and [s.beam(a,b,.12,.12,WOOD,DK) for a,b in (((-1.5,.15,Z+.05),(-1.5,2.05,Z+.05)),((-.4,.15,Z+.05),(-.4,2.05,Z+.05)),((-1.6,2.05,Z+.05),(-.3,2.05,Z+.05)),((.7,.82,Z+.05),(1.95,.82,Z+.05)),((.7,1.68,Z+.05),(1.95,1.68,Z+.05)))]
    T=.15+n*d; [s.wall(a,b,T-.1,T+1.72,PLANK,(.85,.78,.7),rows=None) if False else s.poly([(q*(X-.02),T-.1,-Z*q),(q*(X-.02),T-.1,Z*q),(q*(X-.02),T+1.75,0)][::-1] if False else [(q*(X-.02),T-.1,Z*q),(q*(X-.02),T-.1,-Z*q),(q*(X-.02),T+1.75,0)],(q,0,0),PLANK,(.85,.78,.7)) for q,a,b in ((1,0,0),(-1,0,0))]
    yp=s.prof(T+1.95,T-.32,1.0); 
    for sg in (1,-1):
        f=lambda u,v: np.stack([(u*2-1)*(X+.75),T+1.95-(2.27)*v,sg*v*(Z+.75)],1); s.grid(f,(9,4,1)[L],(4,2,1)[L],PLANK,(.80,.74,.68),lambda u,v,p: np.stack([p[:,0]/2*1.0,v*1.6],1)); s.grid(lambda u,v:f(u,v)-V(0,.10,0),1,1,PLANK,(.4,.36,.32),flip=True); s.quad(*[(-X-.75,T-.42,sg*(Z+.75)),(X+.75,T-.42,sg*(Z+.75)),(X+.75,T-.32,sg*(Z+.75)),(-X-.75,T-.32,sg*(Z+.75))][::sg],PLANK,(.6,.55,.5)); L==0 and [s.beam((x,T+1.78*(1-.0),sg*.2),(x,T-.30,sg*(Z+.72)),.10,.07,WOOD,W1) for x in np.arange(-3.4,3.5,1.35)]
        for q in (1,-1): L<2 and s.beam((q*(X+.76),T+1.98,0),(q*(X+.76),T-.35,sg*(Z+.8)),.07,.24,WOOD,DK)
    s.bx(1.6,2.35,T,T+2.6,-1.5,-.8,RUBBLE,(.9,.88,.84),skip='Y'); s.rf=[[0,0,0,X+.75,Z+.75,round(T-.32,2),round(T+1.95,2),X+.75]]; s.solid(-X-.1,X+.1,-Z-.1,Z+.1,0,T); s.solid(-X-.4,X+.4,-Z-.4,Z+.4,-1,.15); pile(s,-2.5,Z+.75,1.7,.9,sd=9); s.spot(.6,3.9); s.spot(1.4,3.4,0,1); s.lamp(2.0,T+2.7,-1.15,.5,4)
@model('icetent')
def _(s):                                                                    # 冰面上的小皮帐，旁边凿了个冰眼
    L=s.l; s.lathe((0,-.1,0),[(1.5,0),(1.15,.7),(.55,1.55),(.12,2.1)],HIDE,W1,n=(9,7,5)[L]); L<2 and [s.beam((np.sin(a)*.12,1.95,np.cos(a)*.12),(-np.sin(a)*.22,2.5,-np.cos(a)*.22),.04,.04,WOOD,DK) for a in np.arange(5)*TAU/5]; s.poly([(-.42,0,1.36),(.42,0,1.36),(0,1.25,.80)],(0,.35,1),WOOD,(.08,.07,.06)); s.lathe((1.7,.01,1.6),[(.42,.0),(.30,.05),(.28,.0)],LIME,(1.3,1.4,1.5),n=10); s.lathe((1.7,.02,1.6),[(.29,0),(0,.0)],GOLD,(.05,.09,.12),n=10); s.l==0 and s.tube([(1.2,.3,1.2),(1.5,.7,1.4),(1.72,.8,1.58)],[.02,.015,.01],WOOD,W1,n=4); s.pole(0,0,1.25,0,1.8); s.spot(1.0,1.3,.9,1)
@model('sled')
def _(s): L=s.l; [s.tube([(x,.06,-1.3),(x,.05,.8),(x,.20,1.35),(x,.55,1.55)],.04,WOOD,W1,n=5) for x in (-.42,.42)]; [s.beam((-.45,.32,z),(.45,.32,z),.06,.05,WOOD,DK) for z in (-1.1,-.3,.5)]; L<2 and [s.beam((x,.06,z),(x,.32,z),.05,.05,WOOD,DK) for x in (-.42,.42) for z in (-1.1,-.3,.5)]; s.bx(-.42,.42,.35,.39,-1.25,.7,PLANK,W1); [s.lathe((x,.39,z),[(.26,0),(.30,.16),(.18,.34),(0,.38)],HIDE,W1,n=7) for x,z in ((-.12,-.8),(.14,-.25))]; s.solid(-.45,.45,-1.3,1.3,0,.5)
@model('camp')
def _(s):                                                                    # 篝火堆，吊着锅
    L=s.l; [s.lathe((np.sin(a)*.62,-.08,np.cos(a)*.62),[(.16,0),(.17,.12),(.08,.22),(0,.23)],RAW,(.7,.68,.66),n=6) for a in np.arange(8)*TAU/8+.2] if L<2 else None; [s.beam((np.sin(a)*.42,.05,np.cos(a)*.42),(-np.sin(a)*.12,.42,-np.cos(a)*.12),.09,.09,WOOD,(.35,.30,.26)) for a in np.arange(6)*TAU/6]; s.lathe((0,.01,0),[(.5,0),(0,.06)],WOOD,(.12,.10,.09),n=7)
    if L<2: [s.beam((np.sin(a)*.95,0,np.cos(a)*.95),(np.sin(a+3.1)*.08,1.75,np.cos(a+3.1)*.08),.05,.05,WOOD,DK) for a in (0,2.1,4.2)]; s.lathe((0,.62,0),[(.0,0),(.20,.03),(.28,.18),(.26,.32),(.24,.30),(0,.24)],GOLD,(.16,.16,.16),n=10); s.beam((0,.95,0),(0,1.6,0),.012,.012,GOLD,(.3,.3,.3)); [s.tube([(x,.16,z),(x+dx,.16,z+dz)],.15,WOOD,W1,n=7) for x,z,dx,dz in ((-1.7,.6,.5,1.2),(1.5,1.4,.5,-1.2))]
    s.pole(0,0,.55,0,.5); s.lamp(0,.45,0,.9,3); s.spot(-1.5,1.2,2.2,1); s.spot(1.8,.8,-2.0,1); s.spot(.3,-1.6,0,1)
@model('skins')
def _(s): L=s.l; [s.beam((x,-.3,0),(x*.96,2.1,0),.07,.07,WOOD,DK) for x in (-1.2,1.2)]; s.beam((-1.35,2.0,0),(1.35,2.0,0),.07,.07,WOOD,DK); L<2 and s.beam((-1.2,.35,0),(1.2,.35,0),.06,.06,WOOD,DK); P=[(-.95,1.75),(-.6,1.62),(-.35,1.85),(.35,1.85),(.6,1.62),(.95,1.75),(.72,1.2),(.70,.8),(.92,.45),(.4,.62),(0,.42),(-.4,.62),(-.92,.45),(-.70,.8),(-.72,1.2)]; [s.poly([(0,1.15,q*.02)]+[(x,y,q*.02) for x,y in P+P[:1]][::q],(0,0,q),HIDE,(1.1,1.,.92) if q>0 else (1.5,1.4,1.25)) for q in (1,-1)]; s.solid(-1.25,1.25,-.1,.1,0,2)
# ======================== 雕出来的大件 ========================
ID=dict(np.load('build/idol.npz')) if os.path.exists('build/idol.npz') else {}
def idol(s,nm,x=0,y=0,z=0,k=1.,yaw=0.,R=None,ly=RAW,col=W1,l=None,cut=None):      # 三面投影贴石头
    if f'{nm}_0_v' not in ID: return
    l=min(2,s.l if l is None else l); v=ID[f'{nm}_{l}_v']*k; n=ID[f'{nm}_{l}_n']; f=ID[f'{nm}_{l}_f']; fn=np.abs(n[f].sum(1)); ax=np.argmax(fn*[1.05,1.,1.],1)
    with s.at(x,y,z,yaw,R=R):
        for a in range(3):
            g=f[ax==a]; 
            if not len(g): continue
            u,i=np.unique(g,return_inverse=True); q=v[u]; s.add(q,n[u],np.stack([q[:,2 if a==0 else 0],q[:,2 if a==1 else 1]],1)/SZ[ly],ly,col if np.ndim(col)==1 else col[u],i.reshape(-1,3))
eR=lambda x=0,y=0,z=0: (lambda a,b,c: np.array([[np.cos(b),0,np.sin(b)],[0,1,0],[-np.sin(b),0,np.cos(b)]])@np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]])@np.array([[np.cos(c),-np.sin(c),0],[np.sin(c),np.cos(c),0],[0,0,1]]))(*np.radians([x,y,z]))
BN=(1.42,1.30,1.06); BD=(1.05,.95,.78)
@model('bhead',mx=6)
def _(s): idol(s,'bhead',0,-1.6,0,1.,R=eR(-14,0,17),col=(1.02,1.,.94)); s.pole(0,0,3.6,-1,8.5); s.spot(0,7.,np.pi,6)
@model('bheadg',mx=6)
def _(s): idol(s,'bhead',0,-2.6,0,1.,R=eR(-20,0,-24),ly=GOLD,col=(.95,.9,.85)); s.pole(0,0,3.6,-1,8); s.spot(0,7.,np.pi,6)
@model('bhand',mx=6)
def _(s): idol(s,'bhand',0,1.2,0,1.,R=eR(-6,0,5),col=(1.0,.98,.92)); s.pole(0,0,2.7,-1,9); s.spot(0,6.,np.pi,6)
@model('bseat',mx=8)
def _(s):                                                                    # 莲座上的大佛，二十来米
    L=s.l; idol(s,'bseat',0,3.6,0,1.,col=(1.05,1.,.92)); s.lathe((0,-3,0),[(7.6,0),(7.6,3.9),(7.2,3.9),(6.4,4.3),(6.0,5.0),(6.3,5.5),(6.7,6.0),(6.5,6.35),(0,6.4)],RAW,(1.,.97,.9),n=(28,16,10)[L])
    if L<2:
        for j,(r,y,h,n) in enumerate(((6.7,2.0,1.35,22),(6.9,1.0,1.15,24))):
            for i in range(n): a=TAU*(i+.5*j)/n; d=V(np.sin(a),0,np.cos(a)); t=V(d[2],0,-d[0]); w=TAU*r/n*.56; b=d*r; s.add(np.array([b-t*w*.7+V(0,y,0),b+t*w*.7+V(0,y,0),b+d*.55+t*w+V(0,y+h*.5,0),b+d*.55-t*w+V(0,y+h*.5,0),b+d*.75+V(0,y+h,0),b+d*.45+V(0,y+h*.45,0)]),np.array([d-V(0,.3,0)-t*.4,d-V(0,.3,0)+t*.4,d+t*.7,d-t*.7,d+V(0,.6,0),d]),np.array([(0,0),(.3,0),(.36,.3),(-.05,.3),(.15,.6),(.15,.3)]),RAW,(1.08,1.04,.96),[[0,1,5],[1,2,5],[2,4,5],[4,3,5],[3,0,5]])
    s.pole(0,0,7.4,-3,.9); s.pole(0,0,6.4,-3,3.4); s.pole(0,-.5,4.2,3.4,12); s.lamp(-3,1.2,8.8,.5,3); s.lamp(3,1.2,8.8,.5,3); [s.lathe((x,-.3,8.8),[(.5,0),(.45,.9),(.75,1.2),(.8,1.45),(.6,1.4)],RAW,W1,n=(10,7,5)[L]) for x in (-3,3)]; s.spot(-1.2,11,np.pi,6); s.spot(1.6,12.2,np.pi,6); s.spot(4.2,11.5,-2.6,0)
@model('grotto',mx=6)
def _(s):                                                                    # 石窟：一面山崖，中间大龛坐佛，两边一层层小窟和栈道
    L=s.l; c=(1.10,.86,.62); W=19.; H=21.; r=np.random.default_rng(31)
    def face(x,y): return -.6+.9*np.sin(x*.31+1.)*np.sin(y*.23+.4)+.5*np.sin(x*.83+y*.5)-.10*y+(.0 if L==2 else .22*np.sin(x*2.1+y*1.3)*np.sin(y*1.9-x*.7))
    def big(x,y): q=(np.abs(x)/6.6)**2.6+(np.clip(y-9,0,99)/10.5)**2.2; return q<1
    nx,ny=((58,40),(28,20),(12,8))[L]; X=[(x,None) for x in np.linspace(-W,W,nx+1)]; X=[(-W-2.8,-18.),(-W-2.2,-10.)]+X+[(W+2.2,-10.),(W+2.8,-18.)]; Y=[(y,None) for y in np.linspace(-3,H,ny+1)]+[(H+1.6,4.),(H+3.0,8.),(H+3.4,12.),(H+1.,18.)]; nY=len(Y); e=.05   # 后面、两边、顶上都收成山石，埋进山坡里
    P=[]; Q=[]
    for x,zs in X:
        cx=float(np.clip(x,-W,W)); tp=1.8*np.sin(cx*.31+.7)+1.2*np.sin(cx*.83+2.)+(.7*np.sin(cx*1.9) if L<2 else 0)
        for y,bk in Y:
            yc=min(y,H); bg=big(cx,yc) and bk is None; dp=8.2*np.sqrt(np.clip(1-((abs(cx)/6.7)**2.6+(max(yc-9,0)/10.6)**2.2),0,1))**.55 if bg else 0.
            ed_=np.clip((abs(cx)-W*.80)/(W*.20),0,1)**2*4.+np.clip((yc-H*.86)/(H*.14),0,1)**2*3.; z=face(cx,yc)-ed_-dp; z=min(z,zs) if zs is not None else z; z=z-bk if bk is not None else z; z=max(z,-19.); rise=np.clip((y-H*.78)/(H*.22),0,1); yy=y+tp*rise-(1.5 if zs==-18. else .6 if zs is not None else 0)*rise; P.append((x,yy,z)); Q.append((x if zs is None else x+np.sign(x)*(-zs),y+(bk or 0)))
    P=np.array(P); Q=np.array(Q); nc=len(X); x,y=Q[:,0],Q[:,1]; x=np.clip(P[:,0],-W,W); i=(np.arange(nc-1)[:,None]*nY+np.arange(nY-1)).ravel(); I=np.vstack([np.stack([i,i+nY,i+nY+1],1),np.stack([i,i+nY+1,i+1],1)]); g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); N=np.zeros_like(P); [np.add.at(N,I[:,k],g) for k in range(3)]; s.add(P,nz(N),Q/SZ[RAW],RAW,np.array(c)*(1+.10*np.sin(y*1.7+x*.12))[:,None],I)
    idol(s,'bseat',0,-.2,-5.6,.92,col=(1.30,1.04,.74)); s.quad((-6.4,.05,1.2),(6.4,.05,1.2),(6.4,.05,-8.),(-6.4,.05,-8.),STONE,(.9,.78,.62))
    for j,yy in enumerate((3.0,7.4,11.8,16.0)):
        for q in (-1,1):
            for x0 in (8.6,11.4,14.2) if j<3 else (8.8,11.8):
                x0=q*x0+r.uniform(-.3,.3); z0=face(x0,yy+1)+.10; w=r.uniform(.75,1.05); h=r.uniform(1.7,2.2); s.poly([(x0-w,yy,z0),(x0+w,yy,z0),(x0+w,yy+h*.7,z0-.1),(x0+w*.6,yy+h,z0-.15),(x0-w*.6,yy+h,z0-.15),(x0-w,yy+h*.7,z0-.1)],(0,.1,1),WOOD,(.10,.08,.07))
                if L==0: s.lathe((x0,yy+.05,z0+.10),[(.42,0),(.40,.3),(.30,.75),(.13,.95),(.20,1.12),(.17,1.32),(0,1.42)],RAW,((1.4,.9,.6),(.8,1.1,1.2),(1.3,1.15,.7))[int(r.integers(3))],n=8); [s.beam((x0+a*(w+.05),yy,z0+.1),(x0+a*(w+.05),yy+h*.75,z0+.1),.14,.14,RED,(1.,.7,.6)) for a in (-1,1)]
        if L<2 and j<3:
            for q in (-1,1): zz=max(face(q*a,yy+1) for a in (8,10,12,14,16))+.0; xa,xb=sorted((q*7.4,q*16.2)); s.bx(xa,xb,yy-.16,yy-.04,zz-1.2,zz+1.35,PLANK,(1.,.85,.7),g=0); s.solid(xa,xb,zz-1.2,zz+1.35,yy-.2,yy-.04); rail(s,(xa,zz+1.28),(xb,zz+1.28),yy-.04,.85,WOOD,(1.0,.7,.55)); [s.beam((a,yy-1.5,zz-.8),(a,yy-.2,zz+1.2),.12,.12,WOOD,DK) for a in np.arange(xa+.6,xb,2.1)]
    s.solid(-W,-6.6,-12,-.6,-3,H); s.solid(6.6,W,-12,-.6,-3,H); s.solid(-6.6,6.6,-12,-7.6,-3,H); s.pole(0,-5.4,4.9,0,12); [s.lamp(x,1.2,1.8,.5,3) for x in (-4,4)]; [s.lathe((x,-.2,1.8),[(.5,0),(.45,.9),(.75,1.2),(.8,1.45),(.6,1.4)],RAW,c,n=(10,7,5)[L]) for x in (-4,4)]; s.spot(-1.4,5,np.pi,6); s.spot(1.2,6,np.pi,6); s.spot(6,7.4,-2.4)
@model('dskull',mx=6)
def _(s): idol(s,'dskull',0,-.6,0,1.,col=BN); s.solid(-2.6,2.6,-6.,8.4,-1,4.4); s.spot(4.6,6.,-2.)
@model('rib',mx=5)
def _(s):                                                                    # 龙骨道：一对肋骨拱在路上，脊骨半埋在脚下
    L=s.l; n=(12,8,5)[L]; k=(13,7,4)[L]; t=np.linspace(0,1,k)
    for q in (-1,1):
        p=np.stack([q*(7.6+3.6*np.sin(t*np.pi*.72)-6.2*np.clip(t-.55,0,1)**1.35*2.),-3+t*21.5-3.2*np.clip(t-.72,0,1)*2.5,.0+2.6*t*t],1); s.tube(p,np.interp(t,[0,.08,.5,.9,1],[1.25,1.05,.82,.36,.06]),RAW,BN,n=n); s.pole(q*8.6,0,1.15,-3,9)
    for z in (-3.,3.):
        s.lathe((0,-1.55,z),[(2.2,0),(2.35,.8),(1.9,1.4),(0,1.55)],RAW,BD,n=(14,9,6)[L])
        for q in (-1,1): s.tube([(q*1.4,-.9,z),(q*3.6,-.2,z+.5),(q*4.9,.35,z+1.2)],[.75,.52,.14],RAW,BD,n=(8,6,4)[L])
# ======================== 妖寨 ========================
def bone(s,a,b,r=.09,col=BN):
    if s.l==2: return
    a,b=V(*a),V(*b); d=nz(b-a); s.tube([a,a+d*r*1.2,a+(b-a)*.5,b-d*r*1.2,b],[r*1.35,r*.8,r*.68,r*.8,r*1.35],RAW,col,n=(7,5)[s.l]); s.l==0 and [s.lathe(p+V(q*r*.7,-r*.4,0),[(0,0),(r*.9,r*.5),(r*.9,r*1.),(0,r*1.5)],RAW,col,n=6) for p in (a,b) for q in (-1,1)]
def tusk(s,pts,r,col=BN,n=None): t=np.linspace(0,1,(10,6,4)[s.l]); P=np.asarray(pts,float); m=len(P); q=np.stack([np.interp(t,np.linspace(0,1,m),P[:,i]) for i in range(3)],1); q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4; s.tube(q,r*np.interp(t,[0,.7,1],[1,.62,.03]),RAW,col,n=n or (9,6,4)[s.l])
def stake(s,x,z,h,r=.13,y=-.6,lean=(0,0),col=(.80,.72,.64)):
    s.tube([(x,y,z),(x+lean[0]*h,h-.45,z+lean[1]*h),(x+lean[0]*h*1.1,h,z+lean[1]*h*1.1)],[r,r*.92,.015],WOOD,col,n=(6,5,4)[s.l],cap=False)
@model('bgate',mx=4)
def _(s):                                                                    # 骨门：两根巨牙，中间挂兽头
    L=s.l; [tusk(s,[(q*3.4,-.8,0),(q*4.3,2.2,.2),(q*3.9,4.9,.1),(q*2.2,6.9,0),(q*.4,7.5,-.1)],.62) for q in (-1,1)]; [s.lathe((q*3.45,-.4,0),[(1.15,0),(1.0,.55),(.7,1.0),(.45,1.1)],RUBBLE,(.75,.72,.70),n=(10,7,5)[L]) for q in (-1,1)]; s.beam((-3.5,5.15,0),(3.5,5.15,0),.30,.34,WOOD,DK); idol(s,'skull',0,5.4,.35,1.5,col=BN)
    if L<2: [s.beam((x,5.0,.05),(x,5.0-h,.05),.02,.02,STRAW,(.7,.6,.5)) for x,h in ((-2.4,1.1),(-1.6,.7),(1.5,.8),(2.3,1.2))]; [idol(s,'skull',x,5.0-h-.22,.05,.34,yaw=a,col=BD,l=2 if L else 1) for x,h,a in ((-2.4,1.1,.4),(-1.6,.7,-.2),(1.5,.8,.2),(2.3,1.2,-.5))]; [s.quad((x-.4,2.6,.2),(x+.4,2.6,.2),(x+.45,5.,.1),(x-.45,5.,.1),FELT,(.62,.12,.10),cv=(0,.33,.67,1),fl=1) for x in (-3.0,3.0)]; [stake(s,q*(5.0+.42*i),.12*(i%2),2.9+.3*((i*7)%3),lean=(0,.02)) for q in (-1,1) for i in range(5)]
    [s.pole(q*3.6,0,.95,0,6) for q in (-1,1)]; [s.solid(*sorted((q*4.8,q*7.0)),-.2,.3,0,2.8) for q in (-1,1)]; s.lamp(-3.4,3.4,1.0,.4,3); s.lamp(3.4,3.4,1.0,.4,3); s.spot(-2.6,2.4,.2,4); s.spot(2.6,2.4,-.2,4)
@model('palis')
def _(s): r=np.random.default_rng(21); n=(14,9,4)[s.l]; [stake(s,-3+(i+.5)*6/n,r.uniform(-.06,.06),r.uniform(2.7,3.5),.17 if s.l==0 else .24 if s.l==1 else .5,lean=(r.uniform(-.03,.03),.03),col=np.array((.80,.72,.64))*r.uniform(.8,1.15)) for i in range(n)]; s.l<2 and [s.beam((-3,y,.17),(3,y,.17),.10,.12,WOOD,DK) for y in (.9,2.1)]; s.l==0 and [stake(s,x,.9,1.5,.09,y=.0,lean=(0,.55)) for x in (-2.2,-.6,1.1,2.5)]; s.solid(-3,3,-.25,.3,-1,2.9)
@model('blong',mx=4)
def _(s):                                                                    # 兽皮长屋：骨架拱着，皮子绷上去
    L=s.l; X=5.6; f=lambda u,v: (lambda a,e: np.stack([(u*2-1)*X,.0+4.3*np.sin(a)**.85*(1-.10*np.sin(u*np.pi*5)**2*(L==0)),3.5*np.cos(a)*(1+.0*e)],1))(np.clip(v,0.0005,.9995)*np.pi,0); s.grid(f,(20,8,3)[L],(12,7,4)[L],HIDE,(.95,.90,.86),lambda u,v,p: np.stack([(u*2-1)*X/2,v*5.2],1)); s.grid(lambda u,v:f(u,v)*V(1,.96,.96),4,(8,5,3)[L],HIDE,(.4,.36,.34),flip=True)
    for i,x in enumerate(np.linspace(-X,X,6)):
        if L<2: t=np.linspace(0,1,(11,7)[L]); p=f(np.full(len(t),(x/X+1)/2),t)*V(1,1.03,1.04); s.tube(p,.13 if i not in (0,5) else .19,RAW,BN,n=(6,4)[L]); tusk(s,[(x,4.2,0),(x+.1,5.0,.0),(x+.35,5.6,0)],.13)
    for q in (1,-1): d=np.linspace(0,1,9)[1:-1]; P=f(np.full(7,(q+1)/2),d); s.poly([(q*X*.99,0,3.4)]+[tuple(p*V(.99,1,1)) for p in P]+[(q*X*.99,0,-3.4)],(q,0,0),HIDE,(.80,.74,.70))
    s.poly([(X+.02,0,.8),(X+.02,0,-.8),(X+.02,2.0,-.55),(X+.02,2.45,0),(X+.02,2.0,.55)],(1,0,0),WOOD,(.07,.06,.05)); idol(s,'skull',X+.25,3.0,0,.9,yaw=np.pi/2,col=BN); L<2 and [tusk(s,[(X+.1,-.2,q*1.0),(X+.5,1.4,q*1.15),(X+.3,2.6,q*.5)],.16) for q in (-1,1)]; s.solid(-X,X,-2.9,2.9,0,3.2); s.solid(-X,X,-1.6,1.6,3.2,4.2); s.lamp(X+.6,1.2,1.8,.4,3); s.spot(X+2.2,.8,np.pi/2+.4); s.spot(X+1.8,-1.6,np.pi/2,1)
@model('bhut',mx=3)
def _(s):                                                                    # 妖住的小皮窝棚
    L=s.l; n=(10,8,5)[L]; s.lathe((0,-.2,0),[(2.1,0),(2.15,.6),(1.75,1.5),(1.0,2.35),(.28,2.85),(.22,2.7)],HIDE,(.9,.86,.82),n=n); L<2 and [tusk(s,[(np.sin(a)*2.25,-.3,np.cos(a)*2.25),(np.sin(a)*2.05,1.3,np.cos(a)*2.05),(np.sin(a)*1.0,2.5,np.cos(a)*1.0),(-np.sin(a)*.25,3.4,-np.cos(a)*.25)],.12) for a in np.arange(6)*TAU/6+.55]; s.poly([(-.6,0,2.14),(.6,0,2.14),(.5,1.2,1.94),(0,1.6,1.78),(-.5,1.2,1.94)],(0,.15,1),WOOD,(.07,.06,.05)); idol(s,'skull',0,1.9,1.82,.42,col=BN,l=min(2,L+1)); s.pole(0,0,2.1,0,2.4); s.spot(1.4,2.9,.4,1); s.spot(-1.2,3.2)
@model('totem',mx=3)
def _(s):
    L=s.l; s.tube([(0,-.5,0),(0,5.4,0)],[.34,.26],WOOD,(.9,.72,.6),n=(9,6,4)[L]); 
    for i,(y,k,c) in enumerate(((1.0,.62,(1.2,.42,.30)),(2.5,.70,BN),(4.0,.62,(.42,.62,.78)))): idol(s,'skull',0,y,.26,k*1.35,col=c,l=min(2,L+(i!=1)))
    tusk(s,[(.2,5.2,0),(1.2,5.6,0),(1.7,6.6,0)],.16); tusk(s,[(-.2,5.2,0),(-1.2,5.6,0),(-1.7,6.6,0)],.16); L<2 and [s.quad((x-.05,3.2,-.05),(x+.45,3.2,-.05),(x+.45,4.9,-.05),(x-.05,4.9,-.05),FELT,c,cv=(0,.5,1),fl=1) for x,c in ((.35,(.9,.18,.14)),(-.8,(.75,.6,.3)))]; s.pole(0,0,.42,0,5.4); s.spot(0,2.6,np.pi,6)
@model('bwatch',mx=4)
def _(s):                                                                    # 瞭望架
    L=s.l; [s.tube([(x*1.35,-.6,z*1.35),(x,5.6,z)],[.15,.12],WOOD,DK,n=(6,5,4)[L]) for x in (-1.15,1.15) for z in (-1.15,1.15)]; s.bx(-1.55,1.55,4.2,4.34,-1.55,1.55,PLANK,(.8,.74,.66)); L<2 and [s.beam((x0*1.28,y0,z0*1.28),(x1*1.1,y0+1.8,z1*1.1),.08,.08,WOOD,DK) for y0 in (.4,2.3) for x0,z0,x1,z1 in ((-1.15,1.15,1.15,1.15),(1.15,-1.15,-1.15,-1.15),(1.15,1.15,1.15,-1.15),(-1.15,-1.15,-1.15,1.15))]; [rail(s,a,b,4.34,.8,WOOD,W1,n=4) for a,b in (((-1.5,1.5),(1.5,1.5)),((1.5,1.5),(1.5,-1.5)),((1.5,-1.5),(-1.5,-1.5)))]; s.lathe((0,5.5,0),[(2.0,0),(1.2,.7),(.15,1.5),(0,1.55)],HIDE,(.9,.86,.82),n=(8,6,4)[L]); idol(s,'skull',0,4.75,1.62,.5,col=BN,l=min(2,L+1))
    if L<2: [s.beam((x,-.2,2.15),(x,4.3,1.62),.07,.07,WOOD,W1) for x in (-.3,.3)]; [s.beam((-.3,y,2.15-.53*(y+.2)/4.5),(.3,y,2.15-.53*(y+.2)/4.5),.05,.05,WOOD,W1) for y in np.arange(.3,4.2,.42)]
    s.solid(-1.55,1.55,-1.55,1.55,4.1,4.34); [s.pole(x*1.25,z*1.25,.18,0,4.2) for x in (-1.15,1.15) for z in (-1.15,1.15)]; s.spot(0,.2,0,4,4.34); s.lamp(1.4,5.0,1.4,.3,3)
@model('cage')
def _(s): L=s.l; s.bx(-.95,.95,.12,.24,-.95,.95,PLANK,(.7,.62,.55)); s.bx(-1.0,1.0,2.0,2.14,-1.,1.,WOOD,DK); n=(6,4,2)[L]; [(s.beam((x,.2,q*.92),(x,2.05,q*.92),.075,.075,WOOD,W1),s.beam((q*.92,.2,x),(q*.92,2.05,x),.075,.075,WOOD,W1)) for x in np.linspace(-.92,.92,n) for q in (-1,1)]; L==0 and (bone(s,(-.3,.30,.2),(.25,.30,-.1),.045),idol(s,'skull',.35,.40,.3,.22,yaw=.7,col=BN,l=2)); s.solid(-1,1,-1,1,0,2.1)
@model('bfire')
def _(s):                                                                    # 大篝火
    L=s.l; [s.beam((np.sin(a)*1.25,-.05,np.cos(a)*1.25),(-np.sin(a)*.10,1.9,-np.cos(a)*.10),.17,.17,WOOD,(.42,.36,.31)) for a in np.arange((9,6,4)[L])*TAU/(9,6,4)[L]]; s.lathe((0,-.05,0),[(1.5,0),(1.2,.16),(0,.24)],WOOD,(.13,.11,.10),n=(12,8,5)[L]); L<2 and [s.lathe((np.sin(a)*1.75,-.12,np.cos(a)*1.75),[(.26,0),(.28,.2),(.14,.38),(0,.4)],RAW,(.55,.52,.50),n=6) for a in np.arange(12)*TAU/12]; L==0 and [bone(s,(np.sin(a)*2.3,.06,np.cos(a)*2.3),(np.sin(a+.25)*2.5,.07,np.cos(a+.25)*2.5),.05) for a in (.4,2.2,4.6)]; s.pole(0,0,1.35,0,1.2); s.lamp(0,1.3,0,2.4,3); [s.spot(np.sin(a)*3.3,np.cos(a)*3.3,a+np.pi,q) for a,q in ((.3,1),(1.5,0),(2.7,1),(4.,1),(5.2,0))]
@model('throne',mx=3)
def _(s):                                                                    # 骨头搭的大座
    L=s.l; s.bx(-1.9,1.9,-.5,.55,-1.5,1.6,RUBBLE,(.8,.78,.76),skip='Y'); s.bx(-1.0,1.0,.55,1.15,-.7,.7,RAW,(.85,.8,.75),skip='Y'); s.bx(-.95,.95,1.15,1.24,-.65,.75,HIDE,W1); s.quad((-.9,1.2,-.5),(.9,1.2,-.5),(.75,3.2,-.85),(-.75,3.2,-.85),HIDE,(.9,.85,.8)); s.quad((.9,.6,-.55),(-.9,.6,-.55),(-.75,3.2,-.90),(.75,3.2,-.90),HIDE,(.7,.65,.6)); idol(s,'skull',0,3.1,-.55,1.15,col=BN); [tusk(s,[(q*1.0,.6,-.6),(q*1.5,2.2,-.7),(q*1.35,3.6,-.6),(q*.8,4.5,-.4)],.17) for q in (-1,1)]; [idol(s,'skull',q*1.08,1.42,.55,.36,col=BD,l=min(2,L+1)) for q in (-1,1)]; L==0 and [bone(s,(x,.62,1.3),(x+.4,.66,1.42),.05) for x in (-1.5,.9)]; s.solid(-1.9,1.9,-1.5,1.6,-1,.55); s.solid(-1.1,1.1,-.9,.7,.5,1.2); s.spot(0,.1,0,1,1.24); s.spot(2.4,2.4,-.4,4); s.spot(-2.4,2.4,.4,4)
@model('bdrum')
def _(s): L=s.l; s.at(0,1.35,0,R=eR(78,0,0)); s.lathe((0,-.5,0),[(.95,0),(1.08,.35),(1.08,.65),(.95,1.0)],RED,(.95,.72,.62),n=(16,10,6)[L]); s.lathe((0,.5,0),[(.97,-.03),(.95,.02),(0,.03)],HIDE,(1.9,1.75,1.5),n=(16,10,6)[L]); s.lathe((0,-.5,0),[(0,-.03),(.95,0)],HIDE,(1.5,1.4,1.2),n=(12,8,6)[L]); s.pop(); [s.beam((x,-.2,q*.5),(x*.55,1.75,-q*.35),.12,.12,WOOD,DK) for x in (-1.15,1.15) for q in (-1,1)]; L==0 and bone(s,(1.4,.1,.8),(1.0,.9,.9),.05); s.solid(-1.1,1.1,-.6,.7,0,2.3); s.spot(0,1.9,np.pi,7)
@model('bones')
def _(s): r=np.random.default_rng(17); L=s.l; [bone(s,(a,.06+.1*(i%3),b),(a+np.cos(c)*l,.08+.1*(i%3),b+np.sin(c)*l),.05) for i,(a,b,c,l) in enumerate(zip(r.uniform(-1,.6,9),r.uniform(-.8,.8,9),r.uniform(0,6.3,9),r.uniform(.5,1.1,9)))] if L==0 else None; idol(s,'skull',.2,.30,.1,.62,yaw=.6,col=BN,l=min(2,L+1)); L<2 and [tusk(s,[(-.9+.42*i,-.1,-.9),(-.95+.42*i,.8,-1.15),(-.8+.42*i,1.35,-.7),(-.7+.42*i,1.5,-.2)],.055,col=BD) for i in range(5)]
@model('bflag')
def _(s): s.tube([(0,-.5,0),(0,5.6,0)],[.09,.06],WOOD,DK,n=(6,5,4)[s.l]); s.l<2 and s.beam((-.75,5.1,.04),(.75,5.1,.04),.06,.06,RAW,BN); [s.quad(*[(-.65,1.9,z),(.65,1.9,z),(.72,5.05,z),(-.72,5.05,z)][::q],FELT,(.16,.13,.13) if q>0 else (.13,.11,.11),cv=np.linspace(0,1,(6,4,2)[s.l]),fl=1) for q,z in ((1,.06),(-1,.05))]; [s.poly([(-.65,1.92,.055*q),(-.32+.0,1.3,.055*q),(0,1.92,.055*q)][::q],(0,0,q),FELT,(.16,.13,.13),fl=1) for q in (1,-1)]; [s.poly([(0,1.92,.055*q),(.32,1.3,.055*q),(.65,1.92,.055*q)][::q],(0,0,q),FELT,(.16,.13,.13),fl=1) for q in (1,-1)]; s.l<2 and s.poly([(np.cos(a)*.42,3.7+np.sin(a)*.42,.075) for a in np.arange(10)*TAU/10],(0,0,1),FELT,(1.1,.16,.10),fl=1); idol(s,'skull',0,5.5,.05,.42,col=BN,l=min(2,s.l+1)); s.pole(0,0,.1,0,5)
@model('cave',mx=6)
def _(s):                                                                    # 妖洞口
    L=s.l; idol(s,'cave',0,0,0,1.,ly=RAW,col=(.72,.68,.64)); s.poly([(np.cos(a)*3.0,1.2+np.sin(a)*3.4,-6.8) for a in np.linspace(-.5,np.pi+.5,9)],(0,0,1),WOOD,(.03,.03,.04)); [tusk(s,[(q*2.7,-.5,4.2),(q*3.3,1.6,4.7),(q*2.8,3.6,4.6),(q*1.5,4.9,4.3)],.32) for q in (-1,1)]; idol(s,'skull',0,5.6,4.0,1.3,col=BN); L<2 and [idol(s,'skull',x,.25,z,k,yaw=a,col=BD,l=min(2,L+1)) for x,z,k,a in ((-3.6,5.6,.5,.5),(3.9,6.0,.42,-.7),(3.4,6.6,.34,.2))]; [s.pole(q*6.4,-.4,3.6,-2,6) for q in (-1,1)]; [s.pole(q*3.4,3.4,1.0,-2,6) for q in (-1,1)]; s.solid(-6,6,-13,-6.4,-2,8); s.lamp(-3.1,1.6,5.4,.4,3); s.lamp(3.1,1.6,5.4,.4,3); s.spot(-2.4,7.2,.3,4); s.spot(2.6,7.6,-.3,1); s.spot(0,1.5,0,8)
# ======================== 遗迹、红绳结 ========================
def broken(s,a,b,H,t,ly,col,sd,n=9):                                         # 断墙
    r=np.random.default_rng(sd); L=s.l; n=(n,5,3)[L]; a=V(a[0],0,a[1]); b=V(b[0],0,b[1]); D=np.linalg.norm(b-a); u=(b-a)/D; w=np.cross(u,V(0,1,0)); T=np.linspace(0,1,n+1); h=H*np.clip(.35+.75*np.sin(T*np.pi*r.uniform(.8,1.4)+r.uniform(0,.8))+r.uniform(-.2,.2,n+1),.12,1.05); P=lambda t,y,q: a+(b-a)*t+V(0,y,0)+w*q*t_
    t_=t/2
    for i in range(n):
        for q in (1,-1): z=[P(T[i],-1,q),P(T[i+1],-1,q),P(T[i+1],h[i+1],q),P(T[i],h[i],q)]; s.quad(*(z if q>0 else z[::-1]),ly,col)
        s.quad(P(T[i],h[i],1),P(T[i+1],h[i+1],1),P(T[i+1],h[i+1],-1),P(T[i],h[i],-1),RUBBLE,np.array(col)*.9)
    for i,q in ((0,-1),(n,1)): s.poly([P(T[i],-1,1),P(T[i],-1,-1),P(T[i],h[i],-1),P(T[i],h[i],1)],u*q,ly,np.array(col)*.9)
    yw=float(np.arctan2(-u[2],u[0])); m=(a+b)/2; s.at(m[0],0,m[2],yw); s.solid(-D/2,D/2,-t_,t_,-1,float(h.mean())); s.pop()
def rubble(s,n,rx,rz,sd,ly=RAW,col=W1,k=.4):
    if s.l==2: return
    r=np.random.default_rng(sd)
    for i in range(n if s.l==0 else n//2): h=r.uniform(.35,1.,3)*k; s.box((r.uniform(-rx,rx),h[1]*.5,r.uniform(-rz,rz)),h,ly,np.array(col)*r.uniform(.8,1.15),R=eR(*r.uniform(-28,28,3)+V(0,r.uniform(0,180),0)))
@model('ruin1',mx=4)
def _(s): broken(s,(-5,-3.2),(5,-3.2),4.2,.7,BRICK,(.9,.9,.88),1); broken(s,(-5,3.),(-5,-3.2),3.6,.7,BRICK,(.9,.9,.88),2); broken(s,(5,-3.2),(5,1.6),3.0,.7,BRICK,(.9,.9,.88),3,6); s.bx(-5.6,5.6,-1.,.25,-3.8,3.8,STONE,(.92,.92,.9),skip='Y'); s.solid(-5.6,5.6,-3.8,3.8,-1,.25); rubble(s,14,4.6,3.,4,RAW,W1,.5); s.l<2 and [s.beam((-3.,.4,1.2),(1.8,2.9,-2.6),.26,.30,WOOD,(.6,.55,.5)),s.beam((.4,.35,2.4),(3.9,.9,-.6),.24,.28,WOOD,(.6,.55,.5))]; [s.post(x,2.8,.25,h,.24,RED,(.7,.6,.55)) for x,h in ((-2.6,3.1),(0.6,1.1),(3.2,2.2))]; s.spot(0,5)
@model('ruin2',mx=5)
def _(s):                                                                    # 断塔
    L=s.l; n=8; s.lathe((0,-1.,0),[(4.6,0),(4.6,1.6),(4.2,1.6)],STONE,W1,n=8,ph=np.pi/8); s.lathe((0,.6,0),[(4.2,0),(0,.01)],STONE,(.9,.9,.88),n=8,ph=np.pi/8); y=.6; R=3.2
    for f in range(3):
        h=3.4-.3*f; ap=R*np.cos(np.pi/n); w=2*R*np.sin(np.pi/n)
        for k in range(n):
            miss=f==2 and k in (1,2,3); hh=h*(1. if f<2 else (.35,.0,.0,.15,.6,1.,.9,.7)[k])
            if hh<.1: continue
            with s.at(0,y,0,TAU*k/n): s.wall((-w/2,ap),(w/2,ap),0,hh,BRICK,(.95,.92,.88),[(w/2-.45,w/2+.45,.2,min(1.9,hh-.3),'dark')] if k%2==0 and hh>2.2 else [],rows=None); hh<h and s.quad((-w/2,hh,ap),(w/2,hh,ap),(w/2*.8,hh,ap*.8),(-w/2*.8,hh,ap*.8),RUBBLE,(.8,.78,.75))
        if f<2: s.pyr(n,R+1.0,y+h-.25,y+h+.35,lift=.2,out=.1,r0=R*.9-.2,top=False,ridge=.16,over=.9,sof=BRICK,sc=(.8,.78,.75))
        y+=h+.2; R-=.3
    rubble(s,12,5.5,5.5,9,BRICK,(.9,.88,.85),.45); s.solid(-3.6,3.6,-3.6,3.6,-1,.6); s.pole(0,0,3.1,0,8); s.spot(0,6)
@model('column',mx=3)
def _(s): L=s.l; n=(14,9,6)[L]; c=(1.05,1.02,.95); [(s.bx(x-.75,x+.75,-.6,.35,z-.75,z+.75,RAW,c,skip='Y'),s.lathe((x,.35,z),[(.62,0),(.58,.2),(.50,.3),(.47,h-.35)]+([(.62,h-.15),(.70,h)] if h>4 else [(.40,h-.2),(0,h-.3)]),RAW,c,n=n),s.pole(x,z,.6,0,h)) for x,z,h in ((-3.,0,4.6),(0,.2,2.1),(3.,-.1,4.6))]; s.tube([(1.0,.42,2.2),(4.3,.44,3.3)],.46,RAW,c,n=n); L<2 and s.bx(-3.7,.4,4.6+.35,5.45,-.5,.5,RAW,np.array(c)*.95,skip=''); rubble(s,7,3.5,2.4,13,RAW,c,.4)
@model('rstep',mx=3)
def _(s): r=np.random.default_rng(8); L=s.l; c=(1.,.98,.92); [s.box((r.uniform(-.12,.12),.10+.17*i,2.4-.40*i),(1.6,.14,.27),RAW,np.array(c)*r.uniform(.85,1.1),R=eR(r.uniform(-3,3),r.uniform(-4,4),r.uniform(-3,3))) for i in range(12 if L<2 else 5)]; s.bx(-2.,2.,-1,2.05,-4.6,-2.2,RAW,c,skip='Y'); [s.bx(x-.3,x+.3,-.6,h,z-.3,z+.3,RAW,c,skip='Y') for x,z,h in ((-2.,2.4,1.2),(2.,2.2,.7))]; s.ramp(-1.6,1.6,-2.3,2.6,2.1,0); s.solid(-2.,2.,-4.6,-2.2,-1,2.05); s.lathe((0,2.05,-3.4),[(.7,0),(.75,.3),(.5,.45),(.2,.5)],RAW,c,n=9)
@model('knot',mx=2)
def _(s):                                                                    # 红绳结：一截老木桩，红绳绕着打了结，挂一只铃
    L=s.l; s.tube([(0,-.5,0),(.02,.8,.01),(.06,1.55,.0),(.02,1.95,-.02)],[.15,.13,.11,.09],WOOD,(1.0,.90,.80),n=(9,6,4)[L]); s.tube([(.05,1.2,0),(.36,1.5,.03),(.66,1.60,.05)],[.06,.045,.03],WOOD,(1.0,.90,.80),n=(6,5,4)[L]); c=(1.6,.10,.07)
    if L<2:
        for y in (.98,1.05,1.12): t=np.linspace(0,TAU,9); s.tube(np.stack([.05+np.cos(t)*.135,y+.012*np.sin(t*2),np.sin(t)*.135],1),.024,FELT,c,n=5,cap=False)
        s.tube([(.05,1.05,.13),(-.06,1.13,.19),(-.10,1.02,.20),(.02,1.0,.18),(.12,1.13,.19),(.17,1.02,.19),(.06,1.0,.17)],.024,FELT,c,n=5); [s.quad((x,.42,.17),(x+.05,.42,.17),(x+.05,1.03,.17),(x,1.03,.17),FELT,c,cv=(0,.5,1),fl=1) for x in (-.01,.07)]; s.tube([(.60,1.58,.05),(.60,1.30,.05)],.010,FELT,c,n=4); s.lathe((.60,1.12,.05),[(.075,0),(.062,.05),(.05,.12),(.02,.17),(0,.18)],GOLD,(.9,.85,.7),n=9)
    s.lathe((-.75,-.12,.45),[(.42,0),(.46,.25),(.38,.42),(0,.46)],RAW,(.95,.94,.9),n=(9,7,5)[L]); s.pole(0,0,.16,0,1.9); s.spot(-.75,.45,.3,1,.34); s.lamp(.6,1.15,.05,.12,5)
def one(a):
    nm,l=a; f,o=MD[nm]; s=H(l,seed=sum(map(ord,nm))); f(s); return nm,l,s.done(mx=o.get('mx',3.2))
def main():
    from multiprocessing import Pool
    sel=sys.argv[1].split(',') if len(sys.argv)>1 else None; names=list(MD); job=[(n,l) for n in (sel or names) for l in (0,1,2)]
    with Pool(4) as p: R={(n,l):m for n,l,m in p.map(one,job,1)}
    J=[]; B=dict(P=[],N=[],C=[],U=[],I=[]); nv=ni=0; X={}; big=0
    for n in names:
        k=names.index(n)
        if (n,0) not in R: continue
        for l in (0,1,2):
            m=R[(n,l)]; P=m['P']; I=m['I'].astype(int); sc=1
            while np.abs(P).max()/sc>32: sc*=2
            # 合掉一模一样的点
            K=np.concatenate([np.round(P/sc*1000),m['L'][:,None]],1).astype('<i2'); N=np.concatenate([np.round(nz(m['N'])*127),(m['W']*10)[:,None]],1).clip(-127,127).astype('i1'); C_=np.concatenate([np.round(np.clip(m['C'],0,3.98)*64),np.round(np.clip(m['A'],0,1)*255)[:,None]],1).clip(0,255).astype('u1'); U=np.round(np.clip(m['UV'],0,31.9)*2048).astype('<u2'); al=np.concatenate([K.view('u1').reshape(len(K),-1),N.view('u1'),C_[:,:3],U.view('u1').reshape(len(K),-1)],1); _,ix,iv=np.unique(al,axis=0,return_index=True,return_inverse=True); I=iv.ravel()[I]; K,N,C_,U=K[ix],N[ix],C_[ix],U[ix]
            # 按三角顺序重排，压得更小
            o=np.full(len(K),-1); f=I.ravel(); u,fi=np.unique(f,return_index=True); od=u[np.argsort(fi)]; o[od]=np.arange(len(od)); K,N,C_,U=K[od],N[od],C_[od],U[od]; I=o[I]; q=len(K); assert q<65536,(n,q)
            r=float(np.hypot(P[:,0],P[:,2]).max()); J.append(dict(k=k,l=l,v=[nv,q],i=[ni,int(I.size)],r=round(r,2),y=[round(float(P[:,1].min()),2),round(float(P[:,1].max()),2)],**({'s':sc} if sc>1 else {}))); B['P'].append(K); B['N'].append(N); B['C'].append(C_); B['U'].append(U); B['I'].append(I.reshape(-1).astype('<u2')); nv+=q; ni+=I.size
        m=R[(n,0)]; q=m['P'][(m['P'][:,1]<2.)&(m['P'][:,1]>-.6)]; q=q if len(q) else m['P']; X[n]={k_:v for k_,v in (('c',m['col']),('r',m['rf']),('l',m['lamps']),('p',m['spots'])) if v}; X[n]['b']=[round(float(v),2) for v in (q[:,0].min(),q[:,0].max(),q[:,2].min(),q[:,2].max())]; print(n,' '.join(f"{len(R[(n,l)]['I'])}" for l in (0,1,2)),'面',flush=True)
    h=json.dumps(dict(nv=nv,ni=ni,m=J,n=names,x=X),separators=(',',':')).encode(); h+=b' '*(-len(h)%4); raw=struct.pack('<I',len(h))+h+b''.join(np.vstack(B[k]).tobytes() for k in 'PNC')+np.vstack(B['U']).tobytes()+np.concatenate(B['I']).tobytes(); z=zlib.compress(raw,9); open('web/assets/w/house.bin','wb').write(z); print(len(names),'样',nv,'点',len(raw)//1024,'KB →',len(z)//1024,'KB')
if __name__=='__main__': main()
