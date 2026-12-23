"""金刚像：分段泥塑。单位米，脸朝 +z，A 姿势。左右共用，左边（+x）为准"""
from sdf import *
FLESH,CLOTHM,GOLD,HAIR,EYE,TEETH,INNER,WOOD,MOUTH,TRIM,BRONZE,SCALE=range(12)
V=lambda *a: np.array(a,float); nz=lambda a: a/np.linalg.norm(a); Z=V(0,0,1)
J=dict(hips=V(0,4.25,0),waist=V(0,4.80,-.03),neck=V(0,7.02,.02),arm=V(1.45,6.62,-.10),fore=V(2.66,5.42,-.15),hand=V(3.62,4.32,.08),thigh=V(.62,3.95,0),shin=V(.82,2.18,.12),foot=V(.90,.46,-.10))
M=dict(mir=True)
def end(s,o,n,amp=.10,k=.03): s.plane(n,o,op=INT,k=k,mat=INNER,rgh=amp)
def front(s,x,y,z0=1.7,z1=0.):
    """从正前方打到表面，返回那一点的 z"""
    n=200; t=np.linspace(z0,z1,n); f,_=s.field(np.stack([np.full(n,x),np.full(n,y),t],1)); i=int(np.argmax(f<0)); return z1 if not (f<0).any() else float(t[i] if i==0 else t[i-1]+(t[i]-t[i-1])*f[i-1]/(f[i-1]-f[i]))
def drape(s,X,Y,lift,gap,side=1,n=90):
    """一条线贴着身体表面走，按弧长等距取点。side=-1 是背面"""
    B=Sculpt(); B.P=list(s.P); P=np.array([V(x,y,front(B,x,y) if side>0 else front(B,x,y,-1.7)) for x,y in zip(X,Y)]); P[:,2]+=lift*side; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; m=max(2,int(round(l[-1]/gap))+1); t=np.linspace(0,l[-1],m); return np.stack([np.interp(t,l,P[:,k]) for k in range(3)],1)
def vein(s,pts,r=.017,**o):
    P,_=spline(pts,[r]*len(pts),len(pts)*2-1); r*=.74
    for i in range(0,len(P)-1,2): s.mus(P[i],P[i+2],P[i+1]-(P[i]+P[i+2])/2,(r,r,r),k=.028,**o)
def gem(s,p,n,r,petals=8,mat=GOLD,k=.012):
    """花座镶一颗宝石"""
    R=y_to(n); s.add(ELL,p,R,(r*.92,r*.34,r*.92),k=k,mat=mat)
    for i in range(petals): a=i*2*np.pi/petals; q=p+R@V(np.cos(a),0,np.sin(a))*r*.86; s.add(ELL,q,R@ry(-np.degrees(a)),(r*.40,r*.24,r*.28),k=k*.5,mat=mat)
    s.add(ELL,p+R@V(0,r*.26,0),R,(r*.48,r*.36,r*.48),k=.004,mat=BRONZE)
