#include <cmath>
#include <cstdint>
#include <algorithm>
#include <omp.h>
extern "C" {
// generalized winding number of points P (n*3) for triangles V[F]
void wind(const float*P,int n,const float*V,const int*F,int m,float*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){ double s=0; float px=P[i*3],py=P[i*3+1],pz=P[i*3+2];
  for(int k=0;k<m;k++){ const float*a=V+3*F[k*3],*b=V+3*F[k*3+1],*c=V+3*F[k*3+2]; float ax=a[0]-px,ay=a[1]-py,az=a[2]-pz,bx=b[0]-px,by=b[1]-py,bz=b[2]-pz,cx=c[0]-px,cy=c[1]-py,cz=c[2]-pz;
   float la=sqrtf(ax*ax+ay*ay+az*az),lb=sqrtf(bx*bx+by*by+bz*bz),lc=sqrtf(cx*cx+cy*cy+cz*cz);
   float det=ax*(by*cz-bz*cy)+ay*(bz*cx-bx*cz)+az*(bx*cy-by*cx); float den=la*lb*lc+(ax*bx+ay*by+az*bz)*lc+(bx*cx+by*cy+bz*cz)*la+(cx*ax+cy*ay+cz*az)*lb; s+=2*atan2f(det,den); }
  out[i]=(float)(s/(4*M_PI)); } }
static inline float ptri(const float*p,const float*a,const float*b,const float*c){
 float ab[3],ac[3],ap[3]; for(int i=0;i<3;i++){ab[i]=b[i]-a[i];ac[i]=c[i]-a[i];ap[i]=p[i]-a[i];}
 auto d=[](const float*x,const float*y){return x[0]*y[0]+x[1]*y[1]+x[2]*y[2];}; float d1=d(ab,ap),d2=d(ac,ap); float q[3]; auto ds=[&](){float s=0;for(int i=0;i<3;i++){float e=p[i]-q[i];s+=e*e;}return s;};
 if(d1<=0&&d2<=0){for(int i=0;i<3;i++)q[i]=a[i];return ds();} float bp[3];for(int i=0;i<3;i++)bp[i]=p[i]-b[i]; float d3=d(ab,bp),d4=d(ac,bp); if(d3>=0&&d4<=d3){for(int i=0;i<3;i++)q[i]=b[i];return ds();}
 float vc=d1*d4-d3*d2; if(vc<=0&&d1>=0&&d3<=0){float v=d1/(d1-d3);for(int i=0;i<3;i++)q[i]=a[i]+v*ab[i];return ds();} float cp[3];for(int i=0;i<3;i++)cp[i]=p[i]-c[i]; float d5=d(ab,cp),d6=d(ac,cp); if(d6>=0&&d5<=d6){for(int i=0;i<3;i++)q[i]=c[i];return ds();}
 float vb=d5*d2-d1*d6; if(vb<=0&&d2>=0&&d6<=0){float w=d2/(d2-d6);for(int i=0;i<3;i++)q[i]=a[i]+w*ac[i];return ds();} float va=d3*d6-d5*d4; if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){float w=(d4-d3)/((d4-d3)+(d5-d6));for(int i=0;i<3;i++)q[i]=b[i]+w*(c[i]-b[i]);return ds();}
 float dn=1.f/(va+vb+vc),v=vb*dn,w=vc*dn;for(int i=0;i<3;i++)q[i]=a[i]+ab[i]*v+ac[i]*w;return ds(); }
void dist(const float*P,int n,const float*V,const int*F,int m,float*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){ float b=1e30f; for(int k=0;k<m;k++) b=std::min(b,ptri(P+3*i,V+3*F[k*3],V+3*F[k*3+1],V+3*F[k*3+2])); out[i]=sqrtf(b); } }
}
