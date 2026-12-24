// 大地：给一个坐标，算出那里有多高、是什么。底图（128 米一格，离线冲出来的山河）+ 现场算的细节。
// 网页里编成 wasm（主线程和后台线程各一份），离线工具用同一份代码编成 .so，两边一个数都不差。
//   clang --target=wasm32 -O3 -ffp-contract=off -nostdlib -Wl,--no-entry -Wl,--export-dynamic -Wl,-z,stack-size=65536 -o web/assets/land.wasm tools/land.c
//   gcc -O3 -march=x86-64-v2 -ffp-contract=off -shared -fPIC -o build/land.so tools/land.c -lm
typedef float f; typedef double d; typedef unsigned u; typedef unsigned char b8; typedef short i16;
#ifdef __wasm__
__attribute__((no_builtin("memset"))) void* memset(void*p,int v,unsigned long n){ b8*q=p; while(n--) *q++=(b8)v; return p; }
#endif
#define EX __attribute__((visibility("default")))
#define SQ __builtin_sqrtf
#define AB __builtin_fabsf
#define FL __builtin_floor
#define FF __builtin_floorf
#define HALF 262144.
#define LN 1024
#define TN 512
#define TB (TN+4)
#define NT 9
#define MP 200000
#define MO 40000
static i16 low[(LN+4)*(LN+4)]; static i16 tile[NT][TB*TB]; static int tat[64]; static int town_[NT]; static int tage[NT],tclk;
static inline f cl(f x,f a,f b){ return x<a?a:x>b?b:x; } static inline f mx(f a,f b,f t){ return a+(b-a)*t; } static inline f ss(f a,f b,f x){ f t=cl((x-a)/(b-a),0,1); return t*t*(3-2*t); } static inline f mxf(f a,f b){ return a>b?a:b; } static inline f mnf(f a,f b){ return a<b?a:b; }
static inline u hs(int x,int y,u s){ u h=(u)x*0x27d4eb2dU^(u)y*0x165667b1U^s*0x9e3779b9U; h^=h>>15; h*=0x85ebca6bU; h^=h>>13; h*=0xc2b2ae35U; h^=h>>16; return h; }
#define U1(h) (((h)&0xffff)*(1.f/65536.f))
#define U2(h) (((h)>>16)*(1.f/65536.f))
// 一圈=1 的正弦余弦
static inline f sn(f t){ t=t-FF(t+.5f); f y=8*t-16*t*AB(t); return y*(.775f+.225f*AB(y)); } static inline f cs(f t){ return sn(t+.25f); }
static inline f dec(int q){ f a=q<0?-q:q; return q*(.2f+3.348e-5f*a); }
// ---------- 底图：三次样条 ----------
static f C4[16]; static int ci=-1,cj=-1,cs_=-9;
static f base(d x,d z,f*gx,f*gz){ d X=(x+HALF)/128.-.5,Z=(z+HALF)/128.-.5; int tx=(int)FL(X)/TN,tz=(int)FL(Z)/TN,s=-1; f k=1.f/128; if(X>=0&&Z>=0&&tx<8&&tz<8) s=tat[tz*8+tx]; const i16*p; int w,i,j; f a,b;
  if(s>=0){ i=(int)FL(X); j=(int)FL(Z); a=X-i; b=Z-j; if(!(i==ci&&j==cj&&cs_==s)){ ci=i; cj=j; cs_=s; w=TB; p=tile[s]+(j-tz*TN)*w+(i-tx*TN); for(int q=0;q<4;q++) for(int r=0;r<4;r++) C4[q*4+r]=dec(p[q*w+r]); } }
  else { X=(x+HALF)/512.-.5; Z=(z+HALF)/512.-.5; k=1.f/512; if(X<0) X=0; if(Z<0) Z=0; if(X>LN-1.01) X=LN-1.01; if(Z>LN-1.01) Z=LN-1.01; i=(int)FL(X); j=(int)FL(Z); a=X-i; b=Z-j; if(!(i==ci&&j==cj&&cs_==-1)){ ci=i; cj=j; cs_=-1; w=LN+4; p=low+j*w+i; for(int q=0;q<4;q++) for(int r=0;r<4;r++) C4[q*4+r]=dec(p[q*w+r]); } }
  f a2=a*a,a3=a2*a,b2=b*b,b3=b2*b; f u0=(1-3*a+3*a2-a3)/6,u1=(4-6*a2+3*a3)/6,u2=(1+3*a+3*a2-3*a3)/6,u3=a3/6,v0=(1-3*b+3*b2-b3)/6,v1=(4-6*b2+3*b3)/6,v2=(1+3*b+3*b2-3*b3)/6,v3=b3/6; f du0=(-1+2*a-a2)*.5f,du1=(-4*a+3*a2)*.5f,du2=(1+2*a-3*a2)*.5f,du3=a2*.5f,dv0=(-1+2*b-b2)*.5f,dv1=(-4*b+3*b2)*.5f,dv2=(1+2*b-3*b2)*.5f,dv3=b2*.5f;
  f r[4],q[4]; for(int j2=0;j2<4;j2++){ const f*c=C4+j2*4; r[j2]=c[0]*u0+c[1]*u1+c[2]*u2+c[3]*u3; q[j2]=c[0]*du0+c[1]*du1+c[2]*du2+c[3]*du3; } *gx=(q[0]*v0+q[1]*v1+q[2]*v2+q[3]*v3)*k; *gz=(r[0]*dv0+r[1]*dv1+r[2]*dv2+r[3]*dv3)*k; return r[0]*v0+r[1]*v1+r[2]*v2+r[3]*v3; }
// ---------- 噪声 ----------
static const f G8[16][2]={{1,0},{.9239f,.3827f},{.7071f,.7071f},{.3827f,.9239f},{0,1},{-.3827f,.9239f},{-.7071f,.7071f},{-.9239f,.3827f},{-1,0},{-.9239f,-.3827f},{-.7071f,-.7071f},{-.3827f,-.9239f},{0,-1},{.3827f,-.9239f},{.7071f,-.7071f},{.9239f,-.3827f}};
static f nz(d X,d Z,u s){ int i=(int)FL(X),j=(int)FL(Z); f a=X-i,b=Z-j,p=a*a*a*(a*(a*6-15)+10),q=b*b*b*(b*(b*6-15)+10); 
#define GG(I,J,A,B) ({ const f*g=G8[hs(I,J,s)&15]; g[0]*(A)+g[1]*(B); })
  f n0=GG(i,j,a,b),n1=GG(i+1,j,a-1,b),n2=GG(i,j+1,a,b-1),n3=GG(i+1,j+1,a-1,b-1); return mx(mx(n0,n1,p),mx(n2,n3,p),q)*1.5f; }
