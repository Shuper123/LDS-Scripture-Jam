"""sculpting: soft shapes melted together (signed distance fields), turned into smooth meshes, and kept on disk so they are only built once"""
import hashlib, inspect, json, sys
from geo import *
from skimage.measure import marching_cubes
CACHE=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'out','cache')
_src={}
def _stamp(mod):
    if mod not in _src: _src[mod]=hashlib.md5(open(mod,'rb').read()).hexdigest()
    return _src[mod]
_mem={}
def built(key,fn,*mods):
    """fn() -> Mesh or tuple of Meshes, built once and saved; built again when the calling module (or any of mods) changes"""
    f=sys._getframe(1).f_code.co_filename; k=hashlib.md5(repr((key,_stamp(os.path.abspath(f)),_stamp(os.path.abspath(__file__)))+tuple(_stamp(m) for m in mods)).encode()).hexdigest()
    if k in _mem: return _mem[k]
    p=os.path.join(CACHE,k+'.npz')
    if os.path.exists(p):
        try:
            with np.load(p) as z: n=int(z['n']); out=[Mesh(z[f'V{i}'],z[f'F{i}'],z[f'C{i}'] if f'C{i}' in z else None) for i in range(n)]; out=out[0] if int(z['one']) else tuple(out)
            _mem[k]=out; return out
        except Exception: pass
    out=fn(); ms=[out] if isinstance(out,Mesh) else list(out); d={'n':len(ms),'one':int(isinstance(out,Mesh))}
    for i,m in enumerate(ms):
        d[f'V{i}'],d[f'F{i}']=m.V,m.F
        if m.cen is not None: d[f'C{i}']=m.cen
    os.makedirs(CACHE,exist_ok=True); t=f'{p}.{os.getpid()}.tmp.npz'; np.savez(t,**d); os.replace(t,p); _mem[k]=out; return out
def kept(key,fn,*mods):
    """fn() -> numbers, words and lists of them that take long to work out: done once and saved, and done again when the calling module (or any of mods) changes"""
    f=sys._getframe(1).f_code.co_filename; k='kept_'+hashlib.md5(repr((key,_stamp(os.path.abspath(f)))+tuple(_stamp(m) for m in mods)).encode()).hexdigest()
    if k in _mem: return _mem[k]
    p=os.path.join(CACHE,k+'.json')
    try: out=json.load(open(p))
    except Exception:
        out=json.loads(json.dumps(fn())); os.makedirs(CACHE,exist_ok=True); t=f'{p}.{os.getpid()}.tmp'
        with open(t,'w') as g: json.dump(out,g)
        os.replace(t,p)
    _mem[k]=out; return out
# ------------------------------------------------------------------ distance shapes: P is (n,3)
def smin(a,b,k):
    if k<=0: return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)/k; return np.minimum(a,b)-h*h*k*.25
def smax(a,b,k): return -smin(-a,-b,k)
def ell(P,c,r,M=None):
    q=P-np.asarray(c,f4); q=q if M is None else q@np.asarray(M,f4)
    r=np.asarray(r,f4); k0=np.sqrt(((q/r)**2).sum(1)); k1=np.sqrt(((q/(r*r))**2).sum(1)); return k0*(k0-1)/np.maximum(k1,1e-6)
def ball_(P,c,r): return np.sqrt(((P-np.asarray(c,f4))**2).sum(1))-r
def cone(P,a,b,ra,rb):
    """capsule from a to b whose radius runs from ra to rb"""
    a,b=np.asarray(a,f4),np.asarray(b,f4); ab=b-a; h=np.clip((P-a)@ab/max(float(ab@ab),1e-9),0,1); return np.sqrt(((P-a-h[:,None]*ab)**2).sum(1))-(ra+(rb-ra)*h)
def box_(P,c,h,r=0.,M=None):
    q=P-np.asarray(c,f4); q=q if M is None else q@np.asarray(M,f4); q=np.abs(q)-(np.asarray(h,f4)-r); return np.sqrt((np.maximum(q,0)**2).sum(1))+np.minimum(q.max(1),0)-r
