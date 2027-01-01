#include "shared.h"
typedef unsigned int32 u32;
static inline float flog2(float x){ int i=intbits(max(x,1e-30f)); float e=(float)((i>>23)-127); float m=floatbits((i&0x7fffff)|0x3f800000); 
  float p=((((-0.056570851f*m+0.44717955f)*m-1.4699568f)*m+2.8212026f)*m-1.7417939f); return e+p*1.44269504f; }
static inline float fexp2(float p){ p=clamp(p,-120.f,120.f); float fl=floor(p); float f=p-fl; float q=1.f+f*(0.69314718f+f*(0.24022651f+f*(0.05550411f+f*(0.00961813f+f*0.00133336f)))); return floatbits(intbits(q)+(((int)fl)<<23)); }
static inline float fpow(float x,float y){ return x<=0?0.f:fexp2(y*flog2(x)); }
static inline float fexp(float x){ return fexp2(x*1.44269504f); }
static inline float sat(float x){ return clamp(x,0.f,1.f); }
static inline uniform float satu(uniform float x){ return clamp(x,0.f,1.f); }
static inline float smooth(float a,float b,float x){ float t=sat((x-a)/(b-a)); return t*t*(3-2*t); }
static inline float lerpf(float a,float b,float t){ return a+(b-a)*t; }
static inline float fatan(float x){ float a=abs(x); float inv = a>1 ? 1.f/a : a; float s=inv*inv;
  float r=((-0.0464964749f*s+0.15931422f)*s-0.327622764f)*s*inv+inv; r = a>1 ? 1.57079637f-r : r; return x<0?-r:r; }
static inline u32 ih(int x,int y,int z){ u32 h=(u32)x*374761393u+(u32)y*668265263u+(u32)z*2246822519u; h=(h^(h>>13))*1274126177u; h=(h^(h>>15))*2654435761u; return h^(h>>16); }
static inline float hf(int x,int y,int z){ return (ih(x,y,z)&0xffffffu)*(1.f/16777215.f); }
// value noise with derivatives
static noinline float vnoised(float x,float y,float z,float &dx,float &dy,float &dz){
  float fx=floor(x),fy=floor(y),fz=floor(z); int i=(int)fx,j=(int)fy,k=(int)fz; float u=x-fx,v=y-fy,w=z-fz;
  float su=u*u*(3-2*u),sv=v*v*(3-2*v),sw=w*w*(3-2*w); float du=6*u*(1-u),dv=6*v*(1-v),dw=6*w*(1-w);
  float a=hf(i,j,k),b=hf(i+1,j,k),c=hf(i,j+1,k),d=hf(i+1,j+1,k),e=hf(i,j,k+1),f=hf(i+1,j,k+1),g=hf(i,j+1,k+1),h=hf(i+1,j+1,k+1);
  float k0=a,k1=b-a,k2=c-a,k3=e-a,k4=a-b-c+d,k5=a-c-e+g,k6=a-b-e+f,k7=-a+b+c-d+e-f-g+h;
  dx=du*(k1+k4*sv+k6*sw+k7*sv*sw); dy=dv*(k2+k5*sw+k4*su+k7*sw*su); dz=dw*(k3+k6*su+k5*sv+k7*su*sv);
  return k0+k1*su+k2*sv+k3*sw+k4*su*sv+k5*sv*sw+k6*sw*su+k7*su*sv*sw; }
static inline float vnoise(float x,float y,float z){ float a,b,c; return vnoised(x,y,z,a,b,c); }
export uniform float noise_test(uniform float x){ return reduce_add(vnoise(x,0.f,0.f))/programCount; }
export void fbm3(uniform const float x[],uniform const float y[],uniform const float z[],uniform int n,uniform int oct,uniform float lac,uniform float gain,uniform float out[]){
  foreach(i=0...n){ float a=.5f,s=0,f=1,nrm=0; for(uniform int o=0;o<oct;o++){ s+=a*vnoise(x[i]*f+o*17.3f,y[i]*f+o*9.1f,z[i]*f-o*5.7f); nrm+=a; a*=gain; f*=lac; } out[i]=s/nrm; } }

static inline u32 packn(float x,float y,float z){ float s=1.f/(abs(x)+abs(y)+abs(z)+1e-9f); float a=x*s,b=y*s; if(z<0){ float a2=(1-abs(b))*(a>=0?1.f:-1.f); float b2=(1-abs(a))*(b>=0?1.f:-1.f); a=a2;b=b2; }
  u32 u=(u32)(clamp(a*.5f+.5f,0.f,1.f)*65535.f+.5f), v=(u32)(clamp(b*.5f+.5f,0.f,1.f)*65535.f+.5f); return u|(v<<16); }
static inline void unpackn(u32 p,float &x,float &y,float &z){ x=(float)(p&0xffffu)*(2.f/65535.f)-1; y=(float)(p>>16)*(2.f/65535.f)-1; z=1-abs(x)-abs(y); float t=max(-z,0.f); x+= x>=0?-t:t; y+= y>=0?-t:t; }
static inline u32 packc(float r,float g,float b){ return (u32)(sqrt(sat(r))*1023.f+.5f)|((u32)(sqrt(sat(g))*1023.f+.5f)<<10)|((u32)(sqrt(sat(b))*1023.f+.5f)<<20); }
static inline void unpackc(u32 p,float &r,float &g,float &b){ r=(p&1023u)*(1.f/1023.f); g=((p>>10)&1023u)*(1.f/1023.f); b=((p>>20)&1023u)*(1.f/1023.f); r*=r;g*=g;b*=b; }

// ---- the world curled into a ball of radius 1/k that touches the flat one at the origin: distances from there become angles, heights stay heights
static inline void bendp(float &x,float &y,float &z,uniform float k,float &cs,float &sn){
  float r=sqrt(x*x+z*z+1e-12f); float th=r*k; float far=sat((3.10f-th)*3.f); float u=th>3.10f?3.10f/th:1.f; th*=u; float t2=th*th;
  float S=1.f+t2*(-1.f/6+t2*(1.f/120+t2*(-1.f/5040+t2*(1.f/362880+t2*(-1.f/39916800+t2*(1.f/6227020800.f)))))); float V=.5f+t2*(-1.f/24+t2*(1.f/720+t2*(-1.f/40320+t2*(1.f/3628800+t2*(-1.f/479001600.f)))));
  cs=1-t2*V; sn=th*S; float h=y*far; float q=u*S*(1+h*k); y=h*cs-r*u*th*V; x*=q; z*=q; }
// ---- vertex stage: object -> world
export void xf_world(uniform int nv, uniform const float px[],uniform const float py[],uniform const float pz[],uniform const float nx[],uniform const float ny[],uniform const float nz[],
  uniform const float cr[],uniform const float cg[],uniform const float cb[],uniform const float flex[],uniform const float birth[],uniform const float cx[],uniform const float cy[],uniform const float cz[],
  uniform bool grow, uniform const float M[], uniform const GMat &m, uniform const GEnv &e, uniform bool wantobj,
  uniform float wx[],uniform float wy[],uniform float wz[],uniform u32 nrm[],uniform u32 col[],uniform float ox[],uniform float oy[],uniform float oz[]){
  uniform float a=M[0],b=M[1],c=M[2],tx=M[3],d=M[4],ee=M[5],f=M[6],ty=M[7],g=M[8],h=M[9],k=M[10],tz=M[11];
  uniform float c00=ee*k-f*h,c01=f*g-d*k,c02=d*h-ee*g,c10=c*h-b*k,c11=a*k-c*g,c12=b*g-a*h,c20=b*f-c*ee,c21=c*d-a*f,c22=a*ee-b*d;
  uniform float det=a*c00+b*c01+c*c02; uniform float sg=det<0?-1.f:1.f;
  uniform float tr=M[12]*m.tint[0],tg=M[13]*m.tint[1],tb=M[14]*m.tint[2],ph=M[15];
  uniform float scl=sqrt(a*a+d*d+g*g); uniform bool ball=e.bend[0]>0 && (m.flags&32768)==0;
  foreach(i=0...nv){ float x=px[i],y=py[i],z=pz[i];
    if(grow){ float q=sat((m.g-birth[i])/m.gw); q=q*q*(3-2*q); if(e.gap[4]>0){ float gx=a*cx[i]+b*cy[i]+c*cz[i]+tx-e.gap[0],gy=d*cx[i]+ee*cy[i]+f*cz[i]+ty-e.gap[1],gz=g*cx[i]+h*cy[i]+k*cz[i]+tz-e.gap[2]; q*=smooth(e.gap[3],e.gap[4],sqrt(gx*gx+gy*gy+gz*gz)); } x=cx[i]+(x-cx[i])*q; y=cy[i]+(y-cy[i])*q; z=cz[i]+(z-cz[i])*q; }
    float X=a*x+b*y+c*z+tx,Y=d*x+ee*y+f*z+ty,Z=g*x+h*y+k*z+tz;
    if(m.wamp>0){ float w=flex[i]*m.wamp; float s=sin(e.time*m.wfreq+X*.35f+Z*.27f+ph*6.28f)+.5f*sin(e.time*m.wfreq*2.3f+X*.9f-Z*.7f+ph*9.f); X+=w*s; Z+=w*.5f*s; Y-=w*.15f*abs(s); }
    if(m.curv!=0){ float qx=X-e.curvx,qz=Z-e.curvz; Y-=(qx*qx+qz*qz)*m.curv; }
    float Nx=nx[i],Ny=ny[i],Nz=nz[i]; float A=(c00*Nx+c01*Ny+c02*Nz)*sg,B=(c10*Nx+c11*Ny+c12*Nz)*sg,C=(c20*Nx+c21*Ny+c22*Nz)*sg;
    if(ball){ float qx=X-e.bend[1],qy=Y-e.bend[2],qz=Z-e.bend[3]; float cs,sk; bendp(qx,qy,qz,e.bend[0],cs,sk); X=qx+e.bend[1];Y=qy+e.bend[2];Z=qz+e.bend[3]; // sk = sin/r: the normal turns with the ground
      float hx=X-e.bend[1],hz=Z-e.bend[3]; float ih=rsqrt(hx*hx+hz*hz+1e-12f); hx*=ih; hz*=ih; float nr=A*hx+C*hz; float w=nr*(cs-1)+B*sk; B=B*cs-nr*sk; A+=hx*w; C+=hz*w; }
    wx[i]=X;wy[i]=Y;wz[i]=Z; nrm[i]=packn(A,B,C); col[i]=packc(cr[i]*tr,cg[i]*tg,cb[i]*tb);
    if(wantobj){ ox[i]=px[i]*scl+ph*13.7f; oy[i]=py[i]*scl; oz[i]=pz[i]*scl; } } }

