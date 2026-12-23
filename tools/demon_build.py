"""主角低模、蒙皮、贴图"""
import sys,time; sys.path.insert(0,'tools')
from demon_shape import *; from pack import *
import scipy.sparse as S; from scipy.spatial import cKDTree
RES=int(sys.argv[1]) if len(sys.argv)>1 else 2048; t0=time.time(); say=lambda *a: print(f'{time.time()-t0:5.1f}s',*a,flush=True)
B=['hips','spine','chest','neck','head']+[n+s for s in 'LR' for n in ('clav','arm','fore','hand','fing','fing2','thumb')]+[n+s for s in 'LR' for n in ('thigh','shin','foot','toe')]
e=Ef; nrm=NR; Hs=1.46; kn=W+e*.128*Hs; k2=kn+(e*.074+nrm*.004)*Hs; b=e+nrm*.35; b/=np.linalg.norm(b); k3=k2+b*.12*Hs; th=W+(e*.035+V(0,0,.056))*Hs; ta=e*.62+V(0,0,.72)+nrm*.25; ta/=np.linalg.norm(ta)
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
    hd=D.argmin(1); A_=S.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(n,n)).tocsr(); A_=((A_+A_.T)>0).astype('f4'); A_=S.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
    w=S.csr_matrix((np.ones(n,'f4'),(np.arange(n),hd)),(n,len(B))).toarray(); w4=None
    for k in range(34):
        w=.35*w+.65*(A_@w)
        if k==6: w4=w.copy()
    fi=[i for i,q in enumerate(B) if q[:-1] in('fing','fing2','thumb','toe')]; m=np.clip(w4[:,fi].sum(1)*1.3,0,1)[:,None]; w=w*(1-m)+w4*m; return w
def warp(v):
    q=v.astype('f8').copy(); h=ss(1.96,2.05,v[:,1])*(np.abs(v[:,0])<.35); q+=(v-V(0,2.0,.05))*(.75*h)[:,None]; a=ss(1.00,1.08,np.abs(v[:,0]))*(v[:,1]<1.4); c=np.where(v[:,:1]>0,W,W*V(-1,1,1)); return q+(v-c)*(.25*a)[:,None]
LO,HI=(-1.52,-.02,-.36),(1.52,2.36,.42)
s=body(); mv,mf=s.mesh(LO,HI,.011); mv,mf=biggest(mv,mf); wt=weights(mv.astype('f8'),mf); say('蒙皮',mv.shape)
hvv,hff=s.mesh(LO,HI,.0055); hvv,hff=biggest(hvv,hff); lv,lf=simplify(hvv,hff,21000); h=horn(); v2,f2=h.mesh((-.12,-.12,-.3),(.4,.62,.1),.0045); v2,f2=biggest(v2,f2); v2,f2=simplify(v2,f2,1900); say('低模',len(lf),len(f2))
(b0,b1),info=unwrap([(lv,lf),(v2,f2)],RES,pad=5,scale=[1,1.35],warp=[warp,None]); say('展开',info,len(b0[0]),len(b1[0]))
m=Maps(RES); m.bake(s,*b0[:4],0,reach=.012,eps=.0013,aor=.10); m.bake(h,*b1[:4],1,reach=.008,eps=.0012,aor=.05); say('烘焙',(m.hit>0).mean())
i=np.nonzero(m.hit)[0]; p=m.pos[i]; mt=m.mat[i].copy(); mt[m.part[i]==1]=9; sk=(mt==SKIN); cl=(mt==CLOTHM); wr=(mt==WRAP); rp=(mt==ROPE); hn=(mt==9); cw=(mt==CLAW); hx=hexc
mir=lambda q: np.stack([np.abs(q[:,0]),q[:,1],q[:,2]],1).astype('f4')
f4=lambda *a: np.array(a,'f4')
def seg(q,a,b): a=f4(*a);b=f4(*b);d=b-a; t=np.clip((q-a)@d/(d@d),0,1); return np.linalg.norm(q-a-t[:,None]*d,axis=1),t
def limb(q):
    """沿手臂、小腿的长度坐标和绕圈坐标"""
    r=mir(q); n=len(r); best=np.full(n,9.,'f4'); al=np.zeros(n,'f4'); ax=np.zeros((n,3),'f4')
    for a,b_ in ((A,E),(E,W),(W,W+Ef*.4),(K,F),((0,1.3,0),(0,2.1,0))):
        d,t=seg(r,a,b_); L=np.linalg.norm(V(*b_)-V(*a)); k=d<best; best=np.where(k,d,best); al=np.where(k,t*L,al); ax=np.where(k[:,None],unit(V(*b_)-V(*a)).astype('f4'),ax)
    return al,r-(r*ax).sum(1,keepdims=True)*ax,ax
