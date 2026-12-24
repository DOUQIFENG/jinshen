"""山道的几何：地面、石阶、平台护墙、栏杆、牌坊、石桥、亭子、石壁、冰溪、树 → build/road.pkl。python tools/road_build.py"""
import sys,time,pickle,json; sys.path.insert(0,'tools')
_s=open('tools/ground_build.py').read(); exec(compile(_s[:_s.index('g=lambda a,b,n,p')],'ground','exec'))
import road as RD, kit
from road import *; from sdf import worley,simplify,vnorm
t0=time.time(); O={}; KS={c:Kit() for c in 'abcdw'}; J=dict(lamps=[],glow=[],trees=[],signs=[],stand=[],round=[]); RG=np.random.default_rng(21); SG=json.load(open('build/signs.json'))
H=lambda x,z: float(ground(np.array([[float(x)]]),np.array([[float(z)]]),terr)[0,0])
def yawm(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def place(K,sub,pos,yaw=0.,sc=1.):
    R=yawm(yaw); p=np.asarray(pos,float)
    for m,(v,n,uv,f,c) in (sub.get() if isinstance(sub,Kit) else sub).items(): K.raw(m,v*sc@R.T+p,n@R.T,uv,f,c)
AR={a[0]:a for a in AREAS}; FL={f[0]:f for f in FLY}; ROCK=(1,1,1)
# ---------- 地面 ----------
CELL=.72; xs=np.arange(-69,42,CELL); zs=np.arange(24.6,242,CELL); X,Z=np.meshgrid(xs,zs,indexing='ij'); R=reach(X,Z); hh=lambda X,Z: ground(X,Z,terr)-1.6*ss(12.2,14.6,reach(X,Z)); v,n,f=gridmesh(xs,zs,hh); rc=R.ravel()[f].max(1); f=f[rc<14.9]
pv=np.zeros(X.size); nz3=noise(X,Z,.28,4,41.).ravel()
for a,w in (('fore',1.),('half',1.),('mid',1.),('mouth',.95),('rest',.8),('foot',.0),('tomb',1.),('turn',1.)): pv=np.maximum(pv,w*ss(.12,-.10,rect(X,Z,AR[a]).ravel()))
d,_,_,_=line(X,Z,np.array([(-26.4,236.,0),(-28.4,214.,0)])); pv=np.maximum(pv,ss(2.7,2.1,d.ravel()+nz3*.8)*ss(238,230,Z.ravel())*.85); dw,_,_,_=line(X,Z,WOOD); wn=np.zeros(X.size); wn=np.maximum(wn,ss(1.5,.5,dw.ravel()+nz3*.5)); wn=np.maximum(wn,ss(1.9,.6,d.ravel()+nz3*.6)*.8)
SP=np.array([(p[0],p[1],p[2]) for p in spine()]); ds,_,_,_=line(X,Z,SP); wn=np.maximum(wn,ss(2.2,.7,ds.ravel()+nz3*1.1)*.75)
for q,m in ((EAST,.8),(BANK,.7),(WLINK,.9),(TOMBP,.9)): wn=np.maximum(wn,ss(1.4,.4,line(X,Z,q)[0].ravel()+nz3*.6)*m)
C=np.stack([pv,wn,np.clip(.5+nz3,0,1)],1); u,i=np.unique(f,return_inverse=True); f=i.reshape(-1,3); v,n,C=v[u],n[u],C[u]; zc=v[f].mean(1)[:,2]
xc=v[f].mean(1)[:,0]; wz=(xc<-27.)&(zc>90.)&(zc<171.)
for c,(a,b) in dict(a=(184,300),b=(134,184),c=(74,134),d=(0,74),w=(0,300)).items(): k=f[(zc>=a)&(zc<b)&(wz if c=='w' else ~wz)]; q,i=np.unique(k,return_inverse=True); O.setdefault(c,{})['road']=(v[q],n[q],v[q][:,[0,2]]/6.,i.reshape(-1,3),C[q])
print('路面',len(v),len(f),round(time.time()-t0,1),flush=True)
# 远处的山坡（院子南边这一片整个换掉）
gx=np.concatenate([np.linspace(-300,-78,16),np.arange(-74,62,3.4),np.linspace(66,300,18)]); gz=np.concatenate([[24.3],np.arange(26.5,252,3.4),np.linspace(258,470,14)])
def gridm(xs,zs,h,e):
    v,n,f=gridmesh(xs,zs,h); X,Z=np.meshgrid(xs,zs,indexing='ij'); n=np.stack([-(h(X+e,Z)-h(X-e,Z))/(2*e),np.ones_like(X),-(h(X,Z+e)-h(X,Z-e))/(2*e)],-1).reshape(-1,3); return v,n/np.linalg.norm(n,axis=1,keepdims=True),f
def far(X,Z): k=ss(38,120,reach(X,Z))*ss(24.3,34,Z); o=terr(X,Z); a=rough_ground(X,Z,terr); e=ss(24.3,31,Z); ins=(np.abs(X)<24.6); a=np.where(ins,a,o*(1-e)+a*e); return np.where(k>0,a*(1-k)+np.minimum(o,34)*k,a)
v,n,f=gridm(gx,gz,far,1.6); O['s']=dict(snowS=(v,n,v[:,[0,2]]/5.,f,None)); print('南坡',len(f),round(v[:,1].min()),round(v[:,1].max()),flush=True)
# ---------- 石阶 ----------
def along(F): a,b=np.array(F[1]),np.array(F[2]); d=np.array([b[0]-a[0],0,b[1]-a[1]]); L=np.linalg.norm(d); d/=L; r=np.array([-d[2],0,d[0]]); return a,b,d,r,L
def steps(K,F,seed):
    r_=np.random.default_rng(seed); a,b,d,r,L=along(F); hw=F[3]; rise=b[2]-a[2]; m=int(round(rise/.172)); tr=L/m; o0=np.array([a[0],0,a[1]]); up=np.array([0,1,0.])
    for i in range(m):
        cut=[-hw]; 
        while cut[-1]<hw-1.4: cut.append(min(hw,cut[-1]+r_.uniform(1.35,2.5)))
        if hw-cut[-1]>.01: cut[-1]=hw
        for q0,q1 in zip(cut[:-1],cut[1:]):
            nx=max(2,int(np.ceil((q1-q0)/.62))); o=np.linspace(q0+.006,q1-.006,nx+1); dy=r_.uniform(-.008,.008); df=r_.uniform(-.016,.016); tw=r_.uniform(-.007,.007); tl=r_.uniform(-.005,.005); col=np.ones(3)*r_.uniform(.80,1.12); y=a[2]+(i+1)*rise/m+dy+tl*(o-(q0+q1)/2)-.026*np.exp(-(o/1.15)**2); t=i*tr+df+tw*(o-(q0+q1)/2); bv=.020; w=lambda oo,tt,yy: o0+np.outer(oo,r)+np.outer(tt,d)+np.outer(yy,up); uo=r_.uniform(0,3); vo=r_.integers(0,6)*.5+.07
            rows=[(t,y-.20,-d,.0),(t,y-bv,-d,.20),(t+bv,y,up,.225),(t+tr+.05,y+.012,up,.225+tr)]
            for (t1,y1,n1,v1),(t2,y2,n2,v2),nm in ((rows[0],rows[1],-d),(rows[1],rows[2],nz(up-d)),(rows[2],rows[3],up)):
                P=np.vstack([w(o,t1,y1),w(o,t2,y2)]); k=np.arange(nx); K.raw('block',P,np.tile(nm,(2*nx+2,1)),np.vstack([np.stack([(o+uo)/3,np.full(nx+1,(v1+vo)/3)],1),np.stack([(o+uo)/3,np.full(nx+1,(v2+vo)/3)],1)]),np.vstack([np.stack([k,k+1,k+nx+2],1),np.stack([k,k+nx+2,k+nx+1],1)]),col)
    # 两边的垂带
    for s in (-1,1):
        x=s*(hw+.24); k=max(2,int(L/2.3)); 
        for j in range(k):
            t1,t2=j*L/k+.004,(j+1)*L/k-.004; e=r_.uniform(-.012,.012); P=[o0+r*(x+e)+d*t+up*(a[2]+rise*t/L+.13) for t in (t1,t2)]; K.beam('block',P[0],P[1],.50,.62,np.ones(3)*r_.uniform(.84,1.1),uvs=3.,bev=.028,sub=.9)
        K.box('block',o0+r*x-d*.24+up*(a[2]+.12),(.29,.34,.29),yawm(np.arctan2(d[0],d[2])),uvs=3.,bev=.04)
    return m
for c,k,s in (('a','f1',1),('c','f2a',2),('c','f2b',3),('d','f3',4),('w','f4',5),('b','f5',6)): print(k,steps(KS[c],FL[k],s),'级',end=' ',flush=True)
# 一条线上往下砌的护墙：P 是墙头各点，out 朝外
def skirt(K,a,b,yt,yb,out,sub=1.1,bat=.10):
    """a b: (x,z)；yt 墙头高（数或两端），yb(x,z) 墙脚高"""
    a=np.array(a,float); b=np.array(b,float); L=np.hypot(*(b-a)); nx=max(1,int(np.ceil(L/sub))); u=np.linspace(0,1,nx+1); p=a+np.outer(u,b-a); top=np.interp(u,[0,1],np.broadcast_to(np.asarray(yt,float),2)); bot=np.minimum(top-.3,np.array([yb(*q) for q in p])); ny=max(1,int(np.ceil((top-bot).max()/sub))); w=np.linspace(0,1,ny+1); out=nz(np.array([out[0],0,out[1]])); V_=[];U_=[]
    for j in w: y=top+(bot-top)*j; V_.append(np.stack([p[:,0]+out[0]*bat*(top-y),y,p[:,1]+out[2]*bat*(top-y)],1)); U_.append(np.stack([u*L/3,y/3],1))
    V_=np.vstack(V_); i=(np.arange(ny)[:,None]*(nx+1)+np.arange(nx)).ravel(); K.raw('block',V_,np.tile(nz(out+V(0,bat,0)),(len(V_),1)),np.vstack(U_),np.vstack([np.stack([i,i+1,i+nx+2],1),np.stack([i,i+nx+2,i+nx+1],1)]))
def rail(K,a,b,y0,y1=None,post=2.1,seed=0):
    """石栏杆：望柱、寻杖、栏板。两端高度可以不一样"""
    y1=y0 if y1 is None else y1; a=V(a[0],y0,a[1]);b=V(b[0],y1,b[1]); L=np.linalg.norm(b-a); d=(b-a)/L; h=nz(V(d[0],0,d[2])); m=max(1,int(round(L/post))); R=np.stack([h,[0,1,0],np.cross(h,[0,1,0])],1); R2=np.stack([d,nz(np.cross(np.cross(d,[0,1,0]),d)),nz(np.cross(d,[0,1,0]))],1); r_=np.random.default_rng(seed)
    for i in range(m+1): p=a+d*L*i/m; c=np.ones(3)*r_.uniform(.85,1.1); K.box('block',p+V(0,.60,0),(.135,.62,.135),R,c,uvs=3.,bev=.022); K.lathe('block',p+V(0,1.22,0),[(.105,0),(.150,.045),(.105,.09),(.135,.13),(.165,.22),(.140,.33),(.055,.42),(0,.44)],9,c,uvs=3.)
    for i in range(m): p=a+d*L*(i+.5)/m; q=L/m/2-.125; c=np.ones(3)*r_.uniform(.85,1.1); K.box('block',p+V(0,.96,0),(q,.070,.085),R2,c,uvs=3.,bev=.026); K.box('block',p+V(0,.44,0),(q,.29,.052),R2,c,uvs=3.,bev=.018); K.box('block',p+V(0,.44,0),(q*.80,.18,.074),R2,c*.94,uvs=3.,bev=.020); K.lathe('block',p+V(0,.73,0),[(.075,0),(.10,.06),(.06,.12),(.09,.17)],7,c,uvs=3.)
def snowbar(K,a,b,w,h,seed=0,gap=.35):
    """横着的石头上压着的一条雪：两头薄、鼓背、有断口"""
    a=V(*a);b=V(*b); L=np.linalg.norm(b-a); m=max(3,int(L/.30)); u=np.linspace(0,1,m+1); d=(b-a)/L; s=nz(np.cross([0,1,0],d)); q=fbm(np.stack([u*L*1.1,np.full(m+1,seed*7.3),u*0],1),1.,4); k=ss(-gap,.05,q)*ss(0,.10,u*L)*ss(0,.10,(1-u)*L); q2=fbm(np.stack([u*L*2.3,np.full(m+1,seed*3.1+5),u*0],1),1.,3); P=[]
    for e,z in ((-1.,-.012),(-.86,.55),(-.40,.96),(.30,1.),(.84,.60),(1.,-.012)): P.append(a+np.outer(u*L,d)+np.outer(e*w*(.55+.45*k)*(1+.18*q2),s)+np.outer(h*z*k*(1+.5*q),[0,1,0])-np.outer((1-k)*.03,[0,1,0]))
    P=np.stack(P,1); ne=6; g=lambda i,j: i*ne+j; f=[]
    for i in range(m):
        if max(k[i],k[i+1])<.02: continue
        for j in range(ne-1): f+=[[g(i,j),g(i+1,j),g(i+1,j+1)],[g(i,j),g(i+1,j+1),g(i,j+1)]]
    if not f: return
    P=P.reshape(-1,3); f=np.array(f); nn=vnorm(P,f); 
    if nn[:,1].sum()<0: nn=-nn
    K.raw('snowc',P,nn,P[:,[0,2]]/5.,f)
# ---------- 平台：护墙、压边石、栏杆 ----------
def corner(A,u,v): c,s=rot(A[5]); x,z=u*A[3],v*A[4]; return (A[1]+x*c+z*s,A[2]-x*s+z*c)
def edge(K,A,p,q,fl=None,railon=True,wall=True,out=None,seed=0,post=2.1):
    """平台的一条边：p q 是边上的两点（世界坐标）"""
    y=A[6]; p=np.array(p);q=np.array(q); L=np.hypot(*(q-p)); d=(q-p)/L; m=max(1,int(round(L/1.6))); r_=np.random.default_rng(seed+5); R=yawm(np.arctan2(d[0],d[1])-np.pi/2)
    for i in range(m): c=p+d*L*(i+.5)/m; K.box('block',(c[0]-out[0]*.10,y-.10+r_.uniform(-.008,.008),c[1]-out[1]*.10),(L/m/2-.004,.145,.39),R,np.ones(3)*r_.uniform(.84,1.1),uvs=3.,bev=.022,sub=.9); c=c+d*(.5*L/m if i<m-1 else 0)*1.; K.box('block',(c[0]-out[0]*.80,y-.125+r_.uniform(-.006,.006),c[1]-out[1]*.80),(L/m/2-.004,.13,.30),R,np.ones(3)*r_.uniform(.80,1.05),uvs=3.,bev=.018,sub=.9)
    if wall: skirt(K,p+out*.26,q+out*.26,y-.05,lambda x,z: H(x+out[0]*1.4,z+out[1]*1.4)-.9,out)
    if railon: rail(K,p-out*.02,q-out*.02,y+.02,post=post,seed=seed); snowbar(K,(p[0],y+1.045,p[1]),(q[0],y+1.045,q[1]),.085,.055,seed)
def P2(x,z): return np.array([x,z],float)
W_,E_,N_,S_=P2(-1,0),P2(1,0),P2(0,-1),P2(0,1)
# 门前平台：西、南两面临空，南面留石阶口
A=AR['fore']; K=KS['d']; x0,x1,z0,z1=A[1]-A[3],A[1]+A[3],A[2]-A[4],A[2]+A[4]
edge(K,A,P2(x0,z0+.2),P2(x0,z1),out=W_,seed=1); edge(K,A,P2(x0,z1),P2(-7.75,z1),out=S_,seed=2); edge(K,A,P2(-.25,z1),P2(x1,z1),out=S_,seed=3); edge(K,A,P2(x1,z1),P2(x1,z0+8.),out=E_,seed=4)
edge(K,A,P2(-7.75,z1),P2(-.25,z1),out=S_,seed=21,railon=False,wall=False); edge(K,A,P2(x0,z0+.2),P2(x1,z0+.2),out=N_,seed=22,railon=False,wall=False); edge(K,A,P2(x1,z0+8.),P2(x1,z0+.2),out=E_,seed=23,railon=False,wall=False)
# 半山亭平台
A=AR['half']; K=KS['c']; x0,x1,z0,z1=A[1]-A[3],A[1]+A[3],A[2]-A[4],A[2]+A[4]
edge(K,A,P2(x0,77.9),P2(x0,z1),out=W_,seed=5); edge(K,A,P2(x0,z0),P2(x0,77.9),out=W_,seed=34,railon=False,wall=False); edge(K,A,P2(x0,z1),P2(-15.7,z1),out=S_,seed=6); edge(K,A,P2(-8.1,z1),P2(x1,z1),out=S_,seed=7,railon=False); edge(K,A,P2(x0,z0),P2(-14.7,z0),out=N_,seed=8)
edge(K,A,P2(-15.7,z1),P2(-8.1,z1),out=S_,seed=24,railon=False,wall=False); edge(K,A,P2(-14.7,z0),P2(x1,z0),out=N_,seed=25,railon=False,wall=False); edge(K,A,P2(x1,z1),P2(x1,z0),out=E_,seed=26,railon=False,wall=False)
A=AR['mid']; a_,b_=corner(A,-1,-1),corner(A,-1,1); dd=nz(np.array(a_)-np.array(b_)); edge(K,A,b_,a_,out=np.array([dd[1],-dd[0]]),seed=9,railon=False); a2_,b2_=corner(A,1,-1),corner(A,1,1); edge(K,A,b2_,a2_,out=-np.array([dd[1],-dd[0]]),seed=27,railon=False,wall=False); o_=np.array(a_)-np.array(b_); o_=o_/np.linalg.norm(o_); edge(K,A,a_,a2_,out=o_,seed=28,railon=False,wall=False); edge(K,A,b_,b2_,out=-o_,seed=29,railon=False,wall=False)
A=AR['mouth']; x0,x1,z0,z1=A[1]-A[3],A[1]+A[3],A[2]-A[4],A[2]+A[4]; K=KS['b']; edge(K,A,P2(x0,z0),P2(7.6,z0),out=N_,seed=10,railon=False); edge(K,A,P2(x0,z0),P2(x0,143.2),out=W_,seed=11); edge(K,A,P2(11.4,z1),P2(14.9,z1),out=S_,seed=12); edge(K,A,P2(14.9,z1),P2(19.1,z1),out=S_,seed=35,railon=False,wall=False); edge(K,A,P2(19.1,z1),P2(x1,z1),out=S_,seed=36); edge(K,A,P2(7.6,z0),P2(x1,z0),out=N_,seed=30,railon=False,wall=False); edge(K,A,P2(x1,z1),P2(x1,z0),out=E_,seed=31,railon=False,wall=False); edge(K,A,P2(x0,143.2),P2(x0,z1),out=W_,seed=32,railon=False,wall=False); edge(K,A,P2(x0,z1),P2(11.4,z1),out=S_,seed=33,railon=False,wall=False)
A=AR['tomb']; K=KS['w']; q=lambda u,w: np.array(corner(A,u,w)); c_,s_=rot(A[5]); nW,nE,nN,nS=P2(-c_,s_),P2(c_,-s_),P2(-s_,-c_),P2(s_,c_)
edge(K,A,q(-1,-1),q(-1,1),out=nW,seed=41); edge(K,A,q(-1,1),q(-.66,1),out=nS,seed=42); edge(K,A,q(-.66,1),q(-.26,1),out=nS,seed=43,railon=False,wall=False); edge(K,A,q(-.26,1),q(1,1),out=nS,seed=44,railon=False); edge(K,A,q(-1,-1),q(.40,-1),out=nN,seed=45); edge(K,A,q(.40,-1),q(1,-1),out=nN,seed=46,railon=False,wall=False); edge(K,A,q(1,-1),q(1,1),out=nE,seed=47,railon=False,wall=False)
A=AR['turn']; x0,x1,z0,z1=A[1]-A[3],A[1]+A[3],A[2]-A[4],A[2]+A[4]; edge(K,A,P2(x0,z0),P2(x0,z1),out=W_,seed=48); edge(K,A,P2(x0,z0),P2(-24.2,z0),out=N_,seed=49); edge(K,A,P2(-28.8,z1),P2(-24.3,z1),out=S_,seed=50); edge(K,A,P2(x0,z1),P2(-28.8,z1),out=S_,seed=51,railon=False,wall=False)
A=AR['rest']; K=KS['a']; 
for (a_,b_),o in (((corner(A,-1,1),corner(A,-1,-1)),W_),): edge(K,A,a_,b_,out=o,seed=13,railon=False)
# 石阶临空那一面：护墙、石柱、粗绳；绳上系着红布条
ROPE=[]
for k,c in (('f1','a'),('f2a','c'),('f2b','c'),('f3','d'),('f4','w'),('f5','b')):
    F=FL[k]; K=KS[c]; a,b,d,r,L=along(F); hw=F[3]; o0=np.array([a[0],0,a[1]])
    for s in ((-1,) if k not in ('f1','f4','f5') else (-1,1)):
        e=s*(hw+.44); g=lambda t: o0+r*e+d*t; m=int(np.ceil(L/6))
        for i in range(m): t1,t2=i*L/m,(i+1)*L/m; p,q=g(t1),g(t2); o=np.array([r[0],r[2]])*s; skirt(K,(p[0],p[2]),(q[0],q[2]),(a[2]+(b[2]-a[2])*t1/L+.12,a[2]+(b[2]-a[2])*t2/L+.12),lambda x,z: H(x+o[0]*1.3,z+o[1]*1.3)-.9,o)
        m=int(round(L/2.9)); T=[(i+.5)*L/m for i in range(m)]; prev=None; Rr=yawm(np.arctan2(d[0],d[2]))
        for i,t in enumerate(T):
            p=o0+r*s*(hw+.24)+d*t+V(0,a[2]+(b[2]-a[2])*t/L+.36,0); cc=np.ones(3)*RG.uniform(.82,1.08); K.box('block',p+V(0,.40,0),(.115,.52,.115),Rr,cc,uvs=3.,bev=.030); K.lathe('block',p+V(0,.92,0),[(.09,0),(.135,.04),(.10,.08),(.14,.15),(.125,.24),(.05,.31),(0,.32)],8,cc,uvs=3.)
            if prev is not None:
                q0,q1=prev+V(0,.70,0),p+V(0,.70,0); n_=8; Q=[q0+(q1-q0)*j/n_-V(0,.20*4*(j/n_)*(1-j/n_),0) for j in range(n_+1)]
                for j in range(n_):
                    zz=nz(Q[j+1]-Q[j]); xx=nz(np.cross([0,1,0],zz)); yy=np.cross(zz,xx); th=np.linspace(0,2*np.pi,6); ring=np.outer(np.cos(th),xx)+np.outer(np.sin(th),yy); vv=np.vstack([Q[j]+ring*.026,Q[j+1]+ring*.026]); ii=np.arange(5); K.raw('rope',vv,np.vstack([ring,ring]),np.stack([np.tile(th/6.28*.16,2),np.repeat([0,np.linalg.norm(Q[j+1]-Q[j])],6)],1),np.vstack([np.stack([ii,ii+1,ii+7],1),np.stack([ii,ii+7,ii+6],1)]))
                for j in RG.choice(np.arange(1,n_),2,replace=False): ROPE.append((Q[j],np.arctan2(zz[0],zz[2]),RG.uniform(.24,.46)))
            prev=p
print('平台、护墙、绳栏',round(time.time()-t0,1),flush=True)
# 布：红布条、布幡。顶点色 r=离挂点多远（飘多大），b=相位
def cloth(K,p,yaw,w,h,reg,nx=1,ny=3,amp=1.):
    u0,v0,u1,v1=SG[reg]; x=np.array([np.cos(yaw),0,-np.sin(yaw)]); P=[];U_=[];C_=[]; ph=RG.random()
    for j in range(ny+1):
        for i in range(nx+1): a,b=i/nx,j/ny; P.append(p+x*(a-.5)*w-V(0,b*h,0)); U_.append((u0+(u1-u0)*a,v1+(v0-v1)*b)); C_.append((b*amp,1,ph))
    n_=nz(np.cross(x,[0,1,0])); ii=(np.arange(ny)[:,None]*(nx+1)+np.arange(nx)).ravel(); q=K.m.setdefault('cloth',[[],[],[],[],[],0]); q[0].append(np.array(P)); q[1].append(np.tile(n_,(len(P),1))); q[2].append(np.array(U_)); q[3].append(np.vstack([np.stack([ii,ii+nx+1,ii+nx+2],1),np.stack([ii,ii+nx+2,ii+1],1)])+q[5]); q[4].append(np.array(C_)); q[5]+=len(P)
cof=lambda z,x=0.: 'w' if x<-27. and 90.<z<171. else 'a' if z>=184 else 'b' if z>=134 else 'c' if z>=74 else 'd'
for p,a,l in ROPE: cloth(KS[cof(p[2],p[0])],p,a+np.pi/2,.055,l,'red',1,3,.55)
def pole(x,z,reg,yaw,h=5.4,y=None):
    y=H(x,z) if y is None else y; K=KS[cof(z,x)]; b=.10*np.array([np.sin(yaw+1.2),0,np.cos(yaw+1.2)]); K.lathe('lacq',(x,y-.3,z),[(.055,0),(.050,h*.5),(.038,h+.3)],7,(.30,.20,.09),uvs=2.,sub=1.4); K.box('block',(x,y+.10,z),(.24,.20,.24),yawm(yaw),uvs=3.,bev=.05); x_=np.array([np.cos(yaw),0,-np.sin(yaw)]); K.beam('lacq',V(x,y+h-.18,z)-x_*.10,V(x,y+h-.18,z)+x_*.95,.035,.035,(.30,.20,.09),uvs=2.); cloth(K,V(x,y+h-.20,z)+x_*.50,yaw,.80,3.9,reg,3,12,1.); J['round'].append([x,z,.22])
# ---------- 小件 ----------
AX=np.array([[0,1,0],[-1,0,0],[0,0,1]],float)                                                # 把车出来的件放倒，轴朝 x
AZ=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)                                                # 轴朝 z
def band(K,x0,x1,y,h,t=.16,z=0.):
    xm,hw=(x0+x1)/2,(x1-x0)/2; K.box('lacq',(xm,y,z),(hw,h/2,t),col=TEAL,uvs=2.,bev=.014,sub=1.)
    for s in (1,-1): q=z+s*(t+.004); K.quad('paint',(xm-hw*s,y-h/2+.02,q),(xm+hw*s,y-h/2+.02,q),(xm+hw*s,y+h/2-.02,q),(xm-hw*s,y+h/2-.02,q),fit=(max(1,round(hw*2/1.7))/2,1),sub=.6)
