"""铜人堂的东西：大木鱼、烛台、镜框、兵器架、大鼓、蒲团、馒头、供盘、长明灯、香炉、木鱼槌"""
from sdf import *
from props_shape import burner
STONE,BRONZE,GOLD,GLOW,STRAW,CLOTHM,RED,DARK,INNER,WOOD,PAPER,LACQ,WAX,HIDE,BREAD,IRON=range(16)
V=lambda *a: np.array(a,float); nz=lambda a: a/np.linalg.norm(a); M=dict(mir=True)
def muyu():
    """大木鱼：两条鱼头朝上衔一颗珠子，身上刻鳞，肚皮上一道长口；坐在锦垫和漆座上"""
    s=Sculpt(); w=dict(mat=LACQ)
    for y,r,h in ((.045,.78,.045),(.15,.66,.07),(.27,.74,.04)): s.cyl((0,y,0),r,r,h,.02,k=.02,**w)
    for i in range(10): a=i*np.pi/5; s.ell((.67*np.cos(a),.155,.67*np.sin(a)),(.10,.045,.10),(0,-np.degrees(a),0),k=.015,mat=GOLD)
    s.tor((0,.40,0),.56,.12,k=.03,mat=CLOTHM); s.cyl((0,.38,0),.54,.54,.08,.03,k=.03,mat=CLOTHM)
    for i in range(16): a=i*np.pi/8; s.cone((.44*np.cos(a),.50,.44*np.sin(a)),(.685*np.cos(a),.38,.685*np.sin(a)),.010,.010,k=.02,op=SUB,mat=CLOTHM)
    s.ell((0,.98,0),(.80,.56,.66),k=.02,**w); s.ell((0,1.18,-.05),(.60,.46,.52),k=.10,**w)
    s.ell((.40,1.12,.30),(.26,.22,.26),k=.10,mir=True,**w)
    # 口
    for i in range(9): x=-.66+i*.165; s.ell((x,.79+.13*(x/.66)**2,.52),(.13,.042,.50),op=SUB,k=.03,mat=DARK)
    s.ell((0,.98,.02),(.60,.36,.46),op=SUB,k=.02,mat=DARK)
    for sg in (1,-1): s.curve([(-.74,.98,.24),(-.50,.86+sg*.075,.50),(0,.79+sg*.085,.665),(.50,.86+sg*.075,.50),(.74,.98,.24)],[.022,.030,.034,.030,.022],n=18,k=.02,mat=GOLD)
    # 眼
    s.ell((.40,1.16,.50),(.115,.115,.07),(-12,28,0),k=.02,mat=GOLD,**M); s.ell((.415,1.165,.555),(.055,.055,.035),(-12,28,0),k=.006,mat=DARK,**M); s.curve([(.20,1.24,.57),(.38,1.35,.52),(.58,1.24,.36)],[.030,.036,.018],n=9,k=.02,mat=GOLD,**M)
    # 鳞
    n=200
    for i in range(n):
        y=1-1.25*(i+.5)/n; r=np.sqrt(max(0,1-y*y)); a=i*2.39996; d=V(r*np.cos(a),y,r*np.sin(a))
        if d[2]>.42 or d[1]<-.20 or (abs(d[0])<.24 and d[1]>.72): continue
        p=V(0,1.0,-.01)+d*V(.795,.62,.655); s.add(ELL,p,y_to(d+V(0,-.35,0)),[.080,.022,.080],k=.008,mat=LACQ); s.add(TOR,p+d*.004,y_to(d+V(0,-.35,0)),[.074,.007,1,1],k=.004,mat=GOLD if i%4==0 else LACQ)
    # 两个鱼头衔珠
    s.ell((0,1.70,.02),.115,k=.01,mat=GOLD)
    for x in (1,-1):
        s.chain([(x*.62,1.30,-.02),(x*.52,1.50,.0),(x*.36,1.64,.01),(x*.17,1.70,.02)],[.15,.125,.115,.085],k=.04,**w); s.ell((x*.30,1.74,.02),(.13,.09,.11),k=.04,**w); s.ell((x*.27,1.76,.10),(.034,.034,.026),k=.006,mat=GOLD); s.ell((x*.27,1.76,-.06),(.034,.034,.026),k=.006,mat=GOLD); s.cone((x*.14,1.745,.02),(x*.13,1.80,.02),.030,.026,k=.02,**w); s.curve([(x*.36,1.80,.02),(x*.50,1.86,.02),(x*.64,1.74,.0)],[.030,.030,.008],n=7,k=.02,mat=GOLD); s.curve([(x*.18,1.72,.10),(x*.10,1.63,.18),(x*.18,1.55,.22)],[.014,.012,.005],n=8,k=.01,mat=GOLD)
    s.curve([(0,1.54,-.45),(0,1.62,-.30),(0,1.55,-.10)],[.03,.04,.02],n=7,k=.03,mat=GOLD); return s
