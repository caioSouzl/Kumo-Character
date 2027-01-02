// Carne elástica que guarda volume (neo-Hooke, XPBD), com osso por dentro e pele que encosta em vez de atravessar. Usada por simula.py.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC src/agachar/fundo/carne.c -o <carne.so> -lm
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double R;
static inline void ap(R *x, const R *w, const int *q, const R g[4][3], R C, R a){ R s = a; for (int i = 0; i < 4; i++) s += w[q[i]] * (g[i][0]*g[i][0] + g[i][1]*g[i][1] + g[i][2]*g[i][2]); if (s < 1e-30) return; R l = -C / s; for (int i = 0; i < 4; i++) for (int k = 0; k < 3; k++) x[3*q[i]+k] += l * w[q[i]] * g[i][k]; }
static inline void def(const R *x, const int *q, const R *D, R F[9]){ R a[9]; for (int k = 0; k < 3; k++) for (int j = 0; j < 3; j++) a[3*k+j] = x[3*q[j+1]+k] - x[3*q[0]+k]; for (int i = 0; i < 3; i++) for (int j = 0; j < 3; j++) F[3*i+j] = a[3*i]*D[j] + a[3*i+1]*D[3+j] + a[3*i+2]*D[6+j]; }
static inline void grd(const R P[9], const R *D, R g[4][3]){ for (int k = 0; k < 3; k++){ g[0][k] = 0; for (int j = 0; j < 3; j++){ R s = P[3*k]*D[3*j] + P[3*k+1]*D[3*j+1] + P[3*k+2]*D[3*j+2]; g[j+1][k] = s; g[0][k] -= s; } } }
static void tets(R *x, const R *w, int nt, const int *T, const R *Di, const R *vol, const R *mu, R rl, R dt){
  for (int e = 0; e < nt; e++){ const int *q = T + 4*e; const R *D = Di + 9*e; R F[9], P[9], g[4][3], id = 1 / (vol[e] * dt * dt);
    def(x, q, D, F); R r = 0; for (int i = 0; i < 9; i++) r += F[i]*F[i]; r = sqrt(r); for (int i = 0; i < 9; i++) P[i] = F[i] / r; grd(P, D, g); ap(x, w, q, g, r, id / mu[e]);
    def(x, q, D, F); R J = F[0]*(F[4]*F[8]-F[5]*F[7]) - F[1]*(F[3]*F[8]-F[5]*F[6]) + F[2]*(F[3]*F[7]-F[4]*F[6]);
    P[0]=F[4]*F[8]-F[5]*F[7]; P[1]=F[5]*F[6]-F[3]*F[8]; P[2]=F[3]*F[7]-F[4]*F[6]; P[3]=F[2]*F[7]-F[1]*F[8]; P[4]=F[0]*F[8]-F[2]*F[6]; P[5]=F[1]*F[6]-F[0]*F[7]; P[6]=F[1]*F[5]-F[2]*F[4]; P[7]=F[2]*F[3]-F[0]*F[5]; P[8]=F[0]*F[4]-F[1]*F[3];
    grd(P, D, g); ap(x, w, q, g, J - 1 - 1 / rl, id / (rl * mu[e])); } }
#define NC 24
static int H(int a, int b, int c, int m){ unsigned h = (unsigned)a * 73856093u ^ (unsigned)b * 19349663u ^ (unsigned)c * 83492791u; return h % m; }
static void busca(const R *x, const R *w, const R *rep, int ns, const int *S, int nf, const int *T, R rmin, R alc, int *cand){
  int m = 2 * nf + 1, *ini = calloc(m + 1, sizeof(int)), *it = malloc(nf * sizeof(int)); R *c = malloc(3 * nf * sizeof(R)), cel = alc; int *hh = malloc(nf * sizeof(int));
  for (int f = 0; f < nf; f++){ for (int k = 0; k < 3; k++) c[3*f+k] = (x[3*T[3*f]+k] + x[3*T[3*f+1]+k] + x[3*T[3*f+2]+k]) / 3; hh[f] = H((int)floor(c[3*f]/cel), (int)floor(c[3*f+1]/cel), (int)floor(c[3*f+2]/cel), m); ini[hh[f]+1]++; }
  for (int i = 0; i < m; i++) ini[i+1] += ini[i]; int *p = malloc(m * sizeof(int)); memcpy(p, ini, m * sizeof(int)); for (int f = 0; f < nf; f++) it[p[hh[f]]++] = f;
  for (int s = 0; s < ns; s++){ int v = S[s], n = 0; R d[NC]; int *o = cand + NC * s; for (int i = 0; i < NC; i++) o[i] = -1; int a = floor(x[3*v]/cel), b = floor(x[3*v+1]/cel), g = floor(x[3*v+2]/cel);
    for (int i = -1; i < 2; i++) for (int j = -1; j < 2; j++) for (int k = -1; k < 2; k++){ int h = H(a+i, b+j, g+k, m); for (int z = ini[h]; z < ini[h+1]; z++){ int f = it[z]; R q = 0; for (int l = 0; l < 3; l++){ R u = c[3*f+l] - x[3*v+l]; q += u*u; } if (q > alc*alc) continue;
      if (w[v] == 0 && w[T[3*f]] == 0 && w[T[3*f+1]] == 0 && w[T[3*f+2]] == 0) continue; if (T[3*f] == v || T[3*f+1] == v || T[3*f+2] == v) continue;
      R rr = 0; for (int l = 0; l < 3; l++){ R u = (rep[3*T[3*f]+l] + rep[3*T[3*f+1]+l] + rep[3*T[3*f+2]+l]) / 3 - rep[3*v+l]; rr += u*u; } if (rr < rmin*rmin) continue;
      int dup = 0; for (int l = 0; l < n; l++) if (o[l] == f) dup = 1; if (dup) continue;
      if (n < NC){ o[n] = f; d[n++] = q; } else { int pi = 0; for (int l = 1; l < NC; l++) if (d[l] > d[pi]) pi = l; if (q < d[pi]){ d[pi] = q; o[pi] = f; } } } } }
  free(ini); free(it); free(c); free(hh); free(p); }
