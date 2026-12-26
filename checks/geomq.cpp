// geometry questions for the checks: which points lie inside a mesh, and how deep. A mesh is kept as a tree of boxes,
// so a question about thousands of points against a whole town takes milliseconds.   built by setup.sh
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <cstring>
struct V3{float x,y,z;};
static inline V3 sub(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};}
static inline float dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
struct Node{float lo[3],hi[3];int a,n;};                       // n>0: a leaf with the triangles a..a+n, else its children are the next node and node a
struct Bvh{std::vector<Node> N;std::vector<V3> T;std::vector<int> id;};
static void build(Bvh&B,std::vector<int>&ix,const std::vector<V3>&c,const std::vector<V3>&lo,const std::vector<V3>&hi,int a,int b){
  int me=B.N.size();B.N.push_back({});Node n;for(int k=0;k<3;k++){n.lo[k]=1e30f;n.hi[k]=-1e30f;}float cl[3]={1e30f,1e30f,1e30f},ch[3]={-1e30f,-1e30f,-1e30f};
  for(int i=a;i<b;i++){const float*l=&lo[ix[i]].x,*h=&hi[ix[i]].x,*q=&c[ix[i]].x;for(int k=0;k<3;k++){n.lo[k]=std::min(n.lo[k],l[k]);n.hi[k]=std::max(n.hi[k],h[k]);cl[k]=std::min(cl[k],q[k]);ch[k]=std::max(ch[k],q[k]);}}
  if(b-a<=4){n.a=a;n.n=b-a;B.N[me]=n;return;}
  int k=0;for(int j=1;j<3;j++)if(ch[j]-cl[j]>ch[k]-cl[k])k=j;int m=(a+b)/2;
  std::nth_element(ix.begin()+a,ix.begin()+m,ix.begin()+b,[&](int p,int q){return(&c[p].x)[k]<(&c[q].x)[k];});
  build(B,ix,c,lo,hi,a,m);n.a=B.N.size();n.n=0;build(B,ix,c,lo,hi,m,b);B.N[me]=n;}
static inline float ptri(V3 p,V3 a,V3 b,V3 c){                 // squared distance from a point to a triangle
  V3 ab=sub(b,a),ac=sub(c,a),ap=sub(p,a);float d1=dot(ab,ap),d2=dot(ac,ap);auto ds=[&](float v,float w){V3 q={a.x+ab.x*v+ac.x*w-p.x,a.y+ab.y*v+ac.y*w-p.y,a.z+ab.z*v+ac.z*w-p.z};return dot(q,q);};
  if(d1<=0&&d2<=0)return ds(0,0);V3 bp=sub(p,b);float d3=dot(ab,bp),d4=dot(ac,bp);if(d3>=0&&d4<=d3)return ds(1,0);
  float vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return ds(d1/(d1-d3),0);V3 cp=sub(p,c);float d5=dot(ab,cp),d6=dot(ac,cp);if(d6>=0&&d5<=d6)return ds(0,1);
  float vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return ds(0,d2/(d2-d6));float va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){float w=(d4-d3)/((d4-d3)+(d5-d6));return ds(1-w,w);}
  float dn=1.f/(va+vb+vc);return ds(vb*dn,vc*dn);}
static inline float pbox(V3 p,const Node&n){float s=0;const float*q=&p.x;for(int k=0;k<3;k++){float d=std::max(std::max(n.lo[k]-q[k],q[k]-n.hi[k]),0.f);s+=d*d;}return s;}
static int through(const Bvh&B,V3 o,V3 d){                     // how often a ray leaves the mesh, minus how often it enters it
  float iv[3]={1/d.x,1/d.y,1/d.z};int st[96],sp=0,s=0;st[sp++]=0;
  while(sp){int i=st[--sp];const Node&n=B.N[i];float t0=0,t1=1e30f;const float*q=&o.x;for(int k=0;k<3;k++){float a=(n.lo[k]-q[k])*iv[k],b=(n.hi[k]-q[k])*iv[k];t0=std::max(t0,std::min(a,b));t1=std::min(t1,std::max(a,b));}
    if(t0>t1*1.0000004f)continue;
    if(n.n){for(int j=n.a;j<n.a+n.n;j++){V3 a=B.T[j*3],e1=sub(B.T[j*3+1],a),e2=sub(B.T[j*3+2],a),p=cross(d,e2);float det=dot(e1,p);if(fabsf(det)<1e-14f)continue;float f=1/det;V3 t=sub(o,a);float u=f*dot(t,p);if(u<0||u>1)continue;V3 r=cross(t,e1);float v=f*dot(d,r);if(v<0||u+v>1)continue;if(f*dot(e2,r)>0)s+=det<0?1:-1;}}
    else{st[sp++]=n.a;st[sp++]=i+1;}}
  return s;}
