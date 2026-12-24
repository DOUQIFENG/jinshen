"""六张脸：头模细分两遍、刻皱纹，烘成圆筒展开的颜色图和细节法线，再出三档低模 → build/folk_head.pkl、build/faces.npz
   python tools/folk_face.py"""
import numpy as np, ctypes as C, pickle
from scipy import ndimage as N
from sdf import fbm, simplify, vnorm, srgb, ss, mix
D=np.load('build/mh/parts.npz'); FH=D['FH'].astype(int); FE=D['FE'].astype(int); K=.104; RES=512; Y0,HH,B0=-.155,.330,.10          # 图：横向一圈，竖向从脖根到头顶；底下一条放眼珠
A=C.CDLL('build/ao.so'); f_=np.ctypeslib.ndpointer('f4',flags='C'); i_=np.ctypeslib.ndpointer('i4',flags='C'); A.ao.argtypes=[C.c_int,f_,f_,C.c_int,f_,C.c_int,C.c_float,C.c_float,C.c_float,f_]; Y=C.CDLL('build/cyl.so'); Y.cyl.argtypes=[C.c_int,i_,f_,f_,C.c_int,f_,C.c_int,C.c_int,f_,f_]
def ao(v,n,f,rays=64,mx=.09): o=np.zeros(len(v),'f4'); A.ao(len(v),v.astype('f4').copy(),n.astype('f4').copy(),len(f),v[f].reshape(-1).astype('f4').copy(),rays,mx,-9.,1.,o); return o
def tri(q): t=np.vstack([q[:,[0,1,2]],q[:,[0,2,3]]]); return t[(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])]
def cc(v,q):                                                                  # 四边形细分一遍；边界上只取中点
    n=len(v); m=len(q); fp=v[q].mean(1); E=np.sort(np.stack([q,np.roll(q,-1,1)],2).reshape(-1,2),1); ue,ie,ce=np.unique(E,axis=0,return_inverse=True,return_counts=True); ie=ie.reshape(-1); ne=len(ue); mid=v[ue].mean(1)
    s=np.zeros((ne,v.shape[1])); np.add.at(s,ie,np.repeat(fp,4,0)); inn=ce==2; ep=mid.copy(); ep[inn]=(mid[inn]*2+s[inn])/4
    val=np.zeros(n); np.add.at(val,q.ravel(),1); Q=np.zeros_like(v); np.add.at(Q,q.ravel(),np.repeat(fp,4,0)); R=np.zeros_like(v); rn=np.zeros(n); [ (np.add.at(R,ue[:,j],mid),np.add.at(rn,ue[:,j],1)) for j in (0,1)]
    bd=np.zeros(n,bool); bd[ue[~inn].ravel()]=True; w=np.maximum(val,1)[:,None]; nv=(Q/w+2*R/np.maximum(rn,1)[:,None]+(w-3)*v)/w; bs=np.zeros_like(v); bn=np.zeros(n); [(np.add.at(bs,ue[~inn][:,j],mid[~inn]),np.add.at(bn,ue[~inn][:,j],1)) for j in (0,1)]; nv[bd]=.5*v[bd]+.5*bs[bd]/np.maximum(bn[bd],1)[:,None]; nv[val==0]=v[val==0]
    e=ie.reshape(m,4)+n; c=np.arange(m)+n+ne; Qn=np.stack([np.stack([q[:,i],e[:,i],c,e[:,(i+3)%4]],1) for i in range(4)],1).reshape(-1,4); return np.vstack([nv,ep,fp]),Qn
