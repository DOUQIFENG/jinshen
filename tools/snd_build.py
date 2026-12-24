"""全部声音：numpy 合成 → MP3 → 打成一个包"""
import numpy as np, json, time, lameenc
from scipy import signal as S
from concurrent.futures import ProcessPoolExecutor
SR=44100; t0=time.time()
def T(d): return np.arange(int(d*SR))/SR
def env(t,a,d,p=1.): return np.clip(t/a,0,1)*np.exp(-np.maximum(t-a,0)/d)**p
def noise(n,seed): return np.random.default_rng(seed).standard_normal(n)
def bp(x,lo,hi,o=2): return S.sosfilt(S.butter(o,[max(lo,10),min(hi,SR*.48)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return S.sosfilt(S.butter(o,min(f,SR*.48),fs=SR,output='sos'),x)
def hp(x,f,o=2): return S.sosfilt(S.butter(o,f,'high',fs=SR,output='sos'),x)
def sweep(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
def nz(x,p=.9): return x/(np.abs(x).max()+1e-9)*p
def dist(x,k): return np.tanh(x*k)/np.tanh(k)
def rev(x,d=1.2,w=.3,seed=5,lo=200,hi=5000,pre=.012):
    n=int(d*SR); ir=noise(n,seed)*np.exp(-np.arange(n)/SR*6.9/d); ir=bp(ir,lo,hi); ir=np.concatenate([np.zeros(int(pre*SR)),ir]); ir/=np.sqrt((ir**2).sum()); y=S.fftconvolve(x,ir); z=np.zeros(len(y)); z[:len(x)]=x; return z+y*w
def fade(x,o=.03,i=.0): n=int(o*SR); x=x.copy(); x[-n:]*=np.linspace(1,0,n); k=int(i*SR); 
def fo(x,o=.03,i=.001):
    x=x.copy(); n=int(o*SR); x[-n:]*=np.linspace(1,0,n)**1.5; k=max(1,int(i*SR)); x[:k]*=np.linspace(0,1,k); return x
def put(b,x,t,g=1.): i=int(t*SR); n=min(len(x),len(b)-i); 
def add(b,x,t,g=1.):
    i=int(t*SR)
    if i>=len(b): return
    n=min(len(x),len(b)-i); b[i:i+n]+=x[:n]*g
def grains(d,n,seed,f=(900,5200),dec=(.004,.03),early=2.5,amp=1.):
    """碎裂：许多小脆响"""
    r=np.random.default_rng(seed); b=np.zeros(int((d+.1)*SR))
    for i in range(n):
        t=d*r.random()**early; q=T(r.uniform(*dec)*6); fq=r.uniform(*f); g=np.exp(-q/r.uniform(*dec)); x=(np.sin(2*np.pi*fq*q+r.uniform(0,6))*.6+noise(len(q),seed*99+i)*.5)*g; add(b,x,t,amp*r.uniform(.2,1)*(1-t/d*.7))
    return b
def thump(f0,f1,d,k=1.5,sweept=.05): t=T(d*5); return dist(sweep(f1+(f0-f1)*np.exp(-t/sweept))*env(t,.001,d),k)
SND={}
# 中频的“实”劲：小喇叭也听得见的那一下
def knock(d,seed,f0=430,f1=165,lo=150,hi=700): t=T(d*7); x=sweep(f1+(f0-f1)*np.exp(-t/.012))*np.exp(-t/d); n=bp(noise(len(t),seed),lo,hi)*np.exp(-t/(d*.7))*2.4; return dist((x+n)*np.clip(t/.0008,0,1),1.8)
def mixin(x,y,g): n=min(len(x),len(y)); x=x.copy(); x[:n]+=y[:n]*g; return x
def snd(f): SND[f.__name__]=f; return f
@snd
def thud1(): x=thump(170,52,.10,2.2,.022); x=x+.35*fo(lp(noise(len(x),1),900)*np.exp(-T(len(x)/SR)[:len(x)]/.03)); return mixin(x,knock(.045,1),.85)
@snd
def thud2(): x=thump(140,40,.17,2.6,.03); x+=.3*lp(noise(len(x),2),700)*np.exp(-np.arange(len(x))/SR/.04); return mixin(x*.8,knock(.075,2,400,185,170,760),1.35)
@snd
def thud3(): x=thump(115,30,.30,3.2,.05); x+=.35*lp(noise(len(x),3),500)*np.exp(-np.arange(len(x))/SR/.07); return rev(mixin(x*.78,knock(.12,3,360,170,150,680),1.45),.9,.25,3,40,1400)
def clay(seed,d,n,big):
    r=np.random.default_rng(seed); b=np.zeros(int((d+.15)*SR)); t=T(.12); a=noise(len(t),seed)*np.exp(-t/.007); add(b,bp(a,350,6500)*1.3,0); a=noise(len(t),seed+1)*np.exp(-t/.022); add(b,bp(a,180,1700)*1.1,.001)
    for f in r.uniform(260,900,3): q=T(.09); add(b,np.sin(2*np.pi*f*q)*np.exp(-q/.014),0,.5)
    b+=np.pad(grains(d,n,seed+7,(700,5200),(.002,.014),2.2,.55),(0,len(b)))[:len(b)]; return dist(b*1.2,1.4)
@snd
def clay1(): return clay(11,.28,26,0)
@snd
def clay2(): return clay(23,.34,34,0)
@snd
def clay3(): return clay(37,.42,46,1)
@snd
def clay4(): x=clay(41,.6,80,1); return rev(x,.7,.22,4,300,5000)
# 命中的“脆”劲：能量集中在 600～5000 赫兹，手机喇叭也放得出来
def smack(seed,d,body,top,k2=.45):
    n=int((d*8+.06)*SR); t=np.arange(n)/SR; a=bp(noise(n,seed),1800,9500)*np.exp(-t/.0022)*2.1; b=bp(noise(n,seed+1),620,top)*np.exp(-t/d)*1.7; f=body*(1+1.2*np.exp(-t/.006)); c=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/(d*1.15))
    x=dist((a+b+c)*np.clip(t/.0004,0,1),2.6); k=int(.011*SR); y=x.copy(); y[k:]+=x[:-k]*k2; return fo(y,.02,.0003)
@snd
def smack1(): return smack(401,.015,540,4600)
@snd
def smack2(): return smack(411,.024,430,4200)
@snd
def smack3(): return rev(smack(421,.038,335,3800,.55),.6,.22,31,350,5200)
# 武打片里那一声“啪”：起头极脆，中频顶满，后面拖一小截、被一刀掐断
def pak(seed,d,hold,f,top,g):
    n=int((hold+.07)*SR); t=np.arange(n)/SR; a=hp(noise(n,seed),2600)*np.exp(-t/.0016)*1.5; b=bp(noise(n,seed+1),560,top)*np.exp(-t/d)*2.6; c=np.sin(2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t/.009)))/SR)*np.exp(-t/(d*1.6))*1.1
    r=bp(noise(n,seed+2),420,2800)*np.clip(t/.006,0,1)*np.exp(-t/(hold*1.5))*np.clip((hold-t)/.016+1,0,1)*g; x=(a+b+c)*np.clip(t/.0003,0,1)+r; k=int(.010*SR); y=x.copy(); y[k:]+=x[:-k]*.42; return fo(dist(y,3.0),.012,.0003)
