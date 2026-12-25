// Para cada pixel, o rótulo do triângulo mais perto da câmera. gcc -O3 -march=native -shared -fPIC -o frente.so frente.c -lm
#include <math.h>
#include <string.h>
void frente(const double*P,const int*T,int nt,const unsigned char*rot,int n,unsigned char*img,float*z){ // P: x e y em pixels, profundidade (menor = mais perto)
  memset(img,0,n*n); for(int i=0;i<n*n;i++)z[i]=1e9;
  for(int t=0;t<nt;t++){if(!rot[t])continue; const double*a=P+3*T[3*t],*b=P+3*T[3*t+1],*c=P+3*T[3*t+2];
    int i0=(int)fmax(0,ceil(fmin(a[0],fmin(b[0],c[0]))-.5)),i1=(int)fmin(n-1,floor(fmax(a[0],fmax(b[0],c[0]))-.5)),j0=(int)fmax(0,ceil(fmin(a[1],fmin(b[1],c[1]))-.5)),j1=(int)fmin(n-1,floor(fmax(a[1],fmax(b[1],c[1]))-.5));
    double A=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); if(fabs(A)<1e-12)continue;
    for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double x=i+.5,y=j+.5,u=((b[0]-x)*(c[1]-y)-(b[1]-y)*(c[0]-x))/A,v=((c[0]-x)*(a[1]-y)-(c[1]-y)*(a[0]-x))/A,w=1-u-v; if(u<0||v<0||w<0)continue;
      float d=(float)(u*a[2]+v*b[2]+w*c[2]); if(d<z[j*n+i]){z[j*n+i]=d;img[j*n+i]=rot[t];}}}}
