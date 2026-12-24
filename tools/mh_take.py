"""从 MakeHuman/MPFB2 的底模（CC0 1.0 公有领域）里取出头、眼珠和手，调成东方人的脸，存成自己的数组。
   .venv/bin/python -I tools/mh_take.py <mpfb2 数据目录>  → build/mh/parts.npz"""
import sys,gzip,json,os,io,numpy as np
from PIL import Image
B=sys.argv[1]; OUT=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'build/mh/parts.npz')
V=[];VT=[];F=[];FT=[];G=[];g=''
for l in open(B+'/3dobjs/base.obj'):
    if l.startswith('v '): V.append([float(q) for q in l.split()[1:4]])
    elif l.startswith('vt '): VT.append([float(q) for q in l.split()[1:3]])
    elif l.startswith('g '): g=l[2:].strip()
    elif l.startswith('f '):
        c=[q.split('/') for q in l.split()[1:]]; F.append([int(q[0])-1 for q in c]+([int(c[2][0])-1] if len(c)==3 else [])); FT.append([int(q[1])-1 for q in c]+([int(c[2][1])-1] if len(c)==3 else [])); G.append(g)
V=np.array(V); VT=np.array(VT); F=np.array(F); FT=np.array(FT); G=np.array(G); print(V.shape,F.shape,set(G[:3]))
def T(p):
    o=np.zeros_like(V); f=B+'/targets/'+p+'.target.gz'
    for l in gzip.open(f,'rt'):
        q=l.split()
        if len(q)==4 and not l.startswith('#'): o[int(q[0])]=[float(a) for a in q[1:]]
    return o
grp=json.load(open(B+'/mesh_metadata/basemesh_vertex_groups.json'))
def ids(k):
    r=grp[k]; o=[]
    for q in r: o+=list(range(q[0],q[1]+1)) if isinstance(q,(list,tuple)) else [q]
    return np.array(o)
def mask(n):
    a=np.asarray(Image.open(B+f'/textures/mpfb_{n}.jpg').convert('L')).astype(float)/255; h,w=a.shape; x=np.clip((VT[:,0]*w).astype(int),0,w-1); y=np.clip(((1-VT[:,1])*h).astype(int),0,h-1); vt=a[y,x]; o=np.zeros(len(V)); c=np.zeros(len(V)); np.add.at(o,F.ravel(),vt[FT.ravel()]); np.add.at(c,F.ravel(),1); return o/np.maximum(c,1)
MK={n:mask(n) for n in ('lips','eyelids','ears','inside-mouth','fingernails','face')}
body=G=='body'; J=lambda v,k: v[ids('joint-'+k)].mean(0)
jn,jh=J(V,'neck'),J(V,'head'); print('脖',jn.round(3),'头',jh.round(3),'眼',J(V,'l-eye').round(3),'手',J(V,'l-hand').round(3),'顶',V[ids('body')][:,1].max())
r=np.hypot(V[:,0],V[:,2]-jn[2]); keep=(V[:,1]>jn[1]-.55)&((r<1.02)|(V[:,1]>jn[1]+.55)); fh=body&keep[F].all(1)&~(MK['inside-mouth'][F].mean(1)>.35)
# 嘴里头那一圈不要
FH=F[fh]; FE=F[(G=='helper-l-eye')|(G=='helper-r-eye')]
wj=json.load(open(B+'/rigs/standard/weights.default.json')); W=wj.get('weights',wj); hb=[k for k in W if ('finger' in k or 'wrist' in k or 'metacarpal' in k or 'hand' in k) and (k.endswith('.L') or '.L' in k)]; print(len(hb),hb[:30])
w=np.zeros((len(V),len(hb)))
for j,k in enumerate(hb):
    for i,q in W[k]: w[int(i),j]=q
