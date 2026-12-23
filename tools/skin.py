"""通用蒙皮：骨段距离初分，再沿网格扩散"""
import numpy as np, scipy.sparse as S
def dseg(p,a,b): a=np.asarray(a,float); b=np.asarray(b,float); d=b-a; t=np.clip((p-a)@d/max(d@d,1e-9),0,1); return np.linalg.norm(p-a-t[:,None]*d,axis=1)
def skin(v,f,seg,sharp=(),it=30,sit=6):
    """seg: {骨: (a,b,r)}；名字以 L/R 结尾的只认自己那半边"""
    B=list(seg); n=len(v); D=np.zeros((n,len(B)))
    for i,q in enumerate(B):
        a,b,r=seg[q]; d=dseg(v,a,b)/r; x=1 if q[-1]=='L' else -1 if q[-1]=='R' else 0; D[:,i]=d+(np.where(v[:,0]*x<-.003,4,0) if x else 0)
    A=S.coo_matrix((np.ones(len(f)*3),(f.ravel(),np.roll(f,1,1).ravel())),(n,n)).tocsr(); A=((A+A.T)>0).astype('f4'); A=S.diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    w=np.zeros((n,len(B)),'f4'); w[np.arange(n),D.argmin(1)]=1; w0=None
    for k in range(it):
        w=.35*w+.65*(A@w)
        if k==sit: w0=w.copy()
    fi=[i for i,q in enumerate(B) if q in sharp]
    if fi: m=np.clip(w0[:,fi].sum(1)*1.3,0,1)[:,None]; w=w*(1-m)+w0*m
    return w
def top4(w): o=np.argsort(-w,1)[:,:4]; return o,np.take_along_axis(w,o,1)
