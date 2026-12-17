"""the viewer's two cupped hands: one smooth skin made from a distance field, so nothing can poke through anything"""
from geo import *
from skimage.measure import marching_cubes
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def cone(P,a,b,ra,rb):
    """rounded cone from a (radius ra) to b (radius rb)"""
    a=np.asarray(a,np.float32); b=np.asarray(b,np.float32); ba=b-a; pa=P-a; h=np.clip((pa@ba)/(ba@ba),0,1); return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(ra+(rb-ra)*h)
def ell(P,c,r,yaw=0.,pitch=0.,roll=0.):
    R=(RY(yaw)@RX(pitch)@RZ(roll))[:3,:3].astype(np.float32); q=(P-np.asarray(c,np.float32))@R; r=np.asarray(r,np.float32); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
# right hand, palm up. +x thumb side, -z toward the finger tips, +z toward the wrist
FING=[ # name, knuckle, yaw, curl at each joint, bone lengths, radii
 ('index',(.124,.006,-.152),.030,(.30,.52,.40),(.126,.084,.053),(.0468,.0450,.0426,.0380)),
 ('middle',(.038,.000,-.172),.004,(.30,.54,.42),(.138,.094,.056),(.0478,.0460,.0436,.0388)),
 ('ring',(-.048,.002,-.162),-.004,(.32,.56,.42),(.128,.086,.054),(.0465,.0446,.0420,.0374)),
 ('pinky',(-.126,.012,-.130),.014,(.36,.54,.40),(.100,.064,.046),(.0412,.0392,.0368,.0328))]
THUMB=[(.098,.000,.118),(.196,.034,.018),(.243,.078,-.072),(.250,.122,-.142)]; TR=(.066,.0560,.0495,.0420)
def chain(f):
    _,p,yaw,curl,L,r=f; pts=[np.array(p,float)]; a=0.
    for c,l in zip(curl,L): a+=c; d=np.array([math.sin(yaw)*math.cos(a),math.sin(a),-math.cos(yaw)*math.cos(a)]); pts.append(pts[-1]+d*l)
    return pts,r
def groove(P,c,ax,up,w=.0065,dep=.0030):
    """a skin crease across the palm side of a joint"""
    q=P-np.asarray(c,np.float32); s=q@np.asarray(ax,np.float32); u=q@np.asarray(up,np.float32); return dep*np.exp(-(s/w)**2)*np.clip(u/.03,0,1)
def field(P):
    palm=smin(ell(P,(.002,-.012,.016),(.160,.062,.190)),cone(P,(-.092,-.010,-.085),(.092,-.012,-.105),.060,.062),.05)
    palm=smin(palm,ell(P,(.104,.018,.075),(.070,.058,.125),yaw=-.42),.035)            # base of the thumb
    palm=smin(palm,ell(P,(-.108,.006,.050),(.050,.052,.125),yaw=.04),.035)             # heel of the hand
    for x,z,r in ((.118,-.112,.047),(.038,-.128,.049),(-.046,-.118,.047),(-.118,-.090,.042)): palm=smin(palm,ell(P,(x,.012,z),(r,.034,.040)),.022)   # pads under the fingers
    palm=smax(palm,-ell(P,(.002,.128,-.020),(.085,.095,.115)),.045)                     # the hollow
    wr=smin(cone(P*np.array([1,1.28,1],np.float32),(.004,-.018,.140),(.030,-.085,.420),.108,.092),cone(P*np.array([1,1.28,1],np.float32),(.030,-.085,.420),(.075,-.215,.800),.092,.108),.03)/1.1
    d=smin(palm,wr,.085)
    tb=smin(smin(cone(P,THUMB[0],THUMB[1],TR[0],TR[1]),cone(P,THUMB[1],THUMB[2],TR[1],TR[2]),.020),cone(P,THUMB[2],THUMB[3],TR[2],TR[3]),.016); tb=smin(tb,ell(P,(.2475,.108,-.108),(.041,.043,.052),pitch=.45),.012)
    for c,a,b in ((1,0,2),(2,1,3)): ax=nrm(np.array(THUMB[b])-np.array(THUMB[a])); up=nrm(np.cross(ax,[0,0,1.]) if False else np.array([-.75,.62,.05])-ax*(np.array([-.75,.62,.05])@ax)); tb=tb+groove(P,THUMB[c],ax,up,.006,.0026)
    d=smin(d,tb,.050); fs=None
    for f in FING:
        p,r=chain(f); g=cone(P,p[0],p[1],r[0],r[1]); g=smin(g,cone(P,p[1],p[2],r[1],r[2]),.012); g=smin(g,cone(P,p[2],p[3],r[2],r[3]),.010)
        for i in range(3): # soft pads between the creases
            ax=nrm(p[i+1]-p[i]); up=np.array([0,-ax[2],ax[1]])*1.; up=nrm(up*np.sign(up[1]+1e-9)); m=p[i]*(.46 if i<2 else .38)+p[i+1]*(.54 if i<2 else .62)+up*r[i+1]*.16; L=np.linalg.norm(p[i+1]-p[i]); g=smin(g,ell(P,m,(r[i+1]*.97,r[i+1]*.94,L*.46),yaw=-math.atan2(ax[0],-ax[2]),pitch=math.asin(ax[1])),.010)
        for i in (1,2): ax=nrm(nrm(p[i+1]-p[i])+nrm(p[i]-p[i-1])); up=nrm(np.array([0,-ax[2],ax[1]])); g=g+groove(P,p[i],ax,up,.0060,.0034)
        ax=nrm(p[1]-p[0]); g=g+groove(P,p[0]*.80+p[1]*.20,ax,nrm(np.array([0,-ax[2],ax[1]])),.0075,.0036)
        fs=smin(d,g,.030) if fs is None else smin(fs,smin(d,g,.030),.0045)
    return fs
