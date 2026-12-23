"""道具 / 人物图集：python atlas_build.py props|props2|people"""
import sys,time; sys.path.insert(0,'tools')
from pack import *; from frac import *
KIND=sys.argv[1]; RES=int(sys.argv[2]) if len(sys.argv)>2 else 2048; t0=time.time(); say=lambda *a: print(f'{KIND} {time.time()-t0:5.1f}s',*a,flush=True)
import props_shape as PS, people_shape as PP
PROP=KIND.startswith('props')
if KIND=='props2': import props2_shape as PS
mod=PS if PROP else PP; ps=(PS.props if PROP else PP.people)()
SC=dict(pedestal=.42,redlamp=.7,stele=.62,pillar=.9,lion=1.15,lantern=.9,hat=1.6,bundle=1.9,burner=.9,girl=2.7,sleeper=1.6,monk=1.0,mad=1.6,litter=.5)
if KIND=='props2': SC=dict(muyu=1.5,zhutai=1.5,jingkuang=1.05,bingqi=1.15,dagu=1.0,putuan=.9,mantou=6.,gongpin=1.5,changming=1.4,denglun=1.15,chui=1.3,burner=.75)
NC=dict(lion=9,lantern=9,bell=7,pillar=9,pedestal=0,stele=9) if KIND!='props2' else dict(muyu=10,bingqi=8,dagu=8)
if PROP: s=Sculpt(); s.box((0,0,-.25),(.95,.95,.25),.01,mat=PS.INNER,rgh=.09); ps['slab']=(s,None,None,0)
K=list(ps); low=[]; dens={}
for k in K:
    s,lo,hi,n=ps[k]
    if k=='slab': g=np.linspace(-.82,.82,9); X,Y=np.meshgrid(g,g,indexing='ij'); v=np.stack([X.ravel(),Y.ravel(),X.ravel()*0-.03],1).astype('f4'); a=(np.arange(8)[:,None]*9+np.arange(8)).ravel(); low.append((v,np.vstack([np.stack([a,a+9,a+10],1),np.stack([a,a+10,a+1],1)]).astype('i4'))); continue
    st=max(hi-lo)/230; v,f=s.mesh(lo,hi,st); v,f=biggest(v,f,minf=60); low.append(simplify(v,f,n)); dens[k]=(v,f)
say('低模',sum(len(f) for v,f in low)); U,info=unwrap(low,RES,pad=4,scale=[SC.get(k,.9) for k in K]); say('展开',info); m=Maps(RES); big=lambda k: max(ps[k][2]-ps[k][1]) if ps[k][1] is not None else 2.
for i,k in enumerate(K): B_=big(k); m.bake(ps[k][0],*U[i][:4],i,reach=.2 if k=='slab' else .008*B_**.5+.01,eps=.0016*B_**.7,aor=.10*B_**.6)
say('烘焙',(m.hit>0).mean()); I=np.nonzero(m.hit)[0]; p=m.pos[I]; mt=m.mat[I]; pt=m.part[I]; off=(pt*7.3).astype('f4')[:,None]; ao=m.ao[I]; cv=m.cv[I]; Q=p+off; S1=lambda *a: np.array(a,'f4')
def mm(n): return mt==getattr(mod,n) if hasattr(mod,n) else np.zeros(len(mt),bool)
TB=lambda q,f: np.sin(q[:,1]*f)*np.cos((q[:,0]*.8+q[:,2]*.6)*f)
if PROP:
    stone=mm('STONE')|mm('DARK')&False; br=mm('BRONZE'); gd=mm('GOLD')
    def H(q,ix):
        o=q+off; h=.0045*fbm(o,7,5,.6)+.0016*fbm(o,60,3); w=worley(o,38)[0]; h=np.where(stone,h-.0016*ss(.45,.1,w)-.006*ss(.22,.5,fbm(o,3.3,4)),h); h=np.where(br,.0009*fbm(o,30,4)+.0022*ss(.1,.4,fbm(o,9,3)),h)
        r=np.hypot(q[:,0],q[:,2]); a=np.arctan2(q[:,0],q[:,2]); st=.0016*np.sin(a*np.round(r*260/7)*7*.35)*np.sin(r*330)+.0009*fbm(o,120,2); h=np.where(mm('STRAW'),st,h); h=np.where(mm('CLOTHM'),.003*fbm(o*S1(1,.5,1),14,3)+.0004*TB(q,2400),h); h=np.where(mm('RED'),.0016*np.sin((q[:,0]+q[:,1]*1.3+q[:,2])*900),h); h=np.where(mm('PAPER'),.0006*fbm(o,40,3),h); h=np.where(mm('LACQ'),.0010*fbm(o,14,3)-.0016*ss(.20,.42,fbm(o,7,4)),h); h=np.where(mm('WOOD'),.0009*fbm(o*S1(1,.08,1),70,3),h); h=np.where(mm('WAX'),.0006*fbm(o,60,2),h); h=np.where(mm('HIDE'),.0006*fbm(o,22,4),h); h=np.where(mm('BREAD'),.0007*fbm(o,55,4),h); h=np.where(mm('IRON'),.0005*fbm(o,60,4),h); return np.where(mm('INNER'),.016*fbm(o,4,5,.62)+.004*np.abs(fbm(o,17,3)),h).astype('f4')
