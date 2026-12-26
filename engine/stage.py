"""staging helpers: people who meet, hug and stand close without passing through each other"""
from film import *
import people,figure as FG
from sculpt import kept
from people import PROF,_prof,_Many,HATR,HAIRR,AL,Person,IDLE
def Rt(P,y): ys,rs=PROF[P.style if P.style in PROF else 'shirt']; return _prof(ys,rs,y/P.k)*P.k*P.girth
def headc(P): return (1.155+.255*P.hs*.93)*P.k,.255*P.hs*P.k*max(HATR.get(P.hat,0),HAIRR.get(P.hair,1.04))
def gapdist(A,B,o=0.,m=.015):
    """closest A and B can stand face to face, each side-stepped by o, with nothing overlapping"""
    (ha,RA),(hb,RB)=headc(A),headc(B)
    def ok(d):
        for i in range(44):
            y=.02+i*.035; a,b=Rt(A,y),Rt(B,y)
            if a>0 and b>0 and (2*o/(a+b+m))**2+(d/(.86*(a+b)+m))**2<1: return False
        if 4*o*o+d*d+(ha-hb)**2<(RA+RB+m)**2: return False
        for h,R,P in ((ha,RA,B),(hb,RB,A)):
            for i in range(-6,7):
                y=h+R*i/6.5; r=math.sqrt(max(R*R-(y-h)**2,0)); b=Rt(P,y)
                if b>0 and 4*o*o+d*d<(r+b*.94+m)**2: return False
        return True
    d=.05
    while not ok(d) and d<2: d+=.006
    return d
_gd={}
def gd(A,B,o): 
    k=(id(A),id(B),o)
    if k not in _gd: _gd[k]=gapdist(A,B,o)
    return _gd[k]
def clear(SA,SB,m=.012):
    """are two posed characters (as solids) fully apart?"""
    ca,cb=SA.H[:3,3],SB.H[:3,3]; Ra,Rb=SA.hr*SA.top,SB.hr*SB.top
    if np.linalg.norm(ca-cb)<Ra+Rb+m: return False
    for S,c,R in ((SA,cb,Rb),(SB,ca,Ra)):
        if S.out(c,R*.97+m,1)[1]>0 and True:
            q=xfp(S.Bi,c); r=_prof(S.ys,S.rs,min(q[1],1.13)); 
            for f in np.linspace(-.95,.95,7):
                y=q[1]+f*R/S.bs; rr=_prof(S.ys,S.rs,y); h=math.sqrt(max(1-f*f,0))*R/S.bs
                if rr>0 and math.hypot(q[0],q[2]/.9)<rr+h*.97+m: return False
    for y in np.linspace(.2,1.12,14):
        a=xfp(SA.B,(0,y,0)); q=xfp(SB.Bi,a); ra=_prof(SA.ys,SA.rs,y)*SA.bs/SB.bs; rb=_prof(SB.ys,SB.rs,q[1])
        if ra>0 and rb>0 and (q[0]/(ra+rb+m))**2+(q[2]/(.86*(ra+rb)+m))**2<1: return False
    return True
def around(Q,SQ,h,sx,f,off):
    """a spot on somebody's clothes, f radians round from the front of their chest on side sx, off above the cloth -> point, outward direction, direction further round. h: height as a share of their size"""
    r=max(_prof(SQ.ys,SQ.rs,h),.12)+off*Q.k/SQ.bs; R=SQ.B[:3,:3]/SQ.bs; c,q=math.cos(f),math.sin(f); return xfp(SQ.B,(sx*q*r,h,.86*c*r)),nrm(R@np.array([sx*q,0,c/.86])),nrm(R@np.array([sx*c,0,-.86*q]))