YK,VK=[-.155,-.070,.105,.178],[B0,.20,.90,1.]                                 # 竖向：脖子和头顶压一压，脸上多给像素；横向也是正脸多给
def uvof(p): a=np.arctan2(p[:,0],p[:,2]+.012)/np.pi; u=2.4*np.abs(a)/(1+1.4*np.abs(a)); return np.stack([.5+.5*np.sign(a)*u*.99999,np.interp(p[:,1],YK,VK)],1).astype('f4')
hc=lambda h: np.array([int(h[i:i+2],16)/255 for i in (0,2,4)])**2.2
# 发际线：离正脸的角度（度）→ 高度（相对头关节）
HL=np.array([[0,.118],[22,.119],[40,.108],[52,.086],[60,.050],[70,.020],[78,.012],[88,.030],[100,.045],[115,.010],[135,-.030],[180,-.045]])
CF=dict(m1=dict(age=0,brow=1.0,th=.0042,beard=.10),m2=dict(age=.45,brow=1.0,th=.0052,beard=.45),m3=dict(age=1.,brow=.75,th=.0050,beard=.30),f1=dict(age=0,brow=.75,th=.0027,beard=0,blush=.55,lip=1.25),f2=dict(age=.75,brow=.55,th=.0030,beard=0,blush=.2),c1=dict(age=0,brow=.55,th=.0030,beard=0,blush=.8,lip=1.1))
rng=np.random.default_rng(5); HD={}; COL=[]; NRM=[]
for nm in [str(q) for q in D['names']]:
    j=D['j_'+nm]; c=CF[nm]; v=((D['v_'+nm]-j[1])*K).astype('f8'); eye=((j[2]-j[1])*K); eye[0]=abs(eye[0]); ey=eye[1]; age=c['age']; att=np.stack([D['mk_lips'],D['mk_eyelids'],D['mk_ears']],1); hv=len(v)
    x=np.hstack([v,att]); q=FH; x,q=cc(x,q); x,q=cc(x,q); t=tri(q); us=np.unique(t); mp=-np.ones(len(x),int); mp[us]=np.arange(len(us)); t=mp[t]; x=x[us]; p=x[:,:3].copy(); n=vnorm(p.astype('f4'),t); ax,y=np.abs(p[:,0]),p[:,1]; fr=ss(.0,.45,n[:,2])
    # 皱纹
    g=np.zeros(len(p)); wob=fbm((p*[38,9,9]).astype('f4').copy(),1.,3)
    if age>0:
        ln=lambda d,w: np.exp(-(d/w)**2)
        for i,yy in enumerate((.040,.050,.060)): g-=ln(y-(ey+yy+.0035*wob+.010*(ax/.05)**2*-.35),.0011)*ss(.050,.036,ax)*.00075*age*(1,.9,.6)[i]
        for a in (-.75,-.25,.25,.7): dx=ax-(eye[0]+.0195); dy=y-ey+.001; al=dx*np.cos(a)+dy*np.sin(a); ac=-dx*np.sin(a)+dy*np.cos(a); g-=ln(ac+.0012*np.sin(al*180),.0008)*ss(.0,.004,al)*ss(.024,.012,al)*.00065*age
        for i in range(2): g-=ln(y-(ey-.0115-.0055*i-.10*(ax-eye[0])**2*18),.0010)*ss(.016,.010,np.abs(ax-eye[0]))*.0005*age
    p+=n*g[:,None]; n=vnorm(p.astype('f4'),t); occ=ao(p,n,t); U=uvof(p); S=RES*2; r=np.hypot(p[:,0],p[:,2]+.012).astype('f4'); Z=np.full(S*S,-1.,'f4'); at=np.hstack([p,occ[:,None],x[:,3:],n]).astype('f4').copy(); O=np.zeros(S*S*at.shape[1],'f4'); Y.cyl(len(t),t.astype('i4').copy(),U.copy(),r,at.shape[1],at,S,S,Z,O); O=O.reshape(S,S,-1); Z=Z.reshape(S,S); ok=Z>0; _,ix=N.distance_transform_edt(~ok,return_indices=True); O=O[ix[0],ix[1]]; Z=Z[ix[0],ix[1]]
    P=O[...,:3]; X=np.abs(P[...,0]); Yy=P[...,1]; Zz=P[...,2]; oc=O[...,3]; lip,lid,ear=O[...,4],O[...,5],O[...,6]; fq=lambda f,o=4,k=(1,1,1),s=0: fbm((P.reshape(-1,3)*k+s).astype('f4').copy(),f,o).reshape(S,S); az=np.degrees(np.abs(np.arctan2(P[...,0],Zz+.012)))
    sk=np.array([.52,.315,.215]); col=np.broadcast_to(sk,(S,S,3)).copy(); col*=(1+.10*fq(22,4)+.07*fq(120,3,s=3))[...,None]
    y0_,y1_=(ey-.085,ey-.062) if nm[0]=='m' else (ey-.0735,ey-.054); mc=(X<.010)&(Zz>.05)&(Yy>y0_)&(Yy<y1_); bn=np.linspace(y0_,y1_,70); ib=np.digitize(Yy[mc],bn); ms=np.array([oc[mc][ib==q].mean() if (ib==q).any() else 9 for q in range(1,70)]); ms=ms-N.uniform_filter1d(ms,17); ym=float(bn[int(np.argmin(ms))]+(bn[1]-bn[0])/2); hw=.0235 if nm[0]!='c' else .019; qx=np.clip(X/hw,0,1); up=.0078*np.sqrt(np.clip(1-qx**1.7,0,1))-.0014*np.exp(-(X/.0035)**2); dn_=.0092*np.sqrt(np.clip(1-qx**2.2,0,1)); dy=Yy-ym; lip=ss(1.12,.86,np.where(dy>0,dy/np.maximum(up,1e-4),-dy/np.maximum(dn_,1e-4)))*(X<hw)*(Zz>.05); lip*=.92; slit=np.exp(-(dy/.0009)**2)*ss(1.02,.85,qx)*(Zz>.05);
    red=np.exp(-((X-.040)/.022)**2-((Yy-(ey-.030))/.020)**2)*(.35+c.get('blush',.25))+np.exp(-(X/.016)**2-((Yy-(ey-.030))/.016)**2)*ss(.075,.095,Zz)*.45+ear*.35; col*=1-red[...,None]*np.array([.02,.20,.20]); col*=1-.12*lid[...,None]*np.array([.6,1,.9])
    L=np.clip(lip,0,1)[...,None]; col=col*(1-L)+L*np.array([.47,.185,.150])*c.get('lip',1.)**np.array([1.,-.6,-.6])*(1+.16*fq(260,2,(1,.25,1)))[...,None]
    if age>0: sp=ss(.40,.55,fq(150,3,s=9)); col*=1-(sp*.08*age)[...,None]*np.array([.6,1,1.2]); col*=1-.06*age
    bd=c['beard']*ss(.010,-.008,Yy-(ym-.012)-1.1*np.maximum(X-.020,0))*ss(-.085,-.055,Yy)*ss(-.02,.03,Zz)+c['beard']*np.exp(-((Yy-(ym+.0135))/.0052)**2)*ss(.034,.022,X)*ss(.05,.07,Zz); st=ss(-.15,.35,fq(900,2,(1,.35,1))); col=mix(col,np.broadcast_to(np.array([.12,.11,.115]),col.shape),np.clip(bd*(.35+.55*st),0,.8)*(1-np.clip(lip*2,0,1)))
    # 睫毛线：眼珠边上那一圈
    ec=np.array([eye[0],eye[1],eye[2]]); de=np.sqrt((X-ec[0])**2+(Yy-ec[1])**2+(Zz-ec[2])**2); Me=((de<.0121)&(np.abs(X-ec[0])<.0185)).astype('f4'); up_=ss(-.0015,.0015,Yy-ey); g1=np.clip(N.gaussian_filter(Me,1.7)*2.1,0,1); g2=np.clip(N.gaussian_filter(np.roll(Me,3,0),(2.6,2.2))*2.4,0,1); wing=np.exp(-((Yy-ey-.0005-.10*(X-ec[0]-.015))/.0011)**2)*ss(.0125,.0145,X-ec[0])*ss(.0215,.0170,X-ec[0])*(Zz>.03); dk=np.maximum(g2*up_*(.92 if nm[0]=='f' else .82),np.maximum(g1*.42,wing*.6)); col*=1-dk[...,None]*np.array([.93,.96,.97]); col*=1-.72*slit[...,None]
    # 眉：一条弯弧，一笔笔毛
    s=np.clip((X-.0125)/.041,0,1); by=ey+.0205+.0050*np.sin(s*2.2+.15)-.0062*np.maximum(s-.62,0)/.38+(.0015 if nm[0]!='f' else .003); th=c['th']*(.55+.75*np.maximum(np.sin(np.clip(s*1.05+.12,0,1)*np.pi),0)**.6)*(1-.55*s); hair=fq(1.,2,(900,260,300)); br=ss(1.15,.55,np.abs(Yy-by)/th+.45*hair)*ss(.0085,.0135,X)*ss(.0575,.0500,X)*(Zz>.03)*c['brow']
    hl=np.interp(az,HL[:,0],HL[:,1])+(-.006 if nm[0]=='f' else 0)+(.012 if nm=='m3' else 0); sc=ss(-.004,.005,Yy-hl+.006*fq(1.,3,(420,90,420)))*(1-np.clip(ear*2,0,1)); al=np.clip(np.maximum(br*.92,sc),0,1)
    col*=(.30+.70*oc**1.0)[...,None]; col=mix(col,np.broadcast_to(np.array([.30,.30,.30]),col.shape)*(1+.5*fq(1.,2,(700,160,700)))[...,None]*(.4+.6*oc)[...,None],al)
    # 细节法线：半径图减去它自己的糊版
    uu=np.abs((np.arange(S)+.5)/S-.5)*2; aa=uu/(2.4-1.4*uu); mu=np.pi*.092*2.4/(2.4-1.4*uu)**2*2/S; vv=(np.arange(S)+.5)/S; mv=np.gradient(np.interp(vv,VK,YK)); mv=np.maximum(mv,1e-5); msy,msx=.00048*RES/S,.00050*RES/S; sg=.0052; h=Z-N.gaussian_filter(Z,(sg/msy,sg/msx),mode=('nearest','wrap')); h=np.clip(h,-.004,.004)+.00010*fq(420,2)*(1-al)+.00016*fq(1.,2,(900,200,900))*al; h=N.gaussian_filter(h,(.7,.7),mode=('nearest','wrap')); rd=O[...,7]*np.sin(np.arctan2(P[...,0],Zz+.012))+O[...,9]*np.cos(np.arctan2(P[...,0],Zz+.012)); fw=ss(.18,.55,rd); gx=(np.roll(h,-1,1)-np.roll(h,1,1))/(2*mu)[None,:]*fw; gy=np.gradient(h,axis=0)/mv[:,None]*fw; lim=lambda a: np.tanh(a*.9)*.95; nx,ny=-lim(gx),-lim(gy); ro=.62-.20*np.clip(lip*1.2,0,1)-.05*ss(.06,.1,Zz)+.2*al
    # 眼珠：左下角一小块
    yy,xx=np.mgrid[0:S,0:S]; ex,eyy=(xx/S-.06)/.045,(yy/S-.05)/.045; rr=np.hypot(ex,eyy); an=np.arctan2(eyy,ex); ir=np.array([.075,.036,.018])*(1+.7*ss(.2,.46,rr))[...,None]*(1+.35*np.sin(an*41+3*np.sin(an*7)))[...,None]; scl=np.array([.66,.60,.56])*(1-.55*ss(.55,1.1,rr))[...,None]*(1-.40*ss(-.1,.8,eyy))[...,None]; e=mix(scl,ir,ss(.53,.47,rr)); e=e*(1-.75*np.exp(-((rr-.50)/.045)**2))[...,None]; e=e*(1-.97*ss(.23,.18,rr))[...,None]; gl=ss(.085,.05,np.hypot(ex+.17,eyy-.20)); e=e*(1-gl[...,None])+gl[...,None]*.95; em=yy/S<B0-.004; col[em]=e[em]; al[em]=0; nx[em]=ny[em]=0; ro[em]=.12
    dn=lambda a: (a[::2,::2]+a[1::2,::2]+a[::2,1::2]+a[1::2,1::2])/4; COL.append(np.dstack([srgb(np.clip(dn(col),0,1)),1-dn(al)])); NRM.append(np.dstack([dn(nx)*.5+.5,dn(ny)*.5+.5,dn(ro)]))
    # 低模
    t0=tri(FH); u0=np.unique(t0); m0=-np.ones(hv,int); m0[u0]=np.arange(len(u0)); V0=v[u0]; T0=m0[t0]; nh=vnorm(p.astype('f4'),t); from_=__import__('scipy.spatial',fromlist=['cKDTree']).cKDTree(p); L=[]
    te=tri(FE); 
    for k,cnt in enumerate((2300,700,190)):
        a,b=simplify(V0.astype('f4'),T0.astype('i4'),cnt); _,w=from_.query(a); nn=nh[w]; uv=uvof(a); oo=occ[w]; ci=uv[b,0]; sh=(ci.max(1)-ci.min(1)>.5)[:,None]&(ci<.5); key=b*2+sh; uk,iv=np.unique(key,return_inverse=True); vi=uk//2; uvv=uv[vi].copy(); uvv[:,0]+=uk%2; a2,n2,b2,o2=a[vi],nn[vi],iv.reshape(b.shape),oo[vi]
        if k<2:
            for sd in (1,-1):
                ei=np.unique(te[(v[te][...,0].mean(1)*sd)>0]); ev=v[ei]; cc_=np.array([eye[0]*sd,eye[1],eye[2]]); R=np.linalg.norm(ev-cc_,axis=1).max(); mm=-np.ones(hv,int); mm[ei]=np.arange(len(ei)); et=mm[te[(v[te][...,0].mean(1)*sd)>0]]; en=(ev-cc_)/np.linalg.norm(ev-cc_,axis=1,keepdims=True)
                if k==1: ev,et=simplify(ev.astype('f4'),et.astype('i4'),36); en=(ev-cc_)/np.linalg.norm(ev-cc_,axis=1,keepdims=True)
                eu=np.stack([.06+.045*np.clip(en[:,0]*1.0,-1,1),.05+.045*np.clip(en[:,1],-1,1)],1); keep=(en[et][:,:,2].mean(1)>.15); et=et[keep]; b2=np.vstack([b2,et+len(a2)]); a2=np.vstack([a2,ev]); n2=np.vstack([n2,en]); uvv=np.vstack([uvv,eu]); o2=np.concatenate([o2,np.full(len(ev),.85)])
        L.append(dict(v=a2.astype('f4'),n=n2.astype('f4'),uv=uvv.astype('f4'),f=b2.astype('i4'),ao=o2.astype('f4')))
    HD[nm]=dict(L=L,eye=eye,neck=(j[0]-j[1])*K,top=float(v[:,1].max())); print(nm,'嘴',round(ym-ey,4),'高模',len(t),'低模',[len(q['f']) for q in L],'眼高',round(ey,3),'顶',round(HD[nm]['top'],3),flush=True)
pickle.dump(HD,open('build/folk_head.pkl','wb')); np.savez_compressed('build/faces.npz',c=np.array(COL,'f4'),n=np.array(NRM,'f4'),names=D['names'])
from PIL import Image
im=np.hstack([np.dstack([mix(q[...,:3],np.broadcast_to(np.array([.2,.16,.13]),q[...,:3].shape),(1-q[...,3])*.8)])[::-1] for q in COL[:3]]); im2=np.hstack([mix(q[...,:3],np.broadcast_to(np.array([.2,.16,.13]),q[...,:3].shape),(1-q[...,3])*.8)[::-1] for q in COL[3:]]); im3=np.hstack([q[::-1] for q in (NRM[0],NRM[2],NRM[4])]); Image.fromarray((np.clip(np.vstack([im,im2,im3]),0,1)*255).astype('u1')).save('build/faces.jpg',quality=90)
