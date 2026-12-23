"""金刚像：低模、展 UV、烘焙、上色、切块。python statue_build.py body|head"""
import sys,time; sys.path.insert(0,'tools')
from statue_shape import *; from pack import *; from frac import *
KIND=sys.argv[1]; RES=2048; t0=time.time(); say=lambda *a: print(f'{KIND} {time.time()-t0:5.1f}s',*a,flush=True); ps=parts(); ps['slab']=(slab(),V(-1.1,-1.1,-.7),V(1.1,1.1,.3),900)
K=dict(body=['torso','ribbon','pelvis','flap','upper','fore','fist','palm','thigh','shin','foot','core','post','slab'],head=['headA','headB','club','slab'])[KIND]; SC=dict(ribbon=.55,core=.6,post=.6,club=.8,slab=.75,torso=.98,pelvis=.92,thigh=1.0,shin=1.12,foot=1.15,palm=1.1,fist=1.1,headA=1.25,headB=1.25,flap=1.05)
NC=dict(torso=16,ribbon=9,pelvis=12,flap=3,upper=6,fore=5,fist=5,palm=5,thigh=6,shin=5,foot=5,core=2,post=3,headA=15,headB=15,club=6)
low=[]
for k in K:
    s,lo,hi,n=ps[k]; st=max(hi-lo)/dict(headA=250,headB=250,ribbon=330,flap=300,torso=250,pelvis=240).get(k,190); v,f=s.mesh(lo,hi,st); v,f=biggest(v,f)
    if k=='slab': g=np.linspace(-.82,.82,9); X,Y=np.meshgrid(g,g,indexing='ij'); v=np.stack([X.ravel(),Y.ravel(),X.ravel()*0-.03],1).astype('f4'); a=(np.arange(8)[:,None]*9+np.arange(8)).ravel(); f=np.vstack([np.stack([a,a+9,a+10],1),np.stack([a,a+10,a+1],1)]).astype('i4'); low.append((v,f)); continue
    low.append(simplify(v,f,n))
say('低模',sum(len(f) for v,f in low)); U,info=unwrap(low,RES,pad=5,scale=[SC.get(k,.9) for k in K]); say('展开',info)
m=Maps(RES)
for i,k in enumerate(K): m.bake(ps[k][0],*U[i][:4],i,reach=.22 if k=='slab' else .07,eps=.006,aor=.42)
say('烘焙',(m.hit>0).mean()); I=np.nonzero(m.hit)[0]; p=m.pos[I]; mt=m.mat[I]; pt=m.part[I]; is_=lambda *q: np.isin(pt,[K.index(x) for x in q if x in K]); off=(pt*13.7).astype('f4')[:,None]; mm={k:(mt==globals()[k]) for k in('FLESH','CLOTHM','GOLD','HAIR','EYE','TEETH','INNER','WOOD','MOUTH','TRIM','BRONZE','SCALE')}
def net(q,f,w=.12): w_=np.stack([fbm(q+7*k,f*.7,3) for k in range(3)],1)*w; a,b,c=worley(q+w_,f); return b-a,c
ao=m.ao[I]; cv=m.cv[I]; big,idb=net(p+off,1.05,.30); order=.30+.70*ss(0,1,idb); hd=is_('headA','headB'); PT=mm['FLESH']|mm['CLOTHM']|mm['TRIM']|mm['HAIR']|mm['SCALE']
# 掉漆：小块、成片地聚在一起，边上露一圈白粉底，深处见泥
def FL(q): q=q+off; return .55*fbm(q,2.4,4,.55)+.55*fbm(q,11,4,.6)+.14*fbm(q,37,2)+.55*fbm(q,.6,3)
fc=(ss(.05,.5,cv)*.20-.16*(1-ao)).astype('f4'); fl=FL(p)+fc; f0,f1,f2=np.quantile(fl[PT],[.835,.880,.968]); flake=ss(f0,f0+.030,fl)*PT; deep=ss(f1,f1+.035,fl)*PT; pit=ss(f2,f2+.05,fl)*PT; gw=.85*ss(.30,.50,fbm(p+off,5.5,5,.62)+.25*ss(.0,.6,cv)+.25*fbm(p+off,1.1,2))
eo=V(0,.80,.10)+V(.176,.085,.405)*1.22; eq=p.copy(); eq[:,0]=np.abs(eq[:,0]); eq=eq-eo; eq/=np.linalg.norm(eq,axis=1,keepdims=True)+1e-9; ea=np.arccos(np.clip(eq@nz(V(-.16,-.10,1)),-1,1))
def line(d,w): return 1-ss(w*.55,w,np.abs(d))
def roundel(u,v,w,h,R):
    """团花：外圈、六瓣、花心；花与花之间一朵小四瓣。返回 (描金线, 圈里离边多远)"""
    r=np.floor(v/h); o=.5*np.mod(r,2); du=u-(np.floor(u/w-o)+.5+o)*w; dv=v-(r+.5)*h; d=np.hypot(du,dv); a=np.arctan2(dv,du); t=.0125
    g=line(d-R,t)+line(d-R*(.62+.20*np.cos(6*a)),t)*(d<R)+line(d-R*.22,t)*(d<R)+line(d-R*1.22-.012*np.cos(12*a),t*.8)
    r2=np.floor(v/h+.5); o2=.5*np.mod(r2+1,2); e=u-(np.floor(u/w-o2)+.5+o2)*w; f=v-r2*h; d2=np.hypot(e,f); b=np.arctan2(f,e); g=g+line(d2-R*.34*(.6+.4*np.cos(4*b)),t)*(d2<R*.5); return np.clip(g,0,1),np.clip(1-d/R,0,1)