def sign(K,reg,c,w,h,R=np.eye(3)):
    """一块带字的板：正面朝 R 的 +z"""
    u0,v0,u1,v1=SG[reg]; q=[(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)]; P=np.array([V(*c)+R@V(a,b,0) for a,b in q]); K.raw('sign',P,np.tile(R[:,2],(4,1)),[(u0,v0),(u1,v0),(u1,v1),(u0,v1)],[[0,1,2],[0,2,3]])
def owl(K,x,y,z,s,k=1.):
    """正脊两头的鸱吻"""
    for dx,dy,r in ((0,0,.42),(.02,.42,.40),(-.08,.84,.34),(-.28,1.18,.26),(-.58,1.34,.18),(-.80,1.24,.10)): K.lathe('tile',(x+dx*s*k,y+dy*k,z),[(r*.55*k,-.30*r*k*2),(r*.95*k,-.1*k),(r*.95*k,.12*k),(r*.5*k,.30*r*k*2)],8,uvs=2.)
def tiled(K,cx,cz,yr,ye,D,hr,he,over,lift=.32,out=.16,rd=.22,k=.42):
    """两坡小屋顶，带正脊、鸱吻、山花"""
    roof(K,cx,cz,[(0,(yr,0,hr,ye,D,he,lift,out)),(np.pi,(yr,0,hr,ye,D,he,lift,out))],step=.27,over=over); ridge(K,(cx-hr,yr+rd*.55,cz),(cx+hr,yr+rd*.55,cz),rd,rd*1.35,.05)
    for s in (1,-1):
        owl(K,cx+s*(hr+.02),yr+rd*1.1,cz,s,k); x=cx+s*(hr-.05); K.raw('lacq',[(x,ye+.05,cz+D*.80),(x,ye+.05,cz-D*.80),(x,yr,cz)],np.tile([s,0,0.],(3,1)),[(0,0),(.8,0),(.4,.5)],[[0,1,2]] if s>0 else [[0,2,1]],RED2)
        for z in (1,-1):
            f=slope(yr,0,hr,ye,D,he,lift,out); P=f(np.full(6,1. if s>0 else 0.),np.linspace(0,1,6)); P=np.stack([P[:,0]+cx,P[:,1]+.07,P[:,2]*z+cz],1)
            for i in range(5): K.beam('tile',P[i],P[i+1],.15,.17,uvs=2.)
    f=slope(yr,0,hr,ye,D,he,lift,out)
    for z in (1,-1):
        u=np.linspace(.03,.97,9); a=f(u,np.full(9,.42)); 
        for i in range(8): p,q=a[i],a[i+1]; snowbar(K,(p[0]+cx,p[1]+.02,p[2]*z+cz),(q[0]+cx,q[1]+.02,q[2]*z+cz),D*.36,.05,seed=i+z*3+cx,gap=.5)
