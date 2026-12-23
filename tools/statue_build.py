"""金刚像：低模、展 UV、烘焙、上色、切块。python statue_build.py body|head"""
import sys,time; sys.path.insert(0,'tools')
from statue_shape import *; from pack import *; from frac import *
KIND=sys.argv[1]; RES=2048; t0=time.time(); say=lambda *a: print(f'{KIND} {time.time()-t0:5.1f}s',*a,flush=True); ps=parts(); ps['slab']=(slab(),V(-1.1,-1.1,-.7),V(1.1,1.1,.3),900)
K=dict(body=['torso','ribbon','pelvis','flap','upper','fore','fist','palm','thigh','shin','foot','core','slab'],head=['headA','headB','club','slab'])[KIND]; SC=dict(ribbon=.62,core=.7,club=.8,slab=.75,torso=1.0,palm=1.1,fist=1.1,headA=1.25,headB=1.25,flap=.95)
NC=dict(torso=16,ribbon=9,pelvis=12,flap=3,upper=6,fore=5,fist=5,palm=5,thigh=6,shin=5,foot=5,core=2,headA=15,headB=15,club=6)
low=[]
for k in K:
    s,lo,hi,n=ps[k]; st=max(hi-lo)/(230 if k in('headA','headB','ribbon') else 170); v,f=s.mesh(lo,hi,st); v,f=biggest(v,f)
    if k=='slab': g=np.linspace(-.82,.82,9); X,Y=np.meshgrid(g,g,indexing='ij'); v=np.stack([X.ravel(),Y.ravel(),X.ravel()*0-.03],1).astype('f4'); a=(np.arange(8)[:,None]*9+np.arange(8)).ravel(); f=np.vstack([np.stack([a,a+9,a+10],1),np.stack([a,a+10,a+1],1)]).astype('i4'); low.append((v,f)); continue
    low.append(simplify(v,f,n))
say('低模',sum(len(f) for v,f in low)); U,info=unwrap(low,RES,pad=5,scale=[SC.get(k,.9) for k in K]); say('展开',info)
m=Maps(RES)
for i,k in enumerate(K): m.bake(ps[k][0],*U[i][:4],i,reach=.22 if k=='slab' else .05,eps=.006,aor=.42)
say('烘焙',(m.hit>0).mean()); I=np.nonzero(m.hit)[0]; p=m.pos[I]; mt=m.mat[I]; pt=m.part[I]; is_=lambda *q: np.isin(pt,[K.index(x) for x in q if x in K]); off=(pt*13.7).astype('f4')[:,None]; mm={k:(mt==globals()[k]) for k in('FLESH','CLOTHM','GOLD','HAIR','EYE','TEETH','INNER','WOOD','MOUTH','TRIM','BRONZE')}
def net(q,f,w=.12): w_=np.stack([fbm(q+7*k,f*.7,3) for k in range(3)],1)*w; a,b,c=worley(q+w_,f); return b-a,c
ao=m.ao[I]; cv=m.cv[I]; big,idb=net(p+off,1.05,.30); order=ss(.0,1,.30+.70*idb)*1.0; hd=is_('headA','headB')
fl=fbm(p+off,.95,5,.55)+.35*fbm(p+off,4.5,3)+ss(.05,.5,cv)*.22-.18*(1-ao); flake=ss(.30,.36,fl)*(mm['FLESH']|mm['CLOTHM']|mm['TRIM']|mm['HAIR']); deep=ss(.52,.60,fl)*flake; gw=.85*ss(.26,.46,fbm(p+off,2.6,5,.6)+.25*ss(.0,.6,cv))
eo=V(0,.80,.10)+V(.176,.085,.405)*1.22; eq=p.copy(); eq[:,0]=np.abs(eq[:,0]); eq=eq-eo; eq/=np.linalg.norm(eq,axis=1,keepdims=True)+1e-9; ea=np.arccos(np.clip(eq@nz(V(-.16,-.10,1)),-1,1))
def H(q,ix):
    c1,_=net(q+off,1.05,.30); c2,_=net(q+off,5.5,.05); c3,_=net(q+off,15,.02); h=-.016*(1-ss(0,.035,c1))*(order>.72)-.0045*(1-ss(0,.05,c2))-.0018*(1-ss(0,.09,c3)); fq=fbm(q+off,.95,5,.55)+.35*fbm(q+off,4.5,3); h=h-(.006*ss(.28,.38,fq+(fl-fbm0))+.012*ss(.50,.62,fq+(fl-fbm0)))*(mm['FLESH']|mm['CLOTHM']|mm['TRIM']|mm['HAIR']); h=h+.0035*fbm(q+off,9,4)+.0012*fbm(q+off,42,2)
    if KIND=='head': a=np.arctan2(q[:,0],q[:,2]+.1); h=h+np.where(mm['HAIR'],.0065*np.sin(np.where(q[:,1]>1.0,a*46,q[:,1]*52+q[:,0]*46)+2.2*fbm(q,2.5,2)),0)
    y=q*np.array([5,.5,5],'f4'); return np.where(mm['WOOD'],.010*fbm(y,2.2,4),np.where(mm['INNER'],.020*fbm(q,3.5,5,.6)+.006*np.abs(fbm(q*np.array([1,3,1],'f4'),14,2)),h)).astype('f4')
