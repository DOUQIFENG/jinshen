"""场景打包：每种材质一个网格。位置 int16+露天度，法线，uv int16，底色，天光，灯光"""
import sys,json,pickle; sys.path.insert(0,'tools'); import numpy as np
from sdf import *
H=pickle.load(open('build/hall.pkl','rb')); FA=pickle.load(open('build/hall_far.pkl','rb')); G=pickle.load(open('build/ground.pkl','rb')); B={}
for w in ('near1','near2','far','terrain'): B.update(pickle.load(open(f'build/bake_{w}.pkl','rb')))
buf=bytearray(); J={}
def put(a):
    while len(buf)%4: buf.append(0)
    o=len(buf); buf.extend(a.tobytes()); return o
def fill(f,n,x,bad):
    """埋在别的东西里的点是黑的：用邻居补"""
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); e=np.vstack([e,e[:,::-1]]); x=x.copy(); bad=bad.copy()
    for _ in range(4):
        ok=~bad[e[:,1]]; s=np.zeros((n,x.shape[1])); c=np.zeros(n); np.add.at(s,e[ok,0],x[e[ok,1]]); np.add.at(c,e[ok,0],1); u=bad&(c>0); x[u]=s[u]/c[u][:,None]*.8; bad=bad&~u
    return x
def light(k,f,v):
    b=B[k]; sky=b['sky']*np.array([.36,.55,1.])*0+b['sky']+b['moon']*2.4; x=np.hstack([sky,b['lamp'],np.clip(b['sn'][:,None]/.30,0,1)]); bad=(b['sky'].max(1)<1e-4)&(b['lamp'].max(1)<1e-4); return fill(f,len(v),x,bad)
AM,LM=1.6,6.
def add(name,parts,uvq=16.):
    v,n,uv,f,c,l=[],[],[],[],[],[]; o=0
    for (pv,pn,pu,pf,pc),pl in parts: v.append(pv);n.append(pn);uv.append(pu);f.append(pf+o);c.append(np.ones((len(pv),3)) if pc is None else pc);l.append(pl);o+=len(pv)
    v,n,uv,f,c,l=map(np.vstack,(v,n,uv,f,c,l)); n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); lo,hi=v.min(0),v.max(0); ct=(lo+hi)/2; h=float((hi-lo).max()/2); us=float(np.abs(uv).max()+1e-6)
    q=np.hstack([np.round((v-ct)/h*32767),np.round(l[:,6:7]*32767)]).astype('i2'); e=lambda x,m: np.round(np.sqrt(np.clip(x/m,0,1))*255).astype('u1'); one=np.full((len(v),1),255,'u1')
    J[name]=dict(n=len(v),i=int(f.size),c=[round(float(x),5) for x in ct],s=h,us=us,p=put(q),nr=put(np.hstack([np.round(n*127),np.zeros((len(n),1))]).astype('i1')),u=put(np.round(uv/us*32767).astype('i2')),co=put(np.hstack([np.round(np.clip(c,0,1)*255).astype('u1'),one])),ba=put(np.hstack([e(l[:,:3],AM),one])),bl=put(np.hstack([e(l[:,3:6],LM),one])),ix=put(f.astype('u4' if len(v)>65535 else 'u2').ravel())); print(name,len(v),f.shape[0],'uv',round(us,1))
near={}
for g in ('hall','yard'):
    for m,p in H[g].items(): near.setdefault(m,[]).append((p,light(g+'.'+m,p[3],p[0])))
for m,ps in near.items(): add('near.'+m,ps)
add('floor',[(G['yard'],light('yard.floor',G['yard'][3],G['yard'][0]))])
for m,p in FA['hall'].items(): add('far.'+m,[(p,light('far.'+m,p[3],p[0]))])
add('snow',[(G['terrain'],light('terr.snow',G['terrain'][3],G['terrain'][0]))])
for m,p in G['stairs'].items(): add('stairs.'+m,[(p,light('stairs.'+m,p[3],p[0]))])
for i,p in enumerate(G['pines']):
    for m,q in p.items():
        q=(q[0],q[1],q[2],q[3],np.ones((len(q[0]),3)) if q[4].ndim==1 else q[4]); add(f'pine{i}.{m}',[(q,np.zeros((len(q[0]),7)))])
D=pickle.load(open('build/door.pkl','rb')); J['_door']=[]
for i,d in enumerate(D):
    for m,p in d['m'].items():
        n=len(p[0]); L=np.zeros((n,7)); L[:,:3]=np.array([.05,.08,.14])*(.6+.4*(p[1][:,1:2]>-.5)); f=np.clip(p[1][:,2:3],0,1); L[:,3:6]=np.array([.30,.115,.040])*(.25+.75*f); add(f'door{i}.{m}',[(p,L)])
    J['_door'].append([d['c'],d['h']])
J['_halls']=[[float(x) for x in h] for h in G['halls']]; J['_lamps']=G['lamps']; J['_trees']=G['trees']; J['_scale']=[AM,LM]
open('build/env.bin','wb').write(buf); json.dump(J,open('build/env.json','w'),separators=(',',':')); print('env',len(buf)//1024,'KB')
