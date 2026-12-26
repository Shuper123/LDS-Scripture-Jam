"""how the characters are modelled: heads and faces, hair in sculpted locks, clothes with folds and seams, hands with fingers, shoes.
people.py poses these pieces; nothing here moves."""
from sculpt import *
SK=['#f6cfae','#e8b48c','#c98d62','#9a6442','#6e452e']
SKM=mat(rim=.42,wrap=.45,spec=.10,gloss=16); HAIRM=mat(rim=.45,wrap=.30,spec=.17,gloss=20); HAIRN=mat(flags=NOSH,rim=.45,wrap=.30,spec=.17,gloss=20); EYEM=mat(flags=GLASS,rim=.15,wrap=.2,spec=1.3,gloss=140,em=1.)
CLOTH=mat(flags=WEAVE,rim=.50,wrap=.36,namp=.55,nscale=9,nbump=.6); WOOL=mat(flags=KNIT,rim=.55,wrap=.38,namp=.8,nscale=24,nbump=.8); FELT=mat(rim=.50,wrap=.35,namp=.16,nscale=30,nbump=.05); LEATHER=mat(rim=.35,wrap=.28,spec=.30,gloss=22,namp=.10,nscale=26,nbump=.05)
LOOK=dict(jaw=1.,cheek=1.,long=1.,chin=1.,nose=(.095,.080,.10),nosey=-.14,ears=1.,eye=1.,eyex=.36,eyec='#7a4526',brow=1.,browc=None,freckles=0,lash=0,lips=None,blush=.55,lines=0,moustache=False)
def dirv(az,el): return np.stack([np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el)],-1)
class Skull:
    """the shape of one person's head (unit size, +z is forward, +x is their left)"""
    def __init__(s,L,ears=True): s.L={**LOOK,**(L or {})}; s.ears=ears
    def bare(s,P):
        L=s.L; j,lg=L['jaw'],L['long']; d=ell(P,(0,.05,-.02),(1.,.95*lg,.98)); d=smin(d,ell(P,(0,-.34*lg,.12),(.86*j,.61*lg,.78)),.36)
        A=P*np.array([1,1,1],f4); A[:,0]=np.abs(A[:,0]); c=L['cheek']; d=smin(d,ell(A,(.45*j,-.36,.56),(.34*c,.30*c,.31*c)),.24); return smin(d,ell(P,(0,-.72*lg,.47),(.27*L['chin'],.16,.21)),.30)
    def __call__(s,P):
        L=s.L; d=s.bare(P); A=P.copy(); A[:,0]=np.abs(A[:,0]); d=smax(d,-ell(A,(L['eyex'],-.02,1.155),(.21,.24,.235)),.11)
        w,h,z=L['nose']; y=L['nosey']; r0=float(s.r(np.array([[0,y,1.]]))[0]); d=smin(d,ell(P,(0,y,r0*.985),(w,h,z)),.055); d=smin(d,ell(P,(0,y+h*1.6,r0*.955),(w*.42,h*1.7,z*.42)),.07); d=smin(d,ell(A,(w*.72,y-h*.28,r0*.965),(w*.46,h*.52,z*.5)),.035)
        if s.ears:
            e=L['ears']; q=ell(A,(1.0*(.5+.5*L['jaw']) if L['jaw']<1 else 1.0,-.10,-.03),(.085*e,.20*e,.145*e)); q=smax(q,-ell(A,(1.085,-.085,.045),(.075*e,.125*e,.085*e)),.03); d=smin(d,q,.05)
        return d
    def r(s,D):
        """how far the bare head reaches in direction D"""
        D=np.asarray(D,f4); D=D/np.linalg.norm(D,axis=1,keepdims=True); r=np.full(len(D),1.7,f4)
        for _ in range(26): r=r-s.bare(D*r[:,None])*.96
        return r
    def on(s,D,off=0.):
        D=np.asarray(D,f4).reshape(-1,3); D=D/np.linalg.norm(D,axis=1,keepdims=True); r=np.full(len(D),1.8,f4)
        for _ in range(34): r=r-s(D*r[:,None])*.92
        P=D*r[:,None]; e=.01; G=np.stack([s(P+d)-s(P-d) for d in (np.eye(3)*e).astype(f4)],1); N=G/np.maximum(np.linalg.norm(G,axis=1,keepdims=True),1e-9); return P+N*np.reshape(off,(-1,1)),N
def patch(sk,az,el,out,height,c,nr=7,nt=30,off=.004,em=0.,cf=None,bend=1.):
    """a small raised shape that follows the face. out(theta)->(da,de) is its outline, height(rho) its relief"""
    rho=np.linspace(0,1,nr); th=np.arange(nt)/nt*TAU; o=np.array([out(q) for q in th]); R=np.repeat(rho,nt); O=np.tile(o,(nr,1)); a=az+O[:,0]*R/max(math.cos(el),.4); e=el+O[:,1]*R; P,N=sk.on(dirv(a,e)); H=np.array([height(q) for q in rho]); P=P+N*(off+np.repeat(H,nt))[:,None]
    i=np.arange(nt); j=(i+1)%nt; F=np.concatenate([np.stack([k*nt+i,k*nt+j,(k+1)*nt+j],1) for k in range(nr-1)]+[np.stack([k*nt+i,(k+1)*nt+j,(k+1)*nt+i],1) for k in range(nr-1)]); n=normals(P,F); 
    if (n*N).sum()<0: F=F[:,::-1]; n=-n
    C_=np.tile(col(c),(len(P),1)) if cf is None else cf(O*R[:,None],R); return Mesh(vtx(P,n,C_,em),F)
def oval(w,h,p=2.,tilt=0.):
    def f(t):
        c,s=math.cos(t),math.sin(t); x=w*math.copysign(abs(c)**(2/p),c); y=h*math.copysign(abs(s)**(2/p),s); return x*math.cos(tilt)-y*math.sin(tilt),x*math.sin(tilt)+y*math.cos(tilt)
    return f
dome=lambda h:(lambda q:h*math.sqrt(max(1-q*q,0.)))
def strip(sk,pts,w,t,c,off=0.,seg=6,n=12):
    """a line drawn on the face as a slim raised cord: pts are (az,el)"""
    q=bez(np.array(pts,float),n); P,N=sk.on(dirv(q[:,0],q[:,1]),off); k=np.sin(np.linspace(.12,math.pi-.12,n))**.6; return lock(P,np.asarray(w)*k,np.asarray(t)*k,N,seg,c)
