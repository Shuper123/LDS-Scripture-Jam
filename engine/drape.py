"""Cloth that lies over the legs. The part of a coat, a dress or a robe below the waist hangs from the waist like threads that keep their length: they slide over the thighs,
fall from the knees, and lie flat on a seat or on the ground. So a knee lifts the hem instead of poking through it. The result depends on the pose alone, never on the frame before."""
from geo import *
from scipy.interpolate import PchipInterpolator
from scipy.sparse import csr_matrix
from figure import PROF
from lumen import _L,C
CLOTH_OUT=_L.cloth_out; CLOTH_OUT.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*6+[C.c_int]+[C.c_void_p]*2; CLOTH_OUT.restype=None
NC,NR,SQ=40,15,.86; TOP=dict(coat=.68,dress=.60,robe=.66)
_TH=np.arange(NC)/NC*TAU; _OUT=np.stack([np.sin(_TH),0*_TH,np.cos(_TH)],-1)
def _bs(u): return np.stack([(1-u)**3,3*u**3-6*u*u+4,-3*u**3+3*u*u+3*u+1,u**3],-1)/6.
def _unit(v): return v/np.maximum(np.sqrt((v*v).sum(-1,keepdims=True)),1e-9)
class Weave:
    """ties the vertices of a body's meshes to a small net of NC threads with NR knots each"""
    def __init__(s,ms,style):
        ys,rs=PROF[style]; f=PchipInterpolator(ys,rs); s.top,s.lo=TOP[style],ys[1]; s.y=np.linspace(s.top,s.lo,NR); r=f(s.y); s.S0=np.stack([np.sin(_TH)[:,None]*r,np.broadcast_to(s.y,(NC,NR)),SQ*np.cos(_TH)[:,None]*r],-1); s.part=[]
        for m in ms:
            V=m.V[:,:3].astype(float); i=np.flatnonzero(V[:,1]<s.top)
            if not len(i): s.part.append(None); continue
            P=V[i]; th=np.arctan2(P[:,0],P[:,2]/SQ); rv=np.hypot(P[:,0],P[:,2]/SQ); y=np.clip(P[:,1],s.lo,s.top); q=rv/f(y); cap=(q<.90)&(P[:,1]<s.lo+.07)   # cap: the dark inside that closes the coat from below
            u=(th/TAU*NC)%NC; j=np.floor(u).astype(int); wu=_bs(u-j); v=(s.top-y)/(s.top-s.lo)*(NR-1); k=np.floor(v).astype(int); wv=_bs(v-k); n=len(i); R,C_,W_=[],[],[]
            for a in range(4):
                for b in range(4):
                    kk=np.clip(k-1+b,0,NR-1); R.append(np.arange(n)); C_.append(((j-1+a)%NC)*NR+kk); W_.append(np.where(cap,wu[:,a]*wv[:,b]*np.clip(q,0,1),wu[:,a]*wv[:,b]))
            c=np.flatnonzero(cap); R.append(np.repeat(c,NC)); C_.append(np.tile(np.arange(NC)*NR+NR-1,len(c))); W_.append(np.repeat(np.clip(1-q[c],0,1)/NC,NC))
            fy=f(y); e=P-np.stack([np.sin(th)*fy,y,SQ*np.cos(th)*fy],-1); e[cap]=0; N0=_unit(np.stack([np.sin(th),0*th,np.cos(th)/SQ],-1))
            s.part.append((i,csr_matrix((np.concatenate(W_),(np.concatenate(R),np.concatenate(C_))),shape=(n,NC*NR)),e,m.V[i,3:6].astype(float),P,np.where(cap,-1.,np.clip((e*N0).sum(1),-.02,.05))))