extern "C" {
void*bvh_new(const float*V,int nv,const int*F,int nf){
  Bvh*B=new Bvh;std::vector<V3>c(nf),lo(nf),hi(nf);std::vector<int>ix(nf);const V3*P=(const V3*)V;
  for(int i=0;i<nf;i++){V3 a=P[F[i*3]],b=P[F[i*3+1]],q=P[F[i*3+2]];ix[i]=i;c[i]={(a.x+b.x+q.x)/3,(a.y+b.y+q.y)/3,(a.z+b.z+q.z)/3};lo[i]={std::min({a.x,b.x,q.x}),std::min({a.y,b.y,q.y}),std::min({a.z,b.z,q.z})};hi[i]={std::max({a.x,b.x,q.x}),std::max({a.y,b.y,q.y}),std::max({a.z,b.z,q.z})};}
  B->N.reserve(nf);if(nf)build(*B,ix,c,lo,hi,0,nf);B->T.resize(nf*3);for(int i=0;i<nf;i++)for(int k=0;k<3;k++)B->T[i*3+k]=P[F[ix[i]*3+k]];B->id=ix;return B;}
void bvh_free(void*h){delete(Bvh*)h;}
// 1 for every point inside: a ray leaves the mesh once more than it enters in at least 4 of 5 directions, so the ground, leaves and other open sheets have no inside
void bvh_in(void*h,const float*P,int n,int*out){static const V3 D[5]={{.131f,.977f,.113f},{.968f,.073f,.211f},{-.927f,.123f,-.351f},{.183f,.091f,.979f},{-.221f,.053f,-.973f}};
  const Bvh&B=*(Bvh*)h;for(int i=0;i<n;i++){V3 p={P[i*3],P[i*3+1],P[i*3+2]};int g=0,miss=0;out[i]=0;if(B.N.empty()||pbox(p,B.N[0])>0)continue;for(int k=0;k<5;k++){if(through(B,p,D[k])!=0)g++;else if(++miss>1)break;}out[i]=g>=4;}}
void bvh_dist(void*h,const float*P,int n,float most,float*out){const Bvh&B=*(Bvh*)h;
  for(int i=0;i<n;i++){V3 p={P[i*3],P[i*3+1],P[i*3+2]};float b=most*most;int st[96],sp=0;if(!B.N.empty())st[sp++]=0;
    while(sp){int k=st[--sp];const Node&q=B.N[k];if(pbox(p,q)>=b)continue;if(q.n){for(int j=q.a;j<q.a+q.n;j++)b=std::min(b,ptri(p,B.T[j*3],B.T[j*3+1],B.T[j*3+2]));}else{int l=k+1,r=q.a;if(pbox(p,B.N[l])<pbox(p,B.N[r]))std::swap(l,r);st[sp++]=l;st[sp++]=r;}}
    out[i]=sqrtf(b);}}
// how far along each line from A to B something is hit (0..1), or 2
void bvh_hit(void*h,const float*A,const float*E,int n,float*out){const Bvh&B=*(Bvh*)h;
  for(int i=0;i<n;i++){V3 o={A[i*3],A[i*3+1],A[i*3+2]},e={E[i*3],E[i*3+1],E[i*3+2]},d=sub(e,o);float iv[3]={1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z)},b=2;int st[96],sp=0;if(!B.N.empty())st[sp++]=0;
    while(sp){int k=st[--sp];const Node&q=B.N[k];float t0=0,t1=std::min(b,1.f);const float*w=&o.x;for(int j=0;j<3;j++){float a=(q.lo[j]-w[j])*iv[j],c=(q.hi[j]-w[j])*iv[j];t0=std::max(t0,std::min(a,c));t1=std::min(t1,std::max(a,c));}if(t0>t1)continue;
      if(q.n){for(int j=q.a;j<q.a+q.n;j++){V3 a=B.T[j*3],e1=sub(B.T[j*3+1],a),e2=sub(B.T[j*3+2],a),p=cross(d,e2);float det=dot(e1,p);if(fabsf(det)<1e-14f)continue;float f=1/det;V3 t=sub(o,a);float u=f*dot(t,p);if(u<0||u>1)continue;V3 r=cross(t,e1);float v=f*dot(d,r);if(v<0||u+v>1)continue;float s=f*dot(e2,r);if(s>1e-5f&&s<b&&s<=1)b=s;}}
      else{st[sp++]=q.a;st[sp++]=k+1;}}
    out[i]=b;}}
}