def face(sk,kind,skin,hairc):
    """eyes, brows and mouth for one expression -> (matt parts, glossy parts). A kind that ends in '-' has no lights in the eyes"""
    dull=kind.endswith('-'); kind=kind.rstrip('-'); L=sk.L; P=[]; G=[]; dk='#22120f'; ex=L['eyex']; z=L['eye']; ey=-.035; skn=col(skin); hc=col(L['browc'] or hairc or '#4a3020')*.75; rose=mixc(L['lips'] or '#a8433f',skin,.18)
    for s in (-1,1):
        if kind in('open','smile','sad','wow'):
            w,h=.104*z,.150*z*(1.06 if kind=='wow' else 1.); iris=col(L['eyec'])
            def cf(o,r,s=s,w=w,h=h):
                u,v=o[:,0]/w,o[:,1]/h; q=np.clip(.5-v*.62,0,1)[:,None]**1.4; c=iris*.13*(1-q)+iris*1.05*q; pu=np.clip((.60-np.hypot(u,(v-.10)*1.05))/.16,0,1)[:,None]; c=c*(1-pu)+col('#0e0709')*pu; rm=np.clip((r-.84)/.10,0,1)[:,None]; return c*(1-rm)+col('#170b0b')*rm
            G.append(patch(sk,s*ex,ey,oval(w,h,2.15,-s*.05),dome(.052),dk,13,44,.006,0.,cf)); G+=[] if dull else [patch(sk,s*ex+.036*z,ey+.058*z,oval(.030*z,.037*z),dome(.010),'#ffffff',4,16,.058,.11),patch(sk,s*ex-.036*z,ey-.066*z,oval(.013*z,.016*z),dome(.006),'#ffe9d2',3,12,.050,.05)]
            a=np.linspace(.10,math.pi-.10,7); P.append(strip(sk,[(s*ex+math.cos(q)*w*1.10,ey+math.sin(q)*h*1.06) for q in a],.021,.017,dk,.030,6,14))
            for k in range(L['lash']): q=.34+.30*k; x0,y0=s*(ex+math.cos(q)*w*1.06),ey+math.sin(q)*h*1.04; P.append(strip(sk,[(x0,y0),(x0+s*.040,y0+.020+.012*k),(x0+s*.066,y0+.052+.014*k)],.011,.010,dk,.030,5,6))
        else:
            up=kind=='happy'; a=np.linspace(math.pi*.10,math.pi*.90,7); P.append(strip(sk,[(s*ex+math.cos(q)*.118*z,ey+(-.045+math.sin(q)*.105 if up else .035-math.sin(q)*.088)*z) for q in a],.024,.020,dk,.012,7,16))
            for k in range(max(L['lash'],1 if kind=='closed' else 0)): q=.30+.32*k; x0,y0=s*(ex+math.cos(q)*.118*z),ey+(-.045+math.sin(q)*.105 if up else .035-math.sin(q)*.088)*z; P.append(strip(sk,[(x0,y0),(x0+s*.034,y0+(.012 if up else -.018)),(x0+s*.062,y0+(.034 if up else -.026)-.02*k*(0 if up else 1))],.012,.010,dk,.012,5,6))
        b=L['brow']; by=.265+(.045 if kind in('wow','happy') else 0.); inn=.085 if kind=='sad' else (.012 if kind!='wow' else .03); P.append(strip(sk,[(s*(ex-.135),by-.015+inn),(s*(ex-.03),by+.035+inn*.4),(s*(ex+.10),by+.022-(.03 if kind=='sad' else 0)),(s*(ex+.175),by-.030-(.03 if kind=='sad' else 0))],.030*b,.024*b,hc,.004,6,12))
    my=-.43
    if kind in('open','smile','closed'): 
        P.append(strip(sk,[(-.175,my+.052),(-.11,my-.004),(0,my-.026),(.11,my-.004),(.175,my+.052)],.0165,.013,rose*.62,-.002,6,16)); P.append(patch(sk,0,my-.075,oval(.072,.020),dome(.014),mixc(rose,skin,.45),4,18,.000))
        for s in (-1,1): P.append(patch(sk,s*.185,my+.056,oval(.016,.021),dome(.004),skn*.72,3,12,.001))
    elif kind=='happy':
        def D(t): c,q=math.cos(t),math.sin(t); return .168*c*(1-.10*max(-q,0)),(.026+.020*c*c if q>=0 else .150*q+.02*c*c)*1.
        P.append(patch(sk,0,my+.030,D,lambda q:0.,'#4a1218',6,40,.006)); P.append(patch(sk,0,my-.062,oval(.095,.050),dome(.016),'#d8696a',5,24,.009)); P.append(patch(sk,0,my+.036,lambda t:(.128*math.cos(t),.016*math.sin(t)+.010*math.cos(t)**2),dome(.008),'#fff4e6',4,26,.012))
        a=np.linspace(0,TAU,41); q=np.array([D(t) for t in a]); X,N=sk.on(dirv(q[:,0],my+.030+q[:,1]),.004); P.append(lock(X,.013,.012,N,6,mixc(rose,skin,.35)*.9))
    elif kind=='sad': P.append(strip(sk,[(-.12,my-.055),(-.06,my-.012),(0,my+.004),(.06,my-.012),(.12,my-.055)],.0165,.013,rose*.62,-.002,6,14))
    elif kind=='wow': 
        P.append(patch(sk,0,my-.02,oval(.060,.078),lambda q:0.,'#4a1218',4,24,.006)); a=np.linspace(0,TAU,25); X,N=sk.on(dirv(np.cos(a)*.062,my-.02+np.sin(a)*.080),.004); P.append(lock(X,.014,.013,N,6,mixc(rose,skin,.35)*.9))
    if L['lines']:
        for s in (-1,1): P.append(strip(sk,[(s*.245,-.235),(s*.295,-.33),(s*.285,-.42)],.010,.006,skn*.70,-.003,5,8)); P.append(strip(sk,[(s*(ex-.10),ey-.205),(s*ex,ey-.235),(s*(ex+.10),ey-.210)],.009,.005,skn*.74,-.003,5,8)); P.append(strip(sk,[(s*(ex+.205),ey+.055),(s*(ex+.265),ey+.085)],.008,.006,skn*.72,-.002,5,5)); P.append(strip(sk,[(s*(ex+.210),ey+.0),(s*(ex+.275),ey-.004)],.008,.006,skn*.72,-.002,5,5))
        P.append(strip(sk,[(-.20,.46),(0,.475),(.20,.46)],.009,.006,skn*.76,-.003,5,8))
    return P,G
def skinmesh(sk,skin):
    L=sk.L; b=col(skin); red=col('#e2604c')
    def cf(P,N):
        D=P/np.linalg.norm(P,axis=1,keepdims=True); c=np.tile(b,(len(P),1)); 
        for s in (-1,1):
            q=dirv(np.array(s*.62),np.array(-.30)); w=np.exp(-((D-q)**2).sum(1)/.045)[:,None]*L['blush']; c=c*(1-w)+(b*.30+red*.60)*w
            q=dirv(np.array(s*L['eyex']),np.array(-.03)); w=np.exp(-((D-q)**2).sum(1)/.030)[:,None]*.16; c=c*(1-w)+b*np.array([.80,.62,.58])*w
        w=np.exp(-((D-dirv(np.array(0.),np.array(L['nosey'])))**2).sum(1)/.006)[:,None]*.30*min(L['blush']*1.6,1); c=c*(1-w)+(b*.5+red*.5)*w
        w=np.clip((np.abs(P[:,0])-.97)/.10,0,1)[:,None]*(.30 if sk.ears else 0.); c=c*(1-w)+(b*.55+red*.42)*w
        if L['freckles']:
            r=np.random.RandomState(4)
            for i in range(L['freckles']): s=r.choice([-1,1]); q=dirv(np.array(s*r.uniform(.14,.72)),np.array(-.20+r.uniform(-.10,.09))); w=np.clip(1.6-np.linalg.norm(D-q,axis=1)/r.uniform(.011,.019),0,1)[:,None]*.42; c=c*(1-w)+b*np.array([.62,.42,.34])*w
        return c
    return sculpt(sk,(-1.3,-1.35,-1.2),(1.3,1.25,1.4),.030,cf=cf)
# ------------------------------------------------------------------ hair
def slerp(a,b,t):
    a,b=np.asarray(a,float),np.asarray(b,float); a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); w=math.acos(max(-1,min(1,float(a@b)))); t=np.asarray(t)[:,None]
    return a*(1-t)+b*t if w<1e-3 else (np.sin((1-t)*w)*a+np.sin(t*w)*b)/math.sin(w)
class Hair:
    """strands laid on a head"""
    def __init__(s,sk,c,seed=1): s.sk=sk; s.c=col(c); s.r=np.random.RandomState(seed); s.P=[]
    def tone(s,k=1.): return s.c*(k*s.r.uniform(.84,1.20))
    def lay(s,a,b,w=.17,t=.075,off=.07,lift=.03,bow=0.,n=11,taper=(.45,.25),seg=9,tone=1.,tip=1.28,end=0.):
        """one lock from direction a to direction b, hugging the head. bow swings it sideways, end lifts the tip away"""
        u=np.linspace(0,1,n); D=slerp(a,b,u); ax=np.cross(D[0],D[-1]); ax/=max(np.linalg.norm(ax),1e-6); D=D+ax*(bow*np.sin(math.pi*u))[:,None]; D/=np.linalg.norm(D,axis=1,keepdims=True); R=s.sk.r(D); P=D*(R+off+lift*np.sin(math.pi*u)+end*u**3)[:,None]; k=np.minimum(1,np.minimum(taper[0]+(1-taper[0])*np.sqrt(np.clip(u/.28,0,1)),taper[1]+(1-taper[1])*np.sqrt(np.clip((1-u)/.42,0,1)))); s.add(P,w*k,t*k,D,seg,tone,tip)
    def add(s,P,w,t,up,seg=9,tone=1.,tip=1.28):
        c=s.tone(tone); m=lock(P,w,t,up,seg,c,c*tip); n=len(P); a=np.repeat(np.arange(seg)/seg*TAU,n); ph=s.r.uniform(0,TAU); m.V[:,6:9]*=(1+.17*np.cos(a*3+ph)+.08*np.cos(a*5+ph*2))[:,None]; s.P.append(m)
    def cap(s,region,off=.055,h=.05,tone=.80,lo=-.75):
        c=s.c*tone; f=lambda P:smax(smax(s.sk.bare(P)-off,region(P),.05),lo-P[:,1],.06); s.P.append(sculpt(f,(-1.35,-1.35,-1.35),(1.35,1.35,1.35),h,c))
    def mesh(s): return merge(s.P)