def torso():
    s=Sculpt(); s.ell((0,6.02,-.14),(1.10,1.10,.76)); s.ell((0,5.16,.0),(.80,.86,.58),k=.35); s.ell((.90,5.90,-.28),(.38,.90,.55),(0,0,-10),k=.22,**M)
    s.cone((.10,7.10,-.34),(1.28,6.92,-.26),.36,.32,k=.25,**M); s.cone((0,6.6,-.1),(0,7.06,-.02),.50,.45,k=.2)
    # 背：竖脊、背阔、斜方、冈下
    s.mus((.17,4.75,-.44),(.17,6.62,-.76),(0,0,-.05),(.17,.22,.12),n=-Z,zs=.85,k=.08,**M); s.mus((.14,5.20,-.46),(1.34,6.36,-.30),(.22,-.12,-.16),(.12,.36,.10),n=(.5,0,-.85),zs=.5,k=.09,**M)
    s.mus((.06,6.92,-.66),(1.26,6.98,-.44),(0,.04,-.12),(.16,.23,.10),n=(0,.4,-1),zs=.6,k=.13,**M); s.mus((.06,5.86,-.74),(.74,6.78,-.78),(0,0,-.05),(.05,.24,.10),n=-Z,zs=.5,k=.12,**M); s.mus((.44,6.28,-.80),(1.32,6.60,-.42),(.02,-.05,-.07),(.13,.22,.08),k=.13,**M)
    for i in range(8): s.ell((0,5.0+.26*i,-.63-.20*ss(5.0,6.4,5.0+.26*i)),(.05,.085,.075),(14,0,0),k=.05)
    # 肋：一根根从背后绕到前面，越往下越短
    for i in range(6): s.mus((1.03-.030*i,6.06-.185*i,-.20),(.46-.022*i,5.70-.170*i,.50-.012*i),(.17-.012*i,-.035,.16),(.045,.068,.030),k=.045,**M)
    for i in range(4): s.mus((1.12-.02*i,6.18-.20*i,-.16),(.80-.03*i,5.98-.21*i,.40),(.09,.02,.08),(.05,.092,.03),k=.04,**M)
    # 胸三束，下沿要利
    I=V(1.38,6.52,.14)
    s.mus((.16,6.93,.30),I+V(0,.14,0),(0,.01,.20),(.10,.21,.08),n=(0,.4,1),zs=.74,k=.05,**M); s.mus((.075,6.60,.46),I,(0,-.03,.29),(.12,.26,.09),n=Z,zs=.78,k=.04,**M); s.mus((.075,6.30,.50),I+V(-.03,-.12,0),(.02,-.17,.28),(.13,.28,.08),n=Z,zs=.76,k=.035,**M)
    s.mus((.09,7.00,.33),(1.24,7.07,-.06),(0,.02,.09),(.072,.050,.065),k=.045,**M)
    # 腹：结实的一块块，腰侧斜肌
    for y,z,w,h in ((5.735,.535,.205,.140),(5.425,.575,.225,.152),(5.115,.590,.220,.148)): s.ell((.225,y,z),(w,h,.135),(0,14,0),k=.026,**M)
    s.mus((.95,5.60,-.02),(.50,4.80,.40),(.13,-.04,.10),(.12,.25,.12),n=(.8,0,.6),zs=.62,k=.07,**M); s.mus((.15,5.00,.54),(.08,4.68,.46),(.03,0,.04),(.13,.17,.10),k=.05,**M); s.ell((0,4.965,.70),(.045,.075,.075),op=SUB,k=.05)
    # 项圈：三道贴着锁骨走，压一圈花
    A_=np.radians(np.linspace(-84,84,40))
    for r0,h0,rr,m_ in ((.60,.30,.052,GOLD),(.735,.465,.040,GOLD),(.668,.385,.052,TRIM)):
        L=drape(s,r0*np.sin(A_),7.03-h0*np.cos(A_)**.8,rr*.3,.075)
        for a,b in zip(L[:-1],L[1:]): s.cone(a,b,rr,rr,k=.012,mat=m_)
    for q in drape(s,.668*np.sin(A_[4:-4]),7.03-.385*np.cos(A_[4:-4])**.8,.0,.20): gem(s,q,(q[0]*.7,-.1,1),.078,6)
    # 斜披的帛带：几道褶从肩头的结散到腰
    n0=nz(V(.78,.62,0)); u=np.linspace(0,1,46); cx=lambda y: .62*(5.72-y)/.78; B0=Sculpt(); B0.P=list(s.P)
    for side in (1,-1):
        for j in np.arange(-3,3.1,.5):
            hf=j%1>.1; o=j*.100*(.52+.48*u**.8)+.016*np.sin(5*u+j*1.7); y=7.02-2.30*u; q=drape(B0,cx(y)+n0[0]*o,y+n0[1]*o,-.012 if hf else .018+.024*(int(j)%2),.16,side)
            for a,b in zip(q[:-1],q[1:]): s.cone(a,b,.060,.060,k=.006,mat=TRIM if abs(j)==3 else CLOTHM)
    q=V(-.90,6.99,.02); s.ell(q,(.21,.155,.25),(0,0,-35),k=.05,mat=CLOTHM); s.add(TOR,q+V(.07,-.10,.10),y_to(V(.55,-.62,.55)),[.215,.050,1,1],k=.01,mat=GOLD); s.ell(q+V(-.02,.06,-.02),(.17,.13,.20),(0,20,-35),k=.03,mat=CLOTHM)
    # 璎珞：珠串、宝花、流苏
    B=Sculpt(); B.P=list(s.P); cat=lambda x,w,d,t: t-d*(1-(x/w)**2)**.85
    def bead(x,y,r,mat=GOLD,k=.010): z=front(B,x,y)+r*.45; s.ell((x,y,z),r,k=k,mat=mat); return V(x,y,z)
    X=np.sin(np.linspace(-1,1,80)*np.pi/2*.97)*.86
    for i,q in enumerate(drape(B,X,cat(X,.86,.92,6.72),.030,.122)): s.ell(q,.060 if i%4 else .094,k=.008,mat=GOLD if i%4==0 else BRONZE)
    p=bead(0,5.80,.06); gem(s,p+V(0,-.03,.05),(0,-.12,1),.215,8)
    for i in range(3): bead(0,5.50-.10*i,.050-.005*i,GOLD if i%2 else BRONZE)
    s.cone((0,5.21,front(B,0,5.21)+.04),(0,4.93,front(B,0,4.93)+.04),.036,.070,k=.01,mat=TRIM)
    for x in (-.50,.50):
        y=cat(x,.86,.92,6.72); q=bead(x,y-.03,.06); gem(s,q+V(0,0,.02),(x*.5,-.1,1),.125,7)
        for i in range(3): bead(x*(1+.02*i),y-.20-.092*i,.042,BRONZE if i%2 else GOLD)
        s.cone((x*1.07,y-.46,front(B,x*1.07,y-.46)+.03),(x*1.08,y-.70,front(B,x*1.08,y-.70)+.03),.028,.054,k=.01,mat=TRIM)
    s.ell((.68,6.22,front(B,.68,6.22)),(.052,.052,.040),k=.02,**M)
    s.ell(J['arm']+V(.10,0,0),(.60,.62,.60),op=SUB,k=.04,mat=INNER,rgh=.10,**M); end(s,(0,4.60,0),(0,-1,0)); s.ell((0,7.16,.0),(.44,.36,.42),op=SUB,k=.03,mat=INNER,rgh=.05); return s
def ribbon():
    """身后的飘带：薄，中间一道深褶，两头分叉"""
    s=Sculpt(); N=230; P,_=spline([(-1.45,4.35,-.42),(-2.05,5.45,-.88),(-2.46,6.9,-1.0),(-1.74,8.50,-.95),(0,9.28,-.88),(1.74,8.50,-.95),(2.46,6.9,-1.0),(2.05,5.45,-.88),(1.45,4.35,-.42)],[1]*9,N); t=np.linspace(-1,1,N)
    P=P+np.stack([.10*np.sin(t*9)*t**2,.0*t,.16*np.sin(t*11+.6)],1)
    for i in range(N-1):
        a,b=P[i],P[i+1]; d=nz(b-a); m=(a+b)/2; n=nz(V(m[0],m[1]-6.6,0)); n=nz(n-d*(n@d)); z=np.cross(d,n); tw=.60*np.sin(t[i]*7.5)+.25*np.sin(t[i]*17); n2=n*np.cos(tw)+z*np.sin(tw); z2=np.cross(d,n2); w=.30*(1+.22*np.sin(t[i]*9+1))*(1-.35*abs(t[i])**6); L=np.linalg.norm(b-a)*.80; f=.42+.22*np.sin(t[i]*13)
        for sg in (-1,1): z3=nz(z2+n2*f*sg); n3=np.cross(z3,d); s.add(BOX,m+z2*w*.5*sg+n2*(w*.5*f-.06),np.stack([n3,d,z3],1),[.024,L,w*.55,.020],k=.09,mat=CLOTHM)
        for sg in (-1,1): e=m+z2*w*1.02*sg+n2*(w*f-.06); s.add(CONE,e-d*L,y_to(d),[.036,.036,L*2,1],k=.03,mat=TRIM)
    return s
