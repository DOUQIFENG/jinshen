# 整棵的树、灌木、石头 → web/assets/w/flora.bin（压过的）：每种两级精细度，远处的单张画片另外用浏览器拍
# 编号和 land.c 里撒东西的一致：0 云杉 1 冷杉 2 白桦 3 枯树 4 雪灌木 5 大树 6 松 7 竹 8 柳 9 桃 10 银杏 11 灌木 12 蕨 13 枫 14 棕榈 15 胡杨 16 红柳 17 枯胡杨 18 金树 19 芦苇 20 大石 21 碎石 22 立石 23 砂岩 24 小叶树 25 云杉乙 26 大树乙 27 松乙 28 桃乙
# 贴图层号：0 云杉枝 1 松针团 2 大叶 3 小叶 4 竹叶 5 柳条 6 桃花 7 枫叶 8 棕榈叶 9 胡杨叶 10 枯枝 11 蕨 12 芦苇 13 粗皮 14 白皮 15 石头
import numpy as np, sys, json, zlib, struct
TAU=2*np.pi
nz=lambda v: np.asarray(v,float)/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
V=lambda *a: np.array(a,float)
UP=V(0,1,0)
def frame(d,ref=UP): d=nz(d); r=np.cross(ref,d); r=nz(r) if np.linalg.norm(r)>1e-3 else V(1,0,0); return r,np.cross(d,r)      # 右、背
class G:
    def __init__(s): s.P=[]; s.N=[]; s.UV=[]; s.L=[]; s.C=[]; s.A=[]; s.W=[]; s.I=[]; s.n=0; s.K=[]     # K：每片叶子 (中心,半径)，算遮挡用
    def add(s,P,N,UV,layer,col,ao,w,I):
        m=len(P); s.P.append(np.asarray(P,float)); s.N.append(np.asarray(N,float)); s.UV.append(np.asarray(UV,float)); s.L.append(np.full(m,layer,float)); s.C.append(np.broadcast_to(np.asarray(col,float),(m,3)).copy()); s.A.append(np.broadcast_to(np.asarray(ao,float),(m,)).copy()); s.W.append(np.broadcast_to(np.asarray(w,float),(m,)).copy()); s.I.append(np.asarray(I)+s.n); s.n+=m
    # 一截圆管：树干、树枝
    def tube(s,C,R,k,layer=13,col=(1,1,1),ao=1.,w=(0,0),size=1.1,flare=0.,ph=0.,ridge=0.):
        C=np.asarray(C,float); R=np.asarray(R,float); m=len(C); D=nz(np.gradient(C,axis=0)); r,b=frame(D[0],V(0.13,0,1) if abs(D[0][1])>.9 else UP); th=np.linspace(0,TAU,k+1); P=[]; N=[]; UV=[]; l=0; reps=max(1,round(TAU*R[0]/size))
        for i in range(m):
            if i: l+=np.linalg.norm(C[i]-C[i-1]); r=nz(r-D[i]*np.dot(r,D[i])); b=np.cross(D[i],r)
            fy=flare*np.exp(-max(C[i][1],0)/(R[0]*1.25)); f=1+fy*1.05+(fy*.75+ridge)*np.cos(5*th+ph) if flare or ridge else np.ones(k+1); q=np.outer(np.cos(th),r)+np.outer(np.sin(th),b); P.append(C[i]+q*(R[i]*f)[:,None]); N.append(q); UV.append(np.stack([th/TAU*reps,np.full(k+1,l/size)],1))
        i=(np.arange(m-1)[:,None]*(k+1)+np.arange(k)).ravel(); I=np.concatenate([np.stack([i,i+k+1,i+1],1),np.stack([i+1,i+k+1,i+k+2],1)]); s.add(np.vstack(P),np.vstack(N),np.vstack(UV),layer,col,ao,np.repeat(np.linspace(w[0],w[1],m),k+1),I)
    # 一片枝叶：从 p 往 d 长，中间折一道，末梢往下坠。top=1 的画在图上是从上往下挂的
    def card(s,p,d,side,W,H,layer,col=(1,1,1),fold=.35,droop=0.,rows=1,top=False,cn=None,w=(.25,1.),flat=False,puff=.75,base=.06,mir=False):
        p=np.asarray(p,float); d=nz(d); side=nz(side-d*np.dot(side,d)); n=np.cross(side,d); fs=1. if np.dot(n,(p+d*H*.5-cn[0]) if cn is not None else UP)>=0 else -1.; us=[0,1] if flat else [0,.5,1]; P=[]; UV=[]; WW=[]; q=p-d*base*H; dd=d.copy()
        for j in range(rows+1):
            t=j/rows
            if j: dd=nz(dd+V(0,-droop/rows,0)); nn=np.cross(side,dd); q=q+dd*H/rows
            else: nn=n
            for u in us: x=(u-.5)*W; P.append(q+side*x*np.cos(fold)+nn*(-abs(x)*np.sin(fold)*fs if not flat else 0)); UV.append([1-u if mir else u,1-t if top else t]); WW.append(w[0]+(w[1]-w[0])*t)
        P=np.array(P); k=len(us); I=[]
        for j in range(rows):
            for i in range(k-1): a=j*k+i; I+=[[a,a+1,a+k],[a+1,a+k+1,a+k]]
        N=np.broadcast_to(n,(len(P),3));
        if cn is not None: c,pr=cn; o=nz((P-c)*pr); N=nz(o*puff+N*np.sign(np.dot(n,o.mean(0))+1e-6)*(1-puff))
        s.add(P,N,UV,layer,col,1.,WW,I); s.K.append((P.mean(0),.30*np.sqrt(W*H)))
    def done(s,ao=True,floor=.22,k=1.15,dirs=22):
        P=np.vstack(s.P); N=nz(np.vstack(s.N)); A=np.concatenate(s.A)
        if ao and s.K:
            C=np.array([c for c,r in s.K]); R=np.array([r for c,r in s.K]); g=np.random.default_rng(3); D=nz(g.normal(size=(dirs*3,3))+V(0,.75,0)); D=D[D[:,1]>-.15][:dirs]; o=np.zeros(len(P))
            for d in D: e=C[None]-P[:,None]; t=e@d; pr=np.linalg.norm(e-t[...,None]*d,axis=-1); o+=np.exp(-k*.55*(np.clip(1.25-pr/R,0,1)*np.clip(t/R,0,1)).sum(1))
            A=A*np.maximum(floor,o/len(D))
        P[:,1]=P[:,1]; return dict(P=P,N=N,UV=np.vstack(s.UV),L=np.concatenate(s.L),C=np.vstack(s.C),A=A,W=np.concatenate(s.W),I=np.vstack(s.I))