def paifang():
    K=Kit()
    for x,h in ((-4.75,4.05),(-2.4,5.95),(2.4,5.95),(4.75,4.05)):
        K.lathe('lacq',(x,1.0,0),[(.235,0),(.240,h*.35),(.215,h-1.0)],18,RED,uvs=2.,sub=.55); K.box('block',(x,.60,0),(.37,.62,.37),uvs=3.,bev=.05,sub=.6); K.box('block',(x,1.27,0),(.41,.075,.41),uvs=3.,bev=.03); K.box('block',(x,.04,0),(.50,.12,.98),uvs=3.,bev=.03); K.box('lacq',(x,.98,0),(.385,.045,.385),col=DARKW,uvs=2.)
        for s in (1,-1):
            K.box('block',(x,.28,s*.64),(.17,.16,.29),uvs=3.,bev=.03); K.lathe('block',(x-.145,.80,s*.66),[(0,0),(.24,0),(.30,.025),(.345,.03),(.345,.26),(.30,.265),(.24,.29),(0,.29)],20,uvs=3.,R=AX); K.lathe('block',(x-.16,.80,s*.66),[(0,0),(.11,.0),(.13,.03),(.13,.29),(.11,.32),(0,.32)],12,uvs=3.,R=AX)
            for q in np.arange(0,6.28,.449): K.box('block',(x,.80+.322*np.sin(q),s*.66+.322*np.cos(q)),(.15,.020,.020),uvs=3.)
    band(K,-2.4,2.4,4.25,.42); band(K,-2.4,2.4,5.62,.46); K.box('lacq',(0,5.93,0),(2.75,.075,.24),col=BLUE,uvs=2.,sub=1.)
    for s in (1,-1):
        a,b=sorted((2.4*s,4.75*s)); band(K,a,b,2.95,.34); band(K,a,b,3.86,.38); K.box('lacq',((a+b)/2,3.40,0),(1.06,.26,.07),col=RED,uvs=2.,bev=.01); K.box('lacq',((a+b)/2,4.09,0),(1.40,.05,.21),col=BLUE,uvs=2.)
        for z in (1,-1):
            for i in range(3): K.box('gold',((a+b)/2+(i-1)*.62,3.40,z*.075),(.21,.15,.008),yawm(0),GOLDC,bev=.004)
            for i in range(3): dougong(K,((a+b)/2+(i-1)*.98,4.14,z*.10),0 if z>0 else np.pi,.50)
    R0,R1=np.eye(3),yawm(np.pi)
    for R,reg in ((R0,'回头是岸'),(R1,'莫问来路')):
        z=R[2,2]; t=np.array([[1,0,0],[0,.985,.17],[0,-.17,.985]]); Q=R@t; c=V(0,4.93,.23*z); K.box('lacq',c-Q[:,2]*.03,(1.40,.44,.035),Q,(.03,.05,.09),uvs=2.); sign(K,reg,c+Q[:,2]*.012,2.66,.80,Q)
        for o,h in (((0,.45,.0),(1.50,.055,.06)),((0,-.45,.0),(1.50,.055,.06)),((1.46,0,.0),(.055,.50,.06)),((-1.46,0,.0),(.055,.50,.06))): K.box('gold',c+Q@V(*o),h,Q,GOLDC,bev=.018)
    for x,reg in ((2.4,'ca'),(-2.4,'cb')): K.box('lacq',(x,2.62,.245),(.185,1.18,.022),col=(.05,.03,.02),uvs=2.); sign(K,reg,(x,2.62,.270),.335,2.30)
    for z in (1,-1):
        for i in range(6): dougong(K,(-2.35+.94*i,6.0,z*.12),0 if z>0 else np.pi,.60)
    K.box('lacq',(0,6.25,0),(2.6,.26,.06),col=(.30,.045,.035),uvs=2.); tiled(K,0,0,7.72,6.62,1.42,2.72,3.18,1.0); 
    for s in (1,-1): K.box('lacq',(3.65*s,4.42,0),(1.2,.22,.05),col=(.30,.045,.035),uvs=2.); tiled(K,4.22*s,0,5.52,4.66,1.12,1.32,1.72,.80,lift=.24,k=.34,rd=.18)
    return K
a,b,d,r,L=along(FL['f1']); PFW=a[[0,2,1]]*1.; pp=V(a[0],-47.02,a[1])-d*2.0; PY=np.arctan2(-d[0],-d[2]); place(KS['a'],paifang(),pp,PY); Rp=yawm(PY)
for x in (-4.75,-2.4,2.4,4.75): q=pp+Rp@V(x,0,0); J['round'].append([q[0],q[2],.52])
for x,y in ((-1.55,3.62),(1.55,3.62),(-3.6,2.40),(3.6,2.40)): q=pp+Rp@V(x,y,0); J['stand'].append(['redlamp',q[0],q[1],q[2],PY,.62]); J['lamps'].append([q[0],q[1]-.1,q[2],60,1]); J['glow'].append([q[0],q[1],q[2],2.4,1])
J['gate']=[*map(float,pp),float(PY)]
# 亭子：四柱攒尖，三面坐栏
def ting():
    K=Kit(); K.box('block',(0,.10,0),(2.95,.24,2.95),uvs=3.,bev=.04,sub=.8); K.box('block',(0,.28,0),(2.72,.10,2.72),uvs=3.,bev=.03,sub=.8); K.box('block',(0,.06,3.16),(1.1,.10,.24),uvs=3.,bev=.03)
    for x in (-2.02,2.02):
        for z in (-2.02,2.02): K.lathe('block',(x,.38,z),[(.29,0),(.29,.06),(.24,.10),(.21,.17)],14,uvs=3.); K.lathe('lacq',(x,.54,z),[(.165,0),(.168,1.2),(.150,2.55)],14,RED,uvs=2.,sub=.6)
    for s in (1,-1):
        for h,y in ((.26,2.95),(.10,2.55)): K.box('lacq',(0,y,2.02*s),(2.2,h/2,.075),col=TEAL if h>.2 else RED2,uvs=2.,sub=1.); K.box('lacq',(2.02*s,y,0),(.075,h/2,2.2),col=TEAL if h>.2 else RED2,uvs=2.,sub=1.)
        for t in (1,-1): K.quad('paint',(-1.85*t,2.84,2.02*s+.080*t),(1.85*t,2.84,2.02*s+.080*t),(1.85*t,3.06,2.02*s+.080*t),(-1.85*t,3.06,2.02*s+.080*t),fit=(1.5,1),sub=.7); K.quad('paint',(2.02*s+.080*t,2.84,1.85*t),(2.02*s+.080*t,2.84,-1.85*t),(2.02*s+.080*t,3.06,-1.85*t),(2.02*s+.080*t,3.06,1.85*t),fit=(1.5,1),sub=.7)
        for i in range(-5,6): 
            for ax in (0,1): p=V(i*.36,2.75,2.02*s) if ax==0 else V(2.02*s,2.75,i*.36); K.box('lacq',p,(.018,.13,.018),col=RED2,uvs=2.)
        for x in (-2.02,2.02):                                                                 # 雀替
            for q in range(3): K.box('lacq',(x-np.sign(x)*(.22+.17*q),2.44-.0*q+(.02*q),2.02*s),(.10,.075-.018*q,.03),col=BLUE if q%2 else TEAL,uvs=2.); K.box('lacq',(2.02*s,2.44+.02*q,x-np.sign(x)*(.22+.17*q)),(.03,.075-.018*q,.10),col=BLUE if q%2 else TEAL,uvs=2.)
    for A in (np.pi/2,np.pi,-np.pi/2):                                                          # 坐栏：北、西、南（东… 出入口朝 +z）
        R=yawm(A); K.box('lacq',R@V(0,.82,2.02),(1.86,.035,.20),R,RED2,uvs=2.,bev=.01,sub=1.); K.box('lacq',R@V(0,1.24,2.22),(1.86,.030,.030),R,RED2,uvs=2.)
        for i in range(-6,7): p0,p1=R@V(i*.29,.84,2.14),R@V(i*.29,1.23,2.23); K.beam('lacq',p0,p1,.026,.026,RED2,uvs=2.)
        for i in (-1.2,0,1.2): K.box('lacq',R@V(i,.60,2.02),(.05,.20,.05),R,RED2,uvs=2.)
    for a in range(4):
        R=yawm(a*np.pi/2)
        for x in (-1.0,0,1.0): dougong(K,R@V(x,3.08,2.05),a*np.pi/2,.46)
        c=yawm(a*np.pi/2+np.pi/4); dougong(K,c@V(0,3.08,2.86),a*np.pi/2+np.pi/4,.56)
    sd=(5.55,.10,.10,3.62,3.05,3.05,.52,.30); roof(K,0,0,[(a*np.pi/2,sd) for a in range(4)],step=.27,over=1.15); f=slope(*sd)
    for a in range(4):
        R=yawm(a*np.pi/2); P=f(np.ones(8),np.linspace(0,1,8))+V(0,.08,0)
        for i in range(7): K.beam('tile',R@P[i],R@P[i+1],.18,.20,uvs=2.)
        for i in range(3): K.lathe('tile',R@(P[7]-(P[7]-P[6])*(.10+.5*i)+V(0,.10,0)),[(.05,0),(.07,.06),(.05,.14),(.02,.20)],6,uvs=2.)
        for v_ in (.38,.66):
            u=np.linspace(.06,.94,6); q=f(u,np.full(6,v_)); [snowbar(K,R@(q[i]+V(0,.02,0)),R@(q[i+1]+V(0,.02,0)),.42,.05,seed=a*9+i+v_*7,gap=.5) for i in range(5)]
    K.lathe('tile',(0,5.45,0),[(.34,0),(.36,.10),(.20,.20),(.16,.30)],12,uvs=2.); K.lathe('gold',(0,5.75,0),[(.12,0),(.17,.05),(.11,.12),(.21,.26),(.24,.40),(.16,.55),(.07,.64),(.09,.70),(.04,.80),(0,.86)],14,GOLDC)
    K.lathe('block',(0,.38,0),[(.16,0),(.20,.05),(.13,.12),(.12,.46),(.20,.54)],12,uvs=3.); K.lathe('block',(0,.92,0),[(.50,0),(.54,.03),(.54,.09),(0,.10)],20,uvs=3.)
    for q in (.6,2.7,4.8): K.lathe('block',(.86*np.cos(q),.38,.86*np.sin(q)),[(.15,0),(.19,.10),(.20,.22),(.16,.36),(.15,.40),(0,.41)],12,uvs=3.)
    K.box('lacq',(0,2.72,2.115),(.84,.235,.02),col=(.05,.03,.02),uvs=2.); sign(K,'半山亭',(0,2.72,2.14),1.42,.426)
    return K