def _d(x,y,z): return np.array([x,y,z],float)
def plait(H,p0,p1,A=.082,B=.050,r=.088,turns=2.6,n=46,tie='#e2543e',tuft=.30):
    """a real three-strand braid from p0 to p1, a ribbon, and a tuft"""
    p0,p1=np.asarray(p0,float),np.asarray(p1,float); u=np.linspace(-.11,1,n+5); q=np.clip(-u/.11,0,1)[:,None]; c=p0+(p1-p0)*u[:,None]-p0/np.linalg.norm(p0)*.17*q**1.4; c[:,0]+=np.sign(p0[0])*.05*np.sin(np.maximum(u,0)*math.pi); q=q[:,0]; k=1-.30*np.maximum(u,0)   # the strands start together inside the hair, so no end of one sticks out
    for j in range(3): a=TAU*(turns*u+j/3); P=c+np.c_[A*k*(1-q)*np.sin(a),0*u,B*k*(1-q)*np.sin(2*a)]; H.add(P,r*k*1.06*(1-.45*q),r*k*.86*(1-.45*q),(0,0,1),9,1.0+.06*j,1.12)
    d=(p1-p0)/np.linalg.norm(p1-p0); H.P.append(lathe([(.070,-.030),(.092,-.018),(.094,.018),(.070,.030)],16,tie).xf(T(p1)@RZ(-math.copysign(.10,p0[0])))); 
    for s_ in (-1,1): H.P.append(lock(bez([(0,0,0),(s_*.085,.055,.02),(s_*.150,.030,.03),(s_*.100,-.030,.03),(0,0,.01)],12),.030,.012,(0,0,1),6,tie).xf(T(p1+np.array([0,0,.080])))); H.P.append(lock(bez([(0,0,0),(s_*.05,-.07,.02),(s_*.075,-.15,.02)],6),np.linspace(.018,.034,6),.010,(0,0,1),6,col(tie)*.86).xf(T(p1+np.array([0,0,.082]))))
    for i in range(6): a=i/6*TAU; o=np.array([math.cos(a)*.034,0,math.sin(a)*.030]); q=p1+o; H.add(bez([q,q+d*tuft*.45+o*1.3,q+d*tuft*H.r.uniform(.8,1.05)+o*.2],8),np.array([.040,.056,.062,.060,.052,.040,.024,.008]),np.array([.036,.050,.054,.052,.044,.034,.020,.007]),(0,0,1),7,1.,1.2)
def hair(sk,style,c,hatted=False):
    H=Hair(sk,c,sum(map(ord,style))); r=H.r; lay=H.lay
    front=lambda hl,zc=.20:(lambda P:np.minimum(P[:,2]-zc,hl(P[:,0])-P[:,1]))  # the opening for the face
    if style=='braids':
        face=front(lambda x:.60-.55*np.abs(x)**1.3,.10); H.cap(lambda P:np.maximum(face(P),-.60-.27*np.clip(-P[:,2]/.5,0,1)-P[:,1]),.045,lo=-.95)   # at the back it comes down to the nape
        for s in (-1,1):
            root=_d(s*.97,-.26,.02)
            for i,f in enumerate(np.linspace(50,226,13)): a=math.radians(f); d0=_d(-s*.05,math.sin(a),math.cos(a)); lay(d0,root+_d(0,.10-.02*i,.10-.024*i),.158,.078,.050+.014*((i+(s>0))%2),.040,s*(-.10 if i<2 else .02),13,(.20,.42),tone=1.0+.05*(i%2))
            lay(_d(s*.02,.80,.62),_d(s*.90,-.02,.44),.175,.105,.085,.075,-s*.16,13,(.55,.20),tone=1.12); lay(_d(s*.03,.74,.68),_d(s*.80,.20,.62),.125,.085,.075,.055,-s*.12,12,(.55,.15),tone=1.2); lay(_d(s*.04,.86,.54),_d(s*.94,-.12,.28),.165,.095,.080,.055,-s*.10,13,(.55,.25),tone=1.02)
            p=sk.on([root],.10)[0][0]; plait(H,p,p+np.array([s*.10,-1.12,.20]))
    elif style in('short','boy','man'):
        face=front(lambda x:.52-.30*np.abs(x)**2,.12); nape=lambda P:.10+.47*np.clip((-P[:,2]-.10)/.42,0,1)**.7   # cut round the ears, down to the nape at the back
        ear=lambda P:.30-np.sqrt(((np.abs(P[:,0])-1.02)/1.6)**2+((P[:,1]+.12)/1.05)**2+((P[:,2]+.03)/.80)**2); H.cap(lambda P:np.maximum(np.maximum(face(P),-nape(P)-P[:,1]),ear(P)),.040,lo=-.80); cr=_d(.10,.86,-.42); m=dict(short=0,boy=1,man=2)[style]
        for i in range(16): # round the back and sides, from the crown down; the first and the last end above an ear
            a=math.radians(100+i*10.67); q=abs(math.sin(a)); e=np.clip((q-.90)/.05,0,1); lay(cr+_d(math.sin(a)*.10,0,math.cos(a)*.10),_d(math.sin(a)*(1-.10*(1-q)),.17*e+(-.46-.30*(1-q)**.6-.05*(i%2))*(1-e),math.cos(a)*1.),.165,.070,.055,.022,.06*(1 if i%2 else -1),12,(.6,.30),tone=1+.05*(i%2))
        for s in (-1,1):
            lay(_d(s*.72,.62,.10),_d(s*.93,-.16,.33),.085,.050,.045,.02,0,9,(.6,.30)); lay(_d(s*.60,.70,.25),_d(s*.88,.06,.44),.110,.060,.055,.02,0,9,(.6,.25))
        fr=[(-.66,.46,.56),(-.42,.50,.72),(-.15,.52,.82),(.15,.52,.82),(.42,.50,.72),(.66,.46,.56)] if m!=2 else [(-.84,.26,.50),(-.62,.42,.66),(-.34,.50,.80),(-.04,.53,.85),(.26,.54,.80),(.56,.50,.66)]
        for i,f in enumerate(fr): 
            q=_d(*f); sw={0:.12,1:-.14,2:.16}[m]; lay(cr*.5+_d(q[0]*.55,.95,.10),q+_d(sw,0,0),.165,.090,.070,.085 if m!=2 else .12,.10 if m!=1 else -.12,12,(.55,.16),tone=1.08+.05*(i%2),end=.04 if m!=2 else .07)
        for i in range(7): a=math.radians(-150+i*50); lay(cr,_d(math.sin(a)*.75,.62,math.cos(a)*.62),.18,.085,.075,.05,.08,10,(.5,.25),tone=1.04)
        for s in (-1,1): lay(_d(s*.66,.72,-.02),_d(s*1.,.17,.06),.150,.070,.050,.02,0,9,(.6,.35),tone=1.03)   # above the ear
        if m==1: lay(cr,_d(.35,1.0,-.10),.07,.06,.09,.10,.1,8,(.7,.1),end=.16); lay(cr,_d(-.05,1.0,-.30),.06,.05,.09,.10,-.1,8,(.7,.1),end=.14)
    elif style=='curly':
        face=front(lambda x:.62-.30*np.abs(x)**2,-.02); nape=lambda P:.30+.34*np.clip((-P[:,2]-.20)/.40,0,1); H.cap(lambda P:np.maximum(face(P),-nape(P)-P[:,1]),.09,lo=-.78); D=[]; low=[]
        for i in range(230):
            y=1-2*(i+.5)/230; a=i*2.399963; q=math.sqrt(1-y*y); p=_d(math.cos(a)*q,y,math.sin(a)*q)+r.normal(0,.03,3); p/=np.linalg.norm(p)
            if p[2]>.10 and p[1]<.50-.42*abs(p[0])**2: continue
            if p[1]>=-.36: D.append(p)
            elif p[1]>-.36-.30*min(max((-p[2]-.20)/.40,0),1): low.append(p)   # the nape
        for p in D+low:
            R=float(sk.r([p])[0])+.13+r.uniform(-.03,.06); x,y_,_=_frame(p); n=17; a=r.choice([-1,1])*np.linspace(0,TAU*1.45,n)+r.uniform(0,TAU); k=np.linspace(1.,.30,n); w=r.uniform(.90,1.18); q=p*R+(np.cos(a)*k)[:,None]*x*.098*w+(np.sin(a)*k)[:,None]*y_*.098*w+np.linspace(-.05,.11,n)[:,None]*p; H.add(q,.062*np.minimum(1,k+.30),.060*np.minimum(1,k+.30),p,7,1.0,1.35)
    elif style in('bun','pony'):
        H.cap(front(lambda x:.56-.42*np.abs(x)**1.6,.02),.045,lo=-.62); tgt=_d(0,.92,-.52) if style=='bun' else _d(0,.40,-1.)
        for i in range(24):
            a=math.radians(i*15); h=.55-.42*abs(math.sin(a))**1.6 if math.cos(a)>.02 else -.50+.18*abs(math.sin(a)); d0=_d(math.sin(a)*math.sqrt(max(1-h*h,.05)),h,math.cos(a)*math.sqrt(max(1-h*h,.05))); lay(d0,tgt+_d(math.sin(a)*.18,0,math.cos(a)*.10),.150,.075,.055,.035,.03*(1 if i%2 else -1),12,(.42,.55),tone=1+.05*(i%2),tip=1.05)
        for s in (-1,1): lay(_d(s*.05,.66,.74),_d(s*.92,.12,.36),.150,.085,.070,.050,-s*.10,12,(.5,.22),tone=1.12)
        if style=='bun':
            q=sk.on([tgt],.06)[0][0]; H.P.append(sphere(1,20,13,H.c*.8).xf(T(q)@S(.34,.25,.34)))
            for k in range(3): u=np.linspace(0,1,40); a=TAU*(1.5*u+k/3); R=.37*(1-.62*u); H.add(np.c_[np.cos(a)*R,.02+.24*u**.8,np.sin(a)*R]@np.array([[1,0,0],[0,.92,-.39],[0,.39,.92]])+q,.105*(1-.35*u),.085*(1-.35*u),(0,1,0),8,1.03,1.05)
        else:
            q=sk.on([tgt],.09)[0][0]; H.P.append(lathe([(.12,-.05),(.165,-.03),(.168,.03),(.12,.05)],18,'#f2c45a').xf(T(q)@RX(-1.25)))
            for i in range(11): a=i*2.4; o=_d(math.cos(a),math.sin(a)*.5,0)*.13*math.sqrt(i/11); L=r.uniform(.85,1.15); H.add(bez([q+o*.5,q+o*1.4+_d(0,.02,-.22),q+o*1.7+_d(r.uniform(-.05,.05),-.42*L,-.34),q+o*.7+_d(r.uniform(-.06,.10),-.92*L,-.22)],12),.115*np.sin(np.linspace(.6,math.pi-.10,12)),.095*np.sin(np.linspace(.6,math.pi-.10,12)),(0,0,1),8,1.,1.25)
    elif style=='bob':
        H.cap(front(lambda x:.56-.50*np.abs(x)**1.5,.06),.075,tone=.92,lo=-.55)
        for s in (-1,1):
            for f in np.linspace(72,198,9): # a lower layer fills the partings between the outer locks
                a=math.radians(f); g=math.radians(66+(f-64)/142*9*12.6); lay(_d(s*.05+.08,math.sin(a),math.cos(a)),_d(s*math.sin(g),-.56,math.cos(g)*.98),.200,.080,.045,.050,s*.03,14,(.70,.45),tone=.94,end=.01,tip=1.12)
            for i,f in enumerate(np.linspace(64,206,10)):
                a=math.radians(f); g=math.radians(66+i*12.6); e=_d(s*math.sin(g)*1.,-.60,math.cos(g)*.98); lay(_d(s*.05+.10,math.sin(a),math.cos(a)),e,.205,.090,.075,.075,s*.03,14,(.62,.45),tone=1+.06*(i%2),end=.02,tip=1.18)
        for q,w,t in ((_d(-.52,.44,.74),.17,1.15),(_d(-.80,.24,.58),.17,1.05),(_d(-.94,-.06,.40),.16,1.0)): lay(_d(.16,.82,.56),q,w,.095,.085,.080,.14,13,(.5,.18),tone=t)
        lay(_d(.18,.82,.54),_d(.84,.22,.55),.16,.09,.085,.07,-.12,12,(.5,.2),tone=1.1); lay(_d(.20,.84,.50),_d(.95,-.10,.38),.16,.09,.080,.06,-.10,12,(.5,.25))
    elif style=='long':
        H.cap(front(lambda x:.52-.42*np.abs(x)**1.6,.04),.05,lo=-.70)
        for s in (-1,1):
            for i,f in enumerate(np.linspace(56,206,14)):
                a=math.radians(f); g=math.radians(44+i*10.4); R=.98+.05*(i%2); p=sk.on([_d(s*.05,math.sin(a),math.cos(a))],.07)[0][0]; m=sk.on([_d(s*math.sin(g),.10,math.cos(g))],.10)[0][0]; e=_d(s*math.sin(g)*R,-1.02+.10*math.sin(i*2.1),math.cos(g)*R*.92-.06); md=sk.on([_d(s*math.sin(g*.55),.80,math.cos(a)*.6)],.085)[0][0]; H.add(bez([p,md,m,(m+e)/2+_d(s*.05,0,0),e],15),.165*np.minimum(1,np.sqrt(np.linspace(.60,1,15)))*np.minimum(1,np.sqrt(np.linspace(1,0,15)/.35+.05)),.080*np.minimum(1,np.sqrt(np.linspace(1,0,15)/.35+.05)),md*.4+m*.6,8,1+.05*(i%2),1.15)
        for s in (-1,1):
            for k,(x0,z0,x1,y1,z1) in enumerate(((.02,.30,.30,.50,.84),(.03,.12,.62,.42,.70),(.03,-.06,.84,.30,.46))): lay(_d(s*x0,1.,z0),_d(s*x1,y1,z1),.215,.085,.055+.012*k,.035,-s*.06,10,(.75,.5),tone=1.08-.04*k)
    elif style=='under':
        H.cap(lambda P:np.maximum(np.minimum(P[:,2]-.04,.60-P[:,1]),P[:,1]-.34),.05,lo=-.34)
        for i in range(17): a=math.radians(78+i*12.8); lay(_d(math.sin(a),.35,math.cos(a)),_d(math.sin(a),-.42+.06*math.sin(i*2.),math.cos(a)),.120,.065,.050,.02,.02*(1 if i%2 else -1),8,(.7,.3),tone=1+.05*(i%2))
    return H.mesh()