static inline f fade(f wl,f cut){ return ss(cut*.8f,cut*1.7f,wl); }
static f fbm(d x,d z,f wl,int o,f g,u s,f cut){ f r=0,a=1; for(int i=0;i<o;i++){ f k=fade(wl,cut); if(k<=0) break; r+=nz(x/wl+i*17.3,z/wl-i*9.7,s+i)*a*k; a*=g; wl*=.49f; } return r; }
static f rdg(d x,d z,f wl,int o,u s,f cut){ f r=0,a=1,p=1; for(int i=0;i<o;i++){ f k=fade(wl,cut); if(k<=0) break; f v=1-AB(nz(x/wl+i*7.1,z/wl+i*3.3,s+i))*1.5f; v=v<0?0:v*v; r+=(v*p-.42f)*a*k; p=ss(0,.9f,v); a*=.5f; wl*=.48f; } return r; }
// 顺坡往下的沟：四周九个格子里各有一段沿坡的波纹，合起来就是一道道冲沟。gx,gz 是往上的坡度，边算边改，下一层小沟顺着大沟的坡走
static f gully(d x,d z,f wl,f*gx,f*gz,f amp,u s){ f l=SQ(*gx**gx+*gz**gz)+1e-6f,sx=-*gz/l,sz=*gx/l; d X=x/wl,Z=z/wl; int I=(int)FL(X),J=(int)FL(Z); f a=X-I,b=Z-J,W=1e-5f,c=0,q=0; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ u h=hs(I+i,J+j,s); f px=a-i-.15f-.7f*U1(h),pz=b-j-.15f-.7f*U2(h),r=px*px+pz*pz; if(r>=1.32f) continue; f w=1-r/1.32f; w*=w; w*=w; f v=((h>>7)&255)/255.f,t=(px*sx+pz*sz)*(.72f+.80f*v); W+=w; w*=.45f+1.1f*(((h>>21)&255)/255.f); c+=w*cs(t); q-=w*sn(t); } c/=W; q/=W; f m=SQ(c*c+q*q)+.25f; c/=m; q/=m; f g=q*amp*6.2832f*1.15f/wl; *gx+=g*sx; *gz+=g*sz; return c*amp; }
// 一层层的岩壁：把坡切成台阶
static f strat(f h,f per,f sharp){ f t=h/per,i=FF(t),fr=t-i; return (i+ss(.5f-sharp,.5f+sharp,fr)-t)*per; }
// ---------- 河、路、地点 ----------
typedef struct { f x,z,y,w; } P4; static P4 ln[MP]; static b8 lt[MP]; static int nl=0;      // lt：0 河 1 路 2 龙骨道 3 桥（地不动） +128 这条线到头了
typedef struct { f x,z,y,r,a,s; int t; u h; } PO; static PO po[MO]; static int no=0;
typedef struct { f x,z,l,r,R[32]; } LK; static LK lk[64]; static int nk=0;
#define GC 512
// 各种地方外头的田有多宽（米）
static const f FW[21]={0,430,330,250,150,0,0,0,80,0,0,0,0,0,0,0,0,0,0,0,0};
static int gh[GC*GC],gn[MP*2],gs[MP*2],gm=0, ph[GC*GC],pn[MO*6],ps[MO*6],pm=0;
static int sl[4000],sn_=0,pl[600],pn_=0; static f sx0,sz0,sx1,sz1;
EX int cap(int k){ return k==0?MP:k==1?MO:k==2?LN+4:k==3?TB:k==4?NT:0; }
EX void* mem(int k){ switch(k){ case 0:return low; case 1:return ln; case 2:return lt; case 3:return po; case 4:return lk; case 5:return tat; } return 0; }
static inline int gc(d v){ int i=(int)FL((v+HALF)/1024.); return i<0?0:i>=GC?GC-1:i; }
EX void index_(int nl_,int no_,int nk_){ nl=nl_; no=no_; nk=nk_; gm=pm=0; for(int i=0;i<GC*GC;i++) gh[i]=ph[i]=-1; for(int i=0;i<nl-1;i++){ if(lt[i]&128) continue; const P4*a=ln+i,*b=a+1; f R=lt[i]==0?190:60; int x0=gc(mnf(a->x,b->x)-R),x1=gc(mxf(a->x,b->x)+R),z0=gc(mnf(a->z,b->z)-R),z1=gc(mxf(a->z,b->z)+R); for(int z=z0;z<=z1;z++) for(int x=x0;x<=x1;x++){ if(gm>=MP*2) return; gs[gm]=i; gn[gm]=gh[z*GC+x]; gh[z*GC+x]=gm++; } }
  for(int i=0;i<no;i++){ f R=mxf(po[i].r*1.7f+30,po[i].r+FW[po[i].t%21]*1.25f+40); int x0=gc(po[i].x-R),x1=gc(po[i].x+R),z0=gc(po[i].z-R),z1=gc(po[i].z+R); for(int z=z0;z<=z1;z++) for(int x=x0;x<=x1;x++){ if(pm>=MO*6) return; ps[pm]=i; pn[pm]=ph[z*GC+x]; ph[z*GC+x]=pm++; } } }
