# python tools/spec.py out.png a.wav [b.wav …]  波形 + 频谱图 + 分段响度
import sys,wave,numpy as np,scipy.signal as S
from PIL import Image,ImageDraw
rows=[]
for f in sys.argv[2:]:
    w=wave.open(f); x=np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).mean(1)/32768; sr=w.getframerate(); W=1800
    fr,t,Z=S.stft(x,sr,nperseg=4096,noverlap=4096-max(256,len(x)//W)); D=20*np.log10(np.abs(Z)+1e-6); q=np.geomspace(35,14000,240); I=np.array([np.interp(q,fr,D[:,i]) for i in np.linspace(0,D.shape[1]-1,W).astype(int)]).T[::-1]
    v=np.clip((I+90)/70,0,1); im=np.stack([v**.8,v**1.6,np.clip(v*1.5,0,1)*(1-v)+v**3],2); im=Image.fromarray((im*255).astype('u1'))
    wv=Image.new('RGB',(W,110),(12,14,20)); d=ImageDraw.Draw(wv); n=len(x)//W
    for i in range(W): s=x[i*n:(i+1)*n]; r=np.sqrt((s**2).mean()); a=np.abs(s).max(); d.line((i,55-a*52,i,55+a*52),fill=(90,120,170)); d.line((i,55-r*52,i,55+r*52),fill=(240,200,120))
    for k in range(0,int(len(x)/sr)+1,5): d.text((k*sr/len(x)*W+2,2),f'{k}s',fill=(200,200,200))
    c=Image.new('RGB',(W,352)); c.paste(wv,(0,0)); c.paste(im,(0,111)); d=ImageDraw.Draw(c); d.text((4,96),f.split('/')[-1],fill=(255,255,255)); [d.text((2,111+240-np.log(h/35)/np.log(14000/35)*240-6),str(h),fill=(160,220,160)) for h in (60,120,250,500,1000,2000,4000,8000)]; rows.append(c)
    k=int(.05*sr); e=np.array([np.sqrt((x[i:i+k]**2).mean()) for i in range(0,len(x)-k,k)]); L=20*np.log10(e+1e-6); print(f.split('/')[-1],'整体 %.1f dB'%(20*np.log10(np.sqrt((x**2).mean()))),'分位 10/50/90/99: ',np.percentile(L,[10,50,90,99]).round(1),'最长静音 s',max((len(s) for s in ''.join('1' if v<-55 else '0' for v in L).split('0')),default=0)*.05)
o=Image.new('RGB',(1800,356*len(rows))); [o.paste(r,(0,356*i)) for i,r in enumerate(rows)]; o.save(sys.argv[1])
