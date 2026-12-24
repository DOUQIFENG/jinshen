# 城、镇、村、庙、妖寨……放在哪，路怎么走 → build/world/{sites.npy,roads.npz}。跑完接着跑 world_netpack.py
# 0 红绳结 1 城 2 镇 3 村 4 农庄 5 庙 6 塔 7 驿站 8 渔村 9 妖寨 10 妖洞 11 遗迹 12 泉井 13 营地 14 石窟 15 奇观 16 坟地 17 妖城 18 剧情地点 20 桥
import sys,os,time,ctypes,numpy as np
sys.path.insert(0,'tools')
from scipy.ndimage import distance_transform_edt as edt,maximum_filter,uniform_filter,gaussian_filter1d
from scipy.spatial import cKDTree,Delaunay
from multiprocessing import Pool
from world_shape import SIZE,HALF,fbm
import world_build as WB
from world_net import curve
BN=4096; C=128.; t0=time.time()
R0={0:5,1:270,2:135,3:78,4:40,5:46,6:20,7:22,8:62,9:62,10:24,11:42,12:12,13:26,14:40,15:60,16:26,17:150,18:40,20:0}
SR={1:.03,2:.05,3:.20,4:.20,5:.05,6:.10,7:.05,8:.12,9:.25,10:.30,11:.35,12:.40,13:.15,14:.25,15:.35,16:.30,17:.08,0:.6,18:.10,20:1.}
# 每洲各要多少
N_={'S':{1:10,2:46,17:0,3:330,8:36,4:420,5:92,6:44,9:36,10:60,11:60,12:70,13:44,14:4,15:18,16:60},
    'E':{1:5,2:28,17:1,3:110,8:170,4:150,5:62,6:30,9:42,10:72,11:60,12:60,13:30,14:3,15:18,16:40},
    'W':{1:7,2:26,17:1,3:160,8:6,4:140,5:40,6:44,9:42,10:60,11:120,12:80,13:100,14:26,15:18,16:44},
    'N':{1:0,2:0,17:22,3:0,8:0,4:0,5:0,6:0,9:130,10:120,11:90,12:46,13:220,14:0,15:18,16:50}}
SEP={1:21e3,2:7000,17:13e3,3:2000,8:2600,4:850,5:4600,6:5200,9:5200,10:3600,11:3600,12:3200,13:2900,14:9000,15:11e3,16:4000}
# 剧情里定死的地方：[世界坐标公里, 类型, 编号, 半径]
FIX={'N':[(-10.39,-191.48,18,1,30),(-10.02,-191.86,18,2,24)],'S':[(0.,133.,18,3,150)],'E':[],'W':[]}
def maps(k):
    h=np.load('build/world/h.npy',mmap_mode='r'); c=dict(N=(0,-164e3),S=(0,164e3),E=(164e3,0),W=(-164e3,0))[k]; n=1088; i0=int((c[0]+HALF)/C)-n//2; j0=int((c[1]+HALF)/C)-n//2; i0=np.clip(i0,0,BN-n); j0=np.clip(j0,0,BN-n); H=np.array(h[j0:j0+n,i0:i0+n],'f4'); return H,i0,j0,n
