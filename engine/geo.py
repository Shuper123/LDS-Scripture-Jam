import numpy as np, math, mapbox_earcut as earcut, functools
from lumen import *
def vtx(P,N,c=(1,1,1),em=0.,flex=0.,birth=0.):
    P=np.asarray(P,float).reshape(-1,3); n=len(P); V=np.zeros((n,12),f4); V[:,:3]=P; V[:,3:6]=N; V[:,6:9]=col(c) if isinstance(c,str) else c; V[:,9]=em; V[:,10]=flex; V[:,11]=birth; return V
def grid_faces(nu,nv,wrap=False):
    u=np.arange(nu if wrap else nu-1); v=np.arange(nv-1); a,b=np.meshgrid(u,v,indexing='ij'); a=a.ravel();b=b.ravel(); a2=(a+1)%nu; i=lambda x,y:x*nv+y
    return np.concatenate([np.stack([i(a,b),i(a2,b),i(a2,b+1)],1),np.stack([i(a,b),i(a2,b+1),i(a,b+1)],1)])
def lathe(prof,seg=24,c=(1,1,1),cols=None,em=0.,smooth=True):
    """prof: [(r,y)], bottom->top. cols: list of colours per profile point"""
    p=np.array([q[:2] for q in prof],float); m=len(p); d=np.gradient(p,axis=0); nr=np.stack([d[:,1],-d[:,0]],1); nr/=np.maximum(np.linalg.norm(nr,axis=1,keepdims=True),1e-9)
    th=np.arange(seg)/seg*TAU; cs,sn=np.cos(th),np.sin(th); P=np.stack([np.outer(cs,p[:,0]),np.tile(p[:,1],(seg,1)),np.outer(sn,p[:,0])],-1).reshape(-1,3); N=np.stack([np.outer(cs,nr[:,0]),np.tile(nr[:,1],(seg,1)),np.outer(sn,nr[:,0])],-1).reshape(-1,3)
    C_=np.tile(np.array([col(q) for q in cols]),(seg,1)) if cols is not None else c; F=grid_faces(seg,m,True)[:,::-1]; return Mesh(vtx(P,N,C_,em),F)
def sphere(r=1.,seg=24,rings=14,c=(1,1,1),em=0.,y0=-1.,y1=1.):
    a=np.linspace(math.asin(y0),math.asin(y1),rings); p=[(max(math.cos(q),0)*r,math.sin(q)*r) for q in a]; m=lathe(p,seg,c,em=em); n=m.V[:,:3]/np.maximum(np.linalg.norm(m.V[:,:3],axis=1,keepdims=True),1e-9); m.V[:,3:6]=n; return m
def cyl(r0=1.,r1=1.,h=1.,seg=16,c=(1,1,1),cap=True,em=0.):
    e=.004*max(r0,r1); p=([(0,0),(r0-e,0)] if cap else [])+[(r0,0+e*cap),(r1,h-e*cap)]+([(r1-e,h),(0,h)] if cap else []); m=lathe(p,seg,c,em=em)
    nv=len(p); 
    for k in range(nv):
        s=slice(k,None,nv)
        if cap and k<2: m.V[s,3:6]=(0,-1,0)
        elif cap and k>=nv-2: m.V[s,3:6]=(0,1,0)
        else: q=m.V[s,:3].copy(); q[:,1]=(r0-r1)/max(h,1e-6)*np.maximum(np.linalg.norm(q[:,[0,2]],axis=1),1e-6); m.V[s,3:6]=q/np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-9)
    return m
def rbox(sx,sy,sz,r=.05,c=(1,1,1),base=False,em=0.,n=2):
    """rounded box, full sizes"""
    h=np.array([sx,sy,sz])/2; r=min(r,h.min()*.999); V=[];F=[];o=0
    ax=[]
    for k in range(3):
        a=[-h[k]+r*(1-math.cos(i/n*math.pi/2)) for i in range(n)]+[-h[k]+r]; ax.append(np.array(a+[-q for q in a[::-1]]))
    for k in range(3):
        u,v=(k+1)%3,(k+2)%3
        for s in (-1,1):
            A,B=np.meshgrid(ax[u],ax[v],indexing='ij'); P=np.zeros(A.shape+(3,)); P[...,u]=A;P[...,v]=B;P[...,k]=s*h[k]; P=P.reshape(-1,3); inn=np.clip(P,-(h-r),h-r); d=P-inn; l=np.linalg.norm(d,axis=1,keepdims=True); N=d/np.maximum(l,1e-9); Q=inn+N*r
            f=grid_faces(len(ax[u]),len(ax[v])); f=f if s>0 else f[:,::-1]; V.append(vtx(Q,N,c,em)); F.append(f+o); o+=len(Q)
    V=np.concatenate(V); 
    if base: V[:,1]+=sy/2
    return Mesh(V,np.concatenate(F))