_wa={}
def _roundhow(P,Q,M,SP,SQ,q,sd,sx,h,low=False):
    """how P's hand sd gets round Q at about height h: as far as it can without the arm going through anybody or being stretched -> (how far round, height, where the elbow points, what is left of clipping and missing, the bend of the elbow). Leaves the arm that way in q.
    low: the elbow stays below the line from the shoulder to the hand. An elbow that stands above a hand which lies lower than the shoulder looks as if it were bent the wrong way"""
    side=-sx; best=None; all_=_Many(SP,q['avoid']); hand=lambda f,y:(lambda w,n,d:q.update({'w'+sd:w,'n'+sd:-n,'d'+sd:d}))(*around(Q,SQ,y*P.k/Q.k,sx,f,.030))
    for pole in (None,(side,-.45,.25),(side,-.15,.45),(side*.5,-1,.1))+(((side*.8,-1,-.2),(side,-1,.4)) if low else ()):
        q.update({'g'+sd:'lay','c'+sd:.028,'p'+sd:pole,'q'+sd:1.})
        for y in (h,h-.05,h+.05,h-.10,h+.10):
            for f in np.arange(2.4,.2,-.15):
                hand(f,y); P.parts(M,q); u,l=P.arms[sd]; dp=lambda X,a,v,r,ts: max(X.out(a+v*t,r*.92,side)[1] for t in ts); bn=math.degrees(math.acos(clamp(float(-u.d@P.fore[sd])/math.sqrt(u.l2),-1,1))); w=q['w'+sd]
                for _ in range(4): w,_d=all_.out(w,.028*P.k,side)
                bad=2*float(np.linalg.norm(P.hands[sd]-w))+max([dp(SP,u.a,u.d,u.r,(.8,1.)),dp(SP,l.a,l.d,.9*l.r,(.2,.4,.6,.8))]+[max(dp(X,u.a,u.d,u.r,(.5,.7,.85,1.)),dp(X,l.a,l.d,.9*l.r,(.2,.4,.6,.75))) for X in q['avoid']])
                c=max(0.,bad-.012*P.k)*30+max(0.,bn-138.)*.05+max(0.,62.-bn)*.03-f*.35+abs(y-h)*1.5
                if low: L=P.hands[sd]-u.a; up=(u.d-L*float(u.d@L/(L@L)))@nrm(P.bodyM[:3,1])/P.k; c+=max(0.,up+.055)*40
                if best is None or c<best[0]: best=c,f,y,pole,bad,bn
    hand(*best[1:3]); q['p'+sd]=best[3]; P.parts(M,q); return best[1:]
