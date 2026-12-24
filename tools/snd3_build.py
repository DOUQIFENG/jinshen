"""大世界的声音：水花、划水、溪水、海浪、鸟、虫、草地脚步、四爪落地、小铃。numpy 合成 → web/snd/*.mp3，名单写进 list.json 的 c9
python tools/snd3_build.py [名…]"""
import json, os, sys, time
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from snd_build import (SR,T,noise,bp,lp,hp,sweep,nz,dist,rev,fo,add,thump,knock,enc)
from snd2_build import buf,tone,tail
N3={}; PRE=.25; LOOP={ 'brook':8.,'sea':14.,'night':7.,'town':10. }
def s3(f): N3[f.__name__]=f; return f
def ring(x,L,x_=1.):
    """首尾叠起来接成一圈，前后再留一小段"""
    n=int(L*SR); k=int(x_*SR); y=x[:n].copy(); w=np.linspace(0,1,k); y[:k]=y[:k]*np.sqrt(w)+x[n:n+k]*np.sqrt(1-w); p=int(PRE*SR); return np.concatenate([y[-p:],y,y[:p]])
def bub(b,t,f,d,g,up=1.6):
    """一个水泡：音高往上翘"""
    q=T(d*4); add(b,sweep(f*(1+(up-1)*np.clip(q/d/2,0,1)))*np.exp(-q/d)*np.clip(q/.0015,0,1),t,g)
def splash_(d,lo,hi,dec,g,n,seed):
    r=np.random.default_rng(seed); b=buf(d); t=T(d); w=bp(noise(len(t),seed),lo,hi); e=np.clip(t/.006,0,1)*np.exp(-t/dec)+.35*np.clip((t-.05)/.12,0,1)*np.exp(-np.maximum(t-.17,0)/(dec*1.7)); b+=w*e*.8; add(b,thump(120,46,.07,1.6,.03),0,g)
    for i in range(n): bub(b,.05+d*.55*r.random()**1.4,r.uniform(380,1900),r.uniform(.008,.03),r.uniform(.05,.22))
    return fo(rev(b,.8,.16,seed+1,200,5000),.1)
@s3
def splash(): return splash_(1.25,380,6200,.17,1.1,46,901)
@s3
def splash2(): return splash_(.7,600,7000,.085,.35,20,907)
def stroke(seed):
    t=T(.75); u=t/.75; r=np.random.default_rng(seed); b=bp(noise(len(t),seed),220,2300)*np.sin(np.pi*np.clip(u*1.15,0,1))**1.6*.7
    for i in range(16): bub(b,.12+.5*r.random(),r.uniform(300,1100),r.uniform(.01,.035),r.uniform(.06,.2))
    return fo(b,.12)
@s3
def swim1(): return stroke(911)
@s3
def swim2(): return stroke(917)
@s3
def brook():
    L=LOOP['brook']+1.2; b=buf(L); r=np.random.default_rng(921); t=T(L); b+=bp(noise(len(t),921),500,2600)*.10*(1+.3*lp(noise(len(t),922),1.2)*60); b+=bp(noise(len(t),923),120,420)*.10
    for i in range(int(L*62)): bub(b,r.random()*L,r.choice([420,560,740,980,1300,1750])*r.uniform(.85,1.2),r.uniform(.006,.030),.02+.16*r.random()**3)
    return ring(b,LOOP['brook'])
@s3
def sea():
    L=LOOP['sea']+2.; t=T(L); b=np.zeros(len(t)); n=noise(len(t),931)
    for i,(p,c,a) in enumerate(((0.,0,1.),(.5,3.1,.8))):
        ph=((t/7.+p)%1.); e=np.where(ph<.38,(ph/.38)**2.2,np.exp(-(ph-.38)/.19)); w=lp(bp(noise(len(t),932+i),60,900),700)*e*.9+bp(noise(len(t),935+i),1200,6000)*e**2.2*np.where(ph<.36,.10,.34); b+=w*a
    return ring(b+lp(n,160)*.10,LOOP['sea'],1.6)
@s3
def night():
    """夜里的虫：几只，各叫各的"""
    L=LOOP['night']+1.2; t=T(L); b=np.zeros(len(t))
    for i,(f,rt,on,off,g) in enumerate(((4310,31,.42,.36,.5),(3820,27,.6,.9,.32),(5050,44,.3,.55,.22),(2650,13,1.1,1.7,.16))): cyc=on+off; ph=((t+i*.7)%cyc); e=np.clip(ph/.03,0,1)*np.clip((on-ph)/.05,0,1); b+=np.sin(2*np.pi*f*t*(1+.002*np.sin(2*np.pi*.7*t)))*(.5-.5*np.cos(2*np.pi*rt*t))**1.6*e*g
    return ring(rev(b,.7,.25,941,800,7000)[:len(b)],LOOP['night'])
