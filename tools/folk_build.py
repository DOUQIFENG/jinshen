"""人和妖：把雕好的衣服、头发、兽头、家伙网格化、减面、展开、烘法线和分色图，绑骨骼，拼成一包 → build/folk/*.npz、folk.bin、fc.webp、fn.webp
   python tools/folk_build.py [件名,…]   件：farm wife robe monk guard fur dune kid hats beasts tools；不写就全做；写 pack 只打包"""
import sys,os,time; sys.path.insert(0,'tools'); os.environ.setdefault('OMP_NUM_THREADS','2')
import numpy as np, json, zlib, pickle, subprocess; from folk_shape import *; from pack import bump,tang,out; from skin import skin,top4; from scipy.spatial import cKDTree
RES=1024; OUT='build/folk/'; os.makedirs(OUT,exist_ok=True)
BONES=['hips','spine','chest','neck','armL','foreL','handL','fingL','fing2L','thumbL','armR','foreR','handR','fingR','fing2R','thumbR','thighL','shinL','footL','thighR','shinR','footR']; BI={b:i for i,b in enumerate(BONES)}; HEADM,NECKM,TOOLM,HANDLM,HIPM=22,23,24,25,26
BODY=['farm','wife','robe','monk','guard','fur','dune','kid']; SC=dict(wife=.945,kid=.655); LAY={**{k:2+i for i,k in enumerate(BODY)},'hats':10,'beasts':11,'tools':12}; NL=13
# 每种材料归哪一槽、多亮：槽 1 主色 2 二色 3 三色 4 皮肤（头发件里是头发，兽头里是黑，家伙里是铁）
D0={CL:(1,1.),C2:(2,1.),C3:(3,1.),SK:(4,1.),DK:(3,.32),WP:(2,1.75),MT:(3,1.6),HO:(1,.10),IN:(1,.55),HR:(4,1.)}
MT_=dict(farm=dict(D0),wife={**D0,WP:(3,1.8),DK:(3,.30)},robe={**D0,DK:(3,.28)},monk={**D0,WP:(1,1.30),DK:(3,.38),MT:(3,1.9)},guard={**D0,C3:(3,.42),DK:(3,.24),MT:(3,1.05),WP:(3,1.7)},fur={**D0,WP:(2,1.55),C2:(1,.60),DK:(3,.60),C3:(3,.85)},dune={**D0,DK:(3,.4)},kid={**D0,WP:(3,1.7)},hats={**D0,HO:(3,.14)},beasts={**D0,DK:(4,1.),WP:(3,1.9)},tools={**D0,DK:(4,.5),MT:(4,1.),HO:(1,.12)})
FINE={'farm','wife','robe','monk','guard','dune','kid'}
def seam(d,w): return np.exp(-(d/w)**2)
def shade(kind,key,p,mt,n):
    """每个纹素：高低起伏 h（米）、明暗倍数"""
    p=np.nan_to_num(p); m=lambda *q: np.isin(mt,q); x,y,z=p.T; h=np.zeros(len(p),'f4'); l=np.ones(len(p),'f4'); f=lambda s,o=3,k=(1,1,1),t=0.: fbm((p*np.array(k,'f4')+t).astype('f4').copy(),s,o); an=np.arctan2(x,z)
    cl=m(CL,C2,C3,WP,IN) if key not in('beasts',) else m(-1); h=np.where(cl,.0016*f(16,3,(1,.55,1))+.0007*f(60,2,(1,.4,1),3),h); l=np.where(cl,1+.16*f(5,3,t=7)+.10*f(190,2,(1,.18,1)),l)
    if key in('fur',): fu=m(CL,WP); st=f(1.,2,(230,46,230)); cu=f(24,3,(1,.7,1),5); h=np.where(fu,.0016*st+.0045*cu,h); l=np.where(fu,1+.34*st+.40*cu,l)
    if kind=='beasts': fu=m(CL,C2); st=f(1.,2,(250,58,250)); cu=f(26,3,(1,.6,1),5); h=np.where(fu,.0011*st+.0022*cu,h); l=np.where(fu,1+.42*st+.38*cu,l); ho=m(C3); h=np.where(ho,.0012*np.sin(f(9,2)*3+y*300),h); l=np.where(ho,1+.22*np.sin(f(9,2)*3+y*300)+.2*f(30,2),l)
    if kind=='tools' or key in('dou',): wo=m(C3); g=f(1.,3,(170,14,170)); h=np.where(wo,.0006*g,h); l=np.where(wo,1+.35*g,l)
    ha=m(HR); 
    if ha.any(): r=np.hypot(x,z+.03); a=np.arctan2(x,z+.035); g=fbm(np.stack([a*34,(y+.4*r)*9,r*0+3.],1).astype('f4').copy(),1.,3); g2=f(1.,2,(330,40,330)); h=np.where(ha,.0018*g+.0006*g2,h); l=np.where(ha,1+.55*g+.30*g2,l)
    if key=='dou': st=m(C3); r=np.hypot(x,z+.004); wv=np.sin(r*520)*np.sin(an*np.round(r*2*np.pi/.0085)); h=np.where(st,.0009*wv,h); l=np.where(st,1+.20*wv+.20*f(20,3),l)
    if key=='monk':                                                              # 袈裟的田相格
        k=m(C2); u=an*.19+.10*y; v=y-.16*an; cu=np.floor(u/.088); du=np.abs(u/.088-cu-.5)*.088; vv=v+.045*cu; dv=np.abs(vv/.135-np.floor(vv/.135)-.5)*.135; e=np.minimum(.044-du,.0675-dv); h=np.where(k,h+.0010*ss(.0055,.0070,e)*-1+.0006,h); l=np.where(k,l*(1-.34*seam(e-.0062,.0016))*(1+.07*np.sin(cu*2.4+np.floor(vv/.135)*1.9)),l)
    if key=='guard':                                                             # 甲片
        k=m(MT); arm=np.abs(x)>.205; u=np.where(arm,z,an*.185); v=np.where(arm,(np.abs(x)*.82-y*.57)*-1,y); ro=np.floor(v/.034); uu=u/.026+.5*(ro%2); cu=np.floor(uu); fu=uu-cu-.5; fv=v/.034-ro; pl=(.0030*(1-fv))*ss(.5,.40,np.abs(fu)); h=np.where(k,pl+.0004*f(90,2),h); hs_=np.abs(np.sin(cu*12.98+ro*78.2)*43758.5)%1; dt=seam(np.hypot(fu*.026,(fv-.78)*.034),.0028); l=np.where(k,(.72+.30*fv+.22*hs_)*(1-.55*ss(.40,.5,np.abs(fu)))*(1-.5*dt)+.12*f(40,3),l)
    if key=='kid' or key=='wife': k=m(CL) if key=='kid' else m(C2)&(y<.30); fl=worley((np.stack([an*.21,y,z*0],1)*1.).astype('f4').copy(),13.)[0]; l=np.where(k,l*(1+.75*ss(.17,.12,fl) if key=='kid' else 1+.45*ss(.16,.11,fl)),l)      # 碎花
    if key=='farm':                                                              # 补丁
        for c,s_,k in (((.126,.545,.085),.036,1),((-.110,.700,.085),.030,1),((.050,1.150,-.115),.040,1),((-.335,1.21,-.085),.032,1)):
            d=np.maximum(np.maximum(np.abs(x-c[0]),np.abs(y-c[1])),np.abs(z-c[2])*.55); i=d<s_; l=np.where(i,l*.74,l); h=np.where(i,h+.0012,h); l=np.where(np.abs(d-s_+.005)<.0016,l*(1+.7*(np.sin((x+y*1.3+z)*900)>.1)),l)
    if key in('robe','dune','wife'):                                             # 下摆和袖口一圈暗纹
        k=m(CL,C2)&(y<.21)&(y>.13); w=np.sin(an*46)*np.sin((y-.17)*150); l=np.where(k,l*(1+.20*ss(-.1,.3,w)*ss(.21,.20,y)*ss(.13,.14,y)),l)
    mt_=m(MT)&(key not in('guard',)); l=np.where(mt_,1+.25*f(60,3,(1,.3,1))+.2*f(300,2,(1,.1,1)),l); h=np.where(mt_,.0003*f(120,2),h); hd=.0004*f(160,2); h=np.where(m(DK,SK),hd,h); l=np.where(m(SK),1+.06*f(40,3),l); return h.astype('f4'),l.astype('f4')
