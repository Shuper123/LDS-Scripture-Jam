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
SK=['#f6cfae','#e8b48c','#c98d62','#9a6442','#6e452e']
def _cut(m,fn):
    c=m.V[m.F,:3].mean(1); k=fn(c); return Mesh(m.V,m.F[k])
def _open(m,f,w=.07):
    """sink vertices inside the opening under the skin for a clean edge (f>0 = open)"""
    V=m.V; q=f(V[:,:3]); k=np.clip((q+w)/(2*w),0,1); k=k*k*(3-2*k); V[:,:3]*=(1-.20*k)[:,None]; keep=~((q[m.F]>w*1.5).all(1)); return Mesh(V,m.F[keep])
def hair(style,c):
    c=col(c); c2=c*1.35; P=[]
    capm=lambda y0,s,tilt,dz=0.: sphere(1,30,16,c,y0=y0).xf(T(0,.02,dz)@RX(tilt)@S(*s))
    if style=='under':
        P.append(_open(sphere(1,48,30,c,y0=-.55).xf(T(0,.02,-.02)@S(1.07,1.03,1.07)),lambda p:np.maximum(p[:,2]-.08,p[:,1]-.52)))
    elif style in('short','boy','man'):
        P.append(capm(-.02,(1.07,1.09,1.09),-.36)); k=1 if style!='man' else -1
        for x,y,z,sx,sy,sz,r,q in [(-.10*k,.80,.52,.74,.30,.44,.10*k,c),(.40*k,.70,.56,.44,.25,.34,-.42*k,c2),(-.60*k,.62,.46,.34,.24,.34,.62*k,c)]: P.append(sphere(1,32,20,q).xf(T(x,y,z)@RZ(r)@S(sx,sy,sz)))
        for x in (-1,1): P.append(sphere(1,20,13,c).xf(T(x*.90,.06,.18)@S(.13,.26,.2)))
    elif style=='curly':
        P.append(capm(.0,(1.06,1.07,1.07),-.4)); r=np.random.RandomState(3)
        for i in range(46):
            th=r.uniform(0,TAU); y=r.uniform(.05,1); q=math.sqrt(1-y*y); p=np.array([math.cos(th)*q,y,math.sin(th)*q]); 
            if p[2]>.45 and p[1]<.52: continue
            P.append(sphere(1,18,12,c if i%3 else c2).xf(T(p*1.04)@S(r.uniform(.2,.29))))
    else:
        hood=_open(sphere(1,56,34,c,y0=-.66).xf(T(0,.02,-.03)@RX(-.06)@S(1.10,1.08,1.10)),lambda p:np.minimum((p[:,2]-.27)*1.0,(.34+.16*np.cos(p[:,0]*2.2)-p[:,1]))); P.append(hood)
        for x,s in ((-.36,1),(.36,-1)): P.append(sphere(1,36,22,c2 if s>0 else c).xf(T(x,.66,.68)@RZ(s*.45)@S(.46,.24,.30)))
        if style=='bun': P.append(sphere(1,32,20,c2).xf(T(0,.98,-.42)@S(.42,.38,.42)))
        if style=='pony': P+= [sphere(1,22,14,c).xf(T(0,.55,-1.08)@S(.24)),sphere(1,28,18,c2).xf(T(0,.02,-1.28)@RX(.25)@S(.27,.62,.25))]
        if style=='braids':
            for s in (-1,1):
                for k in range(5): P.append(sphere(1,26,17,c if k%2 else c2).xf(T(s*(.92+.04*k),-.28-.27*k,.10+.05*k)@S(.20-.012*k,.185,.19-.012*k)))
                P.append(sphere(1,20,12,'#e2543e').xf(T(s*1.1,-1.48,.32)@S(.13,.07,.13)))
        if style=='long': P.append(sphere(1,34,22,c).xf(T(0,-.42,-.50)@S(.92,1.05,.52)))
        if style=='bob':
            for s in (-1,1): P.append(sphere(1,28,18,c2 if s>0 else c).xf(T(s*.86,-.22,.02)@S(.32,.52,.50)))
            P.append(sphere(1,34,22,c).xf(T(0,-.22,-.45)@S(.92,.62,.60)))
    return merge(P)