@s3
def town():
    """集市底子：远远的人声，听不清说什么，夹几下敲打"""
    from snd2_build import VOW; from snd_build import voice
    L=LOOP['town']+1.2; b=buf(L); r=np.random.default_rng(951)
    for k in range(11):
        t=r.uniform(0,L-1.2)*.98; d=r.uniform(.5,1.2); f=r.choice([112,126,140,188,206,232])*r.uniform(.94,1.08); fm=[(min(1,q/6),VOW[r.choice(list('oaue'))]) for q in range(7)]; x=voice(d,[(q/5,f*(1+r.uniform(-.13,.13))) for q in range(6)],fm,961+k,.10,.10,1.2,[(q/7,r.uniform(.2,1)) for q in range(7)]+[(1,.1)]); add(b,lp(nz(x),1500)[:len(b)-int(t*SR)-1],t,r.uniform(.12,.30))
    for k in range(5): add(b,knock(.03,981+k,900,520,400,2200),r.uniform(.2,L-1),.10)
    b+=bp(noise(len(b),955),180,700)*.012; return ring(rev(b,1.2,.45,957,200,2600)[:len(b)],LOOP['town'])
def chirp(L):
    """一串啁啾：(时刻,起音高,止音高,长,响)"""
    b=buf(max(a+d for a,_,_,d,_ in L)+.5)
    for a,f0,f1,d,g in L: t=T(d); u=t/d; e=np.sin(np.pi*np.clip(u,0,1))**.7; f=f0+(f1-f0)*u; add(b,(sweep(f)+.18*sweep(f*2))*e,a,g)
    return fo(rev(b,1.6,.34,991,900,8000),.2)
@s3
def bird1(): r=np.random.default_rng(1001); return chirp([(i*.115+.02*r.random(),r.uniform(3300,4600),r.uniform(2700,5200),r.uniform(.05,.09),r.uniform(.5,1)) for i in range(9)])
@s3
def bird2(): return chirp([(0,905,880,.22,1.),(.36,690,668,.34,.95),(1.35,905,880,.22,.9),(1.71,690,668,.34,.85)])
@s3
def bird3(): r=np.random.default_rng(1009); return chirp([(i*.17,3900+500*np.sin(i),2900,.06,.8) for i in range(4)]+[(.86+i*.055,5200,4300,.035,.55) for i in range(11)])
@s3
def crow(): 
    b=buf(1.6)
    for k,a in enumerate((0,.52)): t=T(.34); f=560*(1-.18*t/.34); s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.5+noise(len(t),1021+k)*.45; add(b,(bp(s,900,1500)+.7*bp(s,1900,2800))*np.sin(np.pi*np.clip(t/.34,0,1))**.6,a,1-.2*k)
    return fo(rev(b,1.8,.4,1023,500,4500),.3)
def grass(seed,g):
    d=.26; t=T(d); b=bp(noise(len(t),seed),1400,7000)*np.exp(-((t-.030)/.026)**2)*.5+bp(noise(len(t),seed+1),2600,9000)*np.exp(-((t-.085)/.035)**2)*.28; add(b,thump(105,54,.030,1.4,.012),0,g); return fo(b,.05)
@s3
def grass1(): return grass(1031,.62)
@s3
def grass2(): return grass(1037,.55)
@s3
def grass3(): return grass(1043,.7)
def paw(seed,f):
    d=.34; t=T(d); b=bp(noise(len(t),seed),200,1700)*np.exp(-t/.022)*.55; add(b,thump(f,38,.055,1.9,.018),0,1.); add(b,bp(noise(len(t),seed+3),2500,8000)*np.exp(-((t-.05)/.03)**2)*.20,0,1.); return fo(b,.08)
@s3
def paw1(): return paw(1051,96)
@s3
def paw2(): return paw(1057,84)
@s3
def ling(): return fo(rev(tone((1870,2935,4410,5890,7350),(.75,.48,.30,.18,.10),(1,.55,.40,.22,.12),1.9,1061),1.4,.28,1063,600,8000),.4)
# 大世界里用得着的旧声音
OLD='thud1 thud2 thud3 smack1 smack2 smack3 pak1 pak2 pak3 krak claw1 claw2 wood1 wood2 stone1 stone2 debris1 debris2 tick1 tick2 land stomp boom glint whoosh bigwhoosh throw roll lift crumble hurt breath eff1 eff2 eff3 pain1 pain2 roar step1 step2 step3 cloth gong wind drone drumA drumB lullB'.split()
LATER={'town'}   # 街上有人了再放进去
def job(n):
    x=np.nan_to_num(N3[n]()); x=x-x.mean(); x=x if n in LOOP else tail(x); return n,bytes(enc(x,88 if n in LOOP else 80)),len(x)/SR
if __name__=='__main__':
    t0=time.time(); L=json.load(open('web/snd/list.json')); want=sys.argv[1:] or [n for n in N3 if n not in LATER]
    with ProcessPoolExecutor(3) as ex: R=list(ex.map(job,want))
    for n,m,d in R: open(f'web/snd/{n}.mp3','wb').write(m)
    L['c9']=OLD+[n for n in N3 if n not in LATER]; L.setdefault('len',{}).update({k:[PRE,v] for k,v in LOOP.items() if k not in LATER}); json.dump(L,open('web/snd/list.json','w'),separators=(',',':'))
    print(len(R),'个声音',sum(len(m) for _,m,_ in R)//1024,'KB',round(time.time()-t0,1),'s'); print({n:round(d,2) for n,_,d in R})
