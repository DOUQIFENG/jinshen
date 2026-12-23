"""搭建筑的小工具：盒子、柱子、屋面、椽子、斗栱；自带世界尺度 UV 和顶点色"""
import numpy as np
V=lambda *a: np.array(a,float); nz=lambda a: a/np.linalg.norm(a)
class Kit:
    def __init__(s): s.m={}
    def raw(s,mat,v,n,uv,f,col=(1,1,1)):
        q=s.m.setdefault(mat,[[],[],[],[],[],0]); v=np.asarray(v,float).reshape(-1,3); q[0].append(v); q[1].append(np.asarray(n,float).reshape(-1,3)); uv=np.asarray(uv,float).reshape(-1,2); q[2].append(uv-np.floor(uv.min(0))); q[3].append(np.asarray(f,int).reshape(-1,3)+q[5]); c=np.asarray(col,float); q[4].append(np.broadcast_to(c,(len(v),3)) if c.ndim==1 else c); q[5]+=len(v)
    def quad(s,mat,a,b,c,d,col=(1,1,1),uvs=1.,sub=0,uv0=(0,0),fit=None):
        """a b c d 逆时针；sub 为最大边长"""
        a,b,c,d=map(lambda q:np.asarray(q,float),(a,b,c,d)); L=np.linalg.norm(b-a); H=np.linalg.norm(d-a); nu=max(1,int(np.ceil(L/sub))) if sub else 1; nv=max(1,int(np.ceil(H/sub))) if sub else 1; u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij'); u=u.ravel()[:,None]; v=v.ravel()[:,None]; p=(a*(1-u)+b*u)*(1-v)+(d*(1-u)+c*u)*v; n=nz(np.cross(b-a,d-a)); ux=nz(b-a); vx=np.cross(n,ux)
        uv=np.stack([p@ux,p@vx],1)/uvs+uv0 if fit is None else np.hstack([u*fit[0],v*fit[1]])+uv0; i=(np.arange(nu)[:,None]*(nv+1)+np.arange(nv)).ravel(); f=np.vstack([np.stack([i,i+nv+1,i+nv+2],1),np.stack([i,i+nv+2,i+1],1)]); s.raw(mat,p,np.tile(n,(len(p),1)),uv,f,col)
    def box(s,mat,c,h,R=None,col=(1,1,1),uvs=1.,bev=0,sub=0,skip=''):
        c=np.asarray(c,float); h=np.asarray(h,float); R=np.eye(3) if R is None else R; b=min(bev,h.min()*.6)
        for k,(ax,sg,u,w) in dict(e=(0,1,2,1),w=(0,-1,2,1),t=(1,1,0,2),b=(1,-1,0,2),n=(2,1,0,1),s=(2,-1,0,1)).items():
            if k in skip: continue
            q=[]
            for su,sw in ((-1,-1),(1,-1),(1,1),(-1,1)): p=np.zeros(3); p[ax]=sg*h[ax]; p[u]=su*(h[u]-b); p[w]=sw*(h[w]-b); q.append(p)
            q=[c+R@p for p in q]; nn=np.cross(q[1]-q[0],q[3]-q[0]); o=R@(np.eye(3)[ax]*sg)
            if nn@o<0: q=[q[1],q[0],q[3],q[2]]
            s.quad(mat,*q,col=col,uvs=uvs,sub=sub)
        if b>0:
            E=[(0,1,2),(0,2,1),(1,2,0)]
            for a1,a2,a3 in E:
                for s1 in (1,-1):
                    for s2 in (1,-1):
                        p=np.zeros((4,3)); p[:,a1]=[s1*h[a1],s1*(h[a1]-b),s1*(h[a1]-b),s1*h[a1]]; p[:,a2]=[s2*(h[a2]-b),s2*h[a2],s2*h[a2],s2*(h[a2]-b)]; p[:,a3]=[-(h[a3]-b),-(h[a3]-b),h[a3]-b,h[a3]-b]; o=np.zeros(3); o[a1]=s1; o[a2]=s2; w=(R@p.T).T+c; o=R@nz(o)
                        if np.cross(w[1]-w[0],w[3]-w[0])@o<0: w=w[[1,0,3,2]]
                        s.quad(mat,*w,col=col,uvs=uvs)
    def lathe(s,mat,c,prof,n=16,col=(1,1,1),uvs=1.,R=None,sub=0):
        """prof: [(r,y),...] 自下而上"""
        P=[]; 
        for i in range(len(prof)-1):
            a,b=np.array(prof[i],float),np.array(prof[i+1],float); k=max(1,int(np.ceil(np.linalg.norm(b-a)/sub))) if sub else 1; P+=[a+(b-a)*j/k for j in range(k)]
        P.append(np.array(prof[-1],float)); P=np.array(P); t=np.linspace(0,2*np.pi,n+1); d=np.gradient(P,axis=0); nr=np.stack([d[:,1],-d[:,0]],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9); ln=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))])
        v=np.stack([P[:,0][:,None]*np.cos(t),np.repeat(P[:,1][:,None],n+1,1),P[:,0][:,None]*np.sin(t)],-1).reshape(-1,3); nn=np.stack([nr[:,0][:,None]*np.cos(t),np.repeat(nr[:,1][:,None],n+1,1),nr[:,0][:,None]*np.sin(t)],-1).reshape(-1,3); rm=P[:,0].max(); uv=np.stack([np.tile(t*rm,(len(P),1)),np.repeat(ln[:,None],n+1,1)],-1).reshape(-1,2)/uvs; i=(np.arange(len(P)-1)[:,None]*(n+1)+np.arange(n)).ravel(); f=np.vstack([np.stack([i,i+n+1,i+n+2],1),np.stack([i,i+n+2,i+1],1)]); R=np.eye(3) if R is None else R; s.raw(mat,(R@v.T).T+np.asarray(c,float),(R@nn.T).T,uv,f,col)
    def beam(s,mat,a,b,w,h,col=(1,1,1),uvs=1.,up=(0,1,0),bev=0,sub=0,skip=''):
        a=np.asarray(a,float); b=np.asarray(b,float); z=nz(b-a); x=nz(np.cross(up,z)); y=np.cross(z,x); s.box(mat,(a+b)/2,(w/2,h/2,np.linalg.norm(b-a)/2),np.stack([x,y,z],1),col,uvs,bev,sub,skip)
    def surf(s,mat,fn,nu,nv,col=(1,1,1),uvf=None,flip=False,up=0):
        u,v=np.meshgrid(np.linspace(0,1,nu+1),np.linspace(0,1,nv+1),indexing='ij'); p=fn(u.ravel(),v.ravel()); e=1e-3; pu=fn(np.minimum(u.ravel()+e,1),v.ravel())-fn(np.maximum(u.ravel()-e,0),v.ravel()); pv=fn(u.ravel(),np.minimum(v.ravel()+e,1))-fn(u.ravel(),np.maximum(v.ravel()-e,0)); n=np.cross(pu,pv); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); i=(np.arange(nu)[:,None]*(nv+1)+np.arange(nv)).ravel(); f=np.vstack([np.stack([i,i+nv+1,i+nv+2],1),np.stack([i,i+nv+2,i+1],1)])
        if up and np.sign(n[:,1].mean())!=up: n=-n
        elif flip and not up: n=-n
        s.raw(mat,p,n,uvf(u.ravel(),v.ravel(),p) if uvf else np.stack([p[:,0],p[:,2]],1),f,col)
    def get(s):
        o={}
        for k,q in s.m.items():
            v,n,uv,f,c=(np.vstack(q[i]) for i in range(5)); g=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); bad=(g*n[f].sum(1)).sum(1)<0; f=f.copy(); f[bad]=f[bad][:,::-1]; ok=np.linalg.norm(g,axis=1)>1e-9; o[k]=(v,n,uv,f[ok],c)
        return o