static int toca(R *x, const R *w, int ns, const int *S, const int *T, const int *cand, R esp, R fmax, R rel){ int n = 0;
  for (int s = 0; s < ns; s++){ int v = S[s], bf = -1; R bd = 1e9, bb[3], bn[3];
    for (int i = 0; i < NC; i++){ int f = cand[NC*s+i]; if (f < 0) continue; const R *a = x + 3*T[3*f], *b = x + 3*T[3*f+1], *c = x + 3*T[3*f+2], *p = x + 3*v; R u[3], q[3], r[3], m[3]; for (int k = 0; k < 3; k++){ u[k] = b[k]-a[k]; q[k] = c[k]-a[k]; r[k] = p[k]-a[k]; }
      m[0] = u[1]*q[2]-u[2]*q[1]; m[1] = u[2]*q[0]-u[0]*q[2]; m[2] = u[0]*q[1]-u[1]*q[0]; R l = sqrt(m[0]*m[0]+m[1]*m[1]+m[2]*m[2]); if (l < 1e-14) continue; for (int k = 0; k < 3; k++) m[k] /= l; R d = r[0]*m[0]+r[1]*m[1]+r[2]*m[2]; if (d > esp || d < -fmax) continue;
      R uu=0,uv=0,vv=0,wu=0,wv=0; for (int k = 0; k < 3; k++){ uu+=u[k]*u[k]; uv+=u[k]*q[k]; vv+=q[k]*q[k]; wu+=r[k]*u[k]; wv+=r[k]*q[k]; } R de = uu*vv-uv*uv, B = (vv*wu-uv*wv)/de, C = (uu*wv-uv*wu)/de, A = 1-B-C; if (A < -.03 || B < -.03 || C < -.03) continue; R ad = fabs(d - esp); if (ad < bd){ bd = ad; bf = f; bb[0] = A; bb[1] = B; bb[2] = C; for (int k = 0; k < 3; k++) bn[k] = m[k]; } }
    if (bf >= 0){ const int *t = T + 3*bf; R sw = w[v]; for (int k = 0; k < 3; k++) sw += bb[k]*bb[k]*w[t[k]]; if (sw < 1e-20) continue; R l = rel * bd / sw; for (int k = 0; k < 3; k++){ x[3*v+k] += w[v]*l*bn[k]; for (int j = 0; j < 3; j++) x[3*t[j]+k] -= w[t[j]]*bb[j]*l*bn[k]; } n++; } }
  return n; }
