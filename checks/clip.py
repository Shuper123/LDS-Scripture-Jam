"""find body parts and props that pass through each other, for every shot, measured in world units and in 1080p pixels"""
import ctypes,json,time,collections; from _start import *
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
G=ctypes.CDLL(ROOT+'/checks/libgeomq.so'); fp=ctypes.POINTER(ctypes.c_float); ip=ctypes.POINTER(ctypes.c_int)
def wind(P,V,F): P=np.ascontiguousarray(P,f4); V=np.ascontiguousarray(V,f4); F=np.ascontiguousarray(F,np.int32); o=np.zeros(len(P),f4); G.wind(P.ctypes.data_as(fp),len(P),V.ctypes.data_as(fp),F.ctypes.data_as(ip),len(F),o.ctypes.data_as(fp)); return np.abs(o)
def dist(P,V,F): P=np.ascontiguousarray(P,f4); V=np.ascontiguousarray(V,f4); F=np.ascontiguousarray(F,np.int32); o=np.zeros(len(P),f4); G.dist(P.ctypes.data_as(fp),len(P),V.ctypes.data_as(fp),F.ctypes.data_as(ip),len(F),o.ctypes.data_as(fp)); return o
_C={}
def comps(m):
    """closed connected components of a mesh: (V,F,sample indices,lo,hi)"""
    k=id(m)
    if k in _C: return _C[k][1]
    V=np.asarray(m.V[:,:3],float); F=np.asarray(m.F); o=[]
    if len(F)>400000: _C[k]=(m,[]); return []
    q=np.round(V/1e-4).astype(np.int64); _,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel(); W_=inv[F]; W_=W_[(W_[:,0]!=W_[:,1])&(W_[:,1]!=W_[:,2])&(W_[:,0]!=W_[:,2])]; n=inv.max()+1; U=np.zeros((n,3)); U[inv]=V
    g=coo_matrix((np.ones(len(W_)*2),(np.r_[W_[:,0],W_[:,1]],np.r_[W_[:,1],W_[:,2]])),shape=(n,n)); nc,lab=connected_components(g,directed=False); fl=lab[W_[:,0]]; od=np.argsort(fl,kind='stable'); fl=fl[od]; W_=W_[od]; b=np.flatnonzero(np.r_[True,fl[1:]!=fl[:-1]]); b=np.r_[b,len(fl)]
    for i in range(len(b)-1):
        f=W_[b[i]:b[i+1]]; e=np.sort(np.r_[f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]],axis=1); _,c=np.unique(e,axis=0,return_counts=True); closed=(c==1).mean()<.04; u,fi=np.unique(f,return_inverse=True); v=U[u]; o.append(dict(V=v,F=fi.reshape(-1,3),lo=v.min(0),hi=v.max(0),closed=closed,n=len(v)))
    _C[k]=(m,o); return o
REC=[]; 
class PR: pass
PN=['body','head','upperarmL','forearmL','handL','upperarmR','forearmR','handR','thighL','shinL','shoeL','thighR','shinR','shoeR']
_od=lumen.Shot.draw; _pd=people.Person.draw; INP=[False]
def sd(s,mesh,M,mt,tint=(1,1,1),ph=0.,static=False):
    if not INP[0]: REC.append(('prop',mesh,np.asarray(M,float),mt))
    return _od(s,mesh,M,mt,tint,ph,static)
def pd(s,shot,M,p):
    pr=s.parts(M,p); REC.append(('person',s,[(m,np.asarray(X,float)) for m,X,_,_ in pr],p)); INP[0]=True
    try:
        for m,X,mt,tn in pr: shot.draw(m,X,mt,tn)
    finally: INP[0]=False
lumen.Shot.draw=sd; people.Person.draw=pd; film.Shot.draw=sd
def wparts(parts):
    """world space closed components for each body part"""
    o=[]
    for (m,X),nm in zip(parts,PN):
        for j,c in enumerate(comps(m)):
            if c['n']<30: continue
            v=c['V']@X[:3,:3].T+X[:3,3]; o.append(dict(part=nm,j=j,V=v,F=c['F'],lo=v.min(0),hi=v.max(0),closed=c['closed'],S=v[np.linspace(0,len(v)-1,min(len(v),70 if nm in('body','head') else 40)).astype(int)]))
    return o
def pen(A,B):
    """deepest point of A's surface inside closed component B"""
    if (A['lo']>B['hi']-.004).any() or (A['hi']<B['lo']+.004).any() or not B['closed']: return 0.,None
    S=A['S']; k=((S>B['lo'])&(S<B['hi'])).all(1); S=S[k]
    if not len(S): return 0.,None
    w=wind(S,B['V'],B['F']); S=S[w>.5]
    if not len(S): return 0.,None
    d=dist(S,B['V'],B['F']); i=int(np.argmax(d)); return float(d[i]),S[i]
