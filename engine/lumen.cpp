// lumen: CPU renderer glue. One process = one engine.
#include <vector>
#include <cstdint>
#include <cstring>
#include <cstdlib>
#include <cmath>
#include <algorithm>
#include "lumen_ispc.h"
using namespace ispc; using std::vector; typedef uint32_t u32;
template<class T> struct Buf{ T*p=0; size_t cap=0; T* need(size_t n){ if(n>cap){ size_t c=n+n/4+1024; T*q=(T*)aligned_alloc(64,((c*sizeof(T)+63)/64)*64+64); if(p){ memcpy(q,p,cap*sizeof(T)); free(p);} p=q;cap=c;} return p; } };
struct Mesh{ int nv=0,nt=0; vector<float> a; vector<u32> idx; bool grow=false; float c[3]={0,0,0},r=0; const float* at(int k)const{return a.data()+(size_t)k*nv;} };
static vector<Mesh*> MESH;
struct Draw{ int mesh; const float* inst; int n; GMat m; int vb0; int tb0; vector<int> vis; bool dirty; int nvis; };
static vector<Draw> DR; static int ND=0;
static Buf<float> wx,wy,wz,ox,oy,oz,emv,sx,sy,rw; static Buf<u32> nrm,col,tri,surv,clipl; static Buf<uint16_t> tmat;
static size_t NV=0,NT=0; static int W=0,H=0;
static Buf<float> pac,acc,sub,psub,zb,rz,refl,kmap,amap,coc,tmpb,bl; static bool havep=false; static int subn=0; static Buf<u32> vb,rvb;
static const GMat* LM=0;
static float* SKY[2]={0,0}; static int SKN=0; static vector<float> skbuf[8]; static int skn[8];
extern "C" {
int mesh_new(const float* v,int nv,const u32* idx,int nt,const float* cen){ Mesh*m=new Mesh; m->nv=nv;m->nt=nt;m->a.resize((size_t)15*nv+64); for(int k=0;k<12;k++) for(int i=0;i<nv;i++) m->a[(size_t)k*nv+i]=v[i*12+k];
  if(cen){ m->grow=true; for(int k=0;k<3;k++) for(int i=0;i<nv;i++) m->a[(size_t)(12+k)*nv+i]=cen[i*3+k]; }
  m->idx.assign(idx,idx+nt*3); float lo[3]={1e9,1e9,1e9},hi[3]={-1e9,-1e9,-1e9}; for(int i=0;i<nv;i++)for(int k=0;k<3;k++){lo[k]=std::min(lo[k],v[i*12+k]);hi[k]=std::max(hi[k],v[i*12+k]);}
  for(int k=0;k<3;k++)m->c[k]=(lo[k]+hi[k])/2; float r=0; for(int i=0;i<nv;i++){float d=0;for(int k=0;k<3;k++){float q=v[i*12+k]-m->c[k];d+=q*q;} r=std::max(r,d);} m->r=sqrtf(r); MESH.push_back(m); return (int)MESH.size()-1; }
void mesh_update(int id,const float* v){ Mesh*m=MESH[id]; for(int k=0;k<12;k++) for(int i=0;i<m->nv;i++) m->a[(size_t)k*m->nv+i]=v[i*12+k]; }
void mesh_free(int id){ if(MESH[id]){ MESH[id]->a.clear();MESH[id]->a.shrink_to_fit();MESH[id]->idx.clear();MESH[id]->idx.shrink_to_fit();MESH[id]->nv=MESH[id]->nt=0; } }
void sky_set(int slot,const float* d,int N){ skbuf[slot].assign(d,d+(size_t)N*N*6); skn[slot]=N; }
void frame_begin(int w,int h){ W=w;H=h; ND=0; size_t P=(size_t)W*H; acc.need(P*3+64); fillf(acc.p,P*3,0.f); pac.need(P*3+64); fillf(pac.p,P*3,0.f); coc.need(P+64); fillf(coc.p,P,0.f); sub.need(P*3+64); psub.need(P*3+64); havep=false; subn=0; zb.need(P+64); vb.need(P+64); }
void draws_reset(){ ND=0; }
// cloth over legs (drape.py): push n points out of m capsules (from A along D, radius r0 to r1) grown by c, then up from the floor and off the seat. up: x,y,z,height; seat: forward x,y,z, height, front edge
void cloth_out(double* Q,int n,const double* c,const double* A,const double* D,const double* l2,const double* r0,const double* r1,int m,const double* up,const double* seat){
  for(int i=0;i<n;i++){ double x=Q[i*3],y=Q[i*3+1],z=Q[i*3+2],C=c[i];
    for(int it=0;it<2&&m;it++){ double best=-1e9,bx=0,by=0,bz=0,bl=1; for(int k=0;k<m;k++){ double dx=x-A[k*3],dy=y-A[k*3+1],dz=z-A[k*3+2],u=(dx*D[k*3]+dy*D[k*3+1]+dz*D[k*3+2])/l2[k]; u=u<0?0:u>1?1:u; dx-=D[k*3]*u; dy-=D[k*3+1]*u; dz-=D[k*3+2]*u; double l=sqrt(dx*dx+dy*dy+dz*dz),g=r0[k]+(r1[k]-r0[k])*u-l; if(g>best){ best=g;bx=dx;by=dy;bz=dz;bl=l; } }
      double h=best+C; if(h<=0) break; h/=bl>1e-6?bl:1e-6; x+=bx*h; y+=by*h; z+=bz*h; }
    if(seat){ double a=seat[3]+C-(x*up[0]+y*up[1]+z*up[2]),b=seat[4]+C-(x*seat[0]+y*seat[1]+z*seat[2]); if(a>0&&b>0){ if(a<=b){ x+=a*up[0];y+=a*up[1];z+=a*up[2]; } else { x+=b*seat[0];y+=b*seat[1];z+=b*seat[2]; } } }
    double f=up[3]+C-(x*up[0]+y*up[1]+z*up[2]); if(f>0){ x+=f*up[0];y+=f*up[1];z+=f*up[2]; } Q[i*3]=x;Q[i*3+1]=y;Q[i*3+2]=z; } }
int draw_add(int mesh,const float* inst,int n,const float* mf){ if((int)DR.size()<=ND) DR.resize(ND+64); Draw&d=DR[ND]; d.mesh=mesh;d.inst=inst;d.n=n; memcpy(&d.m,mf,sizeof(GMat)); d.m.flags=(int)mf[0]; d.dirty=true; return ND++; }
void draw_update(int k,const float* inst,const float* mf){ Draw&d=DR[k]; d.inst=inst; if(mf){ memcpy(&d.m,mf,sizeof(GMat)); d.m.flags=(int)mf[0]; } d.dirty=true; }
}
static void add_clipped(Mesh*m,u32 base,int k,const GView&v,size_t&nv,size_t&nt,int mi){ // near-plane clip one triangle
  u32 a[3]; float cz[3]; for(int i=0;i<3;i++){ a[i]=m->idx[k*3+i]+base; float x=wx.p[a[i]]-v.eye[0],y=wy.p[a[i]]-v.eye[1],z=wz.p[a[i]]-v.eye[2]; cz[i]=x*v.F[0]+y*v.F[1]+z*v.F[2]; }
  const float nz=v.nearz*1.02f; u32 poly[4]; int np=0;
  for(int i=0;i<3;i++){ int j=(i+1)%3; bool in=cz[i]>nz,jn=cz[j]>nz; if(in) poly[np++]=a[i]; if(in!=jn){ float t=(nz-cz[i])/(cz[j]-cz[i]); size_t q=nv++; wx.need(nv+64);wy.need(nv+64);wz.need(nv+64);ox.need(nv+64);oy.need(nv+64);oz.need(nv+64);emv.need(nv+64);sx.need(nv+64);sy.need(nv+64);rw.need(nv+64);nrm.need(nv+64);col.need(nv+64);
      u32 A=a[i],B=a[j]; auto L=[&](Buf<float>&b){ b.p[q]=b.p[A]+(b.p[B]-b.p[A])*t; }; L(wx);L(wy);L(wz);L(ox);L(oy);L(oz);L(emv); nrm.p[q]=t<.5f?nrm.p[A]:nrm.p[B]; col.p[q]=t<.5f?col.p[A]:col.p[B]; 
      float x=wx.p[q]-v.eye[0],y=wy.p[q]-v.eye[1],z=wz.p[q]-v.eye[2]; float ca=x*v.R[0]+y*v.R[1]+z*v.R[2],cb=x*v.U[0]+y*v.U[1]+z*v.U[2],cc=x*v.F[0]+y*v.F[1]+z*v.F[2]; float w=1.f/cc; sx.p[q]=v.cx+ca*w*v.f+v.lensx; sy.p[q]=v.cy-cb*w*v.f-v.lensy; rw.p[q]=w; if(np<4) poly[np++]=(u32)q; } }
  for(int i=1;i+1<np;i++){ tri.need((nt+1)*3+64); tmat.need(nt+64); tri.p[nt*3]=poly[0];tri.p[nt*3+1]=poly[i];tri.p[nt*3+2]=poly[i+1]; tmat.p[nt]=(uint16_t)mi; nt++; } }
