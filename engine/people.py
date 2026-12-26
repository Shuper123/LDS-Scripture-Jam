from geo import *
_cap=None
def cap():
    """unit capsule along +y, length 1 between end centres, radius .2"""
    global _cap
    if _cap is None:
        r=.2; a=np.linspace(-math.pi/2,0,6); b=np.linspace(0,math.pi/2,6); _cap=lathe([(max(math.cos(q)*r,0),math.sin(q)*r) for q in a]+[(r,.5)]+[(max(math.cos(q)*r,0),1+math.sin(q)*r) for q in b],14)
    return _cap
_segs={}
def seg(r0,r1,L):
    """a limb from joint to joint: round ends of exactly the joint's radius, so bent elbows and knees stay one smooth shape"""
    k=(round(r0,4),round(r1,4),round(L,4))
    if k not in _segs:
        q=r1/r0; a=np.linspace(-math.pi/2,0,7); b=np.linspace(0,math.pi/2,7); _segs[k]=lathe([(max(math.cos(t)*.2,0),math.sin(t)*r0/L) for t in a]+[(.2+(.2*q-.2)*u,u) for u in (.33,.67)]+[(max(math.cos(t)*.2*q,0),1+math.sin(t)*r1/L) for t in b],16)
    return _segs[k]
_ball=None
def ball():
    global _ball
    if _ball is None: _ball=sphere(1,26,18)
    return _ball
import figure as FG,drape as DR
from figure import SK,PROF,SKM,CLOTH,shoem,limbm,handm
from sculpt import built,lock
def _open(m,f,w=.07):
    """sink vertices inside the opening under the skin for a clean edge (f>0 = open)"""
    V=m.V; q=f(V[:,:3]); k=np.clip((q+w)/(2*w),0,1); k=k*k*(3-2*k); V[:,:3]*=(1-.20*k)[:,None]; keep=~((q[m.F]>w*1.5).all(1)); return Mesh(V,m.F[keep])
def hood(kind,c):
    c=col(c)
    if kind=='hood': # a soft hood with a tip that hangs down behind and folds that run from the tip to the face. The roll of cloth round the neck (cowl) belongs to the body
        from world import _renorm
        m=_open(sphere(1,96,64,c,y0=-.90).xf(T(0,.02,-.10)@RX(-.05)@S(1.20,1.22,1.2)),lambda p:np.minimum(np.minimum(p[:,2]-.30,.80-p[:,1]),.86-np.abs(p[:,0]))); V=m.V; d=V[:,:3]/np.linalg.norm(V[:,:3],axis=1,keepdims=True); n0=V[:,3:6].copy()
        q=nrm((0,.36,-.93)); r=np.sqrt(((d-q)**2).sum(1)); w=np.exp(-(r/.62)**2); w2=np.exp(-(r/.27)**2); a=np.arctan2(d[:,0],d@np.cross(q,(1,0,0))); g=np.clip((r-.20)/.45,0,1)*np.clip((1.62-r)/.35,0,1)
        V[:,:3]+=d*(.030*np.sin(7*a+1.3*np.sin(2*a)+2.2*r)*g)[:,None]+w[:,None]*np.array([0,.10,-.26])+w2[:,None]*np.array([.03,-.20,-.26]); V[:,1]-=.12*w2**3; k=np.clip((-.30-d[:,1])/.55,0,1)*np.clip(.25-d[:,2],0,1); V[:,0]*=1-.20*k; V[:,2]+=.24*k
        f=np.clip(1-np.abs(V[:,2]-.28)/.22,0,1)*(V[:,1]>-.7); V[:,6:9]*=(1-.35*f)[:,None]; _renorm(m); V[:,3:6]*=np.sign((V[:,3:6]*n0).sum(1)+1e-9)[:,None]; return m
    return lathe([(1.75,-.06),(1.8,0),(1.75,.03),(1.10,.10),(1.0,.5),(.76,.74),(0,.80)],30,c).xf(T(0,.48,-.04)@RX(-.12))
def cowl(c):
    """the roll of cloth round the neck that a hood hangs from"""
    c=col(c); P=[]; n=64; a=np.linspace(0,TAU,n)+math.pi
    for r,y,w,t,ph,q in ((.128,1.150,.060,.040,0.,1.),(.152,1.104,.056,.040,1.7,.93)): X=np.c_[np.sin(a)*(r+.007*np.sin(3*a+ph)),y-.022*np.cos(a)+.009*np.sin(2*a+ph),.95*np.cos(a)*(r+.007*np.sin(3*a+ph))]; P.append(lock(X,w,t,np.c_[np.sin(a)*.6,np.full(n,.80),np.cos(a)*.6],12,c*q))
    return merge(P)
def ik(a,b,l1,l2,pole):
    a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);L2=min(max(L,abs(l1-l2)+1e-4),(l1+l2)*.9995);u=d/max(L,1e-6);b=a+u*L2;p=np.asarray(pole,float);p=p-u*(p@u);n=np.linalg.norm(p);p=p/n if n>1e-6 else np.array([0,0,1.]);x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-x*x,0));return a+u*x+p*h,b