def beast(s,o,q=1.,k=.012):
    """兽面：带扣、护膝用。左右各做一遍，不靠整体镜像，好放在偏离中线的地方"""
    c=lambda *a: V(*o)+V(*a)*q; r=lambda *a: tuple(np.array(a)*q); E=lambda p,rr,rot=(0,0,0),kk=k,mat=GOLD,**w: s.ell(c(*p),r(*rr),rot,k=kk*q,mat=mat,**w)
    E((0,0,-.02),(.36,.32,.13),kk=.03); E((0,-.02,.12),(.12,.085,.10)); E((.02,.065,.13),(.05,.07,.05)); E((0,-.175,.10),(.19,.055,.09),mat=MOUTH,op=SUB,kk=.02)
    for g in (-1,1):
        L=lambda P,R_,n: s.curve([c(g*x,y,z) for x,y,z in P],[w*q for w in R_],n=n,k=k*q,mat=GOLD)
        E((g*.055,-.035,.19),(.045,.035,.035)); E((g*.145,.075,.095),(.068,.055,.05),mat=BRONZE); L([(.045,.115,.13),(.15,.17,.12),(.27,.13,.06),(.36,.20,.0)],[.036,.044,.034,.010],9); E((g*.20,-.05,.07),(.10,.075,.07),(0,g*20,0))
        L([(0,-.125,.15),(.12,-.13,.13),(.22,-.17,.06)],[.026,.026,.018],6); L([(0,-.250,.09),(.12,-.245,.08),(.20,-.19,.04)],[.028,.026,.016],6)
        s.cone(c(g*.105,-.145,.125),c(g*.110,-.225,.130),.022*q,.004*q,k=.003,mat=TEETH); s.cone(c(g*.045,-.150,.135),c(g*.045,-.190,.135),.017*q,.010*q,k=.003,mat=TEETH)
        for a,l in ((78,.13),(48,.17),(20,.17),(-10,.15),(-40,.12)): x,y=np.cos(np.radians(a)),np.sin(np.radians(a)); L([(.32*x,.28*y,.03),((.32+l*.7)*x,(.28+l*.6)*y+.02,.05),((.32+l)*x-.03*y,(.28+l)*y-.03,.02)],[.050,.045,.014],6)
def pelvis():
    s=Sculpt(); s.ell((0,4.35,-.03),(.98,.62,.76),mat=CLOTHM); s.cloth((0,3.92,-.02),1.34,.98,.60,n=17,dp=.080,tw=.16,zs=.74,k=.10,mat=CLOTHM); rng=np.random.default_rng(3)
    for i in range(22): a=i*2*np.pi/22+rng.uniform(-.1,.1); c,n=np.cos(a),np.sin(a); b=a+rng.uniform(-.22,.22); s.mus((.95*c,4.36,-.03+.76*n),(1.28*np.cos(b),3.42,-.02+.95*np.sin(b)),(.05*c,0,.05*n),(.030,.052,.040),k=.06,mat=CLOTHM)
    s.ell((0,3.35,0),(1.12,.62,.78),op=SUB,k=.03,mat=INNER)
    s.cyl((0,4.54,-.02),1.005,1.005,.095,.04,zs=.80,k=.02,mat=TRIM)
    for y,r,t in ((4.665,.985,.050),(4.415,1.035,.050)): s.tor((0,y,-.02),r,t,zs=.80,k=.012,mat=GOLD)
    for i in range(16):
        a=(i+.5)*2*np.pi/16; p=V(1.02*np.sin(a),4.54,-.02+.815*np.cos(a)); 
        if abs(np.sin(a))>.45 or np.cos(a)<0: gem(s,p,(np.sin(a)*.8,0,np.cos(a)),.085,6)
    s.cloth((0,3.38,-.02),1.39,1.375,.060,n=17,dp=.080,tw=.02,zs=.74,k=.02,mat=TRIM); s.ell((0,3.3,0),(1.20,.42,.86),op=SUB,k=.02,mat=INNER)
    beast(s,(0,4.53,.86),1.0); end(s,(0,4.76,0),(0,1,0),.08); return s
def flap(w=.46,L=2.35):
    """垂下的甲裙片：上沿压兽面，中间鱼鳞甲，下面露一截褶布。原点在上沿，朝 +z"""
    s=Sculpt(); B=-L*.80; half=lambda y: w*(1.0+.16*(-y/L)); bow=lambda x,y: .075-.16*(x/w)**2*.5-.02*np.cos(y*2.)
    n=15; y0,y1=-L*.60,-L*1.0
    for i in range(n):                                                                                                        # 百褶衬布，折扇一样一正一反
        u=(-1+2*(i+.5)/n); sg=(-1)**i; y2=y1+.035*np.sin(i*1.9); R=ry(sg*40)@rz(u*5); c=V(u*w*1.10,(y0+y2)/2,-.055); s.add(BOX,c,R,[w/n*1.52,(y0-y2)/2,.013,.010],k=.012,mat=CLOTHM); s.add(BOX,V(u*w*1.125,y2+.030,-.055),R,[w/n*1.56,.034,.021,.010],k=.006,mat=TRIM)
    # 甲板，鱼鳞一片压一片
    s.box((0,-.05,-.07),(w*.80,.075,.09),.03,k=.02,mat=GOLD); s.box((0,B/2,.0),(w*.98,-B/2,.040),.03,k=.01,mat=TRIM); s.ell((0,B,.0),(w*1.10,.26,.045),k=.03,mat=TRIM); s.ell((0,B*.5,.030),(w*.98,-B*.56,.062),k=.03,mat=TRIM); G=Sculpt(); G.P=list(s.P)
    for r_ in range(16):
        y=-.20-.110*r_
        for j in range(-5,6):
            x=(j+.5*(r_%2))*.092*(1+.13*(-y/L))
            if abs(x)>half(y)*.84-.048 or y<B-.235+.55*(abs(x)/w)**2.2*.42: continue
            z=front(G,x,y,.4,-.2); s.ell((x,y,z+.012),(.054,.088,.020),(-13,x*20,0),k=.004,mat=SCALE)
    # 金边：外沿一道绳，内沿一道细线
    E=[(-half(-.12)*1.0,-.12,.03),(-half(B*.5)*1.0,B*.5,.03),(-half(B)*.99,B+.02,.03),(-half(B)*.60,B-.185,.045),(0,B-.265,.055)]; P,_=spline(E,[1]*5,26)
    for i in range(25): s.cone(P[i],P[i+1],.040,.040,k=.006,mat=GOLD,**M)
    Q=P*np.array([.84,.968,1])+V(0,-.015,.030)
    for i in range(25): s.cone(Q[i],Q[i+1],.018,.018,k=.004,mat=GOLD,**M)
    for i in range(3,25,3): s.ell((P[i]+Q[i])/2+V(0,0,.028),.024,k=.004,mat=BRONZE,**M)
    s.box((0,-.05,.02),(w*1.08,.085,.085),.03,k=.012,mat=GOLD); s.box((0,-.05,.075),(w*1.02,.040,.05),.012,k=.004,mat=TRIM)
    for x in (-.30,0,.30): gem(s,V(x,-.05,.125),Z,.070,6)
    gem(s,V(0,B-.235,.075),Z,.085,8); s.cone((0,B-.31,.06),(0,B-.36,.06),.030,.036,k=.008,mat=GOLD); s.cone((0,B-.37,.06),(0,B-.52,.055),.034,.058,k=.008,mat=TRIM); return s
