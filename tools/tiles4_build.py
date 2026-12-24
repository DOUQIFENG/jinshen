"""大地用的地面贴图，十层叠成一长条 → web/assets/w/{gc,gn}.webp（颜色；法线xy+粗糙）。python tools/tiles4_build.py
0 雪 1 灰岩 2 冰 3 草皮 4 林地落叶 5 沙 6 红砂岩 7 土路 8 田垄 9 青砖"""
import sys; sys.path.insert(0,'tools'); import numpy as np
from PIL import Image,ImageDraw
src=open('tools/tiles_build.py').read(); exec(compile(src[:src.index('N=2048')],'tiles','exec'))
from sdf import srgb
N=1024; OUT=512; y,x=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij'); C=[];M=[]
def add(c,h,ro,size,ao=1.):
    n=normal(h,size); k=np.clip(1+cav(h,31,h.std()*1.6+1e-9)*.35,.45,1.15)*ao; c=np.clip(c*np.asarray(k)[...,None],0,1); f=lambda a: a.reshape(OUT,2,OUT,2,-1).mean((1,3)); nn=f(n); C.append((srgb(f(c))*255+.5).clip(0,255).astype('u1')); M.append((np.concatenate([nn[...,:2],f(np.broadcast_to(np.clip(ro,0,1),(N,N))[...,None])],-1)*255+.5).clip(0,255).astype('u1')); print(len(C)-1,round(time.time()-t0,1),flush=True)
def load(nm):
    g=lambda q: np.asarray(Image.open(f'build/t/{nm}_{q}.webp').convert('RGB').resize((OUT,OUT),Image.LANCZOS)); c,n,o=g('c'),g('n'),g('o'); C.append(np.clip(c.astype('f4')*(.55+.45*o[...,:1]/255.),0,255).astype('u1') if nm!='snow' else c); M.append(np.stack([n[...,0],n[...,1],o[...,1]],-1)); print(len(C)-1,nm,flush=True)
def strokes(n,l0,l1,w0,w1,cols,seed,bend=.0,ell=False):
    """一根根画草叶、松针、落叶（四边接得上），返回颜色和高度"""
    r=np.random.default_rng(seed); im=Image.new('RGB',(N,N),(0,0,0)); hm=Image.new('L',(N,N),0); D=ImageDraw.Draw(im); H=ImageDraw.Draw(hm); cols=[np.array([int(c[i:i+2],16) for i in (1,3,5)]) for c in cols]
    for k in range(n):
        q=k/n; a=r.uniform(0,2*np.pi); l=r.uniform(l0,l1); w=r.uniform(w0,w1); cx,cy=r.uniform(0,N,2); c=cols[r.integers(len(cols))]*(.42+.62*q)*r.uniform(.82,1.16); c=tuple(int(v) for v in np.clip(c,0,255)); z=int(40+200*q)
        d=np.array([np.cos(a),np.sin(a)])*l/2; e=np.array([-d[1],d[0]])/l*2*w/2
        P=[(cx-d[0],cy-d[1]),(cx-d[0]*.2+e[0],cy-d[1]*.2+e[1]),(cx+d[0]*.5+e[0]*.8,cy+d[1]*.5+e[1]*.8),(cx+d[0],cy+d[1]),(cx+d[0]*.5-e[0]*.8,cy+d[1]*.5-e[1]*.8),(cx-d[0]*.2-e[0],cy-d[1]*.2-e[1])]
        for ox in ((0,N) if cx<l else (0,-N) if cx>N-l else (0,)):
            for oy in ((0,N) if cy<l else (0,-N) if cy>N-l else (0,)): Q=[(a_+ox,b_+oy) for a_,b_ in P]; D.polygon(Q,fill=c); H.polygon(Q,fill=z)
    return (np.asarray(im)/255.)**2.2,np.asarray(hm)/255.