TP=V(-20.0,-15.5,82.4); place(KS['c'],ting(),TP,np.pi/2)
for sx in (-1,1):
    for sz in (-1,1): J['round'].append([TP[0]+2.02*sx,TP[2]+2.02*sz,.24])
J['ting']=[*map(float,TP)]; J['lamps'].append([TP[0],TP[1]+2.2,TP[2],55,0]); J['stand'].append(['redlamp',TP[0],TP[1]+2.62,TP[2],.3,.42]); J['glow'].append([TP[0],TP[1]+2.45,TP[2],2.2,0])
# 路边小石龛
def niche():
    K=Kit(); K.box('block',(0,.16,0),(.72,.22,.58),uvs=3.,bev=.04); K.box('block',(0,.44,0),(.60,.09,.48),uvs=3.,bev=.03); K.box('block',(0,.90,-.36),(.52,.40,.07),uvs=3.,bev=.02)
    for s in (1,-1): K.box('block',(.47*s,.90,0),(.075,.40,.40),uvs=3.,bev=.02)
    K.box('block',(0,1.34,0),(.60,.06,.50),uvs=3.,bev=.025); tiled(K,0,0,1.86,1.44,.62,.50,.74,.40,lift=.12,out=.06,rd=.10,k=.16)
    K.lathe('gold',(0,.53,-.06),[(.17,0),(.20,.05),(.13,.16),(.12,.26),(.075,.33),(.05,.36)],12,GOLDC); K.lathe('gold',(0,.87,-.05),[(0,0),(.055,.02),(.072,.07),(.066,.13),(.035,.17),(.02,.20),(0,.21)],12,GOLDC)
    for s in (1,-1): K.lathe('gold',(.10*s,.60,.04),[(.03,0),(.075,.03),(.06,.08),(0,.10)],8,GOLDC); K.lathe('sign',(.30*s,.53,.20),[(.022,0),(.022,.12),(0,.125)],8,(1,.9,.8)); K.lathe('glow',(.30*s,.655,.20),[(0,0),(.013,.02),(.008,.05),(0,.075)],6)
    K.lathe('block',(0,.53,.30),[(.06,0),(.09,.03),(.10,.09),(.085,.095),(.07,.05),(0,.05)],12,uvs=3.); return K
NP=V(-27.55,-40.5,190.6); place(KS['a'],niche(),NP,-np.pi/2+.35); J['round'].append([NP[0],NP[2],.80]); J['lamps'].append([NP[0]-.35,NP[1]+.85,NP[2]+.1,14,0]); J['glow'].append([NP[0]-.25,NP[1]+.72,NP[2],1.1,0]); J['niche']=[*map(float,NP)]
# ---------- 石桥 ----------
a,b,hw,arc=BRIDGE; a=np.array(a);b=np.array(b); K=KS['b']; d=np.array([b[0]-a[0],0,b[1]-a[1]]); L=np.linalg.norm(d); d/=L; r=np.array([-d[2],0,d[0]]); o0=V(a[0],0,a[1]); up=V(0,1,0); yd=lambda t: a[2]+(b[2]-a[2])*t+arc*(1-(2*t-1)**2); M_=int(L/.56); TB=lambda t: nz(d*L+up*((yd(t+.01)-yd(t-.01))/.02))
for i in range(M_):
    t=(i+.5)/M_; z=TB(t); y=np.cross(z,-r) if np.cross(z,-r)[1]>0 else np.cross(z,r); x=np.cross(y,z); 
    for q0,q1 in ((-hw,-hw*.32+RG.uniform(-.3,.3)),(0,0),)[:1]: 
        m1=q1; c=np.ones(3)*RG.uniform(.82,1.08)
        for u0,u1 in ((-hw,m1),(m1,hw)): K.box('block',o0+d*L*t+up*(yd(t)-.11+RG.uniform(-.006,.006))+r*(u0+u1)/2,((u1-u0)/2-.004,.115,L/M_/2-.003),np.stack([x,y,z],1),c*RG.uniform(.92,1.06),uvs=3.,bev=.016,sub=.9)
AEL=(4.1,3.35); yb0=-42.55; sm=L/2; 
def archy(u): return yb0+AEL[1]*np.sqrt(np.maximum(0,1-(u/AEL[0])**2))
for s in (1,-1):                                                                               # 券石和撞券墙
    for k in range(19):
        th=np.pi*(k+.5)/19; u,y_=AEL[0]*1.055*np.cos(th),yb0+AEL[1]*1.075*np.sin(th); tz=nz(d*(-np.sin(th)*AEL[0])+up*(np.cos(th)*AEL[1])); ny_=np.cross(tz,r) ; K.box('block',o0+d*(sm+u)+up*y_+r*s*(hw+.06),(.16,.255,AEL[0]*np.pi/19*.50*(.86+.26*abs(np.cos(th)*0+np.sin(th)))),np.stack([r,ny_ if ny_[1]*np.sin(th)>-9 else -ny_,tz],1),np.ones(3)*RG.uniform(.82,1.1),uvs=3.,bev=.025)
    us=np.linspace(-sm,sm,41); W_1=[];W_2=[]
    for u in us: t=(u+sm)/L; ytop=yd(t)-.2; ylow=archy(u) if abs(u)<AEL[0]*1.02 else min(H(*(o0+d*(sm+u)+r*s*hw)[[0,2]])-.8,ytop-.3); W_1.append(o0+d*(sm+u)+up*ytop+r*s*(hw+.02)); W_2.append(o0+d*(sm+u)+up*ylow+r*s*(hw+.02))
    for i in range(40):
        p=[W_2[i],W_2[i+1],W_1[i+1],W_1[i]]; q=[(us[i]/3,p[0][1]/3),(us[i+1]/3,p[1][1]/3),(us[i+1]/3,p[2][1]/3),(us[i]/3,p[3][1]/3)]; nn_=r*s; K.raw('block',p,np.tile(nn_,(4,1)),q,[[0,1,2],[0,2,3]])
    K.beam('block',o0+up*(yd(0)-.02)+r*s*(hw-.02),o0+up*(yd(0)-.02)+r*s*(hw-.02)+d*.01,.1,.1,uvs=3.)
    m=7; PT=[]
    for i in range(m+1): t=i/m; PT.append(o0+d*L*t+up*(yd(t)-.0)+r*s*(hw-.02))
    for i in range(m): p,q=PT[i],PT[i+1]; rail(K,(p[0],p[2]),(q[0],q[2]),p[1],q[1],post=9,seed=40+i); K.beam('block',p+up*.02,q+up*.02,.42,.20,uvs=3.,bev=.02,sub=.9); snowbar(K,p+up*1.045,q+up*1.045,.085,.055,seed=60+i+s)
us=np.linspace(0,np.pi,25)                                                                      # 券洞里面
for i in range(24): P=[o0+d*(sm+AEL[0]*np.cos(t))+up*(yb0+AEL[1]*np.sin(t))+r*w for t in (us[i],us[i+1]) for w in (-hw,hw)]; c_=o0+d*sm+up*yb0; n_=nz(c_+r*0-(P[0]+P[3])/2); n_=nz(n_-r*(n_@r)); K.raw('block',P,np.tile(n_,(4,1)),[(-hw/3,us[i]*1.2),(hw/3,us[i]*1.2),(-hw/3,us[i+1]*1.2),(hw/3,us[i+1]*1.2)],[[0,1,3],[0,3,2]])
print('牌坊、亭、龛、桥',round(time.time()-t0,1),flush=True)
# ---------- 石头 ----------
def ico(n):
    p=(1+5**.5)/2; v=[(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)]; v=[nz(V(*q)) for q in v]; f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        M={}; g=[]
        def mid(i,j):
            k=(min(i,j),max(i,j))
            if k not in M: M[k]=len(v); v.append(nz(v[i]+v[j]))
            return M[k]
        for a_,b_,c_ in f: x,y,z=mid(a_,b_),mid(b_,c_),mid(c_,a_); g+=[(a_,x,z),(b_,y,x),(c_,z,y),(x,y,z)]
        f=g
    return np.array(v),np.array(f)
def crease(v,f,deg=38,sc=3.,off=(0,0,0)):
    """折角处把法线断开；贴图按每个面最朝的那一轴投"""
    v=np.asarray(v,float); g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); A=np.linalg.norm(g,axis=1,keepdims=True); fn=g/np.maximum(A,1e-12); ax=np.abs(fn*np.array([1,1.15,1])).argmax(1); cs=np.cos(np.radians(deg)); by=[[] for _ in v]
    for i,t in enumerate(f):
        for q in t: by[q].append(i)
    key={}; VV=[];NN=[];UU=[]; F2=np.zeros_like(f); vv=v+np.asarray(off)
    for i,t in enumerate(f):
        for j,q in enumerate(t):
            L_=[k for k in by[q] if fn[k]@fn[i]>cs]; n_=nz((fn[L_]*A[L_]).sum(0)); k=(q,ax[i],*np.round(n_*14).astype(int))
            if k not in key: p=vv[q]; uv=(p[2],p[1]) if ax[i]==0 else (p[0],p[2]) if ax[i]==1 else (p[0],p[1]); key[k]=len(VV); VV.append(v[q]); NN.append(n_); UU.append((uv[0]/sc,uv[1]/sc))
            F2[i,j]=key[k]
    return np.array(VV),np.array(NN),np.array(UU),F2