def msimp(v,f,nf,err=.02):
    """细杆子的减面（tools/msimp.mjs）"""
    import tempfile; d=tempfile.mkdtemp(dir='build'); f=np.asarray(f,'<u4'); open(d+'/a','wb').write(np.uint32([len(v),f.size,nf*3]).tobytes()+np.float32([err]).tobytes()+np.asarray(v,'<f4').tobytes()+f.tobytes()); subprocess.run(['node','tools/msimp.mjs',d+'/a',d+'/b'],check=True); r=np.fromfile(d+'/b','<u4'); os.remove(d+'/a'); os.remove(d+'/b'); os.rmdir(d); f=r[1:].reshape(-1,3); u,i=np.unique(f,return_inverse=True); return np.asarray(v,'f4')[u],i.reshape(-1,3).astype('i4')
def group(name,parts):
    """parts: [(键, Sculpt, 面数, 步长, lo, hi, 展开时放大)] 一起展到一张图"""
    t=time.time(); mesh=[]; big=[]
    for k,s,nf,st,lo,hi,z in parts: v,f=s.mesh(lo,hi,st); v,f=biggest(v,f,minf=60); big.append((v,f)); mesh.append(msimp(v,f,nf) if name=='tools' else simplify(v,f,nf))
    U,info=unwrap(mesh,RES,pad=3,scale=[q[6] for q in parts]); m=Maps(RES)
    for i,(k,s,*_) in enumerate(parts): v,n,uv,f,_o=U[i]; m.bake(s,v,n,uv,f,part=i,reach=.022 if len(parts)==1 else .010,eps=.0012,aor=.10 if len(parts)==1 else .06)
    I=np.nonzero(m.hit)[0]; pt=m.part[I]; mt=m.mat[I]; keys=[q[0] for q in parts]
    def H(p,i): r=np.zeros(len(p),'f4'); q=m.part[i]; w=m.mat[i]; [r.__setitem__(q==j,shade(name,k,p[q==j],w[q==j],None)[0]) for j,k in enumerate(keys) if (q==j).any()]; return r
    bump(m,H,.0011,I); lum=np.ones(len(I),'f4')
    for j,k in enumerate(keys):
        q=pt==j
        if q.any(): lum[q]=shade(name,k,m.pos[I][q],mt[q],None)[1]
    T_=MT_[name]; sl=np.array([T_[a][0] if a in T_ else 1 for a in range(10)])[mt]; lk=np.array([T_[a][1] if a in T_ else 1 for a in range(10)])[mt]; ao=m.ao[I]; cv=m.cv[I]; lum=lum*lk*(.30+.70*ss(.05,.95,ao))*(1+np.clip(cv*1.1,-.22,.30)); [tang(m,*U[i][:4],i) for i in range(len(parts))]
    full=lambda a: (lambda o:(o.__setitem__(I,a),o)[1])(np.zeros((RES*RES,)+np.shape(a)[1:],'f4')); en=lambda a: srgb(np.clip(a,0,1)); c=out(m,full(np.stack([en(lum*.5),en((sl==2)*1.),en((sl==3)*1.)],1).astype('f4'))); nn=out(m,m.nts); nn=np.dstack([nn[...,:2]*.5+.5,out(m,full((sl==4).astype('f4')))]); print(name,'面',[len(u[3]) for u in U],'点',[len(u[0]) for u in U],'占图',round(info[2],2),round(time.time()-t,1),'秒',flush=True)
    return U,(np.clip(c,0,1)*255+.5).astype('u1'),(np.clip(nn,0,1)*255+.5).astype('u1'),big
