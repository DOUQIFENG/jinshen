"""第二章的声音：木鱼、大鼓、铜壳、棍子、诵经，还有踩着木鱼点走的鼓组。numpy 合成 → web/snd/*.mp3，名单写进 list.json 的 c2
python tools/snd2_build.py            全部重做
python tools/snd2_build.py tokA plate  只重做点名的"""
import json, os, sys, time
import numpy as np
from scipy import signal as S
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from snd_build import (SR,T,noise,bp,lp,hp,sweep,nz,dist,rev,fo,add,grains,thump,knock,mixin,smack,sweepbp,wood,stone,taiko,bellp,voice,enc)
N2={}
def s2(f): N2[f.__name__]=f; return f
def buf(d): return np.zeros(int(d*SR))
def tone(fs,ds,gs,d,seed=0,bend=0.):
    """一组衰减的谐波：敲东西的骨架"""
    t=T(d); r=np.random.default_rng(seed); b=np.zeros(len(t))
    for f,q,g in zip(fs,ds,gs): b+=np.sin(2*np.pi*np.cumsum(f*(1+bend*np.exp(-t/.007)))/SR+r.uniform(0,.6))*np.exp(-t/q)*g
    return b*np.clip(t/.0006,0,1)
def slip(d,rate,modes,seed,jit=.25):
    """粘滑摩擦：一串不匀的小冲击去敲几个共振，门轴、铜关节、木梁都是这个声"""
    n=int(d*SR); u=np.arange(n)/n; r=np.random.default_rng(seed); f=np.interp(u,*zip(*rate)); ph=np.cumsum(f*(1+jit*lp(noise(n,seed),25)*9))/SR; k=np.flatnonzero(np.diff(np.floor(ph))>0); x=np.zeros(n); x[k]=r.uniform(.35,1,len(k))*r.choice([1,-1],len(k),p=[.8,.2]); q=T(max(m[1] for m in modes)*6); ir=sum(np.sin(2*np.pi*m[0]*q)*np.exp(-q/m[1])*m[2] for m in modes); return S.fftconvolve(x,ir)[:n]
RB=(1,1.47,1.93,2.56,3.24,4.05,5.1,6.4)
def bronze(seed,f0,d,dur,strike=1.,body=.6):
    """铜壳：不成倍数的几个频率，里头有人，闷得快"""
    r=np.random.default_rng(seed); t=T(dur); b=np.zeros(len(t))
    for i,k in enumerate(RB): f=f0*k*r.uniform(.965,1.035); b+=(np.sin(2*np.pi*f*t+r.uniform(0,6))+.5*np.sin(2*np.pi*f*r.uniform(1.004,1.011)*t))*np.exp(-t/(d/(1+i*.42)))*r.uniform(.6,1)/(1+i*.24)
    n=T(.05); add(b,bp(noise(len(n),seed+1),1500,9000)*np.exp(-n/.0022),0,1.5*strike); x=thump(210,95,.035,1.6,.01); add(b,x,0,body); return fo(dist(b*np.clip(t/.0005,0,1)*.6,1.7),min(.03,dur*.2),0)
# ---------- 木鱼和大鼓 ----------
def tok(f,seed,h):
    b=tone((f,f*2.04,f*3.12,f*4.55,f*6.3),(.105,.060,.034,.018,.010),(1,.62,.42,.26,.16),.6,seed,.16); n=T(.03); add(b,bp(noise(len(n),seed),500,3000)*np.exp(-n/.0045),0,h); add(b,thump(f*.9,f*.42,.05,1.4,.012),0,.5); return rev(dist(b,1.9),1.4,.30,seed,180,3000)