def hug(s,A,B,x,z,th,k,D0=1.5,o=.11,y=0.,pa=None,pb=None,ha=.96,hb=.74,reach=1.,part=.5,zA=0.,draw=True,soft=(),tilt=.18,wide=(.30,.92,.30),floor=None,low='',bent=1.):
    """A at the tail of direction th, B at its head. k 0 = D0 apart, 1 = in each other's arms. ha/hb: height of the arms (share of own height).
    Both step a little to their left (o) and lean that way (tilt), so their heads pass each other and their chests meet. Each hand lies flat on the other's back, as far round as the arm comfortably goes.
    wide: where the hands are before they close, how far out, how high (share of ha or hb) and how far in front: see arms_open.
    floor(x,z): height of the ground, where it isn't level. A pose may have `feet`, a function (M, pose) that sets its feet once it is known where the body is.
    low: 'AR', 'AL', 'BR', 'BL': the arms (whose, and which side) that must have the elbow hang down. Use it for the arm that the camera sees from the side.
    bent: how far the arms reach out while the other one is still on the way, as a share of their length. .9 keeps the elbows well bent until they take hold
    soft: k a few frames before and after this one. The arms are then the mean of all of them, so a hand that has to slip past an arm takes a few frames, not one"""
    near={}
    for q in soft:
        hug(None,A,B,x,z,th,q,D0,o,y,pa,pb,ha,hb,reach,part,zA,None,(),tilt,wide,floor,low,bent)
        for P in (A,B): [near.setdefault((P is A,sd),[]).append((P.arms[sd][1].a-P.arms[sd][0].a,P.arms[sd][1].a+P.arms[sd][1].d)) for sd in 'LR']
    pa=dict(pa or {}); pb=dict(pb or {}); u=np.array([math.sin(th),0,math.cos(th)]); v=np.array([u[2],0,-u[0]]); c=np.array([x,y,z],float); lk=tilt*sm(.35,1.,k)
    for p in (pa,pb): p['sway']=p.get('sway',0.)-lk
    def place(d):
        PA=c-u*d*part+v*o; PB=c+u*d*(1-part)-v*o
        if floor: PA[1]+=floor(PA[0],PA[2]); PB[1]+=floor(PB[0],PB[2])
        return PA,PB,T(PA)@RY(th),T(PB)@RY(th+math.pi)
    def meet(pa,pb):
        """how close they get before anything touches"""
        lo,hi=.28*(A.k+B.k)/2,1.2 # never so near that they stand side by side: then an arm would have to go through its own chest
        for _ in range(11):
            d=(lo+hi)/2; _,_,MA,MB=place(d)
            if clear(A.solid(MA,pa),B.solid(MB,pb)): hi=d
            else: lo=d
        return hi
    key=(id(A),id(B),o,ha,hb,tilt,low)
    def tryout():
        """how each arm goes round the other: tried out once, for the embrace itself"""
        qa,qb=dict(sway=-tilt,lean=.04),dict(sway=-tilt,lean=.04); _,_,MA,MB=place(meet(qa,qb)); SA,SB=A.solid(MA,qa),B.solid(MB,qb); w=[]
        for P,Q,M,SP,SQ,q,h in ((B,A,MB,SB,SA,qb,hb),(A,B,MA,SA,SB,qa,ha)):
            q['avoid']=(SQ,)+(tuple(c_ for sd in 'LR' for c_ in B.arms[sd]) if P is A else ()); w+=[_roundhow(P,Q,M,SP,SQ,q,sd,sx,h,('A' if P is A else 'B')+sd in low) for sd,sx in (('L',-1),('R',1))]
        return w
    if key not in _wa: _wa[key]=dict(zip([(P,sd) for P in (False,True) for sd in 'LR'],kept(('hug',o,ha,hb,tilt)+((low,) if low else ())+tuple((P.k,P.hs,P.girth,P.style,P.hat,P.hair) for P in (A,B)),tryout,people.__file__,FG.__file__)))
    PA,PB,MA,MB=place(lerp(D0,meet(pa,pb),k)); [p.pop('feet')(M,p) for M,p in ((MA,pa),(MB,pb)) if 'feet' in p]; SA=A.solid(MA,pa); SB=B.solid(MB,pb)
    def wrap(P,Q,MP,SQ,p,h,extra=()):
        yy=h*P.k; p['avoid']=(SQ,)+tuple(extra); kk=reach*sm(.25,.95,k); fl=sm(.55,.95,kk)
        for sd,sx in (('L',-1),('R',1)): # my left hand goes to the side of them that is on my left
            f,y_,pole=_wa[key][(P is A,sd)][:3]; w,n,d=around(Q,SQ,y_*P.k/Q.k,sx,f*lerp(.72,1.,kk),.030); mine=xfp(MP,(-sx*wide[0],yy*wide[1],wide[2]*P.k)); p['w'+sd]=mine*(1-kk)+w*kk; fw=MP[:3,2]; side=MP[:3,0]*(-sx)
            p['n'+sd]=nrm(-n*fl-side*(1-fl)); p['d'+sd]=nrm(d*fl+fw*(1-fl)); p['g'+sd]='lay' if kk>.5 else 'relax'; p['c'+sd]=lerp(.06,.028,fl)
            if pole: p['p'+sd],p['q'+sd]=pole,kk
            if bent<1: a=xfp(P.frame(MP,p)[2],(-sx*(.175+.17*(P.girth-1)),1.045,0)); v_=p['w'+sd]-a; d_=float(np.linalg.norm(v_)); p['w'+sd]=a-v_/d_*people.smax(-d_,-2*AL*P.k*lerp(bent,1.,sm(.75,1.,kk)),.06*P.k)
    def settle(P,M,p):
        for sd in 'LR' if near else '': e,w=np.mean(near[(P is A,sd)],0); p['w'+sd]=w; p['p'+sd]=tuple(np.linalg.inv(M[:3,:3])@e); p['q'+sd]=1.; p['free']=True
    wrap(B,A,MB,SA,pb,hb); settle(B,MB,pb); B.parts(MB,pb); B.draw(s,MB,pb) if draw else None; arms=[c_ for sd in 'LR' for c_ in B.arms[sd]]
    wrap(A,B,MA,SB,pa,ha,arms); settle(A,MA,pa); A.draw(s,MA,pa) if draw else A.parts(MA,pa) if draw is None else None; return PA,PB