def _frame(d):
    d=np.asarray(d,float)/np.linalg.norm(d); a=np.array([1.,0,0]) if abs(d[0])<.8 else np.array([0,0,1.]); x=np.cross(a,d); x/=np.linalg.norm(x); return x,np.cross(d,x),d
def combed(H,sk,reach,drop,off,tone):
    """a moustache: five combed strands a side, that meet under the nose and sweep out to a point"""
    u=np.linspace(0,1,16); w=np.minimum(1,.72+.9*u)*np.sqrt(np.clip((1-u)/.62,0,1))
    for k in (0,4,1,3,2):
        q=(k-2)/2; X=sk.on(dirv(np.array([.0,.11,.25,reach-.035*abs(q+.25)]),np.array([-.292-.030*q,-.312-.036*q,-.292-drop*.42-.036*q,-.292-drop-.022*q])),off+.020*(1-q*q))[0]
        H.add(bez(X,16),.0335*w,.040*w,(0,0,1),9,tone*(1.04-.05*q),1.14); m=H.P[-1]; V=m.V.copy(); V[:,0]*=-1; V[:,3]*=-1; H.P.append(Mesh(V,m.F[:,::-1].copy()))
def beard(sk,c,full=1.):
    """one soft carved shape: grooves flow down it like combed wool, with a ragged lower edge"""
    H=Hair(sk,c,7); c=H.c; lw=.30*full
    def groove(P):
        az=np.arctan2(P[:,0],P[:,2]+.10); y=P[:,1]; u=az*3.4+.19*np.sin(y*3.1)*np.tanh(az*2.5); a=np.abs(np.sin(u*math.pi)); b=np.abs(np.sin(u*math.pi*2.0+.9)); return a**.55*.72+b**.6*.28
    def f(P):
        g=groove(P); y=P[:,1]; d=sk.bare(P)-.075; d=smin(d,ell(P,(0,-.78-lw*.35,.50),(.64,.40+lw*.75,.52)),.22); side=np.abs(P[:,0]); top=y+.36+.66*np.exp(-((side-1.02)/.26)**2); d=d-.050*(g-.6)*np.clip((-.02-top)/.22,0,1)*np.clip((P[:,2]-.10)/.25,0,1); d=smax(d,top,.06); d=smax(d,-.02-P[:,2],.12); d=smax(d,-(y+1.10+lw*.55+.10*g*np.clip(P[:,2]/.4,0,1)),.05)
        return smax(d,-ell(P,(0,-.45,.98),(.215,.085,.40)),.05)
    m=sculpt(f,(-1.25,-1.75,-.25),(1.25,.35,1.35),.034,c); g=groove(m.V[:,:3].astype(float)); m.V[:,6:9]*=(.70+.42*g)[:,None]; H.P.append(m)
    combed(H,sk,.42,.215,.088,1.12)
    return H.mesh()