def boulder(seed,n=460,flat=.72,planes=15,am=.11):
    r_=np.random.default_rng(seed); v,f=ico(4); N_=r_.normal(size=(planes,3)); N_/=np.linalg.norm(N_,axis=1,keepdims=True); h=r_.uniform(.62,1.,planes); q=np.max(np.maximum(v@N_.T,1e-3)/h,axis=1); rr=np.minimum(1/q,1.15); rr=rr+am*fbm(v*1.0+seed*3.7,2.2,5)*rr; a_,_b,_c=worley(v+seed*1.3,2.6); rr-=.05*ss(.16,0.,_b-a_); v=v*rr[:,None]; v=v*np.array([r_.uniform(.9,1.25),flat*r_.uniform(.85,1.15),r_.uniform(.8,1.1)]); v,f=simplify(v,f,n); return crease(v,f,36,3.,(seed*.37,0,seed*.61))
BD=[boulder(3,340,.70),boulder(8,300,.85),boulder(14,240,.60),boulder(22,150,.75),boulder(31,110,.65)]; print('石头',[len(q[3]) for q in BD],flush=True)
def stone(k,x,z,s,yaw,sink=.25,tilt=(0,0),block=None):
    v,n,uv,f=BD[k]; y=H(x,z); R=yawm(yaw)@np.array([[1,0,0],[0,np.cos(tilt[0]),-np.sin(tilt[0])],[0,np.sin(tilt[0]),np.cos(tilt[0])]]); g=np.ones(3)*RG.uniform(.80,1.12); KS[cof(z,x)].raw('rock',v*s@R.T+V(x,y+s*(.55-sink),z),n@R.T,uv*max(.6,s*.55),f,g)
    if block is not None: J['round'].append([x,z,float(block)])
# 石壁：贴着靠山那面的陡坡长出来的岩层
def cliff(c,base,out,Y,L,e0=.50,e1=3.3,seed=0,per=40):
    """base(t) 坡脚线上的点（xz），out 往山里的方向，Y(t) 路面高；t 米"""
    oo=out if callable(out) else (lambda t: out); nu=max(4,int(L/.21)); E=np.linspace(0,1,26); T_=np.linspace(0,L,nu); P=np.zeros((nu,len(E),3)); bx=np.array([base(t) for t in T_]); e=e0+(e1-e0)*E**1.25; ov=np.array([oo(t) for t in T_]); X_=bx[:,0][:,None]+ov[:,0][:,None]*e; Z_=bx[:,1][:,None]+ov[:,1][:,None]*e; Y_=ground(X_,Z_,terr); eps=.12; gx_=(ground(X_+eps,Z_,terr)-ground(X_-eps,Z_,terr))/(2*eps); gz_=(ground(X_,Z_+eps,terr)-ground(X_,Z_-eps,terr))/(2*eps); N_=np.stack([-gx_,np.ones_like(gx_),-gz_],-1); N_/=np.linalg.norm(N_,axis=-1,keepdims=True); P=np.stack([X_,Y_,Z_],-1); q=P.reshape(-1,3)*np.array([1,1.35,1])+seed*7.1
    w1=worley(q*np.array([1,.55,1]),.34); w2=worley(q*np.array([1,.7,1])+3.3,.95); hs=lambda i,k: np.modf(np.abs(np.sin(i*12.9898+k*78.233)*43758.5453))[0]; fa=(w1[1]-w1[0]); fb=(w2[1]-w2[0]); tl=lambda w,k,fr: (hs(w[2],k)-.5)*(q[:,1]*fr%1.)+(hs(w[2],k+1)-.5)*((q[:,0]+q[:,2])*fr*.7%1.); dep=.85*(hs(w1[2],1)-.30)+.26*(hs(w2[2],2)-.35)+.22*fbm(q,.45,4)+.05*fbm(q,2.4,3)-.22*ss(.10,0,fa)-.07*ss(.08,0,fb); yy=(P[...,1].ravel()+.30*fbm(q,.35,3))*.80; fr=yy%1; led=hs(np.floor(yy),5); dep=dep+.30*led*ss(0,.10,fr)*ss(1.,.86,fr); dep=dep.reshape(nu,-1); U=np.linspace(0,1,nu)[:,None]; ed=ss(0,.05,U)*ss(1,.95,U)*ss(0,.10,E)*ss(1,.80,E); dep=np.maximum(dep,.12)*ed-.25*(1-ed); hN=N_.copy(); hN[...,1]*=.25; hN/=np.linalg.norm(hN,axis=-1,keepdims=True); P=P+hN*dep[...,None]*1.15; ne=len(E); i=(np.arange(nu-1)[:,None]*ne+np.arange(ne-1)).ravel(); f=np.vstack([np.stack([i,i+1,i+ne+1],1),np.stack([i,i+ne+1,i+ne],1)]); v=P.reshape(-1,3); fn=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); f=f if (fn*N_.reshape(-1,3)[f[:,0]]).sum()>0 else f[:,::-1]; ct=v.mean(0); v,f=simplify(v-ct,f,int(L*per)); v,n,uv,f=crease(v,f,40,3.,ct); KS[c].raw('rock',v+ct,n,uv,f,(.95,.95,.97))
for k,c,sd in (('f2a','c',1),('f2b','c',2),('f3','d',3)): F=FL[k]; a,b,d,r,L=along(F); cliff(c,lambda t,a=a,d=d,r=r,F=F: (a[0]+d[0]*t+r[0]*F[3],a[1]+d[2]*t+r[2]*F[3]),(r[0],r[2]),None,L,seed=sd)
A=AR['half']; cliff('c',lambda t: (A[1]+A[3]-.2,A[2]+A[4]-1.-t),(1,0),None,A[4]*2-1.5,seed=4,e0=.3,e1=4.2); A=AR['mouth']; cliff('b',lambda t: (A[1]+A[3]-.2,A[2]+A[4]-1.-t),(1,0),None,A[4]*2-1.,seed=5,e0=.3,e1=4.2)

def pline(P):
    """折线按弧长取点：返回 总长, f(s)->(点 xyz, 往前 d, 往右 r)，拐角处磨圆"""
    P=np.asarray(P,float); sg=np.hypot(*(P[1:,:2]-P[:-1,:2]).T); S_=np.concatenate([[0],np.cumsum(sg)]); g=lambda s: np.array([np.interp(s,S_,P[:,k]) for k in range(3)])
    def f(s): q=np.mean([g(s+o) for o in (-1.2,-.6,0,.6,1.2)],0) if 1.3<s<S_[-1]-1.3 else g(s); a,b=g(max(0,s-.9)),g(min(S_[-1],s+.9)); d=nz(V(b[0]-a[0],0,b[1]-a[1])); return V(q[0],q[2],q[1]),d,V(-d[2],0,d[0])
    return S_[-1],f
CL,CF=pline(CLIFF); cliff('w',lambda t: (CF(t+2.2)[0]+CF(t+2.2)[2]*1.35)[[0,2]],lambda t: CF(t+2.2)[2][[0,2]],None,CL-5.4,seed=6,e0=.15,e1=4.6,per=46)
print('石壁',round(time.time()-t0,1),flush=True)
# ---------- 栈道 ----------
def tube(K,Q,rad,mat='rope',n=5):
    """沿一串点的绳"""
    Q=[np.asarray(q,float) for q in Q]; th=np.linspace(0,2*np.pi,n+1)
    for a_,b_ in zip(Q[:-1],Q[1:]): zz=nz(b_-a_); xx=nz(np.cross([0,1,0],zz)) if abs(zz[1])<.98 else V(1,0,0); yy=np.cross(zz,xx); ring=np.outer(np.cos(th),xx)+np.outer(np.sin(th),yy); vv=np.vstack([a_+ring*rad,b_+ring*rad]); ii=np.arange(n); K.raw(mat,vv,np.vstack([ring,ring]),np.stack([np.tile(th/6.28*.16,2),np.repeat([0,np.linalg.norm(b_-a_)],n+1)],1),np.vstack([np.stack([ii,ii+1,ii+n+2],1),np.stack([ii,ii+n+2,ii+n+1],1)]))
sag=lambda a_,b_,h,n=7: [a_+(b_-a_)*j/n-V(0,h*4*(j/n)*(1-j/n),0) for j in range(n+1)]
wood=lambda: np.array([.30,.215,.13])*RG.uniform(.62,1.15)
K=KS['w']; hw=1.4; s_=1.7; i=0; last=0
while s_<CL-1.6:
    w_=RG.uniform(.19,.29); p,d,r=CF(s_); i+=1
    if RG.random()<.035 and i-last>6: last=i; s_+=w_+.02; continue
    a_=np.arctan2(d[0],d[2])+RG.uniform(-.025,.025); R=yawm(a_); e=RG.uniform(-.10,.10); K.box('lacq',p+r*e+V(0,-.028+RG.uniform(-.010,.010),0),(hw+.17+RG.uniform(-.05,.09),.028,w_/2-.007),R@np.array([[1,0,0],[0,1,0],[0,0,1.]]),wood(),uvs=2.,bev=.006,sub=1.6); s_+=w_+.006
post=[]; m=int(round((CL-3.4)/2.3))
for j in range(m+1):
    s_=1.7+(CL-3.4)*j/m; p,d,r=CF(s_); R=yawm(np.arctan2(d[0],d[2])); K.beam('lacq',p-r*(hw+.42)+V(0,-.30,0),p+r*(hw+1.3)+V(0,-.30,0),.17,.19,wood(),uvs=2.,bev=.015); K.beam('lacq',p-r*(hw-.35)+V(0,-.38,0),p+r*(hw+.75)+V(0,-2.35,0),.13,.13,wood(),uvs=2.); q=p-r*(hw+.10); K.box('lacq',q+V(0,.32,0),(.062,.82,.062),R,wood(),uvs=2.,bev=.012); post.append(q)
    if j: a_,b_=post[-2],post[-1]; tube(K,sag(a_+V(0,1.02,0),b_+V(0,1.02,0),.13),.024); tube(K,sag(a_+V(0,.55,0),b_+V(0,.55,0),.09),.018); 
    if j and j%3==1: q_=sag(a_+V(0,1.02,0),b_+V(0,1.02,0),.13)[3]; cloth(K,q_,np.arctan2(d[0],d[2])+np.pi/2,.055,RG.uniform(.25,.5),'red',1,3,.55)
for o in (-.95,.95):
    for j in range(m*2): p,_,r=CF(1.7+(CL-3.4)*j/m/2); q,_,r2=CF(1.7+(CL-3.4)*(j+1)/m/2); K.beam('lacq',p+r*o+V(0,-.14,0),q+r2*o+V(0,-.14,0),.13,.15,wood(),uvs=2.)
J['cliff']=[[float(x) for x in q] for q in CLIFF]
# ---------- 塔林 ----------
def stupa(k,seed,door=False):
    K=Kit(); r_=np.random.default_rng(seed); g=np.ones(3)*r_.uniform(.80,1.06); B=lambda y,w,h,b=.02: K.box('block',(0,y+h/2,0),(w,h/2,w),col=g*r_.uniform(.94,1.04),uvs=3.,bev=b,sub=.9)
    if k==0:                                                                                       # 方塔：须弥座、塔身带门、三层叠涩檐
        B(0,.98,.24,.04); B(.24,.86,.12); B(.36,.74,.20); B(.56,.84,.10); B(.66,.92,.09); y=.75; K.box('block',(0,y+.62,0),(.60,.62,.60),col=g,uvs=3.,bev=.03,sub=.7)
        for s_ in (1,-1): K.box('block',(.565*s_,y+.62,.02),(.055,.62,.60),col=g*.95,uvs=3.,bev=.02)
        if door: K.box('glow' if door=='lit' else 'lacq',(0,y+.52,.585),(.30,.46,.03),col=(.012,.010,.010),uvs=2.); K.box('block',(.52,y+.50,.86),(.035,.46,.29),yawm(.5),g*.9,uvs=3.,bev=.015)
        else: K.box('block',(0,y+.50,.612),(.30,.44,.020),col=g*.82,uvs=3.,bev=.012); [K.box('block',(.145*s_,y+.50,.632),(.125,.40,.014),col=g*.9,uvs=3.,bev=.01) for s_ in (1,-1)]
        K.box('block',(0,y+1.02,.625),(.38,.05,.05),col=g,uvs=3.,bev=.015); y+=1.24
        for t in range(3):
            w=.74-.11*t
            for u in range(3): B(y,w-.10+.055*u,.055,.008); y+=.055
            B(y,w+.05,.07,.02); y+=.07
            for u in range(2): B(y,w-.04-.12*u,.05,.008); y+=.05
            B(y,.50-.09*t,.17); y+=.17
        K.lathe('block',(0,y,0),[(.30,0),(.34,.06),(.24,.20),(.12,.24),(.10,.28),(.19,.31),(.19,.35),(.09,.38),(.16,.42),(.16,.46),(.08,.49),(.13,.53),(.13,.56),(.07,.60),(.14,.72),(.12,.82),(.03,.94),(0,.98)],12,g,uvs=3.); return K,y+.98
    if k==1:                                                                                       # 覆钵：八角座、钵、相轮
        K.lathe('block',(0,0,0),[(1.02,0),(1.02,.22),(.86,.27),(.86,.34),(.74,.38),(.74,.62),(.88,.68),(.94,.76),(.94,.84),(0,.84)],8,g,uvs=3.); K.lathe('block',(0,.84,0),[(.70,0),(.80,.05),(.70,.12),(.62,.14),(.70,.34),(.74,.62),(.68,.90),(.50,1.10),(.30,1.16),(0,1.16)],18,g*1.04,uvs=3.); K.box('block',(0,2.08,0),(.28,.11,.28),col=g,uvs=3.,bev=.02); P=[(.24,0)]; y=0
        for t in range(8): r1=.25-.020*t; P+=[(r1,y+.02),(r1,y+.075),(r1-.05,y+.09)]; y+=.095
        P+=[(.10,y),(.30,y+.03),(.30,y+.06),(.10,y+.10),(.13,y+.20),(.10,y+.30),(0,y+.38)]; K.lathe('block',(0,2.19,0),P,12,g,uvs=3.); return K,2.6+y
    K.lathe('block',(0,0,0),[(.62,0),(.62,.20),(.52,.24),(.34,.30),(.34,.40),(.30,.44),(.30,1.55),(.50,1.62),(.58,1.70),(.58,1.80),(.28,1.86),(.26,1.92),(.26,2.55),(.42,2.62),(.48,2.70),(.48,2.78),(.22,2.84),(.20,2.90),(.20,3.28),(.32,3.34),(.32,3.42),(.12,3.46),(.15,3.58),(.10,3.70),(0,3.78)],8,g,uvs=3.); return K,3.78