def upper():
    s=Sculpt(); A,E=J['arm'],J['fore']; d=nz(E-A); up=nz(np.cross(Z,d)); P=lambda t,u=0,z=0: A+d*t+up*u+Z*z; Tb=P(1.04,.24)
    s.cone(A,E,.40,.28,k=.2); s.ell(A,.46,k=.1)
    s.mus(P(-.40,.16,.24),Tb+Z*.05,up*.10+Z*.24,(.18,.30,.07),k=.045); s.mus(P(-.40,.26,-.04),Tb,up*.28,(.20,.32,.07),k=.045); s.mus(P(-.40,.14,-.28),Tb-Z*.05,up*.10-Z*.24,(.16,.30,.07),k=.045)
    s.mus(P(.28,.05,.24),P(1.66,.02,.14),up*.08+Z*.15,(.08,.225,.06),pk=.50,k=.035); s.mus(P(.28,-.12,.20),P(1.66,-.04,.12),up*-.10+Z*.14,(.08,.215,.06),pk=.52,k=.035)
    s.mus(P(.15,-.20,-.20),P(1.62,-.02,-.20),up*-.13-Z*.12,(.12,.25,.05),pk=.42,k=.04); s.mus(P(.42,.18,-.20),P(1.62,.03,-.20),up*.11-Z*.12,(.08,.215,.05),pk=.40,k=.035); s.mus(P(1.0,.16,.02),P(1.80,.12,.05),up*.05,(.05,.14,.07),k=.035)
    vein(s,[P(.55,.16,.38),P(.95,.05,.47),P(1.35,.10,.40),P(1.62,.02,.33)],.016)
    for t,r,h in ((.73,.560,.040),(.86,.545,.080),(.99,.535,.040)): s.add(TOR,A+d*t,y_to(d),[r,h,1,1],k=.012,mat=GOLD)
    q=P(.86,.60,0); gem(s,q,up,.20,8)
    for a,l in ((-32,.26),(0,.36),(32,.26)): v=nz(-d*np.cos(np.radians(a))+Z*np.sin(np.radians(a))); s.curve([q+v*.14,q+v*(.14+l*.5)+up*.03,q+v*(.14+l)-up*.02],[.070,.055,.008],n=6,k=.015,mat=GOLD)
    s.ell(E,.335,k=.05); end(s,E+d*.27,d,.05); return s
def fore():
    s=Sculpt(); E,W=J['fore'],J['hand']; e=nz(W-E); up=nz(np.cross(Z,e)); P=lambda t,u=0,z=0: E+e*t+up*u+Z*z
    s.cone(E,W,.29,.215,k=.1); s.ell(E,.345,k=.05)
    s.mus(P(-.06,.14,.12),P(1.22,.06,.15),up*.15+Z*.11,(.11,.205,.05),pk=.34,k=.035); s.mus(P(.02,.18,-.08),P(1.26,.09,-.05),up*.16-Z*.06,(.10,.185,.05),pk=.36,k=.035); s.mus(P(.02,-.10,.12),P(1.24,-.07,.10),up*-.13+Z*.10,(.11,.205,.05),pk=.36,k=.035); s.mus(P(.04,-.08,-.12),P(1.26,-.04,-.08),up*-.10-Z*.14,(.11,.20,.05),pk=.40,k=.035)
    vein(s,[P(.10,-.05,.42),P(.36,.10,.44),P(.58,-.02,.40),P(.78,.06,.34)],.015); vein(s,[P(.36,.10,.44),P(.62,.22,.36),P(.80,.20,.30)],.013)
    for t,r,h in ((.80,.402,.038),(.92,.385,.072),(1.05,.366,.038),(1.18,.332,.062)): s.add(TOR,E+e*t,y_to(e),[r,h,1,1],k=.012,mat=GOLD)
    for i in range(10): a=i*np.pi/5; R=y_to(e); s.ell(E+e*.93+R@V(np.cos(a),0,np.sin(a))*.450,.044,k=.006,mat=BRONZE)
    end(s,E+e*.12,-e,.08); end(s,W-e*.10,e,.05); return s
def hand(fist):
    s=Sculpt(); E,W=J['fore'],J['hand']; e=nz(W-E); n=V(e[1],-e[0],0); n=nz(n); z=V(0,0,1); R=np.stack([z,e,np.cross(z,e)],1); S=3.15
    s.ell(W-e*.02,.222,k=.03); s.cone(W-e*.02,W+e*.16*S*.4,.215,.255,k=.1); s.add(ELL,W+e*.085*S,R,V(.080,.098,.044)*S,k=.1); s.add(ELL,W+(e*.055+z*.055+n*.020)*S,R,V(.036,.062,.036)*S,k=.04); s.add(ELL,W+(e*.06-z*.05+n*.018)*S,R,V(.034,.062,.032)*S,k=.04)
    for i,(oz,L0,sp) in enumerate([(.064,.98,.12),(.022,1.06,.03),(-.022,1.02,-.05),(-.062,.86,-.13)]):
        p=W+(e*.160+z*oz)*S; g=V(.0235,.0215,.0185)*S*1.08; a=e+z*sp*(0 if fist else 1)
        if fist: b1=nz(e*.10+n*1.0); b2=nz(-e*1.0+n*.12); b3=nz(-e*.55-n*.8); l=(.062,.044,.03)
        else: b1=nz(a+n*.16); b2=nz(a+n*.48); b3=nz(a+n*.80); l=(.078,.056,.040)
        q=p+b1*l[0]*L0*S; r=q+b2*l[1]*L0*S; u=r+b3*l[2]*L0*S; s.ell(p-n*.008*S,.0275*S,k=.03); s.cone(p,q,g[0]*.92,g[1]*.90,k=.022); s.ell(q,g[1]*1.08,k=.02); s.cone(q,r,g[1]*.94,g[2]*.92,k=.014); s.ell(r,g[2]*1.06,k=.014); s.cone(r,u,g[2]*.98,g[2]*.84,k=.014)
        s.cone(W+(e*.020+z*oz*.45-n*.040)*S,p-n*.022*S,.0085*S,.0090*S,k=.035)                                          # 手背的筋
        s.add(ELL,u-n*(.0 if fist else .010)*S+b3*.006*S,np.stack([z,b3,np.cross(z,b3)],1),V(.0125,.017,.008)*S,k=.008,mat=GOLD)
    p=W+(e*.05+z*.068+n*.01)*S
    if fist: a=nz(e*.62+z*.35+n*.62); b=nz(e*.35-z*.75+n*.55)
    else: a=nz(e*.60+z*.72+n*.30); b=nz(e*.85+z*.36+n*.40)
    q=p+a*.075*S; r=q+b*.066*S; s.cone(p,q,.034*S,.026*S,k=.05); s.ell(q,.0280*S,k=.02); s.cone(q,r,.026*S,.020*S,k=.016)
    vein(s,[W+(e*.02+z*.03-n*.046)*S,W+(e*.07+z*.012-n*.050)*S,W+(e*.12+z*.040-n*.044)*S],.014); end(s,W-e*.22,-e,.04); return s