def arms_open(P,M,p,h,q,wide):
    """P opens the arms on the way to a hug. q 0: as the pose has them, 1: exactly as hug() takes over at k=0. h: height of the arms (ha or hb)"""
    if q<=0: return p
    R=M[:3,:3]/np.linalg.norm(M[:3,0]); o={}
    for sd,x in (('L',1),('R',-1)): w,f,n=P.natural(M,p,sd); o[sd]=(w*(1-q)+xfp(M,(x*wide[0],h*P.k*wide[1],wide[2]*P.k))*q,nrm(f*(1-q)+R[:,2]*q),nrm(n*(1-q)-R[:,0]*x*q))
    for sd,(w,f,n) in o.items(): p['w'+sd],p['d'+sd],p['n'+sd]=w,f,n; p['g'+sd]='relax'
    return p
def clasp(A,pa,sa,B,pb,sb,at,da,db,n=(0,1,0),g='cup'):
    """A's hand (side sa) and B's hand (side sb) take each other at the point `at`, palm on palm. da, db: where their fingers point, n: from B's palm to A's palm"""
    n=nrm(n)
    for P,p,sd,d,x in ((A,pa,sa,da,1.),(B,pb,sb,db,-1.)): p.update({'w'+sd:np.asarray(at,float)+n*x*.020*P.k,'d'+sd:nrm(d),'n'+sd:-n*x,'g'+sd:g,'c'+sd:.02})
def apartfrom(K,S,solids,rods=(),m=.012):
    """is the posed character S (a solid of K) clear of these others and of these arms?"""
    if not all(clear(S,q,m) for q in solids): return False
    c,R=S.H[:3,3],S.hr*S.top
    for r in rods:
        if np.linalg.norm(c-(r.a+r.d*min(max(float((c-r.a)@r.d)/r.l2,0.),1.)))<R+r.r+m or any(S.out(r.a+r.d*f,r.r+m,1)[1]>0 for f in np.linspace(0,1,7)): return False
    return True
def upto(K,p,at,u,solids,rods=(),lo=.12,hi=1.4):
    """where K stands when they walk along u towards the point `at` until something is in the way"""
    u=np.asarray(u,float); yaw=math.atan2(u[0],u[2]); at=np.asarray(at,float)
    for _ in range(9):
        d=(lo+hi)/2; lo,hi=(lo,d) if apartfrom(K,K.solid(T(at-u*d)@RY(yaw),p),solids,rods) else (d,hi)
    return at-u*(hi+.01)