def pat(q):
    """布料上的花，按部件铺开"""
    th=np.arctan2(q[:,0],q[:,2]+1e-6); y=q[:,1]; g=np.zeros(len(q),'f4'); d=np.zeros(len(q),'f4')
    for k,f in dict(pelvis=lambda i:(th[i]*1.15,y[i],.56,.47,.165),thigh=lambda i:(th[i]*.62,y[i],.50,.44,.150),ribbon=lambda i:(np.arctan2(q[i,0],y[i]-1.8)*2.45,q[i,2]+.4*0,.46,.60,.130),torso=lambda i:(q[i,0]*.62-y[i]*.78,(q[i,0]*.78+y[i]*.62)-.5704,.40,.9,.135)).items():
        i=np.nonzero(is_(k)&mm['CLOTHM'])[0]
        if len(i): u,v,w,h,R=f(i); v=v+h/2 if k in('torso','ribbon') else v; g[i],d[i]=roundel(u,v,w,h,R)
    i=np.nonzero(mm['TRIM'])[0]; s_=(q[i,0]*1.0+y[i]*.9+q[i,2]*.8); g[i]=line(np.abs(np.mod(s_,.17)-.085)-.034,.014); return g,d
def scl(q):
    """甲片：返回 (离片心多远, 片上从上到下)"""
    x,y=q[:,0],q[:,1]; best=np.full(len(q),-9.,'f4'); D=np.ones(len(q),'f4'); T_=np.zeros(len(q),'f4'); r0=np.round((-.20-y)/.110)
    for a in (-1,0,1):
        r=r0+a; yc=-.20-.110*r; w=.092*(1+.13*(-yc/2.35)); o=.5*np.mod(r,2); j=np.round(x/w-o)
        for b in (-1,0,1): xc=(j+b+o)*w; e=((x-xc)/.056)**2+((y-yc)/.090)**2; z=np.where(e<1.05,.020*np.sqrt(np.clip(1-e,0,1))-(y-yc)*.23,-9); h=z>best; best[h]=z[h]; D[h]=np.sqrt(e[h]); T_[h]=((yc-y)/.09)[h]
    return D,T_
def H(q,ix):
    c1,_=net(q+off,1.05,.30); c2,_=net(q+off,5.5,.05); c3,_=net(q+off,17,.02); run=ss(-.12,.20,fbm(q+off,1.7,2)); h=-.013*(1-ss(0,.016,c1))*(order>.66)*run-.0030*(1-ss(0,.032,c2))*ss(-.05,.25,fbm(q+off,2.1,2)+.1)-.0013*(1-ss(0,.08,c3))*ss(f0-.45,f0,fl)
    fq=FL(q)+fc; h=h-(.0042*ss(f0,f0+.030,fq)+.0050*ss(f1,f1+.035,fq)+.010*ss(f2,f2+.05,fq))*PT; h=h+.0028*fbm(q+off,9,4)+.0011*fbm(q+off,42,2)
    if KIND=='head': a=np.arctan2(q[:,0],q[:,2]+.1); h=h+np.where(mm['HAIR'],.0065*np.sin(np.where(q[:,1]>1.0,a*46,q[:,1]*52+q[:,0]*46)+2.2*fbm(q,2.5,2)),0)
    else: g_,_=pat(q); h=h+.0048*g_*(1-flake)
    y=q*np.array([5,.5,5],'f4'); return np.where(mm['WOOD'],.010*fbm(y,2.2,4),np.where(mm['INNER'],.020*fbm(q,3.5,5,.6)+.006*np.abs(fbm(q*np.array([1,3,1],'f4'),14,2)),h)).astype('f4')