def thigh():
    s=Sculpt(); H,K=J['thigh'],J['shin']; t=nz(K-H); R=y_to(t); Q=lambda l,a,r: H+t*l+R@V(np.cos(a)*r,0,np.sin(a)*r); D=lambda a: R@V(np.cos(a),0,np.sin(a)); rng=np.random.default_rng(8)
    s.cone(H,K,.55,.38,k=.2,mat=CLOTHM); s.add(ELL,H+t*.72,R,(.56,.92,.56),k=.15,mat=CLOTHM); s.ell(H,.56,k=.1,mat=CLOTHM)
    # 裤褶：从胯斜着垂到膝上，到束口处挤成一圈
    for i in range(12): a=i*2*np.pi/12+rng.uniform(-.14,.14); b=a+rng.uniform(.25,.75)*(1 if i%2 else -.6); s.mus(Q(rng.uniform(.0,.30),a,.50),Q(1.44,b,.455),D((a+b)/2)*.150,(.012,.050,.022),pk=.60,k=.13,mat=CLOTHM)
    for i in range(28): a=i*2*np.pi/28+rng.uniform(-.06,.06); l=rng.uniform(.92,1.20); s.cone(Q(1.52,a,.530),Q(l,a+rng.uniform(-.10,.10),.665),.030,.004,op=SUB,k=.045,mat=CLOTHM)
    s.add(TOR,K-t*.26,y_to(t),[.475,.050,1,1],k=.02,mat=GOLD); s.add(TOR,K-t*.17,y_to(t),[.465,.062,1,1],k=.02,mat=TRIM); s.add(TOR,K-t*.06,y_to(t),[.450,.045,1,1],k=.02,mat=GOLD)
    s.ell(K,(.425,.43,.425),k=.02,mat=CLOTHM); s.push(K,(30,0,0)); s.ell((0,.0,.17),(.345,.38,.295),k=.03,mat=GOLD); beast(s,(0,.02,.415),.76); s.pop(); end(s,K+t*.38,t,.05); return s
def shin():
    s=Sculpt(); K,F=J['shin'],J['foot']; c=nz(F-K); P=lambda t,x=0,z=0: K+c*t+V(x,0,z)
    s.cone(K,F,.32,.195,k=.1); s.ell(K,.365,k=.05); s.cone(P(.16,-.03,.20),P(1.46,-.04,.12),.100,.066,k=.07)
    s.mus(P(-.04,.14,.12),P(1.52,.0,.12),V(.13,0,.07),(.10,.165,.045),pk=.36,k=.035); s.mus(P(-.08,.16,-.12),P(1.18,.07,-.21),V(.13,0,-.18),(.12,.235,.06),pk=.42,k=.035); s.mus(P(-.08,-.15,-.12),P(1.26,-.04,-.21),V(-.12,0,-.20),(.12,.245,.06),pk=.46,k=.035)
    s.mus(P(.62,.20,-.08),P(1.60,.09,-.10),V(.07,0,-.01),(.07,.125,.045),k=.03); s.mus(P(.62,-.18,-.06),P(1.56,-.09,-.10),V(-.07,0,-.02),(.07,.115,.045),k=.03); s.cone(P(1.02,0,-.27),P(1.76,0,-.235),.090,.072,k=.05)
    vein(s,[P(.30,-.30,.10),P(.62,-.34,.02),P(.92,-.26,.10),P(1.24,-.20,.12)],.016); vein(s,[P(.62,-.34,.02),P(.88,-.35,-.08),P(1.12,-.25,-.12)],.014)
    for t,r,h in ((1.27,.315,.034),(1.37,.318,.060),(1.47,.310,.034)): s.add(TOR,K+c*t,y_to(c),[r,h,1,1],k=.012,mat=GOLD)
    for i in range(10): a=i*np.pi/5+.3; R=y_to(c); s.ell(K+c*1.37+R@V(np.cos(a),0,np.sin(a))*.370,.036,k=.006,mat=BRONZE)
    s.add(TOR,K+c*.31,y_to(c),[.372,.075,1,1],k=.02,mat=TRIM)
    for o,rr in ((.215,.400),(.405,.396)): s.add(TOR,K+c*o,y_to(c),[rr,.046,1,1],k=.012,mat=GOLD)
    for i in range(9): a=i*2*np.pi/9+.2; R=y_to(c); q=R@V(np.cos(a),0,np.sin(a)); gem(s,K+c*.31+q*.440,q,.066,6)
    end(s,K+c*.16,-c,.08); end(s,F-c*.08,c,.05); return s
def foot():
    s=Sculpt(); F=J['foot']; s.ell(F+V(0,-.17,-.18),(.25,.29,.31),k=.1); s.cone(F+V(0,.04,.05),F+V(.05,-.22,.66),.25,.17,k=.12); s.ell(F+V(.04,-.29,.50),(.36,.165,.46),k=.1); s.cone(F,F+V(0,.12,0),.235,.225,k=.1)
    s.ell(F+V(-.235,-.03,-.01),(.075,.095,.10),k=.05); s.ell(F+V(.235,-.07,-.04),(.075,.09,.10),k=.05)                             # 内外踝
    for ox,L0,r in [(-.22,1.15,.125),(-.045,1.0,.092),(.095,.92,.085),(.220,.80,.078),(.325,.64,.070)]:
        p=F+V(ox+.05,-.31,.88-.35*max(0,ox)); a=nz(V(.05+ox*.25,0,1)); q=p+a*.17*L0+V(0,.035,0); r2=q+a*.12*L0+V(0,-.045,0); s.cone(p,q,r*1.0,r*.90,k=.035); s.ell(q,r*.98,k=.02); s.cone(q,r2,r*.94,r*.82,k=.014); s.ell(r2+V(0,.04,.035),(r*.62,r*.30,r*.62),k=.010,mat=GOLD)
        s.cone(F+V(ox*.35,.03,.20),p+V(0,.115-.06*abs(ox),-.10),.030,.026,k=.06)                                                       # 脚背的筋
    vein(s,[F+V(-.17,.02,.10),F+V(-.16,-.08,.36),F+V(-.02,-.10,.52),F+V(.06,-.16,.72)],.015); s.ell(F+V(0,.03,.0),(.215,.24,.225),k=.04); end(s,F+V(0,.22,0),(0,1,0),.04); s.plane((0,-1,0),(0,.0,0),op=INT,k=.03,mat=INNER); return s
