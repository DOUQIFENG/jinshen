"""距离场雕刻的 Python 外壳：拼图元、出网格、展 UV、烘焙贴图"""
import ctypes as C, numpy as np, os
from skimage import measure
L = C.CDLL(os.path.join(os.path.dirname(__file__), '../build/libsdf.so'))
PD = np.dtype([('type','i4'),('op','i4'),('mat','i4'),('pad','i4'),('k','f4'),('m','f4',12),('p','f4',12)])
fp = lambda a: a.ctypes.data_as(C.c_void_p)
ELL, CONE, BOX, TOR, CYL, PLANE, CLOTH, MUS = range(8)
ADD, SUB, INT, PAINT, GROOVE, RIDGE, SWELL = range(7)
def rx(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def eul(r): return ry(r[1]) @ rx(r[0]) @ rz(r[2])
def y_to(d):
    d=np.asarray(d,float); d=d/np.linalg.norm(d); a=np.array([0,1,0.]); v=np.cross(a,d); c=a@d
    if c<-.9999: return rx(180)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
class Sculpt:
    def __init__(s): s.P=[]; s.T=[(np.eye(3),np.zeros(3))]
    def push(s,t=(0,0,0),r=(0,0,0)): R0,t0=s.T[-1]; s.T.append((R0@eul(r), R0@np.asarray(t,float)+t0)); return s
    def pop(s): s.T.pop(); return s
    def add(s,ty,c,R,p,k=.02,mat=0,op=ADD,mir=False,h=0,w=0,rgh=0,lim=None):
        R0,t0=s.T[-1]; Rw=R0@R; tw=R0@np.asarray(c,float)+t0; pp=np.zeros(12,'f4'); pp[:len(p)]=p
        if lim is not None: pp[8:12]=lim
        if op in(GROOVE,RIDGE,SWELL): pp[6]=h; pp[7]=w
        for fl in ((1,-1) if mir else (1,)):
            Ri=Rw.T@np.diag([fl,1,1]); q=np.zeros((),PD); q['type']=ty; q['op']=op; q['mat']=mat; q['k']=k; q['pad']=int(rgh*1000); q['m']=np.hstack([Ri,(-Rw.T@tw)[:,None]]).astype('f4').ravel(); q['p']=pp; s.P.append(q)
        return s
    def ell(s,c,r,rot=(0,0,0),**o): r=(r,)*3 if np.isscalar(r) else r; return s.add(ELL,c,eul(rot),r,**o)
    def cone(s,a,b,r1,r2,flat=1,**o): a=np.asarray(a,float); b=np.asarray(b,float); d=b-a; h=np.linalg.norm(d); r2=min(max(r2,r1-h*.98),r1+h*.98); return s.add(CONE,a,y_to(d),[r1,r2,h,flat],**o)
    def chain(s,pts,rs,**o):
        for i in range(len(pts)-1): s.cone(pts[i],pts[i+1],rs[i],rs[i+1],**o)
        return s
    def curve(s,pts,rs,n=14,**o): p,r=spline(pts,rs,n); return s.chain(p,r,**o)
    def box(s,c,h,r=.01,rot=(0,0,0),**o): return s.add(BOX,c,eul(rot),[*h,r],**o)
    def tor(s,c,R,r,rot=(0,0,0),sy=1,zs=1,**o): return s.add(TOR,c,eul(rot),[R,r,sy,1/zs**2],**o)
    def cyl(s,c,r1,r2,h,rr=.01,rot=(0,0,0),zs=1,**o): return s.add(CYL,c,eul(rot),[r1,r2,h,rr,1/zs**2],**o)
    def cloth(s,c,r1,r2,h,n=9,dp=.02,tw=.3,zs=1,wall=0,rot=(0,0,0),**o): return s.add(CLOTH,c,eul(rot),[r1,r2,h,n,dp,tw,zs,wall],**o)
    def mus(s,a,c,b,r,n=None,zs=1.,pk=.45,**o):
        """纺锤肌肉：a 起点，c 止点，b 是中段往外鼓出去的向量，r=(起,肚,止) 半径，n 是被压扁的方向"""
        a=np.asarray(a,float); c=np.asarray(c,float); b=(a+c)/2+2*np.asarray(b,float)-a; d=c-a; h=np.linalg.norm(d); y=d/h
        if n is None: n=np.cross(d,b); n=n if np.linalg.norm(n)>1e-6 else np.cross(y,[.3,.2,.9])
        n=np.asarray(n,float); z=n-(n@y)*y; z/=np.linalg.norm(z); R=np.stack([np.cross(y,z),y,z],1); q=R.T@b; return s.add(MUS,a,R,[h,*r,zs,pk,0,0,*q],**o)
    def plane(s,n,o,**k): n=np.asarray(n,float); n=n/np.linalg.norm(n); return s.add(PLANE,(0,0,0),np.eye(3),[*n,float(n@np.asarray(o,float))],**k)
    def arr(s): return np.array(s.P,PD)
    def field(s,p):
        a=s.arr(); p=np.ascontiguousarray(p,'f4'); d=np.zeros(len(p),'f4'); m=np.zeros(len(p),'i4'); L.points(fp(a),len(a),fp(p),C.c_long(len(p)),fp(d),fp(m)); return d,m
    def mesh(s,lo,hi,step,extra=None):
        a=s.arr(); lo=np.asarray(lo,'f4'); n=np.ceil((np.asarray(hi)-lo)/step).astype(int)+1; o=np.zeros(n,'f4'); L.grid(fp(a),len(a),fp(lo),C.c_float(step),*map(int,n),fp(o))
        if extra is not None: o=extra(o,lo,step)
        v,f,_,_=measure.marching_cubes(o,0.0); v=v.astype('f4')*step+lo; return v,f[:,::-1].astype('i4') if signed(v,f)<0 else f.astype('i4')
def signed(v,f): a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; return float(np.einsum('ij,ij->',a,np.cross(b,c)))
def spline(pts,rs,n):
    P=np.asarray(pts,float); r=np.asarray(rs,float); m=len(P); t=np.linspace(0,m-1,n); i=np.clip(t.astype(int),0,m-2); u=(t-i)[:,None]; q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); a,b,c,d=q[i],q[i+1],q[i+2],q[i+3]
    return .5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3), np.interp(t,np.arange(m),r)
