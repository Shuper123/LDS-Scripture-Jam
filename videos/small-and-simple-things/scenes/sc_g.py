from film import *
import town as TN, village as VG
from village import rows
from sc_a import _xfi,_cosmos,scaled,flowers5,night_sky,drum,sprout,lighttree,DIVE,hold
from sc_e import GARDEN
from sc_c import heart
from sc_f import put_crowd,kv
from people import IDLE
from stage import stops,Way
# ================================================================ one small world (186.5 - 218.65): the town itself curls into a little planet
RB=80.; QK=RB/46.; KT=1400.*QK                       # radius of the planet in metres; how much bigger that is than in the first version; size of the tree of worlds
def WORLD(): return memo('worldplace',lambda:TN.Place(0.,41.,0.,TN.LOW))          # the town seen from the south; the ball touches the flat map here
def YARD(): return memo('yardframe',lambda:WORLD().M@GARDEN().W@T(0,float(GARDEN().h(np.array([0.]),np.array([.9]))[0]),.9))     # where the girl stands: her feet, on that stage
def nn(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def cosmos2():
    def f(d):
        n=fbm(d[:,0]*2.2,d[:,1]*2.2+3,d[:,2]*2.2,5)[:,None]; m=fbm(d[:,0]*1.3+9,d[:,1]*1.3,d[:,2]*1.3,5)[:,None]; w=np.clip((n-.45)*3.2,0,1)**1.6; v=np.clip((m-.48)*3.5,0,1)**1.5
        return hexc('#070a1e')*.8+w*hexc('#3a2a78')*.42+v*hexc('#1f5a7a')*.26+(w*v)*hexc('#e08a5a')*.30
    return sky('cosmos2',f)
T57=LINES[57]['words'][0]['s']; HOP=.4455             # the light sets out on this word, and takes one beat from house to house
def _net():
    """the way of the light: from the girl's garden to the nearest houses, from those to the next, and up the seven paths to the great tree
    -> places on the map (x, height, z), links (i,j), how many houses away from the girl each place is"""
    S=TN.SPECIAL; N=[(46.7,48.9,3.0)]+[(h[1],h[2],6.6) for h in TN.houselist()]+[(*S['chapel'][:2],8.5),(*S['school'][:2],6.5),(*S['mill'][:2],9.),(0.,176.,3.2),(0.,0.,19.)]; N=np.array(N); n=len(N); G=np.c_[N[:,0],TN.H(N[:,0],N[:,1])+N[:,2],N[:,1]]; tree=n-1
    D=np.hypot(N[:,None,0]-N[None,:,0],N[:,None,1]-N[None,:,1]); D[tree]=D[:,tree]=1e9; E=set()
    for i in range(tree):
        for j in np.argsort(D[i])[1:4]: E.add((min(i,int(j)),max(i,int(j))))
    def levels():
        adj=[[] for _ in range(n)]; [(adj[i].append(j),adj[j].append(i)) for i,j in E]; lev=np.full(n,99); lev[0]=0; Q=[0]
        while Q:
            i=Q.pop(0)
            for j in adj[i]:
                if lev[j]>lev[i]+1: lev[j]=lev[i]+1; Q.append(j)
        return lev
    while True:                                        # islands of houses get a bridge to the rest
        lev=levels(); un=np.where(lev[:tree]==99)[0]
        if not len(un): break
        ok=np.where(lev[:tree]<99)[0]; d=D[np.ix_(un,ok)]; a,b=np.unravel_index(np.argmin(d),d.shape); i,j=int(ok[b]),int(un[a]); E.add((min(i,j),max(i,j)))
    lev=levels(); E=sorted((i,j) for i,j in E if D[i,j]<34 or abs(lev[i]-lev[j])==1 and D[i,j]<60 or min(lev[i],lev[j])==0); up=[int(np.argmin(np.hypot(*(N[:tree,:2]-np.array(TN.arm(k,50.5))).T))) for k in range(7)]
    lev=levels(); lev[tree]=min(lev[i] for i in up)+2; return G,E+[(i,tree) for i in up],lev
def _arcs(m=17):
    """the links as low arcs over the roofs, and the seven that climb the footpaths, m points each, on the stage of WORLD()"""
    G,E,_=memo('net',_net); u=np.linspace(0,1,m)[:,None]; o=[]
    for i,j in E[:-7]: a,b=G[i],G[j]; p=a+(b-a)*u; p[:,1]+=min(1.+.15*math.hypot(a[0]-b[0],a[2]-b[2]),6.)*np.sin(u[:,0]*math.pi); o.append(p)
    for k,(i,j) in enumerate(E[-7:]): x,z=TN.arm(k,np.linspace(49.5,3.2,m-2)); o.append(np.r_[G[i][None],np.c_[x,TN.H(x,z)+1.1,z],[(0,9.,0)]])
    return np.array(o)@WORLD().M[:3,:3].T+WORLD().M[:3,3]
def _worldlet(seed):
    """another small world, of 40 metres: its own hills and water, houses with lit windows, woods, and a young tree on top"""
    r=rnd(seed); R=40.; o_=r.uniform(-20,20,3)
    def relief(n): a=fbm(n[:,0]*1.6+o_[0],n[:,1]*1.6+o_[1],n[:,2]*1.6+o_[2],5); m=np.clip((a+.17*np.clip(n[:,1]*2.2-1.2,0,1)-.462)*9,-1,1); return np.where(m>0,m*2.4+4.*np.exp(-((1-n[:,1])/.07))*(m>0),-.5),m
    nu,nv=120,80; A,H_=np.meshgrid(np.linspace(0,TAU,nu),np.linspace(0,math.pi,nv),indexing='ij'); n=np.stack([np.sin(H_)*np.cos(A),np.cos(H_),np.sin(H_)*np.sin(A)],-1).reshape(-1,3); h,m=relief(n); f=fbm(n[:,0]*16,n[:,1]*16,n[:,2]*16,4)[:,None]; c=hexc('#2f7fa8')*(.7+.4*f); k1=np.clip(m[:,None]*12+1,0,1); k2=np.clip(m[:,None]*8-.6,0,1); c=c*(1-k1)+hexc('#dcc090')*k1; c=c*(1-k2)+hexc(['#5a9c50','#7a9a48','#4f9a78','#8a9a5a'][seed%4])*(.62+.7*f)*k2
    F=grid_faces(nu,nv); P=n*(R+np.maximum(h,-.1))[:,None]; t=np.cross(P[F[nv,1]]-P[F[nv,0]],P[F[nv,2]]-P[F[nv,0]]); g=Mesh(vtx(P,n,c),F if t@n[F[nv,0]]>0 else F[:,::-1].copy()); K=TN.Kit(); K.add('ground',g); M3=TN.houses3(); kinds=[k for k in M3 if k!='home']; Q=[]; HM_={}; DM={}; DT=TN.treemodels()['dots']
    def frame(q,h,yaw,s): x=nrm(np.cross(q,[0,0,1.]) if abs(q[2])<.9 else np.cross(q,[1.,0,0])); M=np.eye(4); M[:3,0]=x; M[:3,1]=q; M[:3,2]=np.cross(x,q); M[:3,3]=q*(R+h); return M@RY(yaw)@S(s)
    for i in range(5200):
        q=nn(r.normal(0,1,3)); h,m=relief(q[None]); house=len(Q)<58; w=.115 if house else .050
        if m[0]<.16 or q[1]>.985 or any(np.linalg.norm(q-a)<w+b for a,b in Q): continue
        Q.append((q,.075 if house else .026))
        if house: HM_.setdefault(kinds[r.randint(len(kinds))],[]).append((frame(q,h[0]-.1,r.uniform(0,TAU),r.uniform(.95,1.15)),TN.WTINT[r.randint(len(TN.WTINT))],TN.RTINT[r.randint(len(TN.RTINT))]))
        else: DM.setdefault(('green','lime','blossom','green','pine')[r.randint(5)],[]).append(frame(q,h[0]-.1,r.uniform(0,TAU),r.uniform(.75,1.15)))
        if len(Q)>330: break
    for k,L in HM_.items():
        for part,m in M3[k][2].items(): K.add(part,TN.many(m,rows([a[0] for a in L],np.array([col(a[1]) if part=='wall' else col(a[2])*1.6 if part=='roof' else (1,1,1) for a in L]))))
    for k,L in DM.items(): K.add('dot',TN.many(DT[k],rows(L)))
    y=np.array([0,1.,0]); t=Tree(seed=20+seed,H=5.2,R0=.62,levels=4,leaves=10,lights=10,first=4); M=frame(y,float(relief(y[None])[0][0])-.2,0,1.9); K.add('bark',t.mesh.xf(M)); i=r.randint(0,len(t.nodes),2600); u=nn(r.normal(0,1,(2600,3))); v=np.clip(.5+.4*u[:,1]+r.normal(0,.14,2600),0,1)[:,None]; K.add('leaf',VG.leaves(t.nodes[i]+u*.42,u,.34,col('#c8782a')*(1-v)+col('#ffdc8a')*v,seed).xf(M)); return K.done()
def lightroots():
    """fine roots of light that go on where the wooden ones of the tree of light end"""
    from treewood import rootlines
    r=rnd(31); ms=[]
    def br(p,d,L,R,dep,b):
        n=8; P=[np.array(p)]; q=np.array(d)
        for i in range(n-1): q=nrm(q+r.normal(0,.15,3)+np.array([0,-.03,0])); P.append(P[-1]+q*L/(n-1))
        ms.append(tube(np.array(P),np.linspace(R,R*.6,n),6,'#ffd27a',birth=np.linspace(b,b+L*.55,n)))
        if dep<3:
            for k in range(3 if dep<1 else 2): br(P[-1 if k else r.randint(3,7)],nrm(q+r.normal(0,.50,3)),L*r.uniform(.60,.88),R*.70,dep+1,b+L*.55*(1 if k else .6))
    for P,_,_ in rootlines(11,.62,43,DIVE,(1.3,2.1)): br(P[-2],nrm(P[-1]-P[-3]),r.uniform(.27,.42),.0115,0,0.)
    m=merge(ms); m.V[:,9]=1.; return m
def ktree():
    """the tree of worlds is the great tree of the town again, and our planet is one of the lights in its crown -> which light, its matrix, where all the lights are, how far from us, and in which order"""
    tr=lighttree(); g=tr.gp; sc=g[:,2]*1.0-np.abs(g[:,0]-.9)*.7-np.abs(g[:,1]-3.5)*.9; j=int(np.argmax(sc)); c=np.array([0,-RB,0]); M=T(c-KT*g[j])@S(KT); W_=g*KT+(c-KT*g[j]); d=np.linalg.norm(W_-c,axis=1); return j,M,W_,d,np.argsort(d)
LD=[(186.4,1.66),(189.8,1.40),(190.16,1.39),(190.75,3.6),(191.95,10.5),(193.7,31),(195.6,96),(198.4,325),(203.4,392),(205.6,420*QK),(208.3,1050*QK),(211.0,3000*QK),(213.4,11000*QK),(216.0,17200*QK),(218.7,19500*QK)]
def mdist(t): return math.exp(float(spline(t,[(a,math.log(b)) for a,b in LD])))
def lg(a,b,D): return sm(math.log(a),math.log(b),math.log(D))
def curl(t): return eio(lin(191.55,196.55,t))**1.25      # 0 the flat town, 1 the little planet
def ws(t):
    """the great pull-back: distance, how far it has got, and eye, target and up of the camera. It stays low while the town curls, so the horizon with the tree is seen to bend; then it looks at the planet from above"""
    D=mdist(t); d=D/QK; w1=lg(2.4,34,D); w2=lg(70,345,D); w3=lg(1300,9000,d); B=TN.Bend(curl(FT[0])/RB); Y=B.frame(YARD()); az=.36-.62*eio(lin(197.5,211,t))+.95*eio(lin(209,219.5,t)); el=(.40+.40*lg(80,330,D))*(1-w3)+.10*w3
    a=Y[:3,:3]@nrm((-.12,.055,1.)); b=np.array([math.sin(az)*math.cos(el),math.sin(el),math.cos(az)*math.cos(el)]); b=b*w2+(Y[:3,:3]@YARD()[:3,:3].T@b)*(1-w2); dr=nrm(a*(1-w1)+b*w1); up=nrm(Y[:3,1]*(1-w2)+np.array([0,1.,0])*w2); tg=xfp(Y,(0,.90+.24*lg(1.6,6,D)+.21*D*lg(1.8,9,D),0))*(1-w2)+B.c*w2; return D,d,w1,w2,w3,B,Y,dr,up,tg
def ws_at(t):
    """where the camera is at another time of the same shot"""
    k=FT[0]; FT[0]=t; q=ws(t); FT[0]=k; return q[-1]*(1-q[4])+(ktree()[1][:3,3]+[0,1.25*KT,0])*q[4]+q[7]*q[0]
LEAVE=Way([(0,.735,.315),(.15,.735,.37),(.37,.86,.35),(.43,1.15,.29),(.27,1.55,.21),(0,1.875,.165)])   # how the light leaves her hands: past her cheek, never across her face
@shot(186.50,218.64,7)
def s21(t):
    D,d,w1,w2,w3,B,Y,dr,up_,tg=ws(t); P=WORLD(); Y0=YARD(); j,Mt,LW,dl,od=memo('ktree',ktree); tc=np.array([0,1.22*KT,0])+Mt[:3,3]; hit=hitd(t,190.16,.35); space=lg(95,330,D); pk=sm(211.2,213.6,t); gold=np.array([1.,.62,.28]); pt=.15*pulse(t,.35,1)
    eye=tg*(1-w3)+tc*w3+dr*D; tg2=tg*(1-w3)+tc*w3; sh=shake(t,.012*D**.5*(.5*hitd(t,190.16,.5)+.22*hitd(t,bar(117),.3)*(d<2e4))); cam=Cam(eye+sh,tg2,lerp(34,42,w1),roll=.05*math.sin((t-190)*.35)*w1,focus=D,ap=.026*(1-lg(1.7,9,D))+.0005,near=min(.05,D*.02) if D<100 else D*.004,up=up_)
    mx=lambda a,b,k:tuple(np.array(a,float)*(1-k)+np.array(b,float)*k)
    e=TN.night_env(P,keydir=nrm(mx(P.dir(TN.MOON),(-.80,.50,.42),space)),keycol=mx((.25,.30,.58),(1.30,1.10,.95),space),sky=mx((.104,.118,.245),(.105,.120,.235),space),gnd=mx((.075,.062,.07),(.10,.080,.085),space),rimcol=mx((.34,.32,.48),(.75,.55,.45),space),shc=tuple(tg) if d<700 else tuple(Mt[:3,3]+np.array([0,2.3*KT,0])),shr=float(clamp(D*.85,5.,RB+42)) if d<700 else 4.3*KT,shn=4096,soft=lerp(.10,.04,w1),fogd=.0014*(1-lg(60,300,D)),skyB=cosmos2(),skymix=space,aon=1024,ssr=lerp(.8,3.0,w2) if d<700 else D*.012,wdeep=mx((.006,.014,.045),(.016,.075,.15),space),wshal=mx((.012,.028,.07),(.04,.17,.25),space),wscale=.35,wamp=.05,fillcol=mx(np.array([.44,.35,.28])*(1-lg(3,14,D)),(.070,.066,.095),space),filldir=nrm(dr))
    s=Shot(cam,e,exposure=lerp(1.02,1.10,w1)*(1+.06*hit),bloom=.44+.20*pk,vig=.46,sat=1.0,contrast=1.05,rays=.14*pk,rx=.5,ry=.42,rthr=1.1)
    if d<2400:                                         # the town, and the light that goes from house to house
        G,E,lev=memo('net',_net); te=T57+HOP*lev; te[0]=T57-.3; near=memo('netnear',lambda:TN.cKDTree(G[:,[0,2]])); tt=float(te[-1]); tk=sm(tt,tt+.5,t); fl=lambda a:.16*np.clip(a/.12,0,1)+.75*np.clip(a/.10,0,1)*np.exp(-np.maximum(a,0)/.55)
        lt=lambda X,Z:fl(t-te[near.query(np.c_[X,Z])[1]]); fade=clamp((2400-d)/900)
        TN.draw(s,P,t,[tuple(Y0[:3,3]+[0,1,0])],night=1.,lit=.24,litf=lt if t>T57 else None,lampf=(lambda X,Z:1+1.2*lt(X,Z)) if t>T57 else None,tree='gold',lk=1.25+1.1*tk+.5*pt,em=.07+.06*tk,hi=36.,mid=95.,lamplight=6 if D<45 else 0,mount=curl(t)<.45,ball=True,stone=mx((.92,.80,.66),(1.05,.80,.58),space)); TN.treelight(s,P,t,(1.1+1.1*tk)*(1 if d<700 else 0))
        hp=G@P.M[:3,:3].T+P.M[:3,3]; on=np.clip((t-te)/.1,0,1); gl=on*(.22+1.5*np.exp(-np.maximum(t-te,0)/.5)); s.parts.append(parts(hp[1:],np.outer(gl[1:]*fade,(2.3,1.3,.46)),.10+.0024*min(D,420))); r=memo('fireflies',lambda:(lambda q:q[(TN.lake(q[:,0],q[:,1])>1.1)])(rnd(207).uniform((-150,-70,0),(160,150,TAU),(900,3)))); f0=np.c_[r[:,0],memo('fireh',lambda:TN.H(r[:,0],r[:,1]))+1.2+.5*np.sin(t*.9+r[:,2]),r[:,1]]@P.M[:3,:3].T+P.M[:3,3]; s.parts.append(parts(f0,np.outer((.55+.45*np.sin(t*3+r[:,2]*7))*fade*(.35+.65*lg(12,80,D))*(1-.72*lg(120,330,D)),(1.5,.85,.30))*nearfade(f0,eye,1.,4.),.03+.0011*min(D,420)))
        if t>T57-.1:
            A=memo('townarcs',_arcs); lv=np.array([min(lev[a],lev[b]) for a,b in E]); fw=np.array([lev[a]<=lev[b] for a,b in E]); du=np.where(np.arange(len(E))<len(E)-7,1.,2.); u=np.clip((t-T57-HOP*lv)/(HOP*du),0,1); m=A.shape[1]; q=(np.arange(m)+.5)/m; W=np.where(fw[:,None,None],A,A[:,::-1]); on=u[:,None]>=q[None,:]; hd=np.exp(-np.abs(u[:,None]-q[None,:])*9)*(u[:,None]<1)+.11+.36*np.exp(-((((t*.9-lv*.15)[:,None]-q)%1.)-.5)**2*60)*(u[:,None]>=1); bb=on*hd*fade
            a0=W[:,:-1].reshape(-1,3); a1=W[:,1:].reshape(-1,3); c0=np.outer(bb[:,:-1].ravel(),(4.6,2.35,.70)); c1=np.outer(bb[:,1:].ravel(),(4.6,2.35,.70)); w=c0[:,0]+c1[:,0]>.02; s.lines.append(np.c_[a0,a1,c0,c1,np.full(len(a0),.05+.0005*D),np.full(len(a0),1.0)][w].astype(f4))
        if t<196.98:                                   # the girl in her garden lifts her light, and it opens over the town. From high up the grass sinks away, and the light melts into that of the houses
            c_=Y0[:3,3]; gh=.85*(1-sm(95,148,D)); (TN.grass(s,P,(c_[0],c_[2]),15.,5200,21,flowers=330,pw=.55,h=gh),TN.yardgrass(s,P,gh)) if D<148 else None; up=eio(lin(188.45,189.9,t)); u=lin(190.02,191.25,t); op=(1-(1-u)**2.6)*sm(0,.16,u); w=lambda x,y,z:xfp(Y0,(x,y,z))
            lp=LEAVE.at(op*LEAVE.L) if op>0 else np.array([0,lerp(.665,.735,up)+.010*math.sin(t*2.2)*(1-up),lerp(.295,.315,up)])
            gi=cast('girl'); u=lin(190.12,190.52,t); hop=.11*4*u*(1-u); low=sm(189.86,190.02,t)*(1-sm(190.04,190.14,t))+.8*sm(190.48,190.56,t)*(1-sm(190.58,190.84,t)); wv=.05*math.sin(t*7.); M=Y0@T(0,hop,0); p=dict(IDLE,hL=(.47,1.29+wv,-.04),hR=(-.47,1.29-wv,-.04),pL=(.55,-.35,-.75),pR=(-.55,-.35,-.75),gL='open',gR='open',hip=-.075*low,head=(lerp(.32,.05,up)-.36*op,.0,.05*math.sin(t*1.1)),face='smile' if t<188.6 else 'open' if t<190.05 else 'happy',lean=.05*(1-up)+.06*low-.03*op,fL=(.10,0,.05*hop/.11),fR=(-.10,0,-.05*hop/.11),tL=.4*hop/.11,tR=.4*hop/.11)
            h=hold(w(0.,lp[1] if op<=0 else .735,.315 if op>0 else lp[2]),1.3,.004,gi.k,Y0[:3,:3])
            for sd in 'LR': stops(gi,M,p,sd,t,[(-9,190.06,h['w'+sd],h['d'+sd],h['n'+sd],'cup',0.),(190.44,1e4,None,None,None,'open',0.)])
            gi.draw(s,M,p); pw=(.15+.02*math.sin(t*2.6)+.22*hit+.22*op)*(1-sm(196.45,196.93,t)); orb(s,w(*lp),pw,.013+.010*op+.0034*min(D,110),.0030,4.,lit=(.30+.62*lg(2,12,D))*(1-.66*math.exp(-((t-190.22)/.18)**2)))
        B.apply(s)
    s.parts.append(stars(t,1500,3,60000.*QK,eye=eye,lo=-1. if D>60 else .0,a=.9*lerp(.75,1.,space)*lerp(.25,1.,lg(1.7,6.,D)),s=.80*QK))   # dim while the lens is wide open: a bright star would hang over her head as a white disc
    if d>150: _treeofworlds(s,t,D,d,eye,dr,j,Mt,LW,dl,od,tc,pk,pt)
    s.ly=lambda L,t:(L.line(55,t,96,905,58,al='l',out=188.45,font='Film Italic'),L.line(56,t,1824,905,58,al='r',out=192.6,font='Film Italic'),L.line(57,t,960,870,84,out=203.2),L.line(58,t,960,975,92,out=203.2),L.line(59,t,960,870,84,out=210.4),L.line(60,t,960,975,92,out=210.4),L.line(61,t,960,895,84,out=217.7,shade=1.3),L.line(62,t,960,1000,92,out=217.7,shade=1.3),L.line(63,t,960,150,84,out=224.2,shade=1.9)); return s
def _treeofworlds(s,t,D,d,eye,dr,j,Mt,LW,dl,od,tc,pk,pt):
    """our planet is one light on the great tree: the other worlds, the light that jumps from one to the next, and the tree itself. d: the distance in the measure this was tuned in"""
    e=s.env; cam=s.cam; tr=lighttree(); CP=np.array([0,-RB,0]); br=lg(260,1200,d); wk=lg(160,330,d); n_=len(od); rank=np.empty(n_,int); rank[od]=np.arange(n_); t0=204.43+(np.log2(rank+1)/math.log2(n_))**1.35*8.9; hot=np.exp(-np.maximum(t-t0,0)/.45)*(t>t0); on=.14+.86*np.clip((t-t0)/.2,0,1); wv=.2*pulse(t,.35,1)*pk; lift=np.exp(-((((t-213.33)/.89)%2.)*3.0-.4-tr.gp[:,1])**2/.35)*pk*(t<218.6)
    c_=np.outer(on*(.45+.75*tr.gr)*br*(1+1.2*hot+.7*lift+.35*wv),(4.4,2.6,.95)); sz=np.maximum((.030+.034*tr.gr)*KT,.0016*D); c_[(dl<150*QK)&(d<2600)]=0.; me=np.arange(len(dl))==j; c_[me]=np.array([7.5,4.9,2.2])*lg(700,3000,d)*(1+.4*pt); sz[me]=.072*KT; f=np.clip((np.linalg.norm(LW-eye,axis=1)/QK-380)/760,0,1); f=1-(1-f*f*(3-2*f))*sm(208.5,209.5,t); s.parts.append(parts(LW,c_*f[:,None],sz)); s.parts.append(part(CP,np.array([1.2,.7,.26])*lg(900,2600,d),.26*KT))
    if d<5200:                                         # neighbouring worlds
        gm=memo('worldlets',lambda:[_worldlet(i) for i in range(4)])
        def nbr():                                     # none of them hides behind another, or behind ours, while they come into view
            Q0=[ws_at(q) for q in (203.2,205.4)]; L=[]; sz_=lambda i:(.42+.5*tr.gr[i])*RB*1.12
            for i in od[1:900]:
                if dl[i]<165*QK or any(np.linalg.norm(LW[i]-LW[q])<125*QK for q in L): continue
                for eye_ in Q0:
                    v=LW[i]-eye_; r=np.linalg.norm(v)
                    for c,R in [(np.array([0,-RB,0.]),RB*.95)]+[(LW[q],sz_(q)) for q in L]:
                        w=c-eye_; m=np.linalg.norm(w)
                        if v@w>0 and math.acos(clamp(float(v@w/(r*m)),-1,1))<1.04*(sz_(i)/r+R/m): break
                    else: continue
                    break
                else: L.append(i)
                if len(L)>=14: break
            return L
        for k,i_ in enumerate(memo('nbr',nbr)):
            q=T(LW[i_])@S((.42+.5*tr.gr[i_])*RB/40.*max(sm(.02,.55,wk),1e-4))@RZ(.35*math.sin(k*2.1))@RX(.30*math.sin(k*1.3)+.2)@RY(k*1.3+.05*(t-204)); on_=clamp((t-t0[i_])/.3); g=gm[k%4]; f_=STRAIGHT; dim=lerp(.72,1.15,on_)*(.35+.65*wk)
            for part_,m in g.items(): mt=mat(namp=.25,nscale=2.,rim=.5*wk,wrap=.3) if part_=='ground' else mat(namp=.25,nscale=3,nbump=.15,rim=.15,wrap=.45) if part_=='dot' else TN.MATS[part_]; mt=gmat(mt,tint=(dim,dim,dim),**(dict(em=.20+.9*on_) if part_=='glass' else dict(em=.02+.05*on_) if part_=='leaf' else {})); mt[0]=int(mt[0])|f_; s.draw(m,q,mt)
    src0=B_top=np.array([0,-RB,0]) if d>2400 else TN.Bend(1/RB)(WORLD().loc((0,24.,0)))
    for k in range(1,74):
        i=od[k]; u=lin(t0[i]-.75,t0[i],t)
        if u<=0 or d>7000: continue
        src=src0 if k<9 else LW[od[(k*7)%9]]; b=LW[i]; mid=(src+b)/2+np.array([0,.30*np.linalg.norm(b-src),0]); m=22; v=np.linspace(0,1,m)[:,None]; P=src*(1-v)**2+2*mid*v*(1-v)+b*v**2; h=np.exp(-np.abs(v[:,0]-u)*7)*(u<1)+(.16 if u>=1 else .10); h=h*(v[:,0]<=u)*clamp((7000-d)/3000); c=np.outer(h,(5.5,3.2,1.2)); s.lines.append(np.c_[P[:-1],P[1:],c[:-1],c[1:],np.full(m-1,.0011*D),np.full(m-1,1.)].astype(f4))
    if t>205.9:                                        # the great tree itself
        a=lg(2600,9000,d); wd=lg(1700,5200,d); g=.40+.80*eio(lin(206.6,211.5,t)); wood=gmat(TN.MATS['bark'],g=1.2,gw=.05,nscale=14./KT,rim=.7*wd,tint=tuple(np.array((1.0,.92,.88))*wd)); wood[0]=int(wood[0])|STRAIGHT; lf=gmat(TN.MATS['leaf'],g=g,gw=.05,wamp=0.,em=.02+.05*pk+.02*pk*pt,tint=(.80+.30*pk,.77+.26*pk,.75+.20*pk)); lf[0]=int(lf[0])|STRAIGHT
        if d>1900: s.draw(tr.wood,Mt,wood,static=True)
        e.gap=(*eye,650*QK,1900*QK) if t<213.6 else (0,0,0,0,0); s.draw(tr.leaf,Mt,lf)
        for tb in (213.33,215.10,216.87):
            b=t-tb
            if 0<b<1.78 and t<218.64: th=np.arange(1000)/1000*TAU; R_=(1.2+6.6*eout(b/1.78,1.8))*KT; c0=Mt[:3,3]+np.array([0,4.2*KT,0]); s.parts.append(parts(c0+np.outer(np.cos(th)*R_,cam.R)+np.outer(np.sin(th)*R_,cam.U),np.array([2.6,1.55,.58])*sm(0,.22,b)*(1-b/1.78)**1.3,(.026+.030*b)*KT))
        e.light(Mt[:3,3]+np.array([0,1.6*KT,.3*KT]),np.array([1.,.62,.28])*2.2e6*QK*QK*(.35+.9*pk+.35*pk*pt),.5*KT,0.,6*KT)
        e.light(Mt[:3,3]+np.array([0,2.0*KT,0])+nrm(dr*[1,0,1])*1.9*KT,np.array([1.,.60,.28])*1.5e6*QK*QK*(.5+.6*pk)*wd,.5*KT,0.,5*KT) # the crown's own lights on the upper trunk, which it shades
        rp=.35+.70*pk+.06*pk*pulse(t,.4,1); rg=eio(lin(210.3,212.9,t)); rt=mat(g=1.25*rg+.002,gw=.05,em=(.05+.16*rp)*a*sm(210.3,211.2,t),flags=NOSH|STRAIGHT,rim=0,tint=(1.,.9,.75)); s.draw(memo('lightroots',lightroots),Mt,rt)
        n=900; r=memo('kr',lambda:rnd(205).uniform(0,1,(n,5))); b=(t*.07*(1+r[:,0])+r[:,1])%1; th=r[:,2]*TAU+t*.1; rr=(.3+3.6*r[:,3])*KT; s.parts.append(parts(Mt[:3,3]+np.c_[np.cos(th)*rr,b*6.4*KT,np.sin(th)*rr],np.outer(np.sin(b*math.pi)*(.3+r[:,4])*a*pk,(3.4,2.0,.75)),.016*KT))

# ================================================================ and one of them lands in your hands (218.6 - 226)
def hand(side=1):
    """a right/left hand seen by its owner: palm up, fingers curling away and up"""
    c=col('#c98a60'); tipc=mixc('#c98a60','#e8a08a',.5); P=[]
    # palm: a shallow dish
    nu,nv=26,40; u=np.linspace(0,1,nu); v=np.linspace(0,TAU,nv,endpoint=False); U,Vv=np.meshgrid(u,v,indexing='ij'); ex=.178*np.abs(np.cos(Vv))**.85*np.sign(np.cos(Vv)); ez=.205*np.abs(np.sin(Vv))**.85*np.sign(np.sin(Vv)); 
    def surf(top):
        r=np.sin(U*math.pi/2); x=ex*r; z=ez*r; rim=.052; y=(.030+.050*r**3.0*(1-.35*np.clip(z/.2,0,1)) if top else -.055+.085*r**2.2)-(0 if top else 0); y=np.where(U>=.999,.060,y) if False else y; return np.stack([x,y,z],-1).reshape(-1,3)
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j:i*nv+j%nv; F=np.r_[np.c_[q(i,j),q(i+1,j),q(i+1,j+1)],np.c_[q(i,j),q(i+1,j+1),q(i,j+1)]]
    from world import _renorm
    for top in (1,0):
        M_=Mesh(vtx(surf(top),(0,1 if top else -1,0),c),F if not top else F[:,::-1].copy()); _renorm(M_); sg=np.sign((M_.V[:,4]*(1 if top else -1)).mean()+1e-9); M_.V[:,3:6]*=sg; M_.F=M_.F if sg>0 else M_.F[:,::-1].copy(); P.append(M_)
    P.append(tube(np.c_[.172*np.cos(np.linspace(0,TAU,41)),np.full(41,.052),.199*np.sin(np.linspace(0,TAU,41))],np.full(41,.036),12,c,caps=False))
    P.append(sphere(1,24,16,c).xf(T(.118,.030,.085)@RZ(.35)@RY(-.4)@S(.075,.062,.130))) # thumb mound
    for k,(x,L,fan,w) in enumerate(((-.128,.215,-.10,.042),(-.044,.262,-.03,.046),(.044,.255,.05,.046),(.126,.205,.14,.042))):
        s_=np.linspace(0,1,13); th=.10+1.50*s_**1.25; dz=-np.cumsum(np.r_[0,np.cos((th[1:]+th[:-1])/2)])*L/12; dy=np.cumsum(np.r_[0,np.sin((th[1:]+th[:-1])/2)])*L/12; z0=-.165+.030*abs(k-1.4)**1.3*.6; pts=np.c_[x+fan*s_*L*1.1,.050+dy,z0+dz]; r_=w*(1-.16*s_)*(1+.05*np.cos(s_*TAU*1.5)); cs=[c*(1-.5*q_)+tipc*.5*q_ for q_ in s_]; P.append(tube(pts,r_,14,cols=cs)); P.append(sphere(1,16,11,c*.5+tipc*.5).xf(T(pts[-1])@S(r_[-1]))); P.append(sphere(1,14,10,c).xf(T(pts[0])@S(w*1.02)))
    s_=np.linspace(0,1,12); pts=np.c_[.150+.085*np.sin(s_*2.0)-.02*s_,.050+.175*s_**1.1,.060-.150*s_]; r_=.050*(1-.20*s_); P.append(tube(pts,r_,14,c)); P.append(sphere(1,16,11,tipc*.5+c*.5).xf(T(pts[-1])@S(r_[-1]))); P.append(sphere(1,16,11,c).xf(T(pts[0])@S(.052)))
    w=np.linspace(0,1,9); wp=np.c_[.02+.10*w,.005-.24*w,.15+.75*w]; P.append(tube(wp,np.interp(w,[0,.15,.4,1],[.098,.085,.088,.10]),22,c)); P.append(sphere(1,20,14,c).xf(T(.02,.012,.155)@S(.105,.060,.09))); sv=np.linspace(0,1,8); sp=np.c_[.060+.10*sv,-.075-.22*sv,.40+.70*sv]; P.append(tube(sp,np.interp(sv,[0,.08,1],[.118,.135,.165]),26,'#3f6f86')); P.append(tube(sp[:2]+np.array([[0,.0,-.012],[0,0,-.055]]),[.140,.140],26,'#f2e6d0'))
    m=merge(P); return m if side>0 else m.xf(S(-1,1,1))
TLN=220.66; HDY=0.; HDZ=.03
@shot(218.64,226.0,8)
def s22(t):
    a=t-218.64; dn=eio(lin(218.64,TLN+.35,t)); push=eio(lin(220.8,225.8,t)); fd=0. if CARD else sm(224.55,225.80,t); up=eio(lin(218.8,220.5,t)); g=eio(lin(222.18,224.3,t)); hit=hitd(t,222.22,.5)
    pth=lambda u:np.array([.55*math.sin(u*5.2)*(1-u)**1.2,2.9*(1-u)**1.15+.145,-2.6*(1-u)**1.3-.06]); u=eio(lin(218.64,TLN,t)*.5+.5)*2-1 if False else 1-(1-lin(218.64,TLN,t))**1.55; p=pth(u); hv=.02*math.sin(t*1.6); hy=-.62*(1-up)+.012*math.sin(t*1.25)-.030*hitd(t,TLN,.30)*math.sin(min((t-TLN)*9,math.pi)) 
    cam=Cam((0,.80-.10*push,.98-.16*push),kv(t,[(218.6,(0,1.75,-2.4)),(219.6,(0,1.0,-1.3)),(220.5,(0,.33,-.12)),(226,(0,.37,-.10))]),lerp(44,37,dn),focus=lerp(3.2,float(np.linalg.norm(np.array([0,.80-.10*push,.98-.16*push])-np.array([0,.17,-.06]))),dn),ap=.032)
    L=.46+.34*sm(TLN-.15,TLN+.35,t)+.45*hit+.10*g; kL=(1-fd); e=Env(keydir=nrm((-.3,.8,-.4)),keycol=(.13,.13,.24),sky=(.030,.034,.075),gnd=(.018,.015,.028),rimcol=(.55,.36,.26),rimp=2.6,shc=(0,.1,-.05),shr=.9,skyA=cosmos2(),skygain=1.,fogd=0.,ao=True,aoc=(0,.1,0),aor=.8); s=Shot(cam,e,exposure=1.12*(1-.0*fd),bloom=.52+.08*hit,vig=.52,fade=fd,fadecol=(.003,.003,.008))
    tr=lighttree(); M=T(0,-14.5,-17)@RY(.4+t*.012)@S(4.7); q=tr.gp@M[:3,:3].T+M[:3,3]; gl=.22+.62*tr.gr; fadeT=1-.30*sm(220.5,222,t)+.45*hitd(t,222.22,.9); s.parts.append(parts(q,np.outer(gl*fadeT*(.8+.2*np.sin(t*2+tr.gr*60)),(2.2,1.28,.46)),.07+.07*tr.gr)); s.draw(tr.wood,M,gmat(VG.MATS['bark'],tint='#6a5a62',rim=.4)); s.parts.append(stars(t,700,2,400.,eye=cam.eye,lo=-1.,a=.8))
    import hands as HD
    for q_ in memo('hands2',HD.pair)[:2]: s.draw(q_,T(0,hy+HDY,HDZ),mat(wrap=.50,rim=.30,spec=.16,gloss=22,namp=.05,nscale=42,nbump=.02))
    P_=np.array([0,.024+hy,-.06]); lp=p if u<1 else P_+np.array([0,.121+.012*math.sin(t*2.2)+.215*g,0]); orb(s,lp,(.36+.16*hit+.03*pulse(t,.4,2))*1.0,.0125,.0022,2.2,lit=0.); e.light(lp+np.array([0,.035,.0]),np.array([1.,.64,.30])*.085*L*2.0*(1+.45*g),.06,.0012,2.4)
    if t<TLN+.28:   # its trail. After the landing it runs into the light
        n=46; uu=np.clip(u-np.arange(n)*.010*(1-sm(TLN,TLN+.28,t)),0,1); Q=np.array([pth(v) for v in uu])+(lp-p)*uu[:,None]**6; k=np.exp(-np.arange(n)*.075)*(uu>0)*(1-sm(TLN+.08,TLN+.28,t))
        jr=memo('trl',lambda:rnd(221).normal(0,1,(n,3))); s.parts.append(parts(Q+jr*.012*np.arange(n)[:,None]**.6*.5*(1-sm(TLN,TLN+.28,t)),np.outer(k,(1.8,1.0,.36)),.010)); c_=np.outer(k,(3.0,1.7,.6)); s.lines.append(np.c_[Q[:-1],Q[1:],c_[:-1],c_[1:],np.full(n-1,.006),np.full(n-1,1.)][k[1:]>0].astype(f4))
    if t>=TLN: n=70; r=memo('lnd',lambda:rnd(222).uniform(0,1,(n,4))); b=t-TLN; th=r[:,0]*TAU; v=.10+.25*r[:,1]; s.parts.append(parts(P_+np.c_[np.cos(th)*v*eout(b/1.5),.05+.34*r[:,2]*eout(b/2.)+.02*np.sin(t*3+r[:,3]*9),np.sin(th)*v*eout(b/1.5)],np.outer(np.clip(1.6-b*.8,0,1)*(.3+r[:,3]),(3.,1.8,.65)),.0055))
    sd=eback(lin(TLN-.05,TLN+.30,t),1.2)
    if sd>.02: s.draw(memo('seedm',lambda:sphere(1,36,24,'#c98a4a')),T(P_+np.array([0,.004,0]))@RZ(.10)@S(.034*sd,.021*sd,.026*sd),mat(wrap=.5,rim=.5,spec=.3,gloss=24,em=.10+.25*hit,flags=NOSH,namp=.10,nscale=60))
    if g>0: sprout(s,.15+.85*g,t,T(P_+np.array([0,.010,0]))@RY(math.pi/2-.2)@S(.60),em=.05,fl=NOSH,lv=((.98,.2,1.),(.98,.2+math.pi,1.),(.60,.2-.62,.62),(.56,.2+math.pi-.62,.56)))
    if t>222.2: n=220; th=np.arange(n)/n*TAU; b=t-222.22; R_=.05+.19*eout(b/1.5,2); s.parts.append(parts(P_+np.c_[np.cos(th)*R_,0*th+.06,np.sin(th)*R_],np.array([3.0,1.75,.65])*sm(0,.12,b)*max(0,1-b/.62)**1.3*.5,.008+.003*b)); n=160; r=memo('fin',lambda:rnd(223).uniform(0,1,(n,4))); yy=.05+1.1*r[:,1]*eout(b/3.2); th=r[:,0]*TAU+b*.5; rr=.05+.55*r[:,2]*eout(b/2.6); s.parts.append(parts(P_+np.c_[np.cos(th)*rr,yy,np.sin(th)*rr],np.outer(np.clip(1.25-b/3.2,0,1)*sm(0,.12,b)*(.3+r[:,3]),(2.8,1.65,.6)),.0055))
    s.ly=lambda L_,t:(L_.line(63,t,960,150,84,out=224.2,shade=1.9),L_.line(64,t,960,258,92,out=224.5,shade=1.6)); return s