def cling(K,M,p,Q,SQ,h,k=1.,most=1.9):
    """K, who stands by Q, holds on to them: both hands flat on Q's clothes at height h (share of Q's size), as far round as K can reach. k: how far the hands have come from where the pose had them"""
    B=K.solid(M,p).B; q=xfp(SQ.Bi,M[:3,3]); a0=math.atan2(q[0],q[2]/.86); h0={sd:K.hw(M,p,sd) for sd in 'LR'}   # each hand goes out to the side first, and closes on them from there
    for sd,x in (('L',-1),('R',1)):
        sh=xfp(B,(-x*.175,1.045,0)); f0,f1=.12,most; spot=lambda f:(lambda a:around(Q,SQ,h,1 if a>0 else -1,abs(a),.028))((a0+x*f+math.pi)%TAU-math.pi)
        for _ in range(12):
            f=(f0+f1)/2; f0,f1=(f,f1) if np.linalg.norm(spot(f)[0]-sh)<(1.78*AL+.045)*K.k else (f0,f)
        w,n,_=spot(f0); d=nrm(spot(f0+.02)[0]-w); C=w+nrm(n*[1,0,1]+M[:3,0]*x*.4)*.30*K.k; p['w'+sd]=h0[sd]*(1-k)**2+C*2*k*(1-k)+w*k*k; p['c'+sd]=lerp(.06,.028,k)
        if k>0: p['n'+sd]=-n; p['d'+sd]=d; p['v'+sd]=sm(.05,.95,k); p['g'+sd]='lay' if k>.5 else 'relax'
    return p
class Way:
    """a smooth way over the ground through these points, by the distance walked"""
    def __init__(s,pts):
        from scipy.interpolate import CubicSpline
        P=np.asarray(pts,float); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; f=CubicSpline(d,P); u=np.linspace(0,d[-1],240); q=f(u); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; s.L=a[-1]; s.at=lambda x:f(np.interp(x,a,u)); s.yaw=lambda x:(lambda v:math.atan2(v[0],v[2]))(f(np.interp(min(x+.04,s.L),a,u))-f(np.interp(max(x-.04,0.),a,u)))