@snd
def pak1(): return pak(461,.017,.055,640,5400,.55)
@snd
def pak2(): return pak(467,.026,.090,520,5000,.70)
@snd
def pak3(): return pak(473,.042,.150,390,4400,.85)
# 爪子撕过泥胎：四道错开几毫秒的刮响
def claw(seed,d,hi):
    r=np.random.default_rng(seed); b=np.zeros(int((d+.28)*SR))
    for i in range(4): l=d*r.uniform(.72,1); y=nz(sweepbp(l,800,hi*r.uniform(.8,1.1),seed+i,.14),1); q=T(l)[:len(y)]; add(b,y*(.45+.55*np.abs(S.sawtooth(2*np.pi*(88+37*i)*q))),i*.008,.75)
    add(b,grains(d+.12,26,seed+9,(1500,6500),(.001,.006),1.5,.5),.012); return dist(b*1.5,1.6)
@snd
def claw1(): return claw(431,.13,5200)
@snd
def claw2(): return claw(441,.16,4300)
# 重击：断裂声加长尾巴
@snd
def krak():
    b=np.zeros(int(1.3*SR)); add(b,smack(451,.045,300,3600,.6),0,1.1); add(b,stone(453,.62),.004,.75); add(b,clay(455,.5,70,1),.010,.7); add(b,thump(120,34,.22,3.2,.05),0,.55); add(b,knock(.10,457,520,210,220,1100),0,.8); add(b,grains(.9,70,459,(500,4200),(.002,.016),1.7,.55),.03); return rev(b,1.1,.3,33,250,4600)
def wood(seed):
    b=np.zeros(int(.5*SR)); r=np.random.default_rng(seed)
    for f,g,d in ((r.uniform(170,230),1,.05),(r.uniform(420,520),.7,.03),(r.uniform(900,1200),.4,.015)): q=T(.3); add(b,np.sin(2*np.pi*f*q)*np.exp(-q/d),0,g)
    t=T(.2); add(b,bp(noise(len(t),seed)*np.exp(-t/.012),600,5000),0,.9)
    for i in range(16): q=T(.02); add(b,bp(noise(len(q),seed+i),1200,7000)*np.exp(-q/.003),r.random()**2*.25,r.uniform(.2,.8))
    return dist(b,1.3)
