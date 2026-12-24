"""房子用的材料，十六层叠成一长条 → web/assets/w/{hc,hn}.webp（颜色；法线xy+粗糙）。python tools/wall_build.py
0 灰瓦 1 茅草 2 白灰墙 3 夯土 4 木板 5 木料 6 窗棂(一格一扇) 7 门(一格一对) 8 乱石墙 9 青砖墙 10 条石 11 毡布 12 红漆木 13 海草顶/皮毛 14 彩画 15 鎏金
每层铺多大（米）：1.28 2 3 3 2 1 1 1 3 2 3 2 2 2 2 1"""
import sys; sys.path.insert(0,'tools'); import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import gaussian_filter,uniform_filter
src=open('tools/tiles_build.py').read(); exec(compile(src[:src.index('N=2048')],'tiles','exec'))
from sdf import srgb
N=1024; OUT=512; y,x=np.meshgrid((np.arange(N)+.5)/N,(np.arange(N)+.5)/N,indexing='ij'); C=[None]*18; M=[None]*18
f_=lambda a: a.reshape(OUT,2,OUT,2,-1).mean((1,3)); flat=lambda h: np.broadcast_to(hexc(h),(N,N,3)).copy()
def put(k,c,h,ro,size,ao=1.,cv=31):
    n=normal(h.astype('f4'),size); a=np.clip(1+cav(h,cv,h.std()*1.6+1e-9)*.35,.40,1.12)*ao; c=np.clip(c*np.asarray(a)[...,None],0,1); C[k]=(srgb(f_(c))*255+.5).clip(0,255).astype('u1'); M[k]=(np.concatenate([f_(n)[...,:2],f_(np.broadcast_to(np.clip(ro,0,1),(N,N))[...,None])],-1)*255+.5).clip(0,255).astype('u1'); print(k,round(time.time()-t0,1),flush=True)
def old(k,nm,gain=1.,tint=(1,1,1)):
    g=lambda q: np.asarray(Image.open(f'build/t/{nm}_{q}.webp').convert('RGB').resize((OUT,OUT),Image.LANCZOS)); c,n,o=g('c'),g('n'),g('o'); C[k]=np.clip(c.astype('f4')*(.5+.5*o[...,:1]/255.)*gain*np.array(tint),0,255).astype('u1'); M[k]=np.stack([n[...,0],n[...,1],o[...,1]],-1); print(k,nm,flush=True)
def lines(seed,L,order,cols,w0,w1,z=lambda q:q):
    """一丝丝画草：L 给出 (x0,y0,长,斜) 的数组，按 order 先后画；横向接得上"""
    r=np.random.default_rng(seed); im=Image.new('RGB',(N,N*2),(0,0,0)); hm=Image.new('L',(N,N*2),0); D=ImageDraw.Draw(im); H=ImageDraw.Draw(hm); cols=np.array([[int(c[i:i+2],16) for i in (1,3,5)] for c in cols],float); m=len(L); pick=r.integers(len(cols),size=m); br=r.uniform(.60,1.18,m); wd=r.uniform(w0,w1,m); bd=r.uniform(-.06,.06,m)
    for j,i in enumerate(order):
        x0,y0,l,s=L[i]; c=tuple(int(v) for v in np.clip(cols[pick[i]]*br[i],0,255)); h=int(np.clip(90+120*br[i]-60,20,250)); pts=[(x0+s*l*t+bd[i]*l*t*t,y0+l*t) for t in (0,.35,.7,1.)]
        for ox in (0,-N if x0>N*.8 else N if x0<N*.2 else 0):
            p=[(a+ox,b) for a,b in pts]; D.line(p,fill=c,width=int(round(wd[i])),joint='curve'); H.line(p,fill=h,width=int(round(wd[i])))
    return (np.asarray(im)/255.)**2.2,np.asarray(hm)/255.
