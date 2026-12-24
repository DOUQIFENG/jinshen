# 枝叶图集：十六格（四乘四），每格一种枝叶或树皮 → web/assets/w/fol.webp（上半颜色，下半透明度）
# 0 云杉枝 1 松针团 2 大叶 3 小叶 4 竹叶 5 柳条 6 桃花 7 枫叶 8 棕榈叶 9 胡杨叶 10 枯枝 11 蕨草 12 芦苇 13 粗树皮 14 光树皮 15 石头
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
N=512; SS=3; M=N*SS
rng=np.random.default_rng(7); U=rng.uniform; TAU=2*np.pi
class Tile:
    def __init__(s): s.c=Image.new('RGB',(M,M)); s.a=Image.new('L',(M,M)); s.dc=ImageDraw.Draw(s.c); s.da=ImageDraw.Draw(s.a)
    def poly(s,P,col): P=[(float(x)*M,float(1-y)*M) for x,y in P]; s.dc.polygon(P,fill=tuple(int(np.clip(v,0,1)*255) for v in col)); s.da.polygon(P,fill=255)
    def line(s,p,q,w,col): p=(p[0]*M,(1-p[1])*M); q=(q[0]*M,(1-q[1])*M); w=max(1,int(round(w*M))); k=tuple(int(np.clip(v,0,1)*255) for v in col); s.dc.line([p,q],fill=k,width=w); s.da.line([p,q],fill=255,width=w); 
    def disc(s,p,r,col): x,y=p[0]*M,(1-p[1])*M; r*=M; k=tuple(int(np.clip(v,0,1)*255) for v in col); s.dc.ellipse([x-r,y-r,x+r,y+r],fill=k); s.da.ellipse([x-r,y-r,x+r,y+r],fill=255)
    def done(s,blur=0):
        c=np.asarray(s.c.resize((N,N),Image.BOX),'f4')/255; a=np.asarray(s.a.resize((N,N),Image.BOX),'f4')/255
        m=a>.02; c=np.where(m[...,None],c/np.maximum(a,.02)[...,None],0)
        i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); c=c[i[0],i[1]]; e=nd.gaussian_filter(c,(5,5,0)); c=np.where(m[...,None],c,e); a[:2]=a[-2:]=0; a[:,:2]=a[:,-2:]=0; return np.clip(c,0,1),a
col=lambda c,k=1.,h=0.: np.clip(np.array(c)*k*(1+h*np.array([1.,.2,-.7])),0,1)
rot=lambda a: np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
# 一片叶子：左右两半明暗不同，像折了一道。prof 是半宽沿长度的样子
def leaf(T,p,a,L,W,c,prof,fold=.16,tilt=1.,vein=True,n=9):
    t=np.linspace(0,1,n); w=prof(t)*W; R=rot(a-np.pi/2); mid=np.stack([np.sin(t*np.pi)*U(-.06,.06)*L,t*L*tilt],1); l=mid-np.stack([w,0*w],1); r=mid+np.stack([w*U(.75,1.),0*w],1); g=lambda Q:(Q@R.T)+p
    k=U(.86,1.14); T.poly(np.vstack([g(mid),g(l)[::-1]]),col(c,k*(1+fold))); T.poly(np.vstack([g(mid),g(r)[::-1]]),col(c,k*(1-fold)))
    if vein: m=g(mid); T.line(m[0],m[-2],.0016,col(c,k*1.28))
ovate=lambda t: np.sin(np.pi*t**.72)**.9*(1-.25*t)
lance=lambda t: np.sin(np.pi*t**.55)**.8*(1-t*.35)
roundish=lambda t: np.sin(np.pi*np.clip(t,0,1)**.95)**.55
# 分叉的细枝：返回末梢
def twig(T,p,a,L,w,c,dep,out,spread=.6,bend=.25,seg=4,keep=1.):
    p=np.array(p,float)
    for i in range(seg):
        a+=U(-bend,bend); q=p+np.array([np.cos(a),np.sin(a)])*L/seg; w2=w*(1-.55*(i+1)/seg); T.line(p,q,w2,col(c,U(.8,1.2))); p=q; out.append((p.copy(),a,dep,w2))
        if dep>0 and U()<keep:
            for sg in ([1,-1] if U()<.45 else [rng.choice([1,-1])]): twig(T,p,a+sg*U(.55,1.)*spread,L*U(.50,.72),w2*.66,c,dep-1,out,spread,bend,seg,keep)
    return out