@s2
def tokA(): return tok(188,801,1.3)
@s2
def tokB(): return tok(236,803,.8)*.9
@s2
def dagu(): b=buf(2.35); add(b,taiko(50,.46,1,811),0,1); add(b,knock(.13,812,430,215,170,760),0,1.35); t=T(.4); add(b,bp(noise(len(t),813),300,2600)*np.exp(-t/.034),0,1.35); return fo(rev(b,2.,.38,41,45,2400),.4)
@s2
def dagu2(): b=buf(1.25); add(b,taiko(66,.24,.8,815),0,1); add(b,knock(.07,816,520,270,210,980),0,1.1); t=T(.2); add(b,bp(noise(len(t),817),420,3200)*np.exp(-t/.020),0,.9); return fo(rev(b,1.4,.28,42,60,2800),.3)
@s2
def dgL(): b=buf(1.35); add(b,taiko(56,.26,1,821),0,1); add(b,knock(.06,818,380,190,160,740),0,.8); return fo(rev(b,.9,.18,43,50,2400),.2)
@s2
def dgM(): b=buf(.7); add(b,taiko(88,.13,1,822),0,1); add(b,knock(.035,819,560,300,240,1300),0,.8); return fo(rev(b,.6,.14,44,80,3400),.12)
@s2
def dgR(): b=tone((740,1390,2210),(.016,.010,.006),(1,.7,.4),.12,823); n=T(.03); add(b,bp(noise(len(n),823),1800,7500)*np.exp(-n/.003),0,1.); return b
@s2
def bo():
    t=T(.9); r=np.random.default_rng(824); b=sum(np.sin(2*np.pi*f*t+r.uniform(0,6))*np.exp(-t/r.uniform(.10,.26)) for f in r.uniform(1300,7600,26))*.12; b+=bp(noise(len(t),825),2600,9500)*np.exp(-t/.11)*.9+bp(noise(len(t),826),900,3000)*np.exp(-t/.03)*.5; return fo(rev(b,.9,.2,45,500,7000),.2)
@s2
def qing(): return fo(rev(bellp(262,4.6,827,.25),2.6,.35,46,150,5000),1.)
# ---------- 脚步 ----------
def pad(seed): r=np.random.default_rng(seed); b=buf(.26); add(b,thump(r.uniform(98,112),46,.045,1.8,.014),0,.95); t=T(.12); add(b,bp(noise(len(t),seed),260,2600)*np.exp(-((t-.010)/.013)**2),0,1.1); add(b,knock(.022,seed+1,420,230,220,1000),.002,.8); [add(b,bp(noise(int(.006*SR),seed+3+i),2600,7000)*np.linspace(1,0,int(.006*SR)),x,.35) for i,x in enumerate((.006,.013,.021))]; return fo(rev(b,.5,.12,seed,200,3000),.06)
@s2
def pad1(): return pad(831)
@s2
def pad2(): return pad(841)
@s2
def pad3(): return pad(853)
def tread(seed,k,sp):
    """几个铜人一起落脚"""
    r=np.random.default_rng(seed); b=buf(.5)
    for i in range(k): x=r.random()*sp; add(b,thump(r.uniform(118,150),r.uniform(48,62),.055,1.8,.014),x,r.uniform(.5,.8)); t=T(.06); add(b,bp(noise(len(t),seed+i),500,3600)*np.exp(-t/.011),x,1.0); add(b,bronze(seed+20+i,r.uniform(620,980),.030,.2,.3,0),x+.004,.42)
    return fo(rev(b,.9,.2,seed,120,3600),.1)
@s2
def tread1(): return tread(861,4,.022)
@s2
def tread2(): return tread(877,5,.030)
METAL=((610,.030,1),(1130,.022,.8),(1870,.016,.6),(2760,.010,.4),(3900,.006,.25))
@s2
def treadT(): b=buf(1.1); add(b,tread(891,5,.03),0,1); add(b,thump(98,32,.20,2.6,.045),0,1.05); add(b,knock(.10,892,300,150,130,560),0,.8); x=slip(.45,((0,70),(.5,34),(1,14)),METAL,893); add(b,nz(x)*np.sin(np.pi*np.linspace(0,1,len(x)))**.6,.10,.35); return fo(rev(b,1.2,.28,47,50,3000),.2)
# ---------- 铜 ----------
@s2
def creak(): x=slip(.42,((0,38),(.35,120),(.8,84),(1,40)),METAL,901); u=np.linspace(0,1,len(x)); return fo(rev(nz(x)*np.sin(np.pi*u)**.7,.7,.2,48,300,5000),.08)
@s2
def cl1(): return fo(rev(bronze(911,455,.085,.42),.6,.12,49,300,5200),.08)
@s2
def cl2(): return fo(rev(bronze(921,520,.075,.40),.6,.12,50,300,5200),.08)
@s2
def cl3(): return fo(rev(bronze(931,392,.100,.46),.6,.12,51,300,5200),.08)
@s2
def clangA(): return fo(rev(bronze(941,372,.17,.8,1.,.9),.9,.18,52,250,5000),.15)
@s2
def clangB(): b=buf(1.6); add(b,bronze(951,246,.36,1.5,1.,1.),0,1); add(b,bronze(952,610,.10,.5,.6,0),.006,.45); add(b,thump(130,40,.16,2.4,.03),0,.8); return fo(rev(b,1.4,.26,53,180,4600),.3)
def ping(seed,f,d,g=1.): return bronze(seed,f,d,d*5+.05,.55,0)*g
def drop(seed,f,g=1.):
    """一片铜掉在砖上，蹦几下，最后转着停"""
    r=np.random.default_rng(seed); b=buf(1.0); t=0.; v=1.; dt=r.uniform(.15,.21)
    while v>.07: add(b,ping(seed+int(t*1000),f*r.uniform(.93,1.08),.075+.05*v),t,v*g); add(b,stone(seed+7,1.6)[:int(.03*SR)]*np.linspace(1,0,int(.03*SR)),t,.35*v*g); t+=dt; dt*=.70; v*=.62
    return b
