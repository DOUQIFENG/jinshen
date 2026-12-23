"""第二章的贴图：金砖地、千佛墙、经幡 → build/t/。python tools/tiles2_build.py [brick] [qian] [fan]"""
import sys,os,time; sys.path.insert(0,'tools')
exec(open('tools/tiles_build.py').read().split('\nN=2048')[0].split('"""',2)[2])
from sdf import *
W=sys.argv[1:] or ['brick','qian','fan']
def grid(n): return np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n,indexing='ij')
if 'brick' in W:                                                       # 金砖：.8 米见方，错半块，磨得发亮
    N=2048; S=4.8; y,x=grid(N); k=6; v=(y+noise(N,1,6,1.2,125)*.0009)*k; r=np.floor(v).astype(int)%k; u=(x+noise(N,1,6,1.2,126)*.0009)*k+(r%2)*.5; ci=np.floor(u).astype(int)%k; fu=u%1; fv=v%1; rng=np.random.default_rng(11); idn=rng.random((k,k))[r,ci]; id2=rng.random((k,k))[r,ci]
    d=np.minimum(np.minimum(fu,1-fu),np.minimum(fv,1-fv))*S/k+noise(N,10,120,1.,127)*.0016; f1,f2,ci2,_=cells(N,11,128); n1=noise(N,2,26,1.1,129); n2=noise(N,20,340,.85,130); n3=noise(N,90,700,.6,131)
    crk=np.where(idn>.60,1-ss(0,.030,f2-f1+noise(N,10,120,1,132)*.010),0)*ss(-.5,.6,noise(N,2,12,1.2,133)); chip=ss(.55,1.5,noise(N,14,120,1.1,134)+.8*(1-ss(0,.05,d)))*(1-ss(.012,.05,d))
    h=ss(.0015,.009,d)*.007+(idn-.5)*.0036+(rng.uniform(-1,1,(k,k))[r,ci]*(fu-.5)+rng.uniform(-1,1,(k,k))[r,ci]*(fv-.5))*.0030-crk*.0040-chip*.0055+n1*.0009+n2*.00028+n3*.00010-.0011*ss(.8,2.,noise(N,30,260,.9,135))
    c=mix(np.broadcast_to(hexc('#34363a'),(N,N,3)),hexc('#53534f'),ss(-1.6,1.6,n1*.55+(id2-.5)*3.2)); c=mix(c,hexc('#25272b'),ss(.1,2,n2)*.45); c=mix(c,hexc('#6a5b48'),ss(.4,2.,noise(N,3,50,1.2,136))*.32); c=mix(c,hexc('#15151a'),np.maximum((1-ss(.001,.010,d)),crk)*.90); c=mix(c,hexc('#7b776c'),chip*.55)
    save('brick',c,h,np.clip(.34+.09*ss(-1,1.5,n1)+.05*n2*.5+.35*chip+.25*crk+.30*(1-ss(.001,.012,d)),.2,.95),S)