FD_=unit(W_-E_)
def hand(kind,z=1.):
    """现成底模的左手：摆到我们的手腕上，指头归三节骨头"""
    D=np.load('build/mh/parts.npz'); v=D['h_'+kind]*.1*z; j=D['hj_'+kind]*.1*z; F=D['FD'].astype(int); w=D['HW']; hb=[str(q) for q in D['hb']]; J_=lambda a,b: j[2+(a-1)*4+b-1]; ey=unit(J_(3,1)-j[0]); a=J_(2,1)-J_(5,1); ez=unit(a-ey*(a@ey)); ex=np.cross(ey,ez); R0=np.stack([ex,ey,ez],1); ty=FD_; tz=unit(V(0,0,1)-ty*ty[2]); tx=np.cross(ty,tz); R=np.stack([tx,ty,tz],1)@R0.T; g=lambda p:(p-j[0])@R.T+W_
    v2=g(v); f=np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]); f=f[(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2])]; W=np.zeros((len(v),len(BONES)))
    for i,b in enumerate(hb): q='handL' if not b.startswith('finger') else 'thumbL' if b[6]=='1' else 'fingL' if b[8]=='1' else 'fing2L'; W[:,BI[q]]+=w[:,i]
    W/=np.maximum(W.sum(1,keepdims=True),1e-9); k=[g(J_(a,1)) for a in (2,3,4,5)]; k2=[g(J_(a,2)) for a in (2,3,4,5)]; js=dict(fing=np.mean(k,0),fing2=np.mean(k2,0),thumb=g(J_(1,1)*.4+J_(1,2)*.6)); js['grip']=js['fing']-FD_*.014+tx*.030; js['tip']=np.mean([g(J_(a,4)) for a in (2,3,4,5)],0); nl=D['nail']; return v2,f,W,js,nl