@snd
def wood1(): return wood(3)
@snd
def wood2(): return wood(8)
def stone(seed,pit):
    b=np.zeros(int(.5*SR)); r=np.random.default_rng(seed); q=T(.35)
    for i in range(7): f=r.uniform(500,3600)*pit; add(b,np.sin(2*np.pi*f*q+r.uniform(0,6))*np.exp(-q/r.uniform(.008,.05)),0,r.uniform(.2,.7))
    t=T(.1); add(b,bp(noise(len(t),seed)*np.exp(-t/.006),800,9000),0,1.1); return dist(b,1.2)
@snd
def stone1(): return stone(5,1.)
@snd
def stone2(): return stone(9,.7)
def debris(seed,d,n,f): x=grains(d,n,seed,f,(.003,.02),1.4,.8); return rev(x,.5,.15,seed,400,6000)
@snd
def debris1(): return debris(51,.9,40,(500,3600))
@snd
def debris2(): return debris(52,.7,26,(350,2400))
@snd
def tick1(): return stone(71,1.25)*np.exp(-np.arange(int(.5*SR))/SR/.05)
@snd
def tick2(): return stone(77,.85)*np.exp(-np.arange(int(.5*SR))/SR/.06)
@snd
def crumble():
    b=np.zeros(int(1.9*SR)); add(b,clay(61,.5,60,1),0,.9); add(b,grains(1.6,150,62,(250,3200),(.004,.03),1.7,.7),.03); t=T(1.8); add(b,lp(noise(len(t),63),420)*np.exp(-t/.45)*np.clip(t/.03,0,1)*2.2,0); add(b,thump(90,36,.22,2),.02,.8); return rev(b,.8,.2,6)
@snd
def collapse():
    b=np.zeros(int(4.6*SR)); r=np.random.default_rng(64)
    for i in range(15): tt=r.random()**1.2*2.6; add(b,thump(r.uniform(80,130),r.uniform(28,44),r.uniform(.12,.3),2.4),tt,r.uniform(.4,1)); add(b,clay(100+i,.4,40,1),tt,r.uniform(.3,.8))
    add(b,grains(3.6,420,65,(220,3000),(.004,.03),1.3,.6),.05); t=T(4.4); add(b,lp(noise(len(t),66),260)*np.exp(-t/1.3)*np.clip(t/.05,0,1)*3.4,0); return rev(b,1.6,.3,7,60,3000)
@snd
def shatter(): b=np.zeros(int(1.3*SR)); add(b,stone(81,.6),0,1); add(b,thump(150,45,.14,2),0,.9); add(b,grains(1.1,110,82,(450,4600),(.003,.022),1.9,.8),.01); return rev(b,.7,.2,8)
@snd
def crack(): b=np.zeros(int(1.2*SR)); r=np.random.default_rng(91); [add(b,clay(92+i,.15,10,0),r.random()*.9,r.uniform(.25,.7)) for i in range(9)]; return rev(b,.8,.3,9)
@snd
def crack2(): b=np.zeros(int(1.6*SR)); [add(b,clay(120+i,.2,18,1),x,g) for i,(x,g) in enumerate(((0,1),(.12,.5),(.2,.8),(.5,.35),(.62,.6)))]; add(b,thump(110,34,.3,3),0,.9); return rev(b,1.2,.35,10)
@snd
def boom():
    b=np.zeros(int(2.2*SR)); add(b,thump(130,27,.42,3.4,.06),0,1.1); add(b,stone(84,.45),0,.55); t=T(1.6); add(b,lp(noise(len(t),85),320)*np.exp(-t/.28)*2.4,0); add(b,knock(.16,84,300,150,130,560),0,1.0); add(b,grains(1.2,90,86,(300,2800),(.003,.02),1.8,.5),.03); return rev(b,1.5,.32,11,40,2200)
@snd
def stomp(): b=np.zeros(int(1.0*SR)); add(b,thump(105,34,.2,2.4,.04),0,1); t=T(.5); add(b,lp(noise(len(t),87),520)*np.exp(-t/.07),0,1.6); add(b,knock(.09,87,320,165,140,620),0,1.0); return rev(b,.8,.2,12,40,1800)
def bellp(f0,d,seed,strike=1.):
    t=T(d); r=np.random.default_rng(seed); b=np.zeros(len(t))
    for k,g,dd in ((.5,.8,1.),(1,1,.85),(1.19,.7,.6),(1.5,.45,.5),(2.0,.55,.42),(2.51,.32,.3),(2.67,.25,.28),(3.01,.22,.2),(4.1,.16,.12),(5.4,.1,.08)):
        for q in (-1,1): b+=np.sin(2*np.pi*f0*k*(1+q*.0009*r.uniform(.6,1.6))*t+r.uniform(0,6))*np.exp(-t/(d*.32*dd))*g*.5
    n=T(.05); add(b,bp(noise(len(n),seed)*np.exp(-n/.006),1200,8000),0,1.6*strike); return b*np.clip(t/.002,0,1)
