// 有向距离场雕刻：求值、噪声、贴图烘焙。编译：gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { int type, op, mat, pad; float k; float m[12]; float p[12]; } Prim;
static inline float len3(float x,float y,float z){return sqrtf(x*x+y*y+z*z);}
static inline float cl(float v,float a,float b){return v<a?a:v>b?b:v;}
// 二次贝塞尔上离 (x,y,z) 最近的参数；起点原点，控制点 b，终点 (0,h,0)
static float bezt(double x,double y,double z,double bx,double by,double bz,double h){
  double ux=-2*bx,uy=h-2*by,uz=-2*bz,bb=ux*ux+uy*uy+uz*uz; if(bb<1e-4*h*h){ double t=y/h; return t<0?0:t>1?1:t; }
  double kk=1/bb,kx=kk*(bx*ux+by*uy+bz*uz),ky=kk*(2*(bx*bx+by*by+bz*bz)-(x*ux+y*uy+z*uz))/3,kz=-kk*(x*bx+y*by+z*bz); double p=ky-kx*kx,q=kx*(2*kx*kx-3*ky)+kz,H=q*q+4*p*p*p;
  if(H>=0){ double s=sqrt(H),t=cbrt((s-q)*.5)+cbrt((-s-q)*.5)-kx; return t<0?0:t>1?1:t; }
  double s=sqrt(-p),c=q/(p*s*2); c=c<-1?-1:c>1?1:c; double v=acos(c)/3,m=cos(v),n=sin(v)*1.7320508075688772,best=1e9,T=0; for(int i=0;i<2;i++){ double t=(i?-n-m:m+m)*s-kx; t=t<0?0:t>1?1:t; double a=(2*bx+ux*t)*t-x,b=(2*by+uy*t)*t-y,d=(2*bz+uz*t)*t-z,e=a*a+b*b+d*d; if(e<best){best=e;T=t;} } return T; }