def zhutai():
    """落地烛台：三足、节杆、莲花托，六支红烛。火头：中间 1.80，外圈 1.63 高、半径 .225"""
    s=Sculpt(); a=dict(mat=BRONZE)
    for i in range(3): t=i*2*np.pi/3+.5; c,q=np.cos(t),np.sin(t); s.curve([(.03*c,.34,.03*q),(.14*c,.36,.14*q),(.24*c,.22,.24*q),(.27*c,.06,.27*q),(.34*c,.025,.34*q)],[.040,.040,.034,.030,.036],n=12,k=.03,**a); s.ell((.17*c,.37,.17*q),(.05,.045,.05),k=.02,**a)
    s.cone((0,.26,0),(0,1.34,0),.034,.028,k=.02,**a)
    for y,r in ((.42,.075),(.62,.050),(.85,.070),(1.08,.048),(1.26,.066)): s.ell((0,y,0),(r,r*.55,r),k=.018,mat=GOLD if r>.06 else BRONZE)
    s.cyl((0,1.36,0),.11,.27,.045,.012,k=.02,**a); s.tor((0,1.405,0),.285,.020,k=.012,mat=GOLD)
    for i in range(12): t=i*np.pi/6; s.ell((.215*np.cos(t),1.335,.215*np.sin(t)),(.058,.060,.040),(0,-np.degrees(t)+90,0),k=.012,mat=GOLD)
    s.cyl((0,1.47,0),.05,.05,.06,.01,k=.02,**a); s.cone((0,1.50,0),(0,1.755,0),.036,.033,k=.006,mat=WAX); s.cone((0,1.755,0),(0,1.785,0),.005,.004,k=.004,mat=DARK)
    rng=np.random.default_rng(4)
    for i in range(5):
        t=i*2*np.pi/5+.3; x,z=.225*np.cos(t),.225*np.sin(t); h=1.585; s.cyl((x,1.415,z),.036,.044,.022,.006,k=.008,**a); s.cone((x,1.43,z),(x,h,z),.027,.025,k=.005,mat=WAX); s.cone((x,h,z),(x,h+.028,z),.005,.004,k=.004,mat=DARK)
        for j in range(3): b=rng.uniform(0,6.28); r=.026; l=rng.uniform(.04,.11); s.cone((x+r*np.cos(b),h-.012,z+r*np.sin(b)),(x+r*1.05*np.cos(b),h-l,z+r*1.05*np.sin(b)),.007,.010,k=.007,mat=WAX)
    for j in range(5): b=j*1.27; l=.08+.03*j%.12; s.cone((.034*np.cos(b),1.742,.034*np.sin(b)),(.036*np.cos(b),1.742-l,.036*np.sin(b)),.009,.012,k=.008,mat=WAX)
    return s
def jingkuang():
    """照妖镜的铜框：原点在镜心，面朝 +z；一圈火焰纹，顶上宝珠"""
    s=Sculpt(); a=dict(mat=BRONZE); s.tor((0,0,0),1.60,.090,(90,0,0),k=.02,zs=1.0,**a); s.tor((0,0,.055),1.505,.030,(90,0,0),k=.012,mat=GOLD); s.tor((0,0,.055),1.70,.026,(90,0,0),k=.012,mat=GOLD)
    for i in range(48): t=i*np.pi/24; s.ell((1.60*np.cos(t),1.60*np.sin(t),.088),(.030,.030,.018),k=.008,mat=GOLD)
    for i in range(22):
        t=np.pi/2+(i+.5)*2*np.pi/22; c,q=np.cos(t),np.sin(t); u=V(c,q,0); w=V(-q,c,0) if np.cos(t)>0 else V(q,-c,0); e=lambda r,o,z=0.: u*r+w*o+V(0,0,z); l=1.0+.22*np.sin(t)
        s.curve([e(1.66,-.10),e(1.80,-.10,.02),e(1.92*1.0,-.02,.02),e(1.66+.40*l,.10,0)],[.075,.062,.045,.010],n=10,k=.03,**a); s.curve([e(1.67,.05,.03),e(1.77,.07,.05),e(1.80,.0,.06),e(1.75,-.03,.05)],[.040,.030,.024,.012],n=9,k=.015,mat=GOLD)
    s.ell((0,1.98,.03),(.13,.13,.10),k=.03,mat=GOLD); s.tor((0,1.98,.03),.165,.022,(90,0,0),k=.015,**a)
    for x in (1,-1): s.curve([(0,2.14,.02),(x*.10,2.26,.02),(x*.04,2.42,.0),(0,2.52,0)],[.05,.045,.03,.006],n=9,k=.03,**a)
    # 四个兽面
    for t in (225,315,180,0): s.push(r=(0,0,t+90 if t in(225,315) else 0),t=(1.60*np.cos(np.radians(t)),1.60*np.sin(np.radians(t)),.09)); s.ell((0,0,0),(.17,.15,.10),k=.03,**a); s.ell((.07,.05,.085),(.036,.034,.030),k=.008,mat=GOLD,**M); s.ell((0,-.02,.10),(.045,.035,.04),k=.015,**a); s.ell((0,-.085,.075),(.10,.022,.05),op=SUB,k=.01,mat=DARK); s.cone((.05,.10,.06),(.15,.20,.04),.030,.008,k=.02,mat=GOLD,**M); s.pop()
    return s