@snd
def bell(): return fo(rev(bellp(146,5.5,3),2.,.25,13,100,4000),.6)
@snd
def gong():
    t=T(6.5); r=np.random.default_rng(14); b=np.zeros(len(t))
    for i in range(46): f=62*(1+i*.37)*r.uniform(.96,1.04); b+=np.sin(2*np.pi*f*t+r.uniform(0,6)+.8*np.sin(2*np.pi*r.uniform(.4,2)*t))*np.exp(-t/(4.2/(1+i*.13)))*(1-np.exp(-t/(.004+.012*i)))/(1+i*.12)
    add(b,thump(80,40,.4,2),0,4); return fo(rev(b,2.5,.3,15,60,5000),1.)
@snd
def glint(): t=T(.7); b=sum(np.sin(2*np.pi*f*t)*np.exp(-t/d)*g for f,d,g in ((2093,.16,1),(3136,.12,.6),(4186,.08,.4),(5274,.05,.3))); return fo(rev(b,.9,.4,16,900,9000)*.8,.2)
def whoo(d,lo,hi,seed,pk=.45): t=T(d); u=t/d; e=np.where(u<pk,(u/pk)**2.2,((1-u)/(1-pk))**1.6); f=lo+(hi-lo)*e; n=noise(len(t),seed); out=np.zeros(len(t)); 
def sweepbp(d,lo,hi,seed,pk=.45,q=.7):
    """扫频带通：分段叠加"""
    n=int(d*SR); u=np.arange(n)/n; e=np.where(u<pk,(u/pk)**2.,(np.clip((1-u)/(1-pk),0,1))**1.6); f=lo+(hi-lo)*e; x=noise(n,seed); y=np.zeros(n); lb=np.geomspace(lo*.6,hi*1.6,18)
    for c in lb: w=np.exp(-(np.log(f/c)/q/.6)**2); y+=bp(x,c*.82,c*1.22,1)*w
    return y*e
@snd
def whoosh(): return nz(sweepbp(.34,280,1500,31,.5),.9)
@snd
def bigwhoosh(): return nz(sweepbp(.85,90,620,32,.55)+.4*sweepbp(.85,300,1600,33,.6),.95)
@snd
def throw(): return nz(sweepbp(.5,200,1000,34,.3),.9)
@snd
def roll(): t=T(.55); x=sweepbp(.55,160,700,35,.35)*.8; x+=lp(noise(len(t),36),900)*np.exp(-((t-.2)/.10)**2)*.8; return nz(x,.8)
@snd
def land(): b=np.zeros(int(.5*SR)); add(b,thump(130,48,.09,2),0,1); t=T(.35); add(b,bp(noise(len(t),37),300,3800)*np.exp(-t/.06),0,.9); return b
@snd
def lift(): b=np.zeros(int(.8*SR)); t=T(.5); add(b,bp(noise(len(t),38),120,900)*np.sin(np.pi*t/.5)**2*(.6+.4*np.sin(2*np.pi*31*t)),0,1.4); add(b,stone(39,.5),.03,.4); add(b,grains(.5,24,40,(500,2600),(.003,.015),1.,.5),.05); return b
@snd
def drag(): t=T(.8); x=bp(noise(len(t),41),140,1500)*(.45+.55*np.abs(S.sawtooth(2*np.pi*(19+4*np.sin(5*t))*t)))*np.sin(np.pi*t/.8)**.7; return rev(x,.6,.2,17)
def snowstep(seed): t=T(.24); r=np.random.default_rng(seed); x=bp(noise(len(t),seed),900,6500)*np.exp(-((t-.05)/.035)**2)*.8; x+=grains(.17,34,seed+1,(1800,7500),(.001,.004),1.,.5)[:len(t)]; x+=thump(100,55,.04,1.5)[:len(t)] if len(thump(100,55,.04,1.5))>=len(t) else np.pad(thump(100,55,.04,1.5),(0,len(t)))[:len(t)]; return x*.7
@snd
def step1(): return snowstep(201)
@snd
def step2(): return snowstep(211)
@snd
def step3(): return snowstep(223)
@snd
def snowfall(): t=T(1.8); return nz(lp(hp(noise(len(t),43),180),2600)*np.exp(-((t-.5)/.42)**2)+.8*lp(noise(len(t),44),260)*np.exp(-((t-.75)/.4)**2),.8)
@snd
def hurt(): b=np.zeros(int(.6*SR)); add(b,thump(190,46,.13,3),0,1); t=T(.3); add(b,bp(noise(len(t),45),250,2600)*np.exp(-t/.03),0,1.2); return b
# 嗓子：脉冲源过共振峰
def voice(d,f0,form,seed,breath=.3,rough=.3,drive=2.,ev=None):
    n=int(d*SR); t=np.arange(n)/SR; u=t/d; r=np.random.default_rng(seed); f=np.interp(u,*zip(*f0)); jit=lp(noise(n,seed),30)*rough*18; f=f*(1+.02*jit); ph=np.cumsum(f)/SR; saw=2*(ph%1)-1; pulse=np.where((ph%1)<.38,np.sin(np.pi*(ph%1)/.38)**2,0)-.2; sub=np.sign(np.sin(np.pi*ph))*.35; src=pulse*(1+sub*rough*2)+saw*.25+noise(n,seed+1)*breath*(.4+.6*(ph%1<.4)); out=np.zeros(n); K=len(form); 
    for i in range(len(form[0][1])):
        fr=np.interp(u,[a for a,_ in form],[b[i][0] for _,b in form]); g=np.interp(u,[a for a,_ in form],[b[i][1] for _,b in form]); bw=form[0][1][i][2]; y1=y2=0.; 
        # 分段滤波
        seg=1024; zi=np.zeros((1,2)); y=np.zeros(n)
        for s0 in range(0,n,seg): c=fr[s0]; R=np.exp(-np.pi*bw/SR); a=[1,-2*R*np.cos(2*np.pi*c/SR),R*R]; sos=np.array([[1-R,0,-(1-R)*R,*a]]); y[s0:s0+seg],zi=S.sosfilt(sos,src[s0:s0+seg],zi=zi)
        out+=y*g
    e=np.interp(u,*zip(*(ev or [(0,0),(.06,1),(.7,.8),(1,0)]))); return dist(nz(out)*e,drive)
