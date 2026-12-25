// Superfície enterrada: quantas vezes a malha fechada envolve cada ponto (soma dos cruzamentos com sinal de um raio) e a distância até a pele visível.
// gcc -O3 -march=native -shared -fPIC -o enterrado.so enterrado.c -lm
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef double D;
static void base(int k, D R[9]) { // três direções tortas, para o raio não bater em aresta
  static const D d[3][3] = {{.0513,.0871,1}, {1,.0637,.0419}, {.0731,1,-.0557}};
  D w[3]; D n = sqrt(d[k][0]*d[k][0]+d[k][1]*d[k][1]+d[k][2]*d[k][2]); for (int i=0;i<3;i++) w[i]=d[k][i]/n;
  D a[3]={0,0,0}; a[(k+0)%3]=1; D u[3]={a[1]*w[2]-a[2]*w[1],a[2]*w[0]-a[0]*w[2],a[0]*w[1]-a[1]*w[0]}; n=sqrt(u[0]*u[0]+u[1]*u[1]+u[2]*u[2]); for(int i=0;i<3;i++)u[i]/=n;
  D v[3]={w[1]*u[2]-w[2]*u[1],w[2]*u[0]-w[0]*u[2],w[0]*u[1]-w[1]*u[0]}; for(int i=0;i<3;i++){R[i]=u[i];R[3+i]=v[i];R[6+i]=w[i];}
}
#define G 96
void voltas(const D*V,int nv,const int*T,int nt,const D*Q,int nq,int dir,int*out){
  D R[9]; base(dir,R); D*P=malloc(sizeof(D)*3*nv); D mn[2]={1e9,1e9},mx[2]={-1e9,-1e9};
  for(int i=0;i<nv;i++){for(int c=0;c<3;c++)P[3*i+c]=R[3*c]*V[3*i]+R[3*c+1]*V[3*i+1]+R[3*c+2]*V[3*i+2]; for(int c=0;c<2;c++){if(P[3*i+c]<mn[c])mn[c]=P[3*i+c];if(P[3*i+c]>mx[c])mx[c]=P[3*i+c];}}
  D h[2]={(mx[0]-mn[0])/G+1e-9,(mx[1]-mn[1])/G+1e-9}; int*cnt=calloc(G*G+1,sizeof(int)); int*bb=malloc(sizeof(int)*4*nt);
  for(int t=0;t<nt;t++){for(int c=0;c<2;c++){D a=1e9,b=-1e9;for(int k=0;k<3;k++){D x=P[3*T[3*t+k]+c];if(x<a)a=x;if(x>b)b=x;} int i0=(a-mn[c])/h[c],i1=(b-mn[c])/h[c];if(i1>=G)i1=G-1;if(i0>=G)i0=G-1;bb[4*t+2*c]=i0;bb[4*t+2*c+1]=i1;} for(int x=bb[4*t];x<=bb[4*t+1];x++)for(int y=bb[4*t+2];y<=bb[4*t+3];y++)cnt[x*G+y+1]++;}
  for(int i=0;i<G*G;i++)cnt[i+1]+=cnt[i]; int*it=malloc(sizeof(int)*(cnt[G*G]+1)),*p=malloc(sizeof(int)*G*G);memcpy(p,cnt,sizeof(int)*G*G);
  for(int t=0;t<nt;t++)for(int x=bb[4*t];x<=bb[4*t+1];x++)for(int y=bb[4*t+2];y<=bb[4*t+3];y++)it[p[x*G+y]++]=t;
  for(int q=0;q<nq;q++){D o[3];for(int c=0;c<3;c++)o[c]=R[3*c]*Q[3*q]+R[3*c+1]*Q[3*q+1]+R[3*c+2]*Q[3*q+2];int s=0;out[q]=0;if(o[0]<mn[0]||o[0]>mx[0]||o[1]<mn[1]||o[1]>mx[1])continue;int x=(o[0]-mn[0])/h[0],y=(o[1]-mn[1])/h[1];if(x>=G)x=G-1;if(y>=G)y=G-1;
    for(int k=cnt[x*G+y];k<cnt[x*G+y+1];k++){const int*t=T+3*it[k];const D*a=P+3*t[0],*b=P+3*t[1],*c=P+3*t[2];D ax=a[0]-o[0],ay=a[1]-o[1],bx=b[0]-o[0],by=b[1]-o[1],cx=c[0]-o[0],cy=c[1]-o[1];
      D e0=bx*cy-by*cx,e1=cx*ay-cy*ax,e2=ax*by-ay*bx;int pos=e0>0&&e1>0&&e2>0,neg=e0<0&&e1<0&&e2<0;if(!pos&&!neg)continue;D z=(e0*a[2]+e1*b[2]+e2*c[2])/(e0+e1+e2);if(z>o[2])s+=pos?1:-1;}
    out[q]=s;}
  free(P);free(cnt);free(bb);free(it);free(p);
}
static D ptri(const D*p,const D*a,const D*b,const D*c){D ab[3],ac[3],ap[3];for(int i=0;i<3;i++){ab[i]=b[i]-a[i];ac[i]=c[i]-a[i];ap[i]=p[i]-a[i];}
#define DOT(x,y) (x[0]*y[0]+x[1]*y[1]+x[2]*y[2])
  D d1=DOT(ab,ap),d2=DOT(ac,ap),v=0,w=0;D bp[3],cp[3];for(int i=0;i<3;i++){bp[i]=p[i]-b[i];cp[i]=p[i]-c[i];}D d3=DOT(ab,bp),d4=DOT(ac,bp),d5=DOT(ab,cp),d6=DOT(ac,cp);D vc=d1*d4-d3*d2,vb=d5*d2-d1*d6,va=d3*d6-d5*d4;
  if(d1<=0&&d2<=0){}else if(d3>=0&&d4<=d3){v=1;}else if(vc<=0&&d1>=0&&d3<=0){v=d1/(d1-d3);}else if(d6>=0&&d5<=d6){w=1;}else if(vb<=0&&d2>=0&&d6<=0){w=d2/(d2-d6);}else if(va<=0&&d4-d3>=0&&d5-d6>=0){w=(d4-d3)/((d4-d3)+(d5-d6));v=1-w;}else{D s=1/(va+vb+vc);v=vb*s;w=vc*s;}
  D r=0;for(int i=0;i<3;i++){D x=ap[i]-v*ab[i]-w*ac[i];r+=x*x;}return r;}