def bingqi():
    """兵器架：两头立柱、两道横梁，插着枪、刀、铲、棍"""
    s=Sculpt(); w=dict(mat=LACQ)
    for x in (.98,-.98): s.box((x,.05,0),(.07,.05,.36),.015,k=.01,**w); s.box((x,.72,0),(.045,.68,.055),.012,k=.02,**w); s.ell((x,1.44,0),(.07,.07,.07),k=.02,mat=GOLD); s.cone((x,.12,.30),(x,.62,.03),.034,.030,k=.02,**w); s.cone((x,.12,-.30),(x,.62,-.03),.034,.030,k=.02,**w)
    for y,h in ((.34,.050),(1.16,.045)): s.box((0,y,0),(.98,h,.060),.012,k=.012,**w)
    s.box((0,1.16,.061),(.60,.022,.006),.004,k=.004,mat=GOLD); P=[-.74,-.44,-.15,.15,.44,.74]
    for i,x in enumerate(P):
        top=[2.12,1.95,2.05,1.98,2.12,2.02][i]; l=(-1)**i*.02; s.cone((x-l,.30,.075),(x+l,top,.045),.021,.019,k=.012,mat=WOOD); s.tor((x-l*.9,.42,.074),.024,.008,k=.004,mat=BRONZE); s.tor((x+l,top-.03,.045),.024,.010,k=.004,mat=BRONZE)
        if i in(0,4): s.ell((x+l,top+.02,.045),(.045,.05,.045),k=.01,mat=RED); s.cone((x+l,top+.05,.045),(x+l,top+.30,.043),.030,.004,flat=1,k=.006,mat=IRON)
        if i==2: s.curve([(x+l,top,.045),(x+l+.09,top+.16,.045),(x+l+.10,top+.36,.045),(x+l-.02,top+.54,.045)],[.040,.055,.050,.006],n=12,k=.01,zs=.35,mat=IRON) if 0 else [s.ell((x+l+.055*np.sin(j*.45+.3),top+.05+.065*j,.045),(.075-.006*j,.05,.012),(0,0,-12+4*j),k=.012,mat=IRON) for j in range(8)]
        if i==3: s.tor((x+l,top+.20,.045),.15,.026,(90,0,0),k=.006,mat=IRON); s.box((x+l,top+.36,.045),(.20,.13,.05),.005,op=SUB,k=.004,mat=IRON); s.cone((x+l,top,.045),(x+l,top+.07,.045),.026,.030,k=.006,mat=BRONZE)
    return s
def dagu():
    """大鼓：红漆鼓身，两面皮，铜钉两圈，四足木架。鼓面朝 ±z"""
    s=Sculpt(); w=dict(mat=LACQ); c=(0,1.02,0); s.cyl(c,.56,.56,.40,.02,rot=(90,0,0),k=.02,**w); s.ell(c,(.66,.66,.44),k=.05,**w); s.plane((0,0,1),(0,0,.40),op=INT,k=.012,mat=HIDE); s.plane((0,0,-1),(0,0,-.40),op=INT,k=.012,mat=HIDE)
    for z in (1,-1):
        s.cyl((0,1.02,z*.392),.545,.545,.018,.008,rot=(90,0,0),k=.006,mat=HIDE)
        for i in range(26): t=i*2*np.pi/26; s.ell((.605*np.cos(t),1.02+.605*np.sin(t),z*.335),(.024,.024,.024),k=.004,mat=GOLD)
    s.tor(c,.665,.014,(90,0,0),k=.01,mat=GOLD)
    for t in (45,135): a=np.radians(t); s.tor((.70*np.cos(a),1.02+.70*np.sin(a),0),.065,.014,(0,0,t),k=.006,mat=BRONZE)
    for x in (.44,-.44):
        for z in (.26,-.26): s.cone((x*1.28,.03,z*1.35),(x*.98,.72,z),.045,.040,k=.02,mat=WOOD)
        s.box((x*1.2,.24,0),(.03,.035,.33),.008,k=.012,mat=WOOD)
    for z in (.26,-.26): s.box((0,.42,z*1.12),(.50,.040,.032),.008,k=.012,mat=WOOD); s.box((0,.60,z*.95),(.42,.040,.032),.008,k=.012,mat=WOOD)
    return s