// Contato por dentro: ponto da pele que caiu num tetraedro alheio sai pela pele mais próxima daquele lugar, medida no repouso (McAdams 2011).
static R ptri(const R *p, const R *a, const R *b, const R *c, R o[3]){ R ab[3], ac[3], ap[3], bp[3], cp[3]; for (int k = 0; k < 3; k++){ ab[k]=b[k]-a[k]; ac[k]=c[k]-a[k]; ap[k]=p[k]-a[k]; bp[k]=p[k]-b[k]; cp[k]=p[k]-c[k]; }
  #define DT(u,v) (u[0]*v[0]+u[1]*v[1]+u[2]*v[2])
  R d1=DT(ab,ap), d2=DT(ac,ap), d3=DT(ab,bp), d4=DT(ac,bp), d5=DT(ab,cp), d6=DT(ac,cp), va=d3*d6-d5*d4, vb=d5*d2-d1*d6, vc=d1*d4-d3*d2, s, r;
  if (d1<=0 && d2<=0){ o[0]=1;o[1]=0;o[2]=0; } else if (d3>=0 && d4<=d3){ o[0]=0;o[1]=1;o[2]=0; } else if (d6>=0 && d5<=d6){ o[0]=0;o[1]=0;o[2]=1; }
  else if (vc<=0 && d1>=0 && d3<=0){ s=d1/(d1-d3); o[0]=1-s;o[1]=s;o[2]=0; } else if (vb<=0 && d2>=0 && d6<=0){ s=d2/(d2-d6); o[0]=1-s;o[1]=0;o[2]=s; }
  else if (va<=0 && d4-d3>=0 && d5-d6>=0){ s=(d4-d3)/((d4-d3)+(d5-d6)); o[0]=0;o[1]=1-s;o[2]=s; } else { r=1/(va+vb+vc); o[1]=vb*r;o[2]=vc*r;o[0]=1-o[1]-o[2]; }
  R q = 0; for (int k = 0; k < 3; k++){ R u = o[0]*a[k]+o[1]*b[k]+o[2]*c[k]-p[k]; q += u*u; } return q; }
#define NP 8
int busca2(const R *x, const R *w, const R *rep, int ns, const int *S, int nt, const int *T, const int *perto, const int *Tf, R rmin, R cel, int *cf, R *cb){
  int m = 1 << 17, *ini = calloc(m + 1, sizeof(int)); R *lo = malloc(3 * nt * sizeof(R)), *hi = malloc(3 * nt * sizeof(R));
  #define CELS(e, X) { int a0=floor(lo[3*e]/cel),a1=floor(hi[3*e]/cel),b0=floor(lo[3*e+1]/cel),b1=floor(hi[3*e+1]/cel),c0=floor(lo[3*e+2]/cel),c1=floor(hi[3*e+2]/cel); for (int a=a0;a<=a1;a++) for (int b=b0;b<=b1;b++) for (int c=c0;c<=c1;c++){ int h = H(a,b,c,m); X; } }
  for (int e = 0; e < nt; e++){ for (int k = 0; k < 3; k++){ R l = 1e9, u = -1e9; for (int i = 0; i < 4; i++){ R z = x[3*T[4*e+i]+k]; if (z < l) l = z; if (z > u) u = z; } lo[3*e+k] = l; hi[3*e+k] = u; } CELS(e, ini[h+1]++) }
  for (int i = 0; i < m; i++) ini[i+1] += ini[i]; int *p = malloc(m * sizeof(int)), *it = malloc(ini[m] * sizeof(int)); memcpy(p, ini, m * sizeof(int)); for (int e = 0; e < nt; e++) CELS(e, it[p[h]++] = e)
  int n = 0;
  #pragma omp parallel for reduction(+:n) schedule(dynamic, 64)
  for (int s = 0; s < ns; s++){ int v = S[s]; const R *q = x + 3*v; cf[s] = -1; R bd = 1e9; int h = H((int)floor(q[0]/cel), (int)floor(q[1]/cel), (int)floor(q[2]/cel), m);
    for (int z = ini[h]; z < ini[h+1]; z++){ int e = it[z]; if (q[0]<lo[3*e]||q[0]>hi[3*e]||q[1]<lo[3*e+1]||q[1]>hi[3*e+1]||q[2]<lo[3*e+2]||q[2]>hi[3*e+2]) continue; const int *t = T + 4*e; if (t[0]==v||t[1]==v||t[2]==v||t[3]==v) continue;
      if (w[v]==0 && w[t[0]]==0 && w[t[1]]==0 && w[t[2]]==0 && w[t[3]]==0) continue;
      R a[9]; for (int k = 0; k < 3; k++) for (int j = 0; j < 3; j++) a[3*k+j] = x[3*t[j+1]+k]-x[3*t[0]+k]; R r[3] = {q[0]-x[3*t[0]], q[1]-x[3*t[0]+1], q[2]-x[3*t[0]+2]}; R d = a[0]*(a[4]*a[8]-a[5]*a[7])-a[1]*(a[3]*a[8]-a[5]*a[6])+a[2]*(a[3]*a[7]-a[4]*a[6]); if (d < 1e-12) continue;
      R b1=(r[0]*(a[4]*a[8]-a[5]*a[7])-a[1]*(r[1]*a[8]-a[5]*r[2])+a[2]*(r[1]*a[7]-a[4]*r[2]))/d, b2=(a[0]*(r[1]*a[8]-a[5]*r[2])-r[0]*(a[3]*a[8]-a[5]*a[6])+a[2]*(a[3]*r[2]-r[1]*a[6]))/d, b3=(a[0]*(a[4]*r[2]-r[1]*a[7])-a[1]*(a[3]*r[2]-r[1]*a[6])+r[0]*(a[3]*a[7]-a[4]*a[6]))/d, b0=1-b1-b2-b3; if (b0<0||b1<0||b2<0||b3<0) continue;
      R y[3], rr = 0; for (int k = 0; k < 3; k++){ y[k] = b0*rep[3*t[0]+k]+b1*rep[3*t[1]+k]+b2*rep[3*t[2]+k]+b3*rep[3*t[3]+k]; R u = y[k]-rep[3*v+k]; rr += u*u; } if (rr < rmin*rmin) continue;
      for (int k = 0; k < NP; k++){ int f = perto[NP*e+k]; R o[3], g = ptri(y, rep+3*Tf[3*f], rep+3*Tf[3*f+1], rep+3*Tf[3*f+2], o); if (g < bd){ bd = g; cf[s] = f; cb[3*s]=o[0]; cb[3*s+1]=o[1]; cb[3*s+2]=o[2]; } } }
    if (cf[s] >= 0) n++; }
  free(ini); free(lo); free(hi); free(p); free(it); return n; }
