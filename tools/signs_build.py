"""牌坊匾额、楹联、布幡：一张带透明的大图 → web/assets/signs.webp。字是马善政毛笔楷书（OFL）。python tools/signs_build.py"""
import sys,re,glob,io; sys.path.insert(0,'tools'); import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter; from fontTools.ttLib import TTFont
from sdf import fbm,mix,ss
D='npm/f/msz/package/'; css=open(D+'400.css',encoding='utf8').read(); FT={}
for m in re.finditer(r'@font-face\s*\{(.*?)\}',css,re.S):
    f=re.search(r'files/([\w-]+\.woff2)',m[1]); u=re.search(r'unicode-range:([^;]+);?',m[1])
    if f and u:
        for r in u[1].split(','): a,_,z=r.strip()[2:].partition('-'); a=int(a,16); z=int(z,16) if z else a; [FT.setdefault(c,f[1]) for c in range(a,z+1)]
C={}
def font(ch,sz):
    f=FT[ord(ch)]
    if f not in C: t=TTFont(D+'files/'+f); t.flavor=None; b=io.BytesIO(); t.save(b); C[f]=b.getvalue()
    return ImageFont.truetype(io.BytesIO(C[f]),sz)
def glyph(ch,w,h):
    """一个字的墨迹，撑满 w×h"""
    F=font(ch,320); b=F.getbbox(ch); im=Image.new('L',(b[2]-b[0]+8,b[3]-b[1]+8),0); ImageDraw.Draw(im).text((4-b[0],4-b[1]),ch,255,font=F); k=min(w/im.width,h/im.height); im=im.resize((max(1,int(im.width*k)),max(1,int(im.height*k))),Image.LANCZOS); o=Image.new('L',(w,h),0); o.paste(im,((w-im.width)//2,(h-im.height)//2)); return np.asarray(o).astype(float)/255
def tn(h,w,f,s=0,o=4): y,x=np.meshgrid(np.arange(h)/200,np.arange(w)/200,indexing='ij'); return fbm(np.stack([x.ravel(),y.ravel(),np.full(x.size,s*3.1)],1),f,o).reshape(h,w)
hx=lambda h: np.array([int(h[i:i+2],16) for i in (1,3,5)])/255.
A=np.zeros((1024,2048,4)); S={}
def put(name,x,y,rgb,al): h,w=al.shape; A[y:y+h,x:x+w]=np.dstack([rgb,al]); S[name]=[x/2048,1-(y+h)/1024,(x+w)/2048,1-y/1024]
def banner(name,x,text,bg,ink,edge,seed,w=200,h=1010):
    yy,xx=np.meshgrid(np.arange(h)/h,np.arange(w)/w,indexing='ij'); n=tn(h,w,1.3,seed); n2=tn(h,w,9,seed+5); c=np.ones((h,w,3))*hx(bg); c=c*(1+.16*n+.10*n2)[...,None]; c=mix(c,hx(edge),((xx<.07)|(xx>.93)).astype(float)); c=mix(c,hx(edge),((yy<.018)).astype(float)); weave=1+.04*np.sin(np.arange(w)*2.2)[None,:]+.04*np.sin(np.arange(h)*2.2)[:,None]; c=c*weave[...,None]; m=len(text); g=int(h*.80/m)
    for i,ch in enumerate(text): t=glyph(ch,int(w*.70),int(g*.92)); y0=int(h*.06+i*g); x0=int(w*.15); wear=ss(-.75,.05,tn(*t.shape,6,seed+i)); q=c[y0:y0+t.shape[0],x0:x0+t.shape[1]]; q[:]=mix(q,hx(ink),t*(.55+.45*wear))
    c=mix(c,hx('#2a211a'),ss(.72,1.05,yy+.12*n)*.55); al=np.ones((h,w)); tail=.90+.055*np.abs(np.sin(xx*np.pi*2))+.02*tn(h,w,4,seed+9); al=np.where(yy>tail,0,al); al=np.where((n2>.46)&(yy>.6),0,al); put(name,x,7,np.clip(c,0,1),al)
banner('b0',4,'佛子今夜登坛','#c8901f','#1a100a','#7a1c12',1); banner('b1',210,'二十年太平','#b9891f','#1a100a','#7a1c12',2); banner('b2',416,'普天同庆','#8e1812','#e8b84a','#c08a24',3)
def couplet(name,x,text,seed,w=150,h=1010):
    n=tn(h,w,2.0,seed); n2=tn(h,w,11,seed+3); yy,xx=np.meshgrid(np.arange(h)/h,np.arange(w)/w,indexing='ij'); c=np.ones((h,w,3))*hx('#17110d')*(1+.4*n+.25*n2)[...,None]; b=((xx<.075)|(xx>.925)|(yy<.012)|(yy>.988)); c=np.where(b[...,None],hx('#a9782c')*(1+.4*n2)[...,None],c); g=int(h*.95/len(text))
    for i,ch in enumerate(text): t=glyph(ch,int(w*.70),int(g*.84)); y0=int(h*.025+i*g+g*.08); x0=int(w*.15); wear=ss(-.8,-.2,tn(*t.shape,7,seed+i)); q=c[y0:y0+t.shape[0],x0:x0+t.shape[1]]; q[:]=mix(q,hx('#d9a441'),t*(.35+.65*wear))
    put(name,x,7,np.clip(c,0,1),np.ones((h,w)))
couplet('ca',626,'一念起山高路远',11); couplet('cb',782,'一念落雪尽灯明',12)
def board(name,y,text,bg,ink,seed,w=1000,h=300):
    n=tn(h,w,1.6,seed); n2=tn(h,w,10,seed+3); yy,xx=np.meshgrid(np.arange(h)/h,np.arange(w)/w,indexing='ij'); c=np.ones((h,w,3))*hx(bg)*(1+.35*n+.2*n2)[...,None]; g=int(w*.92/len(text))
    for i,ch in enumerate(text): t=glyph(ch,int(g*.80),int(h*.80)); x0=int(w*.04+i*g+g*.10); y0=int(h*.10); wear=ss(-.85,-.25,tn(*t.shape,7,seed+i)); q=c[y0:y0+t.shape[0],x0:x0+t.shape[1]]; q[:]=mix(q,hx(ink),t*(.3+.7*wear))
    cr=np.abs(tn(h,w,2.6,seed+20,3)); c=mix(c,hx('#0a0807'),(cr<.012)*.7); put(name,1036,y,np.clip(c,0,1),np.ones((h,w)))
board('回头是岸',6,'回头是岸','#13283f','#dca845',21); board('莫问来路',312,'莫问来路','#13283f','#dca845',22); board('半山亭',618,'半山亭','#2b1710','#d0a050',23)
for i,(nm,cl) in enumerate((('red','#a3140f'),('saf','#c7801c'),('white','#c9c4b8'),('dark','#241d18'))): x=1036+i*250; w,h=244,90; n=tn(h,w,6,40+i); put(nm,x,926,np.clip(np.ones((h,w,3))*hx(cl)*(1+.3*n)[...,None],0,1),np.ones((h,w)))
al=A[...,3]; 
from sdf import dilate
rgb=dilate(A[...,:3],al>.5); im=Image.fromarray((np.dstack([rgb,al])*255+.5).astype('u1')); im.save('web/assets/signs.webp',quality=88,method=5); im.resize((1024,512),Image.LANCZOS).save('web/assets/s/signs.webp',quality=86,method=5); import json; json.dump(S,open('build/signs.json','w')); print('匾和幡',im.size)
