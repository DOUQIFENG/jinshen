# 城和镇：外头来的路一律从城门、街口进，里头是横平竖直的街（线的种类 4 = 铺砖的街）
# 渔村挪到水边上；路进了平过的地方，跟着地面走
# 读 build/world/{sites.npy,roads.npz} → build/world/{sites2.npy,roads2.npz}，world_netpack.py 优先用它们
import sys,numpy as np
sys.path.insert(0,'tools')
from scipy.ndimage import gaussian_filter1d
from landpy import Land
HC,HT=181.,104.                                                   # 城墙离中心多远；镇上的街有多长
O=np.load('build/world/sites.npy'); q=np.load('build/world/roads.npz'); P=q['P'].astype('f8'); T=q['T']; r=np.load('build/world/rivers.npz')
RT=np.zeros(len(r['P']),'u1'); RT[r['off'][1:]-1]=128; L=Land(); n=np.load('build/world/net.npz'); L.net(r['P'],RT,O,n['K'])
at=lambda x,z:(L.tiles(x-20,z-20,x+20,z+20),L.at(x,z,24.))[1]
# 拆成一条条
C=[]; a=0
for i in np.nonzero(T&128)[0]: C.append((P[a:i+1].copy(),(T[a:i+1]&127).copy())); a=i+1
# 渔村：顺着朝水的方向找到岸，村子中心放在离岸三十八米的地方
mv=0
for s in (O[i] for i in np.nonzero(O[:,6]==8)[0]):              # O[i] 是视图，改得到原表
    x,z,a=s[0],s[1],s[4]; best=None
    for da in np.arange(-.9,.91,.15):
        for d in range(0,420,4):
            q=at(x+np.sin(a+da)*d,z+np.cos(a+da)*d)
            if q[1]>q[0]+.1: 
                if best is None or d<best[0]: best=(d,a+da,q[1])
                break
    if best is None: continue
    d,b,w=best; dd=d-38; nx,nz=x+np.sin(b)*dd,z+np.cos(b)*dd; q=at(nx,nz)
    if q[1]>q[0]: continue
    NEW_=(np.array([[x,z,max(s[2],q[0])*0+at(x,z)[0],3.],[nx,nz,q[0],3.]]),); s[0],s[1],s[2],s[4]=nx,nz,min(max(q[0],w+1.7),w+4.5),b; mv+=1
    if abs(dd)>12: C.append((np.stack([np.linspace(x,nx,8),np.linspace(z,nz,8),np.linspace(NEW_[0][0,2],s[2],8),np.full(8,3.)],1),np.ones(8,'u1')))
L.net(r['P'],RT,O,n['K']); print('渔村挪到水边',mv)
def chaikin(p,k=3):
    for _ in range(k): p=np.concatenate([p[:1],np.stack([.75*p[:-1]+.25*p[1:],.25*p[:-1]+.75*p[1:]],1).reshape(-1,2)[1:-1],p[-1:]])
    return p
def lay(p,w,y0=None,y1=None,ty=1,st=24.):                       # 一条平面折线 → 量高、弯顺
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; m=max(2,int(d[-1]/st)+1); u=np.linspace(0,d[-1],m); x,z=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); v=[at(a,b) for a,b in zip(x,z)]; y=np.array([max(a[0],a[1]+1.) if a[1]>-900 else a[0] for a in v]); wet=max(a[1]-a[0] for a in v)
    y=gaussian_filter1d(y,2.2,mode='nearest') if m>6 else y
    if y0 is not None: k=np.clip(1-u/90,0,1); y+=(y0-y[0])*k*k*(3-2*k)
    if y1 is not None: k=np.clip(1-(d[-1]-u)/60,0,1); y+=(y1-y[-1])*k*k*(3-2*k)
    return np.stack([x,z,y,np.full(m,w)],1),np.full(m,ty,'u1'),wet
