"""世界地图的底图：青绿山水的颜色，山水路村都从地形里量。
python tools/atlas_map.py t 行列,行列 …   只画几块看看 → build/atlas/t.jpg
python tools/atlas_map.py                 全画 → web/assets/m/<级><行><列>.webp（0 级一张，3 级 8×8 张，每张 1024）"""
import sys,os,time,ctypes,numpy as np
sys.path.insert(0,'tools')
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFilter
import landpy
from scipy import ndimage as nd
HALF=262144.; N=1024; ST=64.; M=16
f=ctypes.c_float; d=ctypes.c_double
def load():
    """工人各自装一份地形"""
    global LD,A,net,O,SD,H
    landpy.L=A=ctypes.CDLL('build/atlas.so'); L=A
    L.mem.restype=ctypes.c_void_p; L.tslot.restype=ctypes.c_void_p; L.span.argtypes=[d,d,d,ctypes.c_int,f,ctypes.c_void_p,ctypes.c_int]
    LD=landpy.Land(); z=np.load('build/world/net.npz'); net=(z['P'],z['T']); O=z['O']; LD.net(z['P'],z['T'],z['O'],z['K']); H=np.load('build/world/h.npy',mmap_mode='r'); SD=np.load('build/atlas/sd.npy',mmap_mode='r')
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a*(1-t[...,None])+np.asarray(b,'f4')*t[...,None]
def ramp(h,L):
    """高度 → 颜色"""
    x=np.array([q[0] for q in L],'f4'); c=np.array([q[1] for q in L],'f4'); return np.stack([np.interp(h,x,c[:,k]) for k in range(3)],-1).astype('f4')
RAMP={ 0:[(0,(.74,.77,.79)),(300,(.80,.83,.85)),(1100,(.70,.77,.83)),(2200,(.50,.62,.74)),(3600,(.33,.46,.62)),(6000,(.72,.79,.86))],
 1:[(0,(.70,.63,.45)),(60,(.71,.64,.43)),(260,(.58,.60,.40)),(620,(.40,.54,.40)),(1200,(.26,.47,.42)),(2100,(.16,.37,.46)),(3200,(.16,.31,.50)),(5200,(.60,.68,.74))],
 2:[(0,(.72,.68,.50)),(50,(.64,.66,.46)),(240,(.44,.59,.44)),(600,(.28,.52,.46)),(1200,(.16,.43,.48)),(2200,(.12,.33,.50)),(4000,(.55,.66,.74))],
 3:[(0,(.80,.66,.42)),(120,(.80,.63,.38)),(420,(.76,.54,.31)),(900,(.68,.41,.24)),(1700,(.53,.28,.19)),(3000,(.42,.24,.22)),(5000,(.80,.72,.64))],
 4:[(0,(.42,.44,.40)),(2000,(.34,.42,.46)),(9000,(.62,.52,.32)),(20000,(.80,.64,.34)),(42000,(.95,.86,.62))],
 5:[(0,(.24,.24,.26)),(1500,(.17,.17,.20)),(6000,(.30,.31,.35))] }