export void project(uniform int n,uniform const float wx[],uniform const float wy[],uniform const float wz[],uniform const GView &v,uniform float sx[],uniform float sy[],uniform float rw[]){
  foreach(i=0...n){ float x=wx[i]-v.eye[0],y=wy[i]-v.eye[1],z=wz[i]-v.eye[2]; float a=x*v.R[0]+y*v.R[1]+z*v.R[2],b=x*v.U[0]+y*v.U[1]+z*v.U[2],c=x*v.F[0]+y*v.F[1]+z*v.F[2];
    float q= c>v.nearz ? 1.f/c : -1.f; sx[i]=v.cx+a*q*v.f+v.lensx; sy[i]=v.cy-b*q*v.f-v.lensy; rw[i]=q; if(q<0){ sx[i]=c; } } }
export void project_sh(uniform int n,uniform const float wx[],uniform const float wy[],uniform const float wz[],uniform const GShadow &v,uniform float sx[],uniform float sy[],uniform float rw[]){
  uniform float h=v.N*.5f;
  foreach(i=0...n){ float x=wx[i]-v.eye[0],y=wy[i]-v.eye[1],z=wz[i]-v.eye[2]; float a=x*v.R[0]+y*v.R[1]+z*v.R[2],b=x*v.U[0]+y*v.U[1]+z*v.U[2],c=x*v.F[0]+y*v.F[1]+z*v.F[2];
    if(v.persp){ float q=c>.05f?1.f/c:-1.f; sx[i]=h+a*q*v.s; sy[i]=h+b*q*v.s; rw[i]=q; } else { sx[i]=h+a*v.s; sy[i]=h+b*v.s; rw[i]=max(v.zfar-c,1e-4f); } } }

// ---- triangle setup: cull, return survivors + list needing near clip
export uniform int tri_setup(uniform const u32 idx[],uniform u32 base,uniform int nt,uniform const float sx[],uniform const float sy[],uniform const float rw[],uniform int W,uniform int H,uniform int cull,uniform u32 surv[],uniform u32 clipl[],uniform int &nclip){
  uniform int ns=0,nc=0;
  foreach(t=0...nt){ int a=idx[t*3]+base,b=idx[t*3+1]+base,c=idx[t*3+2]+base; float r0=rw[a],r1=rw[b],r2=rw[c]; int neg=(r0<0?1:0)+(r1<0?1:0)+(r2<0?1:0);
    cif(neg==0){ float x0=sx[a],x1=sx[b],x2=sx[c],y0=sy[a],y1=sy[b],y2=sy[c]; float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0);
      float xm=min(x0,min(x1,x2)),xM=max(x0,max(x1,x2)),ym=min(y0,min(y1,y2)),yM=max(y0,max(y1,y2));
      bool ok = xM>0 && yM>0 && xm<W && ym<H && abs(ar)>1e-7f; if(cull!=0) ok = ok && (ar*cull<0);
      ok = ok && (floor(xM-.5f)>=ceil(xm-.5f)) && (floor(yM-.5f)>=ceil(ym-.5f));
      cif(ok) ns+=packed_store_active(&surv[ns],(int)t); }
    else { cif(neg<3) nc+=packed_store_active(&clipl[nc],(int)t); } }
  nclip=nc; return ns; }

static inline void tri_fill(uniform float x0,uniform float y0,uniform float z0,uniform float x1,uniform float y1,uniform float z1,uniform float x2,uniform float y2,uniform float z2,uniform int W,uniform int H,uniform float zb[],uniform u32 vb[],uniform u32 id,uniform bool wid){
  uniform float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(ar<0){ uniform float t=x1;x1=x2;x2=t;t=y1;y1=y2;y2=t;t=z1;z1=z2;z2=t; ar=-ar; } if(ar<1e-9f) return;
  uniform float ia=1.f/ar; uniform float dzx=((z1-z0)*(y2-y0)-(z2-z0)*(y1-y0))*ia, dzy=((z2-z0)*(x1-x0)-(z1-z0)*(x2-x0))*ia; uniform float zm=max(z0,max(z1,z2));
  // very long triangles (a bench running past the lens) need double precision, or their depth leaks through whatever stands in front
  uniform bool big=max(max(abs(x0),max(abs(x1),abs(x2))),max(abs(y0),max(abs(y1),abs(y2))))>2600.f; uniform double GX=0,GY=0;
  if(big){ uniform double X1=x1,X2=x2,Y1=y1,Y2=y2,Q1=z1,Q2=z2; X1=X1-x0; X2=X2-x0; Y1=Y1-y0; Y2=Y2-y0; Q1=Q1-z0; Q2=Q2-z0; uniform double D=X1*Y2-X2*Y1; GX=(Q1*Y2-Q2*Y1)/D; GY=(Q2*X1-Q1*X2)/D; dzx=(uniform float)GX; }
  uniform int ym=max(0,(uniform int)ceil(min(y0,min(y1,y2))-.5f)), yM=min(H-1,(uniform int)floor(max(y0,max(y1,y2))-.5f));
  // edges: inside when A*x+B*y+C>=0
  uniform float A0=y0-y1,B0=x1-x0,A1=y1-y2,B1=x2-x1,A2=y2-y0,B2=x0-x2; uniform float C0=-(A0*x0+B0*y0),C1=-(A1*x1+B1*y1),C2=-(A2*x2+B2*y2);
  uniform float i0=abs(A0)>1e-6f?-1.f/A0:0,i1=abs(A1)>1e-6f?-1.f/A1:0,i2=abs(A2)>1e-6f?-1.f/A2:0;
  for(uniform int y=ym;y<=yM;y++){ uniform float yc=y+.5f; uniform float xl=.5f,xr=W-.5f; uniform float e0=B0*yc+C0,e1=B1*yc+C1,e2=B2*yc+C2;
    if(A0>1e-6f) xl=max(xl,e0*i0); else if(A0<-1e-6f) xr=min(xr,e0*i0); else if(e0<-1e-3f) continue;
    if(A1>1e-6f) xl=max(xl,e1*i1); else if(A1<-1e-6f) xr=min(xr,e1*i1); else if(e1<-1e-3f) continue;
    if(A2>1e-6f) xl=max(xl,e2*i2); else if(A2<-1e-6f) xr=min(xr,e2*i2); else if(e2<-1e-3f) continue;
    if(!(xl<=xr+1.f)) continue; uniform int a=max(0,(uniform int)ceil(xl-.5f-1e-4f)), b=min(W-1,(uniform int)floor(xr-.5f+1e-4f)); if(a>b) continue;
    uniform float z=big?(uniform float)(z0+GX*((uniform double)(a+.5f)-x0)+GY*((uniform double)yc-y0)):z0+dzx*(a+.5f-x0)+dzy*(yc-y0); uniform float * uniform zr=zb+y*W; uniform u32 * uniform vr=vb+y*W;
    for(uniform int x=a;x<=b;x+=programCount){ varying int xi=x+programIndex; varying float zz=min(z+dzx*(xi-a),zm); varying float old=zr[xi]; 
      if(xi<=b && zz>old){ zr[xi]=zz; if(wid) vr[xi]=id; } } } }
export void raster(uniform const u32 idx[],uniform u32 base,uniform const u32 surv[],uniform int ns,uniform const float sx[],uniform const float sy[],uniform const float rw[],uniform int W,uniform int H,uniform float zb[],uniform u32 vb[],uniform u32 idb,uniform bool wid){
  for(uniform int q=0;q<ns;q++){ uniform u32 t=surv[q]; uniform u32 a=idx[t*3]+base,b=idx[t*3+1]+base,c=idx[t*3+2]+base;
    tri_fill(sx[a],sy[a],rw[a],sx[b],sy[b],rw[b],sx[c],sy[c],rw[c],W,H,zb,vb,idb+t,wid); } }