fbm0=fbm(p+off,.95,5,.55)+.35*fbm(p+off,4.5,3); bump(m,H,.006,I); say('细节')
for i,k in enumerate(K): tang(m,*U[i][:4],i)
n1=fbm(p+off,.8,4); n2=fbm(p+off,3.1,4); n3=fbm(p+off,14,3); drip=fbm((p+off)*np.array([1,.10,1],'f4'),5.5,3); T1=lambda c: np.tile(hexc(c),(len(p),1)); th=np.arctan2(p[:,0],p[:,2]+1e-6)
def scales(u,v,w,h):
    out=np.ones(len(u))*1.0; done=np.zeros(len(u),bool); r0=np.floor(v/h)
    for k in (0,1,2):
        r=r0-1+k; o=.5*(np.mod(r,2)); cx=(np.floor(u/w-o)+.5+o)*w; d=np.hypot((u-cx)/(w*.5),(v-r*h)/(h*1.9))/1.12; hit=(d<1)&~done; out[hit]=d[hit]; done|=hit
    return out
def cloth(c0,c1,line):
    u=np.where(is_('flap','ribbon') if KIND=='body' else False,p[:,0],th*1.15); d=scales(u,p[:,1],.30,.17); c=mix(T1(c0),hexc(c1),ss(.35,.6,d)*.75); c=mix(c,hexc(line),(ss(.80,.84,d)-ss(.93,.97,d))*.85+(ss(.44,.47,d)-ss(.52,.55,d))*.5); return c
def paint(flesh,flesh2,c0,c1,line,trim,trim2,hair):
    c=mix(T1(flesh),hexc(flesh2),ss(-.35,.45,n1+.4*n2)); c=mix(c,hexc(flesh2)*.45,(1-ss(.35,.85,ao))*.8); cl=cloth(c0,c1,line); tr=mix(T1(trim),hexc(trim2),ss(.2,.6,np.sin((th*9+p[:,1]*7)))*.6); hr=mix(T1(hair),hexc('#0f0c0d'),ss(0,.5,n2))
    c=np.where(mm['CLOTHM'][:,None],cl,np.where(mm['TRIM'][:,None],tr,np.where(mm['HAIR'][:,None],hr,c))); c=mix(c,hexc('#a89878')*(1+.25*n3[:,None]),flake*.95); c=mix(c,hexc('#6d4c34')*(1+.4*n3[:,None]),deep)
    gd=mix(T1('#d29a3c'),hexc('#f0c46a'),ss(-.2,.5,n2)); gd=mix(gd,hexc('#4a1c12'),gw*.95); bz=mix(T1('#7a5a2c'),hexc('#2f5a4a'),ss(.05,.45,n2+.3*(1-ao))*.8); c=np.where(mm['GOLD'][:,None],gd,np.where(mm['BRONZE'][:,None],bz,c))
    c=np.where(mm['INNER'][:,None],mix(T1('#6b4a30'),hexc('#a5834f'),ss(.12,.5,fbm(p*np.array([1,3,1],'f4'),11,3))*.8)*(1+.3*n3[:,None]),c); c=np.where(mm['WOOD'][:,None],mix(T1('#5a3e26'),hexc('#2a1a10'),ss(-.1,.5,fbm(p*np.array([5,.5,5],'f4'),2.2,4))),c); c=np.where(mm['MOUTH'][:,None],T1('#3c0b08'),c); c=np.where(mm['TEETH'][:,None],mix(T1('#cdbb90'),hexc('#7b6236'),ss(-.1,.5,n2)),c)
    e=mm['EYE']
    if e.any():
        a=ea; w=mix(T1('#d8cdb0'),hexc('#9a7a4a'),ss(-.1,.5,n2)*.6); w=mix(w,hexc('#7a1c10'),ss(.62,1.0,a)*.7); w=mix(w,hexc('#c98a2c'),1-ss(.50,.54,a)); w=mix(w,hexc('#0c0808'),1-ss(.32,.36,a)); c=np.where(e[:,None],w,c)
    c=mix(c,hexc('#15100d'),(1-ss(0,.05,net(p+off,5.5,.05)[0]))*.55*(1-mm['EYE'])); c=mix(c,hexc('#15100d'),(1-ss(0,.03,big))*(order>.72)*.85); c=c*(.42+.58*ss(.15,.95,ao))[:,None]; c=mix(c,hexc('#2b241d'),ss(.05,.5,drip+.25*(1-ao))*.5*(1-mm['EYE'])); return np.clip(c,0,1)
g=mm['GOLD']; metal=np.where(g,1-gw,np.where(mm['BRONZE'],.85,0)); ro=np.where(g,.34+.35*gw+.15*n2,np.where(mm['BRONZE'],.45+.2*n2,np.where(mm['FLESH']|mm['CLOTHM']|mm['TRIM'],.52+.33*flake+.15*n2,np.where(mm['EYE'],.18,np.where(mm['TEETH'],.35,.88)))))
cr=(1-ss(.0,.045,big))*(1.02-.80*idb); cr=np.where(mm['EYE'],np.where(ea<.34,.93,np.where(ea<.56,1.0,.45*ss(.9,.6,ea))),cr); cr=np.where(mm['INNER'],np.maximum(cr,.92*ss(.25,.45,fbm(p+off,2.2,3)+.2)*.9),cr); cr=np.where(mm['TEETH'],0,cr); cr=np.where(mm['MOUTH'],np.where(is_('headB'),.95*ss(.62,.18,p[:,2]),.25),cr)
full=lambda x: (lambda a:(a.__setitem__(I,x),a)[1])(np.zeros((RES*RES,)+np.shape(x)[1:],'f4'))
A=dict(flesh='#2c6c66',flesh2='#4f978a',c0='#7d1f16',c1='#a83a22',line='#d6a24a',trim='#1f4470',trim2='#c79a48',hair='#1d1a20'); B=dict(flesh='#98301c',flesh2='#c0563a',c0='#17474a',c1='#2b6a62',line='#d6a24a',trim='#b98a3c',trim2='#6a1a14',hair='#2a1410')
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