def limbs(name,U,big):
    """身子的骨头分量"""
    v,n,uv,f,_=U; s=ALL[name](); segs={'hips':((0,.86,0),(0,.98,0),.165),'spine':((0,1.04,0),(0,1.15,0),.155),'chest':((0,1.22,-.01),(0,1.38,-.01),.165),'neck':((0,1.46,-.01),(0,1.52,0),.062)}
    for q,x in (('L',1),('R',-1)): X=V(x,1,1); segs.update({'arm'+q:((A_+V(.018,-.012,0))*X,E_*X,.072),'fore'+q:(E_*X,W_*X,.062),'hand'+q:(W_*X,(W_+FD_*.08)*X,.045),'thigh'+q:(V(.098,.84,0)*X,J['shin']*X,.095),'shin'+q:(J['shin']*X,J['foot']*X,.078),'foot'+q:(V(.128,.05,-.03)*X,V(.130,.03,.10)*X,.055)})
    hv,hf=simplify(*big,16000); w0=skin(hv.astype('f8'),hf,segs,sharp=('footL','footR'),it=18,sit=4); w=np.zeros((len(hv),len(BONES)),'f4'); [w.__setitem__((slice(None),BI[b]),w0[:,i]) for i,b in enumerate(segs)]
    mq=s.field(hv-vnorm(hv,hf)*.002)[1]; x,y,z=hv.T; hem=dict(farm=.78,wife=.12,robe=.10,monk=.20,guard=.53,fur=.56,dune=.10,kid=.77)[name]; long=hem<.3; legs=(np.isin(mq,[SK,DK,WP,C3]) if name!='wife' else np.isin(mq,[DK,SK]))&(y<hem+.20)&(np.hypot(np.abs(x)-.125,z*.55)<.085) if long else ~np.isin(mq,[CL,MT]) | (y<hem)
    k=(y<.97)&(y>hem-.05)&~legs&(np.abs(x)<.36); u=np.clip((.93-y)/.85,0,1); sd=ss(-.10,.10,x); t=np.zeros_like(w)
    if long: lg=ss(.0,.50,u)*.86; sh=ss(.36,.98,u)*.62; ce=ss(.0,.09,np.abs(z))
    else: lg=ss(.0,.34,u)*.72; sh=0*u
    t[:,BI['hips']]=1-lg
    for q,g in (('L',sd),('R',1-sd)): t[:,BI['thigh'+q]]=lg*g*(1-sh); t[:,BI['shin'+q]]=lg*g*sh
    b=ss(.97,.90,y)[:,None]*k[:,None]; w=w*(1-b)+t*b; w[:,[BI['handL'],BI['handR']]]*=.0 if name in('robe','monk','dune') else 1; w/=np.maximum(w.sum(1,keepdims=True),1e-9); q=cKDTree(hv).query(v,k=3)[1]; return w[q].mean(1)
