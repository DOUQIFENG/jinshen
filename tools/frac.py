"""把低模按 Voronoi 切成块；断面贴到图集里的泥板区域"""
import numpy as np, manifold3d as MF
def solid(v,n,uv,f,orig):
    _,first,inv=np.unique(orig,return_index=True,return_inverse=True); frm=np.nonzero(first[inv]!=np.arange(len(v)))[0]; m=MF.Mesh(vert_properties=np.hstack([v,n,uv]).astype('f4'),tri_verts=f.astype('u4'),merge_from_vert=frm.astype('u4'),merge_to_vert=first[inv][frm].astype('u4')); return MF.Manifold(m)
def fracture(v,n,uv,f,orig,N,rect,seed=1,inside=None,minvol=.0015,span=1.6):
    S=solid(v,n,uv,f,orig)
    if S.status()!=MF.Error.NoError or S.volume()<=0: raise RuntimeError(f'不是实体 {S.status()} {S.volume()}')
    src=S.to_mesh().run_original_id; rng=np.random.default_rng(seed); lo,hi=v.min(0),v.max(0); C=[]
    while len(C)<N*14:
        q=rng.uniform(lo,hi,(N*40,3)); q=q if inside is None else q[inside(q)<-.02]; C+=list(q)
    C=np.array(C[:N*14]); P=[C[0]]
    for i in range(N-1): d=np.min([np.linalg.norm(C-p,axis=1) for p in P],0)*rng.uniform(.75,1.0,len(C)); P.append(C[d.argmax()])
    P=np.array(P); out=[]
    for i in range(N):
        c=S
        for j in range(N):
            if j==i: continue
            d=P[i]-P[j]; l=np.linalg.norm(d); d=d/l+rng.normal(0,.0,3); c=c.trim_by_plane(tuple(d),float(d@((P[i]+P[j])/2)))
            if c.is_empty(): break
        if c.is_empty(): continue
        for q in c.decompose():
            if q.volume()<minvol: continue
            out.append(emit(q,src,rect,rng,span))
    return out
def emit(q,src,rect,rng,span):
    m=q.to_mesh(); vp=np.asarray(m.vert_properties); t=np.asarray(m.tri_verts).astype(int); ri=np.asarray(m.run_index); ro=np.asarray(m.run_original_id); cap=np.ones(len(t),bool)
    for a in range(len(ro)):
        if ro[a] in src: cap[ri[a]//3:ri[a+1]//3]=False
    z=np.linalg.norm(vp[:,3:6],axis=1)<.05; cap|=z[t].all(1)                          # 切面顶点没有法线：按这个认断面
    p=vp[:,:3]; o=t[~cap]; u,i=np.unique(o,return_inverse=True); V=[p[u]]; Nn=[vp[u,3:6]]; U=[vp[u,6:8]]; F=[i.reshape(-1,3)] if len(o) else []; k=len(u); nout=k; T=t[cap]
    if len(T):
        a,b,c=p[T[:,0]],p[T[:,1]],p[T[:,2]]; g=np.cross(b-a,c-a); g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-12); key=np.round(g*50).astype(int); _,lab=np.unique(key,axis=0,return_inverse=True); lab=lab.ravel()
        for L in range(lab.max()+1):
            s=T[lab==L]; u,i=np.unique(s,return_inverse=True); nn=g[lab==L].mean(0); nn/=np.linalg.norm(nn)+1e-9; x=np.cross(nn,[.3,.8,.52]); x/=np.linalg.norm(x)+1e-9; y=np.cross(nn,x); w=np.stack([p[u]@x,p[u]@y],1); lo,hi=w.min(0),w.max(0); e=max((hi-lo).max(),1e-6); sc=min(1/span,1/e); r=(hi-lo)*sc; off=rng.uniform(0,1,2)*np.maximum(1-r,0); q2=(w-lo)*sc+off
            V.append(p[u]); Nn.append(np.tile(nn,(len(u),1))); U.append(rect[0]+q2*(rect[1]-rect[0])); F.append(i.reshape(-1,3)+k); k+=len(u)
    v=np.vstack(V).astype('f4'); D=np.random.default_rng(0).normal(size=(22,3)); h=np.unique((v@D.T).argmax(0)); bb=q.bounding_box(); c=v[np.unique(t)].mean(0) if 0 else v.mean(0)
    h2=np.unique(np.concatenate([h,(v@np.vstack([np.eye(3),-np.eye(3)]).T).argmax(0)])); vol=q.volume(); hv=v[h2]; c=(hv.max(0)+hv.min(0))/2
    n=np.vstack(Nn); n=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); return dict(v=v-c,n=n.astype('f4'),uv=np.vstack(U).astype('f4'),f=np.vstack(F).astype('i4'),c=c,h=hv-c,vol=float(vol),nout=nout)
