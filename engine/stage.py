"""staging helpers: people who meet, hug and stand close without passing through each other"""
from film import *
from people import PROF,_prof,HATR,HAIRR,Person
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
def hug(s,A,B,x,z,th,k,D0=1.5,o=.15,y=0.,pa=None,pb=None,ha=.96,hb=.74,reach=1.,part=.5,zA=0.,draw=True,soft=()):
    """A at the tail of direction th, B at its head. k 0 = D0 apart, 1 = in each other's arms. ha/hb: height of the arms (share of own height).
    soft: k a few frames before and after this one. The arms are then the mean of all of them, so a hand that has to slip past an arm takes a few frames, not one"""
    near={}
    for q in soft:
        hug(None,A,B,x,z,th,q,D0,o,y,pa,pb,ha,hb,reach,part,zA,None)
        for P in (A,B): [near.setdefault((P is A,sd),[]).append((P.arms[sd][1].a-P.arms[sd][0].a,P.arms[sd][1].a+P.arms[sd][1].d)) for sd in 'LR']
    pa=dict(pa or {}); pb=dict(pb or {}); u=np.array([math.sin(th),0,math.cos(th)]); v=np.array([u[2],0,-u[0]]); c=np.array([x,y,z],float)
    def place(d): PA=c-u*d*part+v*o; PB=c+u*d*(1-part)-v*o; return PA,PB,T(PA)@RY(th),T(PB)@RY(th+math.pi)
    lo=gd(A,B,o)-.06; hi=lo+.5
    for _ in range(9):
        d=(lo+hi)/2; _,_,MA,MB=place(d)
        if clear(A.solid(MA,pa),B.solid(MB,pb)): hi=d
        else: lo=d
    PA,PB,MA,MB=place(lerp(D0,hi,k)); SA=A.solid(MA,pa); SB=B.solid(MB,pb)
    def wrap(P,Q,MP,MQ,SQ,p,h,up,extra=()):
        yy=h*P.k; R=max(Rt(Q,yy),.15*Q.k); p['avoid']=(SQ,)+tuple(extra); kk=reach*sm(.25,.95,k)
        for sd,sx in (('L',-1),('R',1)): # my left hand goes to the side of them that is on my left
            w=xfp(MQ,(sx*(R+.070),0,-.06)); w[1]=y+yy; mine=xfp(MP,(-sx*.32,yy,.40*P.k)); p['w'+sd]=mine*(1-kk)+w*kk; p['p'+sd]=(-sx*1.,.55 if up else -.75,-.15)
    def settle(P,M,p):
        for sd in 'LR' if near else '': e,w=np.mean(near[(P is A,sd)],0); p['w'+sd]=w; p['p'+sd]=tuple(np.linalg.inv(M[:3,:3])@e); p['free']=True
    wrap(B,A,MB,MA,SA,pb,hb,False); settle(B,MB,pb); B.parts(MB,pb); B.draw(s,MB,pb) if draw else None; arms=[c_ for sd in 'LR' for c_ in B.arms[sd]]
    wrap(A,B,MA,MB,SB,pa,ha,True,arms); settle(A,MA,pa); A.draw(s,MA,pa) if draw else A.parts(MA,pa) if draw is None else None; return PA,PB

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