def job(name):
    if name in BODY:
        s=ALL[name](); U,c,nn,big=group(name,[(name,s,5000,.0050,(-.62,-.01,-.36),(.62,1.56,.36),1.)]); w=limbs(name,U[0],big[0]); v,n,uv,f,_=U[0]; si,sw=top4(w); z=SC.get(name,1.); hk,hz=('hf',1/.945) if name=='wife' else ('hf',.98) if name=='kid' else ('hm',1.); hv,hf,hw,js,nl=hand(hk,hz); a,b=simplify(hv.astype('f4'),hf.astype('i4'),440); q=cKDTree(hv).query(a)[1]; hn=vnorm(a,b); hs,hq=top4(hw[q]); V_=[v]; N_=[n]; U_=[uv]; F_=[f]; S_=[si]; W2=[sw]; KD=[np.zeros(len(v))]; LY=[np.full(len(v),LAY[name])]; o=len(v)
        for sg in (1,-1):
            m=np.array([sg,1,1.]); mp=np.arange(len(BONES)); 
            if sg<0:
                for b_ in ('hand','fing','fing2','thumb'): mp[BI[b_+'L']]=BI[b_+'R']
            V_.append(a*m); N_.append(hn*m); F_.append((b if sg>0 else b[:,::-1])+o); o+=len(a); S_.append(mp[hs]); W2.append(hq); U_.append(np.stack([.5+0*q,.5+0*q],1).astype('f4')); KD.append(np.full(len(a),3)); LY.append(nl[q])                  # 手不贴图：kind 3，层数那一格放指甲
        jn={b:(J[b[:-1]]*V(1 if b[-1]=='L' else -1,1,1) if b[-1] in 'LR' and b[:-1] in J else J.get(b)) for b in BONES}; [jn.__setitem__(b_+q,js[b_]*V(x,1,1)) for b_ in ('fing','fing2','thumb') for q,x in (('L',1),('R',-1))]; jn['head']=J['head']; jn={k:(p*z).round(5).tolist() for k,p in jn.items()}
        np.savez_compressed(OUT+name+'.npz',c=c,n=nn,M=np.array([pickle.dumps([dict(k=name,v=np.vstack(V_)*z,n=np.vstack(N_),uv=np.vstack(U_),f=np.vstack(F_),si=np.vstack(S_),sw=np.vstack(W2),kd=np.concatenate(KD),ly=np.concatenate(LY),x=dict(j=jn,g=((js['grip']-W_)*z).round(5).tolist(),z=z))])],dtype=object)); return
    if name=='hats': P=[(k,f(),dict(dou=420,braid=1100,old=1000,helm=1100,turban=1100).get(k,850),.0024,(-.29,-.38,-.29),(.29,.28,.29),.62 if k=='dou' else 1.) for k,f in HATS.items()]; kd=2
    if name=='beasts': P=[(k,f(),2000 if not k.startswith('tail') else 420,.0026,(-.26,-.66,-.50),(.26,.50,.30),1. if not k.startswith('tail') else .7) for k,f in BEASTS.items()]; kd=2
    if name=='tools': P=[(k,f(),dict(pole=1500,broom=900,basket=700,spear=700,hoe=360,axe=360,staff=200,blade=520)[k],.0040 if k!='pole' else .005,(-.26,-1.2,-1.05),(.26,1.42,1.05),.8) for k,f in TOOLS.items()]; kd=2
    U,c,nn,_=group(name,P); L=[]
    for (k,*_),(v,n,uv,f,_o) in zip(P,U):
        si=np.zeros((len(v),4),int); sw=np.zeros((len(v),4)); b=HIPM if k.startswith('tail') else HANDLM if k=='basket' else TOOLM if name=='tools' else HEADM; si[:,0]=b; sw[:,0]=1
        if b==HEADM: q=ss(-.115,-.040,v[:,1]); q=np.where(k=='braid',ss(-.20,.0,v[:,1]),q) if k=='braid' else q; si[:,1]=NECKM; sw[:,0]=q; sw[:,1]=1-q
        L.append(dict(k=k,v=v,n=n,uv=uv,f=f,si=si,sw=sw,kd=np.full(len(v),kd),ly=np.full(len(v),LAY[name]),x={}))
    np.savez_compressed(OUT+name+'.npz',c=c,n=nn,M=np.array([pickle.dumps(L)],dtype=object))
def faces():
    H=pickle.load(open('build/folk_head.pkl','rb')); L=[]; D=np.load('build/faces.npz'); nm=[str(q) for q in D['names']]; C_=np.zeros((2,1024,1024,3)); N_=np.full((2,1024,1024,3),.5); N_[...,2]=0
    for i,k in enumerate(nm):
        la,qx,qy=i//4,i%2,(i//2)%2; C_[la,qy*512:qy*512+512,qx*512:qx*512+512]=D['c'][i][...,:3]; N_[la,qy*512:qy*512+512,qx*512:qx*512+512]=np.dstack([D['n'][i][...,:2],1-D['c'][i][...,3]])
        for l,q in enumerate(H[k]['L']): v=q['v']; uv=(q['uv']+[qx,qy])/2; w=ss(-.115,-.045,v[:,1]); si=np.zeros((len(v),4),int); si[:,0]=HEADM; si[:,1]=NECKM; sw=np.zeros((len(v),4)); sw[:,0]=w; sw[:,1]=1-w; L.append(dict(k=k,l=l,v=v,n=q['n'],uv=uv,f=q['f'],si=si,sw=sw,kd=np.full(len(v),1),ly=np.full(len(v),la),x=dict(top=round(H[k]['top'],4),eye=[round(float(e),4) for e in H[k]['eye']]) if l==0 else None))
    return L,[(np.clip(a[::-1],0,1)*255+.5).astype('u1') for a in C_],[(np.clip(a[::-1],0,1)*255+.5).astype('u1') for a in N_]