HA=[(0,((620,1,160),(1050,.8,180),(2500,.35,260),(3400,.2,400))),(.35,((780,1,140),(1220,.85,170),(2650,.4,260),(3500,.2,400))),(1,((560,1,160),(980,.7,190),(2400,.3,260),(3300,.15,400)))]
HENG=[(0,((420,1,130),(1300,.5,200),(2400,.3,260),(3300,.1,400))),(.35,((290,1,90),(980,.35,180),(2200,.16,260),(3200,.05,400))),(1,((250,1,80),(900,.25,180),(2100,.1,260),(3100,.03,400)))]
GR_=[(0,((380,1,140),(900,.7,200),(2100,.4,300))),(.4,((640,1,160),(1150,.8,200),(2500,.5,300))),(1,((420,1,160),(820,.6,200),(2000,.3,300)))]
def big(x,w=.4,d=1.8,s=18): return fo(rev(x,d,w,s,60,3200),.2)
@snd
def ha(): return big(voice(.55,[(0,88),(.2,104),(1,70)],HA,301,.35,.5,2.4),.35)
@snd
def heng(): return big(voice(.60,[(0,70),(.2,82),(1,56)],HENG,302,.25,.5,2.6),.35)
@snd
def haL(): return big(voice(1.7,[(0,80),(.15,112),(.6,98),(1,56)],HA,303,.45,.7,3.2,[(0,0),(.05,1),(.6,.95),(1,0)]),.5,2.6)
@snd
def hengL(): return big(voice(1.8,[(0,62),(.15,84),(.6,74),(1,44)],HENG,304,.35,.7,3.4,[(0,0),(.05,1),(.65,.9),(1,0)]),.5,2.6)
@snd
def groan(): return big(voice(1.5,[(0,78),(.3,64),(1,34)],HENG,305,.3,.9,3.,[(0,0),(.08,1),(.5,.7),(1,0)]),.5,2.2)
@snd
def inhale(): t=T(1.1); x=sweepbp(1.1,220,1500,46,.88); return nz(rev(x,.8,.3,19),.8)
@snd
def breath(): t=T(2.3); u=t/2.3; e=np.clip(t/.06,0,1)*np.clip((2.3-t)/.35,0,1); v=voice(2.3,[(0,96),(.3,108),(1,78)],HA,306,1.0,.8,3.); x=bp(noise(len(t),47),180,3800)*.8*(.8+.2*np.sin(2*np.pi*13*t))+lp(noise(len(t),48),220)*1.6; return fo(rev(nz(x)*.7*e+v[:len(t)]*.6*e,1.2,.25,20),.2)
@snd
def eff1(): return voice(.26,[(0,112),(.3,128),(1,84)],GR_,311,.5,.8,3.,[(0,0),(.08,1),(.4,.8),(1,0)])
@snd
def eff2(): return voice(.34,[(0,98),(.25,122),(1,72)],GR_,312,.5,.9,3.2,[(0,0),(.08,1),(.4,.8),(1,0)])
@snd
def eff3(): return voice(.22,[(0,126),(.3,140),(1,92)],GR_,313,.6,.8,2.8,[(0,0),(.08,1),(.4,.8),(1,0)])
@snd
def pain1(): return voice(.45,[(0,150),(.15,168),(1,86)],GR_,314,.5,.7,3.,[(0,0),(.05,1),(.3,.7),(1,0)])
@snd
def pain2(): return voice(.38,[(0,136),(.15,158),(1,92)],GR_,315,.5,.7,3.,[(0,0),(.05,1),(.3,.7),(1,0)])
@snd
def roar(): a=voice(1.9,[(0,74),(.12,132),(.5,118),(1,58)],GR_,316,.6,1.,4.,[(0,0),(.06,.9),(.2,1),(.7,.8),(1,0)]); b=voice(1.9,[(0,49),(.12,88),(.5,78),(1,39)],GR_,317,.6,1.,4.,[(0,0),(.06,.9),(.2,1),(.7,.8),(1,0)]); return big(a*.7+b*.6,.32,1.8)
@snd
def ripw(): b=np.zeros(int(2.2*SR)); r=np.random.default_rng(320); [add(b,wood(320+i),r.random()*1.7,r.uniform(.3,.9)) for i in range(16)]; t=T(2.); add(b,bp(noise(len(t),322),160,1200)*np.abs(S.sawtooth(2*np.pi*(9+6*t)*t))*.6*np.clip(t/1.5,0,1),0); return rev(b,.8,.2,21)
@snd
def gate(): b=np.zeros(int(3.2*SR)); add(b,thump(120,26,.5,3.4),0,1.2); [add(b,wood(340+i),x,g) for i,(x,g) in enumerate(((0,1),(.02,1),(.05,.8),(.11,.7),(.2,.6),(.34,.5),(.5,.4),(.72,.3)))]; t=T(1.8); add(b,lp(noise(len(t),341),600)*np.exp(-t/.3)*2.,0); add(b,bellp(92,2.6,342,.2),.02,.25); return rev(b,2.2,.4,22,50,3500)
@snd
def cloth(): b=np.zeros(int(.9*SR)); r=np.random.default_rng(350); t=T(.6); add(b,bp(noise(len(t),351),700,6000)*np.sin(np.pi*t/.6)*(.5+.5*np.abs(noise(len(t),352)*.4)),0,1); add(b,grains(.55,110,353,(1200,6500),(.001,.006),1.,.8),0); return b*.8
@snd
def heart(): b=np.zeros(int(.7*SR)); add(b,thump(80,44,.09,1.6),0,1); add(b,thump(70,40,.07,1.6),.22,.7); add(b,knock(.045,190,190,92,70,280),0,.5); add(b,knock(.04,191,170,85,70,250),.22,.35); return lp(b,520)
# 音乐：拍子 104，八小节一圈，头尾多录一段避免接缝
BPM=104.; BT=60/BPM; LEN=32*BT; PRE=.25
def loopify(x): n=int(LEN*SR); y=x[:n].copy(); tail=x[n:n+n]; y[:len(tail)]+=tail; p=int(PRE*SR); return np.concatenate([y[-p:],y,y[:p]])
def taiko(f,d,s,seed=0): x=thump(f*2.1,f,d,2.2,.035); n=len(x); tt=np.arange(n)/SR; x+=.85*bp(noise(n,seed),200,2400)*np.exp(-tt/.022)+.42*np.sin(2*np.pi*f*3.16*tt)*np.exp(-tt/.10)+.25*np.sin(2*np.pi*f*4.6*tt)*np.exp(-tt/.06); return x*s
def horn(f,d,seed): t=T(d); r=np.random.default_rng(seed); e=np.clip(t/.5,0,1)*np.clip((d-t)/.8,0,1); x=sum(S.sawtooth(2*np.pi*f*(1+q)*t+r.uniform(0,6)) for q in (-.004,0,.0035)); x=lp(x,190+260*np.mean(e),2)+.6*bp(x,300,620); return x*e
@snd
def drumA():
    b=np.zeros(int(LEN*2*SR)); 
    for bar in range(8):
        for p,g in ((0,1.),(1.5,.5),(2.5,.62),(3.5,.35)) if bar%2==0 else ((0,.9),(2,.55),(2.75,.4),(3.25,.5)): add(b,taiko(52,.32,g,bar),(bar*4+p)*BT)
        if bar%4==3:
            for q in range(6): add(b,taiko(72,.14,.25+.09*q,bar+q),(bar*4+2.5+q*.25)*BT)
    for i,(f,at) in enumerate(((36.7,0),(41.2,8),(36.7,16),(34.6,24))): add(b,horn(f*1.0,8*BT*1.05,400+i),at*BT,.23)
    return loopify(rev(b,1.6,.25,23,40,3000))