def spectacles(sk):
    P=[]; ex=sk.L['eyex']
    for s in (-1,1):
        a=np.linspace(0,TAU,29); d=dirv(np.array(s*ex),np.array(-.03)); x,y,_=_frame(d); c=d*(float(sk.r([d])[0])+.075); up=np.array([0,1,0])-d*d[1]; up/=np.linalg.norm(up); rt=np.cross(up,d); P.append(tube(c+np.cos(a)[:,None]*rt*.205+np.sin(a)[:,None]*up*.190,.017,8,'#8a5a2c')); q=c+rt*s*.205; P.append(tube(bez([q,_d(s*.92,.02,.55),_d(s*1.06,.03,.05)],9),.014,6,'#8a5a2c'))
    P.append(tube(bez([dirv(np.array(-ex+.19),np.array(-.0))*1.08,_d(0,.045,1.10),dirv(np.array(ex-.19),np.array(-.0))*1.08],8),.015,6,'#8a5a2c')); return merge(P)

# ------------------------------------------------------------------ clothes
from scipy.interpolate import PchipInterpolator
PROF=dict(coat=([.35,.36,.40,.50,.68,.84,.96,1.06,1.135,1.17],[.285,.285,.278,.262,.232,.212,.208,.19,.135,.06]),
 dress=([.19,.20,.25,.42,.62,.76,.92,1.05,1.13,1.17],[.325,.325,.315,.28,.225,.185,.20,.185,.13,.06]),
 robe=([.03,.04,.09,.35,.62,.80,.94,1.05,1.135,1.17],[.31,.31,.30,.27,.235,.205,.21,.19,.135,.06]),
 shirt=([.49,.52,.60,.76,.92,1.05,1.135,1.17],[.205,.205,.212,.205,.212,.195,.135,.06]))
class Garment:
    """a garment as a surface around the body: at(th,y) gives a point on it (th 0 = front, + = their left)"""
    def __init__(s,style,fold=.03,n1=6,n2=11,top=.80,ph=0.,calm=.5):
        ys,rs=PROF[style]; s.ys=np.array(ys); s.f=PchipInterpolator(ys,rs); s.lo,s.hi=ys[1],ys[-1]; s.fold,s.n1,s.n2,s.top,s.ph,s.calm=fold,n1,n2,top,ph,calm
    def r(s,th,y):
        k=np.clip((s.top-y)/max(s.top-s.lo,1e-3),0,1); k=k**1.15; q=.62*np.cos(s.n1*th+s.ph)+.38*np.cos(s.n2*th+s.ph*2.3+k*1.2); q=q*(1-s.calm*np.exp(-(np.angle(np.exp(1j*th))/.45)**2)); return s.f(np.clip(y,s.ys[0],s.ys[-1]))*(1+s.fold*k*(q-.25))
    def at(s,th,y,off=0.):
        th=np.asarray(th,float); y=np.asarray(y,float); e=1e-3; p=lambda t,v:np.stack([np.sin(t)*s.r(t,v),v,.86*np.cos(t)*s.r(t,v)],-1); P=p(th,y); N=np.cross(p(th,y+e)-p(th,y-e),p(th+e,y)-p(th-e,y)); N=-N if np.ndim(N)==1 and (N*[P[0],0,P[2]]).sum()<0 else N
        if np.ndim(N)>1: sg=np.sign((N*P*[1,0,1]).sum(-1,keepdims=True)+1e-9); N=N*sg
        N=N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); return P+N*np.asarray(off)[...,None] if np.ndim(off) else P+N*off,N
    def shell(s,c,hem=None,hemh=.035,nt=84,ny=40,y0=None,y1=None,dark=.30,wave=0.):
        y0=s.lo if y0 is None else y0; y1=s.hi if y1 is None else y1; v=np.linspace(0,1,ny); Y=y0+(y1-y0)*(v**.9); th=np.arange(nt)/nt*TAU; TH,YY=np.meshgrid(th,Y,indexing='ij'); YY=YY+wave*np.cos(s.n1*TH+s.ph)*(1-(YY-y0)/(y1-y0))**3; P,N=s.at(TH.ravel(),YY.ravel()); c=col(c); C_=np.tile(c,(len(P),1))
        if hem is not None: k=np.clip((y0+hemh-YY.ravel())/.006+.5,0,1)[:,None]; C_=C_*(1-k)+col(hem)*k
        fo=(s.r(TH.ravel(),YY.ravel())/np.maximum(s.f(np.clip(YY.ravel(),s.ys[0],s.ys[-1])),1e-3)-1)/max(s.fold,1e-3); C_=C_*(1+.10*np.clip(fo,-1,1))[:,None]; F=grid_faces(nt,ny,True); m=Mesh(vtx(P,N,C_),F); a,b,d=P[F[:,0]],P[F[:,1]],P[F[:,2]]
        if (np.cross(b-a,d-a)*N[F[:,0]]).sum()<0: m.F=np.ascontiguousarray(F[:,::-1],np.uint32)
        # the hem turns in, and the inside is dark
        R=[(0.,1.,-0.),(-.010,.985,-.006),(-.022,.955,-.004),(-.024,.92,.02),(-.03,.60,.05),(-.03,.0,.06)]; r0=s.r(th,np.full(nt,y0)); yb=y0+wave*np.cos(s.n1*th+s.ph); V=[]; 
        for _,q,dy in R: V.append(np.c_[np.sin(th)*r0*q,yb+dy,.86*np.cos(th)*r0*q])
        V=np.stack(V,1).reshape(-1,3); F2=grid_faces(nt,len(R),True); n2=normals(V,F2)
        if n2[:,1].sum()>0: F2=F2[:,::-1]; n2=-n2
        cc=np.tile(np.array([col(hem) if hem is not None else c]*3+[c*dark]*3),(nt,1)); return merge([m,Mesh(vtx(V,n2,cc),F2)])
    def pad(s,th,y,w,h,c,height=.012,p=4.,nr=6,nt=36,off=.001,flat=.75):
        """a raised piece sewn on: pocket, flap, patch"""
        rho=np.linspace(0,1,nr); a=np.arange(nt)/nt*TAU; o=oval(w,h,p); O=np.array([o(q) for q in a]); r0=float(s.r(np.array(th),np.array(y))); T_=th+np.outer(rho,O[:,0]).ravel()/r0; Y_=y+np.outer(rho,O[:,1]).ravel(); H=np.minimum(1,np.sqrt(np.maximum(1-np.maximum(rho-flat,0)**2/(1-flat)**2,0)))*height; P,N=s.at(T_,Y_,off+np.repeat(H,nt)); i=np.arange(nt); j=(i+1)%nt; F=np.concatenate([np.stack([k*nt+i,k*nt+j,(k+1)*nt+j],1) for k in range(nr-1)]+[np.stack([k*nt+i,(k+1)*nt+j,(k+1)*nt+i],1) for k in range(nr-1)]); n=normals(P,F)
        if (n*N).sum()<0: F=F[:,::-1]; n=-n
        return Mesh(vtx(P,n,c),F)
    def band(s,ths,ys,w,t,c,off=.004,n=16,seg=8):
        q=bez(np.c_[ths,ys],n); P,N=s.at(q[:,0],q[:,1],off); return lock(P,w,t,N,seg,c)
    def stitches(s,ths,ys,c,step=.018,off=.0035,r=.0016):
        """little sewn dashes along a line"""
        q=bez(np.c_[ths,ys],80); P,N=s.at(q[:,0],q[:,1],off); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; out=[]
        for a in np.arange(step*.5,L[-1]-step*.6,step): A,B=[np.array([np.interp(x,L,P[:,k]) for k in range(3)]) for x in (a,a+step*.58)]; out.append(cap_().xf(align_y(A,B,r/.2)))
        m=merge(out); m.V[:,6:9]=col(c); return m
_c1=None
def cap_():
    global _c1
    if _c1 is None: _c1=lathe([(0,-.12),(.17,-.05),(.2,.1),(.2,.9),(.17,1.05),(0,1.12)],5)
    return _c1
def button(P,N,r,c):
    x,y,d=_frame(N); M=np.eye(4); M[:3,0]=x;M[:3,1]=d;M[:3,2]=np.cross(x,d); M[:3,3]=P; c=col(c)
    return merge([lathe([(0,-.1*r),(r*.96,-.1*r),(r,.10*r),(r*.90,.30*r),(r*.70,.24*r),(0,.20*r)],18,c).xf(M)]+[lathe([(0,0),(r*.14,0),(r*.12,.06*r),(0,.07*r)],7,c*.25).xf(M@T(math.cos(a)*r*.30,.20*r,math.sin(a)*r*.30)) for a in (.78,2.35,3.93,5.50)])