def run(k):
    from landpy import Land
    L=Land(); H,i0,j0,n=maps(k); nr=np.load('build/world/rivers.npz'); nT=np.zeros(len(nr['P']),'u1'); nT[nr['off'][1:]-1]=128; L.net(nr['P'],nT,None,np.load('build/world/net.npz')['K'])
    X=(i0+np.arange(n)+.5)*C-HALF; Z=(j0+np.arange(n)+.5)*C-HALF; XX,ZZ=np.meshgrid(X,Z); rg=np.random.default_rng(dict(N=1,S=2,E=3,W=4)[k])
    gz,gx=np.gradient(H,C); G=np.hypot(gx,gz); Gm=maximum_filter(G,5); G9=uniform_filter(G,9); land=H>1.5; ds=edt(land)*C; din=edt(~land)*C
    rv=np.load('build/world/rivers.npz')['P']; m=(np.abs(rv[:,0]-X.mean())<n*C/2)&(np.abs(rv[:,1]-Z.mean())<n*C/2); rv=rv[m]; ri=((rv[:,0]+HALF)/C).astype(int)-i0; rj=((rv[:,1]+HALF)/C).astype(int)-j0; W=np.zeros((n,n),'f4'); ok=(ri>=0)&(rj>=0)&(ri<n)&(rj<n); np.maximum.at(W,(rj[ok],ri[ok]),rv[ok,3]); T=cKDTree(rv[:,:2]); dr,ir=T.query(np.stack([XX.ravel(),ZZ.ravel()],1),workers=1); dr=dr.reshape(n,n).astype('f4'); wr=rv[ir,3].reshape(n,n)
    lk=np.zeros((n,n),bool); K=[]
    for lx,lz,lr,ly in WB.CFG[k]['lake']: q=np.hypot(XX-lx*4000,ZZ-lz*4000); lk|=(q<lr*4000*1.45)&(H<ly+1); K.append((lx*4000,lz*4000,lr*4000,ly))
    dl=edt(~lk)*C if lk.any() else np.full((n,n),9e9); wet=lk|~land; dw=np.minimum(np.minimum(dr-wr/2,ds),dl); az=np.abs(ZZ)>np.abs(XX); r=np.hypot(XX,ZZ); mine={'N':az&(ZZ<0),'S':az&(ZZ>0),'E':~az&(XX>0),'W':~az&(XX<0)}[k]&(r>92e3)&(r<227e3)&land&~lk
    ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); fk=dict(E=2.1,N=1.4).get(k,1.); flat=lambda a,b: ss(b*fk,a*fk,Gm); cold=k=='N'
    S=[]; seen=[]                                                            # x,z,r,type
    def far(x,z,t,rad,sep):
        if not S: return True
        q=np.array(S); d=np.hypot(q[:,0]-x,q[:,1]-z); return bool((d>rad+q[:,2]+(60 if t not in (1,2,17) else 500)).all() and (d[q[:,3]==t]>sep).all())
    def near(ts): q=[s for s in S if s[3] in ts]; return cKDTree(np.array(q)[:,:2]).query(np.stack([XX.ravel(),ZZ.ravel()],1))[0].reshape(n,n) if q else np.full((n,n),9e9)
    def water(x,z): L.tiles(x-9,z-9,x+9,z+9); return L.at(x,z,8.)
    def put(t,num,score,dry=None,face=None):
        p=np.where(mine,np.maximum(score,0),0).ravel(); tot=p.sum(); got=0
        if tot<=0 or num<=0: return
        c=np.cumsum(p)/tot; tr=np.searchsorted(c,rg.random(num*60)); rad=R0[t]; sep=SEP[t]; 
        for it,i in enumerate(tr):
            if got>=num: break
            if it and it%(num*12)==0: sep*=.86
            j,q=divmod(int(i),n); x=X[q]+rg.uniform(-60,60); z=Z[j]+rg.uniform(-60,60)
            if not far(x,z,t,rad,sep): continue
            a=rg.uniform(0,6.283); ps=[(x,z)]+[(x+np.sin(a+u)*rad*f,z+np.cos(a+u)*rad*f) for f in (.55,1.) for u in np.arange(0,6.28,1.05)]; v=np.array([water(*o)[:7] for o in ps]); y=v[:,0]; wl=v[:,1]; under=(y<wl+.3)
            if t in (8,): 
                if under[0] or under.sum()>7: continue
            elif t in (1,2,17): 
                if under.mean()>.25: continue
            elif under.any(): continue
            Y=float(np.median(y[~under])); w=float(wl.max()); 
            if w>-900 and (under.any() or Y<w+2.2) and w>Y-9: Y=max(Y,w+2.2)
            if t in (10,14): Y=float(y[0])
            if t in (1,2,17,3) and np.abs(y-Y).max()>rad*.42*min(fk,1.35): continue
            S.append((x,z,rad,t)); seen.append([x,z,Y,rad,0.,SR[t],t,rg.integers(1,2**30)]); got+=1
        print(k,t,got,'/',num,flush=True)
    for fx,fz,t,hh,rad in FIX[k]: x,z=fx*1000,fz*1000; y=water(x,z)[0]; S.append((x,z,rad*(1.5 if hh<3 else 8),t)); seen.append([x,z,y,rad,0.,SR[t],t,hh])
    q=N_[k]; riv=ss(1500,260,dr)*ss(9,16,wr); coast=ss(1600,300,ds)*(ds>250); lake=ss(1500,300,dl)*(dl>200); low=ss(1100,300,H)
    put(1,q[1],flat(.03,.10)*(riv+coast*.6+lake)*low*(dw>330)); put(2,q[2],flat(.04,.13)*(riv+.7*coast+lake*.8+.04)*low*(dw>200)); put(17,q[17],flat(.05,.20)*ss(150,500,H)*ss(1900,900,H)*(dw>120))
    put(8,q[8],flat(.05,.22)*((ds<230)&(ds>=C)|((dl<230)&(dl>=C))|((dr<wr/2+120)&(wr>26)))); wet3=ss(1300,200,dw)*(dw>95)
    dc=near((1,2)); put(3,q[3],flat(.05,.20)*(wet3*(1. if k!='W' else 3.)+(.10 if k!='W' else .004))*low*(.35+ss(16e3,3e3,dc))); dv=near((1,2,3,8)); put(4,q[4],flat(.04,.17)*ss(4200,1200,dv)*(ss(2600,300,dw)+(.15 if k!='W' else .01))*(dw>60)*low)
    hill=ss(.05,.16,G9)*ss(.42*fk,.24*fk,Gm); put(5,q[5],hill*ss(1700,500,H)*(.25+ss(12e3,3e3,dv))*(dw>90)); put(6,q[6],(ss(2e3,600,dc)+.10)*(H>uniform_filter(H,25)+18)*ss(.35*fk,.15*fk,Gm))
    wildn=ss(3e3,8e3,dv) if not cold else 1.; put(9,q[9],ss(.03,.10,G9)*ss(.34*fk,.18*fk,Gm)*wildn*ss(2300,1200,H)*(dw>90)); cl=ss(.45,.8,Gm)*ss(.55,.30,G); put(10,q[10],cl*(.2+wildn)*ss(2600,1500,H)*(dw>50)); put(14,q[14],ss(.5,.9,Gm)*ss(.40,.22,G)*(ss(6e3,1e3,dw)+.05))
    put(15,q[15],ss(.30*fk,.12*fk,Gm)*(dw>120)*(.3+wildn)); put(13,q[13],ss(.24*fk,.10*fk,Gm)*(.15+wildn)*(dw>50)*ss(2300,900,H)*(1 if k!='W' else .3+wet3*2)); put(11,q[11],ss(.36*fk,.14*fk,Gm)*(dw>60)); put(12,q[12],ss(.02,.12,G9)*ss(.36*fk,.18*fk,Gm)*(dw>140)*(1 if k!='W' else .3+ss(9e3,1e3,dv)*3)); put(16,q[16],ss(.28*fk,.10*fk,Gm)*(dw>140)*(.2+ss(5e3,800,dv)*(dv>400)))
    P=np.array(seen); print(k,'放好',len(P),round(time.time()-t0,1),flush=True)
    # ---------- 路 ----------
    E=ctypes.CDLL('build/erode.so'); f4=np.ctypeslib.ndpointer('f4',flags='C'); i4=np.ctypeslib.ndpointer('i4',flags='C'); E.route.argtypes=[ctypes.c_int,ctypes.c_float,f4,f4,ctypes.c_int,ctypes.c_int,i4,ctypes.c_float]; E.route.restype=ctypes.c_int
    mul=np.ones((n,n),'f4'); mul[(dr<np.maximum(wr*.5,C*.55))&(wr>7)]=5.; mul[wet]=1e7 if not cold else 1.6; mul[(ds<C)&land]=2.; Hc=np.ascontiguousarray(H,'f4'); cell=lambda x,z:(int(np.clip((z+HALF)/C-j0,1,n-2)))*n+int(np.clip((x+HALF)/C-i0,1,n-2)); buf=np.empty(200000,'i4'); road=np.zeros(n*n,bool); PL=[]
    def link(a,b,w,join=True):
        s,t=cell(P[a,0],P[a,1]),cell(P[b,0],P[b,1]); q=E.route(n,C,Hc,mul,s,t,buf,.24)
        if q<2: return False
        c=buf[:q][::-1].copy(); 
        if join:
            hit=np.nonzero(road[c])[0]
            if len(hit): c=c[:max(2,hit[0]+1)]
        # 已经有路的那几段不再铺
        run=[]; 
        for i in c:
            if road[i]:
                if len(run)>1: run.append(i); PL.append((run,w)); 
                run=[i]
            else: run.append(i)
        if len(run)>1: PL.append((run,w))
        for i in c:
            road[i]=True; mul.ravel()[i]=min(mul.ravel()[i],.32 if mul.ravel()[i]<2 else .8)
        return True
    big=[i for i in range(len(P)) if P[i,6] in ((1,2) if not cold else (17,))]; 
    if len(big)>3:
        D=Delaunay(P[big][:,:2]); ed=set()
        for tri in D.simplices:
            for u,v in ((0,1),(1,2),(2,0)): ed.add(tuple(sorted((big[tri[u]],big[tri[v]]))))
        Q=P[big][:,:2]; keep=[]
        for a,b in ed:
            d=np.hypot(*(P[a,:2]-P[b,:2])); m=np.maximum(np.hypot(*(Q-P[a,:2]).T),np.hypot(*(Q-P[b,:2]).T)); 
            if d<46e3 and (m[m>1]>=d*.985).all(): keep.append((d,a,b))
        keep.sort(); nb=sum(link(a,b,5.2 if P[a,6]==1 or P[b,6]==1 else 4.2,False) for d,a,b in keep); print(k,'大路',nb,len(keep),round(time.time()-t0,1),flush=True)
    core=[i for i in range(len(P)) if P[i,6] in ((3,8) if not cold else (9,))]; done=[i for i in big]
    def grow(ids,w,lim):
        c=0
        while ids:
            Q=np.array([P[i,:2] for i in done]) if done else P[ids[:1],:2]; d,j=cKDTree(Q).query(P[ids][:,:2]); o=int(np.argmin(d)); a=ids.pop(o)
            if done and d[o]<lim: c+=link(a,done[int(j[o])],w)
            done.append(a)
        return c
    if not cold:                                                             # 上香的路：剧情里的山，从最近的镇子一路修上去
        for i in [i for i in range(len(P)) if P[i,6]==18]: b=min(done,key=lambda j: np.hypot(*(P[j,:2]-P[i,:2]))); print(k,'上香路',link(i,b,4.2),round(np.hypot(*(P[b,:2]-P[i,:2]))/1000,1),'公里'); done.append(i)
    print(k,'村路',grow(core,3.,9000 if not cold else 15000),round(time.time()-t0,1),flush=True); rest=[i for i in range(len(P)) if P[i,6] in ((4,5,7,14) if not cold else (18,))]; print(k,'小路',grow(rest,2.3,5200),flush=True)
    if cold: far_=[i for i in range(len(P)) if P[i,6]==13][::2]; print(k,'雪路',grow(far_,2.,5200),flush=True)
    # 折线 → 弯顺、量高、过河的地方架桥
    LP=[];LT=[];BR=[]
    for c,w in PL:
        c=np.array(c); x=(c%n+i0+.5)*C-HALF; z=(c//n+j0+.5)*C-HALF
        if len(x)>4: x[1:-1]=.25*x[:-2]+.5*x[1:-1]+.25*x[2:]; z[1:-1]=.25*z[:-2]+.5*z[1:-1]+.25*z[2:]
        x,z=curve((x,z),.12,95.); 
        # 细分到三十米以内量高
        d=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]; m=max(2,int(d[-1]/26)+1); u=np.linspace(0,d[-1],m); xu,zu=np.interp(u,d,x),np.interp(u,d,z); v=np.empty((m,3),'f4'); sw=np.full(m,-9e9); tx,tz=np.gradient(xu),np.gradient(zu); tl=np.hypot(tx,tz)+1e-9; tx/=tl; tz/=tl
        for i in range(m):
            L.tiles(xu[i]-19,zu[i]-19,xu[i]+19,zu[i]+19); a=L.at(xu[i],zu[i],24.); v[i]=(a[0],a[1],a[4])
            for q in (-14,14):
                a=L.at(xu[i]-tz[i]*q,zu[i]+tx[i]*q,24.)
                if a[1]>a[0]: sw[i]=max(sw[i],a[1])
        y=v[:,0].astype('f8'); wl=v[:,1]; ov=(wl>y+.25); st=d[-1]/(m-1); y=np.where(ov,np.nan,np.maximum(y,wl+1.1)); 
        if np.isnan(y).all(): continue
        i_=np.arange(m); g=~np.isnan(y); y=np.interp(i_,i_[g],y[g]); yb=y.copy(); y=gaussian_filter1d(y,max(1.,70/st),mode='nearest'); 
        for q in range(40):
            dy=np.diff(y); lim=.20*st; e=np.clip(np.abs(dy)-lim,0,None)*np.sign(dy)*.5; 
            if np.abs(e).max()<.05: break
            y[:-1]+=e; y[1:]-=e
        y=np.maximum(y,sw+1.)                                               # 贴着水走的路，别比水面低
        T_=np.full(m,1,'u1'); j=0
        while j<m:
            if ov[j]:
                e=j
                while e+1<m and ov[e+1]: e+=1
                a,b=max(0,j-1),min(m-1,e+1); top=max(float(wl[a:b+1].max())+1.5+.012*(b-a)*st,min(y[a],y[b])); y[a:b+1]=np.maximum(y[a:b+1],top)
                if b>a:
                    T_[a:b]=3; BR.append([(xu[a]+xu[b])/2,(zu[a]+zu[b])/2,top,np.hypot(xu[b]-xu[a],zu[b]-zu[a])/2,np.arctan2(xu[b]-xu[a],zu[b]-zu[a]),w,20,rg.integers(1,2**30)])
                j=e+1
            else: j+=1
        # 直的地方少留几个点
        kp=[0]
        for i in range(1,m-1):
            a=kp[-1]; dx,dz=xu[i+1]-xu[a],zu[i+1]-zu[a]; l=np.hypot(dx,dz)+1e-6; t=np.arange(a+1,i+1); off=np.abs((xu[t]-xu[a])*dz-(zu[t]-zu[a])*dx)/l; s=((xu[t]-xu[a])*dx+(zu[t]-zu[a])*dz)/l; hy=y[a]+(y[i+1]-y[a])*s/l
            if off.max()>1.4 or np.abs(hy-y[t]).max()>.45 or T_[i]!=T_[a] or T_[i-1]!=T_[i] or u[i+1]-u[a]>120: kp.append(i)
        kp.append(m-1); kp=np.array(kp); p=np.stack([xu[kp],zu[kp],y[kp],np.full(len(kp),w)],1); tt=T_[kp].copy(); tt[-1]|=128; LP.append(p); LT.append(tt)
    A=np.concatenate(LP); B=np.concatenate(LT); print(k,'路点',len(A),'桥',len(BR),'公里',round(sum(np.hypot(*np.diff(p[:,:2],axis=0).T).sum() for p in LP)/1000),round(time.time()-t0,1),flush=True)
    # 村镇、寨子朝着路；庙、洞朝着山下；渔村朝着水
    q=A[(B&127)==1]; TT=cKDTree(q[:,:2]); 
    for s in P:
        x,z,y,rad,t=s[0],s[1],s[2],s[3],int(s[6]); g=max(12.,rad*.8); hx=(water(x+g,z)[0]-water(x-g,z)[0]),(water(x,z+g)[0]-water(x,z-g)[0]); down=np.arctan2(-hx[0],-hx[1])
        if t in (10,14,5,16,12): s[4]=down; continue
        if t==8:
            b=[np.sin(a)*1j+np.cos(a) for a in np.arange(0,6.28,.4) if (lambda v: v[1]>v[0]+.2)(water(x+np.sin(a)*rad*1.3,z+np.cos(a)*rad*1.3))]; s[4]=np.angle(sum(b)) if b else down; continue
        d,j=TT.query((x,z),k=6); a,b=q[j[0]],q[j[1]]; v=b[:2]-a[:2]
        if d[0]<rad*2.2 and np.hypot(*v)<400: s[4]=np.arctan2(v[0],v[1])
        else: s[4]=rg.uniform(0,6.283)
    # 路边：驿站、井、红绳结
    ex=[]; Sx=np.array([(s[0],s[1],s[3]) for s in P]); 
    def spot(x,z,rad,sep,t):
        d=np.hypot(Sx[:,0]-x,Sx[:,1]-z); 
        if (d<Sx[:,2]+rad+30).any(): return False
        if ex: 
            e=np.array([(o[0],o[1],o[3],o[6]) for o in ex]); d=np.hypot(e[:,0]-x,e[:,1]-z)
            if (d<e[:,2]+rad+12).any() or (d[e[:,3]==t]<sep).any(): return False
        return True
    inn={'S':110,'E':54,'W':70,'N':0}[k]; ord_=rg.permutation(len(q)-1)
    for t,num,sep,wmin in ((7,inn,6500,4.),(12,{'S':40,'E':24,'W':46,'N':0}[k],5200,0),(0,{'S':190,'E':130,'W':140,'N':150}[k],2300,0)):
        got=0; rad=R0[t]
        for i in ord_:
            if got>=num: break
            a,b=q[i],q[i+1]; v=b[:2]-a[:2]; l=np.hypot(*v)
            if l<1 or l>200 or a[3]<wmin: continue
            sd=rg.choice([-1,1]); nx,nz=v[1]/l*sd,-v[0]/l*sd; off=a[3]/2+rad+(3.5 if t!=0 else 1.2); x,z=a[0]+nx*off,a[1]+nz*off; w=water(x,z)
            if w[1]>w[0]-1 or w[6]>.30 or not spot(x,z,rad,sep,t): continue
            ex.append([x,z,float(a[2]) if t==7 else w[0],rad,np.arctan2(-nx,-nz),SR[t],t,rg.integers(1,2**30)]); got+=1
        print(k,'路边',t,got,flush=True)
    # 离路远的地方也有几个红绳结：山顶、水边
    got=0; sc=(mine&(Gm<.35)&(dw>30)).ravel(); id_=rg.permutation(np.nonzero(sc)[0])
    for i in id_[:9000]:
        if got>=70: break
        x,z=X[i%n]+rg.uniform(-50,50),Z[i//n]+rg.uniform(-50,50)
        if TT.query((x,z))[0]<1500 or not spot(x,z,5,5200,0): continue
        w=water(x,z)
        if w[1]>w[0]-.5: continue
        ex.append([x,z,w[0],5,rg.uniform(0,6.283),SR[0],0,rg.integers(1,2**30)]); got+=1
    O=np.concatenate([P,np.array(ex),np.array(BR)]) if BR else np.concatenate([P,np.array(ex)]); print(k,'共',len(O),round(time.time()-t0,1),flush=True); return k,O,A,B
if __name__=='__main__':
    ks=sys.argv[1] if len(sys.argv)>1 else 'NSEW'
    with Pool(len(ks)) as p: res=p.map(run,list(ks))
    O=np.concatenate([r[1] for r in res]); A=np.concatenate([r[2] for r in res]); B=np.concatenate([r[3] for r in res]); 
    if len(ks)==4: np.save('build/world/sites.npy',O); np.savez('build/world/roads.npz',P=A.astype('f4'),T=B)
    else: np.savez('build/world/part_'+ks+'.npz',O=O,A=A,B=B)
    print('地点',len(O),np.bincount(O[:,6].astype(int)),'路点',len(A))