@s2
def plate(): return fo(rev(drop(961,1180),.7,.14,54,500,6500),.12)
def crunch(seed,g=1.):
    r=np.random.default_rng(seed); b=buf(.32); t=T(.16); add(b,bp(noise(len(t),seed),800,7200)*np.exp(-t/.020),0,1.1); y=nz(sweepbp(.13,900,4600,seed+1,.12),1); add(b,y*(.4+.6*np.abs(S.sawtooth(2*np.pi*150*np.arange(len(y))/SR))),0,.7)
    for i in range(7): add(b,ping(seed+3+i,r.uniform(820,2300),.014),r.random()**1.5*.06,r.uniform(.4,.9))
    return dist(b*g,1.6)
@s2
def br1(): return fo(rev(crunch(971),.6,.13,55,400,6000),.08)
@s2
def burst():
    b=buf(1.9); r=np.random.default_rng(981); add(b,crunch(982),0,1.1); add(b,crunch(985),.035,.8); add(b,thump(142,38,.20,2.6,.035),0,1.0); add(b,knock(.09,983,420,200,180,800),0,.7); add(b,bronze(984,290,.20,1.,1.,.6),.004,.8)
    for i in range(13): add(b,drop(990+i*11,r.uniform(760,1900),r.uniform(.18,.5)),.08+r.random()**1.4*.85)
    return fo(rev(b,1.1,.22,56,200,5600),.3)
@s2
def clangC():
    b=buf(2.6); r=np.random.default_rng(1101); add(b,thump(120,30,.34,3.,.05),0,1.); add(b,bronze(1102,205,.5,1.8,1.,1.),0,.9)
    for i in range(12): x=.05+r.random()**1.1*1.25; add(b,bronze(1110+i,r.uniform(250,560),r.uniform(.08,.24),.9,1.,.8),x,r.uniform(.35,.8)); add(b,thump(r.uniform(110,140),r.uniform(38,52),.10,2.2,.025),x,r.uniform(.3,.6))
    for i in range(6): add(b,drop(1140+i*9,r.uniform(700,1500),.3),.5+r.random()*.9)
    return fo(rev(b,1.7,.3,57,120,4800),.4)
@s2
def heads():
    """十八个脑袋一起转过来，咔的一下停住"""
    b=buf(1.0); r=np.random.default_rng(1151)
    for i in range(7): x=slip(.24,((0,60),(.5,150),(1,90)),[(f*r.uniform(.85,1.2),q,g) for f,q,g in METAL],1152+i); add(b,nz(x)*np.sin(np.pi*np.linspace(0,1,len(x)))**.5,r.random()*.02,.22)
    for i in range(16): add(b,bronze(1170+i,r.uniform(480,900),.03,.2,.7,.3),.235+abs(r.normal(0,.008)),.24)
    return fo(rev(b,1.6,.4,58,180,4200),.3)