RED=(.62,.085,.055); RED2=(.42,.05,.035); TEAL=(.07,.30,.28); BLUE=(.06,.14,.36); GOLDC=(.86,.58,.20); DARKW=(.10,.065,.045); WHITE=(.75,.72,.66)
def slope(y0,z0,a0,y1,z1,a1,lift,out,pw=1.45):
    """一面坡：s∈[-1,1] 沿檐口，d 从上到下。返回 fn(u,v)->点；朝 +z"""
    def fn(u,v):
        s=u*2-1; c=np.clip((np.abs(s)-.62)/.38,0,1)**2; x=s*(a0+(a1-a0)*v)+np.sign(s)*c*out*v**2*.6; y=y0-(y0-y1)*(1-(1-v)**pw)+lift*c*v**2; z=z0+(z1-z0)*v+c*out*v**2; return np.stack([x,y,z],1)
    return fn
import os; FAR=bool(os.environ.get('FAR'))
def roof(K,cx,cz,sides,step=.32,over=2.2,lamp=None):
    """sides: [(角度, slope 参数)]"""
    for ang,(y0,z0,a0,y1,z1,a1,lift,out) in sides:
        fn0=slope(y0,z0,a0,y1,z1,a1,lift,out); c,s_=np.cos(ang),np.sin(ang); R=np.array([[c,0,s_],[0,1,0],[-s_,0,c]]); T=V(cx,0,cz); fn=lambda u,v: (R@fn0(u,v).T).T+T; L=np.hypot(y0-y1,z1-z0)*1.03
        K.surf('tile',fn,max(8,int(a1*2/.9)),9,uvf=lambda u,v,p: np.stack([((R.T@(p-T).T).T)[:,0]/1.28,-v*L/1.28],1),up=1)
        lo=lambda u,v,d: fn(u,v)-V(0,d,0)
        if FAR:
            K.surf('lacq',lambda u,v: fn(u,.3+.7*v)-V(0,.25,0),max(6,int(a1*2/2.5)),2,col=TEAL,uvf=lambda u,v,p: np.stack([p[:,0]/2,v],1),up=-1); continue
        # 檐口：滴水瓦当、连檐、椽子、望板
        n=int(2*a1/step); us=(np.arange(n)+.5)/n; ed=fn(us,np.ones(n)); e2=fn(us,np.full(n,.93)); vin=1-over/abs(z1-z0); ri=fn(us,np.full(n,vin))
        for i in range(n):
            d=nz(ed[i]-e2[i]); up=nz(np.cross(np.cross(d,[0,1,0]),d)); x=np.cross(up,d); t=np.linspace(0,np.pi,6); r=.082; a=np.array([x*np.cos(q)*r+up*np.sin(q)*r*1.05 for q in t]); p0=e2[i]+a; p1=ed[i]+d*.05+a; v=np.vstack([p0,p1]); nn=np.vstack([a,a])/r; f=[]
            for j in range(5): f+=[[j,j+6,j+7],[j,j+7,j+1]]
            K.raw('tile',v,nn,np.tile([[.125,.5]],(12,1)),f); ce=ed[i]+d*.05; cap=np.vstack([ce-up*.02]+[ce+q*1.12 for q in a]+[ce-up*.09]); K.raw('tile',cap,np.tile(d,(len(cap),1)),np.tile([[.125,.45]],(len(cap),1)),[[0,j+2,j+1] for j in range(5)]+[[0,1,7],[0,7,6]])
        uu=np.linspace(0,1,max(10,int(a1*2/1.0))); E=fn(uu,np.ones(len(uu)))
        for i in range(len(uu)-1): K.beam('lacq',E[i]-V(0,.13,0)-R@V(0,0,.06),E[i+1]-V(0,.13,0)-R@V(0,0,.06),.10,.13,RED2,uvs=2.)
        for i in range(n):
            for (va,vb,w,dy,cl) in ((vin,.80,.105,.24,TEAL),(.62,.965,.09,.15,BLUE if i%2 else TEAL)):
                if va<vin: va=vin
                a=fn(us[i:i+1],np.array([va]))[0]-V(0,dy,0); b=fn(us[i:i+1],np.array([vb]))[0]-V(0,dy,0); K.beam('lacq',a,b,w,w*1.05,cl,uvs=2.,skip='ts'); 
                e=nz(b-a); q=b+e*.004; K.box('gold' if vb>.9 else 'lacq',q,(w*.32,w*.32,.004),np.stack([nz(np.cross([0,1,0],e)),np.cross(e,nz(np.cross([0,1,0],e))),e],1),GOLDC,skip='ewtbs')
        K.surf('lacq',lambda u,v: fn(u,vin+(1-vin)*v)-V(0,.085,0),max(8,int(a1*2/.9)),4,col=RED2,uvf=lambda u,v,p: np.stack([p[:,0]/2,v],1),up=-1)