@snd
def drumB():
    b=np.zeros(int(LEN*2*SR)); r=np.random.default_rng(410)
    for bar in range(8):
        pat=[(0,1),(.75,.6),(1,.45),(1.5,.8),(2,.95),(2.5,.45),(2.75,.55),(3,.8),(3.5,.6),(3.75,.45)] if bar%2==0 else [(0,1),(.5,.5),(1,.8),(1.25,.45),(1.75,.6),(2,1),(2.5,.6),(3,.85),(3.25,.5),(3.5,.7),(3.75,.6)]
        for p,g in pat: add(b,taiko(60 if p%1==0 else 78,.20,g*.8,bar),(bar*4+p)*BT)
        for q in range(16):
            if q%4!=0: n=T(.05); add(b,bp(noise(len(n),500+q),2200,7000)*np.exp(-n/.008),(bar*4+q*.25)*BT,.18+.12*(q%2))
        add(b,wood(420),(bar*4+1)*BT,.35); add(b,wood(421),(bar*4+3)*BT,.4)
        if bar%4==0: add(b,bellp(196,3.,430,.8),(bar*4)*BT,.16)
    for i,(f,at) in enumerate(((73.4,0),(77.8,4),(73.4,8),(69.3,12),(73.4,16),(87.3,20),(82.4,24),(77.8,28))): add(b,horn(f,4*BT*1.05,440+i),at*BT,.22)
    return loopify(rev(b,1.2,.2,24,60,5000))