static float dist(const Prim*q,float X,float Y,float Z){
  const float*m=q->m,*p=q->p; float x=m[0]*X+m[1]*Y+m[2]*Z+m[3],y=m[4]*X+m[5]*Y+m[6]*Z+m[7],z=m[8]*X+m[9]*Y+m[10]*Z+m[11];
  switch(q->type){
    case 0:{ // 椭球
      float a=x/p[0],b=y/p[1],c=z/p[2],k0=sqrtf(a*a+b*b+c*c); float d=a/p[0],e=b/p[1],f=c/p[2],k1=sqrtf(d*d+e*e+f*f); if(k1<1e-6f)return -fminf(p[0],fminf(p[1],p[2])); d=k0*(k0-1.f)/k1; if(p[11]>0){ float l=len3(x-p[8],y-p[9],z-p[10])-p[11]; if(l>0)d=fabsf(d)+l; } return d; }   // p8..11：只在这个球里算数，绕布条时不碰到别的肢体
    case 1:{ // 圆台胶囊，沿 y
      float r1=p[0],r2=p[1],h=p[2],qx=sqrtf(x*x+z*z*p[3]); float b=(r1-r2)/h,a=sqrtf(fmaxf(1e-6f,1.f-b*b)),k=qx*-b+y*a; if(k<0)return sqrtf(qx*qx+y*y)-r1; if(k>a*h)return sqrtf(qx*qx+(y-h)*(y-h))-r2; return qx*a+y*b-r1; }
    case 2:{ // 圆角盒
      float a=fabsf(x)-p[0]+p[3],b=fabsf(y)-p[1]+p[3],c=fabsf(z)-p[2]+p[3]; return len3(fmaxf(a,0),fmaxf(b,0),fmaxf(c,0))+fminf(fmaxf(a,fmaxf(b,c)),0)-p[3]; }
    case 3:{ // 圆环，躺在 xz 平面，p2 为竖向拉伸
      float a=sqrtf(x*x+z*z*p[3])-p[0],b=y/p[2]; return sqrtf(a*a+b*b)-p[1]; }
    case 4:{ // 圆台，沿 y，半高 p2，圆角 p3
      float r1=p[0]-p[3],r2=p[1]-p[3],h=p[2]-p[3],qx=sqrtf(x*x+z*z*p[4]); float k1x=r2,k1y=h,k2x=r2-r1,k2y=2*h; float cax=qx-fminf(qx,y<0?r1:r2),cay=fabsf(y)-h; float t=cl(((k1x-qx)*k2x+(k1y-y)*k2y)/(k2x*k2x+k2y*k2y),0,1); float cbx=qx-k1x+k2x*t,cby=y-k1y+k2y*t; float s=(cbx<0&&cay<0)?-1.f:1.f; return s*sqrtf(fminf(cax*cax+cay*cay,cbx*cbx+cby*cby))-p[3]; }
    case 5: return p[0]*x+p[1]*y+p[2]*z-p[3];
    case 6:{ // 褶皱椭圆柱（布）：沿 y，半径 p0(下) p1(上)，半高 p2，褶数 p3，褶深 p4，扭 p5，zs p6，壁厚 p7(0 为实心)
      float t=cl(y/(2*p[2])+.5f,0,1),r=p[0]+(p[1]-p[0])*t,zz=z/p[6],qx=sqrtf(x*x+zz*zz),a=atan2f(x,zz); float w=sinf(a*p[3]+p[5]*y*3.f+sinf(a*3.f)*1.3f); float dp=p[4]*(1.f-t*.75f)*(w*.6f+.4f*sinf(a*p[3]*2.3f+1.7f+y*2.f)); float d=(qx-r-dp)*.8f,e=fabsf(y)-p[2]; if(p[7]>0)d=fabsf(d)-p[7]; return fminf(fmaxf(d,e),0)+len3(fmaxf(d,0),fmaxf(e,0),0); }
    case 7:{ // 肌肉：沿二次曲线的纺锤，p0 长 p1 起端 p2 肚 p3 末端半径 p4 法向(z)压扁 p5 肚子位置，控制点 p8..10，p11 端头尖不尖
      float zs=p[4],zz=z/zs,t=bezt(x,y,zz,p[8],p[9],p[10]/zs,p[0]),u=1-t,cx=2*u*t*p[8],cy=2*u*t*p[9]+t*t*p[0],cz=2*u*t*p[10]/zs,dx=x-cx,dy=y-cy,dz=zz-cz; float v=t<p[5]?t/p[5]:(1-t)/(1-p[5]); v=v*(2-v); float r=(t<p[5]?p[1]:p[3]); r+=(p[2]-r)*v; float Q=sqrtf(dx*dx+dy*dy+dz*dz),k1=sqrtf(dx*dx+dy*dy+dz*dz/(zs*zs)); if(k1<1e-6f)return -r*zs; return (Q-r)*Q/k1; }
  }
  return 1e9f; }
