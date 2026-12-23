"""主角低模、蒙皮、贴图"""
import sys,time; sys.path.insert(0,'tools')
from demon_shape import *; from pack import *
import scipy.sparse as S; from scipy.spatial import cKDTree
RES=int(sys.argv[1]) if len(sys.argv)>1 else 2048; t0=time.time(); say=lambda *a: print(f'{time.time()-t0:5.1f}s',*a,flush=True)
B=['hips','spine','chest','neck','head']+[n+s for s in 'LR' for n in ('clav','arm','fore','hand','fing','fing2','thumb')]+[n+s for s in 'LR' for n in ('thigh','shin','foot','toe')]
E,W=V(*J['fore']),V(*J['hand']); e=(W-E)/np.linalg.norm(W-E); nrm=V(e[1],-e[0],0); nrm/=np.linalg.norm(nrm); Hs=1.46; kn=W+e*.128*Hs; k2=kn+(e*.074+nrm*.004)*Hs; b=e+nrm*.35; b/=np.linalg.norm(b); k3=k2+b*.12*Hs; th=W+(e*.035+V(0,0,.056))*Hs; ta=e*.62+V(0,0,.72)+nrm*.25; ta/=np.linalg.norm(ta)
SEG=dict(hips=((0,1.06,0),(0,1.22,0),.20),spine=((0,1.30,0),(0,1.44,0),.19),chest=((0,1.55,-.02),(0,1.80,-.03),.27),neck=((0,1.90,-.02),(0,1.98,.02),.10),head=((0,2.06,.08),(0,2.20,.05),.14),clav=((.13,1.84,-.03),(.30,1.84,-.05),.11),arm=((.415,1.775,-.03),(.665,1.53,-.05),.115),fore=((.745,1.46,-.05),(.99,1.21,.01),.085),
 hand=(W+e*.02,W+e*.115*Hs,.075),fing=(kn+e*.012,k2-e*.008,.05),fing2=(k2+b*.012,k3,.045),thumb=(th+ta*.02,th+ta*.17*Hs,.030),thigh=((.165,1.02,0),(.205,.66,.03),.13),shin=((.212,.54,.04),(.238,.18,-.02),.085),foot=((.24,.09,-.05),(.255,.055,.09),.065),toe=((.265,.035,.165),(.27,.03,.25),.055))
JN={'hips':(0,1.14,0),'spine':J['spine'],'chest':J['chest'],'neck':J['neck'],'head':J['head']}
for s_,x in (('L',1),('R',-1)):
    for n,p in dict(clav=J['clav'],arm=J['arm'],fore=J['fore'],hand=J['hand'],fing=kn,fing2=k2,thumb=th,thigh=J['thigh'],shin=J['shin'],foot=J['foot'],toe=J['toe']).items(): JN[n+s_]=(x*p[0],p[1],p[2])
def dseg(p,a,b): a=V(*a);b=V(*b);d=b-a; t=np.clip((p-a)@d/(d@d),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1)
def weights(v,f):
    n=len(v); D=np.full((n,len(B)),9.)
    for i,q in enumerate(B):
        base=q[:-1] if q[-1] in 'LR' and q not in SEG else q; a,b_,r=SEG[base]; x=1 if q[-1]=='L' or q in SEG else -1; p=v*V(x,1,1); d=dseg(p,a,b_)/r
        if q not in SEG: d=d+np.where(p[:,0]<-.004,5,0)
        D[:,i]=d
    hd=D.argmin(1); A=S.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(n,n)).tocsr(); A=((A+A.T)>0).astype('f4'); A=S.diags(1/np.maximum(A.sum(1).A1 if hasattr(A.sum(1),'A1') else np.asarray(A.sum(1)).ravel(),1))@A
    w=S.csr_matrix((np.ones(n,'f4'),(np.arange(n),hd)),(n,len(B))).toarray(); w4=None
    for k in range(34):
        w=.35*w+.65*(A@w)
        if k==6: w4=w.copy()
    fi=[i for i,q in enumerate(B) if q[:-1] in('fing','fing2','thumb','toe')]; m=np.clip(w4[:,fi].sum(1)*1.3,0,1)[:,None]; w=w*(1-m)+w4*m; return w