EX void* tslot(int t){ for(int i=0;i<NT;i++) if(town_[i]==t+1) return tile[i]; int b=0; for(int i=1;i<NT;i++) if(tage[i]<tage[b]) b=i; if(town_[b]) tat[town_[b]-1]=-1; town_[b]=t+1; tage[b]=++tclk; ci=cj=-1; return tile[b]; }
EX void tdone(int t){ for(int i=0;i<NT;i++) if(town_[i]==t+1) tat[t]=i; ci=cj=-1; }
EX void tuse(int t){ if(tat[t]>=0) tage[tat[t]]=++tclk; }
EX void start(void){ for(int i=0;i<64;i++) tat[i]=-1; for(int i=0;i<NT;i++) town_[i]=tage[i]=0; tclk=0; ci=cj=-1; cs_=-9; for(int i=0;i<GC*GC;i++) gh[i]=ph[i]=-1; }
// 差分还原：左+上-左上
EX void undelta(i16*p,int w,int h){ for(int y=0;y<h;y++) for(int x=0;x<w;x++){ int a=x?p[y*w+x-1]:0,b=y?p[(y-1)*w+x]:0,c=x&&y?p[(y-1)*w+x-1]:0; p[y*w+x]=(i16)(p[y*w+x]+a+b-c); } }
// 把一块地要用到的河段、路段、地点先挑出来
EX void prep(d x0,d z0,d x1,d z1){ sx0=x0; sz0=z0; sx1=x1; sz1=z1; sn_=pn_=0; int a=gc(x0),b=gc(x1),c=gc(z0),e=gc(z1); static u mk[MP/32+1]; for(int z=c;z<=e;z++) for(int x=a;x<=b;x++){ for(int k=gh[z*GC+x];k>=0;k=gn[k]){ int i=gs[k]; if(mk[i>>5]>>(i&31)&1) continue; const P4*p=ln+i,*q=p+1; f R=lt[i]==0?190:60; if(mxf(p->x,q->x)+R<x0||mnf(p->x,q->x)-R>x1||mxf(p->z,q->z)+R<z0||mnf(p->z,q->z)-R>z1) continue; if(sn_<4000){ sl[sn_++]=i; mk[i>>5]|=1u<<(i&31); } } for(int k=ph[z*GC+x];k>=0;k=pn[k]){ int i=ps[k],dup=0; for(int q=0;q<pn_;q++) if(pl[q]==i) dup=1; if(!dup&&pn_<600) pl[pn_++]=i; } } for(int k=0;k<sn_;k++) mk[sl[k]>>5]=0; }
static f lined(d x,d z,int ty,f*y,f*w){ f bd=1e9f; for(int k=0;k<sn_;k++){ int i=sl[k]; if((lt[i]&127)!=ty) continue; const P4*a=ln+i,*b=a+1; f ex=b->x-a->x,ez=b->z-a->z,px=(f)(x-a->x),pz=(f)(z-a->z),t=cl((px*ex+pz*ez)/(ex*ex+ez*ez+1e-6f),0,1),qx=px-ex*t,qz=pz-ez*t,W=mx(a->w,b->w,t),D=SQ(qx*qx+qz*qz)-W*.5f; if(D<bd){ bd=D; *y=mx(a->y,b->y,t); *w=W; } } return bd; }
static void warp(d x,d z,f*a,f*b){ *a=nz(x/1700,z/1700,91)*235+nz(x/640,z/640,92)*92+nz(x/250,z/250,95)*26; *b=nz(x/1700,z/1700,93)*235+nz(x/640,z/640,94)*92+nz(x/250,z/250,96)*26; }
EX void unwarp(d*p,int n){ for(int i=0;i<n;i++){ d X=p[i*2],Z=p[i*2+1],x=X,z=Z; f a,b; for(int k=0;k<12;k++){ warp(x,z,&a,&b); x=X-a; z=Z-b; } p[i*2]=x; p[i*2+1]=z; } }
// ---------- 每个地方是什么 ----------
// 0 北洲 1 南洲 2 东洲 3 西洲 4 须弥山和七金山 5 铁围山
static int zone(d x,d z){ d r2=x*x+z*z; if(r2<90000.*90000.) return 4; if(r2>229000.*229000.) return 5; d ax=x<0?-x:x,az=z<0?-z:z; return az>ax?(z<0?0:1):(x>0?2:3); }
typedef struct { f h,wat,rock,path,ice,bh,g,veg,snow; int zn,fld; } SF;
// 人踩出来的地：城镇最光，村子一块块
// 铺了砖的院子和广场
static const f PAV[21]={0,30,15,0,0,0,9,0,0,0,0,0,0,0,0,0,0,0,0,0,0};
static inline u hs_u(int j){ return hs(j,17,606)>>4; }
static const f TRD[21]={.9f,1.1f,1.05f,.86f,.84f,.92f,.8f,1.f,.84f,1.05f,.8f,.55f,.85f,.95f,.8f,.5f,.35f,1.1f,.4f,0,0};
#define NOW -9999.f
#define SQR(v) ((v)*(v))
static void surf(d x,d z,f cut,SF*o){ f gx,gz,wx_,wz_; warp(x,z,&wx_,&wz_); f h=base(x+wx_,z+wz_,&gx,&gz),g=SQ(gx*gx+gz*gz); int zn=zone(x,z); f wat=0,rock=0,path=0,ice=0,trd=0,fn=0,fm=0,hv,fa=0,pw=NOW,fty=-1; o->bh=h; o->g=g; o->zn=zn; f land=ss(-30,25,h),lq=0,ll=0,rv=-1e5f;
  for(int i=0;i<nk;i++){ f X=(f)(x-lk[i].x),Z=(f)(z-lk[i].z); f D=X*X+Z*Z,l=lk[i].l; if(D<SQR(lk[i].r+700)){ f a=__builtin_fabsf(X)+__builtin_fabsf(Z)+1e-3f,t=X/a; t=(Z<0?3-t:1+t)*8; int q=(int)t; t-=q; f R=mx(lk[i].R[q&31],lk[i].R[(q+1)&31],t)+150,e=SQ(D),w_=ss(R+260,R+20,e); if(w_>lq){ lq=w_; ll=l; } f rim=l+.9f-.055f*mxf(0,R-e)-.20f*mxf(0,e-R-25); f hi=h>=l+1?l+.9f-.20f*mxf(0,e-R-25):rim; if(hi>rv) rv=hi; if(h>=l+1) continue; if(e<R) wat=l; if(h<rim) h=rim; } }
  o->fld=0; if(h<-2500){ o->h=h; o->wat=NOW; o->rock=1; o->path=o->ice=o->veg=o->snow=0; return; }
  f dry=ss(1.5f,16,h-wat); if(lq>0&&wat<ll) dry=mx(dry,ss(1.5f,16,h-ll),lq); f m=ss(.13f,.42f,g); 
  if(m>0&&zn!=4) h+=(rdg(x,z,1150,3,101+zn*5,cut)+.05f)*mnf(g,.9f)*96*m*dry;
  if(zn==0){ f amp=mnf(g,.95f),X=gx,Z=gz; if(m>0){ f k=(m*.85f+.15f)*dry,wl=430; f lim[5]={.085f,.085f,.075f,.055f,.035f}; for(int i=0;i<5;i++){ f w=fade(wl,cut); if(w<=0) break; h+=gully(x,z,wl,&X,&Z,amp*wl*lim[i]*k*w,11+i); wl*=.5f; } }
    f st=SQ(X*X+Z*Z)+.30f*nz(x/330,z/330,33); rock=ss(.80f,1.22f,st)*dry; f rk=rock*fade(46,cut)*ss(-.12f,.34f,nz(x/560,z/560,32)); if(rk>0) h+=strat(h+nz(x/210,z/210,31)*46+nz(x/67,z/67,34)*13,34,.30f)*.52f*rk; if(rock>0){ h+=rdg(x,z,34,4,37,cut)*3.6f*rock; }
    // 风刮出来的雪：长垄、雪浪、细纹
    f pl=(1-ss(.10f,.42f,g))*dry; if(pl>0){ d u=x*.94+z*.34,v=-x*.34+z*.94; f big=nz(u/520,v/240,41); h+=(big*7.5f+rdg(u*.5,v,150,2,43,cut)*2.6f)*pl*fade(200,cut); h+=rdg(u*.34,v,30,3,47,cut)*.75f*pl; h+=nz(u*.22/5.2,v/5.2,53)*.13f*pl*fade(5.2f,cut);
      f t=nz(x/610,z/610,57)+.35f*nz(x/170,z/170,58); f T=ss(.50f,.74f,t)*pl*fade(60,cut); if(T>0){ f a=T*(16+30*U1(hs((int)FL(x/900),(int)FL(z/900),5)))*(.7f+.6f*nz(x/64,z/64,59)); h+=a; h+=rdg(x,z,26,3,61,cut)*2.8f*T; rock=mxf(rock,ss(.14f,.7f,T)*.9f); } }
  } else if(zn==1){ f amp=mnf(g,.8f),X=gx,Z=gz; if(m>0){ f k=m*dry,wl=430; f lim[4]={.075f,.072f,.060f,.040f}; for(int i=0;i<4;i++){ f w=fade(wl,cut); if(w<=0) break; h+=gully(x,z,wl,&X,&Z,amp*wl*lim[i]*k*w,111+i); wl*=.5f; } }
    f st=SQ(X*X+Z*Z); rock=ss(.80f,1.12f,st+.25f*nz(x/90,z/90,131))*dry; if(rock>0){ h+=strat(h+nz(x/170,z/170,132)*34,27,.32f)*.42f*rock*fade(40,cut)*ss(-.10f,.35f,nz(x/480,z/480,133)); h+=rdg(x,z,28,4,137,cut)*2.8f*rock; } f pl=(1-m)*dry; fn=fbm(x,z,24,3,.5f,147,cut)*.34f*dry; h+=(fbm(x,z,210,3,.5f,141,cut)*4.2f)*pl+fn;
  } else if(zn==2){ f amp=mnf(g,.95f),X=gx,Z=gz,dk=ss(-140,-20,h); if(m>0){ f k=m,wl=430; f lim[4]={.08f,.078f,.065f,.042f}; for(int i=0;i<4;i++){ f w=fade(wl,cut); if(w<=0) break; h+=gully(x,z,wl,&X,&Z,amp*wl*lim[i]*k*w*dk,211+i); wl*=.5f; } }
    // 一根根拔起来的石峰，海里也有
    f den=ss(-.05f,.45f,nz(x/5200,z/5200,221))*(1-ss(.30f,.62f,g))*dk; if(den>0){ d Xc=x/460,Zc=z/460; Xc+=nz(x/330,z/330,222)*.18f; Zc+=nz(x/330,z/330,223)*.18f; int I=(int)FL(Xc),J=(int)FL(Zc); f a=Xc-I,b=Zc-J,T=0; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ u q=hs(I+i,J+j,224); if(((q>>5)&255)>den*225) continue; f px=a-i-.2f-.6f*U1(q),pz=b-j-.2f-.6f*U2(q),r=.17f+.20f*(((q>>3)&255)/255.f),D=SQ(px*px+pz*pz)/r; f p=ss(1.12f,.42f,D)*(1-.22f*D)*(90+230*(((q>>11)&255)/255.f)); if(p>T) T=p; } if(T>0){ h+=T*fade(120,cut); rock=mxf(rock,ss(8,40,T)*.75f); h+=strat(h+nz(x/120,z/120,225)*20,31,.3f)*.5f*ss(8,60,T)*fade(40,cut); } }
    f st=SQ(X*X+Z*Z); rock=mxf(rock,ss(.92f,1.25f,st))*ss(-4,3,h); if(rock>0) h+=rdg(x,z,30,4,237,cut)*3.f*rock; fn=fbm(x,z,22,3,.5f,247,cut)*.34f*dry; h+=fbm(x,z,170,3,.5f,241,cut)*3.4f*dry*(1-m)+fn;
  } else if(zn==3){ f amp=mnf(g,.95f),X=gx,Z=gz; if(m>0){ f k=m*dry,wl=430; f lim[4]={.085f,.08f,.07f,.045f}; for(int i=0;i<4;i++){ f w=fade(wl,cut); if(w<=0) break; h+=gully(x,z,wl,&X,&Z,amp*wl*lim[i]*k*w,311+i); wl*=.5f; } }
    f st=SQ(X*X+Z*Z); rock=ss(.62f,.95f,st)*dry; f pl=(1-ss(.07f,.24f,g))*dry;
    // 台地
    f t=nz(x/3400,z/3400,331)+.45f*nz(x/900,z/900,332)+.16f*nz(x/240,z/240,333); f M=ss(.34f,.40f,t)*pl; f M2=ss(.50f,.545f,t)*pl; if(M>0){ f a=(M*58+M2*66)*fade(150,cut); h+=a; f e=M*(1-M)*4+M2*(1-M2)*4; rock=mxf(rock,cl(e*1.4f,0,1)); h+=strat(h+nz(x/160,z/160,334)*9,13,.24f)*.8f*cl(e,0,1)*fade(30,cut); }
    // 沙丘：一面缓一面陡，脊是弯的
    f sd=ss(-.18f,.22f,nz(x/7600,z/7600,341)-.9f*M)*pl; if(sd>0){ d wx=x+nz(x/420,z/420,342)*95,wz=z+nz(x/420,z/420,343)*95; f c=0; f p=(f)((wx*.86+wz*.5)/265.); p-=FF(p); c=p<.70f?ss(0,.70f,p):1-ss(.70f,1.f,p); f A=13+11*nz(x/900,z/900,344); h+=c*A*sd*fade(200,cut); d q=(wx*.60-wz*.8)/74.; f p2=(f)(q-FL(q)); h+=(p2<.72f?p2/.72f:(1-p2)/.28f)*3.1f*sd*fade(74,cut); h+=nz(x/3.1+nz(x/17,z/17,346)*1.6f,z/9.,345)*.05f*sd*fade(3.1f,cut); }
    if(rock>0){ h+=strat(h+nz(x/190,z/190,336)*22,19,.27f)*.55f*rock*fade(30,cut)*ss(-.25f,.2f,nz(x/600,z/600,335)); h+=rdg(x,z,24,4,337,cut)*2.2f*rock; } h+=fbm(x,z,60,3,.5f,347,cut)*.8f*(1-sd)*dry; fn=h-o->bh;
  } else { f amp=mnf(g,1.5f),X=gx,Z=gz,k=ss(.12f,.4f,g)*dry; f wl=700; f lim[5]={.12f,.11f,.10f,.09f,.07f}; if(k>0) for(int i=0;i<5;i++){ f w=fade(wl,cut); if(w<=0) break; h+=gully(x,z,wl,&X,&Z,amp*wl*lim[i]*k*w,411+i+zn*20); wl*=.5f; } f st=SQ(X*X+Z*Z); rock=ss(.55f,.95f,st)*dry; if(rock>0){ f per=zn==4?90:55; h+=strat(h+nz(x/420,z/420,431)*70+nz(x/130,z/130,432)*22,per,.26f)*.60f*rock*fade(per*1.4f,cut)*ss(-.35f,.15f,nz(x/900,z/900,433)); h+=rdg(x,z,60,5,437,cut)*(zn==5?9.f:5.f)*rock; } h+=fbm(x,z,120,4,.5f,441,cut)*3.f*dry; }
  if(h<rv) h=rv;                                    // 湖岸不许被沟壑切得比水面低
  // 城、村、寨子脚下的平地（河从里头穿过去，所以先平地、再挖河）
  hv=h-fn; f pav=0,ins=0; const int fz=zn>0&&zn<4;
  for(int i=0;i<pn_;i++){ const PO*p=po+pl[i]; if(p->t==20) continue; f X=(f)(x-p->x),Z=(f)(z-p->z),D=X*X+Z*Z,R=p->r; if(fz&&FW[p->t]>0&&D<SQR(R+FW[p->t]*1.25f)){ f e=SQ(D)+nz(x/95,z/95,601)*46,q=ss(R*.97f,R*1.09f,SQ(D))*ss(R+FW[p->t],R+FW[p->t]*.84f,e); if(q>fm){ fm=q; fa=p->a; } } if(D>R*R*2.89f) continue; D=SQ(D); f k=ss(R*1.02f,R*1.62f,D); if(p->t!=8||h>p->y) h=mx(p->y+(h-p->y)*p->s,h,k); if(p->t!=8||hv>p->y) hv=mx(p->y+(hv-p->y)*p->s,hv,k); if(PAV[p->t]>0&&D<PAV[p->t]) pav=1; { f q=ss(R*1.12f,R*.96f,D); if(q>ins) ins=q; } if(k<.6f) rock*=k; if(p->t<21&&TRD[p->t]>0){ f e=D+nz(x/15,z/15,87)*R*.16f; f w_=TRD[p->t]*ss(R*.98f,R*.62f,e); w_=ss(.18f,.80f,w_*(.62f+.75f*(nz(x/11,z/11,88)*.6f+.5f))); if(w_>trd) trd=w_; } }
  // 田：顺着地势一层层平出来，田埂隔开。ice 在这三洲当“是不是田”，veg 记种的什么
  if(fm>.02f&&zn!=0){ fm*=ss(.30f,.20f,g)*ss(1.2f,3.f,h-wat)*(1-lq)*ss(-.42f,-.20f,nz(x/210,z/210,602)); f kf=ss(.30f,.55f,fm); if(kf>0){ f G=9e9f; { f a=gx,b=gz; if(zn!=3){ f wl=zn==1?210:170,am=(zn==1?4.2f:3.4f)*(1-m)*dry; u sd=zn==1?141:241; f n0=fbm(x,z,wl,2,.5f,sd,1); a+=(fbm(x+7,z,wl,2,.5f,sd,1)-n0)*am/7; b+=(fbm(x,z+7,wl,2,.5f,sd,1)-n0)*am/7; } G=mxf(SQ(a*a+b*b),.010f); }
    f st=zn==1?1.3f:zn==2?1.2f:.85f,t=hv/st,L=FF(t),fr=t-L,tw=st/G; f c=cs(fa),s=sn(fa); f X=(f)(x*c-z*s),Z=(f)(x*s+z*c); f wv=nz(x/75,z/75,603)*10; f V=(Z+wv)/25.f; int J=(int)FF(V); f dv=V-J; dv=mnf(dv,1-dv)*25; f U_=(X+wv*.8f+(hs_u(J)%40))/43.f; int I=(int)FF(U_); f du=U_-I; du=mnf(du,1-du)*43; if(tw<17){ dv=99; J=0; } u q=hs(I,J*7+(int)L*131,604);
    f up=(1-fr)*tw,dn_=fr*tw,rw=mnf(1.9f,tw*.32f); f k=ss(rw,0,up),bw=mnf(1,tw/7),b=mxf(ss(2.1f*bw,.9f*bw,dn_),mxf(ss(1.5f,.5f,du),ss(1.5f,.5f,dv))); f y=(L+.5f+k)*st+.30f*b*(1-k); int ty; f r=(q&1023)/1024.f,kd=nz(x/900,z/900,605); if(zn==3) ty=r<.34f?2:r<.62f?3:r<.80f?5:1; else if(kd>.12f) ty=r<.52f?2:r<.70f?1:r<.80f?3:r<.92f?5:0; else if(kd<-.28f) ty=r<.40f?0:r<.80f?1:r<.90f?3:5; else ty=r<.48f?1:r<.66f?0:r<.78f?3:r<.92f?4:5; if(G>.17f&&zn==2&&r>.35f) ty=6;
    h=mx(h,y,kf*fade(26,cut)); rock*=1-kf; ice=mxf(.022f,kf*(1-ss(.06f,.62f,mxf(b,k)))); fty=ty; if(ty==0&&kf>.95f){ h-=.10f*(1-mxf(b,k)); pw=(L+.5f)*st+.13f; } } }
  // 水
  if(sn_){ f y,w,D=lined(x,z,0,&y,&w); if(D<150){ if(lq>0&&AB(y-ll)<9) y=mx(y,ll,lq); f R=26+w*.9f+cl(AB(h-y)*1.7f,0,120); f k=ss(0,R,D); f dep=.45f+.055f*w; if(D<0){ f q=1+D/(w*.5f); q=cl(q,0,1); h=y-dep*(1-q*q)-.15f; } else h=mx(y+.35f+cl(D,0,30)*.05f,h,k); if(D<3.5f+w*.04f&&y>wat) wat=y; if(D<26) rock*=ss(4,26,D); } }
  // 冰：北洲的水面全冻着，能走
  if(zn==0){ f far=0; if(h<wat){ int sea=wat==0; if(sea){ f q6=nz(x/6000,z/6000,71)*5200+nz(x/21000,z/21000,72)*7000; f e=mnf((f)(-z-99000.)+q6*.8f,mnf((f)((-z-(x<0?-x:x))*.7071)-9000+q6*1.3f,(f)(225500.-SQ((f)(x*x+z*z)))+q6*.55f)); far=ss(0,2600,e); if(far>0&&far<1){ d X=x/90,Z=z/90; int I=(int)FL(X),J=(int)FL(Z); f d1=9,d2=9; u id=0; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++){ u q=hs(I+i,J+j,73); f px=(f)(X-I)-i-U1(q),pz=(f)(Z-J)-j-U2(q),r=px*px+pz*pz; if(r<d1){ d2=d1; d1=r; id=q; } else if(r<d2) d2=r; } f gap=.10f+.55f*(1-far); far=(SQ(d2)-SQ(d1))>gap&&((id>>9)&255)<far*330?1:0; } } else far=1; if(far>0){ ice=ss(0,2.2f,wat-h); f rg=sea?rdg(x,z,130,3,75,cut)*1.5f:rdg(x,z,70,3,75,cut)*.10f; f rd=sea?ss(.55f,.95f,1-AB(nz(x/640,z/640,77))*2.4f)*(1.2f+1.4f*nz(x/14,z/14,78)):0; h=wat+.30f+(mxf(rg,0)*.35f+mxf(rd,0))*ss(.5f,9,wat-h); wat=NOW; rock*=1-ice; } } }
  // 路和龙骨道
  if(sn_){ f y,w,D=lined(x,z,2,&y,&w); if(D<55){ f k=ss(0,16+cl(AB(h-y)*.9f,0,34),D); f e=y+rdg(x,z,17,3,81,cut)*1.1f; if(e>h){ h=mx(e,h,k); rock=mxf(rock,(1-k)*.8f); if(h>wat&&k<.5f) ice=0; } } D=lined(x,z,1,&y,&w); if(D<44){ f k=ss(0,4+cl(AB(h-y)*1.15f,0,38),D); h=mx(y,h,k); path=(1-ss(-.7f,1.3f,D+nz(x/3.7,z/3.7,83)*.9f))*.8f; if(k<.5f) rock*=.3f; } }
  if(trd>.8f) trd=.8f; if(trd>path&&h>wat+.1f) path=trd; if(pav>0&&h>wat+.1f) path=1; if(sn_){ f y,w,D=lined(x,z,4,&y,&w); if(D<24){ f k=ss(0,3+cl(AB(h-y)*1.15f,0,18),D); h=mx(y,h,k); path=mxf(path,1-ss(-.25f,.15f,D)); if(k<.5f) rock*=.3f; } }
  if(fm>0){ if(path>.05f) { ice*=1-ss(.05f,.30f,path); if(path>.3f) fty=-1; } else if(pw>NOW&&ice>.6f&&h<pw&&h>pw-.6f&&wat<pw) wat=pw; }
  // 草木多密、雪盖多少
  { f v=0,w=0,dw=h-wat; if(dw<-.3f||ice>.5f&&zn==0) v=0; else if(zn==0){ v=ss(-.12f,.38f,nz(x/2300,z/2300,501)+.35f*nz(x/410,z/410,502)-.55f*ss(500,1500,h)+.25f*ss(420,60,h))*(1-ss(.35f,.75f,g)); w=1; } else if(zn==1){ v=ss(-.30f,.30f,nz(x/1900,z/1900,511)+.4f*nz(x/330,z/330,512)+.9f*ss(.08f,.35f,g)-.10f)*ss(3300,2300,h)*(1-ss(.85f,1.25f,g))*ss(.8f,5,dw); w=ss(2700,3300,h+nz(x/260,z/260,513)*260-g*180); } else if(zn==2){ v=ss(-.42f,.12f,nz(x/1700,z/1700,521)+.4f*nz(x/300,z/300,522)+.4f*ss(.05f,.3f,g))*(1-ss(1.1f,1.6f,g))*ss(1.5f,7,dw); w=ss(3300,3900,h-g*200); } else if(zn==3){ f oa=0; if(sn_){ f y,q,D=lined(x,z,0,&y,&q); oa=ss(330,30,D); } v=mxf(oa*.8f,ss(24,3,dw)*(wat>0?.9f:0)); v*=1-ss(.2f,.5f,g); w=ss(3500,4200,h); } else { v=zn==4?ss(-.2f,.3f,nz(x/1500,z/1500,541))*ss(2,10,dw)*ss(2600,1500,h)*(1-ss(.35f,.8f,g))*.7f:0; w=zn==5?ss(2600,4200,h):ss(5200,7000,h)*(1-ss(9000,12000,h)); } v*=(1-path)*(1-ins*(zn==0?.55f:.82f)); if(rock>0) v*=1-rock*.85f; o->veg=cl(v,0,1); o->snow=cl(w,0,1); }
  o->fld=fty>=0; if(fty>=0&&ice>.004f) o->veg=(fty+.5f)/8.f;
  o->h=h; o->wat=wat; o->rock=cl(rock,0,1); o->path=cl(path,0,1); o->ice=cl(ice,0,1); }