if 'qian' in W:                                                        # 千佛墙：一格 .425 米，四乘四一铺
    G,R1,NI,ST=1,2,3,4; n=512; V=lambda *a: np.array(a,float)
    def niche(k):
        s=Sculpt(); s.box((0,.5,-.30),(.60,.60,.30),.0,mat=R1); s.box((0,.36,-.02),(.355,.30,.20),.02,op=SUB,k=.01,mat=NI); s.cyl((0,.58,-.02),.355,.355,.20,.02,rot=(90,0,0),op=SUB,k=.01,mat=NI)
        s.tor((0,.58,.0),.385,.026,(90,0,0),k=.006,mat=G,sy=1.0); s.box((0,.30,.0),(.45,.28,.10),.0,op=SUB,k=.004,mat=NI) if 0 else None
        for x in (-.385,.385): s.cone((x,.07,.0),(x,.58,.0),.026,.026,k=.006,mat=G)
        s.box((0,.022,.0),(.60,.030,.045),.012,k=.006,mat=G); s.box((0,.985,.0),(.60,.012,.020),.008,k=.006,mat=G)
        for x in (-.46,.46): s.ell((x,.90,.0),(.055,.055,.030),k=.01,mat=G)
        for i in range(9): a=(i-4)*.30; s.ell((.245*np.sin(a),.118,-.10+.135*np.cos(a)),(.040,.048,.030),(0,np.degrees(a),0),k=.010,mat=G)
        s.ell((0,.125,-.10),(.225,.045,.125),k=.02,mat=G); s.tor((0,.62,-.185),.175,.014,(90,0,0),k=.004,mat=G); s.tor((0,.40,-.195),.265,.012,(90,0,0),k=.004,mat=G); s.cyl((0,.62,-.205),.17,.17,.012,.004,rot=(90,0,0),k=.004,mat=G)
        s.ell((0,.212,-.075),(.235,.062,.135),k=.02,mat=G)
        for x in (-1,1): s.ell((x*.165,.205,-.03),(.085,.056,.085),k=.03,mat=G)
        s.ell((0,.385,-.115),(.128,.170,.090),k=.04,mat=G); s.cone((-.105,.495,-.115),(.105,.495,-.115),.058,.058,k=.03,mat=G)
        s.cone((.150,.480,-.11),(.195,.345,-.075),.050,.046,k=.02,mat=G)
        if k==1: s.cone((.195,.345,-.075),(.130,.455,.02),.043,.030,k=.015,mat=G); s.ell((.120,.500,.030),(.030,.048,.016),k=.012,mat=G)
        else: s.cone((.195,.345,-.075),(.035,.280,.040),.043,.032,k=.015,mat=G)
        s.cone((-.150,.480,-.11),(-.195,.345,-.075),.050,.046,k=.02,mat=G)
        if k==2: s.cone((-.195,.345,-.075),(-.185,.235,.045),.043,.030,k=.015,mat=G); s.ell((-.183,.185,.060),(.028,.045,.016),k=.012,mat=G)
        else: s.cone((-.195,.345,-.075),(-.035,.278,.040),.043,.032,k=.015,mat=G)
        s.ell((0,.272,.050),(.060,.024,.034),k=.016,mat=G); s.cone((0,.52,-.11),(0,.57,-.10),.040,.040,k=.02,mat=G); s.ell((0,.640,-.095),(.072,.092,.078),k=.015,mat=G); s.ell((0,.735,-.110),(.036,.034,.036),k=.018,mat=G)
        for x in (-1,1): s.ell((x*.073,.625,-.100),(.012,.040,.018),k=.006,mat=G); s.ell((x*.028,.648,-.030),(.020,.006,.010),op=SUB,k=.006,mat=G); s.cone((x*.010,.668,-.024),(x*.048,.664,-.036),.006,.004,k=.006,mat=G)
        s.ell((0,.632,-.022),(.010,.022,.012),k=.008,mat=G); s.ell((0,.598,-.026),(.020,.006,.010),k=.004,mat=G)
        for i in range(5): s.curve([(-.10+.02*i,.50-.02*i,-.045),(-.02+.02*i,.40-.035*i,-.022),(.10,.34-.03*i,-.040)],[.006,.007,.005],n=6,k=.006,mat=G)
        return s
    yy,xx=np.meshgrid((np.arange(n)+.5)/n,(np.arange(n)+.5)/n-.5,indexing='ij'); HM=[];MT=[]
    for k in range(3):
        s=niche(k); p=np.stack([xx.ravel(),yy.ravel(),np.full(n*n,.16)],1).astype('f4'); m=np.zeros(n*n,'i4')
        for _ in range(46): d,m=s.field(p); p[:,2]-=np.maximum(d,.0002)*.8
        HM.append(np.maximum(p[:,2],-.24).reshape(n,n)); MT.append(m.reshape(n,n)); print('佛龛',k,round(time.time()-t0,1),flush=True)
    N=2048; C=.425; S=1.7; rng=np.random.default_rng(21); pat=rng.integers(0,3,(4,4)); pat[0,0]=1; h=np.zeros((N,N),'f4'); m=np.zeros((N,N),'i4'); dm=rng.random((4,4)); idm=np.zeros((N,N),'f4')
    for i in range(4):
        for j in range(4):
            a=HM[pat[i,j]]; b=MT[pat[i,j]]; fl=rng.random()<.4 and pat[i,j]!=0; a,b=(a[:,::-1],b[:,::-1]) if fl else (a,b); sl=np.s_[i*n:i*n+n,j*n:j*n+n]; h[sl]=a; m[sl]=b; idm[sl]=dm[i,j]
    # 图像第 0 行是上面，uv 的 v 朝上
    h=h[::-1]; m=m[::-1]; idm=idm[::-1]; h=h*C; n1=noise(N,2,30,1.1,140); n2=noise(N,16,300,.9,141); n3=noise(N,4,60,1.2,142); y,x=grid(N); fy=1-((y*4)%1); fx=(x*4)%1
    from scipy.ndimage import uniform_filter as UF, gaussian_filter as GF, maximum_filter as MF
    occ=np.clip(1-(GF(h,22,mode='wrap')-h)/.030,.12,1)*np.clip(1-(GF(h,6,mode='wrap')-h)/.016,.3,1); edge=np.clip((h-GF(h,4,mode='wrap'))/.0030,0,1); gold=m==G
    fl=ss(.9,1.35,n3+.35*n2-.8*edge*0+(idm-.5)*1.1); c=np.where((m==NI)[...,None],mix(np.broadcast_to(hexc('#3a0d0b'),(N,N,3)),hexc('#5d1a13'),ss(-1.4,1.4,n1)),mix(np.broadcast_to(hexc('#5f1812'),(N,N,3)),hexc('#7d271a'),ss(-1.4,1.4,n1))); g=mix(np.broadcast_to(hexc('#a87427'),(N,N,3)),hexc('#dcae55'),ss(-1.2,1.6,n1+.4*n2)); g=mix(g,hexc('#f0cd7c'),edge*.55); g=mix(g,hexc('#4a2c17'),(1-occ)*.85); g=mix(g,hexc('#6b2418'),fl*.8); c=np.where(gold[...,None],g,c)
    dust=ss(.2,.9,np.clip(np.gradient(h,axis=0)*n*1.4,0,1))*.55; c=mix(c,hexc('#7e7668'),np.clip(dust,0,1)*.6); c=mix(c,hexc('#120b09'),ss(.3,2.,n1+.3*n2)*.45); c=c*(.35+.65*occ)[...,None]; met=np.where(gold,.92*(1-fl)*(1-.7*dust),0); ro=np.where(gold,.36+.10*ss(-1,1,n2)+.35*fl+.3*dust,.80); h2=h+n2*.00012-fl*gold*.0006+noise(N,60,600,.7,143)*.00008
    save('qian',c,h2,ro,S,ao=occ,met=met)