def spruce():
    T=Tile(); L=[]; stem=[(.5+.012*np.sin(t*5),.015+t*.965) for t in np.linspace(0,1,14)]
    for k in range(34):
        t=k/34; y=.03+t*.90; s=1 if k%2 else -1; l=(.44*(1-t)**.72+.05)*U(.84,1.1); a=np.pi/2-s*(1.02-.30*t+U(-.08,.08)); L.append((t,(.5+.012*np.sin(t*5),y),a,l,s))
    L.append((1,(.5,.90),np.pi/2,.085,1)); rng.shuffle(L)
    def needles(p,a,l,layer):
        q=np.array(p,float); n=int(l*150); d=np.array([np.cos(a),np.sin(a)]); bend=U(-.25,.05)
        for i in range(n):
            u=i/n; aa=a+bend*u; q=np.array(p)+np.array([np.cos(aa),np.sin(aa)])*l*u
            for sg in (1,-1):
                b=aa+sg*U(.42,.95); ll=U(.018,.030)*(1-.5*u**3); g=U(.55,1.15)*(.72 if layer==0 else 1.); T.line(q,q+np.array([np.cos(b),np.sin(b)])*ll,.0021,col([.115,.185,.125],g,U(-.18,.12)))
        T.line(p,np.array(p)+d*l*.85,.0032,col([.20,.14,.09],U(.8,1.1)))
    for lay in (0,1):
        for t,p,a,l,s in L:
            if lay==0: needles(p,a+U(-.10,.10),l*.92,0)
            else:
                needles(p,a,l,1)
                for j in range(int(l*13)): u=U(.18,.86); q=np.array(p)+np.array([np.cos(a),np.sin(a)])*l*u; needles(q,a+rng.choice([1,-1])*U(.45,.75),l*(1-u)*.62+.02,1)
    for i in range(13): T.line(stem[i],stem[i+1],.0075*(1-i/15),col([.21,.145,.095],U(.9,1.1)))
    return T.done()
def pine():
    T=Tile(); O=[]; twig(T,(.5,.02),np.pi/2,.62,.012,[.23,.16,.11],2,O,.8,.22,4); C=[(p,a) for p,a,d,w in O if p[1]>.18 and U()<.85]; C+=[(np.array([.5+.36*np.cos(q)*U(.4,1),.52+.36*np.sin(q)*U(.4,1)]),q) for q in U(0,TAU,16)]
    for lay in range(3):
        for p,a in C:
            if not(.12<p[0]<.88 and .12<p[1]<.88): continue
            for i in range(54): b=a+U(-2.2,2.2)*(1 if lay else 1.3); l=U(.060,.105); g=[.62,.86,1.12][lay]*U(.8,1.2); e=p+np.array([np.cos(b),np.sin(b)])*l; T.line(p,e,.0024,col([.125,.205,.095],g,U(-.1,.16)))
            if lay==2: T.disc(p,.006,[.30,.20,.12])
    return T.done()
def cluster(cols,n,L,W,prof,stemc=(.23,.17,.11),dep=2,scatter=.10,fold=.16,edge=.46):
    T=Tile(); O=[]; twig(T,(.5,.03),np.pi/2,.60,.010,stemc,dep,O,.95,.25,4); P=[(p,a) for p,a,d,w in O if p[1]>.12]; items=[]
    for i in range(n):
        p,a=P[rng.integers(len(P))]; q=p+rng.normal(0,scatter,2); d=q-[.5,.52]
        if np.hypot(*d)>edge: q=np.array([.5,.52])+d/np.hypot(*d)*edge*U(.6,1)
        ang=np.arctan2(d[1],d[0])*.55+a*.45+U(-1.3,1.3); items.append((i/n,q,ang))
    for z,q,ang in items:
        l=L*U(.72,1.15); c=cols[rng.integers(len(cols))]; T.line(q-np.array([np.cos(ang),np.sin(ang)])*l*.18,q,.0022,col(stemc,1.1)); leaf(T,q,ang,l,W*l/L*U(.8,1.1),np.array(c)*(.52+.62*z),prof,fold,U(.55,1.))
    return T.done()