def tile(a,n=N,st=ST):
    ty,tx=a; x0=-HALF+tx*n*st-M*st; z0=-HALF+ty*n*st-M*st; w=n+2*M; B=32; q=np.zeros((w,w,10),'f4')
    # 粗底图：这一块有没有地
    c=int(n*st/128); i0,j0=tx*c,ty*c; hb=np.array(H[max(0,j0-8):j0+c+8,max(0,i0-8):i0+c+8]); far=hb.max()<-40
    if np.hypot(max(abs(x0+w*st/2)-w*st/2,0),max(abs(z0+w*st/2)-w*st/2,0))>266000: return np.full((n,n,3),(8,9,11),'u1')
    if not far:
        for j in range(0,w,B):
            for i in range(0,w,B): X=x0+i*st; Z=z0+j*st; LD.tiles(X-700,Z-700,X+B*st+700,Z+B*st+700); A.span(X,Z,st,B,st*1.0,q[j:,i:].ctypes.data,w)
    else: q[...,0]=-100; q[...,1]=0
    h,wat,rock,path,ice,bh,sl,zn,veg,snow=[q[...,k] for k in range(10)]; y,x=np.mgrid[0:w,0:w]; X=x0+(x+.5)*st; Z=z0+(y+.5)*st
    sd=nd.map_coordinates(SD,[((Z+HALF)/128-.5).ravel(),((X+HALF)/128-.5).ravel()],order=1,mode='nearest').reshape(w,w)    # 离岸多远（米），水里为正
    sea=(wat>h)&(wat<1)&(bh<0)|far; lake=(wat>h)&~sea; frz=(zn==0)&(ice>.3)&(bh<25)&(wat<h+.3)&(sd>0)
    top=np.maximum(h,np.where(wat>-900,wat,h)); gz,gx=np.gradient(top,st); zs=np.where(zn==4,.8,2.4)*1.; nx,nz=-gx*zs,-gz*zs; l=np.sqrt(nx*nx+nz*nz+1); lit=(nx*-.55+nz*-.60+.58)/l
    # 山的皴：凹的地方墨重，凸的地方露白
    s1=nd.gaussian_filter(top,1.2); s2=nd.gaussian_filter(top,4.5); cur=(s1-s2)/(st*3.2); stp=np.sqrt(gx*gx+gz*gz)
    z_=zn.astype(int); col=np.zeros((w,w,3),'f4')
    for k in RAMP:
        m=z_==k
        if m.any(): col[m]=ramp(top[m],RAMP[k])
    g=np.random.default_rng(7).random((w,w),'f4'); pap=nd.gaussian_filter(g,.7)-.5; pap=pap/pap.std()     # 绢的纹
    fo=ss(.30,.85,veg)*(1-ss(.35,.7,rock))*(z_!=0); col=mix(col,np.where((z_==3)[...,None],(.44,.42,.24),(.22,.36,.27)).astype('f4'),fo*.46)
    fl=(ice>.3)&(z_!=0)&~sea&~lake; col=mix(col,(.80,.74,.44),fl*.55)
    col=mix(col,(.90,.92,.94),ss(.25,.8,snow)*np.where(z_==0,.45,.9))
    no=(z_==0)*1.; k=np.clip(.40+lit*.98,.22,1.42)*(1-no)+np.clip(.62+lit*.66,.40,1.22)*no; col=col*k[...,None]; sh=np.clip(1-k,0,1)[...,None]; col=col*(1-sh*np.array([.34,.14,-.12],'f4')*(.55+.45*no[...,None])); ink=np.clip(-cur*2.6,0,.62)*ss(.10,.5,stp)*(1-.45*no); col=mix(col,(.09,.12,.16),ink); col=mix(col,(.97,.93,.82),np.clip(cur*1.5,0,.30)*ss(.12,.6,stp))
    # 海：近岸几道水纹，往外沉下去
    dk=np.exp(-np.maximum(sd,0)/5200); sc=np.stack([.050+.115*dk,.098+.190*dk,.135+.205*dk],-1).astype('f4'); rp=np.zeros_like(sd)
    for i,(r,a_) in enumerate([(420,.50),(1050,.34),(1900,.22),(3000,.13)]): rp+=a_*np.exp(-((sd-r-90*np.sin(X/900+i)*np.cos(Z/1100-i))/95.)**2)
    sc=mix(sc,(.72,.78,.74),np.clip(rp,0,1)*.62)
    col=np.where(sea[...,None],sc,col); col=np.where(lake[...,None],np.stack([.13+.10*lit*0,.30+0*lit,.40+0*lit],-1),col); fi=nd.gaussian_filter(frz.astype('f4'),.8); cr=np.clip(cur*0+pap*.02,-.06,.06); ic=np.stack([.60+cr,.70+cr,.78+cr],-1)*(.86+.14*np.clip(lit*1.6,0,1.2))[...,None]; col=np.where(frz[...,None],ic,col)
    e=nd.binary_dilation(sea)&~sea&~frz; col=mix(col,(.10,.10,.10),nd.gaussian_filter(e.astype('f4'),.6)*.85)
    # 路、河、桥、龙骨道：放大一倍画再缩回来
    P,T=net; e_=np.nonzero(T&128)[0]; K=2; im={ k:Image.new('L',(w*K,w*K)) for k in 'rdbp' }; dr={ k:ImageDraw.Draw(im[k]) for k in im }; px=(P[:,0]-x0)/st*K; pz=(P[:,1]-z0)/st*K; a0=0
    for b in e_+1:
        u,v=px[a0:b],pz[a0:b]
        if len(u)>1 and u.max()>-20 and u.min()<w*K+20 and v.max()>-20 and v.min()<w*K+20:
            t=int(T[a0])&127; wd=P[a0:b,3]; L=list(zip(u.tolist(),v.tolist()))
            if t==0:
                for i in range(len(L)-1): dr['r'].line(L[i:i+2],fill=255,width=max(1,int(round(np.sqrt(wd[i]/st*K*2.4)))))
            elif t==2: dr['b'].line(L,fill=255,width=3)
            elif t in (1,3): dr['d'].line(L,fill=255 if wd[0]>4 else 190,width=3 if wd[0]>4 else 2)
            elif t==4: dr['p'].line(L,fill=255,width=2)
        a0=b
    g_=lambda k: np.asarray(im[k].resize((w,w),Image.BOX),'f4')/255
    col=mix(col,(.15,.34,.45),g_('r')*np.where(sea|frz,0,.88)); rd=g_('d'); col=mix(col,(.20,.13,.07),np.clip(nd.gaussian_filter(rd,.9)*1.2,0,.55)*(1-sea*1.)); col=mix(col,(.97,.90,.70),np.clip(rd*1.05,0,.92)*(1-sea*.5)); col=mix(col,(.93,.88,.76),g_('b')*.9); col=mix(col,(.42,.38,.36),g_('p')*.75)
    # 房子：一处一处的小墨点
    ho=np.random.default_rng(ty*8+tx); D=Image.new('L',(w*K,w*K)); dd=ImageDraw.Draw(D); D2=Image.new('L',(w*K,w*K)); d2=ImageDraw.Draw(D2)
    for s in O:
        t=int(s[6]); u=(s[0]-x0)/st*K; v=(s[1]-z0)/st*K; r=s[3]/st*K
        if t not in (1,2,3,4,5,8,9,17) or not(-40<u<w*K+40 and -40<v<w*K+40): continue
        for _ in range({1:70,2:26,3:9,4:3,5:3,8:7,9:7,17:34}[t]): a_=ho.random()*6.283; rr=r*np.sqrt(ho.random())*.9; p=(u+np.cos(a_)*rr,v+np.sin(a_)*rr); (d2 if t in (5,9,17) else dd).rectangle([p[0]-.9,p[1]-.7,p[0]+.9,p[1]+.7],fill=235)
    col=mix(col,(.13,.11,.11),np.asarray(D.resize((w,w),Image.BOX),'f4')/255*.85); col=mix(col,(.60,.10,.07),np.asarray(D2.resize((w,w),Image.BOX),'f4')/255*.9)
    rr=np.hypot(X,Z)+1500*np.sin(np.arctan2(X,Z)*23)+900*np.sin(np.arctan2(X,Z)*61+2); col=mix(col,(.030,.036,.045),ss(252000,262500,rr)); col*=(1+pap*.020)[...,None]; col=np.clip(col,0,1); return (col[M:M+n,M:M+n]*255+.5).astype('u1')