else:
    def H(q,ix):
        o=q+off; fold=.004*fbm(o*S1(1,.35,1),13,3)+.0004*TB(q,2200); h=np.where(mm('ROBE')|mm('RAG')|mm('COAT')|mm('PANTS')|mm('QUILT'),fold,.0004*fbm(o,60,3)); h=np.where(mm('HAIRP'),.0011*np.sin((q[:,0]*1.0+np.arctan2(q[:,0],q[:,2]-.02)*.12)*900+2*fbm(o,9,2)),h); h=np.where(mm('STRAW'),.0012*np.sin(np.hypot(q[:,0],q[:,2])*420)*np.sin(np.arctan2(q[:,0],q[:,2])*70),h); h=np.where(mm('RAG'),h+.006*fbm(o,9,3),h); return h.astype('f4')
bump(m,H,.0016 if KIND=='people' else .003,I)
for i,k in enumerate(K): tang(m,*U[i][:4],i)
n1=fbm(Q,1.6,4); n2=fbm(Q,6.5,4); n3=fbm(Q,30,3); T1=lambda c: np.tile(hexc(c),(len(p),1)); drip=fbm(Q*S1(1,.12,1),9,3)
def put(c,k,v): return np.where(k[:,None],v,c)
def two(a,b,t): return mix(T1(a),hexc(b),t)
if PROP:
    c=two('#6d6c68','#8e8b82',ss(-.35,.4,n1+.5*n2)); c=mix(c,hexc('#4b4f45'),ss(.05,.5,n2+.5*(1-ao))*.6); c=mix(c,hexc('#a7a294'),ss(.2,.8,cv)*.35); c=mix(c,hexc('#2d2c2a'),ss(.0,.5,drip)*.4)
    b=two('#6b5230','#8f7040',ss(-.2,.4,n1)); b=mix(b,hexc('#3f6f5e'),ss(.0,.35,n2+.55*(1-ao)-.1)*.75); b=mix(b,hexc('#c79a52'),ss(.25,.9,cv)*.6); g=two('#c08a34','#e8bd66',ss(-.2,.5,n2)); c=put(c,br,b); c=put(c,gd,g)
    st=two('#b0935c','#7d6238',ss(-.2,.4,n2)); st=mix(st,hexc('#3e2f1c'),ss(.05,.5,-n1)*.5); c=put(c,mm('STRAW'),st); c=put(c,mm('CLOTHM'),two('#5a5f66','#8a8478',ss(-.2,.4,n2))); c=put(c,mm('RED'),two('#a8161a','#c9252a',ss(-.2,.3,n3))); c=put(c,mm('DARK'),T1('#15110f')); c=put(c,mm('INNER'),two('#777066','#9a9182',ss(-.2,.4,n2))); c=put(c,mm('GLOW'),T1('#ffd9a0')); pk=[K.index('bundle')] if 'bundle' in K else []; c=put(c,mm('PAPER')&np.isin(pt,pk),two('#d8a58c','#c98f78',ss(-.2,.4,n2))); c=put(c,mm('PAPER')&~np.isin(pt,pk),two('#b3221a','#8e1812',ss(-.3,.3,n2)))
    wr=ss(.20,.42,fbm(Q,7,4)); lq=two('#4a0f0c','#6d1a12',ss(-.3,.4,n1)); lq=mix(lq,hexc('#2a1712'),wr*.9); lq=mix(lq,hexc('#8d3a22'),ss(.3,.9,cv)*.6); c=put(c,mm('LACQ'),lq); c=put(c,mm('WOOD'),two('#4a3220','#77532f',ss(-.3,.3,fbm(Q*S1(1,.08,1),40,3)))); c=put(c,mm('WAX'),two('#9c1510','#c42a1c',ss(-.2,.4,n2))); hd=two('#a98d62','#c8ae80',ss(-.3,.4,n1)); hd=mix(hd,hexc('#5d4527'),ss(.0,.45,n2-.3*ao+.2)*.55); c=put(c,mm('HIDE'),hd); bd=two('#e6d9bd','#d3bd92',ss(-.2,.4,n2)); bd=mix(bd,hexc('#b59561'),ss(.2,.5,n3)*.3); c=put(c,mm('BREAD'),bd); c=put(c,mm('IRON'),mix(two('#4c4f52','#7a7d80',ss(-.2,.4,n2)),hexc('#4a2a18'),ss(.05,.35,n1+.3*n3)*.7))
    c=c*(.35+.65*ss(.1,.95,ao))[:,None]; metal=np.where(mm('IRON'),.85*(1-.7*ss(.05,.35,n1+.3*n3)),0); metal=np.where(br,.9*(1-.75*ss(.0,.35,n2+.55*(1-ao)-.1)),np.where(gd,.95,metal)); ro=np.where(br,.42+.35*ss(.0,.35,n2),np.where(gd,.35,np.where(stone,.82+.1*n2,np.where(mm('LACQ'),.40+.35*wr,np.where(mm('WAX'),.42,np.where(mm('IRON'),.42+.3*ss(.05,.35,n1),np.where(mm('HIDE'),.62,np.where(mm('BREAD'),.78,.88)))))))); order=worley(Q+.12*np.stack([fbm(Q+7*k,2.4,3) for k in range(3)],1),2.6); cr=(1-ss(0,.05,order[1]-order[0]))*(1.0-.6*order[2])*stone; cr=np.where(mm('GLOW'),1,cr)
    c=mix(c,hexc('#1c1a18'),(cr*(order[2]<.25)*.7))