def crackf(q): w=np.stack([fbm(q+7*k,5.,3) for k in range(3)],1)*.034; a,b_,_=worley(q+w,15.); c,d,_=worley(q+w*.7+3,38.); return b_-a,d-c
r_=mir(p); da=seg(r_,E,W)[1]*np.linalg.norm(W-E); dw=np.where(r_[:,1]<1.62,np.linalg.norm(r_-W.astype('f4'),axis=1),9); arm_=ss(.60,.76,r_[:,0]); hand_=ss(.86,1.06,r_[:,0]); toe_=1-ss(.05,.14,p[:,1]); head_=(p[:,1]>1.97)&(r_[:,0]<.3); face_=head_&(p[:,2]>.05)
tough=np.clip(ss(1.55,1.9,p[:,1])*(1-ss(1.92,2.0,p[:,1]))*(.35+.65*ss(.05,-.12,p[:,2]))+.7*ss(.40,.60,r_[:,0])*ss(.02,-.06,p[:,2])+.5*hand_,.15,1)
heat=np.clip(1.0*hand_+.80*arm_*(1-hand_)+.55*ss(.36,.6,r_[:,0])*(1-arm_)+.36*ss(1.3,1.6,p[:,1])*(r_[:,0]<.45)*ss(-.3,.3,fbm(p,4.,2))+.55*toe_,0,1)*np.where(head_,.55,1)
SC=[((.10,1.80,.13),(-.17,1.55,.165),.0075),((-.115,1.64,.17),(-.02,1.52,.155),.0045),((.30,1.90,.05),(.44,1.72,.09),.006),((-.22,1.83,-.20),(.05,1.50,-.215),.0085),((-.13,1.86,-.20),(.14,1.56,-.215),.0065),((.20,1.62,-.19),(.30,1.44,-.13),.005),((-.44,1.86,-.09),(-.52,1.66,-.13),.006),((.06,2.20,.19),(.075,2.09,.155),.0032),((-.155,1.36,.13),(-.06,1.24,.135),.0045)]
def scar(q):
    o=np.full(len(q),9.,'f4')
    w=np.stack([fbm(q+11*k,14.,2) for k in range(3)],1)*.007
    for a,b_,r in SC: d,t=seg(q+w,a,b_); o=np.minimum(o,d/(r*(.35+.65*np.sin(np.pi*np.clip(t,.04,.96)))))
    return o
PT=[((.300,.86,.120),(.70,0,.72),.055,.060,.3),((-.130,.98,.165),(-.15,0,.99),.050,.040,-.25),((-.300,.74,-.03),(-1,0,-.1),.060,.050,.15),((.170,.82,-.165),(.1,0,-1),.050,.065,-.2)]
def patch(q):
    """补丁：离边多远（里正外负），针脚坐标"""
    o=np.full(len(q),-9.,'f4'); st=np.zeros(len(q),'f4')
    for c,n,a,b_,ro in PT:
        n=unit(V(*n)); u=unit(np.cross((0,1,0),n)); v=np.cross(n,u); u,v=u*np.cos(ro)+v*np.sin(ro),v*np.cos(ro)-u*np.sin(ro); d=q-f4(*c); x=d@u.astype('f4'); y=d@v.astype('f4'); z=np.abs(d@n.astype('f4')); g=np.minimum(a-np.abs(x),b_-np.abs(y)); g=np.where(z<.07,g,-9); k=g>o; o=np.where(k,g,o); st=np.where(k,np.where(a-np.abs(x)<b_-np.abs(y),y,x),st)
    return o+.004*fbm(q,30,2),st