def head(ha):
    """原点在脖子关节，1.22 倍"""
    q=1.22; s=Sculpt(); O=V(0,.80,.10); c=lambda *a: O+V(*a)*q; r=lambda *a: tuple(np.array(a)*q)
    def E(p,rr,rot=(0,0,0),k=.03,**o): return s.ell(c(*p),r(*rr) if not np.isscalar(rr) else rr*q,rot,k=k*q,**o)
    def Q(a,b,r1,r2,k=.03,**o): return s.cone(c(*a),c(*b),r1*q,r2*q,k=k*q,**o)
    def K(p,rs,n=9,k=.02,**o): return s.curve([c(*x) for x in p],[x*q for x in rs],n=n,k=k*q,**o)
    s.cone((0,-.12,-.02),(0,.50,.06),.42,.42,k=.1); s.mus((.40,.74,-.04),(.09,-.06,.38),(.03,0,.07),(.08,.115,.055),k=.05,**M); s.mus((.13,.40,.38),(.05,-.06,.40),(.0,0,.02),(.04,.055,.04),k=.04,**M)
    E((0,.24,-.05),(.46,.50,.52)); E((0,-.02,.10),(.43,.52,.42),k=.1); Q((.37,-.10,.02),(.15,-.42,.33),.16,.15,k=.09,**M); E((0,-.47,.39),(.17,.12,.12),k=.06); E((.26,-.03,.37),(.15,.115,.12),k=.05,**M); E((.37,.03,.20),(.12,.12,.16),k=.06,**M)
    Q((.05,.155,.51),(.37,.30,.27),.085,.075,k=.05,**M); E((0,.19,.52),(.09,.11,.07),k=.04)                                     # 眉弓
    E((.178,.085,.49),(.150,.105,.12),op=SUB,k=.05,**M); E((.176,.085,.405),(.128,.112,.125),k=.004,mat=EYE,**M)
    K([(.045,.095,.535),(.16,.175,.548),(.30,.125,.43)],[.030,.036,.028],k=.018,**M); K([(.05,.065,.525),(.17,-.012,.525),(.30,.070,.425)],[.024,.028,.024],k=.018,**M)
    K([(.045,.185,.575),(.17,.245,.555),(.32,.345,.42),(.43,.50,.26)],[.052,.058,.045,.008],k=.012,mat=HAIR,**M)
    for i in range(3): K([(.14+.09*i,.25+.035*i,.545-.07*i),(.18+.10*i,.335+.045*i,.50-.075*i)],[.034,.006],n=4,k=.012,mat=HAIR,**M)
    Q((0,.15,.515),(0,-.065,.615),.055,.100,k=.05); E((.098,-.090,.540),(.080,.065,.085),k=.03,**M); E((.062,-.118,.600),(.040,.030,.055),op=SUB,k=.02,mat=MOUTH,**M); K([(.13,-.03,.50),(.225,-.14,.44),(.245,-.27,.37)],[.03,.03,.02],op=SUB,k=.05,**M)
    if ha:
        E((0,-.270,.50),(.205,.165,.20),op=SUB,k=.03,mat=MOUTH); Q((0,-.27,.36),(0,-.16,-.18),.145,.10,k=.03,op=SUB,mat=MOUTH); E((0,-.375,.42),(.115,.05,.17),(-14,0,0),k=.02,mat=MOUTH)
        P,_=spline([(0,-.135,.585),(.13,-.150,.535),(.225,-.255,.44),(.17,-.385,.475),(0,-.430,.535)],[1]*5,13)
        for i in range(12): s.cone(c(*P[i]),c(*P[i+1]),.044*q,.044*q,k=.015*q,**M)
        for i in range(4): x=.028+.046*i; Q((x,-.150-.012*i,.545-.022*i),(x,-.212-.006*i,.538-.022*i),.026,.022,k=.004,mat=TEETH,**M); Q((x,-.415+.010*i,.505-.018*i),(x,-.365+.006*i,.500-.018*i),.024,.019,k=.004,mat=TEETH,**M)
        Q((.150,-.185,.50),(.155,-.285,.50),.030,.005,k=.004,mat=TEETH,**M); Q((.140,-.395,.475),(.155,-.29,.485),.028,.005,k=.004,mat=TEETH,**M)
        for i in range(6): a=.12+.17*i; b=V(.36-.05*i,-.24-.055*i,.10+.065*i); K([tuple(b),tuple(b+V(.10-.02*i,-.09,.05)),tuple(b+V(.06,-.20,.06)),tuple(b+V(-.01,-.17,.10))],[.062,.056,.040,.010],n=8,k=.02,mat=HAIR,**M)
    else:
        Q((0,-.205,.560),(.185,-.262,.435),.046,.034,k=.02,**M); Q((0,-.292,.548),(.165,-.305,.440),.054,.040,k=.02,**M); Q((0,-.250,.600),(.20,-.290,.470),.013,.010,k=.012,op=SUB,mat=MOUTH,**M); Q((0,-.36,.52),(.14,-.35,.44),.03,.03,k=.04,op=SUB,**M); E((.29,-.23,.30),(.10,.12,.11),k=.05,**M)
        K([(.03,-.175,.590),(.16,-.185,.525),(.29,-.235,.44),(.40,-.15,.36)],[.034,.036,.026,.006],k=.01,mat=HAIR,**M)            # 八字胡
        K([(0,-.40,.52),(0,-.56,.52),(0,-.72,.44)],[.05,.05,.008],k=.02,mat=HAIR)
    E((.475,.02,-.03),(.055,.17,.11),(0,-15,8),k=.03,**M); E((.50,.03,-.01),(.03,.11,.06),op=SUB,k=.03,**M); E((.475,-.20,.0),(.045,.13,.065),k=.03,**M); s.tor(c(.485,-.36,.0),.075*q,.024*q,(0,0,90),k=.006,mat=GOLD,**M)
    E((0,.52,-.18),(.60,.34,.60),op=SWELL,h=.045*q,k=.02,mat=HAIR); E((0,.10,-.42),(.52,.46,.36),op=SWELL,h=.045*q,k=.02,mat=HAIR)
    E((0,.93,-.12),(.20,.23,.20),k=.03,mat=HAIR); E((.09,1.06,-.12),(.10,.11,.11),k=.03,mat=HAIR,**M); s.tor(c(0,.745,-.10),.165*q,.045*q,k=.01,mat=GOLD)
    s.tor(c(0,.365,-.055),.508*q,.030*q,(-9,0,0),zs=1.06,k=.008,mat=GOLD); s.tor(c(0,.470,-.062),.488*q,.026*q,(-9,0,0),zs=1.06,k=.008,mat=GOLD); s.cyl(c(0,.418,-.058),.505*q,.492*q,.050*q,.01,(-9,0,0),zs=1.06,k=.006,mat=TRIM)
    for i in range(22): a=(i+.5)*2*np.pi/22; x,z=np.sin(a),np.cos(a); E((.520*x,.418+.080*z,-.058+.545*z),.026,k=.004,mat=BRONZE if i%2 else GOLD)
    def leaf(p,n,h,w):
        """冠叶：一片火焰，中间起脊，镶宝石"""
        n=nz(n); u=nz(V(0,1,0)-n*n[1]); x=np.cross(u,n); g=lambda a,b,d=0: c(*(p+x*a+u*b+n*d)); R=np.stack([x,u,n],1)
        s.add(ELL,g(0,h*.34),R,V(w,h*.42,.034)*q,k=.012*q,mat=GOLD); s.cone(g(0,h*.52),g(0,h*1.0,-.03),w*.62*q,.010*q,.45,k=.02*q,mat=GOLD)
        for sg in (-1,1): s.curve([g(sg*w*.35,.02,.03),g(sg*w*1.02,h*.26,.03),g(sg*w*.66,h*.58,.03),g(sg*w*.92,h*.78,.0)],[.022*q,.026*q,.022*q,.006*q],n=9,k=.006*q,mat=GOLD)
        s.curve([g(0,h*.50,.03),g(0,h*.74,.025),g(0,h*.98,-.01)],[.020*q,.018*q,.005*q],n=5,k=.006*q,mat=GOLD); s.add(ELL,g(0,h*.30,.030),R,V(w*.42,h*.15,.030)*q,k=.004*q,mat=BRONZE)
    leaf(V(0,.450,.465),V(0,.26,1),.44,.130)
    for a,h in ((42,.35),(84,.29)): x,z=np.sin(np.radians(a)),np.cos(np.radians(a)); 
    for a,h in ((42,.35),(84,.29)):
        for sg in (-1,1): x,z=sg*np.sin(np.radians(a)),np.cos(np.radians(a)); leaf(V(.500*x,.455,-.055+.525*z),V(x,.22,z),h,.098)
    for sg in (-1,1):                                                                                                     # 冠带，从耳后垂下来
        P,_=spline([c(sg*.50,.40,-.10),c(sg*.66,.34,-.10),c(sg*.72,.10,-.04),c(sg*.62,-.16,-.02),c(sg*.70,-.40,.04)],[1]*5,18)
        for i in range(17): d=nz(P[i+1]-P[i]); n_=nz(np.cross(d,V(.2*np.sin(i*.6),.0,1))); z_=np.cross(d,n_); s.add(BOX,(P[i]+P[i+1])/2,np.stack([n_,d,z_],1),[.016*q,np.linalg.norm(P[i+1]-P[i])*.75,(.050+.030*i/17)*q,.008],k=.012*q,mat=TRIM)
    for j,(h0,o) in enumerate(((.05,.0),(.18,-.08),(-.10,-.06))): K([(.44,h0,-.14+o),(.62,h0+.10,-.20+o),(.70,h0+.32,-.26+o),(.62,h0+.52,-.28+o)],[.085,.075,.05,.008],n=8,k=.02,mat=HAIR,**M)
    end(s,(0,-.02,0),(0,-1,0),.05); return s
