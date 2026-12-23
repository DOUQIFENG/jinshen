"""铜人堂打包：每种材质一个网格，带烘好的光 → build/raw/env2.*。python tools/hall2_pack.py && node tools/mesh.mjs env2"""
import sys,json,pickle,os; sys.path.insert(0,'tools'); import numpy as np
D=pickle.load(open('build/hall2.pkl','rb')); B=pickle.load(open('build/bake_hall2.pkl','rb')); buf=bytearray(); J={}; AM,LM=1.6,6.
def put(a):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return o
def fill(f,n,x,bad):
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); x=x.copy(); bad=bad.copy()
    for _ in range(5):
        ok=~bad[e[:,1]]; s=np.zeros((n,x.shape[1])); c=np.zeros(n); np.add.at(s,e[ok,0],x[e[ok,1]]); np.add.at(c,e[ok,0],1); u=bad&(c>0); x[u]=s[u]/c[u][:,None]*.85; bad=bad&~u
    return x
def light(k,f,n):
    b=B[k]; x=np.hstack([b['sky']*3.2+b['moon']*24,b['lamp']*1.5,np.zeros((n,1))]); return fill(f,n,x,(b['sky'].max(1)<1e-4)&(b['lamp'].max(1)<1e-4))
def add(name,p,l):
    v,n,uv,f,c=p; c=np.ones((len(v),3)) if c is None else c; n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); lo,hi=v.min(0),v.max(0); ct=(lo+hi)/2; h=float((hi-lo).max()/2); us=float(np.abs(uv).max()+1e-6)
    q=np.hstack([np.round((v-ct)/h*32767),np.round(l[:,6:7]*32767)]).astype('i2'); e=lambda x,m: np.round(np.sqrt(np.clip(x/m,0,1))*255).astype('u1'); one=np.full((len(v),1),255,'u1')
    J[name]=dict(n=len(v),i=int(f.size),c=[round(float(x),5) for x in ct],s=h,us=us,p=put(q),nr=put(np.hstack([np.round(n*127),np.zeros((len(n),1))]).astype('i1')),u=put(np.round(uv/us*32767).astype('i2')),co=put(np.hstack([np.round(np.clip(c,0,1)*255).astype('u1'),one])),ba=put(np.hstack([e(l[:,:3],AM),one])),bl=put(np.hstack([e(l[:,3:6],LM),one])),ix=put(f.astype('u4' if len(v)>65535 else 'u2').ravel())); print(name,len(v),f.shape[0],'uv',round(us,1))
for m,p in D['hall'].items(): n=len(p[0]); add('hall.'+m,p,light(m,p[3],n) if m in B else np.zeros((n,7)))
for m,p in D['shell'].items(): add('shell',p,np.zeros((len(p[0]),7)))
for m,p in D['tower'].items(): n=len(p[0]); l=np.zeros((n,7)); l[:,:3]=np.array([.05,.08,.14])*(.5+.5*np.clip(-p[1][:,:1]*.8+.3,0,1)); l[:,6]=1; add('tower.'+m,p,l)
for i,d in D['door'].items():
    for m,p in d['m'].items(): n=len(p[0]); l=np.zeros((n,7)); l[:,:3]=[.010,.016,.028]; l[:,3:6]=np.array([.10,.045,.016])*np.where(p[1][:,2:3]<-.5,1.6,.6); add(f'door{i}.{m}',p,l)
J['_door']=[D['door'][i]['p'] for i in D['door']]; J['_win']=[[float(x) for x in w] for w in D['win']]; J['_const']=D['const']; J['_scale']=[AM,LM]
os.makedirs('build/raw',exist_ok=True); open('build/raw/env2.bin','wb').write(buf); json.dump(J,open('build/raw/env2.json','w'),separators=(',',':')); print('env2',len(buf)//1024,'KB')