static noinline float shsample(uniform const GShadow &s,uniform const float map[],float x,float y,float z,float nx,float ny,float nz){
  float X=x+nx*s.nbias-s.eye[0],Y=y+ny*s.nbias-s.eye[1],Z=z+nz*s.nbias-s.eye[2]; float a=X*s.R[0]+Y*s.R[1]+Z*s.R[2],b=X*s.U[0]+Y*s.U[1]+Z*s.U[2],c=X*s.F[0]+Y*s.F[1]+Z*s.F[2];
  uniform float h=s.N*.5f; float u,v,val; if(s.persp){ float q=1.f/max(c,.05f); u=h+a*q*s.s; v=h+b*q*s.s; val=q*(1+s.bias); } else { u=h+a*s.s; v=h+b*s.s; val=s.zfar-c+s.bias; }
  u-=.5f; v-=.5f; float fu=floor(u),fv=floor(v); int i=(int)fu,j=(int)fv; bool ins=i>=0&&j>=0&&i<s.N-1&&j<s.N-1; if(s.persp) ins=ins&&c>.05f; i=ins?i:0; j=ins?j:0; u-=fu; v-=fv; int k=j*s.N+i;
  float p=val>=map[k]?1.f:0.f,q2=val>=map[k+1]?1.f:0.f,r=val>=map[k+s.N]?1.f:0.f,t=val>=map[k+s.N+1]?1.f:0.f;
  float o=(p*(1-u)+q2*u)*(1-v)+(r*(1-u)+t*u)*v; return ins?o:1.f; }

// A frame blends only a few shadows, each from a slightly different sun: far from what casts them they stand apart like a fan.
// So each one is spread by itself as well, by pen times the distance to what blocks the light. rot: 0..1, another one for every pixel
static noinline float shsoft(uniform const GShadow &s,uniform const float map[],float x,float y,float z,float nx,float ny,float nz,float rot){
  float mid=shsample(s,map,x,y,z,nx,ny,nz);
  float X=x+nx*s.nbias-s.eye[0],Y=y+ny*s.nbias-s.eye[1],Z=z+nz*s.nbias-s.eye[2]; float a=X*s.R[0]+Y*s.R[1]+Z*s.R[2],b=X*s.U[0]+Y*s.U[1]+Z*s.U[2],c=X*s.F[0]+Y*s.F[1]+Z*s.F[2];
  uniform float h=s.N*.5f,R0=.30f; float val=s.zfar-c+s.bias+.006f; float il=rsqrt(nx*nx+ny*ny+nz*nz+1e-12f);
  float nc=min((nx*s.F[0]+ny*s.F[1]+nz*s.F[2])*il,-.25f); float ga=(nx*s.R[0]+ny*s.R[1]+nz*s.R[2])*il/nc,gb=(nx*s.U[0]+ny*s.U[1]+nz*s.U[2])*il/nc; // the surface goes on as a plane round the point
  float sum=0,n=0; for(uniform int i=0;i<8;i++){ uniform float q=R0*sqrt((i+.5f)/8.f); float an=i*2.399963f+rot*6.2831853f; float da=q*cos(an),db=q*sin(an); int u=(int)(h+(a+da)*s.s),w=(int)(h+(b+db)*s.s);
    cif(u>=0&&w>=0&&u<s.N&&w<s.N){ float d=map[w*s.N+u]-(val+ga*da+gb*db); if(d>.012f){ sum+=d; n+=1; } } }
  float r=n>0?min(s.pen*sum/max(n,1.f),R0):0.f; float o=mid;
  cif(r*s.s>1.5f){ float lit=0; for(uniform int i=0;i<10;i++){ uniform float q=sqrt((i+.5f)/10.f); float an=i*2.399963f+rot*37.699112f; float da=r*q*cos(an),db=r*q*sin(an); int u=(int)(h+(a+da)*s.s),w=(int)(h+(b+db)*s.s);
      bool ins=u>=0&&w>=0&&u<s.N&&w<s.N; int k=ins?w*s.N+u:0; lit+=(!ins||val+ga*da+gb*db>=map[k])?1.f:0.f; } o=lit*.1f; }
  return o; }

// dual paraboloid sky: tex = 2 * N*N * 3 (upper, lower)
static noinline void skytex(uniform const float t[],uniform int N,float dx,float dy,float dz,float &r,float &g,float &b){
  float q=1.f/(1+abs(dy)); float u=(dx*q*.5f+.5f)*(N-1),v=(dz*q*.5f+.5f)*(N-1); float fu=clamp(floor(u),0.f,N-2.f),fv=clamp(floor(v),0.f,N-2.f); u-=fu;v-=fv; int k=((int)fv*N+(int)fu)+(dy<0?N*N:0); k*=3; uniform int N3=N*3;
  float w0=(1-u)*(1-v),w1=u*(1-v),w2=(1-u)*v,w3=u*v;
  r=t[k]*w0+t[k+3]*w1+t[k+N3]*w2+t[k+N3+3]*w3; g=t[k+1]*w0+t[k+4]*w1+t[k+N3+1]*w2+t[k+N3+4]*w3; b=t[k+2]*w0+t[k+5]*w1+t[k+N3+2]*w2+t[k+N3+5]*w3; }

static inline void airlight(uniform const GEnv &e,uniform const float eye[],float dx,float dy,float dz,float L,float &r,float &g,float &b){
  for(uniform int j=0;j<e.nl;j++){ if(e.lf[j]<=0) continue; uniform float qx=e.lp[j*3]-eye[0],qy=e.lp[j*3+1]-eye[1],qz=e.lp[j*3+2]-eye[2];
    float bb=qx*dx+qy*dy+qz*dz; uniform float q2=qx*qx+qy*qy+qz*qz; float d=sqrt(max(q2-bb*bb,0.f)+e.lr[j]*e.lr[j]); float id=1.f/d;
    float s=(fatan((L-bb)*id)+fatan(bb*id))*id*e.lf[j]; float w=sat(1.f-d/ max(e.lrange[j],1e-3f)); s*=w*w; r+=e.lc[j*3]*s; g+=e.lc[j*3+1]*s; b+=e.lc[j*3+2]*s; } }

// ---- surface patterns, in object space: k scales the colour, (gx,gy,gz) tilts the normal. All fade out before they can shimmer.
// 1 wood grain along y  2 plaster  3 meadow (world space)  4 cobbles  5 bark  6 ribbed knit  7 bricks  8 rock strata  9 woven cloth  10 wood grain along x  11 wood grain along z
static inline float tri1(float x){ float f=x-floor(x); return abs(f*2-1); }
static noinline void cells(float x,float y,float &d1,float &d2,float &id,float &vx,float &vy){ // nearest and second nearest pebble centre
  float fx=floor(x),fy=floor(y); d1=9;d2=9;id=0;vx=0;vy=0; for(uniform int j=-1;j<=1;j++) for(uniform int i=-1;i<=1;i++){ int a=(int)fx+i,b=(int)fy+j; float px=fx+i+.18f+.64f*hf(a,b,3),py=fy+j+.18f+.64f*hf(a,b,7); float qx=x-px,qy=y-py; float d=qx*qx+qy*qy; if(d<d1){ d2=d1; d1=d; id=hf(a,b,11); vx=qx; vy=qy; } else if(d<d2) d2=d; } d1=sqrt(d1); d2=sqrt(d2); }