bump(m,H,.006,I); say('细节')
for i,k in enumerate(K): tang(m,*U[i][:4],i)
n1=fbm(p+off,.8,4); n2=fbm(p+off,3.1,4); n3=fbm(p+off,14,3); n4=fbm(p+off,30,3); drip=fbm((p+off)*np.array([1,.10,1],'f4'),5.5,3); T1=lambda c: np.tile(hexc(c),(len(p),1)); th=np.arctan2(p[:,0],p[:,2]+1e-6)
GL,GD=pat(p) if KIND=='body' else (np.zeros(len(p),'f4'),np.zeros(len(p),'f4')); SD,ST=scl(p); rim=ss(.74,.84,SD)*mm['SCALE']; wear=ss(-.30,.25,n2+.5*n4)
GL=np.where(mm['SCALE'],rim,np.where(mm['CLOTHM']|mm['TRIM'],GL,0))*(1-flake)*(.35+.65*wear)
hi=ss(.02,.45,cv); lowr=(1-ss(.30,.90,ao))
def paint(flesh,flesh2,flesh3,c0,c1,line_,trim,trim2,hair,s0,s1):
    c=mix(T1(flesh),hexc(flesh2),ss(-.35,.45,n1+.4*n2)); c=mix(c,hexc(flesh3),hi*.55); c=mix(c,hexc(flesh)*.32,lowr*.85); c=c*(1+.10*n3+.08*n4)[:,None]
    cl=mix(T1(c0),hexc(c1),ss(-.3,.5,n1+.3*n2)*.55); cl=mix(cl,hexc(c1),ss(0,.35,GD)*.60); cl=mix(cl,hexc(c0)*.30,ss(.55,.80,GD)*.8); cl=mix(cl,hexc(c0)*.35,lowr*.7); cl=mix(cl,hexc(c1)*1.15,hi*.35)
    sc=mix(T1(s0),hexc(s1),ss(-.9,.9,ST)); sc=mix(sc,hexc(s0)*.25,ss(-.35,-1.0,ST)*.8); tr=mix(T1(trim),hexc(trim)*.45,lowr*.7); hr=mix(T1(hair),hexc('#0f0c0d'),ss(0,.5,n2)); hr=mix(hr,hexc(hair)*1.9,hi*.4)
    c=np.where(mm['CLOTHM'][:,None],cl,np.where(mm['TRIM'][:,None],tr,np.where(mm['HAIR'][:,None],hr,np.where(mm['SCALE'][:,None],sc,c)))); c=mix(c,hexc(line_),GL)
    c=mix(c,hexc('#b7a88a')*(1+.22*n4[:,None]),flake*.95); c=mix(c,hexc('#7d5c40')*(1+.40*n3[:,None]),deep*.95); c=mix(c,hexc('#4a3222')*(1+.4*n3[:,None]),pit)
    gd=mix(T1('#c98f35'),hexc('#f2c86e'),ss(-.2,.5,n2+.6*hi)); gd=mix(gd,hexc('#4a1c12'),gw*.95); gd=mix(gd,hexc('#2a140c'),lowr*.75); bz=mix(T1('#5f8f78') if KIND=='body' else T1('#7a5a2c'),hexc('#1f4c42'),ss(.05,.45,n2+.3*(1-ao))*.8); c=np.where(mm['GOLD'][:,None],gd,np.where(mm['BRONZE'][:,None],bz,c))
    c=np.where(mm['INNER'][:,None],mix(T1('#6b4a30'),hexc('#a5834f'),ss(.12,.5,fbm(p*np.array([1,3,1],'f4'),11,3))*.8)*(1+.3*n3[:,None]),c); c=np.where(mm['WOOD'][:,None],mix(T1('#5a3e26'),hexc('#2a1a10'),ss(-.1,.5,fbm(p*np.array([5,.5,5],'f4'),2.2,4))),c); c=np.where(mm['MOUTH'][:,None],T1('#3c0b08'),c); c=np.where(mm['TEETH'][:,None],mix(T1('#cdbb90'),hexc('#7b6236'),ss(-.1,.5,n2)),c)
    e=mm['EYE']
    if e.any():
        a=ea; w=mix(T1('#d8cdb0'),hexc('#9a7a4a'),ss(-.1,.5,n2)*.6); w=mix(w,hexc('#7a1c10'),ss(.62,1.0,a)*.7); w=mix(w,hexc('#c98a2c'),1-ss(.50,.54,a)); w=mix(w,hexc('#0c0808'),1-ss(.32,.36,a)); c=np.where(e[:,None],w,c)
    run=ss(-.12,.20,fbm(p+off,1.7,2)); c=mix(c,hexc('#1a130f'),(1-ss(0,.032,net(p+off,5.5,.05)[0]))*.50*ss(-.05,.25,fbm(p+off,2.1,2)+.1)*(1-mm['EYE'])); c=mix(c,hexc('#120d0b'),(1-ss(0,.016,big))*(order>.66)*run*.9); c=c*(.40+.60*ss(.15,.95,ao))[:,None]; c=mix(c,hexc('#2b241d'),ss(.05,.5,drip+.25*(1-ao))*.42*(1-mm['EYE'])); return np.clip(c,0,1)
