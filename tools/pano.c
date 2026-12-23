// 远山夜景全景：高度场光线步进。月光、雪、岩、云海、星空
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
static inline uint32_t hh(int x,int y){ uint32_t h=(uint32_t)x*374761393u+(uint32_t)y*668265263u; h=(h^(h>>13))*1274126177u; return h^(h>>16); }
static inline float hf(int x,int y){ return (hh(x,y)&0xffffff)/16777215.f; }
static float vn(float x,float y){ int X=floorf(x),Y=floorf(y); float u=x-X,v=y-Y; u=u*u*(3-2*u); v=v*v*(3-2*v); float a=hf(X,Y),b=hf(X+1,Y),c=hf(X,Y+1),d=hf(X+1,Y+1); return a+(b-a)*u+(c-a)*v+(a-b-c+d)*u*v; }
static float fb(float x,float y,int o){ float a=.5,s=0; for(int i=0;i<o;i++){ s+=a*vn(x,y); float t=x*1.6f-y*1.2f; y=x*1.2f+y*1.6f; x=t+3.1f; a*=.5f; } return s; }
static float rd(float x,float y,int o){ float a=.5,s=0,w=1; for(int i=0;i<o;i++){ float n=1-fabsf(vn(x,y)*2-1); n*=n; n*=w; w=n*1.8f; if(w>1)w=1; s+=a*n; float t=x*1.6f-y*1.2f; y=x*1.2f+y*1.6f; x=t+7.7f; a*=.5f; } return s; }
#define HN 2048
static float*HM; static const float HS=36000.f;   // 边长
void build(void){ HM=malloc(HN*HN*4);
  #pragma omp parallel for
  for(int j=0;j<HN;j++)for(int i=0;i<HN;i++){ float x=(i/(float)HN-.5f)*HS,z=(j/(float)HN-.5f)*HS,r=sqrtf(x*x+z*z); float m=rd(x/5200.f+11.3f,z/5200.f+4.7f,10); float b=fb(x/9000.f+2,z/9000.f+8,3); float k=(r-1800)/4200; k=k<0?0:k>1?1:k; k=k*k*(3-2*k); float an=atan2f(x,z); float sth=.62f+.38f*cosf(an*2.0f+.4f); HM[j*HN+i]=-900+(m*3300*(.55f+b*.9f))*k*sth+b*500*k; } }
