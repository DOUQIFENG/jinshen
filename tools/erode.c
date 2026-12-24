// 整个世界的大地形：抬升 + 河水切割（隐式流水侵蚀），一遍遍冲出山谷和水系。gcc -O3 -march=native -shared -fPIC -o build/erode.so tools/erode.c -lm
#include <stdlib.h>
#include <string.h>
#include <math.h>
typedef struct { float k; int i; } Q;
static Q *hp; static int hn;
static inline void push(float k,int i){ int c=hn++; while(c>0){ int p=(c-1)>>1; if(hp[p].k<=k) break; hp[c]=hp[p]; c=p; } hp[c].k=k; hp[c].i=i; }
static inline Q pop(void){ Q r=hp[0],x=hp[--hn]; int c=0; for(;;){ int a=2*c+1; if(a>=hn) break; if(a+1<hn&&hp[a+1].k<hp[a].k) a++; if(hp[a].k>=x.k) break; hp[c]=hp[a]; c=a; } hp[c]=x; return r; }
static unsigned rs=12345; static inline float rnd(void){ rs^=rs<<13; rs^=rs>>17; rs^=rs<<5; return (rs&0xffffff)/16777216.f; }
static const int DX[8]={1,0,-1,0,1,-1,-1,1},DY[8]={0,1,0,-1,1,1,-1,-1}; static const float DL[8]={1,1,1,1,1.41421356f,1.41421356f,1.41421356f,1.41421356f};
// h 高度，fix 1=海（不动），U 抬升，K 好不好冲，tal 最陡的坡。A 汇水面积、R 往哪流、W 灌满后的水面
void erode(int n,float dx,float*h,const unsigned char*fix,const float*U,const float*K,const float*tal,float*A,int*R,float*W,int it,float dt,float rand_,float eps,int seed,float ac){
  int N=n*n; hp=malloc(sizeof(Q)*N); int*ord=malloc(sizeof(int)*N); unsigned char*done=malloc(N); rs=seed*7919u+13u;
  for(int t=0;t<it;t++){ hn=0; int no=0; memcpy(done,fix,N);
    for(int i=0;i<N;i++) if(fix[i]){ W[i]=h[i]; R[i]=-1; int x=i%n,y=i/n; int e=0; for(int d=0;d<8;d++){ int X=x+DX[d],Y=y+DY[d]; if(X<0||Y<0||X>=n||Y>=n) continue; if(!fix[Y*n+X]){ e=1; break; } } if(e) push(W[i],i); }
    while(hn){ Q q=pop(); int i=q.i,x=i%n,y=i/n; if(!fix[i]) ord[no++]=i; for(int d=0;d<8;d++){ int X=x+DX[d],Y=y+DY[d]; if(X<0||Y<0||X>=n||Y>=n) continue; int j=Y*n+X; if(done[j]) continue; done[j]=1; float w=h[j],m=W[i]+eps*dx*DL[d]; W[j]=w>m?w:m; push(W[j],j); } }
    int last=t==it-1;
    for(int k=0;k<no;k++){ int i=ord[k],x=i%n,y=i/n; float b=-1; int r=-1; for(int d=0;d<8;d++){ int X=x+DX[d],Y=y+DY[d]; if(X<0||Y<0||X>=n||Y>=n) continue; int j=Y*n+X; float s=(W[i]-W[j])/DL[d]; if(s<=0) continue; float v=last?s:s*(1.f-rand_+rand_*2.f*rnd()); if(v>b){ b=v; r=j; } } R[i]=r; A[i]=dx*dx; }
    for(int k=no-1;k>=0;k--){ int i=ord[k],r=R[i]; if(r>=0&&!fix[r]) A[r]+=A[i]; }
    if(last&&dt<=0) break;
    for(int k=0;k<no;k++){ int i=ord[k],r=R[i]; float u=h[i]+dt*U[i]; if(r<0){ h[i]=u; continue; } int dg=(abs(i%n-r%n)+abs(i/n-r/n))>1; float dl=dx*(dg?1.41421356f:1.f),hr=h[r]; if(hr<u){ float q=sqrtf(A[i])-ac; if(q<0) q=0; float F=K[i]*dt*q/dl; u=(u+F*hr)/(1.f+F); float mx=hr+tal[i]*dl; if(u>mx) u=mx; } h[i]=u; }
  }
  free(hp); free(ord); free(done); }