def thatch(k,seed,cols,rows,size,num,ragged,dark,amp,hue=None):
    """一层压一层的草顶：每层下沿参差，底下有影子"""
    r=np.random.default_rng(seed); st=N//rows; c=np.zeros((N,N,3)); h=np.zeros((N,N)); cov=np.zeros((N,N),bool)
    # 从最上一层开始往下填没盖住的地方
    for q in list(range(rows))+[0]:
        pass
    order=[(q) for q in range(rows)]; base=[]
    for q in order:
        m=num; X=r.uniform(0,N,m); L=np.stack([X,r.uniform(0,st*.75,m),st*1.15+r.normal(0,ragged,m)+st*.25*np.sin(X/N*2*np.pi*3+q),r.normal(0,.035,m)],1); L[:,2]=np.clip(L[:,2]-L[:,1]*.75,st*.2,st*1.9); cc,hh=lines(seed*31+q,L,np.argsort(r.random(m)),cols,2.2,5.2); base.append((cc[:N],hh[:N]))
    for q in range(rows-1,-1,-1):                                             # 下层先铺，上层压在上面
        cc,hh=base[q]; cc=np.roll(cc,q*st,0); hh=np.roll(hh,q*st,0); m=hh>.02; sh=np.roll(gaussian_filter(m.astype('f4'),(9,3),mode='wrap'),16,0); s_=np.clip(sh-m,0,1); c*=(1-.62*s_)[...,None]; h-=s_*.10; c=np.where(m[...,None],cc,c); h=np.where(m,.55+hh*.45+.35*((y*rows-q)%rows)/rows*0+.28*np.clip(((y*rows-q)%rows),0,1.3),h)
    cc,hh=base[rows-1]; q=rows-1; m2=(np.roll(hh,q*st,0)>.02)&(y<.4); sh=np.roll(gaussian_filter(m2.astype('f4'),(9,3),mode='wrap'),16,0)*(y<.5); s_=np.clip(sh-m2,0,1); c*=(1-.62*s_)[...,None]; c=np.where(m2[...,None],np.roll(cc,q*st,0),c); h=np.where(m2,.55+np.roll(hh,q*st,0)*.45+.28*np.clip(((y*rows-q)%rows),0,1.3),h)
    g=noise(N,2,14,1.1,seed+5); c=mix(c,c*np.array(dark),ss(-.4,1.6,g)*.75); 
    if hue is not None: c=mix(c,flat(hue)*(.5+h[...,None]*.7),ss(.9,1.9,noise(N,3,40,1.1,seed+6))*.6)
    put(k,c,h*amp,.94,size)