static noinline void pattern(int pt,float x,float y,float z,float nx,float ny,float nz,float px,float &k,float &kr,float &kb,float &gx,float &gy,float &gz){
  k=1;kr=1;kb=1;gx=gy=gz=0; float a,b,c;
  cif(pt==1||pt==10||pt==11){ float u=pt==1?x:pt==10?y:x, w=pt==1?z:pt==10?z:y, l=pt==1?y:pt==10?x:z; float f1=sat(1.5f-px*26.f); float n=vnoised(u*13.f,l*1.3f,w*13.f,a,b,c); float m=vnoise(u*44.f+n*2.f,l*2.2f,w*44.f); float q=((n-.5f)*.55f+(m-.5f)*.45f)*f1; k=1+q*.62f; float g=(a*.7f)*f1*.10f,h=(c*.7f)*f1*.10f; if(pt==1){gx=g;gz=h;} else if(pt==10){gy=g;gz=h;} else {gx=g;gy=h;} }
  else cif(pt==2){ float f1=sat(1.6f-px*3.f),f2=sat(1.6f-px*30.f); float n=vnoised(x*1.3f,y*1.3f,z*1.3f,a,b,c); float d,e_,f; float m=vnoised(x*15.f,y*15.f,z*15.f,d,e_,f); k=1+(n-.5f)*.20f*f1+(m-.5f)*.12f*f2; gx=(a*.05f*f1+d*.055f*f2);gy=(b*.05f*f1+e_*.055f*f2);gz=(c*.05f*f1+f*.055f*f2); }
  else cif(pt==3){ float n0=vnoise(x*.045f,3.f,z*.045f),n1=vnoised(x*.33f,0.f,z*.33f,a,b,c); float f2=sat(1.6f-px*5.f),f3=sat(1.6f-px*26.f); float d,e_,f; float n2=vnoised(x*2.3f,0.f,z*2.3f,d,e_,f); float n3=vnoise(x*12.f,0.f,z*12.f); k=1+(n0-.5f)*.34f+(n1-.5f)*.26f+(n2-.5f)*.34f*f2+(n3-.5f)*.40f*f3; float hue=(n0-.5f)*.9f+(n1-.5f)*.5f; kr=1+hue*.42f; kb=1-hue*.38f; gx=a*.03f+d*.12f*f2; gz=c*.03f+f*.12f*f2; }
  else cif(pt==4){ float d1,d2,id,vx,vy; cells(x*2.6f,z*2.6f,d1,d2,id,vx,vy); float f1=sat(1.7f-px*3.4f); float gap=smooth(.02f,.20f,d2-d1); k=lerpf(1.f,(.42f+.58f*gap)*(.80f+.42f*id),f1)*(1+(vnoise(x*14.f,0.f,z*14.f)-.5f)*.22f*sat(1.6f-px*22.f)); kr=1+(id-.5f)*.12f*f1; kb=1-(id-.5f)*.14f*f1; float w=f1*.85f*smooth(.62f,.05f,d2-d1)*gap+f1*.25f; gx=-vx*w; gz=-vy*w; }
  else cif(pt==5){ float f1=sat(1.6f-px*7.f); float n=vnoised(x*4.2f,y*.75f,z*4.2f,a,b,c); float d,e_,f; float m=vnoised(x*11.f,y*2.2f,z*11.f,d,e_,f); float r=abs(n*2-1); k=1+((r-.45f)*.95f+(m-.5f)*.40f)*f1; float s=n>.5f?1.f:-1.f; gx=-(a*s*.42f+d*.12f)*f1; gz=-(c*s*.42f+f*.12f)*f1; gy=-(b*s*.10f)*f1; }
  else cif(pt==6){ float f1=sat(1.7f-px*20.f); float s=y*13.f; float r=tri1(s); r=r*r*(3-2*r); k=1+(r-.55f)*.55f*f1; float sg=(s-floor(s))<.5f?-1.f:1.f; gy=-sg*.55f*f1*(1-abs(r*2-1)*.4f); }
  else cif(pt==7){ float f1=sat(1.7f-px*8.f); float u=abs(nx)>abs(nz)?z:x; float v=y*9.f; float row=floor(v); u=u*4.2f+ (row*.5f-floor(row*.5f)); float cu=u-floor(u),cv=v-row; float e1=min(cu,1-cu)*2.1f,e2=min(cv,1-cv); float m=smooth(.04f,.13f,min(e1,e2)); float id=hf((int)floor(u),(int)row,5); k=lerpf(1.f,lerpf(1.45f,.72f+.56f*id,m),f1); kr=1+(id-.5f)*.18f*m*f1; float t=(1-m)*0+ (cv<.16f?1.f:cv>.84f?-1.f:0.f)*f1*.5f; gy=-t; }
  else cif(pt==8){ float f1=sat(1.6f-px*1.2f),f2=sat(1.6f-px*7.f); float n=vnoised(x*.55f,y*1.5f,z*.55f,a,b,c); float d,e_,f; float m=vnoised(x*3.1f,y*5.f,z*3.1f,d,e_,f); k=1+(n-.5f)*.45f*f1+(m-.5f)*.35f*f2; gx=(a*.28f*f1+d*.20f*f2);gy=(b*.30f*f1+e_*.18f*f2);gz=(c*.28f*f1+f*.20f*f2); }
  else cif(pt==9){ float f1=sat(1.7f-px*46.f),f2=sat(1.6f-px*9.f); float u=(abs(nx)>abs(nz)?z:x)*46.f,v=y*46.f; float p=tri1(u*.5f+floor(v)*.5f),q=tri1(v); float n=vnoised(x*7.f,y*7.f,z*7.f,a,b,c); k=1+((p-.5f)*.16f+(q-.5f)*.16f)*f1+(n-.5f)*.16f*f2; float su=(v-floor(v))<.5f?1.f:-1.f; gy=su*.16f*f1+b*.05f*f2; gx=a*.05f*f2; gz=c*.05f*f2; } }
// ---- near occlusion with bounced light: things close by block the sky's light and hand on their own colour instead (read from the previous sub-sample)
static noinline void nearlight(uniform const GView &v,uniform const GEnv &e,uniform const float zb[],uniform const float prev[],uniform bool hasprev,uniform int seed,int xi,uniform int yi,float Px,float Py,float Pz,float nx,float ny,float nz,float depth,float &occ,float &gr,float &gg,float &gb){
  uniform int W=v.W; uniform int H=v.H; uniform int P=W*H; uniform float iv=1.f/v.f; occ=0;gr=0;gg=0;gb=0; float R=min(e.ssr*v.f/depth,H*.20f); if(R<1.5f) return; float Rw=R*depth*iv; float iR2=1.f/(Rw*Rw);
  float q=.06711056f*xi+.00583715f*yi; q=52.9829189f*(q-floor(q)); float h=q-floor(q); float h2=hf(xi,yi,1); uniform float sa=seed*.754877666f,sb=seed*.569840291f; h=h+sa; h-=floor(h); h2=h2+sb; h2-=floor(h2);
  for(uniform int i=0;i<7;i++){ float u=(i+h2)*(1.f/7); float r=R*(.06f+.94f*u*sqrt(u)); float a=6.2831853f*(h+i*.381966f); int X=xi+(int)floor(cos(a)*r+.5f),Y=yi+(int)floor(sin(a)*r+.5f); if(X<0||Y<0||X>=W||Y>=H) continue; int k=Y*W+X; float zz=zb[k]; if(zz<=1e-6f) continue; float d=1.f/zz; float ax=(X+.5f-v.cx-v.lensx)*iv,ay=(v.cy-Y-.5f-v.lensy)*iv;
    float vx=v.eye[0]+(v.F[0]+v.R[0]*ax+v.U[0]*ay)*d-Px,vy=v.eye[1]+(v.F[1]+v.R[1]*ax+v.U[1]*ay)*d-Py,vz=v.eye[2]+(v.F[2]+v.R[2]*ax+v.U[2]*ay)*d-Pz; float d2=vx*vx+vy*vy+vz*vz; float c=(vx*nx+vy*ny+vz*nz)*rsqrt(d2+1e-9f); float w=sat(1.f-d2*iR2*.8f); float o=sat(c*1.15f-.10f)*w; occ+=o; if(hasprev){ float x0=prev[k],x1=prev[k+P],x2=prev[k+2*P]; float mx=max(x0,max(x1,x2)); float s=mx>3.f?3.f/mx:1.f; o*=s; gr+=x0*o;gg+=x1*o;gb+=x2*o; } }
  occ*=(1.f/7); gr*=(1.f/7);gg*=(1.f/7);gb*=(1.f/7); }