s=body(); mv,mf=s.mesh((-1.52,-.02,-.36),(1.52,2.36,.42),.011); mv,mf=biggest(mv,mf); wt=weights(mv.astype('f8'),mf); say('蒙皮',mv.shape)
hvv,hff=s.mesh((-1.52,-.02,-.36),(1.52,2.36,.42),.0065); hvv,hff=biggest(hvv,hff); lv,lf=simplify(hvv,hff,17000); h=horn(); v2,f2=h.mesh((-.1,-.12,-.3),(.4,.6,.1),.005); v2,f2=biggest(v2,f2); v2,f2=simplify(v2,f2,1500); say('低模',len(lf),len(f2))
(b0,b1),info=unwrap([(lv,lf),(v2,f2)],RES,pad=5,scale=[1,1.5]); say('展开',info,len(b0[0]),len(b1[0]))
m=Maps(RES); m.bake(s,*b0[:4],0,reach=.014,eps=.0016,aor=.10); m.bake(h,*b1[:4],1,reach=.008,eps=.0012,aor=.05); say('烘焙',(m.hit>0).mean())
i=np.nonzero(m.hit)[0]; p=m.pos[i]; mt=m.mat[i].copy(); mt[m.part[i]==1]=9; sk=(mt==SKIN); cl=(mt==CLOTHM); wr=(mt==WRAP); rp=(mt==ROPE); hn=(mt==9); cw=(mt==CLAW)
def crackf(q): w=np.stack([fbm(q+7*k,3.2,3) for k in range(3)],1)*.055; a,b_,_=worley(q+w,6.2); c,d,_=worley(q*1.0+w*1.6+3,17.); return b_-a,d-c
arm=ss(.45,.95,np.abs(p[:,0])); up=ss(1.45,1.85,p[:,1])*(1-ss(1.9,2.0,p[:,1])); zone=np.clip(.25+.9*np.maximum(arm,up*ss(-.05,.2,np.abs(p[:,0]))),0,1); zone*=.55+.45*ss(-.35,.35,fbm(p,2.1,3)); leg=(p[:,1]<.55)*.8; zone=np.where(p[:,1]<1.1,np.maximum(leg,arm),zone); head_=p[:,1]>2.0; zone=np.where(head_&(np.abs(p[:,0])<.3),.35,zone)
def H(q,ix):
    c1,c2=crackf(q); big=(1-ss(.0,.085,c1))*zone; sm=(1-ss(0,.10,c2))*np.clip(zone+.2,0,1); hs=-.0062*big-.0021*sm+.0016*fbm(q,24,3)+.0006*fbm(q,95,2)+.0045*fbm(q*np.array([1,.8,1],'f4'),7.5,3)*.35
    y=q*np.array([1,.16,1],'f4'); hc=.0055*fbm(y,16,3)+.0007*np.sin(q[:,1]*1900)*np.cos((q[:,0]+q[:,2])*1900)+.0012*fbm(q,60,2); hw=.0018*fbm(q*np.array([.4,2.2,1],'f4'),70,2)+.0008*fbm(q,160,2); hr=.0028*np.sin((q[:,1]*.7+np.arctan2(q[:,0],q[:,2])*.22)*420); hh=.0011*fbm(q*np.array([.6,.6,.6],'f4'),60,3)+.0008*fbm(q,170,2)
    return np.where(sk,hs,np.where(cl,hc,np.where(wr,hw,np.where(rp,hr,np.where(hn,hh,.0003*fbm(q,120,2)))))).astype('f4')