// ---------- 给外面用 ----------
static SF Q_; static f O_[16];
EX f* at(d x,d z,f cut){ surf(x,z,cut,&Q_); O_[0]=Q_.h; O_[1]=Q_.wat; O_[2]=Q_.rock; O_[3]=Q_.path; O_[4]=Q_.ice; O_[5]=Q_.bh; O_[6]=Q_.g; O_[7]=Q_.zn; O_[8]=Q_.veg; O_[9]=Q_.snow; return O_; }
EX void grid(d x0,d z0,d st,int nx,int ny,f cut,f*H){ SF s; for(int j=0;j<ny;j++) for(int i=0;i<nx;i++){ surf(x0+i*st,z0+j*st,cut,&s); H[j*nx+i]=s.h; } }
#ifndef __wasm__
EX void gridA(d x0,d z0,d st,int nx,int ny,f cut,f*o){ SF s; for(int j=0;j<ny;j++) for(int i=0;i<nx;i++,o+=8){ surf(x0+i*st,z0+j*st,cut,&s); o[0]=s.h; o[1]=s.wat; o[2]=s.rock; o[3]=s.path; o[4]=s.ice; o[5]=s.veg; o[6]=s.fld; o[7]=s.snow; } }
#endif
// 一块地：N=32 格，HT[33*33*2]=(自己的高,上一级的高)，NM[65*65*4]=(法线x,法线z,岩,路/冰/水)，o[0..1]=最低最高
#define CN 32
#define CM 64
static f T1[(CM+3)*(CM+3)],TA[(CM+3)*(CM+3)][6]; static f HT[33*33*2]; static b8 NM[65*65*8]; static f MM[4];
static f SCB[900*8];
EX void* buf(int k){ return k==0?(void*)HT:k==1?(void*)NM:k==2?(void*)MM:(void*)SCB; }
EX void chunk(d x0,d z0,f S){ d st=S/CM; f cut=(f)(2*st); prep(x0-st*2,z0-st*2,x0+S+st*2,z0+S+st*2); SF s; f lo=1e9f,hi=-1e9f; int W=CM+3; for(int j=0;j<W;j++) for(int i=0;i<W;i++){ surf(x0+(i-1)*st,z0+(j-1)*st,cut,&s); f y=s.h; int q=j*W+i; f dp=0; if(s.wat>y){ dp=s.wat-y; y=s.wat; } T1[q]=y; TA[q][0]=s.rock; TA[q][1]=s.path; TA[q][2]=s.ice; TA[q][3]=dp; TA[q][4]=s.veg; TA[q][5]=s.snow; }
  for(int j=0;j<=CM;j++) for(int i=0;i<=CM;i++){ int q=(j+1)*W+i+1; f nx=(T1[q-1]-T1[q+1])/(f)(2*st),nz_=(T1[q-W]-T1[q+W])/(f)(2*st),l=1/SQ(nx*nx+nz_*nz_+1); b8*p=NM+(j*65+i)*4,*r=p+65*65*4; f a=nx*l,b=nz_*l; a=a<0?-SQ(-a):SQ(a); b=b<0?-SQ(-b):SQ(b); p[0]=(b8)(a*127.f+128.5f); p[1]=(b8)(b*127.f+128.5f); p[2]=(b8)(TA[q][0]*255); p[3]=(b8)(mnf(1,SQ(TA[q][3]/40.f))*255); r[0]=(b8)(TA[q][1]*255); r[1]=(b8)(TA[q][2]*255); r[2]=(b8)(TA[q][4]*255); r[3]=(b8)(TA[q][5]*255); }
  for(int j=0;j<=CN;j++) for(int i=0;i<=CN;i++){ int q=(j*2+1)*W+i*2+1; f y,z_; d X=x0+i*st*2,Z=z0+j*st*2; surf(X,Z,cut*2,&s); y=s.wat>s.h?s.wat:s.h; z_=y; if(!(i&1)&&!(j&1)){ surf(X,Z,cut*4,&s); z_=s.wat>s.h?s.wat:s.h; } HT[(j*33+i)*2]=y; HT[(j*33+i)*2+1]=z_; if(y<lo) lo=y; if(y>hi) hi=y; if(z_<lo) lo=z_; if(z_>hi) hi=z_; } MM[0]=lo; MM[1]=hi; }