CL=mat(rim=.5,wrap=.35,namp=.22,nscale=34,nbump=.05)
HATR=dict(beanie=1.27,cap=1.20,hood=1.26,tophat=1.17,band=1.18,straw=1.14); HAIRR=dict(curly=1.26,bob=1.18,long=1.18,braids=1.15,bun=1.14,pony=1.14,short=1.14,man=1.16,boy=1.16)
def _prof(ys,rs,y):
    """radius of the clothes at the height y. Round at the hem, so a hand that passes it isn't pushed away all at once"""
    if y<=ys[0]-.05 or y>=ys[-1]: return 0.
    u=min((y-ys[0]+.05)/.10,1.); k=math.sqrt(u*(2-u))
    if y<=ys[0]: return rs[0]*k
    for i in range(1,len(ys)):
        if y<ys[i]: u=(y-ys[i-1])/(ys[i]-ys[i-1]); return (rs[i-1]+(rs[i]-rs[i-1])*u)*k
class _Solid:
    """a character's own torso and head as simple solids, so arms can be kept outside them"""
    def __init__(s,Bt,H,style,top,K):
        s.B=Bt; s.Bi=np.linalg.inv(Bt); s.H=H; s.Hi=np.linalg.inv(H); s.ys,s.rs=PROF[style if style in PROF else 'shirt']; s.top=top; s.K=K; s.hr=float(np.linalg.norm(H[:3,0])); s.bs=float(np.linalg.norm(Bt[:3,0]))
    def out(s,p,ra,side):
        """push a point (radius ra, world units) out of the torso and head; returns new point and how far it was inside"""
        d=0.; B=s.Bi; x=B[0,0]*p[0]+B[0,1]*p[1]+B[0,2]*p[2]+B[0,3]; y=B[1,0]*p[0]+B[1,1]*p[1]+B[1,2]*p[2]+B[1,3]; z=B[2,0]*p[0]+B[2,1]*p[1]+B[2,2]*p[2]+B[2,3]
        R=_prof(s.ys,s.rs,y)
        if R>0:
            R+=ra/s.bs; r=math.hypot(x,z/.86)
            if r<R:
                if r<.02: x,z,r=side*.02,.034*.86,math.hypot(.02,.034)
                k=R/r; d=(R-r)*s.bs; q=s.B[:3,:3]@np.array([x*k-x,0,z*k-z]); p=p+q
        A=s.Hi; x=A[0,0]*p[0]+A[0,1]*p[1]+A[0,2]*p[2]+A[0,3]; y=A[1,0]*p[0]+A[1,1]*p[1]+A[1,2]*p[2]+A[1,3]; z=A[2,0]*p[0]+A[2,1]*p[1]+A[2,2]*p[2]+A[2,3]; r=math.sqrt(x*x+y*y+z*z)
        if r<1e-4: return p,d
        f=min(max((z/r-.25)/.45,0.),1.)*min(max((.62-y/r)/.3,0.),1.); R=s.top*(1-f)+1.02*f+ra/s.hr
        if r<R: k=R/r; d=max(d,(R-r)*s.hr); p=p+s.H[:3,:3]@np.array([x*(k-1),y*(k-1),z*(k-1)])
        return p,d
class Cap:
    """someone's arm (or any rod) as an obstacle"""
    def __init__(s,a,b,r): s.a=np.asarray(a,float); s.d=np.asarray(b,float)-s.a; s.l2=max(float(s.d@s.d),1e-9); s.r=r
    def out(s,p,ra,side):
        u=min(max(float((p-s.a)@s.d)/s.l2,0.),1.); v=p-(s.a+s.d*u); n=float(np.linalg.norm(v)); R=s.r+ra
        if n>=R or n<1e-6: return p,0.
        return p+v*((R-n)/n),R-n
class Box:
    """a crate, a bag or a table top as an obstacle for arms. M: where its middle is and how it is turned, h: half its width, height and depth"""
    def __init__(s,M,h): M=np.asarray(M,float); s.A=M[:3,:3]/np.linalg.norm(M[:3,:3],axis=0); s.c=M[:3,3].copy(); s.h=np.asarray(h,float)
    def out(s,p,ra,side):
        q=(p-s.c)@s.A; c=np.minimum(np.maximum(q,-s.h),s.h); v=q-c; n=float(np.linalg.norm(v))
        if n>=ra: return p,0.
        if n>1e-6: return p+s.A@(v*((ra-n)/n)),ra-n
        e=s.h-np.abs(q); i=int(np.argmin(e)); v=np.zeros(3); v[i]=(e[i]+ra)*(1. if q[i]>=0 else -1.); return p+s.A@v,float(e[i]+ra)
class _Many:
    def __init__(s,own,others): s.own,s.oth=own,others
    def out(s,p,ra,side):
        p,d=s.own.out(p,ra,side)
        for o in s.oth: p,e=o.out(p,ra,side); d=max(d,e)
        return p,d