lo=J(V,'l-elbow'); lh=J(V,'l-hand'); ax=(lh-lo)/np.linalg.norm(lh-lo); d=(V-lh)@ax; hk=(w.sum(1)>.02)&(V[:,0]>0); fd=body&hk[F].all(1)&(d[F].min(1)>-.45); FD=F[fd]; print('头面',len(FH),'眼面',len(FE),'手面',len(FD))
rig=json.load(open(B+'/rigs/standard/rig.default.json')); RB=rig.get('bones',rig); print(list(RB[hb[1]].items())[:4] if hb[1] in RB else list(RB)[:5])
E=['macrodetails/asian-%s-%s','macrodetails/universal-%s-%s-%s-%s']
def make(sex,ages,mus='averagemuscle',wt='averageweight',extra=()):
    v=V.copy()
    for a,k in ages.items(): v+=k*(T(E[0]%(sex,a))+T(E[1]%(sex,a,mus,wt)))
    for p,k in extra: v+=k*T(p)
    return v
LR=lambda n,k: [('%s/%s-%s'%(n.split('/')[0],s,n.split('/')[1]),k) for s in 'lr']

# 六张脸：[名, 性别, {年龄:份量}, 肌肉, 胖瘦, 捏脸]
HEADS=[
 ('m1','male',{'young':1.},'averagemuscle','averageweight',[('nose/nose-scale-horiz-incr',.35),('head/head-oval',.3),('mouth/mouth-lowerlip-volume-incr',.2)]+LR('cheek/cheek-bones-incr',.35)),
 ('m2','male',{'young':.62,'old':.38},'averagemuscle','maxweight',[('nose/nose-scale-horiz-incr',.8),('head/head-square',.45),('head/head-fat-incr',.35),('chin/chin-width-incr',.4),('mouth/mouth-laugh-lines-in',.5)]+LR('cheek/cheek-volume-incr',.4)),
 ('m3','male',{'young':.18,'old':.82},'minmuscle','minweight',[('nose/nose-scale-horiz-incr',.45),('head/head-rectangular',.4),('mouth/mouth-laugh-lines-in',.8),('mouth/mouth-lowerlip-volume-decr',.5)]+LR('cheek/cheek-volume-decr',.6)+LR('cheek/cheek-bones-incr',.7)+LR('eyes/eye-bag-incr',.6)),
 ('f1','female',{'young':1.},'averagemuscle','averageweight',[('head/head-oval',.55),('nose/nose-scale-vert-decr',.2),('mouth/mouth-scale-horiz-decr',.25),('chin/chin-width-decr',.3)]),
 ('f2','female',{'young':.40,'old':.60},'averagemuscle','averageweight',[('head/head-round',.55),('nose/nose-scale-horiz-incr',.45),('mouth/mouth-laugh-lines-in',.6)]+LR('eyes/eye-bag-incr',.35)),
 ('c1','male',{'child':.85,'young':.15},'averagemuscle','averageweight',[('head/head-round',.4)]),
]
hv=np.unique(np.concatenate([FH.ravel(),FE.ravel()])); hn=np.unique(FD); o=dict(hv=hv,hn=hn,FH=np.searchsorted(hv,FH),FE=np.searchsorted(hv,FE),FD=np.searchsorted(hn,FD),HW=w[hn],hb=np.array(hb),**{'mk_'+k.replace('-','_'):m[hv] for k,m in MK.items()},nail=MK['fingernails'][hn],names=np.array([h[0] for h in HEADS]))
fj=[f'finger-{a}-{b}' for a in range(1,6) for b in range(1,5)]
for n,sx,ag,mu,wt,ex in HEADS:
    bad=[p for p,_ in ex if not os.path.exists(B+'/targets/'+p+'.target.gz')]; assert not bad,bad
    v=make(sx,ag,mu,wt,ex); o['v_'+n]=v[hv]; o['j_'+n]=np.array([J(v,k) for k in ('neck','head','l-eye','r-eye','mouth','jaw')]); print(n,'脖',o['j_'+n][0].round(2),'头',o['j_'+n][1].round(2),'眼',o['j_'+n][2].round(2),'顶',v[hv][:,1].max().round(2))
for n,sx,ag in (('hm','male',{'young':.8,'old':.2}),('hf','female',{'young':1.})):
    v=make(sx,ag); o['h_'+n]=v[hn]; o['hj_'+n]=np.array([J(v,'l-hand'),J(v,'l-elbow')]+[J(v,'l-'+k) for k in fj])
np.savez_compressed(OUT,**o); print({k:getattr(a,'shape',0) for k,a in o.items()})