def hat(kind,c):
    c=col(c)
    if kind=='beanie': return merge([sphere(1,28,14,c,y0=.02).xf(T(0,.16,-.04)@RX(-.22)@S(1.14,1.12,1.14)),lathe([(1.10,-.16),(1.22,-.12),(1.24,.06),(1.12,.12)],28,c*.72).xf(T(0,.18,-.04)@RX(-.22)),sphere(1,14,10,'#fff4e0').xf(T(0,1.36,-.32)@S(.24))])
    if kind=='tophat': return merge([lathe([(0,0),(1.45,-.02),(1.5,.04),(1.45,.09),(.88,.10),(.84,.2),(.9,1.5),(.86,1.56),(0,1.57)],30,c),lathe([(.885,.12),(.89,.40)],30,'#8a2f3a')]).__class__ and merge([lathe([(0,0),(1.45,-.02),(1.5,.04),(1.45,.09),(.88,.10),(.84,.2),(.9,1.5),(.86,1.56),(0,1.57)],30,c),lathe([(.885,.12),(.875,.2),(.888,.42)],30,'#8a2f3a')]).xf(T(0,.62,-.06)@RX(-.08))
    if kind=='cap': return merge([sphere(1,26,12,c,y0=.0).xf(T(0,.2,-.04)@RX(-.15)@S(1.12,.95,1.12)),sphere(1,18,8,c*.8).xf(T(0,.30,.92)@RX(.12)@S(.72,.07,.55))])
    if kind=='hood':
        m=_open(sphere(1,60,40,c,y0=-.86).xf(T(0,.02,-.10)@RX(-.05)@S(1.20,1.22,1.2)),lambda p:np.minimum(np.minimum(p[:,2]-.30,.80-p[:,1]),.86-np.abs(p[:,0]))); V=m.V; d=V[:,:3]/np.linalg.norm(V[:,:3],axis=1,keepdims=True); w=np.exp(-((d-nrm((0,.62,-.78)))**2).sum(1)/.30); V[:,1]+=.30*w; V[:,2]-=.46*w; f=np.clip(1-np.abs(V[:,2]-.28)/.22,0,1)*(V[:,1]>-.7); V[:,6:9]*=(1-.35*f)[:,None]
        from world import _renorm
        n0=V[:,3:6].copy(); _renorm(m); sg=np.sign((V[:,3:6]*n0).sum(1)+1e-9)[:,None]; V[:,3:6]*=sg; return merge([m,lathe([(.62,-.80),(1.02,-.96),(1.22,-1.16),(1.18,-1.26),(.9,-1.2)][::-1],30,c*.85).xf(T(0,.0,-.12))])
    if kind=='band': return lathe([(1.07,-.08),(1.10,0),(1.07,.08)],28,c).xf(T(0,.40,-.02)@RX(-.18))
    if kind=='straw': return lathe([(1.75,-.06),(1.8,0),(1.75,.03),(1.02,.10),(.92,.5),(.7,.72),(0,.76)],30,c).xf(T(0,.48,-.04)@RX(-.12))
def arc(r,a0,a1,w,c,n=9): a=np.linspace(a0,a1,n); return tube(np.c_[np.cos(a)*r,np.sin(a)*r,np.zeros(n)],w*np.sin(np.linspace(.25,math.pi-.25,n))**.5,6,c)
def face(kind,skin):
    """features on unit head, +z forward"""
    P=[]; dk='#2a1a22'
    def on(x,y,m,k=1.0): # place at face direction (az,el)
        az,el=x,y; d=np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)]); return m.xf(T(d*k)@RY(az)@RX(-el))
    for s in (-1,1):
        if kind in('open','smile','sad','wow'):
            P.append(on(s*.36,-.04,sphere(1,24,16,dk).xf(S(.088,.125,.05)),.985)); P.append(on(s*.36+.03,.015,sphere(1,14,9,'#ffffff',em=.15).xf(S(.030,.034,.02)),1.028))
        elif kind=='closed': P.append(on(s*.36,-.03,arc(.12,math.pi*1.12,math.pi*1.88,.024,dk),1.005))
        elif kind=='happy': P.append(on(s*.36,-.09,arc(.12,math.pi*.12,math.pi*.88,.026,dk),1.005))
        br=.30 if kind!='sad' else .28; P.append(on(s*.37,br,rbox(.2,.035,.03,.014,dk).xf(RZ(s*(-.12 if kind!='sad' else .34)*(-1 if kind=='sad' else 1)*(1))),.995))
    if kind in('open','smile','closed'): P.append(on(0,-.30,arc(.13,math.pi*1.15,math.pi*1.85,.020,'#7a3038'),1.0))
    elif kind=='happy': P.append(on(0,-.31,sphere(1,24,14,'#8a2f3a').xf(S(.14,.085,.04)),.975))
    elif kind=='sad': P.append(on(0,-.40,arc(.11,math.pi*.2,math.pi*.8,.020,'#7a3038'),1.0))
    elif kind=='wow': P.append(on(0,-.34,sphere(1,20,12,'#8a2f3a').xf(S(.06,.08,.03)),.985))
    P.append(on(0,-.13,sphere(1,22,14,col(skin)*1.02).xf(S(.085,.075,.08)),1.0)); return P