# ---------- 长树：树枝去够散在树冠里的点，够到了就停 ----------
def grow(rg,env,n,base,step=.4,kill=.95,infl=5.,trunk=None,up=.12,it=90):
    A=env(n); X=[V(0,0,0)] if trunk is None else [np.array(c,float) for c in trunk]; par=[-1]+list(range(len(X)-1));
    for _ in range(it):
        if not len(A): break
        Q=np.array(X); d=np.linalg.norm(A[:,None]-Q[None],axis=-1); j=d.argmin(1); m=d[np.arange(len(A)),j]; act=m<infl;
        if not act.any(): infl*=1.4; continue
        new=0
        for k in np.unique(j[act]):
            if trunk is not None and k<base: continue
            v=nz(nz(A[act&(j==k)]-Q[k]).mean(0)+V(0,up,0)+rg.normal(0,.16,3)); q=Q[k]+v*step
            if np.linalg.norm(Q-q,axis=1).min()<step*.45: continue
            X.append(q); par.append(int(k)); new+=1
        Q=np.array(X); A=A[np.linalg.norm(A[:,None]-Q[None],axis=-1).min(1)>kill]
        if not new: infl*=1.3;
        if infl>30: break
    return np.array(X),np.array(par)
def pipes(X,par,r0,tip=.012,e=2.35):
    n=len(X); ch=[[] for _ in range(n)];
    for i,p in enumerate(par):
        if p>=0: ch[p].append(i)
    R=np.zeros(n)
    for i in range(n-1,-1,-1): R[i]=tip if not ch[i] else (sum(R[c]**e for c in ch[i])+(tip*.25)**e)**(1/e)
    k=(r0-tip)/(R[0]-tip+1e-9); R=tip+(R-tip)*k; return R,ch
def chains(ch,R):
    out=[]; st=[(0,-1)]
    while st:
        i,p=st.pop(); c=[i] if p<0 else [p,i]
        while ch[c[-1]]: k=sorted(ch[c[-1]],key=lambda q:-R[q]); st+=[(q,c[-1]) for q in k[1:]]; c.append(k[0])
        out.append(c)
    return out
def limbs(g,X,R,ch,layer,col,rmin=.018,sides=lambda r:8 if r>.16 else 6 if r>.08 else 4 if r>.035 else 3,thin=1,flare=.35,size=1.1,crown=None,ridge=0.):
    for c in chains(ch,R):
        rr=R[c].copy();
        if len(c)>1 and c[0]!=0: rr[0]=min(rr[0],rr[1]*1.15)
        k=int((rr>=rmin).sum());
        if k<2: continue
        k=min(len(c),k+1); P=X[c[:k]].copy(); r=rr[:k].copy();
        if k>3: P[1:-1]=.25*P[:-2]+.5*P[1:-1]+.25*P[2:]
        if thin>1 and k>3: ix=sorted(set(list(range(0,k,thin))+[k-1])); P=P[ix]; r=r[ix]
        if c[0]==0: P[0]=P[0]-V(0,1.1,0); P=np.insert(P,1,V(P[0][0],.02,P[0][2]),0); r=np.insert(r,0,r[0]*1.22); r[1]*=1.12
        h0=np.linalg.norm(P[0]-X[0]); g.tube(P,r,sides(r[0]),layer,col,ao=1. if crown is None else crown(P),w=(min(.0+.02*h0,.2),min(.05+.05*h0,.55)) if c[0]!=0 else (0,.12),flare=flare if c[0]==0 else 0,ph=1.3,size=size,ridge=ridge if c[0]==0 else 0)