def sculpt(f,lo,hi,h,c=(1,1,1),cf=None,steps=2):
    """mesh of f(P)=0 inside the box lo..hi with cells of size h. cf(P,N)->colours"""
    lo,hi=np.asarray(lo,float),np.asarray(hi,float); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[(lo[i]+np.arange(n[i])*h).astype(f4) for i in range(3)]
    # a coarse look first, then full detail only near the surface
    q=4; sub=[np.arange(0,n[i]+q-1,q) for i in range(3)]; g=np.stack(np.meshgrid(*[(lo[i]+sub[i]*h).astype(f4) for i in range(3)],indexing='ij'),-1); D0=f(g.reshape(-1,3)).reshape(g.shape[:3]).astype(f4)
    D=np.repeat(np.repeat(np.repeat(D0,q,0),q,1),q,2)[:n[0],:n[1],:n[2]].copy(); near=np.abs(D0)<q*h*1.9; m=np.zeros_like(near)
    for a in (0,1):
        for b in (0,1):
            for d in (0,1): m[a:,b:,d:]|=near[:near.shape[0]-a or None,:near.shape[1]-b or None,:near.shape[2]-d or None]; m[:m.shape[0]-a or None,:m.shape[1]-b or None,:m.shape[2]-d or None]|=near[a:,b:,d:]
    M=np.repeat(np.repeat(np.repeat(m,q,0),q,1),q,2)[:n[0],:n[1],:n[2]]; I=np.nonzero(M); Q=np.stack([ax[0][I[0]],ax[1][I[1]],ax[2][I[2]]],1); o=np.empty(len(Q),f4)
    for i in range(0,len(Q),400000): o[i:i+400000]=f(Q[i:i+400000])
    D[I]=o; V,F,_,_=marching_cubes(D,0.); P=(V*h+lo).astype(f4); e=h*.35; 
    def grad(P): return np.stack([f(P+d)-f(P-d) for d in (np.eye(3)*e).astype(f4)],1)/(2*e)
    for _ in range(steps): G=grad(P); P=P-np.clip(f(P)/np.maximum((G*G).sum(1),.09),-h,h)[:,None]*G
    G=grad(P); N=G/np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9); m=Mesh(vtx(P,N,c),F[:,::-1])
    a,b,c_=P[m.F[:,0]],P[m.F[:,1]],P[m.F[:,2]]
    if (np.cross(b-a,c_-a)*N[m.F[:,0]]).sum()<0: m=Mesh(m.V,m.F[:,::-1])
    if cf is not None: m.V[:,6:9]=cf(P,N)
    return m
def normals(P,F):
    N=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
    for k in range(3): np.add.at(N,F[:,k],fn)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
def lock(path,w,t,up,seg=7,c=(1,1,1),c2=None,tw=0.,em=0.):
    """a strand of hair (or a strap): a tapered band following path, w wide and t thick at each point, its flat side towards up"""
    P=np.asarray(path,float); n=len(P); w=np.broadcast_to(w,n).astype(float); t=np.broadcast_to(t,n).astype(float); U=np.broadcast_to(np.asarray(up,float),(n,3)); d=np.gradient(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9)
    S_=np.cross(d,U); S_/=np.maximum(np.linalg.norm(S_,axis=1,keepdims=True),1e-9); Z=np.cross(S_,d)
    if tw: a=np.linspace(0,tw,n)[:,None]; S_,Z=S_*np.cos(a)+Z*np.sin(a),Z*np.cos(a)-S_*np.sin(a)
    th=np.arange(seg)/seg*TAU; X=P+np.cos(th)[:,None,None]*S_*w[None,:,None]+np.sin(th)[:,None,None]*Z*t[None,:,None]; F=grid_faces(seg,n,True); X=X.reshape(-1,3); N=normals(X,F)
    if (N*(X-np.tile(P,(seg,1)))).sum()<0: F=F[:,::-1]; N=-N
    k=np.linspace(0,1,n); C_=col(c)[None]*(1-k[:,None])+(col(c) if c2 is None else col(c2))[None]*k[:,None]; return Mesh(vtx(X,N,np.tile(C_,(seg,1)),em),F)
def bez(p,n=10):
    """smooth curve through the points p (n samples)"""
    p=np.asarray(p,float); k=len(p); x=np.linspace(0,k-1,n); i=np.minimum(x.astype(int),k-2); t=(x-i)[:,None]; a=p[np.maximum(i-1,0)]; b=p[i]; c=p[i+1]; d=p[np.minimum(i+2,k-1)]
    return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)