HP,_=spline([(-.030,-.035,0),(.070,.040,-.005),(.178,.098,-.050),(.262,.215,-.108),(.268,.385,-.120),(.208,.535,-.055)],[1]*6,40); HP=HP.astype('f4')
def hornc(q):
    best=np.full(len(q),9.,'f4'); al=np.zeros(len(q),'f4'); of=np.zeros((len(q),3),'f4')
    for k in range(39): a,b_=HP[k],HP[k+1]; d,t=seg(q,a,b_); c=d<best; best=np.where(c,d,best); al=np.where(c,(k+t)/39,al); of=np.where(c[:,None],q-a-t[:,None]*(b_-a),of)
    return al,of
KJ=[]
for oz,L0,sp in [(.056,.98,.10),(.020,1.08,.02),(-.018,1.02,-.05),(-.052,.86,-.13)]:
    p0=W+(e*.128+Z*oz)*Hs; a=unit(e+Z*sp); q0=p0+(a*.072*L0+nrm*.004)*Hs; b2=unit(a+nrm*.35); r0=q0+b2*.058*L0*Hs; KJ+=[(p0,a,.6),(q0,a,1.),(r0,b2,1.)]
KJ+=[(th+ta*.07*Hs,ta,1.),(E+V(0,0,-.03),D,1.4),(W,Ef,.8)]
def joints(q):
    r=mir(q); o=np.zeros(len(q),'f4')
    for c,a,k in KJ: d=r-c.astype('f4'); l=np.linalg.norm(d,axis=1); s_=d@a.astype('f4'); sc=.030*(k if k>1 else 1); o+=np.exp(-(l/sc)**4)*np.sin(s_*(2*np.pi/.0062/k)+2.2*fbm(q,40,2))*k
    return o
def H(q,ix):
    o=np.zeros(len(q),'f4')
    k=sk; r=q[k]; al,of,_=limb(r); c1,c2=crackf(r); hot=ss(.35,.9,heat[k]); w=worley(r*f4(1,1,1),58.); w2=worley(r,135.); tg=tough[k]; mus=fbm(of*62+al[:,None]*f4(5,5,5),1.,2); sc=scar(r)
    h_=-.0014*tg*(1-ss(0,.20,w[1]-w[0]))-.00042*(1-ss(0,.25,w2[1]-w2[0]))+.0016*fbm(r,22,3)*.6+.0005*fbm(r,110,2)+.00075*mus*(~head_[k])+.0010*joints(r)
    h_+=-.0028*(1-ss(.0,.050,c1))*hot-.0010*(1-ss(0,.06,c2))*hot*ss(.6,.95,heat[k]); h_+=.0024*np.exp(-sc**2)-.0016*np.exp(-((sc-1.75)/.6)**2)
    fw=np.sin((r[:,1]+.35*r[:,0]**2/.05)*2*np.pi/.0165+1.4*fbm(r,18,2))*ss(2.183,2.20,r[:,1])*(1-ss(2.235,2.26,r[:,1]))*(r[:,2]>.10); nk=np.sin(r[:,1]*2*np.pi/.017+2*fbm(r,12,2))*np.exp(-((r[:,1]-1.93)/.05)**2)*(np.abs(r[:,0])<.14); o[k]=h_+.0011*fw+.0009*nk
    k=cl; r=q[k]; y=r*f4(1,.2,1); g,st=patch(r); o[k]=.0050*fbm(y,15,3)+.0016*fbm(r,46,3)+.00055*np.sin(r[:,1]*2100)*np.cos((r[:,0]+r[:,2])*1500)+.0022*ss(-.001,.0025,g)-.0016*np.exp(-((g-.007)/.0016)**2)*(np.sin(st*620)>-.1)
    k=wr; r=q[k]; o[k]=.0018*fbm(r*f4(.5,2.0,1),64,2)+.0007*np.sin(r[:,1]*2300+r[:,0]*1400)*np.sin((r[:,0]-r[:,1]+r[:,2])*1700)+.0009*fbm(r,150,2)
    k=rp; r=q[k]; o[k]=.0034*np.sin((r[:,1]*.7+np.arctan2(r[:,0],r[:,2])*.22)*420)+.0008*fbm(r,140,2)
    k=hn; r=q[k]; al,of=hornc(r); o[k]=.0016*fbm(of*70+al[:,None]*f4(3,5,4),1.,3)*(1-.6*ss(.6,.9,al))+.0006*fbm(r,120,2)-.0018*(1-ss(0,.10,(lambda w:w[1]-w[0])(worley(of*24+al[:,None]*f4(2,3,2),1.))))*(1-ss(.45,.75,al))
    k=cw; r=q[k]; o[k]=.0005*fbm(r,60,3); return o