def fps(P,n,rg):       # 挑得均匀些
    n=min(n,len(P)); i=[int(rg.integers(len(P)))]; d=np.linalg.norm(P-P[i[0]],axis=1)
    for _ in range(n-1): k=int(d.argmax()); i.append(k); d=np.minimum(d,np.linalg.norm(P-P[k],axis=1))
    return i
# 阔叶树
def broad(seed,H,cy,rx,ry,r0,layer,W,n,bark=13,bcol=(1,1,1),lcol=(1,1,1),lean=.05,first=.30,lump=.28,natt=230,droop=.35,flat=1.,twist=.10,vary=.10,fold=.35,n1=34,rmin=.022,kill=.95,up=.10,ridge=0.,e=2.35,top=False,Hc=None,open_=0.,hollow=.28):
    rg=np.random.default_rng(seed); a=rg.uniform(0,TAU); m=max(4,int(H*first/.45)); T=[]; p=V(0,0,0); d=nz(V(np.cos(a)*lean,1,np.sin(a)*lean))
    for i in range(m): T.append(p.copy()); d=nz(d+V(rg.normal(0,twist),0.12,rg.normal(0,twist))); p=p+d*H*first/m
    c0=V(T[-1][0]*1.25,cy,T[-1][2]*1.25); lob=nz(rg.normal(size=(7,3))); lr=rg.uniform(-lump,lump,7)
    def rad(q): u=nz(q); return 1+sum(np.exp(-6*(1-u@l))*r for l,r in zip(lob,lr))
    def env(k):
        q=nz(rg.normal(size=(k*2,3))); q=q*(rg.uniform(hollow**3,1,len(q))**(1/3))[:,None]; q=q[q[:,1]>-.72*flat][:k]; return c0+q*rad(q)[:,None]*V(rx,ry,rx)
    X,par=grow(rg,env,natt,len(T)-1-int(m*.35),trunk=T,kill=kill,up=up); R,ch=pipes(X,par,r0,e=e); cen=c0-V(0,ry*.35,0); pr=1/V(rx,ry,rx)
    leafy=np.array([i for i in range(len(X)) if (not ch[i] or R[i]<.030) and i>m]); D=np.zeros_like(X); D[1:]=nz(X[1:]-X[par[1:]]);
    def dress(g,ids,W,rows,sz=1.):
        for i in ids:
            o=nz((X[i]-cen)*pr); d=nz(D[i]*.6+o*.75+rg.normal(0,.28,3)+V(0,.10,0));
            if top: d=nz(V(o[0]*.25,-1,o[2]*.25))
            sd=np.cross(d,o+rg.normal(0,.45,3)); w=W*rg.uniform(.82,1.18)*sz; k=rg.uniform(1-vary,1+vary); h=(Hc or W)*rg.uniform(.85,1.15)*sz; g.card(X[i],d,sd,w,h,layer,np.array(lcol)*V(k*rg.uniform(.97,1.05),k,k*rg.uniform(.92,1.04)),fold,droop,rows,top,(cen,pr),mir=rg.random()<.5)
    g0=G(); limbs(g0,X,R,ch,bark,bcol,max(rmin,r0*.105),lambda r:8 if r>.22 else 6 if r>.10 else 4 if r>.05 else 3,2,ridge=ridge); dress(g0,leafy[fps(X[leafy],n,rg)],W,1)
    g1=G(); limbs(g1,X,R,ch,bark,bcol,max(.06,r0*.34),lambda r:5 if r>.14 else 3,4,ridge=0.); dress(g1,leafy[fps(X[leafy],n1,rg)],W,1,1.62 if not top else 1.35)
    return g0.done(),g1.done(k=.7)