def _frames(S):
    a=_unit(np.roll(S,-1,0)-np.roll(S,1,0)); b=np.empty_like(S); b[:,1:-1]=S[:,2:]-S[:,:-2]; b[:,0]=S[:,1]-S[:,0]; b[:,-1]=S[:,-1]-S[:,-2]; n=_unit(np.cross(a,b)); b=np.cross(n,a); return np.stack([a,b,n],-1)
class Legs:
    """the room the cloth can't enter: everything between the two legs, the ground and the seat. All in the body's own directions, in shares of its size"""
    def __init__(s,a,k,n,floor,up,seat=None,fwd=None):
        t=np.linspace(0,1,5)[:,None]; L=lambda u,v:u*(1-t)+v*t; A=np.concatenate([L(*a),L(*k)]); B=np.concatenate([L(*k),L(*n)]); s.A,s.D=A,B-A; s.l2=np.maximum((s.D**2).sum(1),1e-9); s.r0=np.repeat([.082,.0755],5); s.r1=np.repeat([.0755,.0735],5); s.A,s.D=np.ascontiguousarray(s.A),np.ascontiguousarray(s.D); s.upf=np.array([*up,floor],float); s.st=None if seat is None else np.array([*fwd,*seat],float)
    def out(s,P,c):
        """push points out to the clearance c -> points, how far they moved"""
        Q=np.array(P,float); c=np.ascontiguousarray(np.broadcast_to(np.asarray(c,float),Q.shape[:-1])); d=lambda a:a.ctypes.data_as(C.c_void_p); CLOTH_OUT(d(Q),c.size,d(c),d(s.A),d(s.D),d(s.l2),d(s.r0),d(s.r1),len(s.l2),d(s.upf),None if s.st is None else d(s.st)); m=Q-P; return Q,np.sqrt((m*m).sum(-1))
def hang(w,sc,legs,down,c=.013):
    """hang the threads: sc = the body's size along its own x, y, z; down(k): turns a direction of the body towards the pull of the earth, k 0 at the waist .. 1 at the hem"""
    S0=w.S0*sc; S=S0.copy(); st=S0[:,1:]-S0[:,:-1]; ds=np.sqrt((st*st).sum(-1)); p=S0[:,0]; hold=np.zeros(NC)
    for i in range(1,NR):
        d0=_unit(down(st[:,i-1],i/(NR-1))); d=_unit(d0+_OUT*(.9*hold)[:,None]); l=ds[:,i-1][:,None]
        for _ in range(3): q=p+d*l; o,h=legs.out(q,c); on=np.clip(h/(.25*l[:,0]),0,1); d=_unit(o-p+_OUT*(on*.30)[:,None]*l)
        p,h=legs.out(p+d*l,c); hold=np.maximum(on,.0); S[:,i]=p
    for _ in range(3):
        D=S-S0; D=(np.roll(D,1,0)+2*D+np.roll(D,-1,0))/4; E=D.copy(); E[:,1:-1]=(D[:,:-2]+2*D[:,1:-1]+D[:,2:])/4; E[:,-1]=(D[:,-2]+D[:,-1])/2; E[:,0]=0; S,_=legs.out(S0+E,c)
    S[:,0]=S0[:,0]; return S0,S
def apply(w,ms,outm,sc,legs,down):
    """put the hung cloth into the meshes outm (copies of ms)"""
    S0,S=hang(w,sc,legs,down); D=(S-S0).reshape(-1,3); F=_frames(S)@np.swapaxes(_frames(S0),-1,-2); F=F.reshape(-1,9)
    for m,o,pt in zip(ms,outm,w.part):
        if pt is None: continue
        i,W,e,n,P,d=pt; R=(W@F).reshape(-1,3,3); q=P*sc+W@D+np.einsum('nij,nj->ni',R,e*sc)-e*sc; k=d>-.5; q[k],_=legs.out(q[k],.006+np.maximum(d[k],-.004)); o.V[i,:3]=q/sc; o.V[i,3:6]=_unit(np.einsum('nij,nj->ni',R,n)); o.update()