def headm(skin,h,hc,ht,htc,f,beard=None,glasses=False):
    m=sphere(1,56,38,skin); V=m.V; d=V[:,:3]
    for s in (-1,1):
        q=np.array([s*.56,-.22,.80]); q/=np.linalg.norm(q); w=np.exp(-((d-q)**2).sum(1)/.035)[:,None]; V[:,6:9]=V[:,6:9]*(1-.55*w)+col('#e8705e')*.55*w
    P=[m.xf(S(1,.96,.97))]+face(f,skin)
    if h not in ('braids','bob','long','bun','pony') and ht!='hood':
        ex=1.045 if ht in('beanie','tophat','cap') and h else .98
        for s in (-1,1): P.append(sphere(1,20,13,col(skin)*.96).xf(T(s*ex,-.08,.0)@S(.12,.18,.13)))
    if h: P.append(hair('under' if ht in('beanie','tophat','cap') and h in('short','man','boy') else h,hc))
    if ht: q=hat(ht,htc); P.append(q.xf(T(0,0,-.028)@S(1.026,1,1.034)) if ht=='band' and h in('braids','bob','long','bun','pony') else q)
    if beard: 
        for x,y,z,s in [(0,-.72,.55,.46),(-.36,-.58,.56,.34),(.36,-.58,.56,.34),(0,-1.0,.42,.36),(-.58,-.36,.42,.26),(.58,-.36,.42,.26)]: P.append(sphere(1,26,17,beard).xf(T(x,y,z)@S(s,s*.95,s*.75)))
    if glasses:
        for s in (-1,1): az=s*.36; d_=np.array([math.sin(az),-.03,math.cos(az)]); P.append(tube(np.c_[ring(22,.20),np.zeros(22)][list(range(22))+[0]],.022,6,'#5a4030').xf(T(d_*1.07)@RY(az)))
        P.append(rbox(.2,.03,.03,.012,'#5a4030').xf(T(0,-.0,1.08)))
    return merge(P)