# 针叶树：一轮一轮的枝子
def fir(seed,H,Rb,r0,y0,sp,nb,layer=0,tilt=(.50,-.50),pw=.80,wide=.62,col=(1,1,1),lods=((1.,1),(2.5,1)),rag=.14,bcol=(.92,.88,.86)):
    out=[]
    for li,(q,rows) in enumerate(lods):
        rg=np.random.default_rng(seed); g=G(); a,b,ph0=rg.uniform(0,TAU,3); cx=lambda y: V(.10*np.sin(y*.35+a),y,.10*np.sin(y*.31+b)); ys=np.linspace(-1.1,H*.985,9 if li==0 else 4); g.tube([cx(y) if y>0 else V(*(cx(0)+V(0,y,0))) for y in ys],r0*np.clip(1-ys/H,.03,1.25)**.85,7 if li==0 else 4,13,bcol,ao=.62,flare=.25 if li==0 else 0); y=y0; k=0
        if li:
            for sg in range(4):
                yy=H*(.03+.21*sg); hh=H*(.52-.055*sg); w=2.1*(Rb*(1-(yy-y0)/(H-y0))**pw+.2)
                for f in (0,1): fa=ph0+sg*1.1+f*np.pi/2; g.card(cx(yy),UP,V(np.cos(fa),0,np.sin(fa)),w,min(hh,H*1.0-yy),layer,np.array(col)*.74,0,0,1,False,(V(0,yy,0),V(1,.35,1)),w=(.02,.25),flat=True,puff=.95,base=0)
        while y<H*.965:
            t=(y-y0)/(H-y0); L=Rb*(1-t)**pw*(.86+.14*np.sin(k*2.1+a))+.16; n=max(3,int(round((nb if li==0 else nb-1)*(1-.42*t)))); ph=rg.uniform(0,TAU)
            for i in range(n):
                an=ph+TAU*i/n+rg.normal(0,.13); o=V(np.cos(an),0,np.sin(an)); el=tilt[1]+(tilt[0]-tilt[1])*t**1.25+rg.normal(0,.07); l=L*rg.uniform(1-rag,1+rag)*(1.06 if li else 1); d=nz(o*np.cos(el)+V(0,np.sin(el),0)); kk=rg.uniform(.86,1.12); g.card(cx(y)+V(0,rg.normal(0,.10),0),d,np.cross(UP,o),l*wide*(1.45 if li else 1.12)*(1+.35*t),l,layer,np.array(col)*kk,.74,-.20*(1-t),rows if t<.72 else 1,False,(V(0,y-L*.55,0),V(1,.8,1)),w=(.05,.9),puff=.72,base=.0,mir=rg.random()<.5); hl=l*.52*(1-.3*t)
                if li==0 and t<.90: g.card(cx(y)+d*l*.46-V(0,.02,0),V(0,-1,0)+o*.10,o,l*.92,hl,layer,np.array(col)*kk*.80,0,0,1,False,(V(0,y-L*.55,0),V(1,.8,1)),w=(.3,.9),flat=True,puff=.80,base=.0,mir=rg.random()<.5)
            y+=sp*(1-.42*t)*q; k+=1
        tp=cx(H*.93); [g.card(tp,UP,V(np.cos(f),0,np.sin(f)),.5,H*.085+.3,layer,col,0,0,1,False,(V(0,H*.8,0),V(1,1,1)),flat=True) for f in ((.3,1.9) if li==0 else (.3,))]; out.append(g.done(k=1.0 if li==0 else .6,floor=.26))
    return out
