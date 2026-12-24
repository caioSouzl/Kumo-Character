// Silhueta: para cada pixel, quais partes do corpo o cobrem (um bit por parte). gcc -O3 -march=native -shared -fPIC -o raster.so raster.c -lm
#include <math.h>
#include <string.h>
void raster(const double*P,const int*T,int nt,const unsigned char*bit,int n,unsigned char*img){ // P: pontos já em pixels (x,y)
  memset(img,0,n*n);
  for(int t=0;t<nt;t++){const double*a=P+2*T[3*t],*b=P+2*T[3*t+1],*c=P+2*T[3*t+2];
    double x0=fmin(a[0],fmin(b[0],c[0])),x1=fmax(a[0],fmax(b[0],c[0])),y0=fmin(a[1],fmin(b[1],c[1])),y1=fmax(a[1],fmax(b[1],c[1]));
    int i0=(int)ceil(x0-.5),i1=(int)floor(x1-.5),j0=(int)ceil(y0-.5),j1=(int)floor(y1-.5); if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=n)i1=n-1;if(j1>=n)j1=n-1;
    double A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabs(A)<1e-12)continue; double s=A>0?1:-1;
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double x=i+.5,y=j+.5;
      if(s*((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))>=0&&s*((c[0]-b[0])*(y-b[1])-(c[1]-b[1])*(x-b[0]))>=0&&s*((a[0]-c[0])*(y-c[1])-(a[1]-c[1])*(x-c[0]))>=0)img[j*n+i]|=bit[t];}}}