def _area(p): x,y=p[:,0],p[:,1]; return .5*float((x*np.roll(y,-1)-np.roll(x,-1)*y).sum())
def extrude(contours,depth=.1,c=(1,1,1),side=None,z=0.,em=0.,sem=None):
    """contours: list of (n,2) closed loops (holes detected by containment). front faces +z"""
    cs=[np.asarray(q,float) for q in contours if len(q)>2]; 
    def inside(pt,poly):
        x,y=pt; r=False; n=len(poly); j=n-1
        for i in range(n):
            xi,yi=poly[i];xj,yj=poly[j]
            if (yi>y)!=(yj>y) and x<(xj-xi)*(y-yi)/(yj-yi+1e-30)+xi: r=not r
            j=i
        return r
    dep=[sum(inside(q[0],p) for j,p in enumerate(cs) if j!=i) for i,q in enumerate(cs)]; V=[];F=[];o=0; sc=col(side) if side is not None else col(c)*.55; sem=em if sem is None else sem
    for i,q in enumerate(cs):
        if dep[i]%2: continue
        hs=[p for j,p in enumerate(cs) if dep[j]==dep[i]+1 and inside(p[0],q)]; q=q if _area(q)>0 else q[::-1]; hs=[p if _area(p)<0 else p[::-1] for p in hs]; pts=np.concatenate([q]+hs); ends=np.cumsum([len(q)]+[len(p) for p in hs]).astype(np.uint32); t=np.asarray(earcut.triangulate_float64(pts,ends)).reshape(-1,3).astype(int)
        a=pts[t]; w=(a[:,1,0]-a[:,0,0])*(a[:,2,1]-a[:,0,1])-(a[:,2,0]-a[:,0,0])*(a[:,1,1]-a[:,0,1]); t=np.where(w[:,None]>0,t,t[:,::-1]); n=len(pts)
        V.append(vtx(np.c_[pts,np.full(n,z+depth/2)],(0,0,1),c,em)); F.append(t+o); o+=n; V.append(vtx(np.c_[pts,np.full(n,z-depth/2)],(0,0,-1),c,em)); F.append(t[:,::-1]+o); o+=n
        for lp in [q]+hs:
            m=len(lp); nx=np.roll(lp,-1,0); d=nx-lp; nn=np.stack([d[:,1],-d[:,0]],1); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
            P=np.concatenate([np.c_[lp,np.full(m,z+depth/2)],np.c_[nx,np.full(m,z+depth/2)],np.c_[nx,np.full(m,z-depth/2)],np.c_[lp,np.full(m,z-depth/2)]]); N=np.tile(np.c_[nn,np.zeros(m)],(4,1)); k=np.arange(m); V.append(vtx(P,N,sc,sem)); F.append(np.concatenate([np.stack([k,k+3*m,k+2*m],1),np.stack([k,k+2*m,k+m],1)])+o); o+=4*m
    return Mesh(np.concatenate(V),np.concatenate(F))
def ring(n,r=1.,ph=0.): a=np.arange(n)/n*TAU+ph; return np.stack([np.cos(a)*r,np.sin(a)*r],1)
def tube(path,rad,seg=8,c=(1,1,1),birth=None,flex=None,cols=None,caps=True):
    P=np.asarray(path,float); n=len(P); r=np.broadcast_to(rad,n).astype(float); d=np.gradient(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); a=np.array([1.,0,0]) if abs(d[0][0])<.8 else np.array([0,0,1.]); x=np.cross(a,d[0]); x/=np.linalg.norm(x); X=[x]
    for i in range(1,n): x=x-d[i]*(x@d[i]); x/=max(np.linalg.norm(x),1e-9); X.append(x)
    X=np.array(X); Z=np.cross(X,d); th=np.arange(seg)/seg*TAU; N=(np.cos(th)[:,None,None]*X+np.sin(th)[:,None,None]*Z); V=P+N*r[None,:,None]; b=np.zeros(n) if birth is None else np.asarray(birth,float); fl=np.zeros(n) if flex is None else np.asarray(flex,float)
    C_=np.tile(np.array([col(q) for q in cols]),(seg,1)) if cols is not None else c; m=Mesh(vtx(V.reshape(-1,3),N.reshape(-1,3),C_,0.,np.tile(fl,seg),np.tile(b,seg)),grid_faces(seg,n,True)[:,::-1]); 
    if birth is not None: m.cen=np.ascontiguousarray(np.tile(P,(seg,1)),f4)
    return m
