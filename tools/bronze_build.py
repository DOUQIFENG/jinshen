"""铜人：低模、贴图、蒙皮、分块。python tools/bronze_build.py [2048]"""
import sys,time,os; sys.path.insert(0,'tools')
from bronze_shape import *; from pack import *; from skin import skin,top4
from scipy.spatial import cKDTree; from PIL import Image,ImageDraw,ImageFont,ImageFilter
RES=int(sys.argv[1]) if len(sys.argv)>1 else 2048; t0=time.time(); say=lambda *a: print(f'{time.time()-t0:5.1f}s',*a,flush=True)
f4=lambda *a: np.array(a,'f4'); hx=hexc
PARTS=[('shell',shell(),(-.72,-.02,-.30),(.72,1.72,.30),.0042,5000,1.),('headA',heads(False),(-.14,1.56,-.13),(.14,1.97,.18),.0020,2000,1.55),('headB',heads(True),(-.14,1.56,-.13),(.14,1.97,.18),.0020,2100,1.55),('inner',inner(),(-.72,-.02,-.25),(.72,1.92,.25),.0032,4200,.70)]
import hashlib,pickle
KEY=hashlib.md5((open('tools/bronze_shape.py').read()+''.join(l for l in open('tools/bronze_build.py') if l.lstrip().startswith(('PARTS=','def wface','if k==','a,b=simplify','U,info','for i,p in enumerate(PARTS): m.bake','for x in ((1,)')))+str(RES)).encode()).hexdigest(); CF='build/bronze_bake.pkl'; hot=pickle.load(open(CF,'rb')) if os.path.exists(CF) else {}
def wface(v): h=ss(1.60,1.66,v[:,1])[:,None]*(.62+.38*ss(-.01,.04,v[:,2:3])); return v+(v-f4(0,1.60,0))*h*2.6
def ball(fine):
    """细分八面体，fine 切三段，不然切两段"""
    n=3 if fine else 2; V_,F_,ix=[],[],{}
    def at(p): k=tuple(np.round(p/np.linalg.norm(p),5)+0.); ix.setdefault(k,len(ix)) if k in ix else (ix.__setitem__(k,len(ix)),V_.append(k)); return ix[k]
    for sx in (1,-1):
        for sy in (1,-1):
            for sz in (1,-1):
                a,b,c=np.array([sx,0,0.]),np.array([0,sy,0.]),np.array([0,0,sz*1.]); g=lambda i,j: at((a*(n-i-j)+b*i+c*j)/n)
                for i in range(n):
                    for j in range(n-i):
                        F_.append((g(i,j),g(i+1,j),g(i,j+1))[::sx*sy*sz])
                        if i+j<n-1: F_.append((g(i+1,j),g(i+1,j+1),g(i,j+1))[::sx*sy*sz])
    return np.array(V_),np.array(F_)
if hot.get('key')==KEY: low,den,U,m=hot['v']; say('用上回烘好的')
else:
    low=[]; den=[]
    for k,s,lo,hi,st,n,sc in PARTS:
        v,f=(shell(False) if k=='shell' else s).mesh(lo,hi,st); v,f=biggest(v,f,minf=300); den.append((v,f)); q=v
        if k=='inner': q=v.copy(); h=ss(1.60,1.66,v[:,1])[:,None]; q=v+(v-f4(0,1.60,0))*h*1.7          # 脸上多留面
        if k=='shell': c=np.where(v[:,:1]>0,K,K*V(-1,1,1)).astype('f4'); h=ss(.70,.50,v[:,1])[:,None]; q=c+(v-c)*(1-.58*h); q=np.where(v[:,1:2]<.75,q,v)          # 小腿少留面
        a,b=simplify(q.astype('f4'),f,n)
        if k in('inner','shell'): i=cKDTree(q).query(a)[1]; a=v[i]
        if k=='shell':                                                          # 佛珠单放：前头的圆些，后头的省些
            for c,r in s.bd:
                for x in ((1,) if c[0]<1e-4 else (1,-1)): bv,bf=ball(c[1]<1.585 or c[2]>.02); b=np.vstack([b,bf+len(a)]).astype('i4'); a=np.vstack([a,(bv*r*1.012+c)*(x,1,1)]).astype('f4'); b[-len(bf):]=b[-len(bf):] if x>0 else b[-len(bf):,::-1]
        low.append((a,b)); say(k,len(f),'→',len(b))
    U,info=unwrap(low,RES,pad=4,scale=[p[6] for p in PARTS],warp=[None,None,None,wface]); say('展开',info)
    m=Maps(RES)
    for i,p in enumerate(PARTS): m.bake(p[1],*U[i][:4],i,reach=.016 if i==0 else .008,eps=.0011,aor=.10 if i in(0,3) else .05)
    pickle.dump(dict(key=KEY,v=(low,den,U,m)),open(CF,'wb'),4)