export void shade(uniform const GView &v,uniform const GEnv &e,uniform const GShadow &ks,uniform const float kmap[],uniform const GShadow &as,uniform const float amap[],uniform const u32 vb[],uniform const float zb[],
  uniform const u32 tri[],uniform const unsigned int16 tmat[],uniform const GMat mats[],uniform const float sx[],uniform const float sy[],uniform const float rw[],uniform const u32 nrm[],uniform const u32 col[],uniform const float emv[],
  uniform const float ox[],uniform const float oy[],uniform const float oz[],uniform const float skA[],uniform const float skB[],uniform int skN,uniform const float refl[],uniform int rW,uniform int rH,uniform const float prev[],uniform bool hasprev,uniform int seed,uniform float outp[]){
  uniform int W=v.W,H=v.H; uniform float iv=1.f/v.f;
  for(uniform int y=0;y<H;y++){ foreach(x=0...W){ uniform int row=y*W; u32 id=vb[row+x]; float pxl=x+.5f; uniform float pyl=y+.5f;
    float ax=(pxl-v.cx-v.lensx)*iv; float ay=(v.cy-pyl-v.lensy)*iv;
    float dx=v.F[0]+v.R[0]*ax+v.U[0]*ay,dy=v.F[1]+v.R[1]*ax+v.U[1]*ay,dz=v.F[2]+v.R[2]*ax+v.U[2]*ay; float dl=sqrt(dx*dx+dy*dy+dz*dz); float il=1.f/dl; 
    float r=0,g=0,b=0,L=e.farz; float ux=dx*il,uy=dy*il,uz=dz*il; float fk=1,dk_=0,dw_=0;
    cif(id!=0){ u32 t=id-1; int i0=tri[t*3],i1=tri[t*3+1],i2=tri[t*3+2]; int mi=tmat[t];
      float x0=sx[i0],y0=sy[i0],x1=sx[i1],y1=sy[i1],x2=sx[i2],y2=sy[i2],w0=rw[i0],w1=rw[i1],w2=rw[i2];
      float ar=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); float ia=1.f/(abs(ar)<1e-12f?1e-12f:ar); float b1=((pxl-x0)*(y2-y0)-(x2-x0)*(pyl-y0))*ia,b2=((x1-x0)*(pyl-y0)-(pxl-x0)*(y1-y0))*ia; b1=sat(b1); b2=clamp(b2,0.f,1-b1); float b0=1-b1-b2;
      float z=zb[row+x]; float p0=b0*w0,p1=b1*w1,p2=b2*w2; float is=1.f/(p0+p1+p2); p0*=is;p1*=is;p2*=is;
      float depth=1.f/z; float Px=v.eye[0]+dx*depth,Py=v.eye[1]+dy*depth,Pz=v.eye[2]+dz*depth; L=dl*depth;
      float ax0,ay0,az0,ax1,ay1,az1,ax2,ay2,az2; unpackn(nrm[i0],ax0,ay0,az0);unpackn(nrm[i1],ax1,ay1,az1);unpackn(nrm[i2],ax2,ay2,az2);
      float l0=rsqrt(ax0*ax0+ay0*ay0+az0*az0)*p0,l1=rsqrt(ax1*ax1+ay1*ay1+az1*az1)*p1,l2=rsqrt(ax2*ax2+ay2*ay2+az2*az2)*p2;
      float nx=ax0*l0+ax1*l1+ax2*l2,ny=ay0*l0+ay1*l1+ay2*l2,nz=az0*l0+az1*l1+az2*l2; float nl=rsqrt(nx*nx+ny*ny+nz*nz+1e-12f); nx*=nl;ny*=nl;nz*=nl;
      int fl=mats[mi].flags; if((fl&257)==1 && nx*ux+ny*uy+nz*uz>0){ nx=-nx;ny=-ny;nz=-nz; }
      float r0,g0,bb0,r1,g1,bb1,r2,g2,bb2; unpackc(col[i0],r0,g0,bb0);unpackc(col[i1],r1,g1,bb1);unpackc(col[i2],r2,g2,bb2);
      float ar_=r0*p0+r1*p1+r2*p2,ag=g0*p0+g1*p1+g2*p2,ab=bb0*p0+bb1*p1+bb2*p2; float em=(emv[i0]*p0+emv[i1]*p1+emv[i2]*p2)*mats[mi].em;
      float namp=mats[mi].namp;
      cif(namp>0 && (fl&7680)==0){ float s=mats[mi].nscale; float o0=(ox[i0]*p0+ox[i1]*p1+ox[i2]*p2)*s,o1=(oy[i0]*p0+oy[i1]*p1+oy[i2]*p2)*s,o2=(oz[i0]*p0+oz[i1]*p1+oz[i2]*p2)*s;
        float ddx,ddy,ddz,ex,ey,ez; float n1=vnoised(o0,o1*1.7f,o2,ddx,ddy,ddz); float n2=vnoised(o0*3.1f+7.f,o1*4.3f,o2*3.1f,ex,ey,ez); float fade=sat(1.6f-L*iv*s*2.2f); float n=(n1-.5f)+(n2-.5f)*.6f; n*=fade;
        float k=1+namp*n*1.6f; ar_*=k;ag*=k;ab*=k; float bk=mats[mi].nbump*fade; nx-=(ddx+ex*.8f)*bk; ny-=(ddy+ey*.8f)*bk; nz-=(ddz+ez*.8f)*bk; nl=rsqrt(nx*nx+ny*ny+nz*nz+1e-12f); nx*=nl;ny*=nl;nz*=nl; }
      int pt=(fl>>9)&15; cif(pt!=0 && namp>0){ float s=mats[mi].nscale*(1.f/6); float oa=ox[i0],ob=oy[i0],oc=oz[i0]; float o0=(oa*p0+ox[i1]*p1+ox[i2]*p2)*s,o1=(ob*p0+oy[i1]*p1+oy[i2]*p2)*s,o2=(oc*p0+oz[i1]*p1+oz[i2]*p2)*s;
        float e1x=ox[i1]-oa,e1y=oy[i1]-ob,e1z=oz[i1]-oc,e2x=ox[i2]-oa,e2y=oy[i2]-ob,e2z=oz[i2]-oc; float fx=e1y*e2z-e1z*e2y,fz=e1x*e2y-e1y*e2x; // which way this face points on the object itself
        float k,kr,kb,gx,gy,gz; pattern(pt,o0,o1,o2,fx,ny,fz,L*iv*s,k,kr,kb,gx,gy,gz); k=max(1+(k-1)*namp,.05f); kr=1+(kr-1)*namp; kb=1+(kb-1)*namp; ar_*=k*kr;ag*=k;ab*=k*kb;
        float ys=mats[mi].g,yc=mats[mi].gw; if(ys==0 && yc==0) yc=1; float bk=mats[mi].nbump; float wx_=(gx*yc+gz*ys)*bk,wz_=(gz*yc-gx*ys)*bk; nx-=wx_;ny-=gy*bk;nz-=wz_; nl=rsqrt(nx*nx+ny*ny+nz*nz+1e-12f); nx*=nl;ny*=nl;nz*=nl; }
      float wvk=0; cif(e.wave[3]>0 && (fl&16384)==0){ float wx0=Px-e.wave[0],wz0=Pz-e.wave[1]; float dw=sqrt(wx0*wx0+wz0*wz0+1e-6f)-e.wave[2]; float gk=smooth(0.f,1.f,dw/e.wave[3]); float lu=(.30f*ar_+.55f*ag+.15f*ab)*.80f+.025f; ar_=lerpf(ar_,lu*.93f,gk); ag=lerpf(ag,lu*.95f,gk); ab=lerpf(ab,lu*1.08f,gk); em*=1-.92f*gk; float ew=(dw-.5f*e.wave[3])/(e.wave[3]*.9f); wvk=fexp(-ew*ew); } // the colour wave
      float dkk=0; cif(e.dark[3]>0 && (fl&16384)==0){ float qx=Px-e.dark[0],qz=Pz-e.dark[1]; float dw=sqrt(qx*qx+qz*qz+1e-6f); uniform float iw=1.f/e.dark[3]; dw=(dw-e.dark[2])*iw+(vnoise(Px*iw*1.3f,0.f,Pz*iw*1.3f)-.5f)*.5f; dkk=smooth(0.f,1.f,dw); bool cl=(fl&65536)!=0; // the circle of light: outside it the world is dim, pale and dirty
        float ds=dkk*(cl?.50f:.80f); float lu=.30f*ar_+.55f*ag+.15f*ab; ar_=lerpf(ar_,lu*1.02f,ds); ag=lerpf(ag,lu,ds); ab=lerpf(ab,lu*.98f,ds); em*=1-.55f*dkk;
        cif(!cl && (fl&16)==0){ float sp=sat(1.5f-L*iv*9.f); float g1=vnoise(Px*.55f+3.f,Py*.38f,Pz*.55f),g2=vnoise(Px*2.3f,Py*.9f+5.f,Pz*2.3f),g3=vnoise(Px*9.f,Py*7.f,Pz*9.f+2.f); float gr=sat((g1*.9f+g2*.8f-.62f)*1.5f)*.62f+sp*sat((g3-.52f)*3.f)*.28f; gr*=dkk*e.dark[7]; ar_=lerpf(ar_,ar_*.30f+.012f,gr); ag=lerpf(ag,ag*.27f+.010f,gr); ab=lerpf(ab,ab*.22f+.007f,gr); } dk_=dkk*((fl&65536)!=0?.80f:1.f); if((fl&(16|128))!=0) dw_=dkk*.80f; }
      fk=mats[mi].fogk;
      cif((fl&16)!=0){ // water
        float wt=e.time*e.wspeed; float ddx,ddy,ddz,ex,ey,ez; uniform float ws=e.wscale; float n1=vnoised(Px*ws+wt*.6f,Pz*ws*1.6f-wt*.4f,wt*.35f,ddx,ddy,ddz); float n2=vnoised(Px*ws*2.7f-wt*.5f,Pz*ws*3.9f+wt*.7f,wt*.5f+9,ex,ey,ez);
        float sl=e.wamp/(1+L*.02f); float gx=(ddx+ex*.6f)*sl,gz=(ddy+ey*.6f)*sl; float ringv=0;
        for(uniform int q=0;q<e.nring;q++){ uniform float cx=e.ring[q*6],cz=e.ring[q*6+1],rr=e.ring[q*6+2],am=e.ring[q*6+3],wd=e.ring[q*6+4],gl=e.ring[q*6+5]; float qx=Px-cx,qz=Pz-cz; float d=sqrt(qx*qx+qz*qz+1e-6f); float s=(d-rr)/wd; float en=fexp(-s*s)*am; float sn=cos(s*3.2f); gx+=en*sn*qx/d; gz+=en*sn*qz/d; ringv+=fexp(-s*s*2.2f)*gl; }
        float wnx=-gx,wnz=-gz,wny=1; if(e.bend[0]>0){ wnx+=nx; wny=ny; wnz+=nz; } float q=rsqrt(wnx*wnx+wny*wny+wnz*wnz); wnx*=q;wny*=q;wnz*=q; float nv=sat(-(wnx*ux+wny*uy+wnz*uz)); float fr=.03f+.97f*fpow(1-nv,5.f); fr=sat(fr*e.wrefl+ (e.wrefl-1)*.25f);
        float R0=0,G0=0,B0=0; if(e.hasrefl!=0){ float su=(pxl + (gx*v.R[0]+gz*v.R[2])*v.f*.35f/(1+L*.06f))*rW/W-.5f, sv=((H-pyl)+(gx*v.F[0]+gz*v.F[2])*v.f*.5f/(1+L*.06f))*rH/H-.5f; su=clamp(su,0.f,rW-2.f); sv=clamp(sv,0.f,rH-2.f); float fu=floor(su),fv=floor(sv); int k=((int)fv*rW+(int)fu); su-=fu;sv-=fv; uniform int P=rW*rH;
            float a0=(1-su)*(1-sv),a1=su*(1-sv),a2=(1-su)*sv,a3=su*sv; R0=refl[k]*a0+refl[k+1]*a1+refl[k+rW]*a2+refl[k+rW+1]*a3; k+=P; G0=refl[k]*a0+refl[k+1]*a1+refl[k+rW]*a2+refl[k+rW+1]*a3; k+=P; B0=refl[k]*a0+refl[k+1]*a1+refl[k+rW]*a2+refl[k+rW+1]*a3; }
          else { float rx=ux,ry=abs(uy)+.02f,rz=uz; if(e.bend[0]>0){ rx+=2*nv*wnx; ry=uy+2*nv*wny; rz+=2*nv*wnz; } else { rx+=wnx*.3f; rz+=wnz*.3f; } skytex(skA,skN,rx,ry,rz,R0,G0,B0); if(e.skymix>0){ float R1,G1,B1; skytex(skB,skN,rx,ry,rz,R1,G1,B1); R0=lerpf(R0,R1,e.skymix);G0=lerpf(G0,G1,e.skymix);B0=lerpf(B0,B1,e.skymix); } R0*=e.skygain;G0*=e.skygain;B0*=e.skygain; }
        float k=sat(.5f+.5f*n1); float sh=shsample(ks,kmap,Px,Py,Pz,0.f,1.f,0.f);
        r=lerpf(lerpf(e.wdeep[0],e.wshal[0],k*.5f),R0,fr); g=lerpf(lerpf(e.wdeep[1],e.wshal[1],k*.5f),G0,fr); b=lerpf(lerpf(e.wdeep[2],e.wshal[2],k*.5f),B0,fr);
        float hx=e.keydir[0]-ux,hy=e.keydir[1]-uy,hz=e.keydir[2]-uz; float hl=rsqrt(hx*hx+hy*hy+hz*hz); float sp=fpow(sat((hx*wnx+hy*wny+hz*wnz)*hl),420.f)*6.f*sh; r+=sp*e.keycol[0];g+=sp*e.keycol[1];b+=sp*e.keycol[2];
        for(uniform int j=0;j<e.nl;j++){ float lx=e.lp[j*3]-Px,ly=e.lp[j*3+1]-Py,lz=e.lp[j*3+2]-Pz; float d2=lx*lx+ly*ly+lz*lz; float idl=rsqrt(d2+1e-4f); float qx=lx*idl-ux,qy=ly*idl-uy,qz=lz*idl-uz; float ql=rsqrt(qx*qx+qy*qy+qz*qz); float s2=fpow(sat((qx*wnx+qy*wny+qz*wnz)*ql),260.f)*2.2f+fpow(sat((qx*wnx+qy*wny+qz*wnz)*ql),30.f)*.05f; float at=s2/(d2*.06f+1.f); at*=sat(1-d2/(e.lrange[j]*e.lrange[j])); r+=at*e.lc[j*3];g+=at*e.lc[j*3+1];b+=at*e.lc[j*3+2]; }
        r+=ringv*(ar_+em*ar_); g+=ringv*(ag+em*ag); b+=ringv*(ab+em*ab);
      } else cif((fl&128)!=0){ // displaced sea: per pixel sky reflection, sun path, foam
        float wt=e.time*e.wspeed; uniform float ws=e.wscale; float ddx,ddy,ddz,ex,ey,ez; float n1=vnoised(Px*ws+wt*.6f,Pz*ws*1.5f-wt*.4f,wt*.35f,ddx,ddy,ddz); float n2=vnoised(Px*ws*2.9f-wt*.5f,Pz*ws*3.7f+wt*.7f,wt*.5f+9,ex,ey,ez);
        float sl=e.wamp/(1+L*.03f); float ax1_=nx-(ddx+ex*.6f)*sl,az1_=nz-(ddy+ey*.6f)*sl; float q=rsqrt(ax1_*ax1_+ny*ny+az1_*az1_); float mx=ax1_*q,my=ny*q,mz=az1_*q;
        float nv=max(-(mx*ux+my*uy+mz*uz),.02f); float fr=sat((.025f+.975f*fpow(1-nv,5.f))*e.wrefl); float rx=ux+2*nv*mx,ry=abs(uy+2*nv*my)+.012f,rz=uz+2*nv*mz; float il2=rsqrt(rx*rx+ry*ry+rz*rz); rx*=il2;ry*=il2;rz*=il2;
        float R0,G0,B0,R1,G1,B1; skytex(skA,skN,rx,ry,rz,R0,G0,B0); if(e.skymix>0){ skytex(skB,skN,rx,ry,rz,R1,G1,B1); R0=lerpf(R0,R1,e.skymix);G0=lerpf(G0,G1,e.skymix);B0=lerpf(B0,B1,e.skymix); } R0*=e.skygain;G0*=e.skygain;B0*=e.skygain;
        float sd=sat(rx*e.sund[0]+ry*e.sund[1]+rz*e.sund[2]); float gl=fpow(sd,60.f)*e.sunhalo*1.4f+(e.sunsize>0?fpow(sd,700.f)*9.f:0.f); R0+=gl*e.suncol[0];G0+=gl*e.suncol[1];B0+=gl*e.suncol[2];
        float nk=mx*e.keydir[0]+my*e.keydir[1]+mz*e.keydir[2]; float kd=.30f+.70f*sat(nk*.5f+.5f); float cr=e.sky[0]+e.keycol[0]*kd*.35f,cg=e.sky[1]+e.keycol[1]*kd*.35f,cb=e.sky[2]+e.keycol[2]*kd*.35f;
        r=lerpf(ar_*cr*2.2f,R0,fr); g=lerpf(ag*cg*2.2f,G0,fr); b=lerpf(ab*cb*2.2f,B0,fr); float fo=sat(em); r=lerpf(r,cr*.62f,fo); g=lerpf(g,cg*.66f,fo); b=lerpf(b,cb*.72f,fo);
        for(uniform int j=0;j<e.nl;j++){ float lx=e.lp[j*3]-Px,ly=e.lp[j*3+1]-Py,lz=e.lp[j*3+2]-Pz; float d2=lx*lx+ly*ly+lz*lz; float idl=rsqrt(d2+1e-4f); lx*=idl;ly*=idl;lz*=idl; float qx=lx-ux,qy=ly-uy,qz=lz-uz; float ql=rsqrt(qx*qx+qy*qy+qz*qz); float hn=sat((qx*mx+qy*my+qz*mz)*ql); float w=sat(1-d2/(e.lrange[j]*e.lrange[j])); w*=w; float s2=(fpow(hn,220.f)*1.8f+fpow(hn,26.f)*.07f)/(d2*.06f+1.f)+ (.10f+.5f*fo)*sat(lx*mx+ly*my+lz*mz)/(d2+.6f); s2*=w; r+=s2*e.lc[j*3];g+=s2*e.lc[j*3+1];b+=s2*e.lc[j*3+2]; }
      } else cif((fl&32)!=0){ r=ar_*(1+em);g=ag*(1+em);b=ab*(1+em); }
      else {
        float wrap=mats[mi].wrap; float ndv=sat(-(nx*ux+ny*uy+nz*uz));
        float ao=1; if(as.on!=0){ float nd=nx*e.aodir[0]+ny*e.aodir[1]+nz*e.aodir[2]; float s=shsample(as,amap,Px,Py,Pz,nx,ny,nz); ao=lerpf(1.f, nd>0?s:.55f, e.aostr*mats[mi].aok); }
        float occ=0,bnr=0,bng=0,bnb=0; if(e.ssa>0) nearlight(v,e,zb,prev,hasprev,seed,(int)x,y,Px,Py,Pz,nx,ny,nz,depth,occ,bnr,bng,bnb); float no=1-sat(occ*2.1f)*e.ssa*mats[mi].aok; ao*=no;
        float hm=ny*.5f+.5f; float cr=lerpf(e.gnd[0],e.sky[0],hm)*ao+bnr*2.1f*e.ssg,cg=lerpf(e.gnd[1],e.sky[1],hm)*ao+bng*2.1f*e.ssg,cb=lerpf(e.gnd[2],e.sky[2],hm)*ao+bnb*2.1f*e.ssg;
        float fd=sat((nx*e.filldir[0]+ny*e.filldir[1]+nz*e.filldir[2]+.5f)*(1.f/1.5f)); fd=fd*fd*(.35f+.65f*ao); cr+=e.fillcol[0]*fd;cg+=e.fillcol[1]*fd;cb+=e.fillcol[2]*fd;
        float lx=e.keydir[0],ly=e.keydir[1],lz=e.keydir[2],att=1; if(e.keytype==1){ lx=e.keypos[0]-Px;ly=e.keypos[1]-Py;lz=e.keypos[2]-Pz; float d2=lx*lx+ly*ly+lz*lz; float q=rsqrt(d2); lx*=q;ly*=q;lz*=q; float ca=lx*e.keydir[0]+ly*e.keydir[1]+lz*e.keydir[2]; att=smooth(e.cone1,e.cone0,ca)/(d2+.15f); att*=sat(1-d2/(e.keyrange*e.keyrange)); }
        float nd=nx*lx+ny*ly+nz*lz; float kd=sat((nd+wrap)/(1+wrap)); kd=kd*lerpf(1.f,kd,.35f); float sh=1; if(ks.on!=0){ cif((fl&64)==0 && (nd>-wrap)){ float gk=1+2.5f*sat(1-nd*2); if(ks.pen>0) sh=shsoft(ks,kmap,Px+lx*ks.nbias*1.5f,Py+ly*ks.nbias*1.5f,Pz+lz*ks.nbias*1.5f,nx*gk,ny*gk,nz*gk,hf((int)x,y,seed+7)); else sh=shsample(ks,kmap,Px+lx*ks.nbias*1.5f,Py+ly*ks.nbias*1.5f,Pz+lz*ks.nbias*1.5f,nx*gk,ny*gk,nz*gk); sh=lerpf(sh,1.f,1-smooth(-.10f,.16f,nd)); } }
        float tr=mats[mi].trans*sat(-nd)*.8f; float kk=(kd+tr)*att*sh*lerpf(1.f,no,.35f); cr+=e.keycol[0]*kk;cg+=e.keycol[1]*kk;cb+=e.keycol[2]*kk;
        float term=sat(1-abs(nd)*3.5f)*sh*att*.12f; cr+=e.keycol[0]*term*1.2f; cg+=e.keycol[1]*term*.5f; cb+=e.keycol[2]*term*.35f;
        float spk=mats[mi].spec,gl=mats[mi].gloss; float sr=0,sg=0,sb=0;
        cif(spk>0){ float hx=lx-ux,hy=ly-uy,hz=lz-uz; float hl=rsqrt(hx*hx+hy*hy+hz*hz+1e-9f); float s=fpow(sat((hx*nx+hy*ny+hz*nz)*hl),gl)*(gl+8)*.04f*spk*sat(nd*4)*att*sh; sr+=s*e.keycol[0];sg+=s*e.keycol[1];sb+=s*e.keycol[2];
          float fr=spk*(.04f+.96f*fpow(1-ndv,5.f)); float rx=ux+2*ndv*nx,ry=uy+2*ndv*ny; float rk=sat(ry*.5f+.5f); if((fl&8192)!=0){ float rz=uz+2*ndv*nz; float R0,G0,B0; skytex(skA,skN,rx,ry,rz,R0,G0,B0); if(e.skymix>0){ float R1,G1,B1; skytex(skB,skN,rx,ry,rz,R1,G1,B1); R0=lerpf(R0,R1,e.skymix);G0=lerpf(G0,G1,e.skymix);B0=lerpf(B0,B1,e.skymix); } float kf=spk*(.06f+.94f*fpow(1-ndv,4.f))*(ry>0?1.f:.35f)*ao*e.skygain; sr+=R0*kf;sg+=G0*kf;sb+=B0*kf; }
          sr+=fr*lerpf(e.gnd[0],e.sky[0],rk)*1.5f*ao; sg+=fr*lerpf(e.gnd[1],e.sky[1],rk)*1.5f*ao; sb+=fr*lerpf(e.gnd[2],e.sky[2],rk)*1.5f*ao; }
        for(uniform int j=0;j<e.nl;j++){ float qx=e.lp[j*3]-Px,qy=e.lp[j*3+1]-Py,qz=e.lp[j*3+2]-Pz; float d2=qx*qx+qy*qy+qz*qz; float q=rsqrt(d2+1e-5f); qx*=q;qy*=q;qz*=q; uniform float rg=1.f/(e.lrange[j]*e.lrange[j]); float w=sat(1-d2*rg); w*=w; float n2=nx*qx+ny*qy+nz*qz; float k2=sat((n2+.35f)/1.35f)+mats[mi].trans*sat(-n2)*.8f; float a=w*k2/(d2+e.lr[j]*e.lr[j]+.02f)*lerpf(.55f,1.f,ao);
          cr+=e.lc[j*3]*a;cg+=e.lc[j*3+1]*a;cb+=e.lc[j*3+2]*a; if(spk>0){ float hx=qx-ux,hy=qy-uy,hz=qz-uz; float hl=rsqrt(hx*hx+hy*hy+hz*hz+1e-9f); float s=fpow(sat((hx*nx+hy*ny+hz*nz)*hl),gl)*(gl+8)*.04f*spk*w/(d2+e.lr[j]*e.lr[j]+.02f)*sat(n2*4); sr+=s*e.lc[j*3];sg+=s*e.lc[j*3+1];sb+=s*e.lc[j*3+2]; } }
        cr+=wvk*e.wavecol[0];cg+=wvk*e.wavecol[1];cb+=wvk*e.wavecol[2];
        float rm=fpow(1-ndv,e.rimp)*mats[mi].rim*(ny*.35f+.65f)*lerpf(.5f,1.f,ao);
        r=ar_*(cr+em*8.f)+sr+rm*e.rimcol[0]; g=ag*(cg+em*8.f)+sg+rm*e.rimcol[1]; b=ab*(cb+em*8.f)+sb+rm*e.rimcol[2]; }
    } else { float qr,qg,qb; skytex(skA,skN,ux,uy,uz,r,g,b); if(e.skymix>0){ skytex(skB,skN,ux,uy,uz,qr,qg,qb); r=lerpf(r,qr,e.skymix);g=lerpf(g,qg,e.skymix);b=lerpf(b,qb,e.skymix); } r*=e.skygain;g*=e.skygain;b*=e.skygain;
      float sd=sat(ux*e.sund[0]+uy*e.sund[1]+uz*e.sund[2]); float h=fpow(sd,e.sunhp)*e.sunhalo+ (e.sunsize>0? smooth(1-e.sunsize,1-e.sunsize*.8f,sd):0.f); r+=h*e.suncol[0];g+=h*e.suncol[1];b+=h*e.suncol[2]; fk=0; }
    if(e.dark[3]>0){ cif(dw_>0){ float lu=.30f*r+.55f*g+.15f*b; r=lerpf(r,lu*.95f,dw_); g=lerpf(g,lu,dw_); b=lerpf(b,lu*1.10f,dw_); } r*=lerpf(1.f,e.dark[4],dk_); g*=lerpf(1.f,e.dark[5],dk_); b*=lerpf(1.f,e.dark[6],dk_); }
    if(e.fogd>0){ float Lf=max(L-e.fogstart,0.f); float hh=e.fogh*uy; float q0=exp(-e.fogh*(v.eye[1]-e.fogy)); float q=abs(hh)>1e-5f?(1-fexp(-clamp(hh*Lf,-40.f,40.f)))/hh:Lf; float T=fexp(-max(e.fogd*q0*q,0.f)); T=1-(1-T)*e.fogmax*fk; float sd=fpow(sat(ux*e.sund[0]+uy*e.sund[1]+uz*e.sund[2]),e.fogsunp);
      r=r*T+lerpf(e.fogcol[0],e.fogsun[0],sd)*(1-T); g=g*T+lerpf(e.fogcol[1],e.fogsun[1],sd)*(1-T); b=b*T+lerpf(e.fogcol[2],e.fogsun[2],sd)*(1-T); }
    airlight(e,v.eye,ux,uy,uz,L,r,g,b);
    r=clamp(r,0.f,60.f); g=clamp(g,0.f,60.f); b=clamp(b,0.f,60.f);
    outp[row+x]=r; outp[row+x+W*H]=g; outp[row+x+2*W*H]=b; } } }