def putuan():
    s=Sculpt()
    for i in range(6): s.tor((0,.055,0),.05+.075*i,.045,k=.02,mat=STRAW)
    s.tor((0,.055,0),.44,.030,k=.01,mat=CLOTHM); return s
def mantou():
    """冷馒头：掌心大，顶上裂一道"""
    s=Sculpt(); s.ell((0,.030,0),(.058,.046,.056),k=.01,mat=BREAD); s.plane((0,-1,0),(0,.0,0),op=INT,k=.010,mat=BREAD); s.ell((.012,.040,-.010),(.040,.040,.038),k=.02,mat=BREAD)
    s.curve([(-.030,.074,.006),(-.004,.080,-.004),(.026,.076,.004)],[.0025,.0045,.002],n=8,op=SUB,k=.006,mat=INNER); return s
def gongpin():
    """高脚供盘，码一堆馒头"""
    s=Sculpt(); s.cyl((0,.02,0),.12,.10,.02,.006,mat=LACQ); s.cone((0,.03,0),(0,.13,0),.05,.035,k=.02,mat=LACQ); s.cyl((0,.15,0),.10,.24,.022,.008,k=.02,mat=LACQ); s.tor((0,.17,0),.245,.012,k=.006,mat=GOLD)
    for y,r,n,o in ((.20,.145,7,0),(.20,.0,1,0),(.268,.085,4,.4),(.335,.0,1,0)):
        for i in range(n): a=o+i*2*np.pi/max(n,1); x,z=r*np.cos(a),r*np.sin(a); s.ell((x,y,z),(.066,.052,.064),k=.004,mat=BREAD); s.ell((x,y+.050,z),(.012,.006,.012),k=.004,mat=RED)
    return s
def changming():
    """长明灯：三根链子吊一只莲花铜碗，原点在挂点，火头在 -1.47"""
    s=Sculpt(); a=dict(mat=BRONZE); s.ell((0,-1.62,0),(.24,.15,.24),k=.01,**a); s.ell((0,-1.52,0),(.20,.11,.20),op=SUB,k=.01,mat=DARK); s.plane((0,1,0),(0,-1.53,0),op=INT,k=.01,mat=BRONZE); s.tor((0,-1.535,0),.235,.018,k=.01,mat=GOLD); s.cyl((0,-1.60,0),.17,.17,.012,.004,k=.006,mat=WAX)
    for i in range(10): t=i*np.pi/5; s.ell((.20*np.cos(t),-1.62,.20*np.sin(t)),(.070,.085,.035),(18*np.sin(t),-np.degrees(t)+90,-18*np.cos(t)) if 0 else (0,-np.degrees(t)+90,0),k=.014,mat=GOLD)
    s.cone((0,-1.76,0),(0,-1.86,0),.045,.008,k=.02,mat=GOLD); s.cone((0,-1.59,0),(0,-1.50,0),.008,.006,k=.006,mat=DARK)
    for i in range(3):
        t=i*2*np.pi/3; A=V(.23*np.cos(t),-1.53,.23*np.sin(t)); B=V(.02*np.cos(t),-.06,.02*np.sin(t))
        for j in range(20): p=A+(B-A)*(j+.5)/20; s.add(TOR,p,y_to(B-A)@rx(90)@rz(90*(j%2)) if 0 else y_to(B-A)@ry(90*(j%2))@rx(90),[.024,.007,1.6,1],k=.003,mat=BRONZE)
    s.tor((0,-.03,0),.035,.010,(90,0,0),k=.006,**a); return s