def torsom(style,c,c2,scarf=None,trim=None,buttons=True,apron=None):
    c=col(c);c2=col(c2); tr=col(trim) if trim is not None else c*.62
    if style=='coat': pr=[(0,.36),(.235,.355),(.285,.36),(.278,.40),(.262,.50),(.232,.68),(.212,.84),(.208,.96),(.19,1.06),(.135,1.135),(.075,1.165),(0,1.17)]; cs=[tr,tr,tr,c,c,c,c,c,c,c,c,c]
    elif style=='dress': pr=[(0,.20),(.28,.195),(.325,.20),(.315,.25),(.28,.42),(.225,.62),(.185,.76),(.20,.92),(.185,1.05),(.13,1.13),(.075,1.165),(0,1.17)]; cs=[tr,tr,tr,c,c,c,c,c,c,c,c,c]
    elif style=='robe': pr=[(0,.04),(.27,.035),(.31,.04),(.30,.09),(.27,.35),(.235,.62),(.205,.80),(.21,.94),(.19,1.05),(.13,1.135),(.075,1.165),(0,1.17)]; cs=[tr,tr,tr,c,c,c,c,c,c,c,c,c]
    else: pr=[(0,.50),(.16,.495),(.205,.52),(.212,.60),(.205,.76),(.212,.92),(.195,1.05),(.135,1.135),(.075,1.165),(0,1.17)]; cs=[c2,c2,c2,c,c,c,c,c,c,c]
    P=[lathe(pr,32,cols=cs).xf(S(1,1,.86))]
    if buttons and style in('coat',): P+=[sphere(1,10,7,'#ffe9b0').xf(T(0.0,y,z)@S(.020,.020,.012)) for y,z in ((.98,.180),(.84,.186),(.70,.203))]
    if buttons and style=='coat': P.append(tube(np.array([[0,1.1,.135],[0,.98,.176],[0,.84,.182],[0,.70,.199],[0,.55,.222],[0,.38,.243]]),.006,5,c*.6))
    if apron: P.append(_cut(lathe([(a*1.015,b) for a,b in pr[3:-3]],32,apron).xf(S(1,1,.87)),lambda p:(p[:,2]>.05)))
    if scarf: s=col(scarf); P+=[lathe([(.10,1.10),(.168,1.115),(.185,1.16),(.16,1.205),(.10,1.21)],26,s).xf(S(1,1,.95)),rbox(.085,.30,.04,.018,s*.9).xf(T(.085,1.00,.185)@RX(-.10)@RZ(.08))]
    return merge(P)
def ik(a,b,l1,l2,pole):
    a=np.asarray(a,float);b=np.asarray(b,float);d=b-a;L=np.linalg.norm(d);L2=min(max(L,abs(l1-l2)+1e-4),(l1+l2)*.9995);u=d/max(L,1e-6);b=a+u*L2;p=np.asarray(pole,float);p=p-u*(p@u);n=np.linalg.norm(p);p=p/n if n>1e-6 else np.array([0,0,1.]);x=(l1*l1-l2*l2+L2*L2)/(2*L2);h=math.sqrt(max(l1*l1-x*x,0));return a+u*x+p*h,b
CL=mat(rim=.5,wrap=.35,namp=.22,nscale=34,nbump=.05); SKM=mat(rim=.45,wrap=.45,spec=.12,gloss=18)
_MC={}
PROF=dict(coat=([.35,.36,.40,.50,.68,.84,.96,1.06,1.135,1.17],[.285,.285,.278,.262,.232,.212,.208,.19,.135,.06]),
 dress=([.19,.20,.25,.42,.62,.76,.92,1.05,1.13,1.17],[.325,.325,.315,.28,.225,.185,.20,.185,.13,.06]),
 robe=([.03,.04,.09,.35,.62,.80,.94,1.05,1.135,1.17],[.31,.31,.30,.27,.235,.205,.21,.19,.135,.06]),
 shirt=([.49,.52,.60,.76,.92,1.05,1.135,1.17],[.205,.205,.212,.205,.212,.195,.135,.06]))
HATR=dict(beanie=1.25,cap=1.17,hood=1.26,tophat=1.15,band=1.13,straw=1.12); HAIRR=dict(curly=1.28,bob=1.14,long=1.16,braids=1.13,bun=1.12,pony=1.12,short=1.12,man=1.12,boy=1.12)
def _prof(ys,rs,y):
    if y<=ys[0]: return rs[0] if y>ys[0]-.05 else 0.
    if y>=ys[-1]: return 0.
    for i in range(1,len(ys)):
        if y<ys[i]: u=(y-ys[i-1])/(ys[i]-ys[i-1]); return rs[i-1]+(rs[i]-rs[i-1])*u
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
class _Many:
    def __init__(s,own,others): s.own,s.oth=own,others
    def out(s,p,ra,side):
        p,d=s.own.out(p,ra,side)
        for o in s.oth: p,e=o.out(p,ra,side); d=max(d,e)
        return p,d
