// 画世界地图用：一小块一小块地问地形。gcc -O3 -march=native -shared -fPIC -o build/atlas.so tools/atlas.c -lm
#include "land.c"
// 每像素十个数，意思跟 at() 一样
EX void span(d x0,d z0,d st,int n,f cut,f*o,int w){ prep(x0-st*2,z0-st*2,x0+st*(n+2),z0+st*(n+2)); for(int j=0;j<n;j++) for(int i=0;i<n;i++){ f*r=at(x0+(i+.5)*st,z0+(j+.5)*st,cut),*q=o+(j*w+i)*10; for(int k=0;k<10;k++) q[k]=r[k]; } }