AL=.262   # length of the upper arm, and from the elbow to the palm, as a share of the body's size
WR=.055   # from the palm back to the wrist
def reach(a,w,L,G):
    """an arm of length L never locks straight. When w is far away the shoulder gives first (up to G) and the elbow keeps a bend of about 25 degrees
    -> the shoulder, and the spot the hand gets to (w itself, unless it is out of reach)"""
    d=w-a; D=float(np.linalg.norm(d)); s0,s1=.90*L,.975*L
    if D<=s0: return a,w
    C=s1-s0+G; b=.4*C; e=D-s0; c=e if e<=C-b else C if e>=C+b else e-(e-C+b)**2/(4*b); u=d/D; return a+u*(c*G/C),a+u*(s0+c)
def smax(a,b,w):
    """the larger of two numbers, with a soft turn where one takes over from the other: a joint that hangs on them doesn't snap"""
    return max(a,b) if abs(a-b)>=w else b+(a-b+w)**2/(4*w)
def elbow(r,x):
    """where an elbow points by itself, in the chest's frame, when the hand is in direction r from the shoulder: back when the arm hangs, down when it reaches forward, out to the side when it is raised"""
    u=sm(-.1,.6,r[1]); return nrm(np.array([x*(.35+.65*u),-.75*sm(-.45,.25,r[2]),-.55*(1-.6*u)]))
def wrist(f,q,most=.95):
    """the fingers turn from the forearm's line f towards q, but never further than a wrist bends"""
    c=clamp(float(f@q),-1,1); v=q-f*c; n=float(np.linalg.norm(v)); b=most*math.tanh((.85 if most<1 else 1.)*math.acos(c)/most); return f if n<1e-6 else f*math.cos(b)+v/n*math.sin(b)
def bend(a,w,l1,l2,G,ru,rf,rh,pole,solid,side):
    """shoulder, elbow and end of a two bone arm from a towards w, kept out of the solids"""
    pl=pole(nrm(w-a)); a2,h=reach(a,w,l1+l2,G); e,h=ik(a2,h,l1,l2,pl)
    for it in range(10 if solid else 0):
        mv=np.zeros(3); wm=0.; hm=np.zeros(3)
        for t in (.62,.82,1.): q=a2+(e-a2)*t; o,d=solid.out(q,ru*.96,side); mv=mv+(o-q)/t; wm=max(wm,d)
        for t in (.2,.45,.7): q=e+(h-e)*t; o,d=solid.out(q,rf*.98,side); mv=mv+(o-q)/(1-t+.15); hm=hm+(o-q)*t; wm=max(wm,d)
        if wm<.0025: break
        e2=e+mv*.45; u=nrm(h-a2); pp=e2-a2; pp=pp-u*(pp@u)
        if np.linalg.norm(pp)>1e-5: pl=pp
        if it>2: w=w+hm*.5
        w,_=solid.out(w,rh,side); a2,h=reach(a,w,l1+l2,G); e,h=ik(a2,h,l1,l2,pl)
    return a2,e,h
def arm(a,w,K,pole,solid,side,rh=.060,aim=None,rf=.056,most=.95):
    """an arm that never enters its owner's torso or head (solid) and never locks straight. pole(r): where the elbow points when the hand is in direction r, rh: how far the palm stays off a surface, rf: how thick the forearm is,
    aim: where the fingers point (None: straight on from the forearm), most: how far the wrist bends for that (1.3: a hand that leans flat on a table) -> shoulder, elbow, palm, direction of the fingers, direction of the forearm"""
    l,k=AL*K,(.06*K,.064*K,rf*K)
    for _ in range(4 if solid else 0):
        w,d=solid.out(w,rh*K,side)
        if d<1e-4: break
    if aim is None: a2,e,h=bend(a,w,l,l,*k,rh*K,pole,solid,side); f=nrm(h-e); return a2,e,h,f,f
    q=nrm(aim); f=nrm(w-a); rw=min(.054,rh+.014)   # a hand that lies flat on something has its wrist close to it as well
    for i in range(4): f=wrist(f,q,most); a2,e,h=bend(a,w-f*WR*K,l,l-WR*K,*k,rw*K,pole,solid,side); fa=nrm(h-e); h=h+f*WR*K; f=f if i==3 else fa
    return a2,e,h,f,fa