def collar(c,drop=.055,wide=.172,front=.20):
    """a turned-down collar with points"""
    n=44; th=np.linspace(front,TAU-front,n); f=np.minimum(th,TAU-th); k=np.exp(-((f-front)/.42)**2); y1=1.098-drop*k; r1=wide+.012*k; sec=[(np.full(n,.088),np.full(n,1.150)),(np.full(n,.098),np.full(n,1.183)),(np.full(n,.118),np.full(n,1.186)),((r1+.118)/2+.012,(y1+1.186)/2+.010),(r1+.006,y1+.004),(r1-.006,y1-.006),((r1+.10)/2,(y1+1.15)/2-.006)]
    V=np.stack([np.stack([np.sin(th)*r,y,.90*np.cos(th)*r],-1) for r,y in sec],1); m=len(sec); P=V.reshape(-1,3); F=np.concatenate([np.stack([i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m],1) for i in range(n-1) for j in [np.arange(m)]]+[np.stack([i*m+j,(i+1)*m+(j+1)%m,(i+1)*m+j],1) for i in range(n-1) for j in [np.arange(m)]]+[np.array([[0,j,j+1] for j in range(1,m-1)]),np.array([[(n-1)*m,(n-1)*m+j+1,(n-1)*m+j] for j in range(1,m-1)])]); N=normals(P,F); ctr=np.repeat(V.mean(1),m,0)
    if (N*(P-ctr)).sum()<0: F=F[:,::-1]; N=-N
    return Mesh(vtx(P,N,c),F)
def scarfm(c,g):
    """wound once round the neck, two tails with fringe"""
    c=col(c); P=[]; n=64; a=np.linspace(0,TAU,n)+math.pi
    for r0,y0,w,t,ph,q in ((.128,1.150,.052,.034,0.,1.),(.150,1.118,.044,.030,1.3,.93)): X=np.c_[np.sin(a)*(r0+.008*np.sin(2*a+ph)),y0+.016*np.cos(a+ph)+.008*np.sin(3*a+ph),.94*np.cos(a)*(r0+.008*np.sin(2*a+ph))]; P.append(lock(X,w,t,np.c_[np.sin(a)*.55,np.full(n,.84),np.cos(a)*.55][:, :]*[1,1,1],10,c*q))
    P.append(sphere(1,18,12,c*1.03).xf(T(.070,1.092,.168)@RZ(.4)@S(.044,.036,.026)))
    for x,y1,q,tw in ((.34,.80,.95,0),(.62,.86,.86,0)):
        X=bez(np.array([[.34,1.10],[x*.92,1.0],[x,.90],[x*1.02,y1]]),12); B,N=g.at(X[:,0],X[:,1],.020); m=lock(B,np.r_[.026,np.full(11,.041)],np.r_[.014,np.full(11,.0105)],N,8,c*q); P.append(m); 
        for k in range(6): o=(k-2.5)*.0135; r=float(g.r(np.array(x),np.array(y1))); e,ne=g.at(np.array([x+o/r]*3),np.array([y1+.004,y1-.022,y1-.050-.006*(k%2)]),.020); P.append(lock(e,np.array([.0058,.0062,.0040]),np.array([.0052,.0056,.0036]),ne,5,c*(q*(1.05 if k%2 else .9))))
    return merge(P)
def torso(style,c,c2,scarf=None,trim=None,buttons=True,apron=None,skin=None):
    """-> [(mesh, material)]"""
    c=col(c); c2=col(c2); tr=col(trim) if trim is not None else c*.62; P=[]; B=[]; W=[]; st=mixc(c*1.9+.03,c,.35)
    if style=='coat':
        g=Garment('coat',.050,5,9,.86,.6); P.append(g.shell(c,tr,.030,wave=.004)); P.append(g.band([.13,.13,.15,.17],[1.10,.85,.62,.366],.012,.0045,c*.72,.003,24)); P.append(g.band([.06,.06,.075,.085],[1.12,.85,.62,.366],.020,.006,c*1.02,.004,24)); P.append(g.stitches([.005,.005,.01,.01],[1.06,.85,.62,.40],st)); P.append(g.stitches(np.linspace(-math.pi,math.pi,13),np.full(13,.402),st,.020))
        for s in (-1,1): P+=[g.pad(s*.70,.625,.050,.052,c*.97,.009),g.pad(s*.70,.672,.055,.018,tr,.014,5.),g.stitches([s*.70-.17,s*.70+.17],[.578,.578],st,.013,.011)]; q,n=g.at(np.array(s*.70),np.array(.668),.013); B.append(button(q,n,.0085,'#f6e3b4'))
        if buttons:
            for y in (1.00,.885,.77,.655,.54): q,n=g.at(np.array(.07),np.array(y),.010); B.append(button(q,n,.0185,'#ffe3a4'))
        for k in (0.,): q=np.linspace(math.pi-.62,math.pi+.62,9); P.append(g.band(q,np.full(9,.80),.017,.006,tr,.005,14)); [B.append(button(*g.at(np.array(math.pi+s*.52),np.array(.80),.010),.012,'#f6e3b4')) for s in (-1,1)]
    elif style=='dress':
        g=Garment('dress',.075,9,15,.76,.3,.2); P.append(g.shell(c,tr,.045,nt=120,wave=.006)); P.append(g.band(np.linspace(0,TAU,25)+math.pi,np.full(25,.765),.018,.007,tr,.002,40)); P.append(g.stitches(np.linspace(-math.pi,math.pi,13),np.full(13,.262),st,.020))
        if buttons:
            for y in (1.03,.95,.87): q,n=g.at(np.array(0.),np.array(y),.004); B.append(button(q,n,.0125,'#f7ecd8'))
    elif style=='robe':
        g=Garment('robe',.070,7,12,.98,.9,.2); P.append(g.shell(c,tr,.040,nt=120,wave=.006)); P.append(g.band(np.linspace(0,TAU,25)+math.pi,.80+.006*np.cos(np.linspace(0,TAU,25)*2),.030,.010,tr,.002,44)); P.append(g.band([.20,.22,.25],[.80,.66,.50],np.linspace(.024,.030,16),.007,tr*.92,.012)); P.append(g.band([.08,.12,.20],[.79,.68,.56],np.linspace(.024,.028,16),.007,tr*1.05,.014)); P.append(g.band([-.55,-.30,-.02,.16],[1.13,1.06,.94,.82],.016,.006,tr,.003)); P.append(g.band([.55,.30,.05],[1.13,1.06,.965],.016,.006,tr,.003))
    else:
        g=Garment('shirt',.030,6,11,.80,.2,.2); g0=Garment('shirt',0.); P.append(g.shell(c,None,y0=.545,wave=.003)); q=lathe([(0,.44),(.10,.445),(.165,.475),(.190,.54),(.185,.60),(0,.61)],30,c2).xf(S(1,1,.86)); P.append(q); W.append(g.band(np.linspace(0,TAU,25)+math.pi,np.full(25,.560),.018,.007,c*.86,.001,40)); W.append(lathe([(.086,1.150),(.110,1.140),(.120,1.158),(.108,1.180),(.088,1.176)],28,c*.88).xf(S(1,1,.95))); P.append(g.stitches(np.linspace(-math.pi,math.pi,13),np.full(13,.588),st,.018))
    if apron is not None:
        a=col(apron); q=np.linspace(-.95,.95,17); y=np.linspace(max(g.lo+.05,.24),.76,14); A,Y=np.meshgrid(q,y,indexing='ij'); A=A*(.72+.28*np.clip((.76-Y)/.3,0,1)); X,N=g.at(A.ravel(),Y.ravel(),.010); F=grid_faces(17,14); n=normals(X,F); F,n=(F[:,::-1],-n) if (n*N).sum()<0 else (F,n); P.append(Mesh(vtx(X,n,a),F)); P.append(g.band(np.linspace(0,TAU,25)+math.pi,np.full(25,.765),.016,.006,a*.92,.010,40)); P.append(g.pad(0.,.93,.085,.105,a,.006,5.,off=.004))
    if scarf is not None: W.append(scarfm(scarf,g))
    elif style=='coat': P.append(collar(c*.94))
    elif style=='dress': P.append(collar('#fbf3e6',.03,.150,.12))
    out=[(merge(P),CLOTH)]
    if W: out.append((merge(W),WOOL))
    if B: out.append((merge(B),LEATHER))
    return out