static void empurra(R *x, const R *w, int ns, const int *S, const int *T, const int *cf, const R *cb, R esp, R rel, R maxi){
  for (int s = 0; s < ns; s++){ if (cf[s] < 0) continue; int v = S[s]; const int *t = T + 3*cf[s]; const R *b = cb + 3*s, *A = x+3*t[0], *B = x+3*t[1], *C = x+3*t[2]; R u[3], q[3], m[3], r[3]; for (int k = 0; k < 3; k++){ u[k]=B[k]-A[k]; q[k]=C[k]-A[k]; r[k]=x[3*v+k]-b[0]*A[k]-b[1]*B[k]-b[2]*C[k]; }
    m[0]=u[1]*q[2]-u[2]*q[1]; m[1]=u[2]*q[0]-u[0]*q[2]; m[2]=u[0]*q[1]-u[1]*q[0]; R l = sqrt(DT(m,m)); if (l < 1e-14) continue; for (int k = 0; k < 3; k++) m[k] /= l; R d = DT(r,m); if (d >= esp) continue; d = rel * (esp - d); if (d > maxi) d = maxi;
    R sw = w[v]; for (int k = 0; k < 3; k++) sw += b[k]*b[k]*w[t[k]]; if (sw < 1e-20) continue; d /= sw; for (int k = 0; k < 3; k++){ x[3*v+k] += w[v]*d*m[k]; for (int j = 0; j < 3; j++) x[3*t[j]+k] -= w[t[j]]*b[j]*d*m[k]; } } }
int passos(int nn, R *x, R *v, const R *w, int nk, const int *K, const R *k0, const R *k1, int nt, const int *T, const R *Di, const R *vol, const R *mu, R rl, int ns, const int *S, int nf, const int *Tf, const R *rep, R rmin, R alc, R esp, R fmax, R dt, R amort, R rel, int nsub, int cada, int nta, const int *Ta, const int *perto, R rel2, R maxi){
  R *xa = malloc(3 * nn * sizeof(R)); int *cand = malloc(NC * ns * sizeof(int)), n = 0, *cf = malloc(ns * sizeof(int)); R *cb = malloc(3 * ns * sizeof(R)); for (int i = 0; i < ns; i++) cf[i] = -1;
  for (int s = 0; s < nsub; s++){ memcpy(xa, x, 3 * nn * sizeof(R)); for (int i = 0; i < nn; i++) if (w[i] > 0) for (int k = 0; k < 3; k++) x[3*i+k] += dt * v[3*i+k];
    R f = (R)(s + 1) / nsub; for (int i = 0; i < nk; i++) for (int k = 0; k < 3; k++) x[3*K[i]+k] = k0[3*i+k] + f * (k1[3*i+k] - k0[3*i+k]);
    if (s % cada == 0){ busca(x, w, rep, ns, S, nf, Tf, rmin, alc, cand); if (rel2 > 0) n = busca2(x, w, rep, ns, S, nta, Ta, perto, Tf, rmin, .03, cf, cb); }
    tets(x, w, nt, T, Di, vol, mu, rl, dt); { int k = toca(x, w, ns, S, Tf, cand, esp, fmax, rel); if (rel2 > 0) empurra(x, w, ns, S, Tf, cf, cb, esp, rel2, maxi); else n = k; }
    for (int i = 0; i < nn; i++){ if (w[i] == 0) continue; if (x[3*i+2] < 0) x[3*i+2] = 0; R q = 0; for (int k = 0; k < 3; k++){ v[3*i+k] = (x[3*i+k] - xa[3*i+k]) / dt * amort; q += v[3*i+k]*v[3*i+k]; } if (q > 4){ q = 2 / sqrt(q); for (int k = 0; k < 3; k++) v[3*i+k] *= q; } } }
  free(xa); free(cand); free(cf); free(cb); return n; }