class Person:
    """look: face shape (see figure.LOOK), girth: how broad the body is"""
    def __init__(s,skin=1,hair='short',hairc='#3a2418',hat=None,hatc='#e8783a',style='coat',top='#2f8f9a',trim=None,legs='#34406e',shoe='#5a3326',scarf=None,k=1.,hs=1.,beard=None,glasses=False,sleeve=None,apron=None,buttons=True,look=None,girth=1.):
        s.__dict__.update(locals()); del s.s; s.sk=SK[skin] if isinstance(skin,int) else skin; s.slc=col(sleeve or top)*.97; tr=col(trim) if trim is not None else s.slc*.70; s.cuff=np.clip(tr/np.maximum(s.slc,.004),0,8); s._h={}; s._b=s._w=None; s._cp=[]
    def head(s,f):
        if f not in s._h: s._h[f]=FG.headset(s.sk,s.hair,s.hairc,s.hat,s.hatc,f,s.beard,s.glasses,s.look,hood)
        return s._h[f]
    def body(s):
        if s._b is None: s._b=FG.bodyset(s.style,s.top,s.legs,s.scarf,s.trim,s.buttons,s.apron)+([(built(('cowl',s.hatc),lambda:cowl(s.hatc)),CLOTH)] if s.hat=='hood' else [])
        return s._b
    def solid(s,M,p):
        """torso and head of this pose as simple solids (for others to keep clear of)"""
        _,_,Bt,Bg,H=s.frame(M,p); return _Solid(Bg,H,s.style,max(HATR.get(s.hat,0.),HAIRR.get(s.hair,1.04)),s.k)
    def hw(s,M,p,sd):
        """where this pose's hand target sits in the world (it rides on the leaning body)"""
        x=1 if sd=='L' else -1; return xfp(s.solid(M,p).B,p.get('h'+sd,IDLE['h'+sd]))
    def natural(s,M,p,sd):
        """the hand as this pose has it: where it is, where its fingers point, where its palm faces"""
        F=s.frame(M,p); _,_,hd,f,_,n=s.limb(M,p,sd,F,s.around(M,p,F,s.joints(M,F[0],F[1],p))); return hd,f,n
    def frame(s,M,p):
        """-> the person's own measure, the body without and with squash, the body as broad as they are, the head"""
        g=p.get; K=s.k; B=M@S(K); hy=.52; Bd=B@T(g('dx',0.),g('hip',0.),g('dz',0.))@T(0,hy,0)@RY(g('twist',0.))@RZ(g('sway',0.))@RX(g('lean',0.))@T(0,-hy,0)
        sq=g('sq',1.); Bt=Bd@T(0,.5,0)@S(1/math.sqrt(sq),sq,1/math.sqrt(sq))@T(0,-.5,0); hp,hyw,hr=g('head',(0,0,0)); hr_=.255*s.hs; return B,Bd,Bt,Bt@S(s.girth,1,s.girth),Bt@T(0,1.155,0)@RY(hyw)@RZ(hr)@RX(hp)@T(0,hr_*.93,.012)@S(hr_)
    def around(s,M,p,F,legs):
        """everything this person's arms have to stay out of: their own body and head, their thighs when they are lifted, and whatever the pose says (avoid)"""
        sol=_Solid(F[3],F[4],s.style,max(HATR.get(s.hat,0.),HAIRR.get(s.hair,1.04)),s.k); av=list(p.get('avoid',()))
        for a,k,n,l in legs.values():
            q=sm(.20,.52,float((k-a)@nrm(M[:3,2]))/l)   # a thigh that lifts comes into the way little by little, so no hand jumps
            if q>.02: av.append(Cap(a,k,.088*s.k*q))
        return _Many(sol,av) if len(av) else sol
    def limb(s,M,p,sd,F,sol):
        """-> shoulder, elbow, palm, direction of the fingers and of the forearm, and the way the palm faces"""
        g=p.get; K=s.k; B,_,Bt=F[:3]; x=1 if sd=='L' else -1; Fr=Bt[:3,:3]/np.maximum(np.linalg.norm(Bt[:3,:3],axis=0),1e-9); sh=xfp(Bt,(x*(.175+.17*(s.girth-1)),1.045,0)); w=g('w'+sd)
        if w is None: h=g('h'+sd,IDLE['h'+sd]); w=xfp(Bt if g('local',True) else B,h)
        w=np.asarray(w,float); pl=g('p'+sd); q=g('q'+sd,1.); pl=None if pl is None else nrm(M[:3,:3]@np.array(pl,float))*q; pole=lambda r: Fr@elbow(Fr.T@r,x)*(1. if pl is None else 1-q)+(0. if pl is None else pl)
        R=M[:3,:3]/max(np.linalg.norm(M[:3,0]),1e-9); so=None if g('free',False) else sol; c=g('c'+sd,.060); sh0=sh; dr,n_=g('d'+sd),g('n'+sd); v=g('v'+sd,1.); rf=.092 if s.style=='robe' else .056
        def loose(f): u=clamp(f[1]*1.25); return R@np.array([-x*(1-u),0.,u])
        if v<1 and (dr is not None or n_ is not None):   # v: how much of d and n counts, the rest is how the hand hangs by itself
            f=arm(sh0,w,K,pole,so,x,c,None,rf)[3]; dr=None if dr is None else nrm(f*(1-v)+nrm(dr)*v); n_=None if n_ is None else nrm(loose(f)*(1-v)+nrm(n_)*v)
        def solve(w):
            sh,e,hd,f,fa=arm(sh0,w,K,pole,so,x,c,dr,rf,g('m'+sd,.95)); n=loose(f) if n_ is None else np.asarray(n_,float)   # the hand follows the forearm, or bends at the wrist towards d
            n=n-f*(n@f); return [sh,e,hd,f,fa,nrm(n if np.linalg.norm(n)>1e-3 else np.cross(f,[0,1.,.01]))]
        r=solve(w)
        for _ in range(2 if so is not None and c>=.045 else 0):   # the curled fingers of a loose hand stay out of the clothes too
            tip=r[2]+(r[3]*.068+r[5]*.036)*K; o,d=so.out(tip,.046*K,x); k=sm(.002*K,.016*K,d)
            if k<=0: break
            r=[a*(1-k)+b*k for a,b in zip(r,solve(r[2]+(o-tip)*1.1))]; r[3:]=[nrm(v) for v in r[3:]]
        sh,e,hd,f,fa,n=r
        return sh,e,hd,f,fa,n
    def parts(s,M,p,slot=None):
        """returns list of (mesh,matrix,material,tint). M: root matrix (feet on ground, +z forward). p: pose dict. slot: which set of clothes to hang over the legs (None: leave them stiff)"""
        g=p.get; K=s.k; F=s.frame(M,p); B,Bd,Bt,Bg,H=F; out=[(m,Bg,mt,(1,1,1)) for m,mt in s.body()]
        legs=s.joints(M,B,Bd,p); s.cloth(out,M,Bg,p,legs,slot)
        sh_=g('shine',1.); out+=[(m,H,mt if sh_==1. or mt is not FG.EYEM else np.r_[mt[:6],mt[6]*sh_,mt[7:]].astype(f4),(1,1,1)) for m,mt in s.head(g('face','open')+('' if g('glint',1) else '-'))]   # shine: how strongly a light mirrors in the eyes (less when it is right in front of them)
        if not g('hairshade',1): out=[(m,X,FG.HAIRN if mt is FG.HAIRM else mt,c) for m,X,mt,c in out]   # hair that throws no shadow: that of a braid, right on the sleeve under it, looks like a stain
        sol=s.around(M,p,F,legs); wide=s.style=='robe'
        for sd,x in (('L',1),('R',-1)):
            sh,e,hd,f,fa,n=s.limb(M,p,sd,F,sol)
            out.append((limbm(.064,.0595,AL,'up'),align_y(sh,e,.064*K/.2),CLOTH,s.slc)); out.append((limbm(.0595,.0485,AL,'wide' if wide else 'lo',s.cuff),align_y(e,e+fa*AL*K,.0595*K/.2),CLOTH,s.slc))
            Hm=np.eye(4); Hm[:3,0]=np.cross(f,n)*K; Hm[:3,1]=f*K; Hm[:3,2]=n*K; Hm[:3,3]=hd; out.append((handm(g('g'+sd,'relax'),x),Hm,SKM,col(s.sk))); s.handM=getattr(s,'handM',{}); s.handM[sd]=Hm; s.hands=getattr(s,'hands',{}); s.hands[sd]=hd; s.arms=getattr(s,'arms',{}); s.arms[sd]=(Cap(sh,e,.064*K),Cap(e,hd,.058*K)); s.fore=getattr(s,'fore',{}); s.fore[sd]=fa
        for sd,(a,kn,an,l_) in legs.items():
            lc=col(s.legs); out.append((limbm(.082,.0745,l_/K,'leg'),align_y(a,kn,.082*K/.2),CLOTH,lc)); out.append((limbm(.0745,.066,l_/K,'shin'),align_y(kn,an,.0745*K/.2),CLOTH,lc)); u=g('u'+sd); out.append((shoem(),T(an)@(_rot(M) if u is None else tilt(u)@_rot(M))@RX(g('t'+sd,0.))@S(K),FG.LEATHER,col(s.shoe)))
        s.headM=H; s.bodyM=Bt; return out
    def joints(s,M,B,Bd,p):
        """-> {'L': (hip, knee, ankle, length of a thigh), 'R': ...} in the world. A shoe that tips is lifted just enough for its lowest edge to stay on the ground"""
        g=p.get; K=s.k; o={}
        if (s.style=='robe' and not g('legs')) or g('nolegs'): return o
        for sd,x in (('L',1),('R',-1)):
            hy,l=g('leg') or LEG.get(s.style,LEG['shirt']); hy=g('hipy',hy); l=max(l,(hy-.07)*.5+.002) if g('leg') is None else l; a=xfp(Bd,(x*.095,hy,0)); f=g('f'+sd,(x*.10,0,0)); e=g('e'+sd); y=f[1]+.075; w=sm(-.06,-.03,f[1]) if e is None else 1.; y+=w*(smax(y,(e or 0.)+sole(g('t'+sd,0.))-.002+.7*max(f[1]-(e or 0.),0.),.006)-y); ft=xfp(B,(f[0],y,f[2])); s.step=getattr(s,'step',{}); s.step[sd]=ft; pole=M[:3,:3]@np.array(g('k'+sd,(x*.15,.1,1.)),float); be=g('bent',0.); lk=l*K*(be+(1-be)*-smax(-smax(float(np.linalg.norm(ft-a))/(1.989*l*K),.92,.05),-1.12,.04)); kn,an=ik(a,ft,lk,lk,pole); o[sd]=(a,kn,an,l*K)   # a standing leg is almost straight, a long step still reaches; bent 1: it keeps its full length (kneeling, sitting)
        return o
    def cloth(s,out,M,Bg,p,legs,slot):
        """hang the coat, dress or robe over the legs, on the ground (floor: its height in the world) and on a seat (seat: its height above the person's own ground, and how far it reaches in front of the person)"""
        if slot is None or not legs or s.style not in DR.TOP: return
        ms=[m for m,_ in s.body()]
        if s._w is None: s._w=DR.Weave(ms,s.style)
        while len(s._cp)<=slot: s._cp.append([Mesh(m.V.copy(),m.F) for m in ms])
        K=s.k; g=p.get; sc=np.linalg.norm(Bg[:3,:3],axis=0); R=Bg[:3,:3]/sc; t=Bg[:3,3]; q=lambda v:(np.asarray(v)-t)@R/K; L,R_=legs['L'],legs['R']; up=R[1]; m=M[:3,:3]/np.maximum(np.linalg.norm(M[:3,:3],axis=0),1e-9); fw=m[:,2]; se=g('seat'); se=None if se is None else ((M[1,3]+se[0]-t[1])/K,float((M[:3,3]-t)@fw+se[1])/K); G=R.T@m@RY(g('twist',0.))[:3,:3]
        DR.apply(s._w,ms,s._cp[slot],sc/K,DR.Legs((q(L[0]),q(R_[0])),(q(L[1]),q(R_[1])),(q(L[2]),q(R_[2])),(g('floor',M[1,3])-t[1])/K,up,se,fw@R),lambda v,k:v*(1-.6*k)+v@G.T*(.6*k)); out[:]=[(c,*o[1:]) for c,o in zip(s._cp[slot],out)]
    def draw(s,shot,M,p):
        d=shot.__dict__.setdefault('slots',{}); k=d[id(s)]=d.get(id(s),-1)+1   # someone who is drawn twice in one picture needs two sets of clothes
        for m,X,mt,tn in s.parts(M,p,k): shot.draw(m,X,mt,tn)
        shot.faces.append((s.headM[:3,3].copy(),1.05*float(np.linalg.norm(s.headM[:3,0]))))
