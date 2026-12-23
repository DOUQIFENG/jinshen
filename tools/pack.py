"""贴图和网格打包：高度转法线、切线转换、写二进制模型"""
from sdf import *
import json, base64
def bump(m,H,e=.0012,idx=None):
    """按位置函数 H(p)->米 扰动世界法线"""
    i=np.nonzero(m.hit)[0] if idx is None else idx; p=m.pos[i]; g=np.zeros((len(i),3),'f4')
    for k in range(3): d=np.zeros(3,'f4'); d[k]=e; g[:,k]=(H(p+d,i)-H(p-d,i))/(2*e)
    n=m.nw[i]; g-=(g*n).sum(1,keepdims=True)*n; n=n-g; n/=np.linalg.norm(n,axis=1,keepdims=True); m.nw[i]=n
def tang(m,v,n,uv,f,part):
    own=(m.part+1).astype('u1'); own[m.hit==0]=0; L.tang(fp(np.ascontiguousarray(v,'f4')),fp(np.ascontiguousarray(n,'f4')),fp(np.ascontiguousarray(uv,'f4')),fp(np.ascontiguousarray(f,'i4')),len(f),m.res,fp(m.nw),fp(own),part+1,fp(m.nts))
def out(m,a,size=None):
    """纹素数组 -> 图（外扩补边、按需缩小），v 轴翻成图像方向"""
    from PIL import Image
    r=m.res; a=a.reshape(r,r,-1); a=dilate(a,m.hit.reshape(r,r)>0)[::-1]
    if size and size!=r: k=r//size; a=a.reshape(size,k,size,k,-1).mean((1,3))
    return a
class Pack:
    """models.bin：int16 位置、int8 法线、uint16 uv、索引、蒙皮；models.json 记偏移"""
    def __init__(s): s.b=bytearray(); s.j={}
    def put(s,a): 
        while len(s.b)%4: s.b.append(0)
        o=len(s.b); s.b+=a.tobytes(); return o
    def add(s,name,v,n,uv,f,si=None,sw=None,col=None,uv2=None,**meta):
        lo,hi=v.min(0),v.max(0); c=(lo+hi)/2; h=np.maximum((hi-lo)/2,1e-6).max(); q=np.round((v-c)/h*32767).astype('i2'); q=np.hstack([q,np.zeros((len(q),1),'i2')]); nn=np.round(np.hstack([n,np.zeros((len(n),1))])*127).astype('i1')
        d=dict(n=len(v),i=f.size,c=[round(float(x),6) for x in c],s=float(h),p=s.put(q),nr=s.put(nn),u=s.put(np.round(np.clip(uv,0,1)*65535).astype('u2')),ix=s.put(f.astype('u4' if len(v)>65535 else 'u2').ravel()),**meta)
        if si is not None: d['si']=s.put(si.astype('u1')); w=np.round(sw/sw.sum(1,keepdims=True)*255).astype(int); w[:,0]+=255-w.sum(1); d['sw']=s.put(w.astype('u1'))
        if col is not None: d['co']=s.put((np.clip(np.hstack([col,np.ones((len(col),4-col.shape[1]))]),0,1)*255+.5).astype('u1'))
        if uv2 is not None: d['u2']=s.put(np.round(np.clip(uv2,0,1)*65535).astype('u2'))
        s.j[name]=d
    def save(s,base): open(base+'.bin','wb').write(s.b); json.dump(s.j,open(base+'.json','w'),separators=(',',':')); print(base,len(s.b)//1024,'KB',len(s.j),'meshes')