new=[]; bad=0; st_=[0,0]
for s in O[np.isin(O[:,6],(1,2))]:
    x,z,y,R,a,_,t=s[:7]; city=t==1; H=HC if city else HT; RC=330. if city else 172.; ax=np.array([np.sin(a),np.cos(a)]); rt=np.array([np.cos(a),-np.sin(a)]); c=np.array([x,z]); D=[ax,-ax,rt,-rt]; used=set(); out=[]; keep=[]
    for p,ty in C:
        d=np.hypot(p[:,0]-x,p[:,1]-z)
        if d.min()>RC or (len(p)>1 and p.shape[0]<2): keep.append((p,ty)); continue
        # 圈里头的全扔掉，圈口上补一段接到门口
        inn=d<RC; i=0; m=len(p)
        while i<m:
            if inn[i]: i+=1; continue
            j=i
            while j+1<m and not inn[j+1]: j+=1
            seg=p[i:j+1]; sy=ty[i:j+1]
            for e,o in ((i-1,0),(j+1,1)):
                if 0<=e<m and inn[e]:
                    A=p[i] if o==0 else p[j]; B=p[e]; k0=np.hypot(*(A[:2]-c)); k1=d[e]; f=np.clip((k0-RC)/max(k0-k1,1e-6),0,1); X=A+(B-A)*f; v=(X[:2]-c)/np.hypot(*(X[:2]-c)); 
                    g=[float(v@q_) for q_ in D]
                    if not city: g[2]-=.18; g[3]-=.18
                    g=int(np.argmax(g)); used.add(g); w=X[3]; G=c+D[g]*(H+(38 if city else 30)); E=c+D[g]*(H+(6 if city else 0)); mid=c+D[g]*(H+(96 if city else 52)); pl_=np.array([X[:2],mid*.55+X[:2]*.45,G,E]) if abs(float(v@D[g]))<.985 else np.array([X[:2],G,E]); 
                    out.append((chaikin(pl_),w,X[2],y))
                    if o==0: seg=np.concatenate([[X],seg]); sy=np.r_[ty[e] if ty[e]==1 else 1,sy].astype('u1')
                    else: seg=np.concatenate([seg,[X]]); sy=np.r_[sy,1].astype('u1')
            if len(seg)>1: keep.append((seg,sy))
            i=j+1
    C=keep
    for pl_,w,y0,y1 in out:
        b=lay(pl_,w,y0,None); 
        if b[2]>.3: bad+=1
        new.append(b[:2])
    # 街
    w=8. if city else 6.; N=[(-H-6,H+6,0)]+[(-H-6,H+6,1)] if city else [(-H,H,0),((-62. if 3 not in used else -H),(62. if 2 not in used else H),1)]
    for u0,u1,k in N:
        dr=ax if k==0 else rt; b=lay(np.array([c+dr*u0,c+dr*u1]),w if k==0 or city else 4.6,None,None,4,30.); new.append(b[:2])
    if city:                                                             # 坊间的巷子：离大街九十米一条
        for k in (0,1):
            for o in (-92.,92.):
                dr,sd=(ax,rt) if k==0 else (rt,ax); b=lay(np.array([c+dr*-160.+sd*o,c+dr*160.+sd*o]),4.2,None,None,4,30.); new.append(b[:2])
    st_[0 if city else 1]+=1
# 平过的地方，路跟着地面走
from scipy.spatial import cKDTree
fs=O[~np.isin(O[:,6],(0,20))]; KD=cKDTree(fs[:,:2]); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); done=0
def follow(p,ty):
    global done
    out=[p[0]]; tt=[]
    for i in range(len(p)-1):
        a,b=p[i],p[i+1]; l=np.hypot(*(b[:2]-a[:2])); m=(a[:2]+b[:2])/2; c=1
        if ty[i]!=3:
            for j in KD.query_ball_point(m,l/2+560):
                R=fs[j,3]; t=np.clip(np.dot(fs[j,:2]-a[:2],b[:2]-a[:2])/(l*l+1e-9),0,1); D=np.hypot(*(a[:2]+(b[:2]-a[:2])*t-fs[j,:2]))
                if D<R*1.9: c=max(c,int(l/max(7.,min(20.,R*.22)))+1)
        for q in range(1,c+1): out.append(a+(b-a)*q/c); tt.append(ty[i])
    tt.append(ty[-1]); out=np.array(out)
    for i,o in enumerate(out):
        if tt[i]==3 or i and tt[i-1]==3: continue
        w=0
        for j in KD.query_ball_point(o[:2],520):
            R=fs[j,3]; w=max(w,float(ss(R*1.75,R*1.2,np.hypot(*(o[:2]-fs[j,:2])))))
        if w>0: v=at(o[0],o[1]); g=v[0]+.05; g=max(g,v[1]+.9) if v[1]>-900 and v[1]>v[0]-6 else g; out[i,2]=o[2]+(g-o[2])*w; done+=1
    return out,np.array(tt,'u1')
C=[follow(p,ty) for p,ty in C]; print('跟着地面走的路点',done)
def thin(p,ty):                                                    # 直的地方少留几个点
    m=len(p); kp=[0]; u=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]
    for i in range(1,m-1):
        a=kp[-1]; d=p[i+1,:2]-p[a,:2]; l=np.hypot(*d)+1e-6; t=np.arange(a+1,i+1); q=p[t,:2]-p[a,:2]; off=np.abs(q[:,0]*d[1]-q[:,1]*d[0])/l; s=(q@d)/(l*l); hy=p[a,2]+(p[i+1,2]-p[a,2])*s
        if off.max()>.8 or np.abs(hy-p[t,2]).max()>.22 or ty[i]!=ty[a] or ty[i-1]!=ty[i] or u[i+1]-u[a]>130: kp.append(i)
    kp.append(m-1); return p[kp],ty[kp]
C=[thin(p,ty) for p,ty in C]
A=[];B=[]
for p,ty in C+new:
    ty=ty.copy(); ty[-1]|=128; A.append(p); B.append(ty)
A=np.concatenate(A); B=np.concatenate(B).astype('u1'); np.savez('build/world/roads2.npz',P=A.astype('f4'),T=B); np.save('build/world/sites2.npy',O); print('城',st_[0],'镇',st_[1],'路点',len(P),'→',len(A),'过水的接头',bad)