def _rot(M): R=np.eye(4); q=M[:3,:3]; R[:3,:3]=q/np.maximum(np.linalg.norm(q,axis=0),1e-9); return R
def plant(p,M,K,h):
    """set both feet on uneven ground, and tip the shoes the way it slopes: h(x,z) is the ground height"""
    q=.07*K; e=lambda x,z: float(h(x,z))
    for k in ('fL','fR'):
        f=p.get(k,((.10 if k=='fL' else -.10),0,0)); w=xfp(M@S(K),(f[0],0,f[2])); x,z=w[0],w[2]; p['e'+k[1]]=(e(x,z)-w[1])/K; p[k]=(f[0],f[1]+p['e'+k[1]],f[2]); p['u'+k[1]]=nrm((e(x-q,z)-e(x+q,z),2*q,e(x,z-q)-e(x,z+q)))
    return p
def tilt(u):
    """the smallest turn that takes straight up to the direction u"""
    x,y,z=[float(q) for q in u]; M=np.eye(4); f=1/(1+y); M[:3,:3]=[[1-x*x*f,x,-x*z*f],[-x,y,-z],[-x*z*f,z,1-z*z*f]]; return M
_sole=None
def sole(t):
    """how far a shoe that is tipped by the angle t reaches below the ankle"""
    global _sole
    if _sole is None: V=shoem().V; a=np.linspace(-1.6,3.4,101); _sole=(a,-(np.outer(np.cos(a),V[:,1])-np.outer(np.sin(a),V[:,2])).min(1))
    return float(np.interp(t,*_sole))
