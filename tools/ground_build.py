"""院内地面（带墙根积雪）、山坡地形、松树；写 build/ground.pkl"""
import sys,time,pickle; sys.path.insert(0,'tools')
from kit import *; from sdf import fbm,ss,savewebp,srgb,hexc; from PIL import Image,ImageDraw,ImageFilter
t0=time.time(); G={}
def gridmesh(xs,zs,h):
    X,Z=np.meshgrid(xs,zs,indexing='ij'); Y=h(X,Z); v=np.stack([X,Y,Z],-1); e=.05; n=np.stack([-(h(X+e,Z)-h(X-e,Z))/(2*e),np.ones_like(X),-(h(X,Z+e)-h(X,Z-e))/(2*e)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); a,b=len(xs),len(zs); i=(np.arange(a-1)[:,None]*b+np.arange(b-1)).ravel(); f=np.vstack([np.stack([i,i+1,i+b+1],1),np.stack([i,i+b+1,i+b],1)]); return v.reshape(-1,3),n.reshape(-1,3),f
def F(X,Z,f,o=4,s=0): return fbm(np.stack([X.ravel(),np.full(X.size,s*1.),Z.ravel()],1),f,o).reshape(X.shape)
def yard(X,Z):
    dx=23.65-np.abs(X); dn=np.where(np.abs(X)>14.2,Z+18.6,Z+14.0+np.where(np.abs(X)<4.3,-2.2,0)); ds=np.where(np.abs(X)>4.7,22.9-Z,9); d=np.minimum(np.minimum(dx,dn),ds); d=np.clip(d,0,9); px=np.abs(np.abs(X)-9.5)-2.5; pz=np.abs(Z+11.2)-2.1; dp=np.clip(np.hypot(np.maximum(px,0),np.maximum(pz,0)),0,9); w=.75+.5*F(X,Z,.35,3,2); return .62*np.exp(-d*1.15)*w+.30*np.exp(-dp*2.2)*w*(np.maximum(px,pz)>-.4)+.012*F(X,Z,.5,3)
xs=np.linspace(-23.7,23.7,112); zs=np.linspace(-18.8,23.0,99); v,n,f=gridmesh(xs,zs,yard); G['yard']=(v,n,v[:,[0,2]]/6.,f,None)
HALLS=[(34,24,-66,.95,-.55),(84,55,-106,.95,-.62),(118,84,-150,1.0,-.70),(150,122,-196,1.7,-.65)]
PTS=np.array([(0,1.,-28)]+[(h[0]-9*np.sin(h[4])*0,h[1],h[2]) for h in HALLS],float)
D0=np.array([PTS[-1,0]-PTS[0,0],PTS[-1,2]-PTS[0,2]]); D0/=np.linalg.norm(D0)
def uw(X,Z): x,z=X-PTS[0,0],Z-PTS[0,2]; return x*D0[0]+z*D0[1], x*-D0[1]+z*D0[0]
PU,PW=uw(PTS[:,0],PTS[:,2])
def path(u): return np.interp(u,PU,PW)
def terr(X,Z):
    n=F(X,Z,.012,6,5); n2=F(X,Z,.05,5,6); u,w=uw(X,Z); h=np.interp(u,np.concatenate([[-300,-40],PU,[PU[-1]+60,PU[-1]+300]]),np.concatenate([[-190,-26],PTS[:,1],[PTS[-1,1]+38,PTS[-1,1]+60]])); dw=w-path(u); px=np.abs(dw); side=np.clip(px-11,0,400); h=h+np.where(dw>0,-.30,.50)*side*ss(0,26,u)-np.where(dw<0,np.clip(side-70,0,400)*.7,0)*ss(0,26,u)
    out=np.maximum(np.maximum(np.abs(X)-25,-28-Z),Z-24); lim=np.clip(out,0,400); h=np.where(X>0,np.minimum(h,1.0+lim*1.15),np.minimum(h,.5-lim*.15)) if False else np.minimum(h,.8+lim*1.05); h=np.where(lim<40,h*ss(0,40,lim)+(.2-lim*np.where(X<0,.35,.0)-np.clip(Z-24,0,60)*.7)*(1-ss(0,40,lim)),h)
    rough=ss(0,16,lim); keep=ss(4,24,px+np.where(u<0,99,0)); h=h+(n*24+n2*7)*rough*(.2+.8*keep); rid=1-np.abs(F(X,Z,.022,5,9))*2.2; h=h+rid*12*rough*ss(16,50,px+np.where(u<0,40,0))
    for hx,hy,hz,s,r in HALLS: d=np.hypot(X-hx,Z-hz)-17*s; k=ss(16*s,0,d); h=h*(1-k)+(hy-.3)*k
    ins=(np.abs(X)<24.6)&(Z>-29)&(Z<24.2); return np.where(ins,-3.0,h-.5)
g=lambda a,b,n,p: a+(b-a)*np.linspace(0,1,n)**p; xs=np.concatenate([-g(24.7,230,34,2.0)[::-1],np.linspace(-23.5,23.5,24),g(24.7,300,76,1.45)]); zs=np.concatenate([-g(29.1,330,84,1.35)[::-1],np.linspace(-28,23.5,26),g(24.3,120,26,1.8)]); v,n,f=gridmesh(xs,zs,terr)
c=v[f].mean(1); keep=~((np.abs(c[:,0])<24.4)&(c[:,2]>-28.9)&(c[:,2]<24.0)); f=f[keep]; u,i=np.unique(f,return_inverse=True); v,n,f=v[u],n[u],i.reshape(-1,3); G['terrain']=(v,n,v[:,[0,2]]/5.,f,None)
# 上山的石阶和路灯
K=Kit(); P=[]; z=-28.
pts=[]
for i in range(len(PTS)-1):
    L=np.hypot(*(PTS[i+1]-PTS[i])[[0,2]]); m=int(L/4)
    for j in range(m): q=PTS[i]+(PTS[i+1]-PTS[i])*j/m; pts.append((q[0],float(terr(np.array([[q[0]]]),np.array([[q[2]]]))[0,0])+.3 if i+j else 1.,q[2]))
for a,b in zip(pts[:-1],pts[1:]):
    a=V(*a);b=V(*b); k=max(1,int(np.linalg.norm(b-a)/.8)); d=b-a; d[1]=0; d=nz(d); R=np.stack([np.cross([0,1,0],d),[0,1,0],d],1)
    for j in range(k): p=a+(b-a)*(j+.5)/k; K.box('block',p-V(0,.35,0),(2.4,.40,.46),R,uvs=3.)
LAMPS=[]
for i in range(1,len(pts)-1,2):
    d=V(*pts[i+1])-V(*pts[i]); d[1]=0; sd=np.cross([0,1,0],nz(d))
    for s in (-1,1): p=V(*pts[i])+sd*s*2.9; K.box('block',p+V(0,.55,0),(.16,.75,.16),uvs=3.); K.box('glow',p+V(0,1.45,0),(.17,.20,.17)); K.box('block',p+V(0,1.75,0),(.34,.09,.34),uvs=3.); LAMPS.append([round(float(x),2) for x in p+V(0,1.45,0)])
G['stairs']=K.get(); G['halls']=HALLS; G['lamps']=LAMPS
# 松树：贴图画松枝，几何是层层枝片
W=2048; im=Image.new('RGBA',(W,W),(0,0,0,0)); D=ImageDraw.Draw(im); r=np.random.default_rng(4)
def spray(x0,y0,L,a,depth):
    """一枝：主梗、两边分叉，叉上一簇簇针叶往前斜"""
    x1,y1=x0+np.cos(a)*L,y0+np.sin(a)*L; D.line([x0,y0,x1,y1],fill=(66,48,34,255),width=max(4,int(15-5*depth))); m=int(L/4.6)
    for i in range(m):
        t=i/m; px,py=x0+(x1-x0)*t,y0+(y1-y0)*t
        if depth==0 and t<.05: continue
        for s in (-1,1): b=a+s*r.uniform(.30,.95); l=r.uniform(58,104)*(1-.38*t); g=r.uniform(.55,1.25); tip=r.uniform(0,1); cl=(int((30+26*tip)*g),int((58+30*tip)*g),int((40+10*tip)*g),255); D.line([px,py,px+np.cos(b)*l,py+np.sin(b)*l],fill=cl,width=int(r.integers(4,7)))
    if depth<2:
        n=7 if depth==0 else 4
        for i in range(n):
            t=.10+.80*i/n; s=-1 if i%2 else 1; spray(x0+(x1-x0)*t,y0+(y1-y0)*t,L*(.56-.30*t),a+s*r.uniform(.50,.78),depth+1)
spray(W*.02,W*.52,W*.93,0,0); a=np.array(im).astype(float); al=a[...,3]/255; snow=np.array(Image.fromarray((al*255).astype('u1')).filter(ImageFilter.GaussianBlur(20))).astype(float)/255; rr=fbm(np.stack([*np.meshgrid(np.arange(W)/W,np.arange(W)/W,indexing='ij'),np.zeros((W,W))],-1).reshape(-1,3),9,5).reshape(W,W); k=np.clip((snow-.60+rr*.62)*3.6,0,1)*.92; from sdf import dilate
rgb=dilate(a[...,:3]/255,al>.5); fine=fbm(np.stack([*np.meshgrid(np.arange(W)/W,np.arange(W)/W,indexing='ij'),np.ones((W,W))],-1).reshape(-1,3),60,3).reshape(W,W); col=rgb*(1-k[...,None])+(np.array([.80,.87,.95])*(1+.12*fine)[...,None])*k[...,None]; al2=np.maximum(al,np.clip((snow-.72+rr*.42)*6,0,1)); im2=Image.fromarray((np.dstack([np.clip(col,0,1),al2])*255).astype('u1')); im2=im2.resize((1024,1024),Image.LANCZOS); im2.save('build/pine.webp',quality=70,alpha_quality=80,method=6)
def pine(seed,H):
    r=np.random.default_rng(seed); K=Kit(); bend=lambda y: V(.35*np.sin(y*.35+seed),y,.3*np.cos(y*.3+seed*2)) - V(.35*np.sin(seed),0,.3*np.cos(seed*2)); ys=np.linspace(-.6,H,10)
    for a,b in zip(ys[:-1],ys[1:]): ra,rb=[.24*(1-max(0,q)/H*.88)*H/9 for q in (a,b)]; A,B=bend(a),bend(b); t=np.linspace(0,2*np.pi,8); v=np.vstack([np.stack([A[0]+ra*np.cos(t),t*0+A[1],A[2]+ra*np.sin(t)],1),np.stack([B[0]+rb*np.cos(t),t*0+B[1],B[2]+rb*np.sin(t)],1)]); n=np.vstack([np.stack([np.cos(t),t*0,np.sin(t)],1)]*2); i=np.arange(7); K.raw('bark',v,n,np.stack([np.tile(t/6.28,2),np.repeat([a/2,b/2],8)],1),np.vstack([np.stack([i,i+8,i+9],1),np.stack([i,i+9,i+1],1)]))
    y=H*.22; lay=0
    while y<H*.97:
        q=y/H; R=(H*.36)*(1-q)**.75+.35; m=int(5+3*(1-q)); a0=r.uniform(0,6.28)
        for j in range(m):
            a=a0+j*6.283/m+r.uniform(-.25,.25); L=R*r.uniform(.8,1.15); dr=-.10-.25*(1-q)+r.uniform(-.08,.08); d=nz(V(np.cos(a),dr,np.sin(a))); s=nz(np.cross([0,1,0],d)); u=np.cross(d,s); O=bend(y); w=L*.48
            for tw in (-.35,.35):
                e=s*np.cos(tw)+u*np.sin(tw); 
                if e@s<0: e=-e
                p=[O-e*w,O+d*L-e*w,O+d*L+e*w,O+e*w] ; nn=nz(np.cross(d,e)); nn=nn if nn[1]>0 else -nn; K.raw('needle',[p[0],p[1],p[2],p[3]],np.tile(nz(nn+d*.5+V(0,.4,0)),(4,1)),[(0,0),(1,0),(1,1),(0,1)],[[0,1,2],[0,2,3]],np.array([[.45]*3,[1.]*3,[1.]*3,[.45]*3]))
        y+=H*(.052+.02*(1-q)); lay+=1
    return K.get()
G['pines']=[pine(1,9.5),pine(5,12.5),pine(9,7.)]
r=np.random.default_rng(12); T=[]
def put(x,z,k=None): T.append([round(float(x),2),round(float(terr(np.array([[x]]),np.array([[z]]))[0,0]),2),round(float(z),2),int(r.integers(0,3)) if k is None else k,round(float(r.uniform(0,6.28)),2),round(float(r.uniform(.85,1.35)),2)])
for z in np.arange(-24,24,4.6):
    for s in (-1,1): put(s*r.uniform(26.2,29.),z+r.uniform(-1.6,1.6)); put(s*r.uniform(32,40.),z+r.uniform(-2,2))
for i in range(120):
    u=r.uniform(4,PU[-1]+20); w=path(u)+r.choice([-1,1])*r.uniform(8,60); x=PTS[0,0]+u*D0[0]-w*D0[1]; z=PTS[0,2]+u*D0[1]+w*D0[0]
    if z>-32 and abs(x)<29: continue
    if all(np.hypot(x-h[0],z-h[2])>21*h[3] for h in HALLS): put(x,z)
for s in (-1,1):
    for i in range(5): put(s*r.uniform(8,30),r.uniform(27,40))
G['trees']=T; pickle.dump(G,open('build/ground.pkl','wb')); print('地形',len(G['terrain'][0]),'树',len(T),'枝片',[len(p['needle'][3]) for p in G['pines']],round(time.time()-t0,1),'s')