def arm(a,w,l,ru,rf,rh,pole,solid,side):
    """two bone arm that never enters its owner's torso or head"""
    for _ in range(4):
        w,d=solid.out(w,rh,side)
        if d<1e-4: break
    e,h=ik(a,w,l,l,pole); pole=np.asarray(pole,float)
    for it in range(10):
        mv=np.zeros(3); wm=0.; hm=np.zeros(3)
        for t in (.62,.82,1.): q=a+(e-a)*t; o,d=solid.out(q,ru*.96,side); mv=mv+(o-q)/t; wm=max(wm,d)
        for t in (.2,.45,.7): q=e+(h-e)*t; o,d=solid.out(q,rf*.98,side); mv=mv+(o-q)/(1-t+.15); hm=hm+(o-q)*t; wm=max(wm,d)
        if wm<.0025: break
        e2=e+mv*.45; u=h-a; u=u/max(np.linalg.norm(u),1e-9); pp=e2-a; pp=pp-u*(pp@u)
        if np.linalg.norm(pp)>1e-5: pole=pp
        if it>2: w=w+hm*.5
        w,_=solid.out(w,rh,side); e,h=ik(a,w,l,l,pole)
    return e,h
class Person:
    def __init__(s,skin=1,hair='short',hairc='#3a2418',hat=None,hatc='#e8783a',style='coat',top='#2f8f9a',trim=None,legs='#34406e',shoe='#5a3326',scarf=None,k=1.,hs=1.,beard=None,glasses=False,sleeve=None,apron=None,buttons=True):
        s.__dict__.update(locals()); del s.s; s.sk=SK[skin] if isinstance(skin,int) else skin; s.slc=col(sleeve or top)*.94; s.key=(s.sk,hair,hairc,hat,hatc,style,top,trim,legs,scarf,beard,glasses,apron,buttons)
    def head(s,f):
        k=('h',s.sk,s.hair,s.hairc,s.hat,s.hatc,f,s.beard,s.glasses)
        if k not in _MC: _MC[k]=headm(s.sk,s.hair,s.hairc,s.hat,s.hatc,f,s.beard,s.glasses)
        return _MC[k]
    def body(s):
        k=('b',s.style,s.top,s.trim,s.legs,s.scarf,s.apron,s.buttons)
        if k not in _MC: _MC[k]=torsom(s.style,s.top,s.legs,s.scarf,s.trim,s.buttons,s.apron)
        return _MC[k]
    def solid(s,M,p):
        """torso and head of this pose as simple solids (for others to keep clear of)"""
        g=p.get; K=s.k; B=M@S(K); hy=.52; Bt=B@T(g('dx',0.),g('hip',0.),g('dz',0.))@T(0,hy,0)@RY(g('twist',0.))@RZ(g('sway',0.))@RX(g('lean',0.))@T(0,-hy,0); hp,hyw,hr=g('head',(0,0,0)); hr_=.255*s.hs; H=Bt@T(0,1.155,0)@RY(hyw)@RZ(hr)@RX(hp)@T(0,hr_*.93,.012)@S(hr_); return _Solid(Bt,H,s.style,max(HATR.get(s.hat,0.),HAIRR.get(s.hair,1.04)),K)
    def hw(s,M,p,sd):
        """where this pose's hand target sits in the world (it rides on the leaning body)"""
        x=1 if sd=='L' else -1; return xfp(s.solid(M,p).B,p.get('h'+sd,(x*.27,.62,.06)))
    def parts(s,M,p):
        """returns list of (mesh,matrix,material,tint). M: root matrix (feet on ground, +z forward). p: pose dict"""
        g=p.get; K=s.k; B=M@S(K); hip=g('hip',0.); lean=g('lean',0.); sway=g('sway',0.); tw=g('twist',0.); hy=.52
        Bd=B@T(g('dx',0.),hip,g('dz',0.))@T(0,hy,0)@RY(tw)@RZ(sway)@RX(lean)@T(0,-hy,0)
        sq=g('sq',1.); Bt=Bd@T(0,.5,0)@S(1/math.sqrt(sq),sq,1/math.sqrt(sq))@T(0,-.5,0); out=[(s.body(),Bt,CL,(1,1,1))]
        hp,hyw,hr=g('head',(0,0,0)); hr_=.255*s.hs; H=Bt@T(0,1.155,0)@RY(hyw)@RZ(hr)@RX(hp)@T(0,hr_*.93,.012)@S(hr_); out.append((s.head(g('face','open')),H,SKM,(1,1,1)))
        sol=_Solid(Bt,H,s.style,max(HATR.get(s.hat,0.),HAIRR.get(s.hair,1.04)),K); av=g('avoid',()); sol=_Many(sol,av) if len(av) else sol
        for sd,x in (('L',1),('R',-1)):
            sh=xfp(Bt,(x*.175,1.045,0)); w=g('w'+sd); 
            if w is None: h=g('h'+sd,(x*.27,.62,.06)); w=xfp(Bt if g('local',True) else B,h)
            pole=M[:3,:3]@np.array(g('p'+sd,(x*.9,-.35,-.6)),float); e,hd=arm(sh,np.asarray(w,float),.235*K,.064*K,.056*K,.060*K,pole,sol,x) if not g('free',False) else ik(sh,w,.235*K,.235*K,pole)
            out.append((seg(.064,.0595,.235),align_y(sh,e,.064*K/.2),CL,s.slc)); out.append((seg(.0595,.0485,.235),align_y(e,hd,.0595*K/.2),CL,s.slc)); R=np.eye(4); R[:3,:3]=M[:3,:3]; out.append((ball(),T(hd)@S(.060*K),SKM,col(s.sk))); s.hands=getattr(s,'hands',{}); s.hands[sd]=hd; s.arms=getattr(s,'arms',{}); s.arms[sd]=(Cap(sh,e,.064*K),Cap(e,hd,.058*K))
        if (s.style!='robe' or g('legs')) and not g('nolegs'):
            for sd,x in (('L',1),('R',-1)):
                hy_,l_={'coat':(.42,.185),'dress':(.30,.125)}.get(s.style,(.53,.245)); hy_=g('hipy',hy_); l_=max(l_,(hy_-.07)*.5+.002); a=xfp(Bd,(x*.095,hy_,0)); f=g('f'+sd,(x*.10,0,0)); ft=xfp(B,(f[0],f[1]+.075,f[2])); pole=M[:3,:3]@np.array(g('k'+sd,(x*.15,.1,1.)),float); kn,an=ik(a,ft,l_*K,l_*K,pole); lc=col(s.legs)
                out.append((seg(.082,.0745,l_),align_y(a,kn,.082*K/.2),CL,lc)); out.append((seg(.0745,.066,l_),align_y(kn,an,.0745*K/.2),CL,lc)); fp=g('t'+sd,0.); out.append((shoem(),T(an)@_rot(M)@RX(fp)@S(K),CL,col(s.shoe)))
        s.headM=H; s.bodyM=Bt; return out
    def draw(s,shot,M,p):
        for m,X,mt,tn in s.parts(M,p): shot.draw(m,X,mt,tn)