LEG=dict(coat=(.42,.185),dress=(.42,.185),shirt=(.53,.245))   # height of the hip joint, length of the thigh and of the shin
def kneel(P,low=1.,x=.095,toe=2.62,leg=None):
    """the legs of someone who kneels. low 1: sitting back on the heels, 0: upright on the knees. The body stays above the root, the knees come forward"""
    hy,l=leg or LEG.get(P.style,LEG['shirt']); a=low*math.acos(min(.145/l,.97)); z=l*math.sin(a); o=dict(hip=.078+l*math.cos(a)-hy,bent=1.,leg=(hy,l))
    for sd,q in (('L',1),('R',-1)): o['f'+sd]=(q*x,-.012,z-l); o['k'+sd]=(q*.12,-.45,1.); o['t'+sd]=toe
    return o
def perch(P,leg=None):
    """how far a seat may reach in front of someone whose lower legs hang down in front of it: any further and they would go through it"""
    return ((leg or LEG.get(P.style,LEG['shirt']))[1]-.078)*P.k-.012
def sit(P,top,front=.2,kick=(0.,0.),x=.095,floor=0.,toe=.12,leg=None):
    """the legs of someone who sits. top: height of the seat above the root, front: how far it reaches in front of the body, floor: height of the ground under the feet (all in the measure of the world), kick: how far each lower leg swings forward, leg: another height of the hip joint and length of the thigh than LEG has (longer legs under a long dress)"""
    hy,l=leg or LEG.get(P.style,LEG['shirt']); K=P.k; y=top/K+.086; o=dict(hip=y-hy,bent=1.,seat=(top,front),leg=(hy,l))
    for sd,q,a in (('L',1,kick[0]),('R',-1,kick[1])):
        if front/K>l+.05: f=np.array([q*x,y-.02,1.97*l])                                                      # a deep seat: the legs lie straight out on it
        else: f=np.array([q*x,max(y-l*math.cos(a),floor/K+.075),l+l*math.sin(a)-.004])
        o['f'+sd]=(f[0],f[1]-.075,f[2]); o['k'+sd]=(q*.10,1.,.30); o['t'+sd]=-1.15 if front/K>l+.05 else toe if f[1]>floor/K+.08 else 0.
    return o
