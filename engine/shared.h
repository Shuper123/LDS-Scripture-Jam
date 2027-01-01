// structs shared by C++ and ISPC (plain layout)
struct GView { float eye[3]; float R[3]; float U[3]; float F[3]; float f; float cx; float cy; float nearz; int W; int H; float lensx; float lensy; };
struct GShadow { int on; int persp; int N; float eye[3]; float R[3]; float U[3]; float F[3]; float s; float zfar; float bias; float nbias; float pen; };
struct GMat { int flags; float tint[3]; float em; float wrap; float spec; float gloss; float rim; float trans; float namp; float nscale; float nbump; float wamp; float wfreq; float g; float gw; float curv; float fogk; float aok; };
// flags: 1 two-sided(no cull) 2 no shadow cast 4 reflection only 8 hidden in reflection 16 water 32 unlit 64 no key shadow receive 128 sea
// 256 keep the given normals (leaves shaded as one soft crown) 8192 mirrors the sky; 32768 stays straight when the world is bent; bits 9-12 = surface pattern (see pattern() in lumen.ispc)
struct GEnv {
  float time;
  float keydir[3]; float keypos[3]; float keycol[3]; int keytype; float cone0; float cone1; float keyrange;
  float sky[3]; float gnd[3]; float aostr; float aodir[3];
  float fogcol[3]; float fogsun[3]; float fogsunp; float fogd; float fogh; float fogy; float fogstart; float fogmax;
  float rimcol[3]; float rimp;
  float skymix; float skygain; float sund[3]; float suncol[3]; float sunsize; float sunhalo; float sunhp;
  int nl; float lp[96]; float lc[96]; float lr[32]; float lf[32]; float lrange[32];
  float watery; float wdeep[3]; float wshal[3]; float wamp; float wscale; float wspeed; float wrefl; int nring; float ring[96];
  float curvx; float curvz; int hasrefl; float farz;
  float ssr; float ssa; float ssg; float filldir[3]; float fillcol[3]; float wave[4]; float wavecol[3]; // near occlusion: radius, strength, bounced light; a soft fill light from one side; the colour wave (x, z, radius, edge): everything outside it is grey
  float bend[4]; float gap[5]; float dark[8]; // dark: outside a circle of light round a point (x,z, radius, width of its edge) everything is dim (r,g,b), pale and dirty (0..1); the world curls into a ball: 1/radius and the point it touches (x,y,z); leaves thin out round a point (x,y,z, gone within, whole beyond)
};