static float pn(float x,float y,float z);
static float rough(float x,float y,float z){ return pn(x*1.7f,y*1.7f,z*1.7f)+.55f*pn(x*4.1f+3,y*4.1f,z*4.1f)+.3f*fabsf(pn(x*9.3f,y*9.3f+5,z*9.3f))+.12f*pn(x*21,y*21,z*21); }
static inline float dn(const Prim*q,float x,float y,float z){ float d=dist(q,x,y,z); if(q->pad){ float a=q->pad*.001f; if(d<a*2&&d>-a*2)d+=a*rough(x,y,z); } return d; }
static inline void apply(const Prim*q,float b,float*d,int*mat){ float a=*d,k=q->k;
  switch(q->op){
    case 0:{ float h=k>0?fmaxf(k-fabsf(a-b),0)/k:0; if(b<a&&q->mat>=0)*mat=q->mat; *d=fminf(a,b)-h*h*k*.25f; break; }
    case 1:{ float c=-b,h=k>0?fmaxf(k-fabsf(a-c),0)/k:0; if(c>a&&q->mat>=0)*mat=q->mat; *d=fmaxf(a,c)+h*h*k*.25f; break; }
    case 2:{ float h=k>0?fmaxf(k-fabsf(a-b),0)/k:0; if(b>a&&q->mat>=0)*mat=q->mat; *d=fmaxf(a,b)+h*h*k*.25f; break; }
    case 3: if(b<0&&q->mat>=0)*mat=q->mat; break;                              // 只改材质
    case 4:{ float c=q->p[7]-fabsf(b); float e=fminf(c,a+q->p[6]); float h=k>0?fmaxf(k-fabsf(a-e),0)/k:0; if(e>a-.001f&&q->mat>=0)*mat=q->mat; *d=fmaxf(a,e)+h*h*k*.25f; break; }   // 沿原型表面刻一道槽，深 p6 宽 p7
    case 5:{ float c=fmaxf(fabsf(b)-q->p[7],a-q->p[6]); float h=k>0?fmaxf(k-fabsf(a-c),0)/k:0; if(c<a&&q->mat>=0)*mat=q->mat; *d=fminf(a,c)-h*h*k*.25f; break; }   // 沿原型表面起一道棱
    case 6:{ float c=fmaxf(b,a-q->p[6]); if(c<a){ if(q->mat>=0)*mat=q->mat; } float h=k>0?fmaxf(k-fabsf(a-c),0)/k:0; *d=fminf(a,c)-h*h*k*.25f; break; }   // 原型范围内整体鼓起 p6
  } }
static float evalp(const Prim*P,const int*ix,int n,float x,float y,float z,int*mat){ float d=1e6f; int m=0; for(int i=0;i<n;i++){ const Prim*q=P+ix[i]; apply(q,dn(q,x,y,z),&d,&m); } if(mat)*mat=m; return d; }
static int cull(const Prim*P,int n,float x,float y,float z,float r,int*ix){ int c=0; for(int i=0;i<n;i++){ const Prim*q=P+i; if(q->type==5||q->op==2){ix[c++]=i;continue;} float d=dist(q,x,y,z); if(d<r*1.35f+q->k+.01f+q->pad*.002f+(q->op>=4?q->p[7]:0))ix[c++]=i; } return c; }
void grid(const Prim*P,int n,const float*o,float s,int nx,int ny,int nz,float*out){ const int B=8;
  #pragma omp parallel for collapse(2) schedule(dynamic,2)
  for(int bi=0;bi<nx;bi+=B)for(int bj=0;bj<ny;bj+=B){ int*ix=malloc(sizeof(int)*(n+1)); for(int bk=0;bk<nz;bk+=B){ float r=s*B*.87f,cx=o[0]+s*(bi+B*.5f),cy=o[1]+s*(bj+B*.5f),cz=o[2]+s*(bk+B*.5f); int c=cull(P,n,cx,cy,cz,r,ix);
    int add=0; for(int i=0;i<c;i++)if(P[ix[i]].op==0)add=1;
    for(int i=bi;i<bi+B&&i<nx;i++)for(int j=bj;j<bj+B&&j<ny;j++)for(int k=bk;k<bk+B&&k<nz;k++) out[((size_t)i*ny+j)*nz+k]=add?fminf(evalp(P,ix,c,o[0]+s*i,o[1]+s*j,o[2]+s*k,0),r):r; } free(ix); } }
void points(const Prim*P,int n,const float*p,long N,float*d,int*mat){
  #pragma omp parallel
  { int*all=malloc(sizeof(int)*n); for(int i=0;i<n;i++)all[i]=i;
  #pragma omp for schedule(static,4096)
  for(long i=0;i<N;i++){ int m; float v=evalp(P,all,n,p[i*3],p[i*3+1],p[i*3+2],&m); if(d)d[i]=v; if(mat)mat[i]=m; } free(all);} }