def onknees(P,M,p,k=1.,far=.80):
    """the hands of someone who kneels or sits lie on the thighs, just before the knees. k: how far they have come from where the pose has them, far: how far along the thigh"""
    F=P.frame(M,p); L=P.joints(M,F[0],F[1],p); fw=nrm(M[:3,2])
    for sd,x in (('L',1),('R',-1)):
        a,kn,_,_=L[sd]; v=nrm(kn-a); up=nrm(np.array([0,1.,0])-v*v[1]); w=a+(kn-a)*far+up*.121*P.k; h=P.hw(M,p,sd); p['w'+sd]=h*(1-k)+w*k+fw*.10*P.k*math.sin(math.pi*k); p.update({'d'+sd:nrm(v+M[:3,0]*x*-.25),'n'+sd:-up,'v'+sd:k,'c'+sd:lerp(.06,.028,k),'g'+sd:'lay' if k>.6 else p.get('g'+sd,'relax')})
    return p
IDLE=dict(hL=(.27,.56,.10),hR=(-.27,.56,.10),fL=(.10,0,0),fR=(-.10,0,0),hip=0.,lean=0.,sway=0.,twist=0.,head=(0,0,0),tL=0.,tR=0.,kL=(.15,.1,1.),kR=(-.15,.1,1.),bent=0.)
PLAIN=dict(cL=.06,cR=.06,mL=.95,mR=.95)   # what a pose means when it says nothing about these
def mixp(a,b,w):
    """blend two poses, so nobody ever snaps from standing to walking"""
    if w<=0: return dict(a)
    if w>=1: return dict(b)
    o={}
    for k in (set(a)|set(b))-{'pL','pR','qL','qR','vL','vR'}:
        u,v=a.get(k,IDLE.get(k,PLAIN.get(k))),b.get(k,IDLE.get(k,PLAIN.get(k)))
        if isinstance(u,str) or isinstance(v,str): o[k]=v if w>.5 else u
        elif u is None or v is None: o[k]=v if u is None else u
        elif np.isscalar(u): o[k]=u+(v-u)*w
        else: o[k]=tuple(np.asarray(u,float)*(1-w)+np.asarray(v,float)*w)
        if o[k] is None: del o[k]
    for sd in 'LR':   # an elbow that is led by hand in only one of the two poses is led less and less on the way to the other
        u,v=a.get('p'+sd),b.get('p'+sd); qu=0. if u is None else (1-w)*a.get('q'+sd,1.); qv=0. if v is None else w*b.get('q'+sd,1.)
        if qu+qv>0: o['q'+sd]=qu+qv; o['p'+sd]=tuple((nrm(np.array(u,float))*qu if qu else 0.)+(nrm(np.array(v,float))*qv if qv else 0.))
        va,vb=[(q.get('v'+sd,1.) if q.get('d'+sd) is not None or q.get('n'+sd) is not None else 0.) for q in (a,b)]   # and so is a hand that is aimed in only one of them
        if 0<va*(1-w)+vb*w<1: o['v'+sd]=va*(1-w)+vb*w
    return o
def swing(f,x,A,flex=.65):
    """hand of an arm that swings from its shoulder. f: -1 behind .. 1 in front, A: how far (radians), flex: the bend of the elbow (.65 walking, 1.5 running)"""
    p=-.10-.12*max(flex-.65,0)+A*f; q=p+flex+.20*f; return (x*.265,1.045-AL*(math.cos(p)+math.cos(q)),AL*(math.sin(p)+math.sin(q)))
ROLL=((-.22,-.16),(0,-.14),(.09,0.),(.27,0.),(.52,.50),(.78,-.16),(1,-.14),(1.09,0.))   # share of the step, how far the toes point down
def walkp(ph,st=.26,lift=.10,arm=.5,bob=.028,lean=.05,flex=.65,roll=1.,**k):
    """ph in cycles (1 = two steps). feet stay planted when root moves st*4 per cycle. arm: how far the arms swing, flex: see swing, roll: how much the shoes roll over the ground"""
    p={}; 
    for sd,x,o in (('L',1,0.),('R',-1,.5)):
        q=(ph+o)%1; t=roll*spline(q,ROLL)   # lands on the heel, rolls over the shoe and leaves the ground with the toes
        if q<.5: z=st*(1-4*q); y=0.
        else: u=(q-.5)*2; z=st*(-1-2*u+12*u*u-8*u**3); y=lift*math.sin(math.pi*u)**2   # no jolt when it leaves the ground and comes back to it
        p['f'+sd]=(x*.085,y,z); p['t'+sd]=t
    a=math.sin(TAU*ph); c=math.cos(TAU*ph)
    for sd,x in (('L',1),('R',-1)): p['h'+sd]=swing(-x*c,x,4*st*arm,flex)
    p['hip']=-.03-bob*math.cos(2*TAU*ph); p['lean']=lean; p['sway']=.035*a; p['twist']=.10*c*arm*1.4; p['head']=(-lean*.6,-.06*c,-.03*a); p.update(k); return p