A=AR['tomb']; TW=[(0,.02,-.70,1.62,'open'),(1,-.55,-.66,1.30,0),(0,.44,-.44,1.02,0),(2,-.82,-.30,1.0,0),(1,-.80,.12,1.06,0),(0,-.60,.60,.98,0),(2,-.18,.80,.95,0),(1,.24,.70,1.12,0),(0,.70,.62,1.12,0),(2,.82,-.10,1.05,0),(1,.62,-.02,.80,0),(2,-.42,-.34,.78,0),(0,.76,.24,.72,0)]
for i,(k,u,w,s_,o) in enumerate(TW):
    x,z=corner(A,u,w); K_,hh_=stupa(k,60+i,o); yw=np.radians(A[5])+RG.uniform(-.10,.10); g=RG.uniform(-.018,.018); place(KS['w'],K_,(x,A[6]-.02,z),yw,s_); J['round'].append([x,z,round((.98 if k==0 else 1.0 if k==1 else .60)*s_+.05,2)])
    if o=='open': J['blank']=[x,A[6],z,yw]; J['lamps'].append([x,A[6]+1.1,z+1.7,16,0])
# ---------- 林子西头的小屋：圆木墙，门框上刻着身高 ----------
def hut():
    K=Kit(); W2,D2,H2=2.15,1.75,2.2; n=10; lr=H2/n/2
    for i in range(n):
        y=lr+i*2*lr; c=wood()*1.05; g=.10*(i%2)
        for z,brk in ((D2,True),(-D2,False)):
            for a_,b_ in (((-W2-.22,-.62),(.48,W2+.22)) if brk and y<1.98 else ((-W2-.22,W2+.22),)): K.lathe('lacq',(a_,y,z),[(0,0),(lr*.96,.01),(lr*1.05,(b_-a_)*.5),(lr*.96,b_-a_-.01),(0,b_-a_)],8,c,uvs=2.,R=AX,sub=1.4)
        for x in (W2,-W2): K.lathe('lacq',(x,y+lr*.0,-D2-.22),[(0,0),(lr*.96,.01),(lr*.96,D2*2+.43),(0,D2*2+.44)],8,wood(),uvs=2.,R=AZ,sub=1.4)
    for x in (-.60,.46): K.box('lacq',(x,1.0,D2+.02),(.075,1.0,.17),col=(.20,.135,.08),uvs=2.,bev=.012)
    K.box('lacq',(-.07,2.05,D2+.02),(.62,.07,.18),col=(.20,.135,.08),uvs=2.,bev=.012)
    for s_,x,ys in ((1,-.60,(.52,.60,.69,.78,.86,.95,1.04,1.13,1.21,1.30,1.39,1.48,1.57)),(-1,.46,(.50,.58,.66,.74,.83,.91,1.00))):   # 身高刻痕：左边一路到顶，右边到七岁就没有了
        for y in ys: K.box('lacq',(x+s_*.035,y,D2+.194),(.040,.006,.004),col=(.62,.50,.34),uvs=2.)
    K.box('lacq',(-.07,.98,D2-.10),(.47,.97,.03),yawm(0),(.24,.16,.09),uvs=2.,bev=.01)
    for x in (-.32,-.07,.18): K.box('lacq',(x,.98,D2-.066),(.006,.95,.004),col=(.03,.02,.015),uvs=2.)
    for y in (.45,1.5): K.box('lacq',(-.07,y,D2-.06),(.44,.05,.016),col=(.16,.11,.07),uvs=2.)
    K.box('glow',(-1.35,1.22,D2+.10),(.36,.30,.015),col=(1,1,1)); [K.box('lacq',(-1.35+x,1.22,D2+.125),(.018,.32,.018),col=(.16,.11,.07),uvs=2.) for x in (-.36,-.12,.12,.36)]; [K.box('lacq',(-1.35,1.22+y,D2+.125),(.38,.018,.018),col=(.16,.11,.07),uvs=2.) for y in (-.30,0,.30)]
    hr,ov=3.35,.62; f=lambda s_,u,v,lift=0.: V((u-.5)*2*(W2+.55),hr+lift-(hr-H2+.16)*v*(1+ov/D2*.7),s_*(D2+ov)*v)
    for s_ in (1,-1):
        for i in range(17): u=(i+.5)/17; a_,b_=f(s_,u,0),f(s_,u,1); K.beam('lacq',a_,b_,.29,.045,wood()*.85,uvs=2.,bev=.008)
        U_,V_=np.meshgrid(np.linspace(0,1,19),np.linspace(0,1,9),indexing='ij'); q=np.stack([U_.ravel()*4,V_.ravel()*2,np.full(U_.size,s_*3.)],1); t=(.17+.10*fbm(q,1.,4))*np.minimum(1,np.minimum(U_,1-U_).ravel()*14)*np.clip((1.03-V_.ravel())*9,.25,1); P=np.array([f(s_,u,v,.03+h_) for u,v,h_ in zip(U_.ravel(),V_.ravel(),t)]); P[:,2]+=s_*.10*(V_.ravel()>.99); i=(np.arange(18)[:,None]*9+np.arange(8)).ravel(); F_=np.vstack([np.stack([i,i+1,i+10],1),np.stack([i,i+10,i+9],1)]); N_=vnorm(P,F_); N_=N_ if N_[:,1].sum()>0 else -N_; K.raw('snowc',P,N_,P[:,[0,2]]/5.,F_)
        x=s_*W2; tri=[(x,H2-.05,D2+.02),(x,H2-.05,-D2-.02),(x,hr-.02,0)]; K.raw('lacq',tri,np.tile([s_,0,0.],(3,1)),[(0,0),(1.7,0),(.85,.6)],[[0,1,2]] if s_>0 else [[0,2,1]],(.20,.14,.085))
    K.beam('lacq',(-W2-.7,hr+.02,0),(W2+.7,hr+.02,0),.13,.13,wood(),uvs=2.)
    for i in range(3):
        for j in range(5-i): K.lathe('lacq',(W2+.42+.26*j+.13*i,.14+.225*i,-1.2),[(0,0),(.125,.012),(.13,.6),(.12,1.18),(0,1.2)],9,wood(),uvs=2.,R=AZ)
    K.lathe('lacq',(1.65,0,D2+1.5),[(.30,0),(.27,.12),(.26,.42),(0,.43)],12,wood(),uvs=2.); return K
HP=(GLADE[0][0]-2.6,GLADE[0][3],GLADE[0][1]-3.4); HY=.55; place(KS['b'],hut(),(HP[0],H(HP[0],HP[2])-.06,HP[2]),HY); J['hut']=[HP[0],H(HP[0],HP[2]),HP[2],HY]
for dx in (-1.3,0,1.3): q=yawm(HY)@V(dx,0,0); J['round'].append([HP[0]+q[0],HP[2]+q[2],2.05])
q=yawm(HY)@V(-1.35,1.25,2.2); J['lamps'].append([HP[0]+q[0],HP[1]+1.25,HP[2]+q[2],22,0]); J['glow'].append([HP[0]+q[0],HP[1]+1.25,HP[2]+q[2],1.7,0])
# ---------- 山脚的茶棚 ----------
def shed():
    K=Kit(); 
    for x in (-2.1,2.1):
        for z,h in ((-1.35,2.75),(1.35,2.25)): K.lathe('lacq',(x,-.2,z),[(.075,0),(.07,1.2),(.062,h+.2)],8,wood(),uvs=2.)
    for z,h in ((-1.35,2.72),(1.35,2.22)): K.beam('lacq',(-2.5,h,z),(2.5,h,z),.10,.12,wood(),uvs=2.)
    for i in range(9): x=-2.4+.6*i; K.beam('lacq',(x,2.86,-1.9),(x,2.12,1.95),.06,.07,wood(),uvs=2.)
    U_,V_=np.meshgrid(np.linspace(0,1,23),np.linspace(0,1,11),indexing='ij'); q=np.stack([U_.ravel()*6,V_.ravel()*3,np.zeros(U_.size)],1); t=(.10+.08*fbm(q,1.,4)); P=np.stack([(U_.ravel()-.5)*5.5,2.93-.80*V_.ravel()+t*np.minimum(1,np.minimum(U_,1-U_).ravel()*16),(V_.ravel()-.5)*4.2],1); i=(np.arange(22)[:,None]*11+np.arange(10)).ravel(); F_=np.vstack([np.stack([i,i+1,i+12],1),np.stack([i,i+12,i+11],1)]); N_=vnorm(P,F_); N_=N_ if N_[:,1].sum()>0 else -N_; K.raw('snowc',P,N_,P[:,[0,2]]/5.,F_)
    r_=np.random.default_rng(5)                                                                # 檐口垂下来的茅草
    for i in range(110): x=r_.uniform(-2.72,2.72); l=r_.uniform(.14,.34); K.beam('lacq',(x,2.16,2.06),(x+r_.uniform(-.05,.05),2.16-l,2.13),.020,.012,np.array([.42,.33,.17])*r_.uniform(.6,1.1),uvs=2.)
    for i in range(60): x=r_.uniform(-2.72,2.72); K.beam('lacq',(x,2.90,-2.05),(x,2.72,-2.12),.022,.012,np.array([.42,.33,.17])*r_.uniform(.6,1.1),uvs=2.)
    for x in (-.95,.95):
        K.box('lacq',(x,.70,.1),(.62,.03,.40),col=(.24,.16,.09),uvs=2.,bev=.008); [K.box('lacq',(x+.52*a_,.34,.1+.30*b_),(.035,.34,.035),col=(.20,.13,.075),uvs=2.) for a_ in (-1,1) for b_ in (-1,1)]
        for z in (-.62,.82): K.box('lacq',(x,.42,z),(.60,.025,.13),col=(.24,.16,.09),uvs=2.,bev=.008); [K.box('lacq',(x+.5*a_,.20,z),(.03,.20,.09),col=(.20,.13,.075),uvs=2.) for a_ in (-1,1)]
        for i in range(3): K.lathe('block',(x+r_.uniform(-.45,.45),.73,.1+r_.uniform(-.28,.28)),[(.03,0),(.035,.01),(.062,.05),(.056,.052),(.03,.015),(0,.014)],9,(1.5,1.45,1.35),uvs=3.)
    K.lathe('block',(2.35,0,-.7),[(.40,0),(.42,.1),(.38,.62),(.30,.66),(.28,.60),(0,.5)],12,(.75,.6,.5),uvs=3.); K.lathe('lacq',(2.35,.64,-.7),[(.10,0),(.21,.05),(.25,.17),(.20,.28),(.09,.32),(.10,.35),(0,.38)],14,(.10,.075,.055),uvs=2.); K.box('glow',(2.35,.30,-.31),(.12,.09,.02),col=(1,1,1)); return K