def creases(P):
    """how deep in a palm line a point is, 0..1"""
    x,z=P[:,0],P[:,2]; k=0*x
    def line(pts,w,s):
        nonlocal k
        q=np.array([spline(u,[(i/(len(pts)-1),np.array(p,float)) for i,p in enumerate(pts)]) for u in np.linspace(0,1,40)]); d=np.min(np.hypot(x[:,None]-q[None,:,0],z[:,None]-q[None,:,1]),1); k=np.maximum(k,s*np.exp(-(d/w)**2))
    line([(.150,-.055),(.085,-.058),(.010,-.030),(-.060,.010),(-.110,.050)],.0060,.75)     # head line
    line([(-.165,-.040),(-.100,-.052),(-.030,-.072),(.040,-.104),(.070,-.128)],.0060,.75)   # heart line
    line([(.150,-.050),(.095,-.030),(.045,.030),(.030,.100),(.045,.165)],.0065,.85)          # life line
    return k*np.clip(P[:,1]/.02+1,0,1)
def build(h=.0046):
    lo=np.array([-.26,-.36,-.50]); hi=np.array([.34,.36,.80]); n=np.ceil((hi-lo)/h).astype(int); ax=[(lo[i]+h*np.arange(n[i])).astype(np.float32) for i in range(3)]; D=np.empty(n,np.float32)
    for s in range(0,n[0],16): X,Y,Z=np.meshgrid(ax[0][s:s+16],ax[1],ax[2],indexing='ij'); D[s:s+16]=field(np.stack([X,Y,Z],-1))
    D[:,:,-1]=1; V,F,_,_=marching_cubes(D,0.,spacing=(h,)*3); V=(V+lo).astype(np.float32)
    def grad(Q,e=.0016): return np.stack([field(Q+np.eye(3,dtype=np.float32)[i]*e)-field(Q-np.eye(3,dtype=np.float32)[i]*e) for i in range(3)],-1)
    for _ in range(2): N=grad(V); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; V=V-N*np.clip(field(V),-h,h)[:,None]
    N=grad(V); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); 
    if (np.einsum('ij,ij->i',fn,N[F[:,0]])<0).mean()>.5: F=F[:,::-1].copy()
    return V,N,F

def pair(h=.0046,tilt=.44,pitch=.13,skin='#c48a6a',tipc='#dc9680',linec='#8f5040'):
    """both hands in place: the little-finger edges rest against each other and the palms make a bowl"""
    V,N,F=build(h); k=creases(V)[:,None]; C=np.tile(col(skin),(len(V),1)); n=fbm(V[:,0]*9,V[:,1]*9,V[:,2]*9,4)[:,None]; C=C*(.93+.14*n); tip=np.clip((-V[:,2]-.27)/.13,0,1)[:,None]*.45; C=C*(1-tip)+col(tipc)*tip; mound=np.exp(-(((V-[.115,.04,.06])/[.07,.06,.12])**2).sum(1))[:,None]*.22; C=C*(1-mound)+col(tipc)*mound; C=C*(1-.38*k)+col(linec)*.38*k
    best=None
    for yaw in np.linspace(-.12,.30,43): # turn the hand until the heel and the little finger touch the middle line together
        R=(RZ(tilt)@RY(-yaw)@RX(pitch))[:3,:3]; Q=V@R.T; a=Q[(V[:,2]>-.02)&(V[:,2]<.16),0].min(); b_=Q[V[:,2]<-.16,0].min(); e=abs(a-b_)
        if best is None or e<best[0]: best=(e,yaw,R,min(a,b_))
    e,yaw,R,x0=best; Q=V@R.T; Q[:,0]-=x0; M_=N@R.T
    # close the slit: lean the inner edge of each palm onto the middle line along its whole length
    zb=np.linspace(-.40,.34,75); gz=np.array([Q[np.abs(Q[:,2]-z)<.012,0].min() if (np.abs(Q[:,2]-z)<.012).any() else np.nan for z in zb]); ok=np.isfinite(gz); gz=np.interp(zb,zb[ok],gz[ok]); gz=np.convolve(np.pad(gz,3,mode='edge'),np.ones(7)/7,'valid'); G_=np.interp(Q[:,2],zb,np.maximum(gz,0))*np.clip((.34-Q[:,2])/.12,0,1)*np.clip((Q[:,2]+.36)/.10,0,1); Q[:,0]-=(G_+.004)*np.exp(-np.maximum(Q[:,0]-G_,0)**2/.075**2)*(G_>1e-5)
    # press the two edges together: skin that would cross the middle flattens against it, with a hair of space left
    press,soft,g=.024,.0075,.0012; x=Q[:,0]-press; q=x/soft; Q[:,0]=g+soft*np.where(q>30,q,np.log1p(np.exp(np.minimum(q,30)))); f=1/(1+np.exp(-np.clip(q,-30,30))); M_[:,0]=M_[:,0]*f-(1-f)*(1-np.abs(M_[:,1]))*.6; M_/=np.linalg.norm(M_,axis=1,keepdims=True)+1e-9
    r=Mesh(vtx(Q,M_,C),F); l=Mesh(vtx(Q*[-1,1,1],M_*[-1,1,1],C),F[:,::-1].copy()); return l,r,yaw,e
