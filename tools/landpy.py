# 离线用同一份地形代码。装好底图、河、路、地点以后，at(x,z) 问一个点，grid 问一片
import ctypes,numpy as np
L=ctypes.CDLL('build/land.so'); d=ctypes.c_double; f=ctypes.c_float; i=ctypes.c_int
L.mem.restype=ctypes.c_void_p; L.tslot.restype=ctypes.c_void_p; L.buf.restype=ctypes.c_void_p; L.at.restype=ctypes.POINTER(f); L.at.argtypes=[d,d,f]; L.grid.argtypes=[d,d,d,i,i,f,ctypes.c_void_p]; L.chunk.argtypes=[d,d,f]; L.prep.argtypes=[d]*4
arr=lambda p,n,t: np.ctypeslib.as_array(ctypes.cast(p,ctypes.POINTER(t)),(n,))
HALF=262144.; BN=4096; TN=512; TB=516; LN=1024
def enc(h): a=np.abs(h); q=(-.2+np.sqrt(.04+4*3.348e-5*a))/(2*3.348e-5); return (np.sign(h)*np.round(q)).astype('i2')
class Land:
    def __init__(s): L.start(); s.Q=np.load('build/world/q.npy',mmap_mode='r'); arr(L.mem(0),(LN+4)**2,ctypes.c_short)[:]=np.load('build/world/ql.npy').ravel(); s.n=s.o=s.k=0; s.have={}
    def tiles(s,x0,z0,x1,z1):
        for tz in range(max(0,int((z0+HALF)/65536)),min(7,int((z1+HALF)/65536))+1):
            for tx in range(max(0,int((x0+HALF)/65536)),min(7,int((x1+HALF)/65536))+1):
                t=tz*8+tx
                if arr(L.mem(5),64,ctypes.c_int)[t]<0: p=L.tslot(t); arr(p,TB*TB,ctypes.c_short)[:]=s.Q[tz*TN:tz*TN+TB,tx*TN:tx*TN+TB].ravel(); L.tdone(t)
                else: L.tuse(t)
    def net(s,P,T,PO=None,K=None):
        n=len(P); arr(L.mem(1),n*4,f)[:]=np.ascontiguousarray(P,'f4').ravel(); arr(L.mem(2),n,ctypes.c_ubyte)[:]=T; m=0 if PO is None else len(PO)
        if m: b=np.zeros(m,dtype=[('a','f4',6),('t','i4'),('h','u4')]); b['a']=PO[:,:6]; b['t']=PO[:,6]; b['h']=PO[:,7]; arr(L.mem(3),m*32,ctypes.c_ubyte)[:]=np.frombuffer(b.tobytes(),'u1')
        k=0 if K is None else len(K)
        if k: arr(L.mem(4),k*36,f)[:]=np.ascontiguousarray(K,'f4').ravel()
        L.index_(n,m,k)
    def grid(s,x0,z0,st,nx,ny,cut=None): s.tiles(x0-600,z0-600,x0+st*nx+600,z0+st*ny+600); o=np.zeros((ny,nx),'f4'); L.prep(x0,z0,x0+st*nx,z0+st*ny); L.grid(x0,z0,st,nx,ny,cut or 2*st,o.ctypes.data); return o
    def at(s,x,z,cut=2.): s.tiles(x,z,x,z); L.prep(x-1,z-1,x+1,z+1); r=L.at(x,z,cut); return [r[q] for q in range(10)]
    def many(s,P,cut=2.): return np.array([s.at(x,z,cut) for x,z in P])