class Steps:
    """the feet of someone who runs or walks along a way and stops at its end. Each shoe comes down on one spot of the ground, stays there and leaves it again: nothing slides, not in a curve and not at the stop.
    at(r), yaw(r): where they are after the distance r and which way they face there, L: length of the way, K: their size, st: one step is 2*st*K long, duty: the share of the time each shoe is on the ground (.33 a run, .54 a walk),
    first: one of the spots (a distance) where the left shoe comes down, h(x,z): height of the ground, start: they stand still before they set off"""
    def __init__(s,at,yaw,L,K,st=.34,duty=.33,first=0.,h=None,start=False,x=.085,x1=.10):
        d=2*st*K; g=duty*d; s.at,s.yaw,s.L,s.K,s.d,s.duty,s.first,s.start=at,yaw,L,K,d,duty,first,start; s.h=h or (lambda x,z:0.); c=lambda j: first+j*d
        a=math.floor((.25*d-first)/d)+1 if start else math.floor(-first/d)-2; b=max(math.ceil((L-.25*d-first)/d)-1,a)   # the first and the last spot on the way
        # from, to (distances of the body), spot (along the way, sideways), angle of the shoe when it comes down and when it leaves
        F={j:[c(j)-g,c(j)+g,c(j),x,-.12,.5] for j in range(a,b+1)}; on=min(c(b+1)-g,L-.40*d); F[b][1]=clamp(c(b)+g,on,L-.30*d)
        F[b+1]=[on,1e9,L,x1,-.12,0.]; F[b+2]=[L,1e9,L,x1,0.,0.]   # at the end one foot lands early, and the other one is set down beside it
        if start: F[a][0]=max(c(a)-g,.25*d); F[a-2]=[-1e9,0.,0.,x1,0.,0.]; F[a-1]=[-1e9,max(c(a)-d+g,F[a][0]-.05*d),0.,x1,0.,.5]
        s.F=([],[])
        for j in sorted(F):
            v=F[j]; r=clamp(v[2],0.,L); y=yaw(r); f,q=np.array([math.sin(y),0,math.cos(y)]),np.array([math.cos(y),0,-math.sin(y)])*(1-2*(j%2)); P=np.asarray(at(r),float)+f*(v[2]-r)+q*v[3]*K; P[1]=s.h(P[0],P[2]); s.F[j%2].append((*v,P))
    def ground(s,r):
        """height of the ground for the body: the same steps as the feet take, but smoothed over the length of a step"""
        q=np.linspace(-1,1,9); k=1.02-q*q; P=[s.at(clamp(r+b*.6*s.d,0.,s.L)) for b in q]; return float(sum(w*s.h(p[0],p[2]) for w,p in zip(k,P))/k.sum())
    def feet(s,r,M,p,lift=.16):
        """put both feet of the pose p where they are after the distance r. M: the root of the body"""
        I=np.linalg.inv(M@S(s.K)); run=s.duty<.45; g=2*s.duty*s.d
        for F,sd in zip(s.F,'LR'):
            i=max((k for k,v in enumerate(F) if v[0]<=r),default=0); on,off,_,_,t0,t1,A=F[i]; W=A.copy(); y0=A[1]
            if r<=off: u=.5 if on<-1e8 and off<=0 else 1-(off-r)/g if on<-1e8 else min((r-on)/g,.5) if off>1e8 else (r-on)/(off-on); t=spline(clamp(u),((-.3,t0*1.2),(0,t0),(.22,0.),(.55,0.),(1,t1),(1.3,1.6*t1)))
            else:
                on1,_,_,_,t2,_,B=F[i+1]; u=clamp((r-off)/max(on1-off,1e-6)); q=u*u*(3-2*u); W=A*(1-q)+B*q; v=B-A; l=float(math.hypot(v[0],v[2])); far=clamp(l/(2*s.d)); f=v/max(l,1e-6)
                up=lift*s.K*(.35+.65*far)*math.sin(math.pi*u**(.82 if run else 1.))**2; rise=max(s.h(W[0]+f[0]*o*s.K,W[2]+f[2]*o*s.K) for o in (-.09,0.,.10,.20))-W[1]   # higher where a step is in the way
                y0=W[1]+(people.smax(0.,1.25*rise-.6*up,.03*s.K)-people.smax(0.,-.6*up,.03*s.K))*sm(0,.35,u)*(1-sm(.8,1.,u)); W[1]=y0+up; t=spline(u,((-.4,0.),(0,t1),(.27,lerp(t1,1.05 if run else .42,far)),(.74,.02 if run else -.16),(1,t2),(1.2,0.)))
            p['f'+sd]=tuple(xfp(I,W)); p['t'+sd]=float(t); p['e'+sd]=float((y0-M[1,3])/s.K); p['u'+sd]=(0,1,0)
        return p
    def body(s,r,arm=.55,flex=1.45,bob=.035,lean=.12,over=1.):
        """the pose of the body and the arms that goes with those feet. They come to rest over the last `over` steps"""
        ph=(r-s.first)/(2*s.d)+.25; m=1-sm(s.L-over*s.d,s.L,r); m*=sm(0.,over*s.d,r) if s.start else 1.; run=s.duty<.45; a,c=math.sin(TAU*ph),math.cos(TAU*ph); A=2*s.d/s.K*arm*m
        p={'h'+sd:tuple(np.array(people.swing(-x*c,x,A,.65+(flex-.65)*m))*m+np.array(IDLE['h'+sd])*(1-m)) for sd,x in (('L',1),('R',-1))}
        p.update(hip=((-.055 if run else -.03)+bob*math.cos(2*TAU*ph)*(1 if run else -1))*m,lean=lean*m,sway=.035*a*m,twist=.14*c*arm*m,head=(-lean*.6*m,-.06*c*m,-.03*a*m)); return p