I=np.nonzero(m.hit)[0]; p=m.pos[I]; mt=m.mat[I]; pt=m.part[I]; ao=m.ao[I]; cv=m.cv[I]; say('烘焙',(m.hit>0).mean()); mm=lambda n: mt==globals()[n]; br=pt<3; ONE=np.ones((len(p),1),'f4')
# 心经：竖排，刻在裸着的铜皮上
TX='观自在菩萨行深般若波罗蜜多时照见五蕴皆空度一切苦厄舍利子色不异空空不异色色即是空空即是色受想行识亦复如是舍利子是诸法空相不生不灭不垢不净不增不减是故空中无色无受想行识无眼耳鼻舌身意无色声香味触法无眼界乃至无意识界无无明亦无无明尽乃至无老死亦无老死尽无苦集灭道无智亦无得'
CW=48; NR_,NC_=22,12; im=Image.new('L',(NC_*CW,NR_*CW),0); dr=ImageDraw.Draw(im); ft=ImageFont.truetype('build/fan.ttf',45); q=0
for c in range(NC_):
    for r in range(NR_): dr.text(((NC_-1-c)*CW+CW/2,r*CW+CW/2),TX[q%len(TX)],fill=255,font=ft,anchor='mm'); q+=1
TXT=np.asarray(im.filter(ImageFilter.GaussianBlur(1.0)),'f4')/255
def text(u,v):
    """u 向右、v 向上，单位是字；双线性取样"""
    x=(u%NC_)*CW; y=((-v)%NR_)*CW; x0=x.astype(int); y0=y.astype(int); a,b=x-x0,y-y0; X1=(x0+1)%(NC_*CW); Y1=(y0+1)%(NR_*CW); x0%=NC_*CW; y0%=NR_*CW; return (TXT[y0,x0]*(1-a)*(1-b)+TXT[y0,X1]*a*(1-b)+TXT[Y1,x0]*(1-a)*b+TXT[Y1,X1]*a*b).astype('f4')
sgn=np.where(p[:,0]<0,-1,1).astype('f4'); arm_=((p*f4(1,1,1))[:,0]*sgn-.205>(1.50-p[:,1])*.10)&(p[:,1]>.95)&(np.abs(p[:,0])>.20)&(pt==0)
def engr(q):
    r=q*np.stack([sgn[:len(q)] if len(q)==len(sgn) else np.where(q[:,0]<0,-1,1),np.ones(len(q)),np.ones(len(q))],1).astype('f4'); return r
def sutra(q,ix=slice(None)):
    s_=sgn[ix]; am=arm_[ix]; r=q*np.stack([s_,np.ones(len(q)),np.ones(len(q))],1); h=.0225; t=text(np.arctan2(q[:,0],q[:,2]+.02)*.175/h+.5,q[:,1]/h)
    up=r[:,1]>E_[1]; o=np.where(up[:,None],A,E_).astype('f4'); d=np.where(up[:,None],D,Ef).astype('f4'); l=((r-o)*d).sum(1); w=r-o-l[:,None]*d; side=np.cross(Z,D).astype('f4'); an=np.arctan2((w*side).sum(1),w[:,2]); hh=.0185; ta=text(an*.053/hh*s_+.2,-l/hh); return np.where(am,ta,t)