def club():
    """金刚杵，沿 y，握点在原点"""
    s=Sculpt(); s.cone((0,-1.5,0),(0,2.4,0),.115,.125,mat=BRONZE)
    for y in (-.62,-.30,.0,.30,.62): s.tor((0,y,0),.125,.038,k=.02,mat=GOLD)
    for y0,sg,S in ((2.55,1,1.45),(-1.55,-1,.95)):
        q=lambda *a: V(a[0]*S,y0+a[1]*S*sg,a[2]*S); s.ell(q(0,-.12,0),(.26*S,.15*S,.26*S),k=.03,mat=GOLD); s.ell(q(0,.05,0),(.20*S,.12*S,.20*S),k=.02,mat=BRONZE)
        for i in range(8): a=i*np.pi/4; s.ell(q(.19*np.cos(a),-.02,.19*np.sin(a)),(.075*S,.14*S,.075*S),(12*np.sin(a)*sg,0,-12*np.cos(a)*sg),k=.02,mat=GOLD)
        for i in range(4): a=i*np.pi/2+.4; u=lambda rr,y: q(rr*np.cos(a),y,rr*np.sin(a)); s.curve([u(.10,.05),u(.34,.24),u(.40,.55),u(.24,.88),u(.05,1.08)],[.085*S,.095*S,.085*S,.065*S,.03*S],n=11,k=.03,mat=BRONZE); s.ell(u(.42,.42),(.09*S,.10*S,.09*S),k=.02,mat=GOLD)
        s.cone(q(0,.1,0),q(0,1.22,0),.11*S,.045*S,k=.03,mat=BRONZE); s.ell(q(0,.62,0),(.12*S,.10*S,.12*S),k=.02,mat=GOLD)
    return s
def core():
    """关节里的木骨和草绳，单位半径 ~.4，沿 y"""
    s=Sculpt(); s.box((.05,0,.02),(.12,.78,.10),.015,(3,20,4),k=.005,mat=WOOD); s.box((-.10,.05,-.09),(.075,.70,.085),.015,(-5,-15,-6),k=.005,mat=WOOD); s.box((0,.06,.0),(.09,.10,.42),.015,(4,12,0),k=.005,mat=WOOD)
    rng=np.random.default_rng(4)
    for i in range(9): s.tor((0,-.26+.065*i,0),.23+.05*np.sin(i*1.9),.036,(rng.uniform(-14,14),0,rng.uniform(-14,14)),k=.01,mat=INNER)
    for i in range(14): a=rng.uniform(0,6.28); y=rng.uniform(-.4,.4); p=V(.24*np.cos(a),y,.24*np.sin(a)); d=nz(V(np.cos(a)*1.2,rng.uniform(-1,1),np.sin(a)*1.2)); s.cone(p,p+d*rng.uniform(.15,.34),.020,.012,k=.004,mat=INNER)
    return s