def _rot(M): R=np.eye(4); q=M[:3,:3]; R[:3,:3]=q/np.maximum(np.linalg.norm(q,axis=0),1e-9); return R
_sh=None
def shoem():
    global _sh
    if _sh is None: _sh=merge([sphere(1,18,12).xf(T(0,-.020,.048)@S(.073,.050,.122)),lathe([(0,0),(.93,0),(1.,.25),(1.,.75),(.93,1.),(0,1.)],22,(.45,.4,.38)).xf(T(0,-.077,.047)@S(.072,.022,.124))])
    return _sh
def plant(p,M,K,h):
    """set both feet on uneven ground: h(x,z) is the ground height"""
    for k in ('fL','fR'):
        f=p.get(k,((.10 if k=='fL' else -.10),0,0)); w=xfp(M@S(K),(f[0],0,f[2])); p[k]=(f[0],f[1]+(float(h(w[0],w[2]))-w[1])/K,f[2])
    return p
IDLE=dict(hL=(.27,.62,.06),hR=(-.27,.62,.06),fL=(.10,0,0),fR=(-.10,0,0),hip=0.,lean=0.,sway=0.,twist=0.,head=(0,0,0),tL=0.,tR=0.)
def mixp(a,b,w):
    """blend two poses, so nobody ever snaps from standing to walking"""
    if w<=0: return dict(a)
    if w>=1: return dict(b)
    o={}
    for k in set(a)|set(b):
        u,v=a.get(k,IDLE.get(k)),b.get(k,IDLE.get(k))
        if isinstance(u,str) or isinstance(v,str): o[k]=v if w>.5 else u
        elif u is None or v is None: o[k]=v if u is None else u
        elif np.isscalar(u): o[k]=u+(v-u)*w
        else: o[k]=tuple(np.asarray(u,float)*(1-w)+np.asarray(v,float)*w)
        if o[k] is None: del o[k]
    return o