bump(m,H,.0011,i); say('细节'); tang(m,*b0[:4],0); tang(m,*b1[:4],1)
ao=m.ao[i]; cv=m.cv[i]; c1,c2=crackf(p); big=(1-ss(.0,.06,c1))*zone; glow=np.where(sk,ss(.35,1,(1-ss(.0,.05,c1))*zone*(.6+.6*ss(-.3,.4,fbm(p,5,2)))),0); n1=fbm(p,9,4); n2=fbm(p,40,3); hx=hexc
c=mix(np.tile(hx('#544640'),(len(p),1)),hx('#7a6d66'),ss(-.1,.5,n1)); c=mix(c,hx('#33272a'),ss(.05,.5,-n1)*.8); c=mix(c,hx('#8d7f76'),ss(.004,.03,cv)*.5*0+ss(.1,.45,n2)*.25); c=mix(c,hx('#5a3a33'),(np.abs(p[:,0])>1.05)*.5+(p[:,1]<.12)*.4); c=c*(.35+.65*ss(.25,.95,ao))[:,None]; c=mix(c,hx('#120c0b'),big*.9); c=mix(c,hx('#1d1513'),(1-ss(0,.09,c2))*.55*np.clip(zone+.2,0,1))
cc=mix(np.tile(hx('#3e4654'),(len(p),1)),hx('#596170'),ss(-.2,.5,n1)); cc=mix(cc,hx('#6b5a44'),ss(.75,.40,p[:,1])*.75*ss(-.4,.4,n1+.2)); cc=mix(cc,hx('#23262c'),ss(.0,.5,-n2)*.6)*(.35+.65*ao)[:,None]; pat=worley(p*np.array([1,.9,1],'f4'),5.2)[2]; cc=np.where((pat>.80)[:,None],mix(cc,hx('#5c5140'),.8),cc)
cw_=mix(np.tile(hx('#9a8d78'),(len(p),1)),hx('#4b3a2b'),ss(-.1,.45,n1+n2*.4)); cw_=cw_*(.4+.6*ao)[:,None]; cr=mix(np.tile(hx('#a28a5c'),(len(p),1)),hx('#5d4a2c'),ss(-.2,.5,n2))*(.4+.6*ao)[:,None]; ch=mix(np.tile(hx('#2a2320'),(len(p),1)),hx('#6b5b4c'),ss(-.1,.5,fbm(p,22,3))*.7); hp=np.linalg.norm(p,axis=1); ch=mix(ch,hx('#8a765f'),ss(.35,.62,hp)*.35)*(.3+.7*ss(.2,1,ao))[:,None]
col=np.where(sk[:,None],c,np.where(cl[:,None],cc,np.where(wr[:,None],cw_,np.where(rp[:,None],cr,np.where(hn[:,None],ch,np.where(cw[:,None],hx('#1b1614'),np.where((mt==EYE)[:,None],hx('#ffb347'),np.where((mt==TEETH)[:,None],mix(hx('#c9b78c')[None]*np.ones((len(p),1)),hx('#6e552f'),1-ss(.3,.9,ao)),hx('#3a0d0a')))))))))
ro=np.where(sk,.62+.18*n1-.12*ss(.1,.5,n2),np.where(cl,.93,np.where(wr,.92,np.where(rp,.9,np.where(hn,.50+.2*n2,np.where(cw,.32,np.where(mt==TEETH,.35,.4))))))); em=np.where(mt==EYE,1.,glow*.8)
full=lambda x: (lambda a:(a.__setitem__(i,x),a)[1])(np.zeros((RES*RES,)+np.shape(x)[1:],'f4'))
savewebp('build/demon_c.webp',srgb(out(m,full(col.astype('f4')))),88); savewebp('build/demon_n.webp',out(m,m.nts)*.5+.5,90); savewebp('build/demon_o.webp',out(m,np.stack([full(ao),full(ro.astype('f4')),full(em.astype('f4'))],1),RES//2),88); say('存图')
tr=cKDTree(mv); _,q=tr.query(b0[0],k=3); w=wt[q].mean(1); o=np.argsort(-w,1)[:,:4]; sw=np.take_along_axis(w,o,1); P=Pack(); fl=lambda u: np.stack([u[:,0],u[:,1]],1)
P.add('demon',b0[0],b0[1],fl(b0[2]),b0[3],o,sw); P.add('horn',b1[0],b1[1],fl(b1[2]),b1[3]); P.j['_demon']=dict(bones=B,joints=[[round(float(x),4) for x in JN[q]] for q in B],horn=[float(x) for x in HORN_AT]); P.save('build/demon'); say('完成')