CAST=dict(
 girl=dict(skin=0,hair='braids',hairc='#5a3018',style='coat',top='#f2b233',trim='#c9822a',legs='#3b4a7a',shoe='#c8402f',scarf='#2f9a94',k=.70,hs=1.22,look=dict(lash=3,freckles=9,blush=.75,nose=(.085,.070,.085),eyec='#8a4c28',eye=1.06)),
 man=dict(skin=2,hair='short',hairc='#20151a',hat='beanie',hatc='#e8703a',style='coat',top='#23707e',trim='#17505c',legs='#3a3350',shoe='#6a3d28',scarf='#f2c45a',girth=1.04,look=dict(jaw=1.05,chin=1.20,nose=(.118,.098,.130),brow=1.35,eyec='#6a3f22',blush=.35)),
 gran=dict(skin=0,hair='bun',hairc='#c4bdce',style='dress',top='#a678c4',trim='#7d529c',legs='#6a5a78',shoe='#4a3346',scarf='#f0d7e2',glasses=True,k=.90,hs=1.04,girth=1.05,look=dict(lines=1,nose=(.100,.085,.112),brow=.80,eyec='#5f86a0',blush=.75,cheek=1.06)),
 boy=dict(skin=3,hair='curly',hairc='#1c1214',style='shirt',top='#58a86a',legs='#4a5a92',shoe='#e8e0d0',k=.66,hs=1.24,look=dict(ears=1.15,nose=(.108,.074,.085),eyec='#5a3018',cheek=1.06,eye=1.08,blush=.45)),
 mom=dict(skin=1,hair='bob',hairc='#7a3418',style='coat',top='#c8483f',trim='#94302f',legs='#2f3458',shoe='#3a2430',scarf='#f6e2c0',k=.95,girth=.97,look=dict(lash=3,jaw=.95,chin=.90,nose=(.078,.074,.092),lips='#c0402f',eyec='#4f7a4a',brow=.95,freckles=5)),
 oldman=dict(skin=1,hair='short',hairc='#cfc7bd',hat='cap',hatc='#6a5a48',beard='#d6cec4',style='coat',top='#7a5a3e',trim='#553c2a',legs='#4a4a58',shoe='#33241e',k=.95,scarf='#b8483e',girth=1.09,look=dict(lines=1,nose=(.135,.112,.145),brow=1.55,browc='#d8d2c8',eyec='#5a7a98',blush=.7)),
 dad=dict(skin=1,hair='man',hairc='#4a2c18',style='shirt',top='#4a78b8',legs='#5a4a3e',shoe='#4a3022',girth=1.03,look=dict(jaw=1.08,chin=1.25,nose=(.105,.105,.135),brow=1.30,eyec='#4f7690',moustache=True,blush=.4)),
 teen=dict(skin=4,hair='pony',hairc='#150f12',style='shirt',top='#e88a9a',legs='#3b3f70',shoe='#f2ead8',k=.86,hs=1.1,girth=.94,look=dict(lash=2,jaw=.93,nose=(.098,.074,.090),eyec='#4a2814',lips='#a83a48',blush=.24)),
 wise=dict(skin=0,hair='man',hairc='#6a6670',hat='tophat',hatc='#23222e',style='coat',top='#3a3a48',trim='#23232e',legs='#26262f',shoe='#15151a',k=1.28,hs=.86,scarf='#8a8a98',girth=.94,look=dict(long=1.08,jaw=.88,cheek=.88,chin=1.1,nose=(.085,.125,.160),nosey=-.16,brow=1.5,eyec='#6a7078',eye=.86,blush=.2,lines=1,moustache=True)),
 wise2=dict(skin=2,hair=None,hat='tophat',hatc='#2c2430',beard='#5a5560',style='coat',top='#4a4052',trim='#2e2834',legs='#2a2630',shoe='#17141a',k=1.22,hs=.88,scarf='#a08a6a',girth=1.14,look=dict(jaw=1.10,nose=(.130,.100,.140),brow=1.6,eyec='#5a4a3a',eye=.88,blush=.3,lines=1,beard=.25)),
 scribe=dict(skin=2,hair='long',hairc='#2a1a14',hat='band',hatc='#b8482f',beard='#3a241a',style='robe',top='#d8b07a',trim='#a8582f',scarf=None,buttons=False,look=dict(nose=(.110,.110,.145),brow=1.45,eyec='#6a4020',blush=.35,jaw=1.02)),
 heir=dict(skin=2,hair='man',hairc='#2a1a14',hat='band',hatc='#2f7f8a',style='robe',top='#8fb0a0',trim='#3f6f68',buttons=False,k=.86,hs=1.08,girth=.95,look=dict(nose=(.098,.092,.120),brow=1.15,eyec='#5a3a20',blush=.45)))
_P={}
def cast(n):
    if n not in _P: _P[n]=Person(**CAST[n])
    return _P[n]