static inline float H(float x,float z){ float u=(x/HS+.5f)*HN,v=(z/HS+.5f)*HN; int i=u,j=v; if(i<0||j<0||i>HN-2||j>HN-2)return -900; u-=i; v-=j; float*q=HM+j*HN+i; return (q[0]*(1-u)+q[1]*u)*(1-v)+(q[HN]*(1-u)+q[HN+1]*u)*v; }
void render(int W,int Hh,float top,float bot,const float*moon,float*out){
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<Hh;y++)for(int x=0;x<W;x++){ float el=top+(bot-top)*(y+.5f)/Hh,az=((x+.5f)/W)*6.2831853f-3.14159265f; float d[3]={sinf(az)*cosf(el),sinf(el),cosf(az)*cosf(el)};
    // 天空
    float t=d[1]<0?0:d[1]; float c[3]={.0045f+.010f*expf(-t*5),.0095f+.020f*expf(-t*5),.024f+.040f*expf(-t*4.5f)}; float mu=d[0]*moon[0]+d[1]*moon[1]+d[2]*moon[2]; if(mu<0)mu=0; float hal=powf(mu,220)*.30f+powf(mu,28)*.055f+powf(mu,5)*.016f; c[0]+=hal*.75f; c[1]+=hal*.88f; c[2]+=hal*1.1f;
    float an=acosf(mu>1?1:mu); if(an<.0125f&&d[1]>0){ float mx=vn(d[0]*260,d[2]*260)*.4f+vn(d[0]*90+4,d[1]*90)*.5f; float e=1-powf(an/.0125f,6); c[0]+=e*(1.7f-.8f*mx); c[1]+=e*(1.75f-.8f*mx); c[2]+=e*(1.8f-.75f*mx); }
    // 云
    float cl=0; if(d[1]>.015f){ float px=d[0]/(d[1]+.10f),pz=d[2]/(d[1]+.10f); float q=fb(px*1.1f+20,pz*1.1f+5,7)*.7f+fb(px*3.7f+3,pz*3.1f,5)*.3f; cl=(q-.50f)/.22f; cl=cl<0?0:cl>1?1:cl; cl*=d[1]/(.12f+d[1]); float li=.018f+.10f*powf(mu,6)+.55f*powf(mu,60); float s2=fb(px*1.1f+20.15f,pz*1.1f+5.1f,6); li*=.6f+1.4f*(s2>.5f?1-(s2-.5f)*2:1); for(int k=0;k<3;k++){ float cc[3]={.62f,.82f,1.22f}; c[k]=c[k]*(1-cl*.80f)+cl*li*cc[k]; } }
    // 星
    if(d[1]>.02f){ float ax=fabsf(d[0]),ay=fabsf(d[1]),az2=fabsf(d[2]),fu,fv,m; int fc; if(ay>=ax&&ay>=az2){fc=0;m=ay;fu=d[0];fv=d[2];}else if(ax>=az2){fc=d[0]>0?1:2;m=ax;fu=d[1];fv=d[2];}else{fc=d[2]>0?3:4;m=az2;fu=d[0];fv=d[1];} fu/=m; fv/=m; for(int l=0;l<2;l++){ float f=l?125.f:52.f; int X=floorf(fu*f),Y=floorf(fv*f); float r=hf(X*3+l*77+fc*191,Y*5+13+fc*57); float th=l?.955f:.965f; if(r>th){ float cx=X+.25f+.5f*hf(X+fc*7,Y*7),cy=Y+.25f+.5f*hf(X*9,Y+fc*3); float dx=(fu*f-cx)/f,dy=(fv*f-cy)/f,q=(dx*dx+dy*dy); float b=(r-th)/(1-th); b=b*b*b*b*(l?.9f:1.6f)+.03f; float g=expf(-q/(l?1.1e-6f:2.2e-6f)); float w=hf(X+5,Y+9); float v=(1-cl)*g*b*(d[1]<.25f?d[1]*4:1); c[0]+=v*(.8f+.4f*w); c[1]+=v*.95f; c[2]+=v*(1.3f-.4f*w); } } }
    // 山
    float tt=1500,hit=0; float ox=0,oy=180,oz=0; if(d[1]<.42f){ for(int i=0;i<420;i++){ float px=ox+d[0]*tt,py=oy+d[1]*tt,pz=oz+d[2]*tt; float h=H(px,pz); if(py<h){ hit=1; break; } float st=(py-h)*.38f; float mn=tt*.0035f; tt+=st<mn?mn:st; if(tt>17500||py>3600)break; } }
    float fogc[3]={.020f+hal*.25f,.034f+hal*.3f,.062f+hal*.36f};
    { float hz=expf(-fabsf(d[1])*26); for(int k=0;k<3;k++)c[k]=c[k]*(1-hz)+fogc[k]*hz; }
    if(hit){ float a=tt-tt*.0035f,b=tt; for(int k=0;k<6;k++){ float m=(a+b)*.5f; if(oy+d[1]*m<H(ox+d[0]*m,oz+d[2]*m))b=m; else a=m; } tt=b; float px=ox+d[0]*tt,py=oy+d[1]*tt,pz=oz+d[2]*tt,e=18+tt*.0012f; float n[3]={H(px-e,pz)-H(px+e,pz),2*e,H(px,pz-e)-H(px,pz+e)}; float dn=(fb(px*.02f,pz*.02f,5)-.5f)*e*1.3f; n[0]+=dn; n[2]+=(fb(px*.02f+9,pz*.02f+4,5)-.5f)*e*1.3f; float l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]); for(int k=0;k<3;k++)n[k]/=l;
      float sn=(n[1]-.52f+(fb(px*.004f,pz*.004f,5)-.5f)*.6f)/.16f; sn=sn<0?0:sn>1?1:sn; float al[3]={.045f+.60f*sn,.048f+.64f*sn,.056f+.72f*sn}; float dif=n[0]*moon[0]+n[1]*moon[1]+n[2]*moon[2]; dif=dif<0?0:dif; float sh=1; float s=60; for(int k=0;k<40&&dif>0;k++){ float qx=px+moon[0]*s,qy=py+moon[1]*s+8,qz=pz+moon[2]*s,g=qy-H(qx,qz); if(g<0){sh=0;break;} float v=g/s*9; if(v<sh)sh=v; s+=g*.5f>45?g*.5f:45; if(qy>3500)break; }
      float am=.35f+.65f*n[1]; float col[3]={al[0]*(dif*sh*.52f+am*.030f),al[1]*(dif*sh*.64f+am*.044f),al[2]*(dif*sh*.86f+am*.080f)}; float f=1-expf(-tt*.000085f); for(int k=0;k<3;k++)c[k]=col[k]*(1-f)+fogc[k]*f; }
    // 云海
    float top0=-150+ (0); if(d[1]<.02f){ float tl=(top0-oy)/(d[1]<-1e-4f?d[1]:-1e-4f); if(tl<tt||!hit){ float px=d[0]*tl,pz=d[2]*tl; if(tl>30000)tl=30000; float w=fb(px*.0011f+3,pz*.0011f+7,7),w2=fb(px*.0011f+3+moon[0]*.12f,pz*.0011f+7+moon[2]*.12f,6); float li=.5f+(w-w2)*3.4f; li=li<.12f?.12f:li>1.3f?1.3f:li; float cc[3]={.085f*li+.012f,.112f*li+.018f,.165f*li+.032f}; float f=1-expf(-tl*.00007f); float dens=(w-.30f)*5; dens=dens<0?0:dens>1?1:dens; float near=(tl-500)/1500; near=near<0?0:near>1?1:near; dens*=near; float dep=hit?(tt-tl)/900:1; dep=dep<0?0:dep>1?1:dep; dens*=dep; for(int k=0;k<3;k++)c[k]=c[k]*(1-dens)+dens*(cc[k]*(1-f)+fogc[k]*f); } }
    float*o=out+((size_t)y*W+x)*3; o[0]=c[0];o[1]=c[1];o[2]=c[2]; } }