def pack():
    from PIL import Image
    L,fc,fn=faces(); lay=[None]*NL; nor=[None]*NL; lay[0],lay[1]=fc; nor[0],nor[1]=fn; M=[]
    for k in BODY+['hats','beasts','tools']: z=np.load(OUT+k+'.npz',allow_pickle=True); lay[LAY[k]]=z['c']; nor[LAY[k]]=z['n']; M+=pickle.loads(z['M'][0])
    # 中远两档：同一批点，另给一份编号
    raw=dict(m=[]); buf=b''
    for q in M: a=np.hstack([q['v'],q['n'],q['uv'],q['ly'][:,None]*(q['kd'][:,None]!=3)]).astype('<f4').tobytes(); b=q['f'].astype('<u4').tobytes(); raw['m'].append(dict(k=q['k'],n=len(q['v']),i=len(q['f'])*3,a=len(buf),b=len(buf)+len(a))); buf+=a+b
    open(OUT+'raw.bin','wb').write(buf); json.dump(raw,open(OUT+'raw.json','w')); subprocess.run(['node','tools/folk_lod.mjs'],check=True); lod=json.load(open(OUT+'lod.json')); lb=np.fromfile(OUT+'lod.bin','<u4'); P=[];N=[];U=[];B=[];W=[];I=[]; J_=dict(m=[],n=[],x={}); nv=ni=0
    def put(q,ix,k,l,nv0): nonlocal ni; J_['m'].append(dict(k=k,l=l,v=[nv0,len(q['v'])],i=[ni,ix.size])); I.append(ix.astype('<u2').ravel()); ni+=ix.size
    for q in M+L:
        nv0=nv; v=q['v']; assert len(v)<65536 and np.abs(v).max()<3.27; P.append(np.hstack([np.round(v*10000),q['ly'][:,None]]).astype('<i2')); N.append(np.hstack([np.round(q['n']*127),q['kd'][:,None]]).astype('i1')); U.append(np.round(np.clip(q['uv'],0,1.99)*32768).astype('<u2')); w=np.round(q['sw']/np.maximum(q['sw'].sum(1,keepdims=True),1e-9)*255).astype(int); w[:,0]+=255-w.sum(1); B.append(q['si'].astype('u1')); W.append(np.clip(w,0,255).astype('u1')); nv+=len(v)
        if 'l' in q: put(q,q['f'],q['k'],q['l'],nv0)
        else:
            put(q,q['f'],q['k'],0,nv0); r=lod[q['k']]
            for l in (1,2): put(q,lb[r[l-1][0]:r[l-1][0]+r[l-1][1]],q['k'],l,nv0)
        if q.get('x') is not None: J_['n'].append(q['k']); J_['x'][q['k']]=q['x']
    J_['nv']=nv; J_['ni']=ni; J_['bones']=BONES; h=json.dumps(J_,separators=(',',':')).encode(); h+=b' '*(-(len(h)+4)%8); d=np.uint32(len(h)).tobytes()+h+np.vstack(P).tobytes()+np.vstack(N).tobytes()+np.vstack(U).tobytes()+np.vstack(B).tobytes()+np.vstack(W).tobytes()+np.concatenate(I).tobytes(); z=zlib.compress(d,9); open('web/assets/w/folk.bin','wb').write(z)
    Image.fromarray(np.vstack(lay)).save('web/assets/w/fc.webp',quality=86,method=5); Image.fromarray(np.vstack(nor)).save('web/assets/w/fn.webp',quality=86,method=5); print('点',nv,'角',ni,'包',len(z)//1024,'KB','图',os.path.getsize('web/assets/w/fc.webp')//1024,os.path.getsize('web/assets/w/fn.webp')//1024,'KB'); print({m['k']+str(m['l']):m['i'][1]//3 for m in J_['m']})
if __name__=='__main__':
    a=sys.argv[1].split(',') if len(sys.argv)>1 else BODY+['hats','beasts','tools']
    if a!=['pack']:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(min(4,len(a))) as p: p.map(job,a,chunksize=1)
    pack()