export void addbuf(uniform float a[],uniform const float b[],uniform int n,uniform float k){ foreach(i=0...n) a[i]+=b[i]*k; }
export void fillf(uniform float a[],uniform int n,uniform float v){ foreach(i=0...n) a[i]=v; }
export void splat_row(uniform float r[],uniform float g[],uniform float b[],uniform const float zb[],uniform int x0,uniform int x1,uniform float cx,uniform float dy2,uniform float ir2,uniform float disc,uniform float cr,uniform float cg,uniform float cb,uniform float cz,uniform float iR){
  foreach(x=x0...x1+1){ float d=x+.5f-cx; float q=(d*d+dy2)*ir2; float ga=fexp(-q*4.f)-.0183f; ga=max(ga,0.f)*1.35f; float di=sat((1-sqrt(q))*6.f)*(.75f+.35f*q); float w=lerpf(ga,di*.45f,disc); if(q>1) w=0; float zz=zb[x]; float s=1; if(zz>1e-6f) s=sat((1.f/zz-cz)*iR+.5f); w*=s*s*(3-2*s); r[x]+=cr*w;g[x]+=cg*w;b[x]+=cb*w; } } // a glow melts into whatever it touches instead of being cut off
// an out-of-focus light behind out-of-focus things dims as a whole (vis); only sharp things cut its disc. What is neither does some of both, and hides it completely where it covers all of it
export void splat_row_df(uniform float r[],uniform float g[],uniform float b[],uniform const float zb[],uniform int x0,uniform int x1,uniform float cx,uniform float dy2,uniform float ir2,uniform float disc,uniform float cr,uniform float cg,uniform float cb,uniform float cz,uniform float iR,uniform float focus,uniform float cs,uniform float vis,uniform float vis2){
  foreach(x=x0...x1+1){ float d=x+.5f-cx; float q=(d*d+dy2)*ir2; float ga=fexp(-q*4.f)-.0183f; ga=max(ga,0.f)*1.35f; float di=sat((1-sqrt(q))*6.f)*(.75f+.35f*q); float w=lerpf(ga,di*.45f,disc); if(q>1) w=0; float zz=zb[x]; float s=vis; if(zz>1e-6f){ float a=sat((1.f/zz-cz)*iR+.5f); a=a*a*(3-2*a); float sh=sat(1.5f-abs(zz*focus-1.f)*cs*.33f); s=a*vis+(1-a)*(1-sh)*vis2; } w*=s; r[x]+=cr*w;g[x]+=cg*w;b[x]+=cb*w; } }
