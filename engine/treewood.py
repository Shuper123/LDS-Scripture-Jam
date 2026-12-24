"""the wood of the great tree in one piece: trunk, heavy limbs and roots melted together, with ridges of bark running along each of them"""
from sculpt import *
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree
from world import Tree
rnd=np.random.RandomState
class Spine:
    """the centre line of a limb, finely sampled: C points, R radius, B when it grows (0..1), X and Z a frame that does not twist, s the length so far"""
    def __init__(s,P,R,B,k,ridges,depth,st=.03,seed=0):
        P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(int(L[-1]/st),8)+1; q=np.linspace(0,L[-1],n)
        s.C=np.stack([CubicSpline(L,P[:,i])(q) for i in range(3)],1); s.R=PchipInterpolator(L,R)(q); s.B=np.interp(q,L,B); s.s=q; s.k,s.ridges,s.depth,s.seed=k,ridges,depth,seed
        d=np.gradient(s.C,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); a=np.array([1.,0,0]) if abs(d[0][0])<.8 else np.array([0,0,1.]); x=np.cross(a,d[0]); X=[x/np.linalg.norm(x)]
        for i in range(1,n): x=X[-1]-d[i]*(X[-1]@d[i]); X.append(x/np.linalg.norm(x))
        s.d=d; s.X=np.array(X); s.Z=np.cross(s.X,d); s.t=cKDTree(s.C); m=s.R.max()+max(k,.32); s.lo,s.hi=s.C.min(0)-m,s.C.max(0)+m
    def near(s,P):
        """points of P close to this limb: which, how far from its bark, the nearest sample"""
        i=np.nonzero(((P>s.lo)&(P<s.hi)).all(1))[0]
        if not len(i): return i,np.zeros(0,f4),i
        d,j=s.t.query(P[i],workers=-1); return i,(d-s.R[j]).astype(f4),j
def _soft(X,F,n=1,a=.5):
    """each corner of a mesh moves towards the middle of its neighbours"""
    from scipy.sparse import coo_matrix
    i=np.r_[F[:,0],F[:,1],F[:,2]]; j=np.r_[F[:,1],F[:,2],F[:,0]]; m=len(X); A=coo_matrix((np.ones(2*len(i),f4),(np.r_[i,j],np.r_[j,i])),shape=(m,m)).tocsr(); d=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]
    for _ in range(n): X=X*(1-a)+(A@X)/d*a
    return X.astype(f4)
def rootlines(n=9,R0=.62,seed=0,dive=0.,L=(1.4,2.4)):
    """roots that leave the trunk well above the ground, run out, fork and thin away. dive: how far their tips go down (0: they hug the ground)"""
    r=rnd(seed); out=[]; k=R0/.62
    for i in range(n):
        a=i/n*TAU+r.uniform(-.2,.2); l=r.uniform(*L)*k; w=r.uniform(-.45,.45); ph=r.uniform(0,TAU); wob=r.uniform(.05,.13); dv=dive*r.uniform(.75,1.3)
        def at(t,a=a,l=l,w=w,ph=ph,wob=wob,dv=dv): b=a+w*t+wob*np.sin(5.2*t+ph); q=k*.40+l*t; y=k*.30*np.clip(1-t,0,1)**2.2-.05-.07*t-dv*t**1.7; return np.stack([np.cos(b)*q,y,np.sin(b)*q],-1)
        t=np.linspace(0,1,10); up=np.stack([[math.cos(a)*k*q,k*y,math.sin(a)*k*q] for q,y in ((.20,1.02),(.27,.66))]); P=np.r_[up,at(t)]; big=r.uniform(.85,1.15); R=np.r_[k*.10,k*.17,k*(.245*big*(1-t)**.85+.012)]; out.append((P,R,np.r_[.05,.03,.02+t*.16]))
        for j in range(2 if l>1.7*k else 1):       # forks
            t0=r.uniform(.30,.44)+.22*j; sd=1 if (i+j)%2 else -1; u=np.linspace(0,1,7); lf=(1-t0)*r.uniform(.70,1.0); base=at(t0+lf*u); b=a+w*t0; off=np.array([-math.sin(b),0,math.cos(b)])*sd*l*(.30+.10*r.rand()); Q=base+off*(u**1.15)[:,None]*lf/.6; Q[:,1]-=.05*u+.35*dv*u*lf*r.uniform(-.6,.6); R1=k*(.245*(1-t0)**.85)*.74; out.append((Q,R1*(1-u)**.85+.010*k,.02+(t0+u*lf)*.16))
    return out