else:
    rb=two('#5e3a22','#7a4c2a',ss(-.3,.4,n1)); c=T1('#777777'); c=put(c,mm('ROBE'),rb); c=put(c,mm('COAT'),two('#8f1a1c','#b02826',ss(-.3,.3,n2)));
    fl=worley(Q*S1(1,1,.6),13)[0]; c=put(c,mm('COAT')&(fl<.15),T1('#c9a24f')); c=put(c,mm('PANTS'),two('#2c3344','#3b4456',ss(-.2,.4,n2))); c=put(c,mm('SHOE'),T1('#1c1a1c')); sk=two('#d9a78c','#c98d74',ss(-.2,.4,n2)); old=np.isin(pt,[K.index('mad')]); sk=put(sk,old,two('#9c7058','#7d5442',ss(-.2,.4,n2))); c=put(c,mm('SKINP'),sk); hr=two('#17120f','#241c18',ss(-.2,.4,n2)); hr=put(hr,old,two('#8d8a86','#5b5753',ss(-.2,.4,n2))); c=put(c,mm('HAIRP'),hr)
    c=put(c,mm('RAG'),two('#4c463d','#6d6251',ss(-.2,.4,n1+.5*n2))); c=put(c,mm('STRAW'),two('#a88b56','#6f5732',ss(-.2,.4,n2))); c=put(c,mm('RED'),T1('#b3161b')); c=put(c,mm('GLOW'),T1('#ffcf90')); c=put(c,mm('GOLD'),two('#c08a34','#e8bd66',ss(-.2,.5,n2))); c=put(c,mm('WOOD'),two('#4a2f1c','#6a4427',ss(-.3,.3,fbm(Q*S1(1,1,.1),30,3)))); q=two('#3c4c6b','#54678a',ss(-.2,.4,n2)); q=put(q,(worley(Q,7)[0]<.17),T1('#c9b994')); c=put(c,mm('QUILT'),q); c=put(c,mm('DARK'),T1('#120d0b')); c=c*(.35+.65*ss(.1,.95,ao))[:,None]; metal=np.where(mm('GOLD'),.9,0); ro=np.where(mm('GOLD'),.38,np.where(mm('SKINP'),.55,np.where(mm('HAIRP'),.5,.92))); cr=np.where(mm('GLOW'),1.,0.)