bump(m,H,.0010,i); say('细节'); tang(m,*b0[:4],0); tang(m,*b1[:4],1)
ao=m.ao[i]; cv=m.cv[i]; n1=fbm(p,7,4); n2=fbm(p,38,3); n3=fbm(p,2.6,3); c1,c2=crackf(p); al,of,_=limb(p); ONE=np.ones((len(p),1),'f4'); up=m.nw[i][:,1]
# 皮：赤铜底子，肉厚处亮，褶里发紫，手脚往黑里走
c=mix(ONE*hx('#6a4438'),hx('#8f6450'),ss(-.15,.45,n1)); c=mix(c,hx('#4a2c2b'),ss(.0,.45,-n3)*.55); c=mix(c,hx('#3a2430'),ss(.0,.5,-n2)*.30); c=mix(c,hx('#a27a62'),ss(.10,.5,n2)*.22); red=np.clip(1.0*joints(p)*0+np.where(face_,.45*np.exp(-((np.hypot(r_[:,0]-.055,p[:,1]-2.10))/.04)**2)+.5*np.exp(-(np.linalg.norm(p-f4(0,2.098,.21),axis=1)/.022)**2),0)+np.where(head_&(r_[:,0]>.115),.6,0),0,1); c=mix(c,hx('#7d3428'),red*.7)
w=worley(p,58.); c=mix(c,hx('#2c1b1a'),(1-ss(0,.16,w[1]-w[0]))*.40*tough); c=mix(c,hx('#b08a70'),np.clip(ss(.02,.12,cv),0,1)*.28); c=mix(c,hx('#24151a'),ss(-.03,-.22,cv)*.60)
coal=np.clip(ss(.78,1.02,r_[:,0]+.05*n1)*(p[:,1]<1.45)+ss(.17,.04,p[:,1]+.03*n1)*.85,0,1); c=mix(c,mix(ONE*hx('#1b1413'),hx('#3a2a26'),ss(-.2,.5,n2)),coal*.90)
sc=scar(p); c=mix(c,hx('#b98672'),np.exp(-sc**2)*.62); c=mix(c,hx('#4a2622'),np.exp(-((sc-1.8)/.7)**2)*.45); hot=ss(.35,.9,heat); c=mix(c,hx('#0c0706'),(1-ss(0,.05,c1))*hot*.85); c=c*(.30+.70*ss(.15,.95,ao))[:,None]
glow=np.where(sk,np.clip((1-ss(0,.050,c1))+.55*(1-ss(0,.05,c2))*ss(.6,.95,heat),0,1)*heat*(.70+.6*ss(-.3,.4,fbm(p,6,2))),0); glow=np.minimum(glow,.90)
# 布：洗旧的靛蓝，裤脚一层泥
g,st=patch(p); cc=mix(ONE*hx('#2e3c5e'),hx('#556a92'),ss(-.2,.5,n1)); cc=mix(cc,hx('#7d8aa0'),ss(.02,.16,cv)*.45); cc=mix(cc,hx('#1b2236'),ss(-.06,-.4,cv)*.22); cc=mix(cc,hx('#1b2130'),ss(0,.5,-n2)*.45); cc=mix(cc,hx('#5a4a38'),ss(.74,.46,p[:,1]+.10*n1)*.55); pc=mix(ONE*hx('#6b5a48'),hx('#83745f'),ss(-.3,.4,n2)); cc=np.where((g>0)[:,None],pc,cc); cc=mix(cc,hx('#cdbfa0'),np.exp(-((g-.007)/.0016)**2)*(np.sin(st*620)>-.1)*.8); cc=cc*(.66+.34*ao)[:,None]
cw_=mix(ONE*hx('#a5967b'),hx('#6b5842'),ss(-.1,.45,n1+n2*.4)); cw_=mix(cw_,hx('#4a231a'),ss(.18,.42,fbm(p+3,8,3))*.65); cw_=mix(cw_,hx('#3b3026'),ss(.30,.12,p[:,1])*.45); cw_=cw_*(.32+.68*ao)[:,None]
cr=mix(ONE*hx('#a58a55'),hx('#5d4828'),ss(-.2,.5,n2)); cr=cr*(.35+.65*ao)[:,None]
ha,ho=hornc(p); ch=mix(ONE*hx('#1e1816'),hx('#54453a'),ss(-.1,.5,fbm(ho*60+ha[:,None]*f4(3,5,4),1.,3))*.7+ss(.0,.15,cv)*.45); ch=mix(ch,hx('#a89072'),ss(.55,.98,ha)*.62); ch=mix(ch,hx('#0f0b0a'),ss(-.02,-.14,cv)*.6); ch=ch*(.35+.65*ss(.15,1,ao))[:,None]
tip=ss(.02,.09,np.minimum.reduce([np.linalg.norm(r_-V(*q).astype('f4'),axis=1) for q in ((9,9,9),)])); cwc=mix(ONE*hx('#120e0d'),hx('#3d3029'),ss(-.1,.5,fbm(p,50,3))*.6)
ec=f4(.0420,2.1385,.1655); ex=r_[:,0]-ec[0]; ey=p[:,1]-ec[1]; er=np.hypot(ex,ey); iris=(1-ss(.0092,.0104,er))*(mt==EYE); pup=1-ss(.7,1.3,np.abs(ex)/(.0024*np.sqrt(np.clip(1-(ey/.0088)**2,.0,1))+1e-5)); ce=mix(ONE*hx('#3b1410'),hx('#ffb02e'),iris); ce=mix(ce,hx('#e0540e'),iris*ss(.0045,.0090,er)); ce=mix(ce,hx('#120400'),pup*iris)
ct=mix(ONE*hx('#cbb88e'),hx('#6a4d2a'),1-ss(.35,.9,ao)); col=np.tile(hx('#3a0d0a'),(len(p),1))
for k,x in ((sk,c),(cl,cc),(wr,cw_),(rp,cr),(hn,ch),(cw,cwc),(mt==EYE,ce),(mt==TEETH,ct)): col=np.where(k[:,None],x,col)
ro=np.full(len(p),.4,'f4')
for k,x in ((sk,.56+.16*n1-.14*ss(.1,.5,n2)+.10*coal),(cl,.93),(wr,.93),(rp,.9),(hn,.52+.2*n2-.22*ss(.5,.95,ha)),(cw,.30+.1*n2),(mt==TEETH,.32),(mt==EYE,.12)): ro=np.where(k,x,ro)
em=np.where(mt==EYE,iris*(1-pup),glow)
full=lambda x: (lambda a:(a.__setitem__(i,x),a)[1])(np.zeros((RES*RES,)+np.shape(x)[1:],'f4'))
savewebp('build/demon_c.webp',srgb(out(m,full(col.astype('f4')))),88); savewebp('build/demon_n.webp',out(m,m.nts)*.5+.5,90); savewebp('build/demon_o.webp',out(m,np.stack([full(np.where(cl,.5+.5*ao,ao).astype('f4')),full(ro.astype('f4')),full(em.astype('f4'))],1),RES//2),88); say('存图')
tr=cKDTree(mv); _,q=tr.query(b0[0],k=3); w=wt[q].mean(1); o=np.argsort(-w,1)[:,:4]; sw=np.take_along_axis(w,o,1); P=Pack(); fl=lambda u: np.stack([u[:,0],u[:,1]],1)
P.add('demon',b0[0],b0[1],fl(b0[2]),b0[3],o,sw); P.add('horn',b1[0],b1[1],fl(b1[2]),b1[3]); P.j['_demon']=dict(bones=B,joints=[[round(float(x),4) for x in JN[q]] for q in B],horn=[float(x) for x in HORN_AT]); P.save('build/demon'); say('完成')