/* ---- 噪声 ---- */
static inline uint32_t hsh(int x,int y,int z){ uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u+(uint32_t)z*2147483647u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static inline float gr(int x,int y,int z,float a,float b,float c){ uint32_t h=hsh(x,y,z)&15; float u=h<8?a:b,v=h<4?b:(h==12||h==14)?a:c; return ((h&1)?-u:u)+((h&2)?-v:v); }
static inline float fd(float t){return t*t*t*(t*(t*6-15)+10);}
static float pn(float x,float y,float z){ int X=floorf(x),Y=floorf(y),Z=floorf(z); x-=X;y-=Y;z-=Z; float u=fd(x),v=fd(y),w=fd(z);
  #define G(i,j,k) gr(X+i,Y+j,Z+k,x-i,y-j,z-k)
  float a=G(0,0,0)+u*(G(1,0,0)-G(0,0,0)),b=G(0,1,0)+u*(G(1,1,0)-G(0,1,0)),c=G(0,0,1)+u*(G(1,0,1)-G(0,0,1)),d=G(0,1,1)+u*(G(1,1,1)-G(0,1,1)); a+=v*(b-a); c+=v*(d-c); return a+w*(c-a); }
void fbm(const float*p,long N,float f,int oct,float gain,float*o){
  #pragma omp parallel for schedule(static,4096)
  for(long i=0;i<N;i++){ float x=p[i*3]*f,y=p[i*3+1]*f,z=p[i*3+2]*f,a=1,s=0; for(int k=0;k<oct;k++){ s+=a*pn(x,y,z); a*=gain; x=x*2.03f+17.1f; y=y*2.03f-5.3f; z=z*2.03f+9.7f; } o[i]=s; } }
void worley(const float*p,long N,float f,float*f1,float*f2,float*id){
  #pragma omp parallel for schedule(static,4096)
  for(long i=0;i<N;i++){ float x=p[i*3]*f,y=p[i*3+1]*f,z=p[i*3+2]*f; int X=floorf(x),Y=floorf(y),Z=floorf(z); float a=9,b=9,c=0; for(int dx=-1;dx<2;dx++)for(int dy=-1;dy<2;dy++)for(int dz=-1;dz<2;dz++){ uint32_t h=hsh(X+dx,Y+dy,Z+dz); float qx=X+dx+(h&1023)/1023.f-x,qy=Y+dy+((h>>10)&1023)/1023.f-y,qz=Z+dz+((h>>20)&1023)/1023.f-z,d=qx*qx+qy*qy+qz*qz; if(d<a){b=a;a=d;c=(h*2654435761u>>16&65535)/65535.f;}else if(d<b)b=d; } f1[i]=sqrtf(a); if(f2)f2[i]=sqrtf(b); if(id)id[i]=c; } }
/* ---- 烘焙：把低模的每个纹素投到距离场表面，取法线、遮蔽、曲率、材质 ---- */
typedef struct { const Prim*P; int n; float dsp,df; int doct; } Fld;
static float F(const Fld*f,const int*ix,int c,float x,float y,float z){ float d=evalp(f->P,ix,c,x,y,z,0); if(f->dsp!=0){ float a=1,s=0,X=x*f->df,Y=y*f->df,Z=z*f->df; for(int k=0;k<f->doct;k++){ s+=a*pn(X,Y,Z); a*=.5f; X=X*2.03f+17.1f; Y=Y*2.03f-5.3f; Z=Z*2.03f+9.7f; } d-=s*f->dsp; } return d; }
void bake(const Prim*P,int n,const float*V,const float*Nv,const float*UV,const int*T,int nt,int res,float dsp,float df,int doct,float reach,float eps,float aor,float*pos,float*nw,float*nts,float*ao,float*cv,int*mat,int*part,int pid,uint8_t*hit){
  Fld f={P,n,dsp,df,doct};
  #pragma omp parallel
  { int*ix=malloc(sizeof(int)*(n+1));
  #pragma omp for schedule(dynamic,32)
  for(int t=0;t<nt;t++){ const int*q=T+t*3; const float*a=V+q[0]*3,*b=V+q[1]*3,*c=V+q[2]*3,*na=Nv+q[0]*3,*nb=Nv+q[1]*3,*nc=Nv+q[2]*3,*ua=UV+q[0]*2,*ub=UV+q[1]*2,*uc=UV+q[2]*2;
    float x0=ua[0]*res,y0=ua[1]*res,x1=ub[0]*res,y1=ub[1]*res,x2=uc[0]*res,y2=uc[1]*res,ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(ar)<1e-9f)continue;
    float e1[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]},e2[3]={c[0]-a[0],c[1]-a[1],c[2]-a[2]},su=ub[0]-ua[0],sv=ub[1]-ua[1],tu=uc[0]-ua[0],tv=uc[1]-ua[1];
    float mx=(a[0]+b[0]+c[0])/3,my=(a[1]+b[1]+c[1])/3,mz=(a[2]+b[2]+c[2])/3,rr=0; for(int k=0;k<3;k++){ const float*w=k==0?a:k==1?b:c; float l=len3(w[0]-mx,w[1]-my,w[2]-mz); if(l>rr)rr=l; } int cn=cull(P,n,mx,my,mz,rr+reach+aor+.02f,ix);
    int X0=floorf(fminf(x0,fminf(x1,x2)))-1,X1=ceilf(fmaxf(x0,fmaxf(x1,x2)))+1,Y0=floorf(fminf(y0,fminf(y1,y2)))-1,Y1=ceilf(fmaxf(y0,fmaxf(y1,y2)))+1; if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>res-1)X1=res-1;if(Y1>res-1)Y1=res-1;
    for(int Y=Y0;Y<=Y1;Y++)for(int X=X0;X<=X1;X++){ float px=X+.5f,py=Y+.5f,w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/ar,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/ar,w0=1-w1-w2; float mn=fminf(w0,fminf(w1,w2)); int in=mn>=-1e-4f; if(!in){ // 外扩半个多像素，免得接缝漏底
        float m2=-mn*fabsf(ar)/fmaxf(1e-6f,fmaxf(hypotf(x1-x0,y1-y0),fmaxf(hypotf(x2-x1,y2-y1),hypotf(x0-x2,y0-y2)))); if(m2>.9f)continue; }
      size_t o=(size_t)Y*res+X; if(hit[o]==2||(hit[o]&&!in))continue; float p[3],N[3]; for(int k=0;k<3;k++){ p[k]=w0*a[k]+w1*b[k]+w2*c[k]; N[k]=w0*na[k]+w1*nb[k]+w2*nc[k]; } float l=len3(N[0],N[1],N[2]); N[0]/=l;N[1]/=l;N[2]/=l;
      float s=0; for(int k=0;k<7;k++){ float d=F(&f,ix,cn,p[0]+N[0]*s,p[1]+N[1]*s,p[2]+N[2]*s); s-=d*.85f; s=cl(s,-reach,reach); if(fabsf(d)<eps*.1f)break; } p[0]+=N[0]*s;p[1]+=N[1]*s;p[2]+=N[2]*s;
      float g[3],h=eps,cc=F(&f,ix,cn,p[0],p[1],p[2]),lap=0; for(int k=0;k<3;k++){ float u[3]={p[0],p[1],p[2]},v[3]={p[0],p[1],p[2]}; u[k]+=h; v[k]-=h; float A=F(&f,ix,cn,u[0],u[1],u[2]),Bv=F(&f,ix,cn,v[0],v[1],v[2]); g[k]=A-Bv; } l=len3(g[0],g[1],g[2])+1e-12f; g[0]/=l;g[1]/=l;g[2]/=l; if(g[0]*N[0]+g[1]*N[1]+g[2]*N[2]<-.1f){g[0]=N[0];g[1]=N[1];g[2]=N[2];}
      { float H=aor*.12f; for(int k=0;k<3;k++){ float u[3]={p[0],p[1],p[2]},v[3]={p[0],p[1],p[2]}; u[k]+=H; v[k]-=H; lap+=F(&f,ix,cn,u[0],u[1],u[2])+F(&f,ix,cn,v[0],v[1],v[2])-2*cc; } lap/=H; }
      float oc=0,wt=1,ws=0; for(int k=1;k<=6;k++){ float hh=aor*k*k/36.f,d=F(&f,ix,cn,p[0]+g[0]*hh,p[1]+g[1]*hh,p[2]+g[2]*hh); oc+=wt*cl((hh-d)/hh,0,1); ws+=wt; wt*=.92f; }
      float T3[3],B3[3],q1p[3],q0p[3]; q1p[0]=e2[1]*N[2]-e2[2]*N[1];q1p[1]=e2[2]*N[0]-e2[0]*N[2];q1p[2]=e2[0]*N[1]-e2[1]*N[0]; q0p[0]=N[1]*e1[2]-N[2]*e1[1];q0p[1]=N[2]*e1[0]-N[0]*e1[2];q0p[2]=N[0]*e1[1]-N[1]*e1[0];
      for(int k=0;k<3;k++){ T3[k]=q1p[k]*su+q0p[k]*tu; B3[k]=q1p[k]*sv+q0p[k]*tv; } float dt=fmaxf(T3[0]*T3[0]+T3[1]*T3[1]+T3[2]*T3[2],B3[0]*B3[0]+B3[1]*B3[1]+B3[2]*B3[2]),sc=dt>0?1/sqrtf(dt):0; for(int k=0;k<3;k++){T3[k]*=sc;B3[k]*=sc;}
      float c1[3]={B3[1]*N[2]-B3[2]*N[1],B3[2]*N[0]-B3[0]*N[2],B3[0]*N[1]-B3[1]*N[0]},det=T3[0]*c1[0]+T3[1]*c1[1]+T3[2]*c1[2]; float r[3]={0,0,1}; if(fabsf(det)>1e-8f){ r[0]=(g[0]*c1[0]+g[1]*c1[1]+g[2]*c1[2])/det; float c2[3]={N[1]*T3[2]-N[2]*T3[1],N[2]*T3[0]-N[0]*T3[2],N[0]*T3[1]-N[1]*T3[0]},c3[3]={T3[1]*B3[2]-T3[2]*B3[1],T3[2]*B3[0]-T3[0]*B3[2],T3[0]*B3[1]-T3[1]*B3[0]}; r[1]=(g[0]*c2[0]+g[1]*c2[1]+g[2]*c2[2])/det; r[2]=(g[0]*c3[0]+g[1]*c3[1]+g[2]*c3[2])/det; if(r[2]<.12f)r[2]=.12f; l=len3(r[0],r[1],r[2]); r[0]/=l;r[1]/=l;r[2]/=l; }
      int mm; evalp(P,ix,cn,p[0]-g[0]*eps*.3f,p[1]-g[1]*eps*.3f,p[2]-g[2]*eps*.3f,&mm); for(int k=0;k<3;k++){pos[o*3+k]=p[k];nw[o*3+k]=g[k];nts[o*3+k]=r[k];} ao[o]=1-oc/ws; cv[o]=lap; mat[o]=mm; part[o]=pid; hit[o]=in?2:1; } } free(ix);} }