# 灰瓦 1.28 米：四垄筒瓦，瓦节三十二厘米；筒亮沟暗，一片一片深浅不同
S=1.28; a=(x*4)%1; yy=(y*4)%1; q=np.abs(a-.5); tube=np.sqrt(np.clip(1-(q/.27)**2,0,1)); pan=-np.sqrt(np.clip(1-((q-.5)/.25)**2,0,1))*.35; on=q<.27; idn=np.random.default_rng(5).random((4,8))[np.floor(y*4).astype(int),np.floor(x*8+.5).astype(int)%8]; n1=noise(N,2,30,1.1,60); n2=noise(N,16,300,.8,61); h=np.where(on,tube*.085,pan*.07)+yy*.014-(1-ss(0,.05,yy))*.012+n2*.0008; c=mix(flat('#3c4245'),hexc('#5a6163'),np.clip(idn*.8+.12*n1,0,1)); c=np.where(on[...,None],c*1.38,c*.74); c=mix(c,hexc('#7d837d'),ss(.9,2.2,n2+n1*.5)*.35); c=mix(c,hexc('#4d5638'),ss(1.35,2.3,noise(N,2,24,1.2,62))*.6); c=mix(c,hexc('#101213'),np.maximum((1-ss(.0,.07,yy))*.75,ss(.045,.0,np.abs(q-.275))*.85)); put(0,c,h,.60+.08*n1,S)
old(10,'block',1.0); old(12,'wood',1.0)
thatch(1,11,['#a98d58','#94773f','#bba26c','#7d6338','#c9b27c','#8a7450','#6b5634'],5,2.,5200,26,(.52,.50,.50),.030)
thatch(13,12,['#4b4236','#5c5143','#3b342b','#6d6252','#2f2a24','#756a5a'],4,2.,6500,34,(.62,.66,.62),.036,'#5c6045')
# 白灰墙 3 米：雨水印、裂纹、掉皮露土坯
S=3.; n1=noise(N,1,14,1.2,20); n2=noise(N,8,240,.9,21); drip=np.fft.irfft2(np.fft.rfft2(noise(N,1,200,.5,22))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/3.)**2),s=(N,N)); drip/=drip.std(); f1,f2,ci,_=cells(N,7,23); crk=(1-ss(0,.030,f2-f1+noise(N,10,120,1,24)*.016))*ss(.2,1.2,noise(N,1,8,1.2,25)); pq=noise(N,2,50,1.35,26)+n2*.10; fl=ss(2.12,2.2,pq); rim=ss(1.98,2.12,pq)-fl
h=n1*.002+n2*.0006-fl*.012-crk*.004+rim*.002; c=mix(flat('#cfc7b6'),hexc('#e4decf'),ss(-1.3,1.3,n1)); c=mix(c,hexc('#8f8672'),ss(.35,2.3,drip)*.50); c=mix(c,hexc('#a39a84'),ss(.4,2,n2)*.35); c=mix(c,hexc('#8d7350'),fl); c=mix(c,hexc('#4d463a'),crk*.75); put(2,c,h,.92,S)
# 夯土 3 米：一版一版的横印，草筋、石子、竖裂
b=(y+noise(N,1,6,1.2,30)*.004)*7; r_=np.floor(b).astype(int)%7; fb=b-np.floor(b); idn=np.random.default_rng(3).random(7)[r_]; seam=1-ss(0,.045,np.minimum(fb,1-fb)); f1,f2,ci,_=cells(N,5,31); vc=np.abs(((x*3+np.random.default_rng(4).random(7)[r_]+noise(N,2,40,1.1,32)*.02)%1)-.5); vcr=(1-ss(0,.010,vc))*ss(.1,1.1,noise(N,1,12,1.1,33)); g1,g2,cj,rv=cells(N,60,34,.95); peb=ss(.42,.22,g1)*(rv[cj]>.90); st=noise(N,60,500,.4,35)
L_=np.random.default_rng(36); im=Image.new('L',(N,N),0); D=ImageDraw.Draw(im)
for _ in range(900): a=L_.uniform(0,np.pi); l=L_.uniform(8,30); X,Y=L_.uniform(0,N,2); D.line([(X,Y),(X+np.cos(a)*l,Y+np.sin(a)*l)],fill=int(L_.uniform(120,255)),width=1)
sw=np.asarray(im)/255.; n1=noise(N,2,30,1.1,37); h=-seam*.007-vcr*.012+peb*.006+st*.0012+n1*.003+(idn-.5)*.006; c=mix(flat('#8e6f49'),hexc('#ab8a5e'),ss(-1.4,1.4,n1*.7+(idn-.5)*2.4)); c=mix(c,hexc('#6f5638'),ss(.4,2,st)*.5); c=mix(c,hexc('#c9b07a'),sw*.55); c=mix(c,hexc('#8a8272'),peb*.8); c=mix(c,hexc('#4a3826'),np.maximum(seam*.45,vcr*.85)); put(3,c,h,.95,S)
# 竖木板 2 米九块：年轮纹、节疤、钉子、板缝
S=2.; w=np.array([.10,.12,.11,.125,.09,.13,.10,.115,.11]); e=np.r_[0,np.cumsum(w/w.sum())]; pi=np.clip(np.searchsorted(e,x,side='right')-1,0,8); fu=(x-e[pi])/(e[pi+1]-e[pi]); rg=np.random.default_rng(40); of=rg.random(9)[pi]; to=rg.uniform(.72,1.18,9)[pi]
gr=np.fft.irfft2(np.fft.rfft2(noise(N,1,420,.45,41))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/4.)**2),s=(N,N)); gr/=gr.std(); wv=noise(N,1,7,1.2,42); ring=.5+.5*np.sin((fu*3.2+wv*.55+of*9)*2*np.pi); kn=np.zeros((N,N))
for i in range(11): kx,ky=rg.random(2); dx=(x-kx+.5)%1-.5; dy=(y-ky+.5)%1-.5; d=np.hypot(dx,dy*.62)*S; kn=np.maximum(kn,ss(.030,.012,d)); ring=mix(ring,.5+.5*np.sin(d*330),ss(.075,.02,d))
edge=np.minimum(fu,1-fu)*(e[pi+1]-e[pi])*S; gap=1-ss(.002,.009,edge+noise(N,3,60,1,43)*.0012); nail=np.zeros((N,N))
for i in range(9):
    for ny in (.09,.59): d=np.hypot((x-(e[i]+e[i+1])/2)*S,((y-ny+.5)%1-.5)*S); nail=np.maximum(nail,ss(.011,.006,d))