g=mm['GOLD']; metal=np.where(g,1-gw,np.where(mm['BRONZE'],.25 if KIND=='body' else .85,GL*.92)); ro=np.where(g,.34+.35*gw+.15*n2,np.where(mm['BRONZE'],(.22 if KIND=='body' else .45)+.2*n2,np.where(PT&~mm['HAIR'],np.clip(.56+.34*flake+.15*n2-.20*GL-.10*hi*mm['FLESH'],.2,.95),np.where(mm['EYE'],.18,np.where(mm['TEETH'],.35,.88)))))
mid,idm=net(p+off,2.7,.14); cr=np.maximum((1-ss(.0,.030,big))*(1.02-.80*idb),(1-ss(.0,.050,mid))*(.62-.50*idm)); cr=np.where(mm['EYE'],np.where(ea<.34,.93,np.where(ea<.56,1.0,.45*ss(.9,.6,ea))),cr); cr=np.where(mm['INNER'],np.where(is_('core','post'),.80*(1-ss(.0,.085,np.abs(fbm(p+off,3.0,3))))*ss(-.15,.2,fbm(p+off,1.6,2)),np.maximum(cr,.92*ss(.25,.45,fbm(p+off,2.2,3)+.2)*.9)),cr); cr=np.where(mm['TEETH'],0,cr); cr=np.where(mm['MOUTH'],np.where(is_('headB'),.95*ss(.62,.18,p[:,2]),.25),cr)
full=lambda x: (lambda a:(a.__setitem__(I,x),a)[1])(np.zeros((RES*RES,)+np.shape(x)[1:],'f4'))
A=dict(flesh='#2f746d',flesh2='#4fa092',flesh3='#93cdb9',c0='#97261a',c1='#d95c36',line_='#e0ad52',trim='#1b3f74',trim2='#c79a48',hair='#1d1a20',s0='#8a2012',s1='#e06030'); B=dict(flesh='#8e2a18',flesh2='#bb4c30',flesh3='#dd8a66',c0='#12454a',c1='#2f7d72',line_='#e0ad52',trim='#8a3414',trim2='#6a1a14',hair='#2a1410',s0='#0f4750',s1='#3f9c88')
if KIND=='body':
    for n_,q in (('a',A),('b',B)): savewebp(f'build/statue_c{n_}.webp',srgb(out(m,full(paint(**q).astype('f4')))),86)
else:
    a_,b_=paint(**A),paint(**B); savewebp('build/head_c.webp',srgb(out(m,full(np.where(is_('headB')[:,None],b_,a_).astype('f4')))),88)
nm=out(m,m.nts)*.5+.5; nm[...,2]=out(m,full(cr.astype('f4')))[...,0]; N_=dict(body='statue',head='head')[KIND]; savewebp(f'build/{N_}_n.webp',nm,90); savewebp(f'build/{N_}_o.webp',out(m,np.stack([full(ao),full(np.clip(ro,0,1).astype('f4')),full(metal.astype('f4'))],1),RES//2),88); say('存图')
P=Pack(); si=K.index('slab'); su=U[si][2]; sv=U[si][0]; X=np.hstack([sv[:,:2],np.ones((len(sv),1))]); co,_,_,_=np.linalg.lstsq(X,su,rcond=None); L_=.80; uvat=lambda q: np.hstack([q,np.ones((len(q),1))])@co
class Rect:                                                                  # 断面 0..1 -> 泥板所在的图集位置（可能转过 90 度）
    pass
ch={}
for i,k in enumerate(K):
    if k=='slab': continue
    v,n,uv,f,o=U[i]; P.add(k,v,n,uv,f); sc=ps[k][0]
    try: C=fracture(v,n,uv,f,o,NC[k],(np.zeros(2),np.ones(2)),seed=11+i,inside=lambda q: sc.field(q)[0])
    except Exception as e: say('切不开',k,e); continue
    ch[k]=[]
    for j,c in enumerate(C):
        w=c['uv']; cap=c.get('cap'); nm_=f'{k}#{j}'; nout=c['nout'] if 'nout' in c else None; q=w[nout:]; w=w.copy(); w[nout:]=uvat((q*2-1)*L_); P.add(nm_,c['v'],c['n'],w,c['f']); ch[k].append(dict(c=[round(float(x),4) for x in c['c']],h=[round(float(x),3) for x in c['h'].ravel()],v=round(c['vol'],4)))
P.j['_chunks']=ch; P.j['_joints']={k:[round(float(x),4) for x in v] for k,v in J.items()}; P.save(f'build/{N_}'); say('完成',{k:len(v) for k,v in ch.items()})