load('snow'); load('rock'); load('ice')
c,h=strokes(15000,34,92,4,8,['#6d8a3a','#5d7c34','#7f9446','#8f9a52','#4f6d30','#a39d5c'],5); add(mix(c,c*np.array([.9,.86,.62]),ss(.2,1.6,noise(N,1,7,1.1,41))*.6),h*.035,.88,2.4)
c,h=strokes(5200,16,46,7,20,['#6e4f2e','#815d33','#57402a','#8d7140','#4b3a28','#75632f'],6); c2,h2=strokes(2600,40,120,2,4,['#5a4530','#7a6245','#3f3225'],7); m=(h2>.55)&(h2>h*.9); c=np.where(m[...,None],c2,c); h=np.where(m,h2,h); g=noise(N,4,200,.9,42); s_=np.broadcast_to(hexc('#2f2519'),(N,N,3)); bare=ss(.12,.02,h); add(mix(c,s_*(1+.2*g[...,None]),bare),h*.030,.93,2.4)
w=noise(N,1,3,1.3,43)*.016+noise(N,4,20,1.2,44)*.0035; p=((y+w)*22+noise(N,1,5,1.2,45)*.14); am_=.25+.75*ss(-.9,1.1,noise(N,1,5,1.2,48)); p=p-np.floor(p); rp=np.where(p<.68,ss(0,.68,p),1-ss(.68,1.,p)); g=noise(N,120,512,.1,46); add(mix(np.broadcast_to(hexc('#cda46c'),(N,N,3)),hexc('#dcbb86'),np.clip(.3+rp*am_*.5+.10*g+.12*noise(N,2,30,1.1,47),0,1)),rp*am_*.0065+g*.0007,.90,4.)
b=(y+noise(N,1,5,1.3,48)*.010+noise(N,6,60,1.1,49)*.0022); k=np.zeros((N,N)); r=np.random.default_rng(9)
for f_ in (7,17,41,97): q=r.random(f_); i=np.floor(b*f_).astype(int)%f_; t=b*f_-np.floor(b*f_); k+=(q[i]*(1-ss(.86,1.,t))+q[(i+1)%f_]*ss(.86,1.,t))/f_**.45
k=(k-k.min())/(k.max()-k.min()); pit=ss(1.1,2.3,noise(N,10,120,.9,50)); h=k*.10-pit*.03+noise(N,20,400,.8,51)*.002; add(mix(mix(np.broadcast_to(hexc('#7a3f26'),(N,N,3)),hexc('#b8693d'),k),hexc('#d79a63'),ss(.55,.95,k+.12*noise(N,3,60,1.,52))*.55),h,.92,5.)
f1,f2,ci,rv=cells(N,46,53,.95); g1,g2,cj,rw=cells(N,17,54,.95); st=ss(.02,.22,f2-f1)*(rv[ci]>.45); s2=ss(.03,.2,g2-g1)*(rw[cj]>.80); so=noise(N,3,200,1.,55); h=so*.004+st*.010*(1-.5*f1)+s2*.022*(1-.6*g1); c=mix(np.broadcast_to(hexc('#5b4732'),(N,N,3)),hexc('#7c6446'),ss(-1.3,1.4,so)); c=mix(c,np.broadcast_to(hexc('#86796a'),(N,N,3))*(.7+.5*rv[ci])[...,None],st*.8); c=mix(c,np.broadcast_to(hexc('#8b8578'),(N,N,3))*(.7+.5*rw[cj])[...,None],s2*.9); add(c,h,.93,3.)
p=(x*8+noise(N,1,10,1.2,56)*.10); t=.5+.5*np.cos(p*2*np.pi); cl_=noise(N,14,160,.8,57); h=ss(.12,.85,t)*.17+cl_*.012*ss(.1,.6,t); c=mix(np.broadcast_to(hexc('#35281b'),(N,N,3)),hexc('#6b5236'),np.clip(t*.75+.16*cl_,0,1)); add(c,h,.95,4.)
load('brick')
import os; os.makedirs('web/assets/w',exist_ok=True); Image.fromarray(np.concatenate(C)).save('web/assets/w/gc.webp',quality=84,method=6); Image.fromarray(np.concatenate(M)).save('web/assets/w/gn.webp',quality=84,method=6); print('gc',os.path.getsize('web/assets/w/gc.webp'),'gn',os.path.getsize('web/assets/w/gn.webp'))
Image.fromarray(np.concatenate([np.concatenate(C[:5],1),np.concatenate(C[5:],1)])).resize((1280,512)).save('build/world/tiles.png')