h=gr*.0009+ring*.0011-gap*.014-kn*.002+nail*.003+(to-1)*.012; c=mix(flat('#5d4631'),hexc('#8d6f4e'),np.clip(ring*.55+gr*.12+.2,0,1))*to[...,None]; c=mix(c,hexc('#8c8578'),ss(-.2,1.8,noise(N,2,24,1.1,44)+gr*.3)*.42); c=mix(c,hexc('#2e2118'),np.maximum(gap,kn*.8)); c=mix(c,hexc('#3a2a20'),nail*.9); c=mix(c,hexc('#33271c'),ss(.6,2.4,gr)*.45); put(4,c,h,.86,S)
# 木料 1 米：顺着长的裂纹
gr=np.fft.irfft2(np.fft.rfft2(noise(N,1,300,.4,50))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/2.2)**2),s=(N,N)); gr/=gr.std(); ck=ss(1.55,2.3,gr+noise(N,1,30,1,51)*.35); n1=noise(N,1,16,1.2,52); c=mix(flat('#5a4430'),hexc('#80644a'),ss(-1.5,1.5,gr*.8+n1*.6)); c=mix(c,hexc('#8a8375'),ss(.0,2.,n1)*.40); c=mix(c,hexc('#21170f'),ck*.9); put(5,c,gr*.0012-ck*.007,.84,1.)
# 乱石墙 3 米：大小石头，缝里填泥
S=3.; f1,f2,ci,rv=cells(N,9,60,.95); g1,g2,cj,rw=cells(N,22,61,.95); big=rv[ci]>.34; d=np.where(big,(f2-f1)/9*S,(g2-g1)/22*S); idn=np.where(big,rv[ci],rw[cj]); w2=noise(N,6,90,1.,62); d=d+w2*.006; st=ss(.010,.060,d); tone=np.random.default_rng(6).random((len(rv)+len(rw),3)); T_=np.where(big[...,None],tone[ci],tone[len(rv)+cj]); h=st*(.055+.03*idn)-(1-st)*.008+noise(N,8,300,.9,63)*.0022*st; c=mix(flat('#6b685f'),hexc('#9a9283'),T_[...,:1][...,0]); c=mix(c,hexc('#7d6a52'),(T_[...,1]>.7)*.7); c=mix(c,hexc('#565c5e'),(T_[...,2]>.72)*.7); c=c*(1+.10*noise(N,10,240,.8,64)[...,None]); c=mix(c,hexc('#4d5a38'),ss(.6,1.9,noise(N,2,40,1.1,65))*.5); c=mix(flat('#5d5242'),c,st); put(8,c,h,.93,S)
# 青砖墙 2 米：二十八皮，错缝
S=2.; v=(y+noise(N,1,5,1.2,70)*.0008)*28; r_=np.floor(v).astype(int)%28; fv=v%1; u=(x+noise(N,1,5,1.2,71)*.0008+(r_%2)*.5/7)*7; cu=np.floor(u).astype(int)%7; fu=u%1; d=np.minimum(np.minimum(fu,1-fu)*S/7,np.minimum(fv,1-fv)*S/28)+noise(N,20,200,1,72)*.0011; idn=np.random.default_rng(7).random((28,7))[r_,cu]; fc=ss(.002,.007,d); worn=ss(1.0,1.8,noise(N,2,50,1.2,73)); h=fc*.007+(idn-.5)*.003+noise(N,20,400,.9,74)*.0008-worn*fc*.006; c=mix(flat('#5b6062'),hexc('#83857f'),np.clip(idn*.9+.1*noise(N,3,60,1,75),0,1)); c=mix(c,hexc('#8f7f68'),(idn>.90)*.4); c=mix(c,hexc('#3f4444'),ss(.5,2.,noise(N,2,30,1.1,76))*.5); c=mix(flat('#a29c8c'),c,fc); c=mix(c,hexc('#4c5740'),ss(1.,2.2,noise(N,2,24,1.2,77))*.5); put(9,c,h,.9,S)
# 毡布 2 米：乱毛、缝线、油渍
S=2.; n1=noise(N,2,30,1.1,80); fz=noise(N,60,500,.35,81); fb=noise(N,20,300,.7,82); sm=np.minimum(np.abs(((x+noise(N,1,5,1.2,83)*.004)*2)%1-.5),1); sx=np.abs(((x+noise(N,1,5,1.2,83)*.004)*2)%1-.5)*S/2; stc=(sx<.014)&(((y*46)%1)<.55); sd=1-ss(.0,.03,sx); h=fz*.0016+fb*.0014+n1*.004-sd*.010+stc*.006; c=mix(flat('#8d8474'),hexc('#b5ab98'),ss(-1.4,1.4,n1+fb*.35)); c=mix(c,hexc('#5b5042'),ss(.5,2.2,noise(N,2,20,1.2,84))*.55); c=mix(c,hexc('#3d3429'),np.maximum(sd*.45,stc*.8)); put(11,c,h,.97,S)
# 窗：一格一扇，步步锦的棂子，糊着纸
def rect(d,x0,y0,x1,y1,v): d.rectangle([x0*N,y0*N,x1*N-1,y1*N-1],fill=v)
im=Image.new('L',(N,N),0); D=ImageDraw.Draw(im); b=.062; t=.020
for q in ((0,0,1,b),(0,1-b,1,1),(0,0,b,1),(1-b,0,1,1),(.5-b*.6,0,.5+b*.6,1)): rect(D,*q,255)
for s0 in (b,.5+b*.6):
    s1=s0+(.5-b*1.6)
    for i in range(1,4): X=s0+(s1-s0)*i/4; rect(D,X-t/2,b,X+t/2,1-b,200)
    for j in range(1,8): Y=b+(1-2*b)*j/8; rect(D,s0,Y-t/2,s1,Y+t/2,200)
    for (i0,j0) in ((1,2),(1,5)): rect(D,s0+(s1-s0)*i0/4+t/2,b+(1-2*b)*j0/8+t/2,s0+(s1-s0)*(i0+2)/4-t/2,b+(1-2*b)*(j0+1)/8-t/2,0)
