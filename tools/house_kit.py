"""搭房子的小工具。一栋房子写一遍，按精细度 0/1/2 自动省掉小件。坐标：x 横、y 上、z 朝门口（正面 +z）
材料号见 wall_build.py；顶点带颜色、遮挡、贴图坐标；另记挡人的盒子、能踩的屋顶、灯、人站的位置"""
import numpy as np, ctypes as C
SZ=[1.28,2,3,3,2,1,1,1,3,2,3,2,2,2,2,1,2,2]; TAU=2*np.pi
TILE,STRAW,LIME,MUD,PLANK,WOOD,WIN,DOOR,RUBBLE,BRICK,STONE,FELT,RED,WEED,PAINT,GOLD,RAW,HIDE=range(18)
V=lambda *a: np.array(a,float); nz=lambda v: np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
ss=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); W1=(1,1,1)
rotY=lambda a: np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]])
_L=C.CDLL('build/ao.so'); _f=np.ctypeslib.ndpointer('f4',flags='C'); _L.ao.argtypes=[C.c_int,_f,_f,C.c_int,_f,C.c_int,C.c_float,C.c_float,C.c_float,_f]
def hn(p,s=0): q=np.sin(np.asarray(p,float)@np.array([12.9898,78.233,37.719])+s*3.7)*43758.5453; return q-np.floor(q)        # 一点一个随机数
class H:
    def __init__(s,lod=0,seed=1): s.l=lod; s.B=[]; s.n=0; s.col=[]; s.lamps=[]; s.spots=[]; s.T=[(np.eye(3),np.zeros(3))]; s.r=np.random.default_rng(seed); s.tint=np.ones(3)
    # —— 变换栈 ——
    def at(s,x=0,y=0,z=0,yaw=0.,R=None): R0,t0=s.T[-1]; R=rotY(yaw) if R is None else R; s.T.append((R0@R,t0+R0@V(x,y,z))); return s
    def pop(s): s.T.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.T.pop()
    def add(s,P,N,UV,ly,col,I,fl=0):
        R,t=s.T[-1]; P=np.asarray(P,float).reshape(-1,3)@R.T+t; N=nz(np.asarray(N,float).reshape(-1,3)@R.T); I=np.asarray(I,int).reshape(-1,3); UV=np.asarray(UV,float).reshape(-1,2); UV=UV-np.floor(UV.min(0)); g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); a=np.linalg.norm(g,axis=1); bad=(g*N[I].sum(1)).sum(1)<0; I=I.copy(); I[bad]=I[bad][:,::-1]; I=I[a>1e-7]
        c=np.asarray(col,float)*s.tint; s.B.append((P,N,UV,np.full(len(P),ly),np.broadcast_to(c,(len(P),3)).copy(),np.full(len(P),fl),I+s.n)); s.n+=len(P)
    def quad(s,a,b,c,d,ly,col=W1,uv=None,cu=(0,1),cv=(0,1),fl=0,o=(0,0)):
        """a b c d 从外面看逆时针；cu/cv 是两个方向上切在哪（0..1）；uv='fit' 一格铺满，(u0,v0,u1,v1) 指定，默认按米铺（用位置投影，接得上）"""
        a,b,c,d=(np.asarray(q,float) for q in (a,b,c,d)); u,v=np.meshgrid(cu,cv,indexing='ij'); nu,nv=u.shape; u=u.ravel()[:,None]; v=v.ravel()[:,None]; P=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; n=nz(np.cross(b-a,d-a)) if np.linalg.norm(np.cross(b-a,d-a))>1e-9 else nz(np.cross(c-b,d-b)); 
        if uv is None: ux=nz(b-a) if np.linalg.norm(b-a)>1e-6 else nz(c-d); vx=nz(np.cross(n,ux)); UV=np.stack([P@ux,P@vx],1)/SZ[ly]+o
        else: q=(0,0,1,1) if uv=='fit' else uv; UV=np.hstack([q[0]+(q[2]-q[0])*u,q[1]+(q[3]-q[1])*v])
        i=(np.arange(nu-1)[:,None]*nv+np.arange(nv-1)).ravel(); s.add(P,np.tile(n,(len(P),1)),UV,ly,col,np.vstack([np.stack([i,i+nv,i+nv+1],1),np.stack([i,i+nv+1,i+1],1)]),fl)
    def box(s,c,h,ly=WOOD,col=W1,R=None,skip='',g=None,fl=0,bev=0.,cv=(0,1)):
        """中心、半边长；g 木纹顺着哪个轴（木头类默认最长的）；skip 省掉的面 +x x -x X +y y -y Y +z z -z Z"""
        c=np.asarray(c,float); h=np.asarray(h,float); R=np.eye(3) if R is None else R; g=(int(np.argmax(h)) if ly in (PLANK,WOOD,RED) else 1) if g is None else g; b=min(bev,h.min()*.7) if s.l==0 else 0
        for k,(ax,sg) in dict(x=(0,1),X=(0,-1),y=(1,1),Y=(1,-1),z=(2,1),Z=(2,-1)).items():
            if k in skip: continue
            u,w=[(2,1),(0,2),(0,1)][ax]; 
            if g==u: u,w=w,u
            q=[]
            for su,sw in ((-1,-1),(1,-1),(1,1),(-1,1)): p=np.zeros(3); p[ax]=sg*h[ax]; p[u]=su*(h[u]-b); p[w]=sw*(h[w]-b); q.append(p)
            o=np.zeros(3); o[ax]=sg; q=[c+R@p for p in q]
            if np.cross(q[1]-q[0],q[3]-q[0])@(R@o)<0: q=[q[1],q[0],q[3],q[2]]
            s.quad(*q,ly,col,cv=cv if w==1 else (0,1),fl=fl)
        if b>0:
            for a1,a2,a3 in ((0,1,2),(0,2,1),(1,2,0)):
                for s1 in (1,-1):
                    for s2 in (1,-1): p=np.zeros((4,3)); p[:,a1]=[s1*h[a1],s1*(h[a1]-b),s1*(h[a1]-b),s1*h[a1]]; p[:,a2]=[s2*(h[a2]-b),s2*h[a2],s2*h[a2],s2*(h[a2]-b)]; p[:,a3]=[b-h[a3],b-h[a3],h[a3]-b,h[a3]-b]; w=(R@p.T).T+c; o=np.zeros(3); o[a1]=s1; o[a2]=s2; o=R@o; w=w if np.cross(w[1]-w[0],w[3]-w[0])@o>0 else w[[1,0,3,2]]; s.quad(*w,ly,col,fl=fl)
    def bx(s,x0,x1,y0,y1,z0,z1,ly,col=W1,**k): s.box(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(abs(x1-x0)/2,abs(y1-y0)/2,abs(z1-z0)/2),ly,col,**k)
    def beam(s,a,b,w,h,ly=WOOD,col=W1,up=(0,1,0),**k):
        a=np.asarray(a,float); b=np.asarray(b,float); z=nz(b-a); x=np.cross(up,z); x=nz(x) if np.linalg.norm(x)>1e-3 else V(1,0,0); y=np.cross(z,x); s.box((a+b)/2,(w/2,h/2,np.linalg.norm(b-a)/2),ly,col,R=np.stack([x,y,z],1),g=2,**k)
    def tube(s,pts,r,ly=WOOD,col=W1,n=None,cap=True,fl=0,uvs=None):
        P=np.asarray(pts,float); m=len(P); r=np.broadcast_to(np.asarray(r,float),(m,)); n=n or (8,5,4)[s.l]; D=nz(np.gradient(P,axis=0)); ref=V(0,1,0) if abs(D[0][1])<.9 else V(1,0,0); x=nz(np.cross(ref,D[0])); th=np.linspace(0,TAU,n+1); v=[];nn=[];uv=[]; l=0; reps=max(1,round(TAU*r.max()/SZ[ly])) if ly in (WOOD,RED,PLANK,STRAW,WEED) else TAU*r.max()/SZ[ly]
        for i in range(m):
            if i: l+=np.linalg.norm(P[i]-P[i-1]); 
            x=nz(x-D[i]*(x@D[i])); y=np.cross(D[i],x); q=np.outer(np.cos(th),x)+np.outer(np.sin(th),y); v.append(P[i]+q*r[i]); nn.append(q); uv.append(np.stack([th/TAU*reps,np.full(n+1,l/SZ[ly])],1))
        i=(np.arange(m-1)[:,None]*(n+1)+np.arange(n)).ravel(); s.add(np.vstack(v),np.vstack(nn),np.vstack(uv),ly,col,np.vstack([np.stack([i,i+n+1,i+1],1),np.stack([i+1,i+n+1,i+n+2],1)]),fl)
        if cap and s.l<2:
            for e,sg in ((0,-1),(m-1,1)):
                if r[e]>.02: q=v[e][:-1]; s.add(np.vstack([P[e:e+1],q]),np.tile(D[e]*sg,(n+1,1)),np.vstack([[[.5,.5]],np.stack([.5+np.cos(th[:-1])*r[e]/SZ[ly],.5+np.sin(th[:-1])*r[e]/SZ[ly]],1)]),ly,col,[[0,1+j,1+(j+1)%n] for j in range(n)],fl)
    def post(s,x,z,y0,y1,r,ly=WOOD,col=W1,n=None,tp=.92): 
        if s.l==2: s.bx(x-r*.85,x+r*.85,y0,y1,z-r*.85,z+r*.85,ly,col,skip='yY',g=1)
        else: s.tube([(x,y0,z),(x,y1,z)],[r,r*tp],ly,col,n,cap=False)
    def lathe(s,c,prof,ly,col=W1,n=None,fl=0,sq=False,ph=0.):
        """prof：[(半径,高)…] 自下而上"""
        p=np.asarray(prof,float); n=n or (16,9,6)[s.l]; t=np.linspace(0,TAU,n+1)+ph; d=np.gradient(p,axis=0); d[1:-1]=nz(np.diff(p,axis=0)[:-1])+nz(np.diff(p,axis=0)[1:]); nr=nz(np.stack([d[:,1],-d[:,0]],1)); ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; m=len(p)
        v=np.stack([p[:,:1]*np.cos(t),np.repeat(p[:,1:],n+1,1),p[:,:1]*np.sin(t)],-1).reshape(-1,3)+np.asarray(c,float); q=np.stack([nr[:,:1]*np.cos(t),np.repeat(nr[:,1:],n+1,1),nr[:,:1]*np.sin(t)],-1).reshape(-1,3); k=max(1,round(TAU*p[:,0].max()/SZ[ly])); uv=np.stack([np.tile((t-ph)/TAU*k,(m,1)),np.repeat(ln[:,None]/SZ[ly],n+1,1)],-1).reshape(-1,2); i=(np.arange(m-1)[:,None]*(n+1)+np.arange(n)).ravel(); s.add(v,q,uv,ly,col,np.vstack([np.stack([i,i+n+1,i+n+2],1),np.stack([i,i+n+2,i+1],1)]),fl)
    def grid(s,fn,nu,nv,ly,col=W1,uvf=None,flip=False,fl=0,us=None,vs=None):
        """fn(u,v)→点（u,v 0..1）；法线按曲面算，朝上（flip 朝下）"""
        us=np.linspace(0,1,nu+1) if us is None else np.asarray(us); vs=np.linspace(0,1,nv+1) if vs is None else np.asarray(vs); nu,nv=len(us)-1,len(vs)-1; u,v=(q.ravel() for q in np.meshgrid(us,vs,indexing='ij')); p=fn(u,v); e=2e-3; a=fn(np.minimum(u+e,1),v)-fn(np.maximum(u-e,0),v); b=fn(u,np.minimum(v+e,1))-fn(u,np.maximum(v-e,0)); a=np.where((np.linalg.norm(a,axis=1)<1e-6)[:,None],fn(np.minimum(u+e,1),np.clip(v+.04*np.where(v<.5,1,-1),0,1))-fn(np.maximum(u-e,0),np.clip(v+.04*np.where(v<.5,1,-1),0,1)),a); n=nz(np.cross(a,b)); sg=np.sign(n[:,1].sum()) or 1; n=n*sg*(-1 if flip else 1); i=(np.arange(nu)[:,None]*(nv+1)+np.arange(nv)).ravel(); s.add(p,n,uvf(u,v,p) if uvf else np.stack([p[:,0],p[:,2]],1)/SZ[ly],ly,col,np.vstack([np.stack([i,i+nv+1,i+nv+2],1),np.stack([i,i+nv+2,i+1],1)]),fl)
    def poly(s,pts,n,ly,col=W1,ux=None,fl=0):
        """平的多边形（从第一个点扇开），法线 n"""
        P=np.asarray(pts,float); n=nz(n); ux=nz(np.cross((0,1,0),n)) if ux is None else nz(ux); vx=np.cross(n,ux); s.add(P,np.tile(n,(len(P),1)),np.stack([P@ux,P@vx],1)/SZ[ly],ly,col,[[0,i,i+1] for i in range(1,len(P)-1)],fl)
    def cone(s,c,r0,r1,h,ly,col=W1,n=None): s.lathe(c,[(r0,0),(r1,h)],ly,col,n)
    # —— 墙：a→b 从外面看由左到右，ops 是开口 [(u0,u1,v0,v1,种类,…)]，米 ——
    def wall(s,a,b,y0,y1,ly,col=W1,ops=(),t=.18,frame=WOOD,fc=W1,rows=(.45,.7),win=W1,top=None,inner=False):
        a=V(a[0],0,a[1]); b=V(b[0],0,b[1]); L=np.linalg.norm(b-a); ux=(b-a)/L; n=np.cross(ux,(0,1,0)); y1=float(y1); P=lambda u,v,d=0.: a+ux*u+V(0,v,0)+n*d; ops=[o for o in ops]
        if s.l==2: ops_=[]; cu=[0,L]; cv=[y0,y1]
        else: ops_=ops; cu=sorted({0.,L,*[round(float(q),4) for o in ops for q in o[:2]]}); cv=sorted({y0,y1,*[round(float(y0+q),4) for o in ops for q in o[2:4]],*([min(y0+rows[0],y1-.05),max(y1-rows[1],y0+.05)] if rows and y1-y0>1.4 else [])})
        for i in range(len(cu)-1):
            run=None
            for j in range(len(cv)-1):
                m=((cu[i]+cu[i+1])/2,(cv[j]+cv[j+1])/2-y0); hole=any(o[0]<m[0]<o[1] and o[2]<m[1]<o[3] for o in ops_)
                if hole: 
                    if run is not None: s._strip(P,cu[i],cu[i+1],run,ly,col); run=None
                else: run=(run or [cv[j]])+[cv[j+1]]
            if run is not None: s._strip(P,cu[i],cu[i+1],run,ly,col)
        for o in ops:
            u0,u1,v0,v1,k=o[:5]; v0+=y0; v1+=y0; d=0.012 if s.l==2 else -t; oc=o[5] if len(o)>5 else None
            if s.l<2:
                rl,rc=(ly,np.asarray(col)*.86); 
                for q in ((P(u0,v0),P(u0,v0,-t),P(u0,v1,-t),P(u0,v1)),(P(u1,v0,-t),P(u1,v0),P(u1,v1),P(u1,v1,-t)),(P(u0,v1,-t),P(u1,v1,-t),P(u1,v1),P(u0,v1))[::1],(P(u0,v0),P(u1,v0),P(u1,v0,-t),P(u0,v0,-t))): s.quad(*q,rl,rc)
            if k in ('win','win2'):
                m=max(1,round((u1-u0)/(1.05*(v1-v0)))) if k=='win' else 2
                for i in range(m): x0=u0+(u1-u0)*i/m; x1=u0+(u1-u0)*(i+1)/m; s.quad(P(x0,v0,d),P(x1,v0,d),P(x1,v1,d),P(x0,v1,d),WIN,oc or win,uv='fit',fl=2)
                if s.l==0:
                    w=.075
                    for q in ((u0-.02,u0+w,v0-.02,v1+.02),(u1-w,u1+.02,v0-.02,v1+.02),(u0,u1,v1-w,v1+.03),(u0-.08,u1+.08,v0-.09,v0+.02)): e=.05 if q[3]>v0+.03 else .10; s._slab(P,*q,-t*.8,e,frame,fc)
                elif s.l==1: s._slab(P,u0-.08,u1+.08,v0-.09,v0+.02,-.03,.10,frame,fc)
            elif k=='door':
                s.quad(P(u0,v0,d),P(u1,v0,d),P(u1,v1,d),P(u0,v1,d),DOOR,oc or W1,uv='fit' if u1-u0>1.1 else (0,0,.495,1))
                if s.l<2:
                    w=.11
                    for q in ((u0-.06,u0+w*.6,v0,v1+.05),(u1-w*.6,u1+.06,v0,v1+.05),(u0-.14,u1+.14,v1-.03,v1+.15))[:3 if s.l==0 else 3]: s._slab(P,*q,-t*.7,.06,frame,fc)
                    if s.l==0: s._slab(P,u0,u1,v0,v0+.10,-t*.9,-t*.35,frame,fc)
            elif k=='dark': s.quad(P(u0,v0,-t),P(u1,v0,-t),P(u1,v1,-t),P(u0,v1,-t),WOOD,(.10,.085,.07))
            elif k=='open':                                                  # 敞着的铺面：里头看得见后墙和地
                D=o[5] if len(o)>5 else 2.2; c=(.42,.38,.33)
                if s.l<2: s.quad(P(u0,v0,-D),P(u1,v0,-D),P(u1,v1,-D),P(u0,v1,-D),PLANK,c); s.quad(P(u0,v0,-t),P(u0,v0,-D),P(u0,v1,-D),P(u0,v1,-t),LIME,c); s.quad(P(u1,v0,-D),P(u1,v0,-t),P(u1,v1,-t),P(u1,v1,-D),LIME,c); s.quad(P(u0,v0,0),P(u1,v0,0),P(u1,v0,-D),P(u0,v0,-D),STONE,c); s.quad(P(u0,v1,-D),P(u1,v1,-D),P(u1,v1,-t),P(u0,v1,-t),PLANK,(.3,.26,.22))
                else: s.quad(P(u0,v0,d),P(u1,v0,d),P(u1,v1,d),P(u0,v1,d),WOOD,(.16,.13,.11))
    def _strip(s,P,u0,u1,vs,ly,col): v0,v1=vs[0],vs[-1]; s.quad(P(u0,v0),P(u1,v0),P(u1,v1),P(u0,v1),ly,col,cv=[(q-v0)/(v1-v0) for q in vs])
    def _slab(s,P,u0,u1,v0,v1,d0,d1,ly,col):
        A=[P(u,v,d) for d in (d0,d1) for v in (v0,v1) for u in (u0,u1)]; c=(A[0]+A[7])/2; ux=nz(A[1]-A[0]); n=nz(A[4]-A[0]); s.box(c,(abs(u1-u0)/2,abs(v1-v0)/2,abs(d1-d0)/2),ly,col,R=np.stack([ux,V(0,1,0),n],1),skip='Z')
    # —— 屋顶 ——
    def prof(s,yr,ye,pw): return lambda d: yr-(yr-ye)*(1-(1-np.asarray(d,float))**pw)
    def roof(s,hx,hz,ye,yr,rl=None,dg=0.,lift=0.,out=0.,pw=1.3,ly=TILE,col=W1,sof=WOOD,sc=(.62,.55,.5),th=.13,ridge=.30,rcol=(.75,.76,.76),ends=.35,raft=True,gable=None,gx=None,gcol=W1,barge=True,over=.9,ec=None):
        """双坡/歇山/庑殿：檐口半长 hx、半深 hz；正脊半长 rl（默认 =hx 双坡）；dg 歇山的山花占几成；lift/out 翼角起翘"""
        rl=hx if rl is None else rl; two=rl>=hx-1e-6; y_=s.prof(yr,ye,pw); half=lambda d: rl+(hx-rl)*np.clip((d-dg)/(1-dg),0,1) if not two else np.full_like(np.asarray(d,float),hx); L=s.l
        def cor(q,d): c=np.clip((np.abs(q)-.58)/.42,0,1)**2; return c*d*d
        def fr(sg): return lambda u,v: (lambda q,c: np.stack([(q*half(v)+np.sign(q)*c*out)*sg,y_(v)+c*lift,sg*(v*hz+c*out)],1))(u*2-1,cor(u*2-1,v))
        def sd(sg): return lambda u,v: (lambda q,d: (lambda c: np.stack([sg*(half(d)+c*out),y_(d)+c*lift,-sg*(q*d*hz+np.sign(q)*c*out)],1))(cor(q,d)))(u*2-1,dg+(1-dg)*v)
        S=np.hypot(yr-ye,hz)*1.03; nu=(max(4,int(hx*2/1.4)) if lift else max(1,int(hx/2.2)),4 if lift else 1,2 if lift>.5 else 1)[L]; nv=(6,3,1 if hz<2.6 else 2)[L]; F=[(fr(1),hx,0.),(fr(-1),hx,0.)]+([(sd(1),hz,dg),(sd(-1),hz,dg)] if not two else [])
        ed=np.linspace(0,1,nu+1); ed=ed if not lift else np.unique(np.r_[ed,.05,.12,.21,.79,.88,.95]) if L==0 else V(0,.08,.21,.79,.92,1) if L==1 else ed
        for fn,a,d0 in F:
            tx=lambda u,v,p,fn=fn,a=a: np.stack([(u*2-1)*(half(d0+(1-d0)*v) if a==hx and fn in (F[0][0],F[1][0]) else (d0+(1-d0)*v)*hz)/SZ[ly],-(d0+(1-d0)*v)*S/SZ[ly]],1); s.grid(fn,nu,nv,ly,col,tx,us=ed)
            lo=lambda u,v,fn=fn: fn(u,v)-V(0,th,0); vin=max(0.,1-over*1.25/(hz*(1-d0)))
            if L<2:
                s.grid(lambda u,v: lo(u,vin+(1-vin)*v),nu,1 if L else 2,sof,sc,lambda u,v,p: np.stack([(u*2-1)*a/SZ[sof],v*.6],1),flip=True,us=ed)
                E=fn(ed,np.ones(len(ed))); fa=nz(np.cross(E[-1]-E[0],V(0,1,0))); fa=fa if fa@(fn(np.array([.5]),np.ones(1))-fn(np.array([.5]),np.full(1,.9)))[0]>0 else -fa; m=len(ed); P=np.vstack([E,E-V(0,th,0)]); uu=np.r_[ed,ed]*a*2; s.add(P,np.tile(fa,(2*m,1)),np.stack([uu/SZ[ly],np.r_[np.full(m,.1),np.zeros(m)]],1),ly if ly in (STRAW,WEED) else sof if ec is None else ec,(np.asarray(sc)*.9 if ly not in (STRAW,WEED) else np.asarray(col)*.72),np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
            if L==0 and ly==TILE:                                              # 瓦当滴水、椽子头
                step=.32; n=int(2*a/step); us=(np.arange(n)+.5)/n; e=fn(us,np.ones(n)); e2=fn(us,np.full(n,1-.42/(hz*(1-d0)))); t=np.linspace(0,np.pi,5); r=.078; D=nz(e-e2); X=nz(np.cross(np.broadcast_to(V(0,1,0),D.shape),D)); U=np.cross(D,X); A=np.cos(t)[None,:,None]*X[:,None]*r+np.sin(t)[None,:,None]*U[:,None]*r*1.05; p0=e2[:,None]+A; p1=(e+D*.05)[:,None]+A; o=np.arange(n)[:,None]*10; k=len(t); q=np.concatenate([p0,p1],1).reshape(-1,3); nn=np.concatenate([A,A],1).reshape(-1,3)/r; I=np.vstack([np.hstack([o+j,o+j+k,o+j+k+1]) for j in range(k-1)]+[np.hstack([o+j,o+j+k+1,o+j+1]) for j in range(k-1)]); s.add(q,nn,np.tile(np.stack([np.linspace(.03,.22,k).tolist()*2,[.70]*k+[.40]*k],1),(n,1)),ly,np.asarray(col)*.82,I)
                q=((e+D*.052)[:,None]+np.concatenate([A*1.12,A[:,::-1][:,1:4]*[[1,-.35,1]]*.9-U[:,None]*.05],1)).reshape(-1,3); w=q.shape[0]//n; o=np.arange(n)[:,None]*w; s.add(q,np.repeat(D,w,0),np.tile([[.125,.55]],(len(q),1)),ly,np.asarray(col)*.62,np.vstack([np.hstack([o,o+j,o+j+1]) for j in range(1,w-1)]))
                if raft:
                    a_=fn(us[::1],np.full(n,max(vin,0)))-V(0,th+.05,0); b_=fn(us,np.full(n,1-.10/hz))-V(0,th+.05,0)
                    for i in range(0,n): s.beam(a_[i],b_[i],.075,.085,sof if sof!=RED else WOOD,np.asarray(sc)*1.25,skip='yZ')
        if two:                                                               # 两头：博风板和山花
            for sg in (1,-1):
                d=np.linspace(0,1,(6,3,2)[L]+1)
                for f in (1,-1):
                    p=np.stack([np.full(len(d),sg*hx),y_(d),f*d*hz],1); w=th+(.16 if barge else .02); q=p-V(0,w,0); m=len(d); s.add(np.vstack([p,q]),np.tile(V(sg,0,0),(2*m,1)),np.stack([np.r_[d,d]*S/SZ[sof if barge and ly not in (STRAW,WEED) else ly],np.r_[np.full(m,w),np.zeros(m)]/SZ[ly]],1)[:,::-1],sof if barge and ly not in (STRAW,WEED) else ly,np.asarray(sc) if ly not in (STRAW,WEED) else np.asarray(col)*.75,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
                    if L<2: r=p-V(sg*(.9 if gx is None else hx-gx),0,0); s.add(np.vstack([q,r-V(0,th,0)]),np.tile(V(0,-1,0),(2*m,1)),np.stack([np.r_[np.zeros(m),np.full(m,.5)],np.r_[d,d]*S/SZ[sof]],1),sof,np.asarray(sc)*.8,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
        if gable is not None:                                                  # 山墙尖：从墙顶 gy 到屋面底下
            for sg in (1,-1):
                gw,gy=gable[1],gable[2]; d=np.linspace(-1,1,(11,5,3)[L]); zz=d*gw; top=y_(np.abs(zz)/hz)-th*.6; x=sg*(gx if gx is not None else hx-.9); m=len(d); P=np.vstack([np.stack([np.full(m,x),np.full(m,gy),zz],1),np.stack([np.full(m,x),np.maximum(top,gy),zz],1)]); s.add(P,np.tile(V(sg,0,0),(2*m,1)),np.stack([-sg*P[:,2],P[:,1]],1)/SZ[gable[0]],gable[0],gcol,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
        if not two and dg>0:                                                   # 歇山的山花
            for sg in (1,-1):
                x=sg*(rl-.45); yb=float(y_(dg))+.05; zb=dg*hz; d=np.linspace(0,dg,(5,3,2)[L]); m=len(d)
                for f in (1,-1): p=np.stack([np.full(m,sg*rl),y_(d),f*d*hz],1); q=p-V(0,th+.20,0); s.add(np.vstack([p,q]),np.tile(V(sg,0,0),(2*m,1)),np.stack([np.r_[np.full(m,.35),np.zeros(m)],np.r_[d,d]*S/SZ[sof]],1),sof,np.asarray(sc),np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)])); r=p-V(sg*.46,th*.7,0); s.add(np.vstack([q,r]),np.tile(V(0,-1,0),(2*m,1)),np.stack([np.r_[np.zeros(m),np.full(m,.3)],np.r_[d,d]*S/SZ[sof]],1),sof,np.asarray(sc)*.6,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
                g=np.linspace(-1,1,(9,5,3)[L]); k=len(g); zz=g*zb; tp_=y_(np.abs(zz)/hz)-th*.5; s.add(np.vstack([np.stack([np.full(k,x),np.full(k,yb-.3),zz],1),np.stack([np.full(k,x),np.maximum(tp_,yb-.3),zz],1)]),np.tile(V(sg,0,0),(2*k,1)),np.stack([np.r_[zz,zz],np.r_[np.full(k,yb),tp_]],1)/SZ[RED],RED if sof==RED else PLANK,(.9,.9,.9),np.vstack([[[i,i+1,k+i+1],[i,k+i+1,k+i]] for i in range(k-1)]))
        if ridge and ly in (TILE,GOLD):                                       # 正脊、垂脊、戗脊
            rr=ridge; xs=np.linspace(-1,1,(9,3,2)[L]); up=ends*np.clip((np.abs(xs)-.55)/.45,0,1)**2; P=np.stack([xs*(rl+(.1 if two else -.1)),yr+rr*.32+up,xs*0],1)
            m_=ly if ly==GOLD else BRICK; w=rr*.28; yb=yr-.16; tp=P[:,1]+rr*.5
            for i in range(len(P)-1):
                for sg in (1,-1): a_,b_=(i,i+1) if sg>0 else (i+1,i); s.quad((P[a_,0],yb,sg*w),(P[b_,0],yb,sg*w),(P[b_,0],tp[b_],sg*w),(P[a_,0],tp[a_],sg*w),m_,rcol)
                s.quad((P[i,0],tp[i],w),(P[i+1,0],tp[i+1],w),(P[i+1,0],tp[i+1],-w),(P[i,0],tp[i],-w),m_,rcol)
                if L==0: s.beam((P[i,0],tp[i]+rr*.04,0),(P[i+1,0],tp[i+1]+rr*.04,0),rr*.78,rr*.20,m_,np.asarray(rcol)*.78,skip='')
            for sg,e in ((1,-1),(-1,0)): s.quad(*[(P[e,0],yb,sg*w),(P[e,0],yb,-sg*w),(P[e,0],tp[e],-sg*w),(P[e,0],tp[e],sg*w)],m_,rcol)
            if L<2 and ends>.2:
                for sg in (1,-1): e=P[-1] if sg>0 else P[0]; h=ends*1.5; q=np.array([(0,-.2,0),(.10,.25,0),(.02,.65,0),(-.28,.95,0),(-.50,.80,0)])*h*V(sg,1,1)+e+V(-sg*.12,0,0); s.tube(q,np.array([.34,.32,.24,.15,.04])*h,ly if ly==GOLD else STONE,np.asarray(rcol)*(.85 if ly!=GOLD else 1),n=5)
            if not two and L<2:
                for fx in (1,-1):
                    for fz in (1,-1):
                        d=np.linspace(max(dg,.02),1.0,(7,3,2)[L]); c=d*d; p=np.stack([fx*(half(d)+c*out),y_(d)+c*lift+rr*.18,fz*(d*hz+c*out)],1); e=p[-1]+nz(p[-1]-p[-2])*V(1,0,1)*.25+V(0,.18+.3*lift,0); s.tube(np.vstack([p,e[None]]),np.r_[np.full(len(d),rr*.34),.03],ly if ly==GOLD else BRICK,np.asarray(rcol)*.9,n=5)
                        if dg>0: q=np.linspace(0,dg,3); p=np.stack([np.full(3,fx*rl),y_(q)+rr*.18,fz*q*hz],1); s.tube(p,rr*.32,ly if ly==GOLD else BRICK,np.asarray(rcol)*.9,n=5)
            elif two and L==0 and ends>.2:
                for fx in (1,-1):
                    for fz in (1,-1): d=np.linspace(0,.97,6); p=np.stack([np.full(6,fx*(hx-.16)),y_(d)+rr*.15,fz*d*hz],1); s.tube(p,rr*.26,BRICK,np.asarray(rcol)*.9,n=5)
        s.rf=getattr(s,'rf',[]); R,t=s.T[-1]; yaw=float(np.arctan2(R[0,2],R[2,2])); s.rf.append([round(float(t[0]),2),round(float(t[2]),2),round(yaw,3),round(hx,2),round(hz,2),round(ye+float(t[1]),2),round(yr+float(t[1]),2),round(rl,2)]); return y_
    def thatch(s,hx,hz,ye,yr,ly=STRAW,col=W1,th=.34,pw=1.12,sag=.10,sd=1,over=.55,hip=0.,ridge=True,sticks=True):
        """草顶：厚厚一层，边是圆的，下沿参差；hip 两头往里收多少"""
        L=s.l; nu,nv=((max(8,int(hx*2/.55)),7),(5,3),(1,1))[L]; y_=s.prof(yr,ye,pw); rs=np.random.default_rng(sd); ph=rs.uniform(0,9,6)
        wob=lambda x,z: (np.sin(x*1.3+ph[0])*np.sin(z*1.7+ph[1])*.055+np.sin(x*3.1+ph[2]+z*2.3)*.025+np.sin(x*7.7+ph[3])*np.sin(z*5.9+ph[4])*.016)*(1 if L==0 else .6)
        hl=lambda d: hx-hip*(1-np.asarray(d,float))
        def fr(sg): return lambda u,v: (lambda q: (lambda x,z: np.stack([x*sg,y_(v)-sag*(1-q*q)*(1-v)*1.2+wob(x,z)-.16*np.clip((v-.86)/.14,0,1)**2,sg*z],1))(q*hl(v),v*hz))(u*2-1)
        S=np.hypot(yr-ye,hz); vs=(np.r_[0,.2,.4,.58,.74,.87,.95,1.],np.r_[0,.45,.87,1.],[0,1.])[L]
        for sg in (1,-1):
            fn=fr(sg); s.grid(fn,nu,nv,ly,col,lambda u,v,p: np.stack([(u*2-1)*hl(v)/SZ[ly],-v*S/SZ[ly]],1),vs=vs); m=(nu*4 if L==0 else nu)+1; u=np.linspace(0,1,m); e=fn(u,np.ones(m)); rg=rs.uniform(-.09,.09,m) if L==0 else np.zeros(m); b=e*V(1,1,1)-V(0,th*.62,0)+V(0,1,0)*rg[:,None]-V(0,0,sg)*(.10+.05*rs.random(m))[:,None]; n=np.tile(V(0,.15,sg),(m,1)); s.add(np.vstack([e,b]),np.vstack([n,n]),np.stack([np.r_[u,u]*hx*2/SZ[ly],np.r_[np.full(m,.30),np.zeros(m)]],1),ly,np.asarray(col)*.80,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
            if L<2: s.grid(lambda u,v: fn(u,v)-V(0,th*.80,0)-np.stack([u*0,u*0,sg*.12*v],1),max(1,nu//4),3 if L==0 else 1,ly,np.asarray(col)*.42,lambda u,v,p: np.stack([p[:,0]/2,v*.3],1),flip=True)
        for sg in (1,-1):                                                      # 两头
            d=np.linspace(0,1,(7,3,2)[L]); m=len(d)
            for f in (1,-1): p=fr(f)(np.full(m,1. if sg*f>0 else 0.),d); q=p-V(0,th*.9,0)-V(sg*.10,0,0); q[:,1]+=(rs.uniform(-.05,.05,m) if L==0 else 0); s.add(np.vstack([p,q]),np.tile(V(sg,.1,0),(2*m,1)),np.stack([np.r_[d,d]*S/SZ[ly],np.r_[np.full(m,.18),np.zeros(m)]],1),ly,np.asarray(col)*.76,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
        if ridge and L<2:
            x=np.linspace(-1,1,(9,3)[L])*(hx-hip+.05); s.tube(np.stack([x,yr+.03+wob(x,x*0)*1.2-sag*(1-(x/hx)**2)*1.2,x*0],1),.17,ly,np.asarray(col)*.92,n=(8,5)[L])
            if L==0 and sticks:
                for x in np.arange(-hx+hip+.5,hx-hip-.2,.95):
                    y0=yr-sag*(1-(x/hx)**2)*1.2
                    for f in (1,-1): j=rs.uniform(-.08,.08); s.beam((x+j,y0-.42,-f*.55),(x-j,y0+.36,f*.16),.05,.05,WOOD,(.9,.85,.8))
        s.rf=getattr(s,'rf',[]); R,t=s.T[-1]; s.rf.append([round(float(t[0]),2),round(float(t[2]),2),round(float(np.arctan2(R[0,2],R[2,2])),3),round(hx,2),round(hz,2),round(ye+float(t[1]),2),round(yr+float(t[1]),2),round(hx-hip,2)]); return y_
    def pyr(s,n,r,ye,yr,lift=.5,out=.35,pw=1.45,ly=TILE,col=W1,sof=WOOD,sc=(.62,.55,.5),th=.12,over=.9,top=True,r0=.0,ridge=.24,rcol=(.75,.76,.76),ph=None):
        """攒尖顶 / 塔檐：n 边，r 檐口外接圆半径；r0>0 是一圈腰檐"""
        L=s.l; ap=np.cos(np.pi/n); y_=s.prof(yr,ye,pw); ph=(np.pi/n) if ph is None else ph; R_=lambda d: r0+(r-r0)*d; nu=(6 if n<=6 else 4,2,1)[L]; nv=(5,2,1)[L]
        for k in range(n):
            a=TAU*k/n+ph; Rm=rotY(a); fn=lambda u,v: (lambda q,c: np.stack([q*R_(v)*np.sin(np.pi/n)+np.sign(q)*c*out*np.sin(np.pi/n),y_(v)+c*lift,R_(v)*ap+c*out*ap],1)@Rm.T)(u*2-1,np.clip((np.abs(u*2-1)-.35)/.65,0,1)**2*v*v); W_=2*r*np.sin(np.pi/n); S=np.hypot(yr-ye,(r-r0)*ap)
            us=np.linspace(0,1,nu+1); s.grid(fn,nu,nv,ly,col,lambda u,v,p: np.stack([(u*2-1)*R_(v)*np.sin(np.pi/n)/SZ[ly],-v*S/SZ[ly]],1),us=us)
            if L<2:
                vin=max(0,1-over/((r-r0)*ap)); s.grid(lambda u,v: fn(u,vin+(1-vin)*v)-V(0,th,0),nu,1,sof,sc,lambda u,v,p: np.stack([(u*2-1)*W_/2/SZ[sof],v*.5],1),flip=True,us=us); E=fn(us,np.ones(nu+1)); m=nu+1; s.add(np.vstack([E,E-V(0,th,0)]),np.tile(Rm@V(0,0,1),(2*m,1)),np.stack([np.r_[us,us]*W_/SZ[sof],np.r_[np.full(m,.1),np.zeros(m)]],1),sof,np.asarray(sc)*.9,np.vstack([[[i,i+1,m+i+1],[i,m+i+1,m+i]] for i in range(m-1)]))
            if L==0 and ly==TILE:
                q=max(2,int(W_/.34)); u=(np.arange(q)+.5)/q; e=fn(u,np.ones(q)); e2=fn(u,np.full(q,1-.34/((r-r0)*ap)))
                for i in range(q): d=nz(e[i]-e2[i]); s.tube([e2[i]+V(0,.02,0),e[i]+d*.05+V(0,.02,0)],.075,ly,np.asarray(col)*.75,n=6)
            if L<2 and ridge: d=np.linspace(.03 if r0==0 else 0,1,(6,3)[L]); c=d*d; ca=a+np.pi/n; dr=V(np.sin(ca),0,np.cos(ca)); p=np.outer(R_(d)+c*out,dr); p[:,1]=y_(d)+c*lift+ridge*.2; e=p[-1]+dr*.22+V(0,.16+.3*lift,0); s.tube(np.vstack([p,e[None]]),np.r_[np.full(len(d),ridge*.36),.03],ly if ly==GOLD else BRICK,np.asarray(rcol)*.9,n=5)
        if top: s.lathe((0,yr-.12,0),[(.30,0),(.34,.12),(.18,.22),(.20,.30),(.30,.44),(.30,.58),(.16,.76),(.05,.96),(.0,1.05)],GOLD if top=='gold' else STONE,W1 if top=='gold' else (.8,.8,.78),n=(10,6,4)[L])
        return y_
    # —— 挡人的、能踩的 ——（本地坐标；yaw 用当前变换的）
    def solid(s,x0,x1,z0,z1,y0,y1,tp=0): R,t=s.T[-1]; c=R@V((x0+x1)/2,0,(z0+z1)/2)+t; s.col.append([round(float(c[0]),2),round(float(c[2]),2),round(float(np.arctan2(R[0,2],R[2,2])),3),round((x1-x0)/2,2),round((z1-z0)/2,2),round(y0+float(t[1]),2),round(y1+float(t[1]),2),tp])
    def ramp(s,x0,x1,z0,z1,y0,y1): s.solid(x0,x1,z0,z1,y0,y1,1)               # z0 处高 y0、z1 处高 y1 的坡（台阶）
    def pole(s,x,z,r,y0,y1): R,t=s.T[-1]; c=R@V(x,0,z)+t; s.col.append([round(float(c[0]),2),round(float(c[2]),2),0,round(r,2),0,round(y0+float(t[1]),2),round(y1+float(t[1]),2),2])
    def lamp(s,x,y,z,r=1.,k=0): R,t=s.T[-1]; c=R@V(x,y,z)+t; s.lamps.append([*[round(float(q),2) for q in c],r,k])
    def spot(s,x,z,yaw=0.,k=0,y=0.): R,t=s.T[-1]; c=R@V(x,y,z)+t; s.spots.append([*[round(float(q),2) for q in c],round(float(np.arctan2(R[0,2],R[2,2])+yaw),2),k])
    def done(s,rays=None,mx=3.2,gk=.55,amb=None):
        P,N,UV,Ly,Co,Fl,I=(np.concatenate([b[i] for b in s.B]) for i in range(7)); a=np.zeros(len(P),'f4'); T=P[I].reshape(-1,9).astype('f4'); _L.ao(len(P),P.astype('f4').copy(),N.astype('f4').copy(),len(I),T.copy(),rays or (96,64,48)[s.l],mx,0.,gk,a); a=np.clip((a-.06)/.86,0,1)**1.15; a=np.where(Fl==3,1,np.clip(a,.10,1)); return dict(P=P,N=N,UV=UV,L=Ly,C=Co,A=a,W=Fl,I=I,col=s.col,rf=getattr(s,'rf',[]),lamps=s.lamps,spots=s.spots)