# ---------- 棍 ----------
@s2
def swish(): return nz(sweepbp(.27,420,3000,1201,.58)+.35*sweepbp(.27,160,900,1202,.6),.9)
def rod(seed,k=1.): r=np.random.default_rng(seed); b=tone([f*k*r.uniform(.96,1.05) for f in (410,1010,1830,2900)],(.045,.026,.014,.008),(1,.75,.5,.3),.35,seed,.06); n=T(.03); add(b,bp(noise(len(n),seed),900,7500)*np.exp(-n/.0025),0,1.2); return dist(b,1.6)
@s2
def staff1(): b=buf(.45); add(b,rod(1211,1.12),0,.9); add(b,smack(1212,.014,600,4600),.001,.75); add(b,knock(.05,1213,420,190,170,760),0,.6); return fo(rev(b,.6,.14,59,250,5000),.08)
@s2
def staff2(): b=buf(.55); add(b,rod(1221),0,1); add(b,stone(1222,.8),.001,.5); add(b,thump(125,52,.06,1.8,.016),0,.7); return fo(rev(b,.8,.18,60,200,4600),.1)
@s2
def staff3():
    b=buf(1.0); r=np.random.default_rng(1231)
    for i in range(4): add(b,rod(1232+i,r.uniform(.86,1.1)),i*.0045+r.random()*.004,.6)
    add(b,stone(1239,.55),.002,.6); add(b,thump(112,36,.16,2.5,.032),0,1.); add(b,knock(.09,1240,340,160,150,620),0,.75); add(b,grains(.55,34,1241,(500,3600),(.003,.015),1.8,.45),.02); return fo(rev(b,1.1,.24,61,120,4400),.2)
@s2
def thump18():
    """十八根棍一起墩在地上"""
    b=buf(2.2); r=np.random.default_rng(1251)
    for i in range(18): x=abs(r.normal(0,.009)); add(b,rod(1252+i,r.uniform(.84,1.14)),x,r.uniform(.5,.8)); add(b,stone(1280+i,r.uniform(.5,.8)),x,.22)
    add(b,thump(102,29,.36,3.,.05),0,1.2); add(b,knock(.13,1300,310,145,130,560),0,1.); t=T(1.2); add(b,lp(noise(len(t),1301),300)*np.exp(-t/.22),0,1.6); return fo(rev(b,2.2,.42,62,50,3200),.4)
# ---------- 木头、门、梁 ----------
TIMB=((168,.045,1),(395,.030,.8),(730,.018,.55),(1240,.010,.35),(2050,.006,.18))
@s2
def fishx():
    b=buf(1.9); r=np.random.default_rng(1311); t=T(.7); f=120+130*np.exp(-t/.09); add(b,(np.sin(2*np.pi*np.cumsum(f)/SR)+.5*np.sin(2*np.pi*np.cumsum(f*2.07)/SR))*np.exp(-t/.16),0,1.1)
    for i in range(8): add(b,wood(1312+i),r.random()**1.6*.13,r.uniform(.5,1))
    add(b,smack(1321,.04,320,3800,.6),0,.9); add(b,thump(128,34,.24,3.,.04),0,1.); add(b,grains(1.2,90,1322,(420,4200),(.003,.018),1.7,.6),.03)
    for i in range(6): add(b,wood(1330+i),.25+r.random()*.9,r.uniform(.12,.32))
    return fo(rev(b,1.5,.3,63,90,4400),.35)
@s2
def doorA():
    b=buf(3.2); x=slip(1.9,((0,9),(.18,24),(.5,17),(.8,30),(1,8)),TIMB,1341,.45); u=np.linspace(0,1,len(x)); add(b,nz(x)*np.clip(u/.06,0,1)*np.clip((1-u)/.2,0,1),0,.95); y=slip(1.6,((0,60),(.3,170),(.6,110),(1,50)),((980,.02,1),(1630,.014,.7),(2540,.009,.4)),1342,.3); u=np.linspace(0,1,len(y)); add(b,nz(y)*np.sin(np.pi*u)**1.5,.2,.18)
    t=T(2.0); add(b,lp(noise(len(t),1343),130)*np.sin(np.pi*t/2.)**.7,0,2.6); add(b,thump(90,38,.16,2.,.04),1.86,.8); add(b,wood(1344),1.86,.6); return fo(rev(b,2.,.36,64,70,3600),.4)