static const u32 IDENT3[3]={0,1,2};
static float bendc(const GEnv&e,float&X,float&Y,float&Z){ // the same curling as bendp() in lumen.ispc, for the middle of a whole object; returns how much bigger it may look
  float k=e.bend[0],x=X-e.bend[1],y=Y-e.bend[2],z=Z-e.bend[3],r=sqrtf(x*x+z*z)+1e-6f,th=std::min(r*k,3.10f),h=y*std::min(std::max((3.10f-r*k)*3.f,0.f),1.f),q=(1.f/k+h)*sinf(th)/r; X=e.bend[1]+x*q; Z=e.bend[3]+z*q; Y=e.bend[2]+h*cosf(th)-(1.f-cosf(th))/k; return 1.f+std::max(h,0.f)*k; }
static void render_view(const GView&v,const GEnv&e,const GShadow&ks,const GShadow&as,float* Z,u32* V,float* out,int pass,float* rf,int rWw,int rHh,vector<GMat>&mats){ size_t P=(size_t)v.W*v.H; fillf(Z,P,0.f); memset(V,0,P*4); size_t nv=NV,nt=NT;
  sx.need(NV+64);sy.need(NV+64);rw.need(NV+64); project((int)NV,wx.p,wy.p,wz.p,v,sx.p,sy.p,rw.p);
  for(int k=0;k<ND;k++){ Draw&d=DR[k]; int fl=d.m.flags; if(pass==0&&(fl&4)) continue; if(pass==1&&(fl&(8|16))) continue; Mesh*m=MESH[d.mesh]; surv.need(m->nt+64);clipl.need(m->nt+64);
    for(int q=0;q<d.nvis;q++){ u32 base=d.vb0+q*m->nv; int nc=0; int cull=(fl&1)?0:1; int ns=tri_setup(m->idx.data(),base,m->nt,sx.p,sy.p,rw.p,v.W,v.H,cull,surv.p,clipl.p,nc);
      if(pass==1&&ns){ int k2=0; for(int i=0;i<ns;i++){ const u32*t=m->idx.data()+(size_t)surv.p[i]*3; if(std::max(wy.p[t[0]+base],std::max(wy.p[t[1]+base],wy.p[t[2]+base]))>e.watery) surv.p[k2++]=surv.p[i]; } ns=k2; }   // the mirror picture shows nothing that lies under water
      if(ns) raster(m->idx.data(),base,surv.p,ns,sx.p,sy.p,rw.p,v.W,v.H,Z,V,(u32)(d.tb0+q*m->nt)+1,true);
      if(nc){ for(int i=0;i<nc;i++){ size_t t0=nt; add_clipped(m,base,clipl.p[i],v,nv,nt,k); for(size_t t=t0;t<nt;t++){ u32 one=0; raster(tri.p+t*3,0,&one,1,sx.p,sy.p,rw.p,v.W,v.H,Z,V,(u32)t+1,true); } } } } }
  shade(v,e,ks,kmap.p,as,amap.p,V,Z,tri.p,tmat.p,mats.data(),sx.p,sy.p,rw.p,nrm.p,col.p,emv.p,ox.p,oy.p,oz.p,SKY[0],SKY[1],SKN,rf,rWw,rHh,psub.p,havep&&pass==0,subn,out); }