def bamboo():
    T=Tile(); sc=(.34,.40,.16)
    for k in range(7):
        x=.5+U(-.05,.05); p=np.array([x,.985]); a=-np.pi/2+(k-3)*.27+U(-.08,.08); l=U(.55,.80); pts=[p]
        for i in range(8): a+=(-np.pi/2-a)*.07+U(-.05,.05); p=p+np.array([np.cos(a),np.sin(a)])*l/8; pts.append(p)
        for i in range(8): T.line(pts[i],pts[i+1],.0042*(1-i/10),col(sc,U(.9,1.1)))
        for i in range(1,9):
            for j in range(rng.integers(3,6)): b=-np.pi/2+U(-1.05,1.05); g=U(.62,1.2); leaf(T,pts[i]+rng.normal(0,.006,2),b,U(.13,.20),U(.0085,.0125),np.array([.285,.375,.135])*np.array([U(.88,1.18),1.,U(.7,1.3)])*g,lance,.14)
    return T.done()
def willow():
    T=Tile()
    for lay,n in ((0,17),(1,17)):
        for k in range(n):
            x=.06+.88*(k+U(.1,.9))/n; l=U(.62,.97); y=.985; w=0; ph=U(0,6); L=[]
            for i in range(26): u=i/25; L.append(np.array([x+.018*np.sin(ph+u*4)*u,y-l*u]))
            for i in range(25): T.line(L[i],L[i+1],.0019,col([.36,.33,.14],.8+.3*lay))
            for i in range(2,26):
                for sg in (1,-1):
                    if U()<.9: leaf(T,L[i],-np.pi/2+sg*U(.25,.75),U(.050,.082),U(.0048,.0075),np.array([.32,.42,.11])*(.62+.42*lay)*U(.8,1.2),lance,.12,1.,False,6)
    return T.done()
def blossom():
    T=Tile(); O=[]; twig(T,(.5,.02),np.pi/2,.66,.014,[.15,.095,.085],3,O,.85,.35,4); P=[p for p,a,d,w in O if p[1]>.10]
    for z in range(330):
        p=P[rng.integers(len(P))]+rng.normal(0,.026,2); d=p-[.5,.5]
        if np.hypot(*d)>.47: continue
        r=U(.020,.033); a0=U(0,TAU); sq=U(.6,1.); th=U(0,TAU); g=.72+.36*z/330; base=np.array([.97,.66,.72]) if U()<.62 else np.array([.99,.82,.85]); Q=rot(th)@np.diag([1,sq])
        if U()<.10: leaf(T,p,U(0,TAU),.05,.010,[.36,.46,.16],lance); continue
        for j in range(5):
            b=a0+j*TAU/5; t=np.linspace(-1,1,8); pr=np.array([[np.cos(b+v*.60)*r*(1-.42*abs(v)**2.2),np.sin(b+v*.60)*r*(1-.42*abs(v)**2.2)] for v in t]); T.poly(np.vstack([[p],p+pr@Q.T]),col(base,g*U(.90,1.06)))
        T.disc(p,r*.20,col([.80,.22,.34],g))
        for j in range(6): b=U(0,TAU); T.disc(p+np.array([np.cos(b),np.sin(b)])*r*.36,.0014,[.98,.86,.42])
    return T.done()
def maple():
    T=Tile(); O=[]; twig(T,(.5,.03),np.pi/2,.62,.010,[.20,.13,.10],2,O,.95,.25,4); P=[p for p,a,d,w in O if p[1]>.1]; cs=[[.70,.13,.05],[.78,.25,.06],[.60,.08,.05],[.82,.36,.10]]
    for z in range(190):
        p=P[rng.integers(len(P))]+rng.normal(0,.09,2); d=p-[.5,.52]
        if np.hypot(*d)>.45: p=np.array([.5,.52])+d/np.hypot(*d)*.45*U(.5,1)
        r=U(.045,.070); a0=np.arctan2(d[1],d[0])+U(-1.2,1.2); c=np.array(cs[rng.integers(4)])*(.50+.62*z/190); Q=rot(a0)@np.diag([1,U(.6,1.)]); pts=[]
        for j,(an,l) in enumerate(zip([-2.3,-1.35,-.65,0,.65,1.35,2.3],[.45,.75,.92,1.05,.92,.75,.45])): pts+=[[np.cos(an-.17)*l*.48,np.sin(an-.17)*l*.48],[np.cos(an)*l,np.sin(an)*l],[np.cos(an+.17)*l*.48,np.sin(an+.17)*l*.48],[np.cos(an+.33)*.27,np.sin(an+.33)*.27]]
        pts=np.array([[-.12,0]]+pts[:-1]); q=p+(pts*r)@Q.T; T.poly(q,col(c,U(.9,1.1)))
        for an in (-.65,0,.65): T.line(p,p+(np.array([np.cos(an),np.sin(an)])*r*.8)@Q.T,.0013,col(c,1.4))
    return T.done()