def pluck(f,d,seed,br=.5):
    n=int(d*SR); p=int(SR/f); r=np.random.default_rng(seed); buf=lp(r.uniform(-1,1,p),2600); out=np.zeros(n); x=np.zeros(n+p+2); x[:p]=buf
    g=.9965; b0=[0]*p; a=np.zeros(p+2); a[0]=1; a[p]=-g*br; a[p+1]=-g*(1-br); e=np.zeros(n); e[:p]=buf; return S.lfilter([1],a,e)
def flute(f,d,seed,v=5.2): t=T(d); vib=1+.0075*np.sin(2*np.pi*v*t)*np.clip((t-.25)/.4,0,1); ph=2*np.pi*np.cumsum(f*vib)/SR; e=np.clip(t/.09,0,1)*np.clip((d-t)/.18,0,1); x=np.sin(ph)+.32*np.sin(2*ph)+.12*np.sin(3*ph)+.05*np.sin(4*ph); return (x+bp(noise(len(t),seed),f*.8,f*3.2)*.22)*e*(.85+.15*np.sin(2*np.pi*v*t))
P=dict(d=293.66,e=329.63,g=392.,a=440.,b=493.88,D=587.33,E=659.26,G=783.99)
MOT=[('e',1.5),('g',.5),('a',2),('g',1),('e',1),('d',2),('e',1.5),('d',.5),('e',1),('g',1),('a',2),('D',1.5),('b',.5),('a',3)]
@snd
def lull():
    q=.62; b=np.zeros(int((sum(x for _,x in MOT)*q+4)*SR)); t=0
    for i,(n,l) in enumerate(MOT): add(b,flute(P[n],l*q*1.03,600+i),t,.42); add(b,pluck(P[n]/2,2.4,620+i),t,.30); t+=l*q
    for i,(f,at) in enumerate(((P['e']/4,0),(P['a']/4,2),(P['d']/4,5),(P['e']/4,7),(P['g']/4,9),(P['a']/4,12))): add(b,pluck(f,3.4,640+i,.4),at*q,.5)
    return fo(rev(b,2.6,.45,25,200,5000),1.2)
@snd
def lullB():
    q=.70; b=np.zeros(int((sum(x for _,x in MOT)*q+4)*SR)); t=0
    for i,(n,l) in enumerate(MOT): add(b,pluck(P[n],2.6,660+i,.5),t,.6); add(b,pluck(P[n]/2,2.8,680+i,.45),t+.01,.35); t+=l*q
    return fo(rev(b,3.0,.5,26,200,5000),1.2)
@snd
def wind():
    n=int(12*SR); x=noise(n,700); t=np.arange(n)/SR; a=bp(x,160,700)*(.6+.4*np.sin(2*np.pi*t/6)); b=bp(noise(n,701),500,1500)*(.35+.35*np.sin(2*np.pi*t/4+1))*.5; c=bp(noise(n,702),1400,2300,3)*np.clip(np.sin(2*np.pi*t/12-.6),0,1)**2*.25; y=nz(a+b+c,.8); k=int(1.*SR); w=np.linspace(0,1,k); y[:k]=y[:k]*np.sqrt(w)+y[-k:]*np.sqrt(1-w); y=y[:-k]; p=int(PRE*SR); return np.concatenate([y[-p:],y,y[:p]])