bare=mm('SKIN')&(pt==0)&~((np.abs(p[:,0])>.50)|((p[:,1]>1.540)&(np.abs(p[:,0])<.12))|(p[:,1]<.7))
def crackf(q): w=np.stack([fbm(q+7*k,6.,3) for k in range(3)],1)*.030; a,b_,_=worley(q+w,8.5); c,d,_=worley(q+w*.7+3,23.); return b_-a,d-c
def H(q,ix):
    o=q+f4(3.1,1.7,2.3); h=.00085*fbm(o,26,3)-.0007*(1-ss(.10,.34,worley(o,95.)[0]))*ss(.05,.3,fbm(o,5,3)); h+=.0005*np.abs(fbm(o*f4(1,.3,1),60,2)); w=worley(o,31.)[0]; h=np.where(mm('BEAD')|mm('RING'),h*.35,h); h=np.where(mm('SHOE'),h+.0008*fbm(o*f4(1,1,1),70,2),h); h=h+np.where(mm('SKIN')|mm('PANT')|mm('SASH'),-.0011*(1-ss(.0,.42,w))*.55,0)            # 铸疤、锤痕
    h=np.where(mm('PANT')|mm('SASH'),h+.0020*fbm(o*f4(1,.25,1),16,3),h); h=np.where(mm('RING'),h+.0004*fbm(o*f4(.3,3,.3),80,2),h); h=np.where(mm('SASH'),h+.0007*np.sin(q[:,1]*1500),h); h=np.where(mm('WRAPB'),h*.6+.0006*np.sin((q[:,1]+q[:,0]*.3)*1900),h); h=np.where(mm('TRIM'),h*.4+.0008*np.sin((q[:,0]*1.+q[:,1]*1.2+q[:,2])*560),h)
    c1,c2=crackf(q); h=h-np.where(bare,.0017*sutra(q),0); hi=.0005*fbm(o,45,3)+.0025*fbm(o*f4(1,.3,1),18,3)*(mm('LINEN')|mm('CLOTHB'))+.0005*fbm(o*f4(1,1,1),120,2)*(mm('LINEN')|mm('CLOTHB'))+.0004*fbm(o,240,2)*HM; return np.where(br,h,hi).astype('f4')