def palm():
    T=Tile()
    for lay in (0,1):
        for k in range(58):
            t=k/58; y=.03+t*.93; l=.47*np.sin(np.pi*(t*.86+.12))**.55*(1-.25*t)*U(.9,1.05)
            for sg in (1,-1): a=np.pi/2-sg*(1.05-.55*t+U(-.07,.07)); d=np.array([np.cos(a),np.sin(a)]); leaf(T,(.5,y),a,l*(.94 if lay==0 else 1.),.0085,np.array([.23,.30,.09])*(.62+.44*lay)*U(.85,1.15),lance,.20,1.,False,8)
    for i in range(20): T.line((.5,.01+i*.048),(.5,.01+(i+1)*.048),.010*(1-i/24),col([.40,.38,.17],U(.95,1.05)))
    return T.done()
def bare():
    T=Tile(); O=[]; twig(T,(.5,.01),np.pi/2,.58,.011,[.27,.215,.18],5,O,.80,.24,4,.72); return T.done()
def fern():
    T=Tile()
    for k in range(15):
        a=np.pi/2+(k-7)*.155+U(-.05,.05); l=U(.55,.93)*(1-.16*abs(k-7)/7); p=np.array([.5+(k-7)*.008,.01]); n=22; b=a
        for i in range(n):
            u=i/n; b+=(-.030 if a<np.pi/2 else .030)*(.4+u*1.6); q=p+np.array([np.cos(b),np.sin(b)])*l/n; T.line(p,q,.004*(1-u*.7),[.26,.24,.10]); p=q
            for sg in (1,-1): leaf(T,p,b+sg*1.05,.105*np.sin(np.pi*(u*.85+.10))**.8,.011,np.array([.20,.30,.09])*U(.68,1.2),lance,.12,1.,False,6)
    return T.done()
def reed():
    T=Tile()
    for z in range(46):
        x=.5+rng.normal(0,.13); l=U(.45,.80); a=np.pi/2+U(-.20,.20)+(x-.5)*.5; p=np.array([x*.6+.2,.0]); b=a; w=U(.006,.010); c=np.array([.34,.36,.14] if U()<.6 else [.50,.42,.20])*(.6+.5*z/46); n=14
        for i in range(n): u=i/n; b+=np.sign(a-np.pi/2+1e-3)*.022*u*2; q=p+np.array([np.cos(b),np.sin(b)])*l/n; T.line(p,q,w*(1-u**2),col(c,U(.95,1.05))); p=q
    for z in range(11):
        x=.5+U(-.25,.25); p=np.array([x*.5+.25,.0]); a=np.pi/2+(x-.5)*.55; l=U(.74,.86); n=18
        for i in range(n): q=p+np.array([np.cos(a),np.sin(a)])*l/n; T.line(p,q,.0032,[.52,.44,.24]); p=q; a+=(x-.5)*.02
        for i in range(150): u=U(); q=p+np.array([np.cos(a),np.sin(a)])*(u-.65)*.20; b=a+U(-.65,.65); T.line(q,q+np.array([np.cos(b),np.sin(b)])*U(.02,.045)*(1-u*.5),.0016,col([.74,.66,.54],U(.7,1.2)))
    return T.done()