def fbm(p,f=1.,o=4,g=.5): p=np.ascontiguousarray(p,'f4'); r=np.zeros(len(p),'f4'); L.fbm(fp(p),C.c_long(len(p)),C.c_float(f),o,C.c_float(g),fp(r)); return r
def worley(p,f=1.): p=np.ascontiguousarray(p,'f4'); n=len(p); a,b,c=np.zeros(n,'f4'),np.zeros(n,'f4'),np.zeros(n,'f4'); L.worley(fp(p),C.c_long(n),C.c_float(f),fp(a),fp(b),fp(c)); return a,b,c
def vnorm(v,f):
    n=np.zeros_like(v,'f8'); a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; g=np.cross(b-a,c-a)
    for k in range(3): np.add.at(n,f[:,k],g)
    return (n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)).astype('f4')
def biggest(v,f,keep=1,minf=200):
    import scipy.sparse as S, scipy.sparse.csgraph as G
    n=len(v); e=np.vstack([f[:,[0,1]],f[:,[1,2]]]); k,l=G.connected_components(S.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),False); c=np.bincount(l[f[:,0]],minlength=k); ok=(c>=minf)
    m=ok[l[f[:,0]]]; f=f[m]; u,i=np.unique(f,return_inverse=True); return v[u],i.reshape(f.shape).astype('i4')
def simplify(v,f,n):
    import fast_simplification as Q
    if len(f)<=n: return v,f
    a,b=Q.simplify(v.astype('f4'),f.astype('i4'),target_reduction=1-n/len(f),agg=4); return a.astype('f4'),b.astype('i4')
def unwrap(meshes,res,pad=4,rot=True,scale=None,warp=None):
    """多个网格展到同一张图：返回 [(v,n,uv,f,orig)]；warp 把要多分像素的地方先放大再展"""
    import xatlas
    A=xatlas.Atlas()
    for i,(v,f) in enumerate(meshes): A.add_mesh((((warp[i](v) if warp and warp[i] else v))*(scale[i] if scale else 1)).astype('f4').copy(order='C'),f.astype('u4'),vnorm(v,f))
    c=xatlas.ChartOptions(); c.max_iterations=2; c.normal_deviation_weight=1.5; c.max_cost=3.; o=xatlas.PackOptions(); o.resolution=res; o.padding=pad; o.bilinear=True; o.rotate_charts=True; o.create_image=False; A.generate(c,o); out=[]
    for i,(v,f) in enumerate(meshes): vm,idx,uv=A[i]; n=vnorm(v,f); out.append((v[vm].astype('f4'),n[vm],uv.astype('f4').copy(order='C'),idx.astype('i4').copy(order='C'),vm))
    return out,(A.width,A.height,A.utilization)
class Maps:
    def __init__(s,res): s.res=res; n=res*res; s.pos=np.zeros((n,3),'f4'); s.nw=np.zeros((n,3),'f4'); s.nts=np.zeros((n,3),'f4'); s.nts[:,2]=1; s.ao=np.ones(n,'f4'); s.cv=np.zeros(n,'f4'); s.mat=np.zeros(n,'i4'); s.part=-np.ones(n,'i4'); s.hit=np.zeros(n,'u1')
    def bake(s,sc,v,n,uv,f,part=0,dsp=0,df=8.,doct=3,reach=.02,eps=.002,aor=.12):
        a=sc.arr(); L.bake(fp(a),len(a),fp(np.ascontiguousarray(v,'f4')),fp(np.ascontiguousarray(n,'f4')),fp(np.ascontiguousarray(uv,'f4')),fp(np.ascontiguousarray(f,'i4')),len(f),s.res,C.c_float(dsp),C.c_float(df),doct,C.c_float(reach),C.c_float(eps),C.c_float(aor),fp(s.pos),fp(s.nw),fp(s.nts),fp(s.ao),fp(s.cv),fp(s.mat),fp(s.part),int(part),fp(s.hit))
def dilate(img,mask,n=8):
    """把有内容的纹素往外扩，img: H,W,C"""
    from scipy import ndimage as N
    d,i=N.distance_transform_edt(~mask,return_indices=True); return img[i[0],i[1]]
def savewebp(path,a,q=90,**k):
    from PIL import Image
    Image.fromarray((np.clip(np.nan_to_num(a,nan=.5),0,1)*255+.5).astype("u1")).save(path,quality=q,method=5,**k)
srgb=lambda c: np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def hexc(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16) for i in (0,2,4)])/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4).astype('f4')
def mix(a,b,t): t=np.asarray(t); t=t[...,None] if t.ndim==np.ndim(a)-1 or np.ndim(a)==1 and t.ndim==1 else t; return a*(1-t)+b*t
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