full=lambda x: (lambda a:(a.__setitem__(I,x),a)[1])(np.zeros((RES*RES,)+np.shape(x)[1:],'f4')); savewebp(f'build/{KIND}_c.webp',srgb(out(m,full(np.clip(c,0,1).astype('f4')))),87); nm=out(m,m.nts)*.5+.5; nm[...,2]=out(m,full(cr.astype('f4')))[...,0]; savewebp(f'build/{KIND}_n.webp',nm,89); savewebp(f'build/{KIND}_o.webp',out(m,np.stack([full(ao),full(np.clip(ro,0,1).astype('f4')),full(metal.astype('f4'))],1),RES//2),88); say('存图')
P=Pack(); ch={}
if 'slab' in K: si=K.index('slab'); X=np.hstack([U[si][0][:,:2],np.ones((len(U[si][0]),1))]); co=np.linalg.lstsq(X,U[si][2],rcond=None)[0]; uvat=lambda q: np.hstack([q,np.ones((len(q),1))])@co
for i,k in enumerate(K):
    if k=='slab': continue
    v,n,uv,f,o=U[i]
    if KIND=='people' and k in PP.RIG:
        from skin import skin,top4; from scipy.spatial import cKDTree
        hv,hf=simplify(*dens[k],26000); w=skin(hv.astype('f8'),hf,PP.RIG[k][0],sharp=('handL','handR','footL','footR','pole'),it=26,sit=5); q=cKDTree(hv).query(v,k=3)[1]; si_,sw_=top4(w[q].mean(1)); P.add(k,v,n,uv,f,si_,sw_); P.j['_'+k]=PP.joints(k); continue
    P.add(k,v,n,uv,f)
    if not NC.get(k): continue
    try: C=fracture(v,n,uv,f,o,NC[k],(np.zeros(2),np.ones(2)),seed=5+i,inside=lambda q: ps[k][0].field(q)[0],minvol=.0006)
    except Exception as e: say('切不开',k,e); continue
    ch[k]=[]
    for j,c_ in enumerate(C): w=c_['uv'].copy(); q=w[c_['nout']:]; w[c_['nout']:]=uvat((q*2-1)*.80); P.add(f'{k}#{j}',c_['v'],c_['n'],w,c_['f']); ch[k].append(dict(c=[round(float(x),4) for x in c_['c']],h=[round(float(x),3) for x in c_['h'].ravel()],v=round(c_['vol'],5)))
P.j['_chunks']=ch
P.save(f'build/{KIND}'); say('完成',{k:len(v) for k,v in ch.items()})