def sdf():
    h=np.load('build/world/h.npy',mmap_mode='r'); s=np.array(h)<0; o=(nd.distance_transform_edt(s)-nd.distance_transform_edt(~s))*128; np.save('build/atlas/sd.npy',o.astype('f4'))
def job(a): im=tile(a); np.save(f'build/atlas/{a[0]}{a[1]}.npy',im); return a
if __name__=='__main__':
    t0=time.time()
    if not os.path.exists('build/atlas/sd.npy'): sdf()
    if len(sys.argv)>2 and sys.argv[1]=='t':
        L=[(int(a[0]),int(a[1])) for a in sys.argv[2].split(',')]
        with Pool(4,load) as p: R=p.map(tile,L)
        c=min(len(R),3); o=Image.new('RGB',(N*c,N*((len(R)+c-1)//c))); [o.paste(Image.fromarray(r),(i%c*N,i//c*N)) for i,r in enumerate(R)]; o.save('build/atlas/t.jpg',quality=90); print('用时',round(time.time()-t0,1)); sys.exit()
    with Pool(4,load) as p:
        for a in p.imap_unordered(job,[(j,i) for j in range(8) for i in range(8)]): pass
    print('量完',round(time.time()-t0,1)); W=np.zeros((8*N,8*N,3),'u1')
    for j in range(8):
        for i in range(8): W[j*N:j*N+N,i*N:i*N+N]=np.load(f'build/atlas/{j}{i}.npy')
    os.makedirs('web/assets/m',exist_ok=True); im=Image.fromarray(W); s=0
    for lv in (3,2,1,0):
        m=im if lv==3 else im.resize((N<<lv,N<<lv),Image.LANCZOS)
        if lv<3: m=m.filter(ImageFilter.UnsharpMask(1.0,55,0))
        for j in range(1<<lv):
            for i in range(1<<lv): p=f'web/assets/m/{lv}{j}{i}.webp'; m.crop((i*N,j*N,i*N+N,j*N+N)).save(p,quality=[86,82,78,72][lv],method=4); s+=os.path.getsize(p)
    print('完',round(time.time()-t0,1),s//1024,'KB')
