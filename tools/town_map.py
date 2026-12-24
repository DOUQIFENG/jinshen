# build/town.json → 平面图。python tools/town_map.py 出图名 每行几个 [每格像素]
import sys,json,ctypes,numpy as np
sys.path.insert(0,'tools')
from PIL import Image,ImageDraw
import landpy
D=json.load(open('build/town.json')); X=D['X']; n=np.load('build/world/net.npz'); L=landpy.Land(); L.net(n['P'],n['T'],n['O'],n['K']); per=int(sys.argv[2]); N=int(sys.argv[3]) if len(sys.argv)>3 else 640; ims=[]
HC=dict(shop1=(196,120,70),shop2=(196,120,70),inn=(210,90,60),temple=(230,180,40),temple2=(230,180,40),pagoda=(235,150,30),well=(60,90,160),fence=(120,90,60),yard=(225,225,220),stage=(200,60,60),bfire=(255,80,0),jetty=(150,110,70),stilt=(160,130,90),boat1=(90,60,40),boat2=(90,60,40),cwall=(90,90,96),cgate=(70,70,76),ctower=(70,70,76))
for q in D['L']:
    s=q['s']; W=s['r']*2.5; st=W/N; x0,z0=s['x']-W/2,s['z']-W/2; L.tiles(x0-700,z0-700,x0+W+700,z0+W+700); o=np.zeros((N,N,8),'f4'); landpy.L.prep(ctypes.c_double(x0),ctypes.c_double(z0),ctypes.c_double(x0+W),ctypes.c_double(z0+W)); g=landpy.L.gridA; g.argtypes=[ctypes.c_double]*3+[ctypes.c_int]*2+[ctypes.c_float,ctypes.c_void_p]; g(x0,z0,st,N,N,2.,o.ctypes.data)
    h=np.maximum(o[...,0],np.where(o[...,1]>-900,o[...,1],-1e9)); gz,gx=np.gradient(h,st); sh=np.clip(.72+(-gx*.8-gz*.8)*.8,.3,1.3)[...,None]; c=np.zeros((N,N,3)); c[:]=(150,162,110); m=np.clip(o[...,4:5]*1.5,0,1)*(o[...,6:7]>.5); c+=(np.array([190,190,90])-c)*m; c+=(np.array([200,172,136])-c)*np.clip(o[...,3:4]*1.2,0,1); c=np.where(o[...,3:4]>.92,np.array([176,178,184.]),c); w=(o[...,1]>o[...,0]+.02)&(o[...,6]<.5); c[w]=(110,150,190); im=Image.fromarray(np.clip(c*sh,0,255).astype('u1')); d=ImageDraw.Draw(im,'RGBA'); P=lambda x,z:((x+W/2)/st,(z+W/2)/st)
    for x,z,k,kd in q['tr']: p=P(x,z); r=max(1.5,2.2*k/st); d.ellipse([p[0]-r,p[1]-r,p[0]+r,p[1]+r],fill=(30,90,40,120))
    for nm,x,y,z,a,k in q['it']:
        b=[v*k for v in X[nm]]; co,si=np.cos(a),np.sin(a); f=lambda u,v:P(x+u*co+v*si,z-u*si+v*co); col=HC.get(nm,(170,100,80)); d.polygon([f(b[0],b[2]),f(b[1],b[2]),f(b[1],b[3]),f(b[0],b[3])],fill=col+(230,),outline=(30,30,30,255)); d.line([f((b[0]+b[1])/2,(b[2]+b[3])/2),f((b[0]+b[1])/2,b[3])],fill=(255,255,255,255))
    for x,y,z,a,k in q['sp']: p=P(x,z); d.ellipse([p[0]-2,p[1]-2,p[0]+2,p[1]+2],fill=(255,0,120,255))
    d.text((4,3),f"#{s['i']} t{s['t']} {len(q['it'])}",fill=(0,0,0)); ims.append(im)
im=Image.new('RGB',(N*per,N*-(-len(ims)//per)))
for j,r in enumerate(ims): im.paste(r,(j%per*N,j//per*N))
im.save(f'build/{sys.argv[1]}.png')