@s2
def doorB():
    b=buf(3.0); x=slip(.34,((0,14),(1,44)),TIMB,1351,.4); add(b,nz(x)*np.linspace(.2,1,len(x)),0,.5); add(b,nz(sweepbp(.34,90,700,1352,.9)),0,.55); k=.30; add(b,thump(116,26,.44,3.2,.05),k,1.25); [add(b,wood(1353+i),k+q,g) for i,(q,g) in enumerate(((0,1),(.012,.9),(.035,.7),(.07,.5)))]; add(b,knock(.14,1360,330,150,140,600),k,.9); t=T(1.6); add(b,lp(noise(len(t),1361),420)*np.exp(-t/.24),k,2.0); add(b,wood(1362),k+.36,.55); add(b,rod(1363,.7),k+.365,.4); return fo(rev(b,2.4,.4,65,45,3200),.5)
@s2
def crackbeam():
    b=buf(2.1); r=np.random.default_rng(1371); x=slip(.85,((0,7),(.6,26),(1,40)),TIMB,1372,.5); u=np.linspace(0,1,len(x)); add(b,nz(x)*u**.8,0,.7); [add(b,wood(1373+i),.80+q,g) for i,(q,g) in enumerate(((0,1),(.02,.7),(.06,.6),(.15,.35),(.31,.3)))]; add(b,thump(104,36,.22,2.6,.04),.80,.9); add(b,grains(1.0,60,1380,(300,2600),(.003,.018),1.4,.4),.85); t=T(1.0); add(b,bp(noise(len(t),1381),900,4200)*np.exp(-((t-.45)/.25)**2),.85,.13); return fo(rev(b,1.6,.32,66,70,3600),.4)
# ---------- 人 ----------
@s2
def belly():
    """肚子叫：一串往上拱的气泡，低低的一声"""
    b=buf(1.9); r=np.random.default_rng(1401); t=.05
    while t<1.6: u=t/1.6; d=r.uniform(.035,.085); q=T(d*3); f=r.uniform(70,125)*(1+.55*np.sin(np.pi*u)); add(b,np.sin(2*np.pi*np.cumsum(f*(1+1.1*q/(d*3)))/SR)*np.sin(np.pi*np.clip(q/(d*3),0,1))**1.4,t,r.uniform(.4,1)*np.sin(np.pi*min(1,u*1.02))**.5); t+=r.uniform(.028,.085)
    v=voice(1.7,[(0,52),(.35,74),(.7,58),(1,40)],[(0,((190,1,90),(470,.5,120),(820,.2,160))),(.45,((330,1,90),(640,.6,120),(980,.25,160))),(1,((170,1,90),(430,.4,120),(760,.15,160)))],1402,.5,1.,2.2,[(0,0),(.12,.7),(.35,1),(.55,.5),(.75,.9),(1,0)]); add(b,v,.04,.75); return fo(lp(rev(b,.5,.12,67,80,900),1300),.2)
@s2
def steps18():
    """十几双光脚从石阶上跑出去"""
    b=buf(3.8); r=np.random.default_rng(1411)
    for i in range(130):
        x=r.gamma(2.6,.52)
        if x>3.5: continue
        g=np.exp(-x/2.4)*r.uniform(.3,1); t=T(.07); add(b,bp(noise(len(t),1412+i),240,2300)*np.exp(-((t-.006)/.010)**2),x,.75*g); add(b,thump(r.uniform(130,190),r.uniform(60,84),.020,1.4,.008),x,.55*g)
    t=T(3.4); add(b,bp(noise(len(t),1600),400,3000)*np.sin(np.pi*np.clip(t/3.4,0,1))**1.2*(.6+.4*np.abs(np.sin(2*np.pi*2.3*t))),0,.05); return fo(rev(b,1.3,.28,68,180,3400),.4)
@s2
def mirror():
    """先裂（零点几秒），再整面炸开"""
    b=buf(3.8); r=np.random.default_rng(1501); add(b,thump(120,30,.30,3.2,.05),0,1.1); add(b,knock(.13,1502,360,170,150,680),0,1.); add(b,smack(1503,.03,420,4600,.5),0,.8); add(b,bellp(118,2.6,1504,.3),0,.30)
    for i in range(46): x=r.random()**1.3*.58; q=T(r.uniform(.02,.07)); f=r.uniform(2100,7800); add(b,(np.sin(2*np.pi*f*q)+.6*noise(len(q),1510+i))*np.exp(-q/r.uniform(.002,.008)),x,r.uniform(.15,.5))
    k=.62; add(b,thump(150,44,.18,2.4,.03),k,.9); t=T(.5); add(b,hp(noise(len(t),1560),1800)*np.exp(-t/.045),k,1.0)
    for i in range(170): x=k+r.random()**1.9*1.9; d=r.uniform(.012,.07); q=T(d*5); f=r.uniform(2300,8800); add(b,(np.sin(2*np.pi*f*q)+.5*np.sin(2*np.pi*f*1.53*q))*np.exp(-q/d),x,r.uniform(.06,.34)*(1-(x-k)/2.4))
    return fo(rev(b,1.8,.3,69,150,8000),.5)