# 可平铺的噪声
def tn(n,p,seed,oct=5,ax=1.):
    r=np.random.default_rng(seed); o=np.zeros((n,n)); k=1; t=0; yy,xx=np.mgrid[0:n,0:n]/n
    for i in range(oct):
        px,py=int(p*2**i),max(1,int(p*ax*2**i)); g=r.random((py,px)); x=xx*px; y=yy*py; i0=x.astype(int); j0=y.astype(int); u=x-i0; v=y-j0; u=u*u*(3-2*u); v=v*v*(3-2*v); a=g[j0%py,i0%px]; b=g[j0%py,(i0+1)%px]; c=g[(j0+1)%py,i0%px]; d=g[(j0+1)%py,(i0+1)%px]; o+=k*((a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v); t+=k; k*=.55
    return o/t
def shade(h,k=3.): gx=np.roll(h,-1,1)-np.roll(h,1,1); gy=np.roll(h,-1,0)-np.roll(h,1,0); n=1/np.sqrt(1+(k*N*gx/8)**2+(k*N*gy/8)**2); return np.clip(n*(.9)-k*N*gx*.02-k*N*gy*.02+.1,0,1.3)
def bark():
    w=tn(N,6,1,5,.4)*.13; yy,xx=np.mgrid[0:N,0:N]/N; r=np.random.default_rng(4); pts=r.random((210,2)); d1=np.full((N,N),9.); d2=d1.copy(); X=(xx+w-.05)
    for px,py in pts:
        for ox in (-1,0,1):
            for oy in (-1,0,1): d=np.hypot((X-px-ox)*4.6,(yy-py-oy)*.95); d2=np.where(d<d1,d1,np.minimum(d2,d)); d1=np.minimum(d1,d)
    e=np.clip((d2-d1)*7,0,1); h=np.clip(e**.75*(.50+.62*tn(N,12,2,6,.30)),0,1); s=shade(h*.045,2.0); g=tn(N,8,3,5,.4); c=(np.array([.235,.170,.125])*(1-g[...,None])+np.array([.40,.32,.255])*g[...,None])*(.42+.62*h[...,None])*(.55+.55*s[...,None]); return np.clip(c,0,1),np.ones((N,N))
def birch():
    g=tn(N,5,11,5,1.6); c=np.array([.80,.77,.72])*(.80+.28*g[...,None]); T=Image.fromarray((c.clip(0,1)*255).astype('u1')); d=ImageDraw.Draw(T); r=np.random.default_rng(9)
    for i in range(150): x,y=r.integers(0,N,2); w=int(r.uniform(5,46)); h=int(r.uniform(1,4)+(w>38)*4); k=int(r.uniform(40,95)); [d.ellipse([x+o,y-h/2,x+w+o,y+h/2],fill=(k,int(k*.93),int(k*.86))) for o in (0,-N)]
    c=np.asarray(T.filter(ImageFilter.GaussianBlur(.7)),'f4')/255; return c,np.ones((N,N))
def rock():
    h=tn(N,4,21,7); r=np.abs(tn(N,5,22,5)-.5)*2; cr=np.clip(r*7,0,1)**.7; H=h*.75+.25*cr; s=shade(H*.06,2.6); g=tn(N,3,23,4); c=(np.array([.36,.355,.34])*(1-g[...,None])+np.array([.52,.50,.465])*g[...,None])*(.52+.48*cr[...,None])*(.50+.62*s[...,None]); m=np.clip((tn(N,6,24,4)-.62)*7,0,1)[...,None]; c=c*(1-m*.35)+np.array([.30,.33,.20])*m*.35; return np.clip(c,0,1),np.ones((N,N))
G=[[.17,.255,.070],[.215,.30,.085],[.14,.215,.065],[.255,.325,.10]]; Y=[[.62,.42,.06],[.70,.52,.09],[.55,.36,.06],[.50,.42,.10]]
JOB=[spruce,pine,lambda:cluster(G,240,.092,.030,ovate),lambda:cluster([[.20,.28,.085],[.25,.33,.10],[.17,.235,.075]],560,.046,.0125,ovate,scatter=.085),bamboo,willow,blossom,maple,palm,lambda:cluster(Y,330,.056,.026,roundish,scatter=.09),bare,fern,reed,bark,birch,rock]
def one(i): global rng,U; rng=np.random.default_rng(100+i); U=rng.uniform; return JOB[i]()
if __name__=='__main__':
    from multiprocessing import Pool
    sel=[int(v) for v in sys.argv[1].split(',')] if len(sys.argv)>1 else range(16)
    with Pool(4) as p: R=p.map(one,sel,1)
    C=np.zeros((4*N,4*N,3),'f4'); A=np.zeros((4*N,4*N),'f4')
    for i,(c,a) in zip(sel,R): y,x=divmod(i,4); C[y*N:y*N+N,x*N:x*N+N]=c; A[y*N:y*N+N,x*N:x*N+N]=a
    im=np.vstack([C,np.repeat(A[...,None],3,2)]); Image.fromarray((im*255+.5).astype('u1')).save('web/assets/w/fol.webp',quality=82,method=5)
    bg=np.array([.55,.62,.70]); o=C*A[...,None]+bg*(1-A[...,None]); Image.fromarray((o*255).astype('u1')).resize((1600,1600),Image.LANCZOS).save('build/fol.jpg',quality=90); print([round(float(a.mean()),2) for c,a in R])