bar=np.asarray(im)/255.; bs=np.asarray(im.filter(ImageFilter.GaussianBlur(2)))/255.; pp=noise(N,2,40,1.1,90); tear=ss(2.35,2.42,noise(N,3,30,1.3,91)); c=mix(flat('#cbbd98'),hexc('#e6dcbd'),ss(-1.2,1.2,pp)); c=mix(c,hexc('#a08c62'),ss(.5,2,noise(N,2,16,1.2,92))*.5); c=mix(c,hexc('#15110d'),tear*.95); wd=mix(flat('#4e3524'),hexc('#6e4d34'),ss(-1.2,1.2,noise(N,3,120,.8,93))); c=np.where(bar[...,None]>.3,wd,c); shd=np.clip(np.roll(np.roll(bs,9,0),6,1)-bs,0,1); c*=(1-.45*shd)[...,None]; put(6,c,bs*.030+pp*.0004,np.where(bar>.3,.75,.95),1.,cv=15)
# 门：一格一对，横穿木、铁皮钉、铺首衔环
pl=(x*8); pf=pl%1; pid=np.floor(pl).astype(int); to=np.random.default_rng(9).uniform(.82,1.12,8)[pid]; gr=np.fft.irfft2(np.fft.rfft2(noise(N,1,420,.45,95))*np.exp(-(np.fft.fftfreq(N)[:,None]*N/4.)**2),s=(N,N)); gr/=gr.std(); gp=1-ss(.02,.07,np.minimum(pf,1-pf)); mid=1-ss(.004,.010,np.abs(x-.5)); c=mix(flat('#4a2f1f'),hexc('#70492f'),ss(-1.4,1.4,gr))*to[...,None]; h=gr*.0008-gp*.006-mid*.02
im=Image.new('L',(N,N),0); D=ImageDraw.Draw(im); iron=Image.new('L',(N,N),0); I=ImageDraw.Draw(iron)
for Y in (.10,.36,.64,.90):
    rect(D,.0,Y-.022,.488,Y+.022,150); rect(D,.512,Y-.022,1.,Y+.022,150)
    for i in range(16):
        X=(i+.5)/16
        if abs(X-.5)<.03: continue
        D.ellipse([(X-.012)*N,(Y-.012)*N,(X+.012)*N,(Y+.012)*N],fill=255); I.ellipse([(X-.012)*N,(Y-.012)*N,(X+.012)*N,(Y+.012)*N],fill=255)