/* 世界法线转切线空间，和 three.js 的导数切线一致 */
void tang(const float*V,const float*Nv,const float*UV,const int*T,int nt,int res,const float*nw,const uint8_t*own,int id,float*nts){
  #pragma omp parallel for schedule(dynamic,64)
  for(int t=0;t<nt;t++){ const int*q=T+t*3; const float*a=V+q[0]*3,*b=V+q[1]*3,*c=V+q[2]*3,*na=Nv+q[0]*3,*nb=Nv+q[1]*3,*nc=Nv+q[2]*3,*ua=UV+q[0]*2,*ub=UV+q[1]*2,*uc=UV+q[2]*2; float x0=ua[0]*res,y0=ua[1]*res,x1=ub[0]*res,y1=ub[1]*res,x2=uc[0]*res,y2=uc[1]*res,ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(ar)<1e-9f)continue;
    float e1[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]},e2[3]={c[0]-a[0],c[1]-a[1],c[2]-a[2]},su=ub[0]-ua[0],sv=ub[1]-ua[1],tu=uc[0]-ua[0],tv=uc[1]-ua[1]; int X0=floorf(fminf(x0,fminf(x1,x2)))-1,X1=ceilf(fmaxf(x0,fmaxf(x1,x2)))+1,Y0=floorf(fminf(y0,fminf(y1,y2)))-1,Y1=ceilf(fmaxf(y0,fmaxf(y1,y2)))+1; if(X0<0)X0=0;if(Y0<0)Y0=0;if(X1>res-1)X1=res-1;if(Y1>res-1)Y1=res-1;
    for(int Y=Y0;Y<=Y1;Y++)for(int X=X0;X<=X1;X++){ float px=X+.5f,py=Y+.5f,w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/ar,w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/ar,w0=1-w1-w2,mn=fminf(w0,fminf(w1,w2)); if(mn<-1e-4f){ float m2=-mn*fabsf(ar)/fmaxf(1e-6f,fmaxf(hypotf(x1-x0,y1-y0),fmaxf(hypotf(x2-x1,y2-y1),hypotf(x0-x2,y0-y2)))); if(m2>.9f)continue; }
      size_t o=(size_t)Y*res+X; if(own[o]!=id)continue; float N[3]; for(int k=0;k<3;k++)N[k]=w0*na[k]+w1*nb[k]+w2*nc[k]; float l=len3(N[0],N[1],N[2]); N[0]/=l;N[1]/=l;N[2]/=l; const float*g=nw+o*3;
      float T3[3],B3[3],q1p[3],q0p[3]; q1p[0]=e2[1]*N[2]-e2[2]*N[1];q1p[1]=e2[2]*N[0]-e2[0]*N[2];q1p[2]=e2[0]*N[1]-e2[1]*N[0]; q0p[0]=N[1]*e1[2]-N[2]*e1[1];q0p[1]=N[2]*e1[0]-N[0]*e1[2];q0p[2]=N[0]*e1[1]-N[1]*e1[0];
      for(int k=0;k<3;k++){ T3[k]=q1p[k]*su+q0p[k]*tu; B3[k]=q1p[k]*sv+q0p[k]*tv; } float dt=fmaxf(T3[0]*T3[0]+T3[1]*T3[1]+T3[2]*T3[2],B3[0]*B3[0]+B3[1]*B3[1]+B3[2]*B3[2]),sc=dt>0?1/sqrtf(dt):0; for(int k=0;k<3;k++){T3[k]*=sc;B3[k]*=sc;}
      float c1[3]={B3[1]*N[2]-B3[2]*N[1],B3[2]*N[0]-B3[0]*N[2],B3[0]*N[1]-B3[1]*N[0]},det=T3[0]*c1[0]+T3[1]*c1[1]+T3[2]*c1[2]; if(fabsf(det)<1e-8f)continue; float r[3]; float c2[3]={N[1]*T3[2]-N[2]*T3[1],N[2]*T3[0]-N[0]*T3[2],N[0]*T3[1]-N[1]*T3[0]},c3[3]={T3[1]*B3[2]-T3[2]*B3[1],T3[2]*B3[0]-T3[0]*B3[2],T3[0]*B3[1]-T3[1]*B3[0]}; r[0]=(g[0]*c1[0]+g[1]*c1[1]+g[2]*c1[2])/det; r[1]=(g[0]*c2[0]+g[1]*c2[1]+g[2]*c2[2])/det; r[2]=(g[0]*c3[0]+g[1]*c3[1]+g[2]*c3[2])/det; if(r[2]<.12f)r[2]=.12f; l=len3(r[0],r[1],r[2]); for(int k=0;k<3;k++)nts[o*3+k]=r[k]/l; } } }