# ------------------------------------------------------------------ sleeves and trouser legs: unit length along +y, .2 = the joint's radius
def limb(r0,r1,L,kind='up',cuff=None,slim=False):
    """kind: up (shoulder to elbow), lo (elbow to cuff, open end for the hand), leg, shin"""
    q=r1/r0; a=np.linspace(-math.pi/2,0,8); u=np.linspace(0,1,40); r=.2*(1+(q-1)*u); w=np.zeros(40)
    if kind in('up','leg'): w=.030*np.exp(-((u-.82)/.13)**2)*np.cos((u-.82)*40)
    else: w=.030*np.exp(-((u-.15)/.12)**2)*np.cos((u-.15)*40)+(.030*np.exp(-((u-.90)/.08)**2)*np.cos((u-.9)*52) if kind=='shin' else 0)
    r=r*(1+w); base=[(max(math.cos(t)*.2,0),math.sin(t)*r0/L) for t in a[:-1]]; one=np.ones(3); cu=one if cuff is None else np.asarray(cuff,float); cols=[one]*len(base)
    if kind in('up','leg'): b=np.linspace(0,math.pi/2,8); pr=base+list(zip(r,u))+[(max(math.cos(t)*.2*q,0),1+math.sin(t)*r1/L) for t in b[1:]]; cols+=[one]*(40+7)
    else:
        e=.80 if kind=='lo' else .955; k=u<=e-.17; b=.2*q*(1.13 if kind=='lo' else 1.06); pr=base+list(zip(r[k],u[k]))+[(b*.98,e-.165),(b*1.04,e-.150),(b*1.05,e-.02),(b*1.01,e),(b*.90,e+.006),(b*.80,e-.01),(b*.70,e-.06),(0,e-.07)]; cols+=[one]*int(k.sum())+[cu]*4+[cu*.6]+[one*.25]*3
    if kind=='wide': a_=[(max(math.cos(t)*.2,0),math.sin(t)*r0/L) for t in np.linspace(-math.pi/2,0,8)[:-1]]; u=np.linspace(0,.84,26); pr=a_+[(.2*(1+.52*x**1.6)*(1+.03*math.cos(x*30)),x) for x in u]+[(.305,.850),(.300,.868),(.262,.872),(.240,.84),(.17,.70),(0,.62)]; cols=[one]*(7+22)+[cu]*6+[one*.45,one*.25,one*.2,one*.2]
    m=lathe(pr,20,cols=cols); n=normals(m.V[:,:3].astype(float),m.F); m.V[:,3:6]=np.where((n*m.V[:,3:6]).sum(1,keepdims=True)<0,-n,n); return m
# ------------------------------------------------------------------ hands: a right hand, fingers along +y, palm facing +z, thumb towards +x, palm centre at the origin
GRIPS=dict(relax=([.30,.42,.34],[.36,.46,.38],.05,(.55,.35)),open=([.06,.10,.08],[.10,.10,.08],.17,(.75,.10)),grip=([1.15,1.35,.75],[1.15,1.35,.8],.0,(.42,1.0)),cup=([.34,.36,.30],[.40,.40,.34],.02,(.36,.42)),point=([.05,.08,.05],[1.25,1.4,.8],.0,(.40,.9)),lay=([.12,.18,.14],[.14,.18,.14],.06,(.62,.12)))   # lay: flat on a back, a shoulder or a table
PEN=(np.array([.042,.056,.044]),np.array([-.10,.62,.78]))   # 'write': where the thumb and first finger pinch a pen (before size), and the way its tip points
GRIPS['write']=([.6,.6,.3],[1.0,1.25,.8],.0,(.42,1.0)); GRIPS['book']=([.10,.16,.12],[.12,.16,.12],.03,(.42,1.0)); GRIPS['pray']=([.03,.03,.02],[.03,.03,.02],.0,(.16,.06))   # book: something flat lies on palm and fingers, up to .03 thick, and the thumb holds it from above; pray: palms together
def _finger(a,b,L,out):
    """the joints of a finger from a to its tip b, bent evenly and bulging towards out"""
    a,b,h=np.asarray(a,float),np.asarray(b,float),np.asarray(out,float); D=np.linalg.norm(b-a); u=(b-a)/D; h=h-u*(h@u); h/=np.linalg.norm(h); lo,hi=0.,2.
    def pts(q): an=-q*np.arange(len(L)); return np.r_[[[0.,0.]],np.cumsum(np.c_[np.cos(an),np.sin(an)]*np.asarray(L)[:,None],0)]
    for _ in range(30): q=(lo+hi)/2; lo,hi=(q,hi) if np.linalg.norm(pts(q)[-1])>D else (lo,q)
    p=pts(lo); e=p[-1]/np.linalg.norm(p[-1]); return [a+u*(x*e[0]+y*e[1])+h*(y*e[0]-x*e[1]) for x,y in p]
def hand(kind='relax',size=1.12):
    c1,c2,sp,(ta,tb)=GRIPS[kind]; seg_=[]; X=[.0315,.0108,-.0108,-.0310]; Lk=[1.,1.08,1.02,.82]
    for i in range(4):
        cu=c1 if i==0 else c2; p=np.array([X[i],.036-.004*(i in(0,3)),0.]); az=sp*(1.5-i)*.62; an=.10; rr=.0142-.0011*(i==3)
        for L,b,k in zip((.030,.024,.018),cu,(1.,.94,.86)): an+=b; q=p+np.array([math.sin(az)*math.cos(an),math.cos(az)*math.cos(an),math.sin(an)])*L*Lk[i]; seg_.append((p,q,rr*k,rr*k*.95)); p=q
    p=np.array([.026,-.022,.006]); d=np.array([math.sin(ta),math.cos(ta),0.]); th=[]
    for L,b,r0,r1 in ((.034,.25*tb,.0185,.0165),(.028,.45*tb+.2,.0165,.0150),(.018,.35*tb,.0150,.0128)): d=d+np.array([-.35*b,0,.95*b]); d/=np.linalg.norm(d); q=p+d*L; th.append((p,q,r0,r1)); p=q
    if kind=='write':   # first finger on the pen, thumb against its side, second finger under it, the others tucked in
        P,ax=PEN; e1=np.array([1.,0,0])-ax*ax[0]; e1/=np.linalg.norm(e1); e2=np.cross(ax,e1); ad=lambda q,Lf,b,out,rr,k: [(x,y,r*k,r*k*.95) for x,y,r in zip(q[:-1],q[1:],(rr,rr*.94,rr*.86))]
        J=lambda b,o,L,out: _finger(b,o,L,out); i_=J((X[0],.036,0),P+ax*.006+.0178*(-.72*e1+.69*e2),(.031,.025,.019),(0,.6,-.8)); m_=J((X[1],.036,0),P+ax*.012+.0176*(-.62*e1-.78*e2),(.033,.026,.019),(0,.7,-.7)); t_=J((.026,-.022,.006),P-ax*.004+.0186*(.93*e1-.36*e2),(.036,.030,.021),(1.,-.2,0.))
        seg_=ad(i_,0,0,0,.0142,1.)+ad(m_,0,0,0,.0142,1.)+seg_[6:]; th=[(a,b,r0,r1) for a,b,r0,r1 in zip(t_[:-1],t_[1:],(.0185,.0165,.0148),(.0165,.0148,.0128))]
    if kind=='book': q=np.array([(.026,-.022,.006),(.041,-.016,.038),(.036,.010,.061),(.028,.034,.061)]); th=[(a,b,r0,r1) for a,b,r0,r1 in zip(q[:-1],q[1:],(.0185,.0165,.0150),(.0165,.0150,.0128))]
    def f(P):
        P=P/size; d=box_(P,(0,.002,0),(.0415,.040,.0165),.0160); d=smin(d,ell(P,(.022,-.018,.010),(.024,.028,.016)),.018); d=smin(d,cone(P,(0,-.038,0),(0,-.068,0),.0285,.0275),.022); g=None
        for a,b,r0,r1 in seg_: e=cone(P,a,b,r0,r1); g=e if g is None else smin(g,e,.0045)
        d=smin(d,g,.012); t=None
        for a,b,r0,r1 in th: e=cone(P,a,b,r0,r1); t=e if t is None else smin(t,e,.006)
        return smin(d,t,.014)*size
    return sculpt(f,(-.10,-.13,-.06),(.12,.16,.13),.0052)