# 松：干是拐着长的，针叶一层一层托着
def pine(seed,H,sprd,r0,crook=.34,npad=13,lean=.0,col=(1.6,1.62,1.35),low=.42):
    rg=np.random.default_rng(seed); m=12; p=V(0,0,0); a=rg.uniform(0,TAU); T=[p.copy()]; d=nz(V(np.cos(a)*lean,1,np.sin(a)*lean)); w=V(0,0,0)
    for i in range(m): w=w*.45+rg.normal(0,crook,3)*V(1,0,1); d=nz(d*.75+V(0,.62,0)+w-V(p[0],0,p[2])*.05); p=p+d*H/m*(1.12 if i<m*.7 else .8); T.append(p.copy())
    T=np.array(T); H=T[-1][1]; pads=[]; L=[]; an=rg.uniform(0,TAU)
    for i in range(npad):
        t=low+(1-low)*(i/(npad-1))**.92; k=min(int(t*m),m-1); q=T[k]+(T[k+1]-T[k])*(t*m-k); an+=2.4+rg.normal(0,.35); l=sprd*(1.05-.78*((t-low)/(1-low))**1.3)*rg.uniform(.72,1.12); o=V(np.cos(an),0,np.sin(an));
        if i==npad-1: l=.05
        s=[q]; dd=nz(o+V(0,.42,0)); n=5
        for j in range(n): dd=nz(dd+V(0,-.16 if j<3 else .16,0)+rg.normal(0,.16,3)); s.append(s[-1]+dd*l/n)
        L.append((np.array(s),r0*(.52-.30*t))); pads.append((s[-1]+V(0,.12,0),l*.34+.62,o));
        if l>1.25: e=s[3]+nz(np.cross(o,UP)*rg.choice([1,-1])+o*.3)*l*.36+V(0,.18,0); L.append((np.array([s[2],(s[2]+e)/2+V(0,.10,0),e]),r0*(.30-.18*t))); pads.append((e,l*.24+.48,o))
    out=[]
    for li in (0,1):
        rg=np.random.default_rng(seed+9); g=G(); Q=T.copy(); Q=np.vstack([Q[0]-V(0,1.1,0),Q]); r=np.concatenate([[1.35],np.linspace(1.12,.22,m+1)**.9])*r0; ix=range(m+2) if li==0 else [0,1,4,7,10,m+1]; g.tube(Q[list(ix)],r[list(ix)],8 if li==0 else 5,13,(1.22,.92,.74),ao=.8,flare=.4 if li==0 else 0,ph=seed,ridge=.05)
        for s,rr in L:
            if li==0 or rr>r0*.33: g.tube(s if li==0 else s[[0,len(s)//2,-1]],np.linspace(rr,.02,len(s) if li==0 else 3),5 if li==0 else 3,13,(1.25,.94,.76),ao=.7,w=(.05,.35))
        for c,R,o in pads:
            k=rg.uniform(.86,1.14); n=(7 if R>.95 else 5) if li==0 else 2; a0=rg.uniform(0,TAU)
            for j in range(n): f=a0+TAU*j/n; e=V(np.cos(f),0,np.sin(f)); el=rg.uniform(.12,.42) if li==0 else .22; S=R*rg.uniform(.92,1.15)*(1 if li==0 else 1.35); g.card(c-V(0,.10*R,0),e*np.cos(el)+V(0,np.sin(el),0),np.cross(UP,e),S*(1.18 if li==0 else 1.75),S*1.12,1,np.array(col)*k,.22,.30,1,False,(c-V(0,R*.95,0),V(1,1.5,1)),w=(.25,.8),puff=.8,base=.10 if li==0 else .45)
            if li==0: f=rg.uniform(0,TAU); g.card(c+V(-np.cos(f),0,-np.sin(f))*R*.55+V(0,R*.22,0),V(np.cos(f),.10,np.sin(f)),V(-np.sin(f),0,np.cos(f)),R*1.25,R*1.25,1,np.array(col)*k*1.1,.18,.25,1,False,(c-V(0,R*.95,0),V(1,1.5,1)),w=(.4,.8),puff=.85,base=0)
        out.append(g.done(k=.95 if li==0 else .6,floor=.24))
    return out
def bamboo(seed,n=9,H=12.5,sp=1.05):
    out=[]
    for li in (0,1):
        rg=np.random.default_rng(seed); g=G(); nn=n if li==0 else n-3
        for i in range(n):
            a=TAU*i/n+rg.uniform(-.4,.4); b=V(np.cos(a),0,np.sin(a))*sp*rg.uniform(.25,1.); h=H*rg.uniform(.70,1.08); r=.052*rg.uniform(.8,1.15); m=11; le=rg.uniform(.05,.16); f=a+rg.normal(0,.6); o=V(np.cos(f),0,np.sin(f)); t=np.linspace(0,1,m); C=np.stack([b+o*(le*h*s**2.6*1.5)+V(0,h*(s-.10*s**5),0) for s in t]); C[0]-=V(0,.6,0); tint=np.array([.36,.47,.13])*rg.uniform(.8,1.12)*(V(1.35,1.1,.8) if rg.random()<.22 else 1); st=rg.uniform(0,TAU,40); u1=rg.uniform(.86,1.14,40)
            if i>=nn: continue
            ix=range(m) if li==0 else [0,4,8,m-1]; g.tube(C[list(ix)],(r*(1-.78*t**1.6))[list(ix)],5 if li==0 else 3,14,tint,ao=np.repeat(.45+.5*t[list(ix)],6 if li==0 else 4),w=(0,.25),size=.62)
            k=14 if li==0 else 6
            for j in range(k):
                s=.34+.65*((j+.5)/k)**.8; q=C[0]*0+np.array([np.interp(s,t,C[:,c]) for c in range(3)]); f2=st[j]; e=V(np.cos(f2),0,np.sin(f2)); W=(1.62 if li==0 else 2.6)*(1.12-.50*s)*u1[j]; g.card(q+V(0,W*.10,0),nz(e*1.05+V(0,-.42,0)),np.cross(UP,e),W,W,4,np.array([1.02,1.,1.])*u1[j],.25,.45,1,True,(V(b[0]*.4,h*.55,b[2]*.4),V(1,.35,1)),w=(.4,1.),puff=.70,base=.05,mir=rg.random()<.5)
        out.append(g.done(k=.85 if li==0 else .55,floor=.30))
    return out
def willow(seed):
    a,b=broad(seed,8.2,5.6,3.6,2.1,.34,3,1.5,26,lcol=(1.35,1.35,.9),n1=8,first=.36,natt=120,kill=1.1); rg=np.random.default_rng(seed+1); out=[]
    for li,o in enumerate((a,b)):
        g=G(); n=66 if li==0 else 24; nb=9; ba=np.arange(nb)*TAU/nb+rg.uniform(-.25,.25,nb); bl=rg.uniform(.72,1.15,nb); bh=rg.uniform(-.7,.5,nb)
        for i in range(n): c_=i%nb; q=((i//nb)+.6+rg.uniform(-.3,.3))/(n/nb); q=np.clip(q,.05,1.02); f=ba[c_]+rg.normal(0,.16+.10*(1-q)); r=4.2*q*bl[c_]; y=8.15+bh[c_]*q-2.0*q**2.6+rg.normal(0,.16); e=V(np.cos(f),0,np.sin(f)); L=rg.uniform(3.0,4.3)*(.62+.5*q)*(1. if li==0 else 1.08); k=rg.uniform(.86,1.16); g.card(e*r+V(0,y,0),V(e[0]*.16,-1,e[2]*.16),V(-e[2],0,e[0])+rg.normal(0,.25,3)*V(1,0,1),(1.75 if li==0 else 3.0)*rg.uniform(.85,1.15),L,5,(k*1.05,k,k),.22,.0,2 if li==0 else 1,True,(V(0,4.6,0),V(1,.55,1)),w=(.15,1.5),puff=.8,base=.02,mir=rg.random()<.5)
        w=g.done(k=.6,floor=.34); n0=len(o['P']); r={k:np.concatenate([o[k],w[k]]) for k in ('P','N','UV','L','C','A','W')}; r['I']=np.vstack([o['I'],w['I']+n0]); out.append(r)
    return out
def palm(seed,H=8.6):
    out=[]
    for li in (0,1):
        rg=np.random.default_rng(seed); g=G(); a=rg.uniform(0,TAU); o=V(np.cos(a),0,np.sin(a)); m=10; t=np.linspace(0,1,m); C=np.stack([o*(1.5*s**1.8)+V(0,H*s-(.0 if s else .9),0) for s in t]); ix=list(range(m)) if li==0 else [0,3,6,9]; g.tube(C[ix],(.20-.075*t**.6)[ix]*(1+.0*t[ix]),7 if li==0 else 4,13,(1.55,1.38,1.16),ao=.85,flare=.25,size=.8); c=C[-1]; n=17 if li==0 else 11
        for i in range(n): f=i*2.39996+rg.normal(0,.1); q=(i+.5)/n; el=1.15-1.65*q+rg.normal(0,.07); e=V(np.cos(f),0,np.sin(f)); L=3.5*rg.uniform(.88,1.1)*(1-.12*(q>.8)); dead=q>.93; g.card(c+V(0,.10,0),e*np.cos(el)+V(0,np.sin(el),0),np.cross(UP,e),1.65,L,8,(1.5,1.05,.55) if dead else np.array([1.,1.,1.])*rg.uniform(.85,1.12),.42,.95 if li==0 else .8,4 if li==0 else 2,False,(c-V(0,1.4,0),V(1,1,1)),w=(.05,1.),puff=.55,base=.0)
        g.K=[(k,r*.7) for k,r in g.K]; out.append(g.done(k=.6,floor=.4))
    return out
def tuft(seed,layer,n,W,H,tilt,col=(1,1,1),sp=.12,rows=1,droop=.25,vary=.12,puff=.6,fold=.25):
    out=[]
    for li in (0,1):
        rg=np.random.default_rng(seed); g=G(); k=n if li==0 else max(2,n//3)
        for i in range(k): f=TAU*i/k+rg.uniform(-.3,.3); e=V(np.cos(f),0,np.sin(f)); el=np.pi/2-rg.uniform(*tilt)*(1 if li==0 else .5); s=rg.uniform(.8,1.15); g.card(e*sp*rg.uniform(.2,1),e*np.cos(el)+V(0,np.sin(el),0),np.cross(UP,e),W*s*(1 if li==0 else 1.35),H*s*(1 if li==0 else 1.12),layer,np.array(col)*rg.uniform(1-vary,1+vary),fold,droop,rows if li==0 else 1,False,(V(0,-H*.25,0),V(1,.9,1)),w=(0,1.),puff=puff,base=.02,mir=rg.random()<.5)
        out.append(g.done(k=.55,floor=.42))
    return out
# ---------- 石头 ----------
def ico(n):
    t=(1+5**.5)/2; v=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]; v=[nz(V(*p)) for p in v]; f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    for _ in range(n):
        c={}; g=[]
        def mid(i,j):
            k=(min(i,j),max(i,j));
            if k not in c: c[k]=len(v); v.append(nz(v[i]+v[j]))
            return c[k]
        for a,b,d in f: x,y,z=mid(a,b),mid(b,d),mid(d,a); g+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        f=g
    return np.array(v),np.array(f)
def rock(seed,S,planes=13,cut=(.62,.98),am=.05,tw=0.,layer=1):
    out=[]; rg=np.random.default_rng(seed); D=nz(rg.normal(size=(planes,3))); D=D[D[:,1]>-.8]; h=rg.uniform(*cut,len(D)); F=rg.normal(size=(5,3))*2.2; ph=rg.uniform(0,TAU,5)
    for n in (2,1):
        v,f=ico(n); r=np.full(len(v),1.); q=v@D.T; r=np.min(np.where(q>.05,h/np.maximum(q,.05),9.),1); r=np.minimum(r,1.12); r=r+am*sum(np.sin(v@F[i]*(1+i*.8)+ph[i])/(1+i*.6) for i in range(5)); P=v*r[:,None]
        if tw: c,s=np.cos(P[:,1]*tw),np.sin(P[:,1]*tw); P=np.stack([P[:,0]*c+P[:,2]*s,P[:,1],-P[:,0]*s+P[:,2]*c],1)
        P=P*np.array(S); fn=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); N=np.zeros_like(P); [np.add.at(N,f[:,k],fn) for k in range(3)]; N=nz(N); fn=nz(fn)
        # 棱要硬：每个角的法线朝着自己那一面偏，差得多就拆开
        VP=[]; VN=[]; I=[]; key={}
        for t,(a,b,c) in enumerate(f):
            tri=[]
            for i in (a,b,c):
                nn=N[i] if fn[t]@N[i]>.90 else nz(N[i]*.35+fn[t]*.65); k=(i,)+tuple(np.round(nn*8).astype(int));
                if k not in key: key[k]=len(VP); VP.append(P[i]); VN.append(nn)
                tri.append(key[k])
            I.append(tri)
        VP=np.array(VP); VN=np.array(VN); y=VP[:,1]/S[1]; m=len(VP); out.append(dict(P=VP,N=VN,UV=np.zeros((m,2)),L=np.full(m,float(layer)),C=np.ones((m,3)),A=np.clip(.55+.55*(y+.35),.35,1),W=np.zeros(m),I=np.array(I)))
    return out
SP={}
def spec():
    S=SP
    S[0]=lambda: fir(11,18.5,3.2,.24,2.5,.70,7,col=(1.75,1.80,1.65)); S[25]=lambda: fir(12,15.,2.7,.20,3.1,.64,7,pw=.92,tilt=(.55,-.42),rag=.2,col=(1.65,1.85,1.60)); S[1]=lambda: fir(13,8.2,2.15,.13,.35,.46,7,tilt=(.62,-.26),pw=.95,wide=.70,col=(1.55,1.90,1.95))
    S[2]=lambda: broad(21,12.5,8.4,2.5,3.9,.145,10,2.1,72,bark=14,bcol=(1.02,1.,.98),lcol=(1.25,1.12,1.05),lean=.03,first=.40,natt=150,fold=.2,n1=20,rmin=.016,up=.35,kill=.85,hollow=.1); S[3]=lambda: broad(22,7.6,5.2,2.7,2.5,.24,10,1.7,34,bcol=(.80,.76,.74),lcol=(.9,.82,.78),lean=.22,first=.34,natt=95,twist=.30,n1=10,rmin=.016,kill=1.0,ridge=.10)
    S[4]=lambda: tuft(31,10,8,.95,1.05,(.15,.85),(1.15,.98,.9),fold=.1)
    S[5]=lambda: broad(41,15.5,10.2,6.2,4.7,.52,2,2.75,190,first=.24,natt=300,n1=46,lump=.34,ridge=.08); S[26]=lambda: broad(42,12.5,8.5,4.5,3.8,.36,2,2.35,150,first=.28,natt=230,n1=38,lcol=(1.10,1.02,.86),lump=.36); S[24]=lambda: broad(43,9.2,6.2,3.1,3.0,.21,3,1.85,130,first=.30,natt=170,n1=32,lcol=(1.05,1.08,.95),lump=.32)
    S[6]=lambda: pine(51,9.6,3.7,.30); S[27]=lambda: pine(57,7.2,3.4,.26,crook=.50,npad=11,lean=.35,low=.36,col=(1.72,1.66,1.25)); S[7]=lambda: bamboo(61); S[8]=lambda: willow(71)
    S[9]=lambda: broad(81,4.6,3.15,2.45,1.45,.155,6,1.50,96,bcol=(.62,.50,.48),lcol=(1.,1.,1.),lean=.25,first=.26,natt=170,twist=.26,n1=28,kill=.62,rmin=.014,droop=.15,flat=.75,vary=.06); S[28]=lambda: broad(82,5.9,4.1,2.75,1.95,.185,6,1.70,120,bcol=(.62,.50,.48),lcol=(1.02,.97,.99),lean=.12,first=.28,natt=190,twist=.2,n1=32,kill=.68,rmin=.015,droop=.15,vary=.06)
    S[10]=lambda: broad(91,16.5,10.4,4.1,6.0,.40,9,2.1,170,lcol=(1.22,1.18,.95),first=.26,natt=260,n1=42,lump=.25,up=.22); S[13]=lambda: broad(92,8.8,6.0,3.6,2.7,.22,7,2.0,130,first=.27,natt=200,n1=34,lean=.12,lump=.35)
    S[11]=lambda: tuft(101,3,11,1.35,1.45,(.10,1.05),(.95,1.,.95)); S[12]=lambda: tuft(102,11,6,1.15,1.00,(.05,.75),(1,1,1),sp=.10,rows=1,droop=.45); S[19]=lambda: tuft(103,12,4,1.55,2.35,(.02,.16),(1.1,1.05,1.),sp=.18,droop=.06,puff=.35,fold=.1); S[16]=lambda: tuft(104,10,16,1.75,2.05,(.05,.95),(2.0,1.22,1.25),sp=.25,rows=1,droop=.45,vary=.2,fold=.2)
    S[14]=lambda: palm(111); S[15]=lambda: broad(121,10.2,6.8,3.9,3.3,.44,9,1.95,140,bcol=(1.25,1.12,.98),first=.26,natt=200,twist=.24,lean=.14,n1=36,lump=.36,ridge=.14,rmin=.026); S[17]=lambda: broad(125,5.6,4.0,2.6,2.1,.44,10,1.5,16,bcol=(1.95,1.76,1.55),lcol=(1.7,1.5,1.3),first=.34,natt=46,twist=.42,lean=.30,n1=5,ridge=.22,e=1.9,rmin=.045,kill=1.0,lump=.45)
    S[18]=lambda: broad(131,18.5,12.4,6.0,5.4,.56,9,2.5,190,bcol=(1.9,1.45,.72),lcol=(1.55,1.22,.62),first=.28,natt=300,n1=46,lump=.24,up=.2)
    S[20]=lambda: rock(141,(1.9,1.35,1.55)); S[21]=lambda: rock(142,(.44,.29,.37),planes=11); S[22]=lambda: rock(143,(1.05,2.7,.85),planes=12,cut=(.58,.95),tw=.10); S[23]=lambda: rock(144,(1.9,1.15,1.6),planes=9,cut=(.70,1.),am=.09,layer=6)
spec()
def one(k): return k,SP[k]()
if __name__=='__main__':
    from multiprocessing import Pool
    sel=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else sorted(SP)
    with Pool(4) as p: R=dict(p.map(one,sel,1))
    J=[]; B=dict(P=[],N=[],C=[],U=[],I=[]); nv=ni=0
    for k in sorted(R):
        for li,m in enumerate(R[k]):
            P,I=m['P'],m['I'].astype(int); n=len(P); assert np.abs(P).max()<32,(k,np.abs(P).max()); r=float(np.hypot(P[:,0],P[:,2]).max()); J.append(dict(k=int(k),l=li,v=[nv,n],i=[ni,int(I.size)],r=round(r,2),y=[round(float(max(P[:,1].min(),0)),2),round(float(P[:,1].max()),2)]))
            B['P'].append(np.concatenate([np.round(P*1000),m['L'][:,None]],1).astype('<i2')); B['N'].append(np.concatenate([np.round(nz(m['N'])*127),np.round(np.clip(m['W'],0,1.5)*84)[:,None]],1).clip(-127,127).astype('i1')); B['C'].append(np.concatenate([np.round(np.clip(m['C'],0,3.98)*64),np.round(np.clip(m['A'],0,1)*255)[:,None]],1).clip(0,255).astype('u1')); B['U'].append(np.round(np.clip(m['UV'],0,31.9)*2048).astype('<u2')); B['I'].append(I.reshape(-1).astype('<u2')); nv+=n; ni+=I.size
            print(k,li,'点',n,'面',I.size//3,'半径 %.1f 高 %.1f'%(r,P[:,1].max()))
    h=json.dumps(dict(nv=nv,ni=ni,m=J),separators=(',',':')).encode(); h+=b' '*(-len(h)%4); raw=struct.pack('<I',len(h))+h+b''.join(np.vstack(B[k]).tobytes() for k in 'PNC')+np.vstack(B['U']).tobytes()+np.concatenate(B['I']).tobytes(); z=zlib.compress(raw,9); open('web/assets/w/flora.bin','wb').write(z); print(len(raw)//1024,'KB →',len(z)//1024,'KB；一级共',sum(m['i'][1]//3 for m in J if m['l']==0),'面')