export void seg_row(uniform float r[],uniform float g[],uniform float b[],uniform const float zb[],uniform int x0,uniform int x1,uniform float py,uniform float ax,uniform float ay,uniform float bx,uniform float by,uniform float iL2,uniform float iw2,uniform const float ca[],uniform const float cb_[],uniform float za,uniform float zb2){
  foreach(x=x0...x1+1){ float px=x+.5f; float t=sat(((px-ax)*(bx-ax)+(py-ay)*(by-ay))*iL2); float dx=px-(ax+(bx-ax)*t),dy=py-(ay+(by-ay)*t); float w=fexp(-(dx*dx+dy*dy)*iw2); float z=za+(zb2-za)*t; if(zb[x]>z) w=0; r[x]+=lerpf(ca[0],cb_[0],t)*w; g[x]+=lerpf(ca[1],cb_[1],t)*w; b[x]+=lerpf(ca[2],cb_[2],t)*w; } }

// ---- post
export void down2(uniform const float s[],uniform int W,uniform int H,uniform float d[],uniform int w,uniform int h){
  for(uniform int y=0;y<h;y++){ uniform int y0=min(2*y,H-1),y1=min(2*y+1,H-1),ym=max(2*y-1,0),yp=min(2*y+2,H-1);
    foreach(x=0...w){ int a=min(2*x,W-1),b=min(2*x+1,W-1),m=max(2*x-1,0),p=min(2*x+2,W-1);
      float c=(s[y0*W+a]+s[y0*W+b]+s[y1*W+a]+s[y1*W+b])*.125f; float o=(s[ym*W+m]+s[ym*W+p]+s[yp*W+m]+s[yp*W+p])*.03125f+(s[ym*W+a]+s[ym*W+b]+s[yp*W+a]+s[yp*W+b]+s[y0*W+m]+s[y1*W+m]+s[y0*W+p]+s[y1*W+p])*.046875f; d[y*w+x]=c+o; } } }