// ---------- 撒东西：六十四米见方里长哪些树、草丛、石头 ----------
// 0 云杉 1 冷杉 2 白桦 3 枯树 4 雪里的灌木 5 大树 6 松 7 竹 8 柳 9 桃 10 银杏 11 灌木 12 蕨 13 枫 14 棕榈 15 胡杨 16 红柳 17 枯胡杨 18 金树 19 芦苇 20 大石 21 碎石 22 立石 23 砂岩 24 小叶树 25 云杉乙 26 大树乙 27 松乙 28 桃花树乙
#define TP 6.2831853f
static f kindof(d x,d z){ return .5f+.5f*sn((f)(x/1700.)/TP+1.7f/TP*sn((f)(z/2300.)/TP))*sn((f)(z/1500.)/TP+1.3f/TP*sn((f)(x/1900.)/TP)); }
static int scn; static inline void put(d x0,d z0,d x,d z,const SF*s,f sc,u h,int k){ if(scn>=900) return; f*o=SCB+scn*8; o[0]=(f)(x-x0); o[1]=s->h; o[2]=(f)(z-z0); o[3]=sc; o[4]=((h>>9)&1023)*(TP/1024.f); o[5]=(f)k; o[6]=(f)((h>>19)&255)+cl(s->snow,0,.99f); o[7]=k>=20&&k<=23?s->g:s->veg; scn++; }
EX int scat(d x0,d z0,f S){ scn=0; prep(x0-2,z0-2,x0+S+2,z0+S+2); SF s; const f st=16.f/3; int I0=(int)FL(x0/st+.5),J0=(int)FL(z0/st+.5),n=(int)(S/st+.5f);
  for(int j=0;j<n;j++) for(int i=0;i<n;i++){ u h=hs(I0+i,J0+j,701),h2=hs(I0+i,J0+j,702); d x=(I0+i+.12f+.76f*U1(h))*st,z=(J0+j+.12f+.76f*U2(h))*st; f r=U1(h2),q=U2(h2); surf(x,z,2,&s); f dw=s.h-s.wat; if(s.path>.05f||s.rock>.55f||s.g>1.05f||s.h<-2||s.fld) continue; int in=0; for(int a=0;a<pn_;a++){ const PO*p=po+pl[a]; f X=(f)(x-p->x),Z=(f)(z-p->z); if(p->r>0&&X*X+Z*Z<p->r*p->r*1.1f) in=1; } if(in) continue; f v=s.veg; f sc=.72f+.56f*q; int k=-1; f sh=(s.rock>.25f?.5f:1);
    if(s.zn==0){ if(s.ice>.4f&&s.wat==NOW&&s.bh<1) continue; f gl=ss(-.06f,.16f,nz(x/46,z/46,717)+.35f*nz(x/140,z/140,718)+.02f); f p=ss(.30f,.70f,v)*(.05f+.50f*gl)+ss(.08f,.30f,v)*.045f; if(r>p*sh) continue; f b=nz(x/230,z/230,711)+.5f*nz(x/60,z/60,712); f t=((h2>>5)&255)/255.f; if(b>.42f&&s.h<900) k=t<.8f?2:0; else if(v<.32f) k=t<.4f?3:t<.7f?1:0; else k=t<.44f?0:t<.80f?25:t<.93f?1:t<.97f?3:2; if(k==1) sc*=.9f; }
    else if(s.zn==1){ f kd=kindof(x,z); f p=ss(.36f,.80f,v); f t=((h2>>5)&255)/255.f; if(dw<5.5f&&s.wat>-2000&&dw>.35f){ f e=ss(5.5f,2,dw); if(r<e*.16f) k=8; else if(r<e*.22f) k=9; if(k>=0){ put(x0,z0,x,z,&s,sc,h^h2,k); continue; } } if(s.h>1500){ if(r<p*.62f) k=t<.5f?6:t<.8f?27:0; } else if(kd>.72f+.05f*nz(x/70,z/70,713)&&s.h<900){ if(r<p*.88f) k=7; } else { f b=nz(x/300,z/300,714); if(r<p*.44f) k=b>.35f?(t<.7f?6:27):t<.36f?5:t<.62f?26:t<.88f?24:t<.94f?10:13; } if(k<0&&v>.10f&&v<.55f&&q>.965f) k=t<.5f?24:t<.75f?5:9; if(k==7) sc=.8f+.35f*q; }
    else if(s.zn==2){ f kd=kindof(x,z); f p=ss(.32f,.78f,v); f t=((h2>>5)&255)/255.f; if(s.wat==0&&s.h<7&&s.h>1.6f&&s.g<.35f){ if(r<.10f+.10f*nz(x/80,z/80,715)) k=14; } else if(kd>.60f+.05f*nz(x/70,z/70,713)){ if(r<p*.60f) k=t<.62f?28:t<.92f?9:24; } else { f b=nz(x/260,z/260,714); if(r<p*.52f) k=b>.25f?(t<.6f?6:27):b<-.38f?7:t<.40f?13:t<.70f?26:24; } if(k<0&&v>.10f&&q>.975f) k=t<.6f?28:6; }
    else if(s.zn==3){ f p=ss(.25f,.70f,v); f t=((h2>>5)&255)/255.f; if(r<p*.34f) k=t<.72f?15:t<.92f?14:16; else if(s.ice<.3f&&s.g<.3f&&r<.0035f) k=17; if(k==17) sc*=.8f; }
    else if(s.zn==4){ f p=ss(.2f,.6f,v); if(r<p*.36f) k=18; sc*=1.25f; }
    if(k>=0) put(x0,z0,x,z,&s,sc,h^h2,k); }
  // 矮的：灌木、蕨、芦苇、石头
  const f s4=4; I0=(int)FL(x0/s4+.5); J0=(int)FL(z0/s4+.5); n=(int)(S/s4+.5f); for(int j=0;j<n;j++) for(int i=0;i<n;i++){ u h=hs(I0+i,J0+j,721),h2=hs(I0+i,J0+j,722); f r=U1(h2),q=U2(h2); if(r>.55f) continue; d x=(I0+i+U1(h))*s4,z=(J0+j+U2(h))*s4; surf(x,z,2,&s); if(s.path>.05f||s.g>1.6f) continue; int in=0; for(int a=0;a<pn_;a++){ const PO*p=po+pl[a]; f X=(f)(x-p->x),Z=(f)(z-p->z); if(p->r>0&&X*X+Z*Z<p->r*p->r*1.1f) in=1; } if(in) continue; f dw=s.h-s.wat,t=((h2>>5)&255)/255.f,v=s.veg; int k=-1; f sc=.7f+.6f*q; if(s.h<-1.5f) continue;
    // 石头：山坡下、岩石边上、河滩
    f rk=ss(.05f,.40f,s.rock)*(1-ss(.75f,1.f,s.rock))*.10f+ss(.42f,.70f,s.g)*.035f+(dw<3&&s.wat>-2000?.03f:0)+.0022f; if(s.zn>=4) rk*=.6f; if(s.ice>.4f&&s.zn==0) rk=0; if(r<rk){ f big=q*q*q; if(s.zn==3) k=23; else k=big>.55f?20:big>.40f&&s.zn!=1?22:21; sc=k==21?.6f+.9f*q:.55f+2.1f*big; put(x0,z0,x,z,&s,sc,h^h2,k); continue; }
    if(s.zn==0&&s.ice>.25f) continue; if(dw>-.55f&&dw<.45f&&s.wat>-2000&&s.zn!=0&&s.wat>.5f){ if(nz(x/23,z/23,731)>-.05f&&r<.42f) k=19; } else if(dw<.2f) continue;
    else if(s.zn==0){ if(r<ss(.12f,.5f,v)*.05f+.004f) k=4; } else if(s.zn==3){ if(r<ss(.10f,.4f,v)*.10f+.0035f*(1-s.ice)) k=16; } else if(s.zn==1||s.zn==2){ f e=ss(.20f,.45f,v)*(1-ss(.55f,.9f,v)*.5f); if(r<e*.13f) k=11; else if(r<e*.13f+ss(.5f,.85f,v)*.22f) k=12; } else if(s.zn==4){ if(r<v*.06f) k=11; }
    if(k>=0&&s.rock<.7f) put(x0,z0,x,z,&s,sc,h^h2,k); }
  return scn; }