# 孩子的头：发际线、眉、眼都按脸上的位置画
qb=p-OB.astype('f4'); ax_=np.abs(qb[:,0]); qy=qb[:,1]; ph=np.degrees(np.arctan2(ax_,qb[:,2]+.008)); HM=ss(-.004,.009,qy-np.interp(ph,[0,35,58,72,88,110,180],[.1820,.1770,.1560,.1200,.1080,.0880,.0780])+.005*fbm(p,70,2))*(pt==3)*mm('FLESH')*~((ax_>.0725)&(qy>.078)&(qy<.148)&(qb[:,2]<.012)&(qb[:,2]>-.034))
bump(m,H,.0010,I); say('细节')
for i in range(4): tang(m,*U[i][:4],i)
n1=fbm(p+3,3.2,4); n2=fbm(p+9,13,4); n3=fbm(p+1,46,3); nw=m.nw[I]; up=nw[:,1]; txt=np.where(bare,sutra(p),0)
# 铜：高处磨得发亮，低处长绿锈，往下淌黑渍
c=mix(ONE*hx('#6a4526'),hx('#8c6035'),ss(-.25,.4,n1)); c=mix(c,hx('#4a3322'),ss(.0,.45,-n2)*.6); hi_=np.clip(ss(.03,.20,cv)+.35*ss(.1,.5,n2),0,1); c=mix(c,hx('#c08a4a'),hi_*.75); sh_=mm('SKIN')*ss(.72,1.,ao)*ss(-.25,.35,n2+.5*n1); c=mix(c,hx('#d49a55'),np.clip(.42*sh_+.5*hi_*mm('SKIN'),0,.8))
gr=np.clip(ss(.02,.40,n2+.75*(1-ao)+.25*n1-.22)+.55*ss(-.03,-.20,cv)*ss(-.3,.2,n1),0,1); gr=np.maximum(gr,txt*.42); vc=mix(ONE*hx('#33483c'),hx('#5d8a74'),ss(-.2,.4,n3+.4*n2)); c=mix(c,vc,gr*.72); c=mix(c,hx('#16120f'),txt*.62)
drip=ss(.12,.45,fbm(p*f4(1,.10,1)+5,13,3))*(np.abs(up)<.7); c=mix(c,hx('#231a14'),drip*.42); tr=mm('TRIM'); c=np.where(tr[:,None],mix(ONE*hx('#a8763a'),hx('#d8a45c'),ss(-.2,.4,n2)+hi_*.4)*(1-.55*gr[:,None])+vc*.55*gr[:,None],c); wr=np.clip(ss(.04,.20,cv)+ss(.12,.42,n2+.3*n3),0,1); lac=mix(ONE*hx('#5e1a11'),hx('#a03520'),ss(-.3,.35,n1+.5*n3)); c=np.where(mm('SASH')[:,None],mix(lac,c,wr*.72),c); c=np.where(mm('PANT')[:,None],mix(mix(c,hx('#33291f'),.50),hx('#2c3a33'),.30*ss(-.2,.3,n1)),c)
c=np.where(mm('WRAPB')[:,None],mix(c,hx('#a08258'),.46),c); c=np.where(mm('SHOE')[:,None],mix(c,hx('#201814'),.62),c); bd=mm('BEAD'); c=np.where(bd[:,None],mix(mix(ONE*hx('#22120d'),hx('#4d2a1a'),ss(-.3,.3,n2)),hx('#b98a55'),hi_*.35),c); ir=mm('RING'); c=np.where(ir[:,None],mix(mix(ONE*hx('#3e3d3e'),hx('#a3a09a'),np.clip(ss(-.1,.4,n2)*.5+hi_*.8,0,1)),hx('#6e3a20'),ss(.1,.5,n1+.6*n3)*.45),c)
c=np.where(mm('HOLE')[:,None],hx('#0a0706'),c); c=np.where(mm('TOOTH')[:,None],mix(ONE*hx('#a8814a'),hx('#5d4426'),1-ss(.3,.9,ao)),c)
dust=ss(.45,.95,up)*ss(-.3,.3,n2+.4*n1); c=mix(c,hx('#6d6254'),dust*.38); ro=np.clip(.44+.30*gr+.10*n3-.17*hi_+.25*dust+.20*drip,.24,.95); me=np.clip(.95-.72*gr-.55*dust-.25*drip,.05,1); ro=np.where(mm('HOLE'),1,ro); me=np.where(mm('HOLE'),0,me); lq=mm('SASH')*(1-wr); ro=np.where(mm('SASH'),(.46+.14*n3)*(1-wr)+ro*wr,ro); me=np.where(mm('SASH'),me*(1-.85*lq),me); ro=np.where(mm('SKIN'),np.clip(ro-.10*sh_,.22,1),ro); ro=np.where(bd,.26+.10*ss(-.2,.4,n3)+.2*dust,ro); me=np.where(bd,.25,me); ro=np.where(ir,.34+.25*ss(.1,.5,n1+.6*n3)+.05*n3,ro); me=np.where(ir,.92-.6*ss(.1,.5,n1+.6*n3),me); ro=np.where(mm('WRAPB')|mm('SHOE'),np.clip(ro+.18,0,1),ro); me=np.where(mm('WRAPB')|mm('SHOE'),me*.55,me); c=c*(.30+.70*ss(.12,.95,ao))[:,None]
# 孩子：青白的皮，冻红的脸，旧灰布
g_=lambda cx,cy,rx,ry: np.exp(-((ax_-cx)/rx)**2-((qy-cy)/ry)**2)*(qb[:,2]>.02); sk=mix(ONE*hx('#cfa58c'),hx('#b98a72'),ss(-.25,.4,n2)); sk=mix(sk,hx('#8e5a4a'),ss(.0,.5,1-ao)*.45); hd=(qy>.02)
sk=mix(sk,hx('#c0604c'),np.clip(.42*g_(.036,.086,.017,.013)+.40*g_(0,.092,.009,.008)+.30*((ax_>.072)&hd&(qb[:,2]<.012)),0,.6)); sk=mix(sk,hx('#7d5450'),.34*g_(.030,.1060,.012,.0042)); sk=mix(sk,hx('#5e4636'),ss(.10,.5,n2+.4*n1)*.30); ex_=ax_-EYE_B[0]; ey=qy-EYE_B[1]; le=np.hypot(ex_/LID_B[0],ey/LID_B[1]); fr_=(qb[:,2]>.02)
sk=mix(sk,hx('#26150f'),np.exp(-((le-1.10)/.13)**2)*ss(-.001,.002,ey)*.85*fr_); sk=mix(sk,hx('#7a4a40'),np.exp(-((le-1.10)/.12)**2)*ss(.001,-.002,ey)*.45*fr_); bw=np.full(len(p),9.,'f4'); bt=np.zeros(len(p),'f4')
for j,(a_,b_) in enumerate(zip(BROW_B[:-1],BROW_B[1:])): u=np.clip(((ax_-a_[0])*(b_[0]-a_[0])+(qy-a_[1])*(b_[1]-a_[1]))/((b_[0]-a_[0])**2+(b_[1]-a_[1])**2),0,1); d_=np.hypot(ax_-a_[0]-u*(b_[0]-a_[0]),qy-a_[1]-u*(b_[1]-a_[1])); k_=d_<bw; bw=np.where(k_,d_,bw); bt=np.where(k_,(j+u)/3,bt)
sk=mix(sk,hx('#33241d'),np.exp(-(bw/(.0030-.0014*bt))**2)*(.62+.38*ss(-.4,.4,fbm(p*f4(1,2.4,1),170,2)))*.82*fr_); st=mix(sk,hx('#37322f'),.56+.16*ss(-.3,.3,fbm(p,300,2))); sk=mix(sk,st,HM)
ln=mix(ONE*hx('#96907f'),hx('#6f6a5e'),ss(-.3,.4,n1+.4*n2)); ln=mix(ln,hx('#4c4238'),ss(.0,.5,n2-.1)*.45); ln=mix(ln,hx('#3f372f'),ss(.98,.88,p[:,1])*.35); cb=mix(ONE*hx('#4d5058'),hx('#383a42'),ss(-.3,.4,n2)); cb=mix(cb,hx('#6a5c4c'),ss(.75,.45,p[:,1])*.35)
er=np.hypot(ex_,ey); gx=qb[:,0]-np.where(qb[:,0]<0,-1,1)*EYE_B[0]; ey_=mix(ONE*hx('#dcd4ca'),hx('#8e7a70'),np.clip(ss(.002,.007,ey)*.6+ss(.010,.015,np.abs(ex_))*.4,0,1)); ey_=mix(ey_,hx('#24130c'),1-ss(.0068,.0077,er)); ey_=mix(ey_,hx('#6a3f22'),(1-ss(.0046,.0066,er))*ss(.003,-.005,ey)*.75); ey_=mix(ey_,hx('#050303'),1-ss(.0030,.0038,er)); ey_=mix(ey_,hx('#ffffff'),(1-ss(.0011,.0019,np.hypot(gx+.0026,ey-.0027)))*.95); fc=sk
for k,x in ((mm('LINEN'),ln),(mm('CLOTHB'),cb),(mm('EYE'),ey_),(mm('LIP'),mix(sk,hx('#93453c'),.50)),(mm('HOLE'),ONE*hx('#15100d'))): fc=np.where(k[:,None],x,fc)
fc=fc*(.40+.60*ss(.1,.95,ao))[:,None]; rf=np.where(mm('LINEN')|mm('CLOTHB'),.94,np.where(mm('EYE'),.10,np.where(mm('LIP'),.42,.56))); c=np.where(br[:,None],c,fc); ro=np.where(br,ro,rf); me=np.where(br,me,0)
c1,c2=crackf(p); cr=np.clip((1-ss(0,.060,c1))+.45*(1-ss(0,.05,c2)),0,1)*(.55+.45*ss(-.4,.3,n1)); cr=np.where(br&~mm('HOLE'),cr,0)
full=lambda x: (lambda a:(a.__setitem__(I,x),a)[1])(np.zeros((RES*RES,)+np.shape(x)[1:],'f4')); savewebp('build/bronze_c.webp',srgb(out(m,full(np.clip(c,0,1).astype('f4')))),87); nm=out(m,m.nts)*.5+.5; nm[...,2]=out(m,full(cr.astype('f4')))[...,0]; savewebp('build/bronze_n.webp',nm,90); savewebp('build/bronze_o.webp',out(m,np.stack([full(ao),full(ro.astype('f4')),full(me.astype('f4'))],1),RES//2),88); say('存图')
# 蒙皮、分块
P=Pack(); BI={b:i for i,b in enumerate(BONES)}; SH=('handL','handR','footL','footR')
tail=lambda q,mq: (mq==SASH)&(q[:,1]<.992)&(q[:,2]>.05)
def weights(i):
    if PARTS[i][0].startswith('head'): v=U[i][0]; w=np.zeros((len(v),len(BONES)),'f4'); k=ss(1.625,1.665,v[:,1]); w[:,BI['head']]=k; w[:,BI['neck']]=1-k; return w
    S_=seg(i==3); hv,hf=simplify(*den[i],22000); w0=skin(hv.astype('f8'),hf,S_,sharp=SH,it=24,sit=5); o=[list(S_).index(b) for b in BONES]; w=w0[:,o]
    if i==0:
        q=hv; mq=PARTS[0][1].field(q)[1]; k=tail(q,mq); kt=ss(1.0,.86,q[:,1])*k; t=np.zeros_like(w); t[:,BI['hips']]=1-.80*kt; t[:,BI['thighL']]=.80*kt; w=np.where(k[:,None],t,w)
    q=cKDTree(hv).query(U[i][0],k=3)[1]; w=w[q].mean(1)
    if i==0:
        q=U[i][0]; mq=PARTS[0][1].field(q)[1]; L_=q[:,0]>0
        def rigid(k,b): w[k]=0; w[k,BI[b]]=1
        rigid((mq==BEAD)|(((mq==TRIM)|(mq==SASH))&(q[:,1]>1.16)&(np.abs(q[:,0])<.06)&(q[:,2]>.08)),'chest')
        for sd,k in (('L',L_),('R',~L_)): rigid((mq==RING)&k,'fore'+sd); rigid((mq==TRIM)&k&(q[:,1]>1.25)&(np.abs(q[:,0])>.16),'arm'+sd)
    return w
def region(c,b,tl):
    """每个三角形归哪一块"""
    c=c+.030*np.stack([fbm(c+k*5,13,2) for k in range(3)],1); x,y,z=c.T; r=np.full(len(c),3); tor=np.isin(b,[BI[k] for k in('chest','spine','neck')]); fr=z>-.010
    r=np.where(tor&fr&(y>1.27),np.where(x>-.01,2,1),r); r=np.where(tor&~fr&(y>1.27),3,r); r=np.where(tor&(y<=1.27),np.where(fr,4,5),r); hp=(b==BI['hips'])|((np.isin(b,[BI['thighL'],BI['thighR']]))&(y>.900)); r=np.where(hp&(y>1.10),np.where(fr,4,5),r); r=np.where(hp&(y<=1.10),np.where(fr,6,7),r)
    for n,i in (('arm',8),('fore',10),('hand',12),('thigh',14),('shin',16),('foot',16)):
        for s,o in (('L',0),('R',1)): k=(b==BI[n+s])&~(hp&(n=='thigh')); r=np.where(k,i+o,r)
    return np.where(tl,6,r)
for i,(k,*_) in enumerate(PARTS):
    v,n,uv,f,o=U[i]; w=weights(i); si,sw=top4(w)
    if i==3: P.add(k,v,n,uv,f,si,sw); continue
    rg=region(v[f].mean(1).astype('f4'),w[f].sum(1).argmax(1),(lambda q:tail(q,PARTS[0][1].field(q)[1]))(v[f].mean(1).astype('f4'))) if i==0 else np.zeros(len(f),int)
    if i==0:                                                                    # 去掉零碎：每个三角形听邻居的
        from collections import Counter
        e={}; [e.setdefault((min(a,b),max(a,b)),[]).append(t) for t,g in enumerate(o[f]) for a,b in ((g[0],g[1]),(g[1],g[2]),(g[2],g[0]))]; nb=[[] for _ in f]; [ (nb[x[0]].append(x[1]),nb[x[1]].append(x[0])) for x in e.values() if len(x)==2]
        for _ in range(4): rg=np.array([ (lambda C: C[0][0] if C[0][1]>=2 and C[0][0]!=rg[t] and sum(rg[y]==rg[t] for y in nb[t])<=1 else rg[t])(Counter(rg[y] for y in nb[t]).most_common(1)) if nb[t] else rg[t] for t in range(len(f))])
    key=f.ravel().astype('i8')*32+np.repeat(rg,3); u,first,inv=np.unique(key,return_index=True,return_inverse=True); vi=f.ravel()[first]; vr=np.repeat(rg,3)[first]; ff=inv.reshape(f.shape).astype('i4')
    ps_=np.unique(np.round(v*1e5).astype('i8'),axis=0,return_inverse=True)[1].ravel(); at={}
    for a,r in zip(ps_[vi],vr): at.setdefault(int(a),set()).add(int(r))
    bd=np.zeros(len(vi)); ne=np.zeros(len(vi))
    for j,(a,r) in enumerate(zip(ps_[vi],vr)):
        q=at[int(a)]-{int(r)}
        if q: bd[j]=1; ne[j]=min(q)
    P.add(k,v[vi],n[vi],uv[vi],ff,si[vi],sw[vi],col=np.stack([vr/255,bd,ne/255,np.ones(len(vi))],1)); say(k,'顶点',len(v),'→',len(vi),'三角',len(ff),'分块',np.bincount(rg).tolist())
P.j['_bronze']=dict(joints=joints(),grip=[round(float(x),4) for x in GRIP-W],ef=[round(float(x),4) for x in Ef],regions=20); P.save('build/bronze'); say('完成')