for X in (.42,.58): D.ellipse([(X-.036)*N,(.50-.036)*N,(X+.036)*N,(.50+.036)*N],fill=235); I.ellipse([(X-.036)*N,(.50-.036)*N,(X+.036)*N,(.50+.036)*N],fill=230); D.arc([(X-.030)*N,(.505)*N,(X+.030)*N,(.575)*N],0,360,fill=255,width=9); I.arc([(X-.030)*N,(.505)*N,(X+.030)*N,(.575)*N],0,360,fill=255,width=9)
q=np.asarray(im.filter(ImageFilter.GaussianBlur(3)))/255.; ir=np.asarray(iron)/255.; c=np.where((np.asarray(im)[...,None]>90)&(ir[...,None]<.3),c*1.12,c); c=mix(c,mix(flat('#2a2623'),hexc('#54483c'),ss(-1,1,noise(N,8,200,.8,96))),ir); c=mix(c,hexc('#8b8474'),ss(.5,2.,noise(N,2,20,1.1,97)+(y-.6)*2)*.45); c*=(1-.5*np.clip(np.roll(q,8,0)-q,0,1))[...,None]; c=mix(c,hexc('#120c08'),np.maximum(gp*.7,mid*.95)); put(7,c,h+q*.022,np.where(ir>.4,.55,.82),1.,cv=15)
# 彩画：上半条旋子菱花，下半条卷云莲瓣（v 各占半格）
p=np.asarray(Image.open('build/t/paint_c.webp').convert('RGB').resize((N,N//2),Image.LANCZOS))/255.; p=p**2.2; c=np.zeros((N,N,3)); c[:N//2]=p; yy=(y[N//2:]-.5)*2; xx=(x[N//2:]*8)%1; cid=np.floor(x[N//2:]*8).astype(int)%2; d=np.hypot((xx-.5)*1.0,(yy-.86)*1.28); r1=(d<.62)&(yy<.86); pet=np.where(cid[...,None]==0,hexc('#1f5e58'),hexc('#23418c')); q=np.broadcast_to(hexc('#8b2418'),(N//2,N,3)).copy()
for rad,col in ((.62,'#d9b45a'),(.585,None),(.47,'#e6d8b0'),(.43,None),(.30,'#c23a22'),(.17,'#e8c25a')): m=((d<rad)&(yy<.88))[...,None]; q=np.where(m,pet*(1.35 if rad==.43 else 1.) if col is None else hexc(col),q)
for a,b_,col in ((0,.10,'#c9a04a'),(.10,.14,'#17120e'),(.88,.91,'#17120e'),(.91,1.01,'#c9a04a')): q=np.where(((yy>=a)&(yy<b_))[...,None],hexc(col),q)
c[N//2:]=q; wr=ss(.8,1.6,noise(N,3,120,1.,99)+.4*gr); c=mix(c,hexc('#6f5a45'),wr*.8); put(14,c*.9,gr*.0006-wr*.001,.62+.2*wr,2.)
# 鎏金：锤打的坑，低处发黑
n1=noise(N,1,14,1.2,101); n2=noise(N,30,400,.8,102); h=n1*.0012+n2*.00022; dk=ss(1.3,2.6,n1+n2*.25); c=mix(flat('#d9a040'),hexc('#efc063'),ss(-1.6,1.6,n1)); c=mix(c,hexc('#6a4420'),dk*.55); put(15,c,h,.33+.05*n1.clip(-1,1)+.25*dk,1.)
# 16 素石：一整块的石头，凿痕、水渍、苔点；也当骨头用
r_=np.random.default_rng(160); n1=noise(N,1,16,1.3,160); n2=noise(N,12,260,1.,161); n3=noise(N,2,40,1.2,162); a,b,ci,rv=cells(N,30,163,.95); pit=(1-ss(.0,.22,a))*(rv[ci]>.55); h=n1*.0022+n2*.0010-pit*.0035; c=mix(flat('#8b8a84'),hexc('#b3b0a6'),ss(-1.6,1.8,n1*.7+n2*.55)); c=mix(c,hexc('#6f6c62'),ss(.9,2.2,n3)*.5); c=mix(c,hexc('#a4a68c'),ss(1.5,2.3,noise(N,3,60,1.2,164))*.45); put(16,c,h,.80+.05*n2.clip(-1,1),2.)
# 17 皮子：一块块缝起来的兽皮
wx,wy=noise(N,2,8,1.4,170)*.03,noise(N,2,8,1.4,171)*.03; f1,f2,ci,rv=cells(N,4,172,.8); e=f2-f1; seam=1-ss(.0,.055,e); fur=noise(N,40,420,.4,173); n1=noise(N,2,30,1.2,174); st=ss(.35,.8,np.sin((x*30+y*18)*2*np.pi))*ss(.13,.07,e)*ss(.02,.045,e); h=ss(0,.16,e)*.010+fur*.0010+st*.004; P_=np.array([hexc(q) for q in ('#6d4e35','#8a6846','#54402f','#9a8467','#7a5a3e','#463629','#b09a78')]); c=P_[(rv[ci]*6.99).astype(int)]*(1+.10*fur.clip(-2,2)[...,None]+.16*n1.clip(-2,2)[...,None]); c=mix(c,hexc('#1c1510'),seam*.85); c=mix(c,hexc('#c9b48c'),st*.8); put(17,c,h,.86,2.)
import os; Image.fromarray(np.concatenate(C)).save('web/assets/w/hc.webp',quality=82,method=6); m=Image.fromarray(np.concatenate(M)); m.resize((OUT//2,OUT*9),Image.LANCZOS).save('web/assets/w/hn.webp',quality=86,method=6); print('hc',os.path.getsize('web/assets/w/hc.webp'),'hn',os.path.getsize('web/assets/w/hn.webp'),round(time.time()-t0,1))
W=np.concatenate([np.concatenate(C[i*6:i*6+6],1) for i in range(3)]); Image.fromarray(W).resize((2400,1200),Image.LANCZOS).save('build/wall.jpg',quality=88)