SX,SZ=corner(AR['foot'],.60,-.02); SY=np.radians(-68.); place(KS['a'],shed(),(SX,H(SX,SZ),SZ),SY); J['shed']=[SX,H(SX,SZ),SZ,SY]
for dx,dz,rr_ in ((-.95,.1,.85),(.95,.1,.85),(2.35,-.7,.45),(-2.1,-1.35,.16),(2.1,-1.35,.16),(-2.1,1.35,.16),(2.1,1.35,.16)): q=yawm(SY)@V(dx,0,dz); J['round'].append([SX+q[0],SZ+q[2],rr_])
q=yawm(SY)@V(2.35,.35,-.15); J['lamps'].append([SX+q[0],H(SX,SZ)+.6,SZ+q[2],16,0]); J['glow'].append([SX+q[0],H(SX,SZ)+.35,SZ+q[2],1.1,0])
# ---------- 冻在冰瀑里的小轿 ----------
def jiao():
    K=Kit(); c=(.42,.05,.035); K.box('lacq',(0,.10,0),(.44,.06,.44),col=(.10,.03,.02),uvs=2.,bev=.01)
    for x in (-.40,.40):
        for z in (-.40,.40): K.box('lacq',(x,.68,z),(.032,.56,.032),col=c,uvs=2.,bev=.006)
    for s_ in (1,-1): K.box('lacq',(.41*s_,.42,0),(.016,.28,.38),col=c,uvs=2.); K.box('lacq',(.41*s_,1.18,0),(.020,.05,.42),col=c,uvs=2.); K.box('gold',(.43*s_,.42,0),(.008,.13,.20),col=GOLDC,bev=.004); K.beam('lacq',(.50*s_,.36,-1.35),(.50*s_,.36,1.45),.055,.055,(.22,.13,.07),uvs=2.)
    K.box('lacq',(0,.60,-.41),(.38,.48,.014),col=c,uvs=2.); K.box('lacq',(0,1.18,.41),(.42,.05,.020),col=c,uvs=2.); cloth(K,V(0,1.14,.40),0,.74,.86,'red',4,5,.10); sd=(1.62,.05,.05,1.22,.56,.56,.12,.06); f=slope(*sd)
    for a_ in range(4):
        R=yawm(a_*np.pi/2); U_,V_=np.meshgrid(np.linspace(0,1,7),np.linspace(0,1,6),indexing='ij'); P=f(U_.ravel(),V_.ravel())@R.T; i=(np.arange(6)[:,None]*6+np.arange(5)).ravel(); F_=np.vstack([np.stack([i,i+1,i+7],1),np.stack([i,i+7,i+6],1)]); N_=vnorm(P,F_); N_=N_ if N_[:,1].sum()>0 else -N_; K.raw('lacq',P,N_,P[:,[0,2]],F_,(.30,.035,.028)); q=f(np.ones(6),np.linspace(0,1,6))@R.T; [K.beam('gold',q[j]+V(0,.02,0),q[j+1]+V(0,.02,0),.035,.035,GOLDC) for j in range(5)]
    K.lathe('gold',(0,1.58,0),[(.05,0),(.08,.04),(.05,.09),(.09,.16),(.07,.24),(0,.32)],10,GOLDC); return K
JP=V(-7.1,-41.72,143.2); t1,t2=np.radians(17),np.radians(-13); Rj=yawm(.75)@np.array([[1,0,0],[0,np.cos(t1),-np.sin(t1)],[0,np.sin(t1),np.cos(t1)]])@np.array([[np.cos(t2),-np.sin(t2),0],[np.sin(t2),np.cos(t2),0],[0,0,1]])
for m,(v,n,uv,f,c) in jiao().get().items():
    if m=='cloth': q=KS['b'].m.setdefault('cloth',[[],[],[],[],[],0]); q[0].append(v@Rj.T+JP); q[1].append(n@Rj.T); q[2].append(uv); q[3].append(f+q[5]); q[4].append(c); q[5]+=len(v)
    else: KS['b'].raw(m,v@Rj.T+JP,n@Rj.T,uv,f,c)
J['jiao']=[*map(float,JP)]; J['round'].append([JP[0],JP[2],.85])
print('栈道、塔林、小屋、茶棚、小轿',round(time.time()-t0,1),flush=True)
# ---------- 灯墩、石灯、摆设 ----------
def lamp(x,y,z,ry=0.,s=1.,pw=46): J['stand'].append(['lantern',x,y,z,ry,s]); J['lamps'].append([x,y+1.5*s,z,pw,0]); J['glow'].append([x,y+1.5*s,z,2.6,0])
for k,c,TS in (('f4','w',(.5,)),('f1','a',(.30,.80)),('f2a','c',(.12,.44,.76)),('f2b','c',(.14,.46,.78)),('f3','d',(.22,.68))):
    F=FL[k]; a,b,d,r,L=along(F)
    for i,t in enumerate(TS):
        for s in ((-1,) if k!='f1' else (-1,1)): e=s*(F[3]+1.02); q=V(a[0],0,a[1])+d*L*t+r*e; y=a[2]+(b[2]-a[2])*t+.42; g=H(q[0],q[2])-1.; KS[c].box('block',(q[0],(y+g)/2,q[2]),(.52,(y-g)/2,.52),yawm(np.arctan2(d[0],d[2])),uvs=3.,bev=.04,sub=1.); KS[c].box('block',(q[0],y+.03,q[2]),(.60,.07,.60),yawm(np.arctan2(d[0],d[2])),uvs=3.,bev=.03); lamp(q[0],y+.09,q[2],np.arctan2(d[0],d[2]))
for n,L_ in dict(foot=((-.62,-.80),(.55,-.80)),rest=((-.78,-.72),(.80,.45)),mouth=((-.80,-.78),(-.80,.62)),mid=((-.72,.0),),half=((.20,-.84),(.62,.84),(-.22,.86)),fore=((-.72,.86),(.40,.86),(-.86,-.30),(.86,-.30),(.72,.86)),tomb=((-.90,-.90),(.28,-.90),(-.90,.88),(.90,.90)),turn=((-.84,-.74),)).items():
    for u,w in L_: x,z=corner(AR[n],u,w); lamp(x,AR[n][6],z,np.radians(AR[n][5]))
def stand(k,n,u,w,ry=0.,s=1.): x,z=corner(AR[n],u,w); J['stand'].append([k,x,AR[n][6],z,ry,s])
stand('stele','foot',-.50,-.62,.25); stand('lion','foot',-.36,-.70,.1); stand('lion','foot',.30,-.70,.1); stand('stele','rest',-.62,.30,1.2); stand('stele','fore',-.62,-.62,.1); stand('stele','fore',.62,-.62,-.1); stand('burner','fore',.0,-.22); stand('lion','fore',-.42,-.80); stand('lion','fore',.42,-.80); stand('stele','half',.72,-.35,-1.4); stand('stele','mouth',.60,.10,-1.5); stand('burner','tomb',.02,-.18,0,.9)
for x,z in ((-45.6,172.2),(-34.8,179.6),(-9.4,181.9),(5.8,176.9),(12.4,158.6),(-18.4,110.9)): lamp(x,H(x,z),z,.4)
# 布幡
for x,z,reg,yw in ((-34.9,216.2,'b0',.5),(-21.6,215.0,'b1',-.2),(-38.2,223.,'b2',1.),(-16.3,221.,'b0',-.8),(-37.6,191.,'b1',.9),(-3.6,163.6,'b0',.3),(7.0,141.8,'b2',.8),(19.4,134.0,'b0',-.4),(-5.9,85.2,'b1',-.7),(-23.2,74.6,'b0',.8),(-10.6,52.4,'b2',.5),(4.6,52.6,'b0',-.1),(-10.7,34.6,'b1',.4),(10.7,34.6,'b2',-.4),(-44.2,180.2,'b1',.5),(-26.6,113.9,'b0',-.3),(-28.0,98.4,'b2',.4),(-49.0,97.6,'b1',.6)): pole(x,z,reg,yw)
# 石头摆哪：路边随手撒，溪里、瀑布边、林子里的指定
N_=1500; QX=RG.uniform(-62,34,N_); QZ=RG.uniform(56,238,N_); QR=reach(QX[:,None],QZ[:,None])[:,0]; n_=0
for i in range(N_):
    x,z,q=QX[i],QZ[i],QR[i]
    if q<.9 or q>11 or n_>185: continue
    s=RG.uniform(.45,1.1) if q<2.5 else RG.uniform(.7,2.6); s*=1 if RG.random()<.7 else .6
    if q<s*.9+.3 or any(np.hypot(x-t[1],z-t[3])<1.6 for t in J['stand'] if t[0]!='redlamp') or any(np.hypot(x-t[0],z-t[1])<t[2]+s*.6 for t in J['round']): continue
    n_+=1; stone(int(RG.integers(0,5)),x,z,s,RG.uniform(0,6.28),RG.uniform(.15,.45),(RG.uniform(-.25,.25),0))
for k,x,z,s,y,b in ((0,-27.6,172.6,1.55,.4,1.55),(1,-17.0,181.6,1.35,2.2,1.4),(3,-13.6,173.6,.95,1.,1.),(2,-30.4,180.0,1.2,.2,None),(4,-24.0,183.5,.8,.9,.8)): stone(k,x,z,s,y,.12,(0,0),b)
for i in range(26):
    t=RG.uniform(0,1); q=RG.integers(3,len(BROOK)-1); A_,B_=BROOK[q],BROOK[q+1]; x,z=A_[0]+(B_[0]-A_[0])*t,A_[1]+(B_[1]-A_[1])*t; w=np.array([-(B_[1]-A_[1]),B_[0]-A_[0]]); w/=np.linalg.norm(w); o=RG.choice([-1,1])*RG.uniform(1.6,3.4); stone(int(RG.integers(0,5)),x+w[0]*o,z+w[1]*o,RG.uniform(.4,1.3),RG.uniform(0,6.28),.3)
for x,z,s,k in ((-13.6,139.0,2.6,0),(-6.4,139.4,2.3,1),(-14.6,143.6,1.9,2),(-4.6,143.8,1.7,3),(-11.6,137.6,1.5,4)): stone(k,x,z,s,RG.uniform(0,6),.35)
# ---------- 冰 ----------
def icebed():
    P=[];U_=[];f=[]; n_=0
    for q0,q1 in ((0,2),(3,len(BROOK)-1)):
        PL=BROOK[q0:q1+1]; sg=np.hypot(*(PL[1:,:2]-PL[:-1,:2]).T); s_=np.concatenate([[0],np.cumsum(sg)]); m=int(s_[-1]/.9); T_=np.linspace(0,s_[-1],m+1); C_=np.stack([np.interp(T_,s_,PL[:,k]) for k in range(3)],1); D_=np.gradient(C_[:,:2],axis=0); D_/=np.linalg.norm(D_,axis=1,keepdims=True)
        for i in range(m+1):
            for j in range(7): o=(j/6-.5)*2*(2.5+.5*np.sin(T_[i]*.7)); x,z=C_[i,0]-D_[i,1]*o,C_[i,1]+D_[i,0]*o; P.append((x,C_[i,2]-.02+.05*float(noise(np.array([[x]]),np.array([[z]]),.5,3,60.)[0,0]),z)); U_.append((x/4,z/4))
        for i in range(m):
            for j in range(6): a_=n_+i*7+j; f+=[[a_,a_+1,a_+8],[a_,a_+8,a_+7]]
        n_+=(m+1)*7
    P=np.array(P); f=np.array(f); nn=vnorm(P,f); nn=nn if nn[:,1].sum()>0 else -nn; KS['b'].raw('ice',P,nn,U_,f)