if 'fan' in W:                                                         # 经幡：四条，每条一句
    from PIL import Image,ImageDraw,ImageFont; import glob
    from fontTools.ttLib import TTFont
    f=[p for p in glob.glob('npm/**/*zhi-mang-xing*chinese-simplified*400*.woff2',recursive=True)]+[p for p in glob.glob('npm/**/*ma-shan-zheng*chinese-simplified*400*.woff2',recursive=True)]; ft=TTFont(f[0]); ft.flavor=None; ft.save('build/fan.ttf'); print('字体',f[0])
    TX=['佛本无相','一念成佛','苦海无边','回头是岸']; w,hh=512,2048; F=ImageFont.truetype('build/fan.ttf',360); im=np.zeros((hh,w*4,3),'f4'); al=np.zeros((hh,w*4),'f4')
    for k,tx in enumerate(TX):
        g=Image.new('L',(w,hh),0); d=ImageDraw.Draw(g)
        for i,ch in enumerate(tx): b=d.textbbox((0,0),ch,font=F); d.text((w/2-(b[0]+b[2])/2,300+i*380-(b[1]+b[3])/2+90),ch,font=F,fill=255)
        q=np.asarray(g).astype('f4')/255; yy,xx=np.meshgrid(np.arange(hh)/hh,np.arange(w)/w,indexing='ij'); nz1=noise(1024,2,40,1.1,150+k); nz1=np.tile(nz1,(2,1))[:hh,:w]; nz2=np.tile(noise(1024,30,400,.7,160+k),(2,1))[:hh,:w]
        c=mix(np.broadcast_to(hexc('#a5762f'),(hh,w,3)),hexc('#c79a4a'),ss(-1.5,1.5,nz1)); bd=np.minimum(xx,1-xx); c=np.where((bd<.075)[...,None],hexc('#5a1710'),c); c=np.where((np.abs(bd-.085)<.007)[...,None],hexc('#d9b867'),c); c=np.where((yy<.055)[...,None],hexc('#5a1710'),c); c=np.where((np.abs(yy-.062)<.004)[...,None],hexc('#d9b867'),c); c=np.where((yy>.900)[...,None],hexc('#5a1710'),c); c=np.where((np.abs(yy-.895)<.004)[...,None],hexc('#d9b867'),c)
        c=mix(c,hexc('#17100c'),q*(.90-.35*ss(.6,1.8,nz2+nz1*.4))); c=mix(c,hexc('#3d2a18'),ss(.3,1.9,nz1+.4*nz2)*.55); c=mix(c,hexc('#1b120c'),ss(.72,1.,yy)*.45*(.6+.4*ss(-1,1,nz1))); c=c*(.86+.10*np.sin(xx*w*1.7)*np.sin(yy*hh*1.7))[...,None]
        tail=.955+.040*np.abs(((xx*3)%1)-.5)*2-.014*nz1*.3; hole=ss(1.75,1.95,nz1+.35*nz2+.9*ss(.75,1.,yy)); a=(yy<tail)*(1-hole); im[:,k*w:(k+1)*w]=c; al[:,k*w:(k+1)*w]=a
    a=np.concatenate([srgb(np.clip(im,0,1)),al[...,None]],-1)[::1]; s=a.reshape(hh//2,2,w*2,2,4).mean((1,3)); Image.fromarray((s*255+.5).astype('u1'),'RGBA').save('build/t/fan.webp',quality=84,method=6); print('fan',s.shape,os.path.getsize('build/t/fan.webp')//1024,'KB')