// 抹平一点（只动陆地）
void soft(int n,float*h,const unsigned char*fix,const float*D,int it){ float*b=malloc(sizeof(float)*n*n); for(int t=0;t<it;t++){ memcpy(b,h,sizeof(float)*n*n); for(int y=1;y<n-1;y++) for(int x=1;x<n-1;x++){ int i=y*n+x; if(fix[i]) continue; float l=(b[i-1]+b[i+1]+b[i-n]+b[i+n])*.2f+(b[i-n-1]+b[i-n+1]+b[i+n-1]+b[i+n+1])*.05f-b[i]; h[i]=b[i]+l*D[i]; } } free(b); }
// 噪声（多线程），给世界底图用
static float GC[40][65536],GS[40][65536]; static int gi=0;
static unsigned hh(unsigned x){ x^=x>>16; x*=0x7feb352dU; x^=x>>15; x*=0x846ca68bU; x^=x>>16; return x; }
void ninit(void){ if(gi) return; for(int s=0;s<40;s++) for(int i=0;i<65536;i++){ float a=(hh(i*40+s+1)&0xffffff)/16777216.f*6.2831853f; GC[s][i]=cosf(a); GS[s][i]=sinf(a); } gi=1; }
static inline float gn(int s,double x,double z){ int i=(int)floor(x),j=(int)floor(z); float u=x-i,v=z-j,a=u*u*u*(u*(u*6-15)+10),b=v*v*v*(v*(v*6-15)+10); const float*C=GC[s],*S=GS[s]; int k00=((j&255)<<8)|(i&255),k10=((j&255)<<8)|((i+1)&255),k01=(((j+1)&255)<<8)|(i&255),k11=(((j+1)&255)<<8)|((i+1)&255); float n00=C[k00]*u+S[k00]*v,n10=C[k10]*(u-1)+S[k10]*v,n01=C[k01]*u+S[k01]*(v-1),n11=C[k11]*(u-1)+S[k11]*(v-1); return ((n00+(n10-n00)*a)*(1-b)+(n01+(n11-n01)*a)*b)*1.5f; }
void fbm(long N,const float*X,const float*Z,float*o,double w,int oc,int k){ ninit();
#pragma omp parallel for schedule(static)
  for(long i=0;i<N;i++){ float a=1,t=0,r=0; double f=1/w; for(int q=0;q<oc;q++){ r+=gn((k+q)%40,X[i]*f+k*7.3,Z[i]*f+q*3.1)*a; t+=a; a*=.5f; f*=2.03; } o[i]=r/t*1.6f; } }
void ridge(long N,const float*X,const float*Z,float*o,double w,int oc,int k){ ninit();
#pragma omp parallel for schedule(static)
  for(long i=0;i<N;i++){ float a=1,t=0,r=0,p=1; double f=1/w; for(int q=0;q<oc;q++){ float v=1-fabsf(gn((k+q)%40,X[i]*f+k*5.7,Z[i]*f+q*9.1))*1.35f; v=v<0?0:v*v*p; p=v*1.6f; if(p>1) p=1; r+=v*a; t+=a; a*=.5f; f*=2.07; } o[i]=r/t; } }
// 找路：n×n 的格子，h 高、mul 每格难走几倍（>=1e6 走不了），从 s 到 t，写进 out（倒着），返回几格
int route(int n,float dx,const float*h,const float*mul,int s,int t,int*out,float gmax){ static float*g=0; static int*from=0,*tag=0; static int N=0,tk=0; if(N!=n*n){ N=n*n; g=realloc(g,sizeof(float)*N); from=realloc(from,sizeof(int)*N); tag=realloc(tag,sizeof(int)*N); memset(tag,0,sizeof(int)*N); tk=0; } tk+=2; hp=malloc(sizeof(Q)*N*2); hn=0; int tx=t%n,ty=t/n; 
#define HR(x,y) (hypotf((x)-tx,(y)-ty)*dx*.42f)
  g[s]=0; tag[s]=tk; from[s]=-1; push(HR(s%n,s/n),s); int ok=0,cnt=0; while(hn&&hn<N*2-10){ Q q=pop(); int i=q.i; if(tag[i]==tk+1) continue; tag[i]=tk+1; if(i==t){ ok=1; break; } int x=i%n,y=i/n; for(int d=0;d<8;d++){ int X=x+DX[d],Y=y+DY[d]; if(X<0||Y<0||X>=n||Y>=n) continue; int j=Y*n+X; if(tag[j]==tk+1||mul[j]>=1e6f) continue; float l=DL[d]*dx,gr=fabsf(h[j]-h[i])/l,c=g[i]+l*(1+(gr/.085f)*(gr/.085f)+(gr>gmax?60*(gr-gmax)/gmax+8:0))*.5f*(mul[i]+mul[j]); if(tag[j]!=tk||c<g[j]){ g[j]=c; tag[j]=tk; from[j]=i; push(c+HR(X,Y),j); } } cnt++; } int m=0; if(ok) for(int i=t;i>=0&&m<200000;i=from[i]) out[m++]=i; free(hp); return m; }
