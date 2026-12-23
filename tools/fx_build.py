"""烟团图集、地裂图、匾额和标题字"""
import sys,time; sys.path.insert(0,'tools'); import numpy as np; from sdf import fbm,ss,savewebp,mix; from PIL import Image,ImageDraw,ImageFilter; from scipy import ndimage as ND
t0=time.time(); N=128; S=40; L=np.array([-.55,.70,.45]); L/=np.linalg.norm(L); at=np.zeros((256,512,4),'f4'); g=(np.arange(N)+.5)/N*2-1; zs=np.linspace(-1,1,S)
for k in range(8):
    X,Y,Z=np.meshgrid(g,g[::-1],zs,indexing='xy'); P=np.stack([X,Y,Z],-1).reshape(-1,3).astype('f4'); o=np.array([k*5.3,k*2.1,k*3.7],'f4'); r=np.linalg.norm(P*np.array([1,1.08,1]),axis=1); d=lambda Q: np.clip((.78-np.linalg.norm(Q,axis=1))*1.5+(fbm(Q*1.0+o,1.7,5))*1.35-.10,0,1)*np.clip((1.-np.linalg.norm(Q,axis=1))*5,0,1); D=d(P).reshape(N,N,S); sh=sum(d((P+L*q).astype('f4')) for q in (.12,.28,.5)).reshape(N,N,S); T=np.ones((N,N)); A=np.zeros((N,N)); C=np.zeros((N,N)); O=np.zeros((N,N))
    for i in range(S-1,-1,-1): a=1-np.exp(-D[...,i]*7.5*2/S); li=np.exp(-sh[...,i]*1.25); C+=T*a*li; O+=T*a*np.exp(-D[...,i]*1.2); T*=1-a
    A=1-T; at[(k//4)*128:(k//4)*128+128,(k%4)*128:(k%4)*128+128]=np.stack([np.where(A>.004,C/np.maximum(A,1e-3),.5),np.where(A>.004,O/np.maximum(A,1e-3),.5),A,A],-1)
im=np.clip(at,0,1); Image.fromarray((np.dstack([im[...,0],im[...,1],im[...,0]*.5,im[...,3]])*255).astype('u1')).save('build/puff.webp',quality=90,method=5); print('烟',round(time.time()-t0,1))
def crack(seed):
    r=np.random.default_rng(seed); W=1024; im=Image.new('L',(W,W),0); D=ImageDraw.Draw(im); lv=Image.new('L',(W,W),0); D2=ImageDraw.Draw(lv)
    def go(x,y,a,L,w,dp):
        while L>0 and w>.7:
            s=r.uniform(14,34); a+=r.normal(0,.28); nx,ny=x+np.cos(a)*s,y+np.sin(a)*s; D.line([x,y,nx,ny],fill=255,width=max(1,int(w))); x,y=nx,ny; L-=s; w*=.965
            if dp<3 and r.random()<.20: go(x,y,a+r.choice([-1,1])*r.uniform(.4,1.1),L*r.uniform(.3,.65),w*.65,dp+1)
    n=r.integers(9,12)
    for i in range(n): go(W/2+r.normal(0,16),W/2+r.normal(0,16),i*6.283/n+r.normal(0,.2),r.uniform(260,470),r.uniform(9,15),0)
    for q in (70,140,225):                                                # 环向断裂
        a=r.uniform(0,6.28); 
        for _ in range(int(q/12)):
            b=a+r.uniform(.15,.5); pts=[(W/2+np.cos(t)*q*r.uniform(.93,1.07),W/2+np.sin(t)*q*r.uniform(.93,1.07)) for t in np.linspace(a,b,5)]; D.line(pts,fill=255,width=int(r.uniform(2,6))); a=b+r.uniform(.05,.5)
    m=np.array(im)/255.; m1=ND.gaussian_filter(m,1.1); d=ND.distance_transform_edt(m<.5); lab,_=ND.label(m<.5); tone=r.random(lab.max()+1)[lab]; y,x=np.mgrid[:W,:W]; rr=np.hypot(x-W/2,y-W/2)/(W/2); core=ss(.42,.10,rr+(tone-.5)*.2); lip=np.exp(-d/5.)*(1-m1); lg=np.roll(np.roll(m1,4,0),3,1)-m1; A=np.clip(m1*1.0+np.clip(-0+lip*.35,0,1)+core*.34*(tone>.35),0,1)*ss(1.0,.75,rr); G=np.clip(lg*1.2+lip*.25+core*tone*.45,0,1)*(1-m1); R=m1*ss(.9,.1,rr); return np.stack([R,G,R*0,A],-1)
c=np.hstack([crack(3),crack(8)]); c=c.reshape(512,2,1024,2,4).mean((1,3)); Image.fromarray((np.clip(c,0,1)*255).astype('u1')).save('build/crack.webp',quality=90,method=5); print('裂',round(time.time()-t0,1))