icebed()
def fall():
    a,b=BROOK[2],BROOK[3]; A_=V(a[0],a[2]+.05,a[1]); B_=V(b[0],b[2]-.1,b[1]); d=nz(V(B_[0]-A_[0],0,B_[2]-A_[2])); r=np.array([-d[2],0,d[0]]); nu,nv=34,16; u=np.linspace(-1,1,nu+1); v=np.linspace(0,1,nv+1); U,W=np.meshgrid(u,v,indexing='ij'); wd=2.5+.5*W; base=A_+(B_-A_)*W[...,None]+r*(U*wd)[...,None]; base=base+d*(.95*np.sin(np.pi*np.clip(W*.9+.05,0,1)))[...,None]; q=np.stack([U.ravel()*wd.ravel()*1.6,W.ravel()*.55,np.zeros(U.size)],1); co=fbm(q,1.0,4).reshape(U.shape); co2=np.abs(fbm(q*np.array([2.7,.7,1])+9,1.,3)).reshape(U.shape); base=base+d*((co*.55+co2*.45-.1)*ss(1.05,.75,np.abs(U)))[...,None]; P=base.reshape(-1,3); i=(np.arange(nu)[:,None]*(nv+1)+np.arange(nv)).ravel(); f=np.vstack([np.stack([i,i+1,i+nv+2],1),np.stack([i,i+nv+2,i+nv+1],1)]); nn=vnorm(P,f); nn=nn if (nn@(d+V(0,.4,0))).sum()>0 else -nn; KS['b'].raw('ice',P,nn,np.stack([(U*wd).ravel()/2.2,W.ravel()*1.3],1),f)
    for j in range(38):
        x=RG.uniform(-2.7,2.7); w=RG.uniform(.02,.62); l=RG.uniform(.5,2.0)*(1-w*.4); p=A_+(B_-A_)*w+r*x+d*(.95*np.sin(np.pi*min(1,w*.9+.05))+RG.uniform(.05,.45)); R_=RG.uniform(.06,.17); K=KS['b']; t=np.linspace(0,2*np.pi,7); y=np.array([.10,0,-.35,-.75,-1.])*l; rr=np.array([.7,1.,.72,.34,.02])*R_; v_=np.stack([p[0]+rr[:,None]*np.cos(t),p[1]+np.repeat(y[:,None],7,1),p[2]+rr[:,None]*np.sin(t)],-1).reshape(-1,3); n_=np.tile(np.stack([np.cos(t),t*0+.15,np.sin(t)],1),(5,1)); i=(np.arange(4)[:,None]*7+np.arange(6)).ravel(); K.raw('ice',v_,n_,np.stack([np.tile(t*R_,5)/1.2,np.repeat(y,7)/1.2],1),np.vstack([np.stack([i,i+7,i+8],1),np.stack([i,i+8,i+1],1)]))
fall()
# 屋檐、桥洞、石壁上挂的冰凌
def icicle(K,p,l,R_): t=np.linspace(0,2*np.pi,6); y=np.array([.02,-.3,-.72,-1.])*l; rr=np.array([1.,.74,.36,.02])*R_; v_=np.stack([p[0]+rr[:,None]*np.cos(t),p[1]+np.repeat(y[:,None],6,1),p[2]+rr[:,None]*np.sin(t)],-1).reshape(-1,3); n_=np.tile(np.stack([np.cos(t),t*0+.1,np.sin(t)],1),(4,1)); i=(np.arange(3)[:,None]*6+np.arange(5)).ravel(); K.raw('ice',v_,n_,np.stack([np.tile(t*.05,4),np.repeat(y,6)],1),np.vstack([np.stack([i,i+6,i+7],1),np.stack([i,i+7,i+1],1)]))
f_=slope(5.55,.10,.10,3.62,3.05,3.05,.52,.30)
for a_ in range(4):
    for u in np.arange(.06,.95,.045): p=yawm(a_*np.pi/2+np.pi/2)@f_(np.array([u+RG.uniform(-.015,.015)]),np.array([.985]))[0]+TP; (RG.random()<.62) and icicle(KS['c'],p-V(0,.04,0),RG.uniform(.10,.42),RG.uniform(.012,.024))
f_=slope(7.72,0,2.72,6.62,1.42,3.18,.32,.16)
for z in (0,np.pi):
    for u in np.arange(.05,.96,.04): p=Rp@(yawm(z)@f_(np.array([u+RG.uniform(-.015,.015)]),np.array([.985]))[0])+pp; (RG.random()<.6) and icicle(KS['a'],p-V(0,.03,0),RG.uniform(.10,.46),RG.uniform(.012,.026))
print('冰、石头、灯',round(time.time()-t0,1),flush=True)
# ---------- 树 ----------
def pine2(seed,H_,m0=6,low=.26):
    """近处的松：带根脚的树干、断枝、一层层往下垂的枝，每枝两片弯的"""
    r_=np.random.default_rng(seed); K=Kit(); bd=lambda y: V(.30*np.sin(y*.38+seed),y,.26*np.cos(y*.33+seed*2))-V(.30*np.sin(seed),0,.26*np.cos(seed*2)); ys=np.concatenate([[-.7,-.1,.25,.7],np.linspace(1.4,H_,11)]); R0=.026*H_+.05; rad=lambda y: R0*(1-max(0,y)/H_*.90)+ (.24*R0/.3)*np.exp(-max(0,y+.1)*2.4); t=np.linspace(0,2*np.pi,11); Vv=[];Nn=[];Uu=[]
    for y in ys: c=bd(y); q=rad(y)*(1+.16*np.sin(t*3+seed)*np.exp(-max(0,y)*1.2)+.06*np.sin(t*5+y*2)); Vv.append(np.stack([c[0]+q*np.cos(t),t*0+c[1],c[2]+q*np.sin(t)],1)); Nn.append(np.stack([np.cos(t),t*0,np.sin(t)],1)); Uu.append(np.stack([t/6.283*2,t*0+y/1.6],1))
    ne=11; i=(np.arange(len(ys)-1)[:,None]*ne+np.arange(ne-1)).ravel(); K.raw('bark',np.vstack(Vv),np.vstack(Nn),np.vstack(Uu),np.vstack([np.stack([i,i+ne,i+ne+1],1),np.stack([i,i+ne+1,i+1],1)]))
    for y in r_.uniform(H_*.10,H_*(low+.12),6):
        a=r_.uniform(0,6.28); l=r_.uniform(.25,.8); p=bd(y); d=nz(V(np.cos(a),r_.uniform(-.1,.35),np.sin(a))); s=nz(np.cross([0,1,0],d)); u=np.cross(d,s); th=np.linspace(0,2*np.pi,5); v_=np.vstack([p+(s*np.cos(q)+u*np.sin(q))*.045 for q in th]+[p+d*(l+rad(y))+(s*np.cos(q)+u*np.sin(q))*.014 for q in th]); n_=np.tile(np.array([s*np.cos(q)+u*np.sin(q) for q in th]),(2,1)); k=np.arange(4); K.raw('bark',v_,n_,np.stack([np.tile(th/6.28*.4,2),np.repeat([0,l/1.6],5)],1),np.vstack([np.stack([k,k+5,k+6],1),np.stack([k,k+6,k+1],1)]))
    y=H_*low
    while y<H_*.975:
        q=y/H_; R_=(H_*.31)*(1-q)**.80*ss(low-.08,low+.10,q)+.30; m=int(round(m0*(1-.45*q))); a0=r_.uniform(0,6.28)
        for j in range(m):
            a=a0+j*6.283/m+r_.uniform(-.3,.3); L_=R_*r_.uniform(.72,1.15); el=.18-.42*(1-q)+r_.uniform(-.10,.10); O_=bd(y+r_.uniform(-.12,.12)); h_=V(np.cos(a),0,np.sin(a)); s=nz(np.cross([0,1,0],h_)); w=L_*.46; ns=4 if L_>1.1 else 2; k_=np.linspace(0,1,ns+1); sg=.20*L_; c=O_+np.outer(k_*L_,h_)+np.outer(k_*L_*el-sg*k_**2+.10*L_*k_**3,[0,1,0])
            for tw in (-.42,.42):
                e=s*np.cos(tw)+V(0,1,0)*np.sin(tw); A_=c-np.outer(np.full(ns+1,w)*(.75+.25*k_),e); B_=c+np.outer(np.full(ns+1,w)*(.75+.25*k_),e); nn=nz(np.cross(h_+V(0,el-sg/L_,0),e)); nn=nn if nn[1]>0 else -nn; nn=nz(nn+h_*.45+V(0,.35,0)); sh=.42+.58*np.minimum(1,k_*1.35); lit=(.72+.28*q)*r_.uniform(.88,1.08); col=np.repeat((sh*lit)[:,None],3,1); k=np.arange(ns); K.raw('needle',np.vstack([A_,B_]),np.tile(nn,(2*ns+2,1)),np.vstack([np.stack([k_,k_*0],1),np.stack([k_,k_*0+1],1)]),np.vstack([np.stack([k,k+1,k+ns+2],1),np.stack([k,k+ns+2,k+ns+1],1)]),np.vstack([col,col]))
        y+=H_*(.042+.012*(1-q))*r_.uniform(.85,1.15)
    return K.get()
PN=[pine2(2,8.4,6,.10),pine2(6,11.6,7,.16),pine2(11,14.5,7,.24)]; print('近松',[sum(len(q[3]) for q in p.values()) for p in PN])
r=np.random.default_rng(77); T=[]; TT=[]
def tree(x,z,k,s,near): T.append([round(float(x),2),round(H(x,z)-.05,2),round(float(z),2),k,round(float(r.uniform(0,6.28)),2),round(float(s),2),int(near)]); TT.append((x,z))
for x,z,k,s in ((-26.2,170.2,2,1.0),(-18.4,170.8,1,1.05),(-15.8,177.6,2,.95),(-23.4,181.6,1,1.0),(-28.4,177.0,1,.95),(-20.9,176.6,2,1.12)): tree(x,z,k,s,1); J['round'].append([x,z,.46*s])
M_=5200; PX=r.uniform(-125,98,M_); PZ=r.uniform(30,300,M_); G_=lambda x,z: ground(x[:,None],z[:,None],terr)[:,0]; PR_=reach(PX[:,None],PZ[:,None])[:,0]; PY_=G_(PX,PZ); PG=np.abs(G_(PX+1,PZ)-G_(PX-1,PZ))/2+np.abs(G_(PX,PZ+1)-G_(PX,PZ-1))/2; PB=line(PX[:,None],PZ[:,None],BROOK)[0][:,0]; SI=SP[np.abs(SP[:,1][None]-PZ[:,None]).argmin(1),0]; ns=nf=0; U1=r.random(M_); ST_=[(t[1],t[3]) for t in J['stand']]+[(t[0],t[1]) for t in J['round']]
for i in range(M_):
    x,z,q,y,g=PX[i],PZ[i],PR_[i],PY_[i],PG[i]; wd=148<z<200 and x<2
    if q<(1.1 if wd else 2.4) or g>1.35 or PB[i]<3.4 or (abs(x)<27 and z<35.5): continue
    if q<16 and x<SI[i] and z<130 and U1[i]<.62: continue                                       # 临空那边留出视野
    if x<-44 and 88<z<172 and q<14: continue
    if q<16 and ns>=150 or q>=16 and nf>=300: continue
    if TT and min(np.hypot(x-a_,z-b_) for a_,b_ in TT)<(2.4 if q<16 else 3.8): continue
    if any(np.hypot(x-a_,z-b_)<1.7 for a_,b_ in ST_): continue
    near=q<16; k=int(r.integers(0,3)); sc=r.uniform(.7,1.15) if near else r.uniform(.85,1.35); T.append([round(float(x),2),round(float(y)-.05,2),round(float(z),2),k,round(float(r.uniform(0,6.28)),2),round(float(sc),2),int(near)]); TT.append((x,z)); ns+=near; nf+=not near
    if q<.9: J['round'].append([x,z,.42])
print('树',len(T),'近',sum(t[6] for t in T),round(time.time()-t0,1))
for c in 'abcdw': O.setdefault(c,{}).update(KS[c].get())
J['trees']=T; J['areas']=[list(a) for a in AREAS]; J['fly']=[[f[0],list(f[1]),list(f[2]),f[3],int(round((f[2][2]-f[1][2])/.172))] for f in FLY]; J['wood']=WOOD.tolist(); J['bridge']=[list(BRIDGE[0]),list(BRIDGE[1]),BRIDGE[2],BRIDGE[3]]; J['clear']=list(CLEAR); J['brook']=BROOK.tolist(); J['spine']=[[round(float(q),2) for q in p[:3]] for p in spine()]
RN=lambda o: [RN(q) for q in o] if isinstance(o,(list,tuple)) else round(float(o),3) if isinstance(o,(float,np.floating)) else int(o) if isinstance(o,np.integer) else o
J={k:RN(v) for k,v in J.items()}; pickle.dump(dict(parts=O,J=J,pines=PN),open('build/road.pkl','wb'))
for c in O: print(c,{m:(len(q[0]),len(q[3])) for m,q in O[c].items()},sum(len(q[3]) for q in O[c].values()))
print('写好',round(time.time()-t0,1),'s')