def denglun():
    """过堂灯轮：铁圈上八盏莲花油灯，四根链子收到中间的杆上；原点在挂点，灯圈在 -2.2，火头 -2.02，中间大灯 -2.42"""
    s=Sculpt(); a=dict(mat=BRONZE); s.tor((0,-2.2,0),.86,.034,k=.01,**a); s.tor((0,-2.2,0),.40,.022,k=.01,**a); s.cone((0,-1.0,0),(0,.0,0),.022,.022,k=.01,**a); s.ell((0,-1.02,0),(.075,.06,.075),k=.02,mat=GOLD); s.ell((0,-.55,0),(.05,.035,.05),k=.015,mat=GOLD)
    for i in range(8):
        t=i*np.pi/4; c,q=np.cos(t),np.sin(t); s.cone((.40*c,-2.2,.40*q),(.86*c,-2.2,.86*q),.014,.014,k=.012,**a); s.cyl((.86*c,-2.135,.86*q),.045,.115,.040,.01,k=.012,**a); s.tor((.86*c,-2.098,.86*q),.112,.012,k=.006,mat=GOLD); s.cone((.86*c,-2.11,.86*q),(.86*c,-2.05,.86*q),.007,.005,k=.004,mat=DARK); s.cyl((.86*c,-2.106,.86*q),.095,.095,.006,.002,k=.003,mat=WAX)
        for j in range(6): b=j*np.pi/3+t; s.ell((.86*c+.085*np.cos(b),-2.150,.86*q+.085*np.sin(b)),(.034,.042,.020),(0,-np.degrees(b)+90,0),k=.008,mat=GOLD)
        d=V(c,0,q); s.curve([d*.86+V(0,-2.235,0),d*.93+V(0,-2.33,0),d*.86+V(0,-2.40,0)],[.016,.014,.005],n=7,k=.01,mat=GOLD)
    for i in range(4):
        t=i*np.pi/2+np.pi/8*0; A=V(.86*np.cos(t),-2.17,.86*np.sin(t)); B=V(.03*np.cos(t),-1.02,.03*np.sin(t)); s.cone(A,B,.011,.011,k=.004,**a)
        for j in range(16): p=A+(B-A)*(j+.5)/16; s.ell(p,(.022,.022,.022),k=.006,**a)
    s.ell((0,-2.50,0),(.24,.13,.24),k=.02,**a); s.plane((0,1,0),(0,10,0),op=INT,k=.01,mat=BRONZE); s.ell((0,-2.40,0),(.21,.10,.21),op=SUB,k=.01,mat=DARK); s.tor((0,-2.425,0),.225,.016,k=.008,mat=GOLD); s.cone((0,-2.52,0),(0,-2.40,0),.012,.008,k=.004,mat=DARK)
    for i in range(4): t=i*np.pi/2+np.pi/4; s.cone((.40*np.cos(t),-2.2,.40*np.sin(t)),(.225*np.cos(t),-2.425,.225*np.sin(t)),.010,.010,k=.008,**a)
    for i in range(8): t=i*np.pi/4; s.ell((.19*np.cos(t),-2.52,.19*np.sin(t)),(.075,.080,.034),(0,-np.degrees(t)+90,0),k=.012,mat=GOLD)
    s.cone((0,-2.61,0),(0,-2.74,0),.04,.006,k=.02,mat=GOLD); return s
def chui():
    """木鱼槌，原点在握把中间，槌头朝 +y"""
    s=Sculpt(); s.cone((0,-.16,0),(0,.62,0),.018,.015,mat=WOOD); s.ell((0,.68,0),(.062,.085,.062),k=.012,mat=CLOTHM); s.tor((0,.62,0),.026,.012,k=.006,mat=RED); s.ell((0,-.17,0),.026,k=.01,mat=GOLD); return s
def props():
    v=lambda a:V(*a)
    return {k:(f(),v(lo),v(hi),n) for k,(f,lo,hi,n) in dict(muyu=(muyu,(-.95,-.03,-.85),(.95,2.0,.90),4200),zhutai=(zhutai,(-.40,-.02,-.40),(.40,1.82,.40),1700),jingkuang=(jingkuang,(-2.25,-2.15,-.16),(2.25,2.6,.26),4600),bingqi=(bingqi,(-1.12,-.02,-.42),(1.12,2.62,.42),2600),dagu=(dagu,(-.80,-.02,-.46),(.80,1.80,.46),2200),putuan=(putuan,(-.50,-.01,-.50),(.50,.13,.50),500),mantou=(mantou,(-.075,-.01,-.075),(.075,.095,.075),420),gongpin=(gongpin,(-.27,-.01,-.27),(.27,.42,.27),1500),changming=(changming,(-.30,-1.90,-.30),(.30,.03,.30),1100),denglun=(denglun,(-1.03,-2.80,-1.03),(1.03,.04,1.03),2600),chui=(chui,(-.08,-.22,-.08),(.08,.80,.08),260),burner=(burner,(-.95,-.05,-.85),(.95,1.85,.85),2400)).items()}