# ------------------------------------------------------------------ shoes: ankle at the origin, toes +z, ground at y=-.077
def shoe(lace=True):
    up=lambda P:smax(smax(smin(smin(ell(P,(0,-.030,.092),(.066,.046,.074)),ell(P,(0,-.026,-.012),(.058,.054,.060)),.05),cone(P,(0,-.02,.0),(0,.040,-.008),.060,.056),.045),P[:,1]-.036,.010),-.060-P[:,1],.008)
    so=lambda P:smax(np.minimum(np.minimum(ell(P*[1,.0001,1],(0,0,.096),(.073,1,.080)),ell(P*[1,.0001,1],(0,0,-.012),(.064,1,.068))),box_(P,(0,-.066,.04),(.060,.2,.06),.02)),np.abs(P[:,1]+.0665)-.0105,.008)
    a=sculpt(up,(-.10,-.09,-.10),(.10,.06,.20),.0062); V=a.V; k=np.clip((V[:,2]-.110)/.008,0,1)[:,None]; V[:,6:9]=1-.16*k; b=sculpt(so,(-.10,-.09,-.10),(.10,-.04,.20),.0062,(.34,.30,.29)); P=[a,b,tube(np.c_[np.sin(np.linspace(0,TAU,25))*.057,np.full(25,.036),np.cos(np.linspace(0,TAU,25))*.057-.008],.0085,7,(.80,.78,.76))]
    if lace: P+=[tube(bez([(-.026,.012+.0-.011*i,.058+.013*i),(0,.022-.011*i,.066+.013*i),(.026,.012-.011*i,.058+.013*i)],7),.0042,5,(1.5,1.4,1.25)) for i in range(3)]
    return merge(P)
# ------------------------------------------------------------------ hats
def pompom(c,r=.22,seed=2):
    R=np.random.RandomState(seed); P=[]
    for i in range(110): y=1-2*(i+.5)/110; a=i*2.399963; q=math.sqrt(1-y*y); d=np.array([math.cos(a)*q,y,math.sin(a)*q]); d=d+R.normal(0,.10,3); d/=np.linalg.norm(d); P.append(lock(np.array([d*r*.35,d*r*.80,d*r*R.uniform(.95,1.18)]),np.array([.05,.062,.022])*r/.22,np.array([.05,.062,.022])*r/.22,_frame(d)[0],5,col(c)*R.uniform(.88,1.08)))
    return merge(P)
def hat(kind,c):
    c=col(c)
    if kind=='beanie':
        a=np.linspace(0,math.pi/2,15); dome_=lathe([(1.135*math.cos(q)**.80,1.13*math.sin(q)) for q in a[:-1]]+[(0,1.135)],44,c); return [(merge([dome_,lathe([(1.08,-.20),(1.20,-.195),(1.245,-.13),(1.25,.04),(1.215,.105),(1.12,.10)],44,c*.80)]).xf(T(0,.16,-.04)@RX(-.20)),mat(flags=KNIT,rim=.55,wrap=.38,namp=.9,nscale=8.5,nbump=.9)),(pompom('#fff1dc',.24).xf(T(0,1.30,-.31)),FELT)]
    if kind=='cap':
        f=lambda P:smax(ell(P,(0,.30,-.06),(1.17,.70,1.17)),.16-P[:,1]*1.-P[:,2]*.10,.10); b=lambda P:smax(np.abs(ell(P,(0,.10,.62),(.82,.62,.78)))-.035,.30-P[:,1]*1.-(.80-P[:,2])*.10,.04); m=sculpt(f,(-1.35,-.1,-1.4),(1.35,1.15,1.3),.045,c); q=sculpt(lambda P:ell(P,(0,.24,.96),(.74,.085,.50),RX(.16)[:3,:3]),(-.95,-.05,.3),(.95,.6,1.7),.035,c*.86); return [(merge([m,q,sphere(1,14,9,c*.8).xf(T(0,1.0,-.06)@S(.075,.05,.075))]+[tube(np.c_[np.sin(t)*np.cos(np.linspace(.12,1.55,12))*1.165,.30+.705*np.sin(np.linspace(.12,1.55,12)),-.06+np.cos(t)*np.cos(np.linspace(.12,1.55,12))*1.165],.012,5,c*.62) for t in np.arange(8)/8*TAU]).xf(RX(-.06)),mat(flags=WEAVE,rim=.5,wrap=.36,namp=1.2,nscale=9,nbump=1.))]
    if kind=='tophat': return [(lathe([(0,-.02),(1.05,-.03),(1.48,.02),(1.56,.10),(1.53,.13),(1.42,.09),(.96,.075),(.895,.12),(.875,.5),(.90,1.2),(.955,1.58),(.935,1.63),(.86,1.60),(0,1.57)],44,c).xf(T(0,.62,-.06)@RX(-.08)),mat(rim=.8,wrap=.25,spec=.25,gloss=18,namp=.12,nscale=20)),(lathe([(.90,.10),(.915,.14),(.905,.42),(.88,.44)],44,'#8a2f3a').xf(T(0,.62,-.06)@RX(-.08)),CLOTH)]
    return None

def headband(sk,c):
    a=np.linspace(0,TAU,49)+math.pi; el=.40+.06*np.cos(a); D=dirv(a,el); R=sk.r(D)+.135; X=D*R[:,None]; q=dirv(np.array(math.pi),np.array(.34)); b=q*(float(sk.r([q])[0])+.17); c=col(c)
    return merge([lock(X,.075,.030,D,8,c),sphere(1,14,10,c*.95).xf(T(b)@S(.075,.07,.06))]+[lock(bez([b,b+np.array([s*.10,-.16,-.07]),b+np.array([s*.16,-.42,-.04])],8),np.linspace(.035,.062,8),.014,(0,0,-1),6,c*.92) for s in (-1,1)])
def moustache(sk,c):
    H=Hair(sk,c,9); combed(H,sk,.36,.140,.040,1.); return H.mesh()
CLOSE=('braids','bob','long','bun','pony')   # hair that covers the ears
def headset(skin,h,hc,ht,htc,kind,bd=None,glasses=False,look=None,hood=None):
    """everything on one neck, for one expression -> [(mesh, material)]"""
    L=look or {}; ears=h not in CLOSE and ht!='hood'; sk=Skull(L,ears); K=(skin,ears,tuple(sorted((k,str(v)) for k,v in L.items()))); out=[(built(('skin',)+K,lambda:skinmesh(sk,skin)),SKM)]
    def fm(): P,G=face(sk,kind,skin,hc or bd); return (merge(P),merge(G)) if G else (merge(P),)
    f=built(('face',kind,hc or bd)+K,fm); out.append((f[0],SKM)); 
    if len(f)>1: out.append((f[1],EYEM))
    if h and ht!='hood': st='under' if ht in('beanie','tophat','cap') else h; out.append((built(('hair',st,hc)+K,lambda:hair(sk,st,hc)),HAIRM))
    if bd: out.append((built(('beard',bd)+K,lambda:beard(sk,bd,L.get('beard',1.))),HAIRM))
    elif L.get('moustache'): out.append((built(('mous',hc)+K,lambda:moustache(sk,hc)),HAIRM))
    if glasses: out.append((built(('specs',)+K,lambda:spectacles(sk)),LEATHER))
    if ht=='band': out.append((built(('band',htc)+K,lambda:headband(sk,htc)),CLOTH))
    elif ht in('beanie','cap','tophat'): q=hat(ht,htc); m=built(('hat',ht,htc),lambda:tuple(m for m,_ in q)); out+=[(a,b[1]) for a,b in zip(m,q)]
    elif ht: out.append((built(('hood',ht,htc),lambda:hood(ht,htc),hood.__code__.co_filename),CLOTH if ht=='hood' else FELT))
    return out
def bodyset(style,c,c2,scarf,trim,buttons,apron):
    k=('body',style,c,c2,scarf,trim,buttons,apron); mats=[CLOTH]+([WOOL] if (scarf is not None or style not in('coat','dress','robe')) else [])+([LEATHER] if style in('coat','dress') and (buttons or style=='coat') else []); ms=built(k,lambda:tuple(m for m,_ in torso(style,c,c2,scarf,trim,buttons,apron))); assert len(ms)==len(mats),(k,len(ms)); return list(zip(ms,mats))
_mir={}
def handm(kind,sd):
    """sd 1 = their left hand"""
    m=built(('hand',kind),lambda:hand(kind))
    if sd<0: return m
    if kind not in _mir: V=m.V.copy(); V[:,0]*=-1; V[:,3]*=-1; _mir[kind]=Mesh(V,m.F[:,::-1].copy())
    return _mir[kind]
def shoem(): return built(('shoe',),shoe)
_lm={}
def limbm(r0,r1,L,kind,cuff=None):
    k=(round(r0,4),round(r1,4),round(L,4),kind,None if cuff is None else tuple(np.round(cuff,3)))
    if k not in _lm: _lm[k]=limb(r0,r1,L,kind,cuff)
    return _lm[k]