// distância de cada ponto ao triângulo mais próximo entre os marcados em ok[]
void perto(const D*V,const int*T,int nt,const unsigned char*ok,const D*Q,int nq,D*dist,int*qual){
  D*C=malloc(sizeof(D)*4*nt);for(int t=0;t<nt;t++){const D*a=V+3*T[3*t],*b=V+3*T[3*t+1],*c=V+3*T[3*t+2];D m=0;for(int i=0;i<3;i++)C[4*t+i]=(a[i]+b[i]+c[i])/3;for(int k=0;k<3;k++){const D*p=V+3*T[3*t+k];D r=0;for(int i=0;i<3;i++)r+=(p[i]-C[4*t+i])*(p[i]-C[4*t+i]);if(r>m)m=r;}C[4*t+3]=sqrt(m);}
  for(int q=0;q<nq;q++){D best=1e9;int w=-1;const D*p=Q+3*q;for(int t=0;t<nt;t++){if(!ok[t])continue;D x=p[0]-C[4*t],y=p[1]-C[4*t+1],z=p[2]-C[4*t+2],l=best+C[4*t+3];if(x*x+y*y+z*z>=l*l)continue;D r=sqrt(ptri(p,V+3*T[3*t],V+3*T[3*t+1],V+3*T[3*t+2]));if(r<best){best=r;w=t;}}dist[q]=best;qual[q]=w;}
  free(C);}
