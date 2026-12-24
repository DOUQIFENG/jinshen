# 把浏览器拍好的树的画片拼成两张大图：imp_c（上颜色下透明度）、imp_n（法线 xy，朝上的一面）
import json, numpy as np
from PIL import Image
from scipy import ndimage as nd
J=json.load(open('web/assets/w/imp.json')); N=256; GX,GY=8,6; C=np.zeros((GY*N,GX*N,3),'f4'); A=np.zeros((GY*N,GX*N),'f4'); M=np.zeros((GY*N,GX*N,3),'f4'); M[...,:]=(.5,.5,.5)
def tile(p):
    a=np.asarray(Image.open(p).convert('RGBA'),'f4')/255; k=a.shape[0]//N; al=(a[...,3]>.5).astype('f4'); s=lambda x:x.reshape(N,k,N,k,-1).mean((1,3)); w=s(al)[...,0]; c=s(a[...,:3]*al[...,None])/np.maximum(w,1e-4)[...,None]
    m=w>.02; i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); return c[i[0],i[1]],w
for n,k in enumerate(J['k']):
    for v in (0,1):
        q=n*2+v; y,x=divmod(q,GX); s=np.s_[y*N:y*N+N,x*N:x*N+N]; c,w=tile(f'build/imp/{k}_{v}_0.png'); w[:1]=w[-1:]=0; w[:,:1]=w[:,-1:]=0
        c=nd.gaussian_filter(c,(.0,.0,0)); C[s]=c; A[s]=np.clip(w*1.15,0,1); M[s]=tile(f'build/imp/{k}_{v}_1.png')[0]
Image.fromarray((np.vstack([C,np.repeat(A[...,None],3,2)])*255+.5).astype('u1')).save('web/assets/w/imp_c.webp',quality=80,method=5); Image.fromarray((M*255+.5).astype('u1')).save('web/assets/w/imp_n.webp',quality=72,method=5)
bg=np.array([.5,.6,.7]); Image.fromarray(((C*A[...,None]+bg*(1-A[...,None]))*255).astype('u1')).save('build/imp.jpg',quality=88); import os; print([os.path.getsize('web/assets/w/'+f)//1024 for f in ('imp_c.webp','imp_n.webp')],'KB')