def cruise(u,a=.12):
    """0..1 at an even pace, with a short start and a short stop"""
    u=min(max(u,0.),1.); return u*u/(2*a*(1-a)) if u<a else 1-(1-u)**2/(2*a*(1-a)) if u>1-a else (u-a/2)/(1-a)
def runto(u,a=.14):
    """0..1 at an even pace, with only a short stop at the end"""
    u=min(max(u,0.),1.); return u/(1-a/2) if u<1-a else 1-(1-u)**2/(2*a*(1-a/2))
def together(P,M,p,h=.86,z=.30,gap=0.,top='R',tilt=.52,roll=.45,side=.056,turn=.35,most=1.3):
    """the two hands of P, palm on palm in front of the body: folded, or clapping. Short arms round a broad body come in from the sides, so hands that point upwards like in a prayer would cross their fingers.
    Here each hand is flat and lies on its own side of one plane, and nothing can go through the other hand.
    h, z: how high and how far in front of the body (share of their size), gap: how far each palm is from the plane (a clap), top: the hand that lies on top,
    tilt, roll: how far the plane leans towards the front and towards the side of the top hand (0: level), side: how far each palm is from the middle, on its own side, turn: how far the fingers point forward (0: straight to the other side)"""
    F=P.frame(M,p); R=F[2][:3,:3]/np.linalg.norm(F[2][:3,:3],axis=0); sol=P.around(M,p,F,P.joints(M,F[0],F[1],p)); half=float(FG.handm('pray',-1).V[:,2].max()); y=1 if top=='L' else -1   # half: from the middle of a palm to its highest point
    N=np.array([y*math.sin(roll),math.cos(roll)*math.cos(tilt),math.cos(roll)*math.sin(tilt)]); e1=nrm(np.array([1.,0,0])-N*N[0]); fw=np.cross(e1,N); more=0.
    for again in range(2):
        off=0.
        for sd,x in (('L',1),('R',-1)):
            u=x*y; D=R@(-x*e1*math.cos(turn)+fw*math.sin(turn)); c=np.array([0,h,z])+x*side*e1+N*u*(half+gap+more)
            [p.pop(k+sd,None) for k in 'wv']; p.update({'h'+sd:tuple(c),'g'+sd:'pray','c'+sd:.03,'m'+sd:most,'n'+sd:R@(-N*u),'d'+sd:D})
            for _ in range(8): p['d'+sd]=nrm(np.asarray(p['d'+sd])+(D-P.limb(M,p,sd,F,sol)[3])*.9)   # a wrist stops a little short of where it is aimed, so it is aimed past that by as much
            off=max(off,float(np.linalg.norm(np.cross(P.limb(M,p,sd,F,sol)[5],p['n'+sd]))))
        more=.07*max(0.,off-.05)   # a palm that cannot turn as far as it should needs more room
        if not more: break
    return p
def claps(P,M,p,t,t0,t1,gap=0.,**k):
    """from t0 to t1 both hands of P go from where the pose p has them into `together(**k)`, turn on the way there, and meet at the very end"""
    w=sm(t0,t1,t)
    if w<=0: return p
    q=together(P,M,dict(p),gap=gap+.035*(1-sm(.75,1.,lin(t0,t1,t))),**k); B=P.frame(M,p)[2]
    for sd in 'LR':
        g,m=p.get('g'+sd,'relax'),p.get('m'+sd,.95); stops(P,M,p,sd,t,[(-1e9,t0,None,None,None,g,0.),(t1,1e9,xfp(B,q['h'+sd]),q['d'+sd],q['n'+sd],'pray',0.)]); p.update({'m'+sd:lerp(m,q['m'+sd],w),'g'+sd:'pray' if w>.5 else g})
    return p
