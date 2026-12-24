// 把三角网按给定的 (u,v) 铺到图上，同一格留离轴最远的那层；顺带插值属性。gcc -O3 -march=native -shared -fPIC -o build/cyl.so tools/cyl.c -lm
#include <math.h>
void cyl(int nt,const int*F,const float*UV,const float*D,int k,const float*A,int w,int h,float*Z,float*O){
  for(int t=0;t<nt;t++){ int a=F[t*3],b=F[t*3+1],c=F[t*3+2]; float u0=UV[a*2],u1=UV[b*2],u2=UV[c*2]; if(u1-u0>.5f) u1-=1; if(u0-u1>.5f) u1+=1; if(u2-u0>.5f) u2-=1; if(u0-u2>.5f) u2+=1;
    float x0=u0*w,y0=UV[a*2+1]*h,x1=u1*w,y1=UV[b*2+1]*h,x2=u2*w,y2=UV[c*2+1]*h, ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(ar)<1e-9f) continue;
    int xa=floorf(fminf(x0,fminf(x1,x2))-.5f),xb=ceilf(fmaxf(x0,fmaxf(x1,x2))+.5f),ya=floorf(fminf(y0,fminf(y1,y2))-.5f),yb=ceilf(fmaxf(y0,fmaxf(y1,y2))+.5f); if(ya<0) ya=0; if(yb>h-1) yb=h-1;
    for(int y=ya;y<=yb;y++) for(int x=xa;x<=xb;x++){ float px=x+.5f,py=y+.5f, l1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/ar, l2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/ar, l0=1-l1-l2, e=-.02f; if(l0<e||l1<e||l2<e) continue; int X=((x%w)+w)%w, q=y*w+X; float d=l0*D[a]+l1*D[b]+l2*D[c]; if(d<=Z[q]) continue; Z[q]=d; for(int j=0;j<k;j++) O[q*k+j]=l0*A[a*k+j]+l1*A[b*k+j]+l2*A[c*k+j]; } } }