def treewood(t,seed=3,H=5.2,R0=.62,h=.03,dive=0.,moss=.35,c1='#5a3a2c',c2='#a87a58',thin='#7a5642'):
    """t: world.Tree, whose skeleton this follows. The thin twigs stay plain tubes"""
    k=H/5.2; sp=[]; twigs=[]
    for j,(P,R,dep,b) in enumerate(t.tubes):
        b=b/t.maxl
        if dep==0:
            y=P[:,1]; R=R0*(1-.42*np.linspace(0,1,len(P))**.7)+R0*.42*np.exp(-np.linspace(0,1,len(P))*7)
            if dive: P=np.r_[[[0,-.62*k,0],[0,-.30*k,0]],P]; R=np.r_[R0*.42,R0*.95,R]; b=np.r_[0,0,b]
            sp.append(Spine(P,R,b,.26*k,6.4,.105,seed=j+seed))
        elif dep==1: d=P[1]-P[0]; P=np.r_[[P[0]-np.array([d[0]*.10,.34*k,d[2]*.10])],P]; sp.append(Spine(P,np.r_[R[0]*1.05,R[0]*1.12,R[1:]],np.r_[b[0],b],.30*k,4.2,.11,seed=j+seed))
        elif dep==2: d=P[1]-P[0]; sp.append(Spine(np.r_[[P[0]-d*.35],P],np.r_[R[0]*.9,R],np.r_[b[0],b],.13*k,3.2,.10,.022,j+seed))
        else: twigs.append(tube(P,R,max(5,10-dep),birth=b,cols=[thin]*len(P)))
    for j,(P,R,b) in enumerate(rootlines(9 if not dive else 11,R0,seed+40,dive,(1.4,2.4) if not dive else (1.3,2.1))): sp.append(Spine(P,R,b,.24*k if len(P)==12 else .10*k,3.0,.10,.012,j+90+seed))
    def f(P):
        D=np.full(len(P),9.,f4)
        for q in sp:
            i,d,_=q.near(P)
            if len(i): D[i]=smin(D[i],d,q.k)
        return D if dive else smax(D,-(P[:,1]+.42*k),.06)
    lo=np.min([q.lo for q in sp],0)+.2; hi=np.max([q.hi for q in sp],0)-.2; m=sculpt(f,lo,hi,h*k); P,N=m.V[:,:3].astype(f4),m.V[:,3:6].astype(f4); n=len(P); near=[q.near(P) for q in sp]; Dm=np.full(n,9.,f4)
    for i,d,_ in near: Dm[i]=np.minimum(Dm[i],d)
    W=np.zeros(n); hh=np.zeros(n); amp=np.zeros(n); C=np.zeros((n,3)); B=np.zeros(n)
    for q,(i,d,j) in zip(sp,near):                                   # the bark of every limb close by, faded into one another where they meet
        o=np.nonzero(d-Dm[i]<.30*k)[0]
        if not len(o): continue
        i,j,d=i[o],j[o],d[o]; w=np.exp(-(d-Dm[i])/(.055*k)); v=P[i]-q.C[j]; y=q.s[j]+(v*q.d[j]).sum(1); th=np.arctan2((v*q.Z[j]).sum(1),(v*q.X[j]).sum(1)); a=th+.35*np.sin(y*.9/k+q.seed)+.16*y/k; ca,sa=np.cos(a)*q.ridges,np.sin(a)*q.ridges
        f1=fbm(ca+q.seed*3.1,sa,y*.75/k+q.seed,4); f2=fbm(ca*2.6+q.seed,sa*2.6,y*2.1/k+q.seed*2,3); g=np.clip(1-np.abs(2*f1-1)*2.2,0,1)**.8*.75+f2*.45
        W[i]+=w; hh[i]+=w*g; amp[i]+=w*q.depth*np.minimum(q.R[j],.62*k); C[i]+=w[:,None]*q.C[j]; B[i]+=w*q.B[j]
    W=np.maximum(W,1e-9); hh/=W; amp/=W; C/=W[:,None]; B/=W; ao=np.clip(.35+.65*f(P+N*.16*k)/(.16*k),0,1)*np.clip(.5+.5*f(P+N*.34*k)/(.34*k),0,1)**.6
    P2=_soft((P+N*((hh-.55)*2*amp)[:,None]).astype(f4),m.F,1,.6); N2=_soft(normals(P2,m.F),m.F,2,.6); N2/=np.maximum(np.linalg.norm(N2,axis=1,keepdims=True),1e-9); N2*=np.sign((N2*N).sum(1).mean()); g=np.clip(hh*.95,0,1)[:,None]; c=(col(c1)*(.42+.40*g)*(1-g)+col(c2)*(.55+.55*g)*g)*(.50+.50*ao[:,None])
    if moss: q=np.clip((N2[:,1]-.45)/.4,0,1)*np.clip(1.15*k-P2[:,1],0,1)*np.clip(fbm(P2[:,0]*3.1+7,P2[:,1]*3.1,P2[:,2]*3.1,3)*3.2-1.35,0,1)*moss; c=c*(1-q[:,None])+col('#6f8f3e')*(.45+.6*g)*q[:,None]
    out=Mesh(vtx(P2,N2,c,0.,0.,B),m.F); out.cen=np.ascontiguousarray(C,f4); return merge([out]+twigs)
def greatwood(seed=3,H=5.2,R0=.62,fine=False,dive=0.,moss=.35,k={}):
    """treewood() of Tree(seed), kept on disk"""
    return built(('greatwood',seed,H,R0,fine,dive,moss,sorted(k.items())),lambda:treewood(Tree(seed=seed,H=H,R0=R0,leaves=10,lights=10,**k),seed,H,R0,.022 if fine else .03,dive,moss),os.path.join(os.path.dirname(os.path.abspath(__file__)),'world.py'))