export void up2add(uniform const float s[],uniform int w,uniform int h,uniform float d[],uniform int W,uniform int H,uniform float ks,uniform float kd){
  uniform float fx=(uniform float)w/W,fy=(uniform float)h/H;
  for(uniform int y=0;y<H;y++){ uniform float v=(y+.5f)*fy-.5f; uniform int j=(uniform int)floor(v); uniform float b=v-j; uniform int j0=clamp(j,0,h-1),j1=clamp(j+1,0,h-1);
    foreach(x=0...W){ float u=(x+.5f)*fx-.5f; float fu=floor(u); int i=(int)fu; float a=u-fu; int i0=clamp(i,0,w-1),i1=clamp(i+1,0,w-1);
      float q=(s[j0*w+i0]*(1-a)+s[j0*w+i1]*a)*(1-b)+(s[j1*w+i0]*(1-a)+s[j1*w+i1]*a)*b; d[y*W+x]=d[y*W+x]*kd+q*ks; } } }
// only light above the knee blooms, so painted walls stay crisp while lamps still glow
export void knee(uniform const float s[],uniform int P,uniform float th,uniform float d[]){ foreach(i=0...P){ float r=s[i],g=s[i+P],b=s[i+2*P]; float m=max(r,max(g,b)); float q=sat((m-th*.4f)/(th*1.2f)); q=q*q*(3-2*q); float k=.10f+.90f*q; d[i]=r*k;d[i+P]=g*k;d[i+2*P]=b*k; } }
static inline float tosrgb(float x){ return x<=.0031308f?12.92f*x:1.055f*fpow(x,.4166667f)-.055f; }
static inline float tolin(float x){ return x<=.04045f?x*(1.f/12.92f):fpow((x+.055f)*(1.f/1.055f),2.4f); }
static inline float film(float x){ // gentle filmic shoulder, keeps mids
  float a=2.35f,b=.03f,c=2.25f,d=.59f,ee=.14f; return sat((x*(a*x+b))/(x*(c*x+d)+ee)); }
// pp: 0 exposure 1 contrast 2 sat 3-5 shadow tint 6-8 highlight tint 9 vignette 10 grain 11-13 fade col 14 fade amt 15 bloom 16 seed 17 ovglow 18 black lift 19 vig cx 20 vig cy
export void finish(uniform const float a[],uniform const float bl[],uniform const unsigned int8 ov[],uniform int W,uniform int H,uniform const float p[],uniform unsigned int8 outp[]){
  uniform int P=W*H; uniform int seed=(uniform int)p[16];
  for(uniform int y=0;y<H;y++){ uniform float vy=(y+.5f)/H-p[20]; foreach(x=0...W){ int i=y*W+x; float r=a[i]+bl[i]*p[15],g=a[i+P]+bl[i+P]*p[15],b=a[i+2*P]+bl[i+2*P]*p[15];
    float vx=((x+.5f)/W-p[19])*1.25f; float vg=1-p[9]*smooth(.18f,.95f,sqrt(vx*vx+vy*vy)*1.15f); uniform float ex=p[0]; r*=ex*vg;g*=ex*vg;b*=ex*vg;
    float lu=.2126f*r+.7152f*g+.0722f*b; // soft desaturation of extreme highlights
    float hi=sat((lu-1.6f)*.12f); r=lerpf(r,lu*1.06f,hi);g=lerpf(g,lu,hi);b=lerpf(b,lu*.9f,hi);
    r=film(r);g=film(g);b=film(b); lu=.2126f*r+.7152f*g+.0722f*b; uniform float st=p[2]; r=max(lu+(r-lu)*st,0.f);g=max(lu+(g-lu)*st,0.f);b=max(lu+(b-lu)*st,0.f);
    float sw=(1-lu)*(1-lu),hw=lu; r=r*(1+p[6]*hw)+p[3]*sw; g=g*(1+p[7]*hw)+p[4]*sw; b=b*(1+p[8]*hw)+p[5]*sw;
    r=tosrgb(sat(r));g=tosrgb(sat(g));b=tosrgb(sat(b)); uniform float ct=p[1]; r=sat((r-.46f)*ct+.46f+p[18]);g=sat((g-.46f)*ct+.46f+p[18]);b=sat((b-.46f)*ct+.46f+p[18]);
    if(ov!=NULL){ float oa=ov[i*4+3]*(1.f/255),ob=ov[i*4]*(1.f/255),og=ov[i*4+1]*(1.f/255),orr=ov[i*4+2]*(1.f/255); r=r*(1-oa)+orr;g=g*(1-oa)+og;b=b*(1-oa)+ob; }
    float f=p[14]; r=lerpf(r,p[11],f);g=lerpf(g,p[12],f);b=lerpf(b,p[13],f);
    u32 h=ih(x,y,seed); float n1=((h&0xffffu)+((h>>16)&0xffffu))*(1.f/65535.f)-1.f; float l2=(r+g+b)*.333f; float gr=n1*p[10]*(.35f+.65f*sqrt(sat(1-l2)))*sat(l2*6+.25f); float dz=(((h*2654435761u)>>24)*(1.f/255)-.5f);
    outp[i*3]=(unsigned int8)clamp((b+gr)*255.f+.5f+dz*.9f,0.f,255.f); outp[i*3+1]=(unsigned int8)clamp((g+gr)*255.f+.5f+dz*.9f,0.f,255.f); outp[i*3+2]=(unsigned int8)clamp((r+gr)*255.f+.5f+dz*.9f,0.f,255.f); } } }
export void ov_glow(uniform const unsigned int8 ov[],uniform int P,uniform float k,uniform float a[]){ foreach(i=0...P){ float b=tolin(ov[i*4]*(1.f/255)),g=tolin(ov[i*4+1]*(1.f/255)),r=tolin(ov[i*4+2]*(1.f/255)); a[i]+=r*k; a[i+P]+=g*k; a[i+2*P]+=b*k; } }
// depth-of-field fill blur: small disc blur by per-pixel radius
export void dof_fill(uniform const float s[],uniform const float coc[],uniform int W,uniform int H,uniform int nt,uniform const float tx[],uniform const float ty[],uniform float ks,uniform float d[]){
  uniform int P=W*H; for(uniform int y=0;y<H;y++) foreach(x=0...W){ int i=y*W+x; float c0=coc[i]; float c=c0*ks; float r=s[i],g=s[i+P],b=s[i+2*P];
    cif(c>.6f){ float w=1; for(uniform int t=0;t<nt;t++){ int xx=clamp((int)(x+tx[t]*c+.5f),0,W-1),yy=clamp((int)(y+ty[t]*c+.5f),0,H-1); int k=yy*W+xx; float ww=sat((coc[k]+.4f)/max(c0,1e-3f)*1.15f); r+=s[k]*ww;g+=s[k+P]*ww;b+=s[k+2*P]*ww;w+=ww; } float iw=1.f/w; r*=iw;g*=iw;b*=iw; } d[i]=r;d[i+P]=g;d[i+2*P]=b; } }
export void coc_acc(uniform const float zb[],uniform int P,uniform float k,uniform float focus,uniform float mx,uniform float w,uniform float out[]){ foreach(i=0...P){ float z=zb[i]; float c=abs(z*focus-1.f)*k; out[i]+=min(c,mx)*w; } }
export void radial(uniform const float s[],uniform int W,uniform int H,uniform float cx,uniform float cy,uniform float decay,uniform int ns,uniform float thr,uniform float d[]){
  foreach(y=0...H,x=0...W){ float dx=(cx-x)/ns*.85f,dy=(cy-y)/ns*.85f; float px=x,py=y; float a=0,w=1; for(uniform int k=0;k<ns;k++){ px+=dx;py+=dy; int xi=clamp((int)px,0,W-1),yi=clamp((int)py,0,H-1); float v=s[yi*W+xi]; a+=max(v-thr,0.f)*w; w*=decay; } d[y*W+x]=a/ns; } }