def stops(K,M,p,sd,t,seq):
    """K's hand sd goes from stop to stop. seq: (from, to, where, fingers, palm, grip, lift): it is there from `from` to `to`, and on its way there it rises by `lift`. where None: wherever the pose has it. fingers, palm: the directions they point and face"""
    if t<=seq[0][1] and seq[0][2] is None or t>=seq[-1][0] and seq[-1][2] is None: return
    q=lambda e:K.natural(M,p,sd) if e[2] is None else (np.asarray(e[2],float),nrm(e[3]),nrm(e[4])); i=next((i for i,e in enumerate(seq) if t<=e[1]),len(seq)-1); b=seq[i]
    if t>=b[0] or i==0: w,d,n=q(b); g=b[5]; k=1.
    else:
        a=seq[i-1]; u=(t-a[1])/max(b[0]-a[1],1e-6); k=u*u*(3-2*u); (w0,d0,n0),(w1,d1,n1)=q(a),q(b); w=w0*(1-k)+w1*k+np.array([0,b[6]*math.sin(math.pi*k),0]); d=nrm(d0*(1-k)+d1*k); n=nrm(n0*(1-k)+n1*k); g=a[5] if u<.8 else b[5]; k=1-k if b[2] is None else k if a[2] is None else 1.
    p.update({'w'+sd:w,'d'+sd:d,'n'+sd:n,'g'+sd:g,'c'+sd:lerp(.06,.03,k)})
def inhand(P,sd,r):
    """the middle of a ball of radius r that lies in the hand of P, who has just been drawn"""
    H=P.handM[sd]; k=float(np.linalg.norm(H[:3,0])); return H[:3,3]+H[:3,2]/k*(r+.020*k)+H[:3,1]/k*.012*k
def rod(P,sd):
    """the hollow of the fist (grip) of P, who has just been drawn: the middle of a stick or a handle goes here, along the thumb side of the hand"""
    H=P.handM[sd]; return H[:3,3]+H[:3,2]*.0245+H[:3,1]*.019
def palmto(K,c,d,n,r):
    """where the palm goes to take a ball of radius r whose middle is at c"""
    d,n=nrm(d),nrm(n); d=nrm(d-n*(d@n)); return np.asarray(c,float)-n*(r+.020*K.k)-d*.012*K.k
from scipy.spatial import cKDTree
def apart(x,z,dmin,it=14,w=None):
    """nudge a moving crowd so that no two people are closer than dmin (smooth in time: it starts fresh from the same smooth paths every frame)"""
    P=np.c_[x,z].astype(float); w=np.ones(len(P)) if w is None else w
    for k in range(it):
        pr=cKDTree(P).query_pairs(dmin,output_type='ndarray')
        if not len(pr): break
        i,j=pr[:,0],pr[:,1]; d=P[i]-P[j]; n=np.linalg.norm(d,axis=1); n=np.maximum(n,1e-6); m=(dmin-n)/n*.5*.85; v=d*m[:,None]; np.add.at(P,i,v*(2*w[i]/(w[i]+w[j]+1e-9))[:,None]); np.add.at(P,j,-v*(2*w[j]/(w[i]+w[j]+1e-9))[:,None])
    return P[:,0],P[:,1]
def scatter(n,fn,dmin,keep=None,seed=0,tries=60):
    """n spots drawn from fn(rng,m)->(m,2), never closer than dmin"""
    r=np.random.RandomState(seed); g={}; out=[]; c=dmin/math.sqrt(2)
    for _ in range(tries):
        for p in fn(r,n):
            if keep is not None and not keep(p): continue
            a,b=int(math.floor(p[0]/c)),int(math.floor(p[1]/c)); ok=True
            for i in range(a-2,a+3):
                for j in range(b-2,b+3):
                    q=g.get((i,j))
                    if q is not None and (q[0]-p[0])**2+(q[1]-p[1])**2<dmin*dmin: ok=False; break
                if not ok: break
            if ok: g[(a,b)]=p; out.append(p)
            if len(out)>=n: return np.array(out)
    return np.array(out)
