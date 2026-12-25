"""Sparks, stars, lamps and crowds of things that appear or vanish from one frame to the next. popscan.py only follows people and single props.

  python3 checks/sparks.py T0 T1 [HOW_MANY]      for instance: 143 156

Looks at every frame. A line names the scene, the first frame after the change (film and video seconds), what changed, how many of them
(HOW_MANY or more, 4 unless you say otherwise; or one that is large), the largest one in pixels and where in the picture it is.

It also names a few things that are fine: rings of light that start on the beat, lamps that light up one after another, far houses and people that
change to a simpler model in a fast flight, sparks that start inside the glow of a light. Look at the frame before and after each hit."""
import difflib; from _start import *
from scipy.spatial import cKDTree
T0,T1=float(ARG[1]),float(ARG[2]); MANY=int(ARG[3]) if len(ARG)>3 else 4; REC=[]; _od=lumen.Shot.draw
def sd(s,mesh,M,mt,tint=(1,1,1),ph=0.,static=False):
    A=np.asarray(M,float)
    if A.ndim==2 and A.shape[1]==16 and len(A)>1 and len(mesh.V) and not int(np.asarray(mt)[0])&(lumen.WATER|lumen.SEA): REC.append((mesh,A))
    return _od(s,mesh,M,mt,tint,ph,static)
lumen.Shot.draw=sd; film.Shot.draw=sd
_box={}
def box(m):
    if m.id not in _box: V=np.asarray(m.V)[:,:3]; a,b=V.min(0),V.max(0); _box[m.id]=((a+b)/2,float(np.linalg.norm(b-a))/2)
    return _box[m.id]
def seen(cam,P,size,light):
    """x, y, radius in pixels and how much one sees of it (0: nothing) for each of these"""
    d=np.asarray(P,float)-cam.eye; z=d@cam.F; ok=z>.05; q=float(cam.view(1920,1080,0,0)['f'])/np.where(ok,z,1.); x=960+d@cam.R*q; y=540-d@cam.U*q; r=size*q
    v=np.where(ok&(r>.05),np.minimum(light,1.5)*np.minimum(r*r/.6,1.),0.); return np.c_[x,y,r,v]
def frame(s,f):
    t=min(f/30+1e-4,s[1]-1e-4); REC.clear(); film.FT[0]=f/30; S=s[2](t); c=S.cam; x=S.post.get('exposure',1.); out=[]
    for p in S.parts:
        p=np.asarray(p); out.append((('light',len(p),float(p[0,8]) if len(p) else 0.),seen(c,p[:,:3],p[:,6],p[:,3:6].mean(1)*x)))
    for m,A in REC:
        o,h=box(m); X=A[:,:12].reshape(-1,3,4); k=np.linalg.norm(X[:,:,:3],axis=1).max(1); k=np.where(k<2e-4,0.,k); out.append(((f'crowd of {len(m.V)} points',len(A)),seen(c,X[:,:,:3]@o+X[:,:,3],h*k,np.full(len(A),1.))*[1,1,1,.4]))
    return out
inside=lambda q: (q[:,0]>8)&(q[:,0]<1912)&(q[:,1]>8)&(q[:,1]<1072)
def pairs(a,b):
    """which list of things in a is which one in b, when some lists come or go"""
    ka,kb=[k for k,_ in a],[k for k,_ in b]; return {i+d:j+d for i,j,n in difflib.SequenceMatcher(None,ka,kb,autojunk=False).get_matching_blocks() for d in range(n)}
def popped(a,b,far):
    """what is plain to see in a and gone in b, and was not on its way in or out: far is a moment three frames farther away from b than a"""
    pb=pairs(a,b); pf=pairs(a,far) if far is not None else {}; out=[]
    for i,(k,q) in enumerate(a):
        see=inside(q)&(q[:,3]>.16)&(q[:,2]<900); move=np.zeros(2)
        if i in pf: see&=q[:,3]>.6*far[pf[i]][1][:,3]   # it was growing or fading already: that is no pop
        if i in pb:
            w=b[pb[i]][1]; ok=inside(q)&inside(w)&(w[:,3]>0); see&=(w[:,3]<.25*q[:,3])&(inside(w)|(w[:,3]==0))
            if ok.any(): move=np.median(w[ok,:2]-q[ok,:2],axis=0)
        if see.any():   # the list may only have been put in another order: look for the same thing at the place where it should be by now
            o=[w[w[:,3]>.05] for l,w in b if l[0]==k[0]]; o=np.vstack(o) if o else np.zeros((0,4))
            if len(o): d,n=cKDTree(o[:,:2]).query(q[:,:2]+move); see&=(d>30+.25*q[:,2])|(o[n,2]<.5*q[:,2])
        if see.any(): g=q[see]; out.append((k[0],len(g),g[np.argmax(g[:,2])]))
    return out
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1: continue
    f0,f1=FR(s[0]),FR(s[1]); a,b=max(f0,FR(T0)-4),min(f1,FR(T1)+4); W={}
    for f in range(a,b): 
        W[f]=frame(s,f); W.pop(f-8,None); g=f-3
        if g-1<a or f in CUTS or any(h in CUTS for h in range(g,f)): continue
        for word,x in (('gone',popped(W[g-1],W[g],W.get(g-4))),('new',popped(W[g],W[g-1],W[f]))):
            for n,c,w in x:
                if c>=MANY or w[2]*min(w[3],1)>14: print(f'{s[2].__name__:5s} film {g/30:7.2f} video {film.video_t(g/30):7.2f}  {word:4s} {n}: {c}, largest {w[2]*2:.0f} px at {w[0]:.0f},{w[1]:.0f}',flush=True)