def leafm(L=1.,w=.42,bend=.25,c=(1,1,1),c2=None,nu=3,nv=5,fold=.18):
    """leaf along +y from origin, facing +z"""
    v=np.linspace(0,1,nv); u=np.linspace(-1,1,nu); U,Vv=np.meshgrid(u,v,indexing='ij'); wid=w*np.sin(np.pi*np.clip(Vv,0.02,.985)**.8); P=np.stack([U*wid*L*.5,Vv*L*np.cos(bend*Vv),-np.sin(bend*Vv)*Vv*L*.6+np.abs(U)*fold*wid*L*.5],-1).reshape(-1,3); F=grid_faces(nu,nv)
    N=np.zeros_like(P); a,b,cc=P[F[:,0]],P[F[:,1]],P[F[:,2]]; fn=np.cross(b-a,cc-a)
    for k in range(3): np.add.at(N,F[:,k],fn)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12); C_=col(c) if c2 is None else col(c)*(1-Vv.reshape(-1,1))+col(c2)*Vv.reshape(-1,1); return Mesh(vtx(P,N,C_,0.,Vv.ravel()),F)
def terrain(h,x0,x1,z0,z1,nx,nz,cf):
    x=np.linspace(x0,x1,nx); z=np.linspace(z0,z1,nz); X,Z=np.meshgrid(x,z,indexing='ij'); Y=h(X,Z); e=.5*((x1-x0)/nx); dx=(h(X+e,Z)-h(X-e,Z))/(2*e); dz=(h(X,Z+e)-h(X,Z-e))/(2*e); N=np.stack([-dx,np.ones_like(Y),-dz],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True); P=np.stack([X,Y,Z],-1)
    return Mesh(vtx(P.reshape(-1,3),N.reshape(-1,3),np.asarray(cf(X,Y,Z,N)).reshape(-1,3)),grid_faces(nx,nz)[:,::-1])
def puff(n=9,seed=0,c=(1,1,1),flat=.55,sp=1.):
    r=np.random.RandomState(seed); ms=[]
    for i in range(n): a=r.uniform(0,TAU); d=r.uniform(0,1)**.6*sp; q=.35+.45*(1-d/sp)*r.uniform(.7,1.2); ms.append(sphere(1,14,9,c).xf(T(math.cos(a)*d*1.5,q*.6*flat+r.uniform(-.05,.15),math.sin(a)*d*.8)@S(q*1.15,q*flat*1.5,q)))
    return merge(ms)
# ------------------------------------------------------------------ type
_F={}
def font(path):
    if path not in _F:
        from fontTools.ttLib import TTFont
        f=TTFont(path); _F[path]=(f,f.getGlyphSet(),f.getBestCmap(),f['head'].unitsPerEm,f['hmtx'])
    return _F[path]
def _flat(gs,name,n=7):
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    p=DecomposingRecordingPen(gs); gs[name].draw(p); out=[];cur=[]
    for op,a in p.value:
        if op=='moveTo': cur=[a[0]]
        elif op=='lineTo': cur.append(a[0])
        elif op=='qCurveTo':
            pts=list(a); p0=cur[-1]
            for i in range(len(pts)-1):
                c_=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                for k in range(1,n+1): t=k/n; cur.append(((1-t)**2*p0[0]+2*t*(1-t)*c_[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*c_[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=cur[-1];c1,c2,e=a
            for k in range(1,n+1): t=k/n; cur.append(tuple((1-t)**3*p0[j]+3*t*(1-t)**2*c1[j]+3*t*t*(1-t)*c2[j]+t**3*e[j] for j in (0,1)))
        elif op in('closePath','endPath'):
            if len(cur)>2:
                q=np.array(cur,float)
                if np.allclose(q[0],q[-1]): q=q[:-1]
                keep=np.linalg.norm(q-np.roll(q,1,0),axis=1)>1e-6; out.append(q[keep])
            cur=[]
    return out
def text_mesh(txt,path,size=1.,depth=.18,c=(1,1,1),side=None,em=0.,track=0.,sem=None):
    """returns list of (mesh, x_center) per word, total width; baseline y=0, centred on x"""
    f,gs,cm,upm,hm=font(path); k=size/upm; x=0; words=[];cur=[];x0=0
    for ch in txt+' ':
        g=cm.get(ord(ch),'.notdef') 
        if ch==' ':
            if cur: words.append((cur,x0,x)); cur=[]
            x+=hm[g][0]*k+track*size; x0=x; continue
        cur.append([q*k+np.array([x,0]) for q in _flat(gs,g)]); x+=hm[g][0]*k+track*size
    W=words[-1][2]; out=[]
    for gl,a,b in words:
        ctr=(a+b)/2; ms=[extrude([q-np.array([ctr,0]) for q in g],depth,c,side,0.,em,sem) for g in gl if g]; out.append((merge(ms),ctr-W/2))
    return out,W