def ridge(K,a,b,w,h,sag=0,mat='tile'):
    a=V(*a);b=V(*b); n=max(2,int(np.linalg.norm(b-a)/1.2)); P=[a+(b-a)*i/n-V(0,sag*4*(i/n)*(1-i/n),0) for i in range(n+1)]
    for i in range(n):
        K.beam(mat,P[i],P[i+1],w,h,uvs=2.); K.beam(mat,P[i]+V(0,h*.55,0),P[i+1]+V(0,h*.55,0),w*1.35,.07,uvs=2.); K.beam(mat,P[i]+V(0,h*.62,0),P[i+1]+V(0,h*.62,0),w*.7,.12,uvs=2.)
def dougong(K,p,ang,sc=1.):
    """一攒斗栱，朝 ang 方向挑出"""
    if FAR: return
    c,s_=np.cos(ang),np.sin(ang); R=np.array([[c,0,s_],[0,1,0],[-s_,0,c]]); p=V(*p); B=lambda c_,h,cl: K.box('lacq',p+R@(V(*c_)*sc),V(*h)*sc,R,cl,uvs=2.)
    B((0,.10,0),(.17,.10,.17),BLUE); B((0,.27,.10),(.055,.075,.42),TEAL); B((0,.27,0),(.42,.075,.055),BLUE)
    for x in (-.36,.36): B((x,.40,0),(.075,.055,.075),TEAL)
    for z in (.44,): B((0,.40,z),(.075,.055,.075),TEAL)
    B((0,.53,.24),(.055,.075,.62),TEAL); B((0,.53,.44),(.50,.07,.05),BLUE); B((0,.53,0),(.62,.07,.05),TEAL)
    for x in (-.44,0,.44): B((x,.65,.44),(.075,.05,.075),BLUE)
    B((0,.65,.80),(.075,.05,.075),TEAL); B((0,.78,.50),(.05,.07,.86),BLUE); B((0,.78,.80),(.58,.065,.05),TEAL)
    K.box('gold',p+R@(V(0,.53,.865)*sc),V(.05,.05,.004)*sc,R,GOLDC); K.box('gold',p+R@(V(0,.27,.525)*sc),V(.045,.05,.004)*sc,R,GOLDC)
def column(K,x,y0,z,h,r=.34,mat='lacq',col=RED):
    K.lathe('block',(x,y0,z),[(r*1.75,0),(r*1.75,.12),(r*1.62,.16),(r*1.5,.30),(r*1.12,.36)],18,uvs=3.); K.box('block',(x,y0+.02,z),(r*1.9,.06,r*1.9),uvs=3.,bev=.02); K.lathe(mat,(x,y0+.34,z),[(r*1.0,0),(r*1.02,h*.4),(r*.93,h-.34)],20,col,uvs=2.,sub=.6)
