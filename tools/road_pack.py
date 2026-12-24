"""山道打包：build/road.pkl + 烘好的光 → build/env3.bin/json（格式同 env_pack.py）。没烘过就先给一层假光"""
import sys,json,pickle,os,glob; sys.path.insert(0,'tools'); import numpy as np
from road import PATHS,GLADE
D=pickle.load(open('build/road.pkl','rb')); B={}
for f in glob.glob('build/bake_road_*.pkl'):
    if os.path.getmtime(f)>=os.path.getmtime('build/road.pkl') or '-old' in sys.argv: B.update(pickle.load(open(f,'rb')))
buf=bytearray(); J={}; AM,LM=1.6,6.; fake=[]
def put(a):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return o
def fill(f,n,x,bad):
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); x=x.copy(); bad=bad.copy()
    for _ in range(4):
        ok=~bad[e[:,1]]; s=np.zeros((n,x.shape[1])); c=np.zeros(n); np.add.at(s,e[ok,0],x[e[ok,1]]); np.add.at(c,e[ok,0],1); u=bad&(c>0); x[u]=s[u]/c[u][:,None]*.8; bad=bad&~u
    return x
def light(k,v,n,f):
    b=B.get(k)
    if b is None or len(b['sn'])!=len(v): fake.append(k); up=n[:,1:2]*.5+.5; return np.hstack([np.array([.30,.45,.80])*(.25+.75*up),np.zeros((len(v),3)),np.clip(n[:,1:2]*1.6,0,1)])
    x=np.hstack([b['sky']+b['moon']*2.4,b['lamp'],np.clip(b['sn'][:,None]/.30,0,1)]); bad=(b['sky'].max(1)<1e-4)&(b['lamp'].max(1)<1e-4); return fill(f,len(v),x,bad)
FL=[(f[0],f[1],f[2],f[3]) for f in D['J']['fly']]
def trod(v,sn):
    """石阶中间常有人走，雪薄"""
    for _,a,b,hw in FL: dx,dz=b[0]-a[0],b[1]-a[1]; L=np.hypot(dx,dz); dx/=L;dz/=L; x,z=v[:,0]-a[0],v[:,2]-a[1]; t=(x*dx+z*dz); o=np.abs(-x*dz+z*dx); y=a[2]+(b[2]-a[2])*t/L; k=(t>-.3)&(t<L+.3)&(o<hw)&(np.abs(v[:,1]-y)<.6); sn[k]*=(.30+.70*np.clip((o[k]-.7)/1.7,0,1))
    a,b,hw,_=D['J']['bridge']; dx,dz=b[0]-a[0],b[1]-a[1]; L=np.hypot(dx,dz); dx/=L;dz/=L; x,z=v[:,0]-a[0],v[:,2]-a[1]; t=(x*dx+z*dz); o=np.abs(-x*dz+z*dx); k=(t>0)&(t<L)&(o<hw)&(v[:,1]>-38.3); sn[k]*=(.35+.65*np.clip((o[k]-.35)/1.1,0,1)); return sn
def add(name,v,n,uv,f,c,l):
    v,n,uv=map(lambda a:np.asarray(a,float),(v,n,uv)); c=np.ones((len(v),3)) if c is None else c; n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); lo,hi=v.min(0),v.max(0); ct=(lo+hi)/2; h=float((hi-lo).max()/2); us=float(np.abs(uv).max()+1e-6)
    q=np.hstack([np.round((v-ct)/h*32767),np.round(l[:,6:7]*32767)]).astype('i2'); e=lambda x,m: np.round(np.sqrt(np.clip(x/m,0,1))*255).astype('u1'); one=np.full((len(v),1),255,'u1')
    J[name]=dict(n=len(v),i=int(f.size),c=[round(float(x),5) for x in ct],s=h,us=us,p=put(q),nr=put(np.hstack([np.round(n*127),np.zeros((len(n),1))]).astype('i1')),u=put(np.round(uv/us*32767).astype('i2')),co=put(np.hstack([np.round(np.clip(c/(1.2 if name.split('.')[-1] not in ('road','cloth') else 1),0,1)*255).astype('u1'),one])),ba=put(np.hstack([e(l[:,:3],AM),one])),bl=put(np.hstack([e(l[:,3:6],LM),one])),ix=put(np.asarray(f).astype('u4' if len(v)>65535 else 'u2').ravel()))
tot=0
for c,P in D['parts'].items():
    for m,(v,n,uv,f,co) in P.items():
        k=c+'.'+m; l=light(k,np.asarray(v),np.asarray(n),f); 
        if m=='block': l[:,6]=trod(np.asarray(v),l[:,6])
        add(k,v,n,uv,f,co,l); tot+=len(f)
for i,p in enumerate(D['pines']):
    for m,(v,n,uv,f,co) in p.items(): add(f'pine{i}.{m}',v,n,uv,f,co,np.zeros((len(v),7)))
D['J'].update(paths=[[n,[[round(float(q),2) for q in p] for p in P],w] for n,P,w in PATHS],glade=[list(g) for g in GLADE],
    # 歇脚的红绳结：名字, x, z, 起身时脸朝哪（度）
    knots=[['foot',-34.2,221.6,150],['rest',-29.6,193.2,150],['hut',-38.6,176.4,150],['mouth',17.6,136.2,200],['tomb',-31.4,111.6,180],['half',-10.2,84.2,200],['fore',-7.6,47.6,180]])
J['_road']=D['J']; J['_scale']=[AM,LM]; open('build/env3.bin','wb').write(buf); json.dump(J,open('build/env3.json','w'),separators=(',',':'),ensure_ascii=False); print('env3',len(buf)//1024,'KB',tot,'三角；还没烘光的',len(fake),fake[:6])