static void render_shadow(const GShadow&s,float* M){ size_t P=(size_t)s.N*s.N; fillf(M,P,0.f); static Buf<float> a,b,c; a.need(NV+64);b.need(NV+64);c.need(NV+64); project_sh((int)NV,wx.p,wy.p,wz.p,s,a.p,b.p,c.p);
  for(int k=0;k<ND;k++){ Draw&d=DR[k]; if(d.m.flags&(2|4|16)) continue; Mesh*m=MESH[d.mesh]; surv.need(m->nt+64);clipl.need(m->nt+64); for(int q=0;q<d.nvis;q++){ u32 base=d.vb0+q*m->nv; int nc=0; int ns=tri_setup(m->idx.data(),base,m->nt,a.p,b.p,c.p,s.N,s.N,0,surv.p,clipl.p,nc); if(ns) raster(m->idx.data(),base,surv.p,ns,a.p,b.p,c.p,s.N,s.N,M,(u32*)0,0,false); } } }
extern "C" {
// view: 14 floats eye3 R3 U3 F3 f near ; lens offsets; env = raw GEnv bytes; sh = 2 GShadow
void sub_render(const GView* view,const GEnv* env,const GShadow* ksh,const GShadow* ash,int skA,int skB,float weight,float refl_scale,float focus,float cocscale,float cocmax){
  GView v=*view; GEnv e=*env; for(int q:{skA,skB}) if(skn[q]<2){ skbuf[q].assign(8*8*6,0.f); skn[q]=8; } SKN=skn[skA]; SKY[0]=skbuf[skA].data(); SKY[1]=skn[skB]==SKN?skbuf[skB].data():SKY[0];
  // world stage
  size_t nv=0,nt=0; static vector<GMat> mats; mats.clear(); float fl2=sqrtf((float)(W*W+H*H))*.5f/v.f; float cosd=1.f/sqrtf(1+fl2*fl2),sind=fl2*cosd; bool any=false;
  for(int k=0;k<ND;k++){ Draw&d=DR[k]; Mesh*m=MESH[d.mesh]; mats.push_back(d.m); if(d.dirty){ any=true; d.vis.clear(); bool c=d.n>6; float mg=d.m.wamp*2;
      for(int i=0;i<d.n;i++){ const float*M=d.inst+i*16; float s0=sqrtf(std::max({M[0]*M[0]+M[4]*M[4]+M[8]*M[8],M[1]*M[1]+M[5]*M[5]+M[9]*M[9],M[2]*M[2]+M[6]*M[6]+M[10]*M[10]})); if(s0<1e-6f) continue; if(c){ float X=M[0]*m->c[0]+M[1]*m->c[1]+M[2]*m->c[2]+M[3],Y=M[4]*m->c[0]+M[5]*m->c[1]+M[6]*m->c[2]+M[7],Zz=M[8]*m->c[0]+M[9]*m->c[1]+M[10]*m->c[2]+M[11]; float r=m->r*s0+mg; float cr=r+((d.m.flags&2)?0.f:std::max(1.5f,r*2)); if(d.m.curv!=0){ float qx=X-e.curvx,qz=Zz-e.curvz; Y-=(qx*qx+qz*qz)*d.m.curv; } if(e.bend[0]>0&&!(d.m.flags&32768)) cr*=bendc(e,X,Y,Zz)*1.2f;
            float x=X-v.eye[0],y=Y-v.eye[1],z=Zz-v.eye[2]; float dz=x*v.F[0]+y*v.F[1]+z*v.F[2]; if(dz<-cr) continue; if(e.hasrefl==0){ float l2=x*x+y*y+z*z; float lat=sqrtf(std::max(l2-dz*dz,0.f)); if(lat*cosd-dz*sind>cr) continue; } } d.vis.push_back(i); } d.nvis=(int)d.vis.size(); }
    if((int)nv!=d.vb0||(int)nt!=d.tb0) any=true; d.vb0=(int)nv; d.tb0=(int)nt; nv+=(size_t)d.nvis*m->nv; nt+=(size_t)d.nvis*m->nt; }
  NV=nv;NT=nt; size_t q=nv+65536; wx.need(q);wy.need(q);wz.need(q);ox.need(q);oy.need(q);oz.need(q);emv.need(q);nrm.need(q);col.need(q);sx.need(q);sy.need(q);rw.need(q); tri.need(nt*3+65536);tmat.need(nt+65536);
  static size_t lastNV=0; bool relayout=any; (void)relayout;
  for(int k=0;k<ND;k++){ Draw&d=DR[k]; if(!d.dirty) continue; } 
  bool moved=false; { static vector<int> pv; static vector<int> pt; if((int)pv.size()!=ND) moved=true; else for(int k=0;k<ND;k++) if(pv[k]!=DR[k].vb0||pt[k]!=DR[k].tb0) {moved=true;break;} if(moved){ pv.resize(ND);pt.resize(ND); for(int k=0;k<ND;k++){pv[k]=DR[k].vb0;pt[k]=DR[k].tb0;} } }
  for(int k=0;k<ND;k++){ Draw&d=DR[k]; if(!d.dirty&&!moved) continue; Mesh*m=MESH[d.mesh]; bool grow=m->grow&&d.m.gw>0; bool wo=d.m.namp>0; for(int i=0;i<d.nvis;i++){ size_t b=(size_t)d.vb0+(size_t)i*m->nv; const float*M=d.inst+(size_t)d.vis[i]*16;
      xf_world(m->nv,m->at(0),m->at(1),m->at(2),m->at(3),m->at(4),m->at(5),m->at(6),m->at(7),m->at(8),m->at(10),m->at(11),m->at(12),m->at(13),m->at(14),grow,M,d.m,e,wo,wx.p+b,wy.p+b,wz.p+b,nrm.p+b,col.p+b,ox.p+b,oy.p+b,oz.p+b); memcpy(emv.p+b,m->at(9),m->nv*4);
      size_t t=(size_t)d.tb0+(size_t)i*m->nt; for(int j=0;j<m->nt*3;j++) tri.p[t*3+j]=m->idx[j]+(u32)b; for(int j=0;j<m->nt;j++) tmat.p[t+j]=(uint16_t)k; } d.dirty=false; }
  GShadow ks=*ksh,as=*ash; kmap.need((size_t)std::max(ks.N,4)*std::max(ks.N,4)+64); amap.need((size_t)std::max(as.N,4)*std::max(as.N,4)+64); if(ks.on) render_shadow(ks,kmap.p); if(as.on) render_shadow(as,amap.p);
  int rW=4,rH=4; refl.need(64); if(e.hasrefl){ rW=(int)(W*refl_scale); rH=(int)(H*refl_scale); size_t P=(size_t)rW*rH; refl.need(P*3+64); rz.need(P+64); rvb.need(P+64); GView m=v; m.eye[1]=2*e.watery-v.eye[1]; m.R[1]=-v.R[1]; m.U[0]=-v.U[0];m.U[2]=-v.U[2]; m.F[1]=-v.F[1]; // mirrored basis: image is vertically flipped copy
      m.f=v.f*refl_scale; m.W=rW;m.H=rH; m.cx=v.cx*refl_scale; m.cy=rH-v.cy*refl_scale; m.lensx=v.lensx*refl_scale; m.lensy=-v.lensy*refl_scale; GEnv e2=e; e2.hasrefl=0; e2.ssa=0; GShadow none=as; none.on=0; render_view(m,e2,ks,none,rz.p,rvb.p,refl.p,1,refl.p,4,4,mats); }
  LM=mats.data(); render_view(v,e,ks,as,zb.p,vb.p,sub.p,0,refl.p,rW,rH,mats); size_t P=(size_t)W*H; addbuf(acc.p,sub.p,P*3,weight); if(cocscale>0) coc_acc(zb.p,P,cocscale,focus,cocmax,weight,coc.p); std::swap(sub.p,psub.p); std::swap(sub.cap,psub.cap); havep=true; subn++; }
// particles: n x 9 : x y z r g b size disc streakflag ; pv/pp = previous sub-sample view+data (or null)
void particles(const GView* view,const float* p,const GView* pview,const float* pp,int n,float weight,float focus,float cocscale,float cocmax){ const GView&v=*view; const GView&w0=pview?*pview:*view; size_t P=(size_t)W*H; float*R=pac.p,*G=R+P,*B=G+P;
  for(int i=0;i<n;i++,p+=9,pp=pp?pp+9:0){ float x=p[0]-v.eye[0],y=p[1]-v.eye[1],z=p[2]-v.eye[2]; float c=x*v.F[0]+y*v.F[1]+z*v.F[2]; if(c<v.nearz*2) continue; float mxc=std::max(p[3],std::max(p[4],p[5])); if(mxc<1e-5f) continue; float w=1/c; float X=v.cx+(x*v.R[0]+y*v.R[1]+z*v.R[2])*w*v.f,Y=v.cy-(x*v.U[0]+y*v.U[1]+z*v.U[2])*w*v.f; float r=p[6]*w*v.f; float cc=cocscale>0?std::min(fabsf(w*focus-1)*cocscale,cocmax):0; float k=weight; if(r<.85f){ k*=(r*r)/(.85f*.85f); r=.85f; } float disc=p[7]; if(cc>.5f){ float r2=sqrtf(r*r+cc*cc); k*=(r*r)/(r2*r2)*(1+.6f*std::min(cc/(r+1.f),1.f)); disc=std::max(disc,std::min(1.f,cc/(r*1.2f+2.f))); r=r2; } if(k*mxc<1e-5f) continue;
    int ns=1; float X0=X,Y0=Y; if(pp){ float x0=pp[0]-w0.eye[0],y0=pp[1]-w0.eye[1],z0=pp[2]-w0.eye[2]; float c0=x0*w0.F[0]+y0*w0.F[1]+z0*w0.F[2]; if(c0>v.nearz*2){ float q=w0.f/c0; X0=w0.cx+(x0*w0.R[0]+y0*w0.R[1]+z0*w0.R[2])*q; Y0=w0.cy-(x0*w0.U[0]+y0*w0.U[1]+z0*w0.U[2])*q; float L=hypotf(X-X0,Y-Y0); if(L>W*.3f){ X0=X;Y0=Y; } else ns=std::max(1,std::min(24,(int)(L/(r*.55f)+.5f))); } }
    float ir2=1/(r*r); float kk=k/ns; for(int s=0;s<ns;s++){ float t=ns>1?(s+1.f)/ns:1.f; float XX=X0+(X-X0)*t,YY=Y0+(Y-Y0)*t; if(XX<-r||YY<-r||XX>W+r||YY>H+r) continue; int y0=std::max(0,(int)floorf(YY-r)),y1=std::min(H-1,(int)ceilf(YY+r)),x0=std::max(0,(int)floorf(XX-r)),x1=std::min(W-1,(int)ceilf(XX+r)); if(p[8]>.5f){ for(int yy=y0;yy<=y1;yy++) for(int xx=x0;xx<=x1;xx++){ size_t o=(size_t)yy*W+xx; u32 id=vb.p[o]; if(!id||!(LM[tmat.p[id-1]].flags&16)) continue; float dx=xx+.5f-XX,dy=yy+.5f-YY; float q=(dx*dx+dy*dy)*ir2; if(q>1) continue; float g=(expf(-q*4)-.0183f)*1.35f; R[o]+=p[3]*kk*g;G[o]+=p[4]*kk*g;B[o]+=p[5]*kk*g; } continue; }
      if(cc>2.5f){ static float vx_[24],vy_[24]; static bool vi=false; if(!vi){ for(int q=0;q<24;q++){ float rr=sqrtf((q+.5f)/24)*.94f,aa=q*2.399963f; vx_[q]=rr*cosf(aa);vy_[q]=rr*sinf(aa);} vi=true; }
        float iR=1.f/(1.4f*p[6]+.002f*c),oc=0,cv=0; int nn=0; for(int q=0;q<24;q++){ int xx=(int)(XX+vx_[q]*r),yy=(int)(YY+vy_[q]*r); if(xx<0||yy<0||xx>=W||yy>=H) continue; nn++; float zz=zb.p[(size_t)yy*W+xx]; if(zz<=1e-6f) continue; float a=(1.f/zz-c)*iR+.5f; a=a<0?0:a>1?1:a; a=a*a*(3-2*a); float sh=1.5f-fabsf(zz*focus-1.f)*cocscale*.33f; sh=sh<0?0:sh>1?1:sh; oc+=(1-a)*(1-sh); cv+=1-a; }
        float vis=nn?1.f-oc/nn:1.f,vis2=nn?1.f-cv/nn:1.f; if(vis<.01f) continue; /* vis: how much of the lens sees the light past blurred things in front of it, vis2: past anything at all. A light that is covered completely shows nowhere */ for(int yy=y0;yy<=y1;yy++){ float d=yy+.5f-YY; size_t o=(size_t)yy*W; splat_row_df(R+o,G+o,B+o,zb.p+o,x0,x1,XX,d*d,ir2,disc,p[3]*kk,p[4]*kk,p[5]*kk,c,iR,focus,cocscale,vis,vis2); } continue; }
      for(int yy=y0;yy<=y1;yy++){ float d=yy+.5f-YY; size_t o=(size_t)yy*W; splat_row(R+o,G+o,B+o,zb.p+o,x0,x1,XX,d*d,ir2,disc,p[3]*kk,p[4]*kk,p[5]*kk,c,1.f/(1.4f*p[6]+.002f*c)); } } } }
// lines: n x 14: a3 b3 colA3 colB3 width minpx
void lines(const GView* view,const float* p,int n,float weight){ const GView&v=*view; size_t P=(size_t)W*H; float*R=pac.p,*G=R+P,*B=G+P; for(int i=0;i<n;i++,p+=14){ float a[3],b[3]; for(int s=0;s<2;s++){ const float*q=p+s*3; float x=q[0]-v.eye[0],y=q[1]-v.eye[1],z=q[2]-v.eye[2]; float*o=s?b:a; o[0]=x*v.R[0]+y*v.R[1]+z*v.R[2];o[1]=x*v.U[0]+y*v.U[1]+z*v.U[2];o[2]=x*v.F[0]+y*v.F[1]+z*v.F[2]; } float nz=v.nearz*2; if(a[2]<nz&&b[2]<nz) continue; if(a[2]<nz){ float t=(nz-a[2])/(b[2]-a[2]); for(int k=0;k<3;k++)a[k]+=(b[k]-a[k])*t; } if(b[2]<nz){ float t=(nz-b[2])/(a[2]-b[2]); for(int k=0;k<3;k++)b[k]+=(a[k]-b[k])*t; }
    float wa=1/a[2],wb=1/b[2],X0=v.cx+a[0]*wa*v.f,Y0=v.cy-a[1]*wa*v.f,X1=v.cx+b[0]*wb*v.f,Y1=v.cy-b[1]*wb*v.f; float wd=p[12]*.5f*(wa+wb)*v.f; float k=weight; float mn=p[13]; if(wd<mn){ k*=wd/mn; wd=mn; } float len=hypotf(X1-X0,Y1-Y0); int ns=std::max(1,(int)(len/48)); if(ns>200) ns=200; for(int s=0;s<ns;s++){ float t0=(float)s/ns,t1=(float)(s+1)/ns; float ax=X0+(X1-X0)*t0,ay=Y0+(Y1-Y0)*t0,bx=X0+(X1-X0)*t1,by=Y0+(Y1-Y0)*t1; float r=wd*2.2f; float xm=std::min(ax,bx)-r,xM=std::max(ax,bx)+r,ym=std::min(ay,by)-r,yM=std::max(ay,by)+r; if(xM<0||yM<0||xm>W||ym>H) continue; float ca[3],cb[3]; for(int q=0;q<3;q++){ ca[q]=(p[6+q]+(p[9+q]-p[6+q])*t0)*k; cb[q]=(p[6+q]+(p[9+q]-p[6+q])*t1)*k; }
      // half-open along the segment: attenuate end caps by clipping to [t0,t1) via projection
      float dx=bx-ax,dy=by-ay; float L2=dx*dx+dy*dy+1e-6f; int y0=std::max(0,(int)ym),y1=std::min(H-1,(int)yM+1),x0=std::max(0,(int)xm),x1=std::min(W-1,(int)xM+1); float iL2=1/L2,iw2=1/(wd*wd); float za=wa+(wb-wa)*t0,zz=wa+(wb-wa)*t1; for(int yy=y0;yy<=y1;yy++){ float py=yy+.5f; size_t o=(size_t)yy*W; for(int xx=x0;xx<=x1;xx++){ float px=xx+.5f; float t=((px-ax)*dx+(py-ay)*dy)*iL2; if((s>0&&t<0)||(s<ns-1&&t>=1)) continue; t=t<0?0:t>1?1:t; float ex=px-(ax+dx*t),ey=py-(ay+dy*t); float q=(ex*ex+ey*ey)*iw2; if(q>4.8f) continue; float z=za+(zz-za)*t; if(zb.p[o+xx]>z*1.002f) continue; float g=expf(-q)-.0082f; /* zero at the rim, so a line that passes close to the lens has no edge */ R[o+xx]+=(ca[0]+(cb[0]-ca[0])*t)*g; G[o+xx]+=(ca[1]+(cb[1]-ca[1])*t)*g; B[o+xx]+=(ca[2]+(cb[2]-ca[2])*t)*g; } } } } }
// post. ov: BGRA premultiplied sRGB or null. pp: see ispc finish(); extra: [0]=dof fill scale [1]=ray strength [2]=ray x [3]=ray y [4]=ray thr
void frame_end(const uint8_t* ov,const float* pp,const float* ex,uint8_t* out){ size_t P=(size_t)W*H; float* src=acc.p; tmpb.need(P*3+64);
  if(ex[0]>0){ static float tx[24],ty[24]; static bool init=false; if(!init){ for(int i=0;i<24;i++){ float r=sqrtf((i+.5f)/24),a=i*2.399963f; tx[i]=r*cosf(a);ty[i]=r*sinf(a);} init=true; } for(size_t i=0;i<P;i++) coc.p[i]*=ex[0]; dof_fill(src,coc.p,W,H,24,tx,ty,1.f,tmpb.p); static float ux[12],uy[12]; for(int i=0;i<12;i++){ float r=sqrtf((i+.6f)/12),a=i*2.399963f+1.1f; ux[i]=r*cosf(a);uy[i]=r*sinf(a);} dof_fill(tmpb.p,coc.p,W,H,12,ux,uy,.30f,acc.p); src=acc.p; }
  addbuf(src,pac.p,(int)(P*3),1.f);
  if(ov&&pp[17]>0) ov_glow(ov,(int)P,pp[17],src);
  bl.need(P*3*2+4096); int L=7; int ws[9],hs[9]; size_t off[9]; ws[0]=W;hs[0]=H;off[0]=0; size_t o=P; for(int l=1;l<=L;l++){ ws[l]=std::max(1,(ws[l-1]+1)/2);hs[l]=std::max(1,(hs[l-1]+1)/2);off[l]=o;o+=(size_t)ws[l]*hs[l]; } static Buf<float> pyr; pyr.need(o+4096);
  static const float wt[9]={0,.30f,.26f,.20f,.16f,.14f,.13f,.12f}; const float* bsrc=src; if(ex[5]>0){ static Buf<float> kn; kn.need(P*3+64); knee(src,(int)P,ex[5],kn.p); bsrc=kn.p; } 
  for(int c=0;c<3;c++){ const float* s=bsrc+c*P; for(int l=1;l<=L;l++) down2(l==1?s:pyr.p+off[l-1],ws[l-1],hs[l-1],pyr.p+off[l],ws[l],hs[l]); 
    { size_t n=(size_t)ws[L]*hs[L]; for(size_t i=0;i<n;i++) pyr.p[off[L]+i]*=wt[L]; } for(int l=L-1;l>=1;l--) up2add(pyr.p+off[l+1],ws[l+1],hs[l+1],pyr.p+off[l],ws[l],hs[l],1.f,wt[l]);
    float* d=bl.p+c*P; fillf(d,(int)P,0.f); up2add(pyr.p+off[1],ws[1],hs[1],d,W,H,1.f,0.f); }
  if(ex[1]>0){ int l=2; int w=ws[l],h=hs[l]; static Buf<float> q,q2; q.need((size_t)w*h*3+64);q2.need((size_t)w*h+64); static Buf<float> t1; t1.need((size_t)ws[1]*hs[1]+64); for(int c=0;c<3;c++){ down2(src+c*P,W,H,t1.p,ws[1],hs[1]); down2(t1.p,ws[1],hs[1],q.p,w,h); radial(q.p,w,h,ex[2]*w,ex[3]*h,.955f,36,ex[4],q2.p); up2add(q2.p,w,h,bl.p+c*P,W,H,ex[1],1.f); } }
  finish(src,bl.p,ov,W,H,pp,out); }
void get_acc(float* o){ memcpy(o,acc.p,(size_t)W*H*12); } void get_z(float*o){ memcpy(o,zb.p,(size_t)W*H*4); }
void stats(long* s){ s[0]=NV;s[1]=NT;s[2]=ND; }
int sizes(int k){ return k==0?sizeof(GView):k==1?sizeof(GShadow):k==2?sizeof(GMat):sizeof(GEnv); }
void fbm(const float*x,const float*y,const float*z,int n,int oct,float lac,float gain,float*o){ fbm3(x,y,z,n,oct,lac,gain,o); }
}