# ---------- 诵经：压着嗓子念，字挤着字，没有拍子 ----------
CPRE,CLEN=.25,9.0
VOW={ 'o':((420,1,90),(760,.7,110),(2300,.16,240)),'a':((640,1,110),(1080,.75,130),(2450,.2,260)),'u':((310,1,80),(640,.5,100),(2150,.10,240)),'m':((240,1,70),(900,.18,140),(2000,.05,240)),'e':((430,1,90),(1500,.4,150),(2450,.22,260)) }
def monkv(f,seed,rough):
    r=np.random.default_rng(seed); d=CLEN+1.; t=0.; fm=[]; ev=[(0,.6)]
    while t<d-.1: l=r.uniform(.17,.34); v=VOW[r.choice(list('oaumeo'))]; c=VOW['m']; fm+=[(min(1,(t+.02)/d),c),(min(1,(t+l*.45)/d),v)]; ev+=[(min(1,(t+.03)/d),r.uniform(.30,.5)),(min(1,(t+l*.5)/d),r.uniform(.8,1))]; t+=l
    fm.append((1,VOW['m'])); ev.append((1,.6)); fz=[(i/14,f*(1+r.uniform(-.006,.006))) for i in range(15)]; return voice(d,fz,fm,seed,.10,rough,1.5,ev)
@s2
def chant():
    b=np.zeros(int((CLEN+1.)*SR))
    for i,(f,g,q) in enumerate(((110,1,.10),(109.2,.9,.12),(110.9,.8,.08),(55,.9,.35),(164.4,.42,.06),(111.6,.7,.15),(82.1,.45,.12))): b+=monkv(f,1601+i*7,q)[:len(b)]*g
    y=rev(lp(nz(b),2700),2.6,.7,70,120,2600); k=int(1.*SR); n=int(CLEN*SR); tail=y[n:n+n]; y=y[:n].copy(); w=np.linspace(0,1,k); y[:k]*=np.sqrt(w); y[:min(len(tail),n)]+=tail[:n]*np.where(np.arange(len(tail[:n]))<k,np.sqrt(1-np.minimum(1,np.arange(len(tail[:n]))/k)),1); p=int(CPRE*SR); return np.concatenate([y[-p:],y,y[:p]])
# 第二章里还用得着的第一章声音
OLD='thud1 thud2 thud3 smack1 smack2 smack3 pak1 pak2 pak3 krak claw1 claw2 wood1 wood2 stone1 stone2 debris1 debris2 tick1 tick2 land stomp boom glint whoosh bigwhoosh throw roll lift collapse hurt eff1 eff2 eff3 pain1 pain2 roar heart cloth gong lullB choir wind drone'.split()
def tail(x,db=-52):
    """听不见的尾巴剪掉"""
    w=int(.02*SR); e=np.sqrt(np.convolve(x*x,np.ones(w)/w,'same')); k=np.flatnonzero(e>e.max()*10**(db/20)); return fo(x[:min(len(x),k[-1]+int(.06*SR))],.06)
def job(n):
    x=np.nan_to_num(N2[n]()); x=x-x.mean(); x=x if n=='chant' else tail(x); k=96 if n in('chant','qing','mirror','dagu') else 80; return n,bytes(enc(x,k)),len(x)/SR
if __name__=='__main__':
    t0=time.time(); L=json.load(open('web/snd/list.json')); want=sys.argv[1:] or list(N2)
    with ProcessPoolExecutor(4) as ex: R=list(ex.map(job,want))
    for n,m,d in R: open(f'web/snd/{n}.mp3','wb').write(m)
    L['c2']=OLD+[n for n in N2]; L['len']={'chant':[CPRE,CLEN]}; json.dump(L,open('web/snd/list.json','w'),separators=(',',':'))
    print(len(R),'个声音',sum(len(m) for _,m,_ in R)//1024,'KB',round(time.time()-t0,1),'s'); print({n:round(d,2) for n,_,d in R})