@snd
def drone():
    n=int((LEN+PRE*2)*SR); t=np.arange(n)/SR; k=1/LEN; b=np.zeros(n)
    for f,g in ((55,1),(82.5,.5),(110,.45),(65.4,.3),(165,.30),(220,.20),(329.6,.10)): f=round(f/k)*k; m=round(.21/k)*k; b+=(np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*(f+k)*t))*g*(.8+.2*np.sin(2*np.pi*m*t))
    return nz(b,.7)
@snd
def choir():
    d=9.; b=np.zeros(int(d*SR)); 
    for i,f in enumerate((110,164.8,220,261.6,329.6)):
        for q in (-.006,.005): v=voice(d,[(0,f*(1+q)),(1,f*(1+q))],[(0,((520,1,120),(900,.7,140),(2600,.12,260))),(1,((600,1,120),(1000,.7,140),(2600,.12,260)))],720+i*3+(q>0),.08,.02,1.2,[(0,0),(.3,1),(.65,1),(1,0)]); b+=v*(1 if i<3 else .5)
    return fo(rev(nz(b),3.5,.7,27,200,4000),1.)
@snd
def cry():
    b=np.zeros(int(6*SR))
    for i,(at,f,d) in enumerate(((.2,520,1.3),(1.7,560,.8),(2.6,540,1.6),(4.3,480,1.0))): v=voice(d,[(0,f*.86),(.25,f*1.08),(.7,f),(1,f*.72)],[(0,((700,1,140),(1500,.6,200),(3000,.3,300))),(1,((600,1,140),(1300,.5,200),(2900,.2,300)))],740+i,.25,.06,1.3,[(0,0),(.15,.8),(.4,1),(.75,.6),(1,0)]); add(b,v,at,.8)
    return fo(rev(lp(b,2600),3.2,1.1,28,250,3000)*.8,1.2)
@snd
def parade():
    b=np.zeros(int(9.5*SR)); q=.30
    for i in range(24): 
        g=(1,.4,.6,.5,.9,.4,.7,.3)[i%8]; add(b,taiko(120,.12,g,i),i*q); add(b,taiko(190,.05,.5,i+40),(i+.5)*q,.6)
        if i%2==0: t=T(.7); add(b,sum(np.sin(2*np.pi*f*t+f)*np.exp(-t/.16) for f in (1730,2411,3190,4020,5230))*.16+bp(noise(len(t),760+i),3000,9000)*np.exp(-t/.09)*.4,i*q,.8 if i%4==0 else .45)
    return fo(rev(lp(b,3200),2.2,.6,29,250,4000),1.)
@snd
def riser(): t=T(2.2); u=t/2.2; return fo((sweepbp(2.2,120,1800,770,.97)+sweep(50+90*u**2)*u**2*.8)*.8,.03)
def enc(x,k): x=nz(x,.93); e=lameenc.Encoder(); e.set_bit_rate(k); e.set_in_sample_rate(SR); e.set_out_sample_rate(SR if k>=80 else 32000); e.set_channels(1); e.set_quality(3); p=(x*32767).astype('<i2').tobytes(); return e.encode(p)+e.flush()
def job(n): x=np.nan_to_num(SND[n]()); x=x-x.mean() if n not in('drone',) else x; return n,bytes(enc(x,112 if n in('drumA','drumB') else 80 if n in('lull','lullB','choir','bell','gong') else 72)),len(x)/SR,x[::max(1,len(x)//400)][:400].tolist()
if __name__=='__main__':
    import sys
    if len(sys.argv)>1:   # 只重做点名的几个，直接写进 web/snd
        L=json.load(open('web/snd/list.json'))
        for n in sys.argv[1:]: _,m,d,_=job(n); open(f'web/snd/{n}.mp3','wb').write(m); L['names']+=[] if n in L['names'] else [n]; print(n,round(d,2),'s',len(m)//1024,'KB')
        json.dump(L,open('web/snd/list.json','w'),separators=(',',':')); sys.exit()
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,list(SND)))
    b=bytearray(); J={}
    for n,m,d,_ in R: J[n]=[len(b),len(m),round(d,3)]; b+=m
    J['_loop']=[PRE,LEN,11.]; open('build/raw/snd.bin','wb').write(b); json.dump(J,open('build/raw/snd.json','w'),separators=(',',':')); print(len(R),'个声音',len(b)//1024,'KB',round(time.time()-t0,1),'s'); print({n:round(d,2) for n,_,d,_ in R})