def post():
    """四肢里的木骨：长 2（-1..1），一根粗木、一根撑木，草绳一道道勒着残泥"""
    s=Sculpt(); rng=np.random.default_rng(9); s.box((.03,0,.0),(.135,1.0,.120),.02,(1.5,18,-1.5),k=.005,mat=WOOD); s.box((-.13,.0,.08),(.060,.96,.065),.012,(-2.5,-20,3),k=.005,mat=WOOD)
    for i in range(20): y=-.86+.09*i+rng.uniform(-.01,.01); s.tor((-.02,y,.02),.205+.035*np.sin(i*1.3),.034,(rng.uniform(-16,16),0,rng.uniform(-16,16)),k=.012,mat=INNER)
    for i in range(7): a=rng.uniform(0,6.28); s.ell((.17*np.cos(a),rng.uniform(-.8,.8),.17*np.sin(a)),(rng.uniform(.08,.14),rng.uniform(.10,.20),rng.uniform(.08,.14)),(rng.uniform(-30,30),rng.uniform(0,90),0),k=.03,mat=INNER,rgh=.12)
    for i in range(16): a=rng.uniform(0,6.28); p=V(.22*np.cos(a),rng.uniform(-.85,.85),.22*np.sin(a)); d=nz(V(np.cos(a),rng.uniform(-1,1),np.sin(a))); s.cone(p,p+d*rng.uniform(.12,.26),.018,.010,k=.004,mat=INNER)
    return s
AT=dict(torso='waist',ribbon='waist',pelvis='hips',upper='arm',fore='fore',fist='hand',palm='hand',thigh='thigh',shin='shin',foot='foot')
def parts():
    """名字: (雕塑, lo, hi, 目标面数)；都换到各自关节为原点"""
    P=dict(torso=(torso(),(-1.7,4.5,-1.3),(1.7,7.6,1.3),6400),ribbon=(ribbon(),(-2.95,4.1,-1.6),(2.95,9.75,-.05),3400),pelvis=(pelvis(),(-1.7,3.2,-1.35),(1.7,5.1,1.35),5200),flap=(flap(),(-.8,-2.6,-.4),(.8,.25,.4),1800),
     upper=(upper(),(.7,4.9,-1.0),(3.1,7.6,1.0),2400),fore=(fore(),(2.1,3.9,-.8),(4.1,6.0,.8),2000),fist=(hand(1),(3.0,3.0,-.6),(4.7,4.9,.7),2400),palm=(hand(0),(3.0,2.8,-.6),(4.9,4.9,.8),2600),thigh=(thigh(),(-.1,1.6,-.9),(1.6,4.7,1.15),2600),shin=(shin(),(.2,.3,-.8),(1.5,2.6,.8),2200),foot=(foot(),(.3,-.05,-.7),(1.6,.85,1.4),2000),
     headA=(head(0),(-1.25,-.2,-.95),(1.25,2.5,1.1),8400),headB=(head(1),(-1.25,-.2,-.95),(1.25,2.5,1.1),8800),club=(club(),(-.8,-3.0,-.8),(.8,4.6,.8),3600),core=(core(),(-.6,-.9,-.6),(.6,.9,.6),700),post=(post(),(-.55,-1.1,-.55),(.55,1.1,.55),900))
    for k,(s,lo,hi,n) in list(P.items()): o=J[AT[k]] if k in AT else V(0,0,0); move(s,-o); P[k]=(s,V(*lo)-o,V(*hi)-o,n)
    return P
def slab():
    """断面取样板：一块粗糙的泥"""
    s=Sculpt(); s.box((0,0,-.25),(.95,.95,.25),.01,mat=INNER,rgh=.11)
    rng=np.random.default_rng(7)
    for i in range(34): a=rng.uniform(0,3.14); p=V(rng.uniform(-.8,.8),rng.uniform(-.8,.8),rng.uniform(-.01,.03)); d=V(np.cos(a),np.sin(a),rng.uniform(-.1,.2)); s.cone(p,p+d*rng.uniform(.12,.3),.013,.008,k=.006,mat=WOOD)
    return s
def move(s,t):
    for q in s.P:
        m=q['m'].reshape(3,4); m[:,3]-=m[:,:3]@t
        if q['type']==PLANE: q['p'][3]+=0
if __name__=='__main__':
    import sys; from prev import view
    C_=np.array([[.14,.24,.23],[.24,.08,.06],[.55,.38,.12],[.05,.045,.05],[.8,.75,.6],[.7,.65,.5],[.16,.11,.07],[.14,.09,.05],[.2,.03,.02],[.07,.11,.20],[.10,.22,.17],[.30,.10,.07]],'f4')*1.5; k=sys.argv[1]
    S=dict(back=['torso','ribbon','pelvis','upper','fore','fist','thigh','shin','foot','headA'],all=['torso','ribbon','pelvis','upper','fore','fist','thigh','shin','foot','headA'],body=['torso','pelvis','upper'],legs=['pelvis','thigh','shin','foot'],arms=['upper','fore','palm'],head=['headA'],headb=['headB'],flap=['flap'],post=['post','core'])[k]
    a=dict(all=((3.0,3.2,15.5),(0,4.7,0),36,(700,860)),body=((1.6,5.6,7.2),(0,5.8,0),32,(760,700)),legs=((2.2,1.9,7.4),(0,2.4,0),38,(700,820)),arms=((4.4,6.6,4.4),(2.6,5.4,0),40,(700,700)),back=((-3.0,3.6,-13.5),(0,4.9,0),36,(620,760)),head=((.9,1.3,4.0),(0,1.1,.1),38,(620,700)),headb=((-.9,.9,4.0),(0,1.0,.1),38,(620,700)),flap=((.9,-.7,4.2),(0,-1.2,0),38,(460,700)),post=((1.5,.6,4),(0,0,0),38,(500,620)))[k]
    ps=parts(); L=[]
    for n in S:
        s,lo,hi,_=ps[n]; o=J[AT[n]] if n in AT else V(0,7.02,.02)*(n[:4]=='head' and k in('all','back')); st=max(hi-lo)/(210 if k in('all','legs','back') else 300); v,f=s.mesh(lo,hi,st); d,m=s.field(v-vnorm(v,f)*.004); L.append((v+o,f,C_[m]))
        if n in('upper','fore','fist','palm','thigh','shin','foot') and k in('all','legs','body','back'): L.append(((v+o)*np.array([-1,1,1]),f[:,::-1],C_[m]))
        if n=='core': L[-1]=(v+V(.9,0,0),f,C_[m])
    if k in('all','legs'):
        s,lo,hi,_=ps['flap']; v,f=s.mesh(lo,hi,.012); d,m=s.field(v-vnorm(v,f)*.004); L.append((v@rx(-4).T+V(0,4.42,.97),f,C_[m]))
        for x,r in ((1.02,90),(-1.02,-90)): L.append(((v*np.array([.85,.8,1]))@ry(r).T+V(x,4.40,0),f,C_[m]))
    view(L,f'build/t_{k}.png',a[0],a[1],a[2],a[3],spp=10,key=(.6,.7,.5) if k!='back' else (-.6,.7,-.5),env=.35)