def walkp(ph,st=.26,lift=.10,arm=.5,bob=.028,lean=.05,**k):
    """ph in cycles (1 = two steps). feet stay planted when root moves st*4 per cycle"""
    p={}; 
    for sd,x,o in (('L',1,0.),('R',-1,.5)):
        q=(ph+o)%1; 
        if q<.5: z=st*(1-4*q); y=0.; t=-.0
        else: u=(q-.5)*2; e=u*u*(3-2*u); z=st*(-1+2*e); y=lift*math.sin(math.pi*u); t=.55*math.sin(math.pi*u)*(1-u*1.6)
        p['f'+sd]=(x*.085,y,z); p['t'+sd]=t
    a=math.sin(TAU*ph); c=math.cos(TAU*ph)
    for sd,x in (('L',1),('R',-1)): z=-x*c*st*arm*2.; p['h'+sd]=(x*.255,.62+abs(z)*.12,.05+z)
    p['hip']=-.03-bob*math.cos(2*TAU*ph); p['lean']=lean; p['sway']=.035*a; p['twist']=-.10*c*arm*1.4; p['head']=(-lean*.6,.06*c,-.03*a); p.update(k); return p
CAST=dict(
 girl=dict(skin=0,hair='braids',hairc='#5a3018',style='coat',top='#f2b233',trim='#c9822a',legs='#3b4a7a',shoe='#c8402f',scarf='#2f9a94',k=.70,hs=1.22),
 man=dict(skin=2,hair='short',hairc='#20151a',hat='beanie',hatc='#e8703a',style='coat',top='#23707e',trim='#17505c',legs='#3a3350',shoe='#6a3d28',scarf='#f2c45a'),
 gran=dict(skin=0,hair='bun',hairc='#d9d4e2',style='dress',top='#a678c4',trim='#7d529c',legs='#6a5a78',shoe='#4a3346',scarf='#f0d7e2',glasses=True,k=.90,hs=1.04),
 boy=dict(skin=3,hair='curly',hairc='#1c1214',style='shirt',top='#58a86a',legs='#4a5a92',shoe='#e8e0d0',k=.66,hs=1.24),
 mom=dict(skin=1,hair='bob',hairc='#7a3418',style='coat',top='#c8483f',trim='#94302f',legs='#2f3458',shoe='#3a2430',scarf='#f6e2c0',k=.95),
 oldman=dict(skin=1,hair='short',hairc='#ece6de',hat='cap',hatc='#6a5a48',beard='#f0ebe4',style='coat',top='#7a5a3e',trim='#553c2a',legs='#4a4a58',shoe='#33241e',k=.95,scarf='#b8483e'),
 dad=dict(skin=1,hair='man',hairc='#4a2c18',style='shirt',top='#4a78b8',legs='#5a4a3e',shoe='#4a3022'),
 teen=dict(skin=4,hair='pony',hairc='#150f12',style='shirt',top='#e88a9a',legs='#3b3f70',shoe='#f2ead8',k=.86,hs=1.1),
 wise=dict(skin=0,hair='man',hairc='#6a6670',hat='tophat',hatc='#23222e',style='coat',top='#3a3a48',trim='#23232e',legs='#26262f',shoe='#15151a',k=1.28,hs=.86,scarf='#8a8a98'),
 wise2=dict(skin=2,hair=None,hat='tophat',hatc='#2c2430',beard='#5a5560',style='coat',top='#4a4052',trim='#2e2834',legs='#2a2630',shoe='#17141a',k=1.22,hs=.88,scarf='#a08a6a'),
 scribe=dict(skin=2,hair='long',hairc='#2a1a14',hat='band',hatc='#b8482f',beard='#3a241a',style='robe',top='#d8b07a',trim='#a8582f',scarf=None,buttons=False),
 heir=dict(skin=2,hair='man',hairc='#2a1a14',hat='band',hatc='#2f7f8a',style='robe',top='#8fb0a0',trim='#3f6f68',buttons=False,k=.86,hs=1.08))
_P={}
def cast(n):
    if n not in _P: _P[n]=Person(**CAST[n])
    return _P[n]
