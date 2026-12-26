from film import *
from sc_a import _xfi,eback_v,scaled,flowers5,sprout,night_sky
import town as TN, rooms as RM
from rooms import WX,WY,WW,WH
# ================================================================ bedroom under the roof
def bookm():
    """open book, spine along z? pages face +y, reader at -z"""
    P=[rbox(.46,.012,.31,.005,'#7a2f3a').xf(T(0,-.004,0))]
    for s in (-1,1):
        u=np.linspace(0,1,14); v=np.linspace(-.145,.145,5); U,Vv=np.meshgrid(u,v,indexing='ij'); Y=.035*np.sin(np.pi*U**.6)*(1-.35*U)+.012; m=Mesh(vtx(np.stack([s*U*.215,Y,Vv],-1).reshape(-1,3),(0,1,0),'#fff6e2'),grid_faces(14,5)[:,::(-1 if s>0 else 1)]); 
        from world import _renorm
        _renorm(m); P.append(m); 
        for k in range(9): 
            zz=-.115+k*.029; w=.15 if k<8 else .08; uu=np.linspace(.16,.16+w/.215,7); yy=.035*np.sin(np.pi*uu**.6)*(1-.35*uu)+.0135; P.append(tube(np.c_[s*uu*.215,yy,np.full(7,zz)],.0018,4,'#8a7a68'))
    return merge(P)
def bookcover():
    """outside of the open book, the side we see while she reads: spine, gold frames, a little sprout on the front"""
    g='#e6b45c'; y=-.0115; P=[rbox(.462,.004,.312,.002,'#b23a44').xf(T(0,-.0095,0)),tube(np.array([[0,-.006,-.153],[0,-.006,.153]]),.011,10,'#9a303c')]
    for z in (-.10,.10): P.append(tube(np.array([[-.010,y-.004,z],[0,y-.0075,z],[.010,y-.004,z]]),.0026,6,g))
    for s in (-1,1):
        a,b,c=s*.028,s*.212,.134; P.append(tube(np.array([[a,y,-c],[b,y,-c],[b,y,c],[a,y,c],[a,y,-c]]),.0021,6,g))
    x=-.120; P.append(tube(np.array([[x,y,.062],[x+.004,y,.030],[x-.002,y,0],[x,y,-.030]]),.0032,6,g))
    for s in (-1,1): P.append(sphere(1,12,8,g).xf(T(x+s*.026,y,-.036)@RY(s*.62)@S(.030,.0035,.013))); P.append(sphere(1,12,8,g).xf(T(x+s*.018,y,.012)@RY(s*.62)@S(.020,.0030,.009)))
    return merge(P)
def pagem(k):
    """turning page, k 0..1 right->left"""
    a=math.pi*k; u=np.linspace(0,1,12); v=np.linspace(-.143,.143,4); U,Vv=np.meshgrid(u,v,indexing='ij'); bend=.6*math.sin(a); ang=a+bend*(U-.5); X=np.cos(ang)*U*.212; Y=np.sin(ang)*U*.212*(1-.52*math.sin(a))+.03; m=Mesh(vtx(np.stack([X,Y,Vv],-1).reshape(-1,3),(0,1,0),'#fff6e2'),grid_faces(12,4)); 
    from world import _renorm
    _renorm(m); return m
def stringlights(s,t,k=1.):
    n=17; u=np.linspace(0,1,n); x=WX-1.25+2.5*u; y=2.44-.22*4*(u*(1-u))*(1+0*u)+.05*np.sin(u*12); P=np.c_[x,y,np.full(n,-1.93)]; s.lines.append(np.array([[*P[i],*P[i+1],.02,.02,.03,.02,.02,.03,.006,.8] for i in range(n-1)],f4)); tw=.7+.3*np.sin(t*2+np.arange(n)*1.7); cs=np.array([[4,2.2,.8],[3.6,1.2,.7],[1.4,2.6,2.2],[3.2,2.6,1.4]])[np.arange(n)%4]; s.parts.append(parts(P-[0,.03,0],cs*tw[:,None]*k,.028))
def nightwin(): return sky('nightwin',lambda d: grad(d,[(-.2,'#2a3560',.6),(0,'#4a5a94',.55),(.15,'#33447e',.5),(.5,'#1a2858',.5),(1,'#101a40',.5)]))
POT=(WX-.40,.889,-1.93)               # the clay pot on her window sill
def put_room(s,t,lampk=1.,strings=1.):
    RM.put(s,memo('bedroom',RM.bedroom),inst(I4),.10); s.draw(memo('shade',RM.shade),T(-1.35,.985,-1.45),mat(em=.30*lampk,flags=NOSH|TWO,trans=.5,rim=0))
    if strings: stringlights(s,t,strings)
    s.parts.append(stars(t,700,4,60,eye=(0,0,0),s=1.3)); RM.put(s,memo('pot',lambda:(lambda K:(RM.pot(K,I4,leaves=False),K.done())[1])(RM.Kit())),inst(T(*POT)),0.)
def BED(): return memo('bedplace',lambda:TN.Place(TN.HOME[0],TN.HOME[1],math.atan2(47.,41.)+.215,TN.h1(47.,41.)+2.75))
def outside(s,t,grown=False):
    """what the bedroom window looks at: Tree Hill, with the young tree or, later in the song, the great one"""
    P=BED(); e=s.env; e.fogd,e.fogstart,e.fogcol,e.fogsun=.010,4.,(.055,.075,.19),(.08,.10,.22); TN.draw(s,P,t,[(0,1,2)],night=1.,home=False,tree=None,lamplight=0,hi=30,mid=70); k=TN.GS if grown else TN.YOUNG; TN.put_tree(s,P,t,'green',1.2,1.5,.030 if grown else .022,P.M@S(k),k,1.2 if grown else 2.2); TN.put_ruin(s,P)
    if grown: s.env.light(P.loc((0,15.,0)),np.array([1.,.62,.26])*70,4.,.002,70.); s.env.light(P.loc((9,5,10)),np.array([.5,.62,1.])*80,5.,.0,70.)
    else: s.env.light(P.loc((0,7.5,0)),np.array([1.,.62,.26])*30,2.,.002,40.); s.env.light(P.loc((8,3,9)),np.array([.5,.62,1.])*60,4.,.0,60.)
def room_env(t,lampk=1.,**k):
    e=Env(keytype=1,keypos=(-1.28,1.62,-1.15),shc=(.35,.55,-1.1),keycol=np.array([1.,.64,.34])*2.7*lampk,cone0=.62,cone1=.12,keyfov=128,soft=.05,shn=1024,sky=(.062,.072,.145),gnd=(.052,.036,.040),rimcol=(.20,.26,.55),skyA=nightwin(),shr=3.2,aoc=(.3,.8,-.6),aor=3.4,aostr=.8); e.light((-1.35,1.12,-1.45),np.array([1.,.60,.28])*.55*lampk,.08,.004,5.); e.light((2.1,2.3,.9),np.array([1.,.72,.50])*.42*lampk,.3,.0,5.); e.__dict__.update(k); return e
@shot(28.12,32.12)
def s5a(t):
    u=(t-28.12)/4.; cam=Cam((-.42+.30*u,1.12-.02*u,2.30-.75*u),(.10+.08*u,1.10,-1.6),38,focus=3.75-.72*u,ap=.030); e=room_env(t); TN.nice(e,.45); s=Shot(cam,e,exposure=1.25,bloom=.42,vig=.45,knee=1.15); put_room(s,t); outside(s,t)
    br=.5+.5*math.sin(t*1.4); bp=T(WX-.10,.855,-1.345)@RX(-.80); rd=sm(28.3,29.6,t); e.light(xfp(bp,(0,.15,-.02)),GOLD*(.05+.075*rd),.10,.010,1.6); e.light((WX-.45,1.02,-.62),np.array([1.,.70,.42])*.16,.12,.0,1.5)
    g=cast('girl'); hd=.40+.02*br; p=sit(g,0.,.5); w=.06*math.sin(t*1.7); p.update(head=(hd-.10*sm(30.2,31.2,t),.10*math.sin(t*.7),.03*math.sin(t*.9)),lean=.05,face='smile' if t>30.0 else 'open',wL=xfp(bp,(.256,-.026,-.040)),wR=xfp(bp,(-.256,-.026,-.040)),dL=xfd(bp,(-.90,0,.42)),dR=xfd(bp,(.90,0,.42)),nL=xfd(bp,(0,1,0)),nR=xfd(bp,(0,1,0)),gL='book',gR='book',tL=p['tL']+w,tR=p['tR']-w); g.draw(s,T(WX-.10,.531,-1.66),p)
    s.draw(memo('book',bookm),bp@RY(math.pi)@S(1.12),gmat(PAPER,em=.0)); s.draw(memo('bookcover',bookcover),bp@RY(math.pi)@S(1.12),mat(rim=.5,wrap=.45,spec=.5,gloss=26)); pk=lin(30.15,30.85,t); s.draw(_pg(pk),bp@RY(math.pi)@S(1.12),mat(flags=TWO,trans=.5)); tip=sprout(s,.62,t,T(POT[0],POT[1]+.105,POT[2])@S(.72)); orb(s,tip[:3]+np.array([0,.02,0]),.30+.10*pulse(t,.4,2),.011,.006,1.5)
    n=150; r=memo('bk',lambda:rnd(6).uniform(0,1,(n,5))); a=((t-28.2)*(.16+.16*r[:,0])+r[:,1])%1; b=xfp(bp,(0,.05,0)); P=b+np.c_[(r[:,2]-.5)*.34*(1+a*1.2)+.10*np.sin(t*1.3+r[:,3]*9)*a,a*1.15,(r[:,3]-.5)*.22+.10*a]; s.parts.append(parts(P,np.outer(np.sin(a*math.pi)**.8*rd*(.4+.8*r[:,4]),(3.6,2.1,.7))*facefree(s,P),.0075)); s.parts.append(dust(t,60,((-2,.2,-1.8),(2.2,2.2,1.2)),9,(.8,.6,.4),.004))
    s.ly=lambda L,t:(L.line(8,t,960,905,70,out=32.0),L.line(9,t,960,990,70,out=32.0)); return s
def _pg(k): 
    k=round(k*24)/24; return memo(('pg',k),lambda:pagem(k))
def lift(u): return eio(u)
@shot(32.12,36.50)
def s5b(t):
    u=(t-32.12)/4.38; up=ein(lin(34.75,36.5,t),2.); eye=np.array([2.42-.10*u,1.10+.05*u,.86-.12*u]); tg=np.array([1.02-.32*up,.80+.72*up,-.78-.9*up]); cam=Cam(eye,tg,38,focus=lerp(1.80,3.4,up),ap=.022*(1-.5*up)); k=sm(32.7,34.3,t)
    e=room_env(t,0.,keytype=0,keydir=nrm((-.42,.62,-.95)),keycol=(1.15,1.35,2.3),shc=(.8,.8,-.9),shr=3.4,sky=(.045,.058,.14),gnd=(.03,.03,.05)); TN.nice(e,.45,soft=.12,smooth=True); s=Shot(cam,e,exposure=1.35,bloom=.5,vig=.45,knee=1.15); put_room(s,t,.0,.35); outside(s,t)
    pos=np.array([1.12,0,-.42]); hp=np.array([1.475,.735,-.42]); br=.012*math.sin(t*1.5); g=cast('girl'); g.draw(s,T(pos)@RY(math.pi/2),dict(kneel(g,0.),lean=.16+br*.6,head=(.24+.02*math.sin(t*.8),.0,0),face='closed',wL=hp+(0,br*.5,-.0145),wR=hp+(0,br*.5,.0145),nL=(0,0,1.),nR=(0,0,-1.),dL=(.62,.78,0),dR=(.62,.78,0),gL='pray',gR='pray',cL=.02,cR=.02))
    tip=sprout(s,.62,t,T(POT[0],POT[1]+.105,POT[2])@S(.72)); c=hp+np.array([.150,.165,.0]); pw=.10+.40*k; orb(s,c,pw,.015,.010,2.6,lit=.30-.12*k); e.light((1.78,1.02,.02),np.array([1.,.62,.30])*(.11+.05*k),.10,.0,1.7)
    # breath of light rises and leaves through the window
    n=240; r=memo('pry',lambda:rnd(16).uniform(0,1,(n,5))); a=np.clip((t-32.9-r[:,1]*2.6)/(1.7+.5*r[:,0]),0,1); w=np.array([WX+.05,1.75,-2.0]); a2=a*a*(3-2*a); P=c+(w-c)*a2[:,None]+np.c_[np.sin(a*math.pi)*((r[:,2]-.5)*.55+.16),np.sin(a*math.pi)*(.35+.35*r[:,3]),np.sin(a*math.pi)*(r[:,4]-.5)*.4]+np.array([0,.6,-2.2])*(np.clip(a-.96,0,1)*25*.2)[:,None]; s.parts.append(parts(P,np.outer(((a>0)&(a<1))*np.sin(np.clip(a*1.05,0,1)*math.pi)**.6,(4.2,2.5,.9)),.009)); e.light(w+np.array([0,-.1,.25]),GOLD*.8*sm(34.2,35.8,t),.1,.010,2.5)
    s.parts.append(dust(t,60,((-2,.2,-1.8),(2.2,2.2,1.2)),9,(.5,.6,.9),.004)); s.ly=lambda L,t:L.line(10,t,960,985,70,out=35.66,shade=1.8); return s
# ================================================================ eternal plans: the stars join into a tree (36.5 - 43.46)
def _constel():
    r=rnd(44); seg=[]; pts=[]
    def br(p,a,L,dep,b):
        q=p+np.array([math.sin(a),math.cos(a)])*L; seg.append((p,q,b,b+.12+.02*dep,dep)); pts.append((q,b+.13,dep))
        if dep<6:
            for s_ in ((-1,1) if dep else (-1,0,1)): br(q,a+s_*r.uniform(.28,.52)*(1.25 if dep==0 else 1)+r.uniform(-.1,.1),L*r.uniform(.66,.84),dep+1,b+.12)
    br(np.array([0.,0.]),0.02,26.,0,0.); 
    for a,L in ((-1.9,15),(1.95,14),(-2.5,9),(2.6,9)): q=np.array([math.sin(a),math.cos(a)])*L; seg.append((np.zeros(2),q,0,.1,0)); pts.append((q,.1,1))
    return seg,pts
def OVERHOME(): return memo('overhome',lambda:TN.Place(0.,0.,math.atan2(47.,41.),0.)) # over the girl's roof to the hill: -z looks from her home at the tree
@shot(36.50,bar(23),lambda t:8 if t<42.6 else 16)
def s5c(t):
    P=OVERHOME(); seg,pts=memo('constel',_constel); g=.04+.22*eout(lin(36.54,37.0,t))+.20*eout(lin(37.55,38.4,t))+.22*eout(lin(38.78,39.4,t))+.44*eout(lin(39.7,41.4,t),2); dn=ein(lin(41.75,43.46,t),2.4); ap=sm(41.63,42.2,t)
    ty=sm(36.5,38.6,t); eye=np.array([0,1.4+3.*math.sin(dn*math.pi)*.6+2.*dn,101-70.*dn]); el=lerp(.105,.262,ty); tg=eye+np.array([0,math.tan(el),-1.])*100*(1-dn)+(np.array([0,7.,0])-eye)*dn; cam=Cam(eye+shake(t,.10*dn),tg,lerp(48,44,ty)+4*dn,focus=100); e=TN.night_env(P,shc=(0,-4,40*(1-dn)),shr=75,fogd=.0016)
    s=Shot(cam,e,exposure=1.12,bloom=.50,vig=.42,knee=1.15); TN.draw(s,P,t,[(0,1,101),(0,3,60),(0,4,31)],night=1.,tree=None,lamplight=0,hi=30,mid=85,stream=False); TN.put_ruin(s,P); TN.put_tree(s,P,t,'green',1.2,1.1+1.6*dn,.02+.03*dn,P.M@S(TN.YOUNG),TN.YOUNG,1.7); e.light((0,7.5,0),np.array([1.,.62,.26])*(26+90*dn),2.,.003,60.); e.light(P.loc((TN.HOME[0],-4.6,TN.HOME[1])),GOLD*5,.6,.0012,16.)
    s.parts.append(stars(t,1500,5,420,eye=cam.eye,lo=0.,s=1.1)); Z=-230.; C0=np.array([0,40.,Z]); sc=1.34
    pr=ap; L=[]; PT=[]
    for (p,q,b0,b1,d) in seg:
        k=clamp((g-b0)/(b1-b0)); 
        if k<=0: continue
        a=np.array([*(p*sc),0])+C0; b=np.array([*(q*sc),0])+C0; b=a+(b-a)*k; I=(1.-.10*d)*(1.25+.15*pulse(t,.7,4)); f=1-sm(.0,.5,ap*1.3-(p[1]+10)/130*.3); cc=np.array([1.7,1.15,.55])*I*(1-.0*f); L.append([*a,*b,*(cc*(1-dn)),*(cc*(1-dn)),.22,.75])
    for q,b,d in pts:
        k=sm(b-.02,b+.05,g); tw=.8+.2*math.sin(t*3+q[0]); pp=np.array([*(q*sc),0])+C0; PT.append([*pp,*(np.array([7,5,2.8])*(1.2-.12*d)*(.12+.88*k)*tw*(1+.9*sm(b-.02,b+.03,g)*math.exp(-max(g-b-.03,0)/.10))),(1.25-.10*d),0,0])
    if L: s.lines.append(np.array(L,f4))
    s.parts.append(np.array(PT,f4))
    # the prayer still rising from the little house
    n=170; r=memo('ris',lambda:rnd(18).uniform(0,1,(n,4))); a=((t-35.5)*.28*(1+.4*r[:,0])+r[:,1])%1; P=np.c_[(r[:,2]-.5)*2.6*(1-a)+np.sin(a*6+r[:,3]*6)*2.*a,-2.2+a*44,60-a*110]; s.parts.append(parts(P,np.outer(np.sin(a*math.pi)*(1-ap),(5,3,1.1)),.11+.12*a))
    # at the build everything pours down the trunk to the sprout
    if ap>0:
        n=900; r=memo('pour',lambda:rnd(19).uniform(0,1,(n,5))); Q=memo('pourq',lambda:np.array([q for q,_,_ in pts])); i=(r[:,0]*len(Q)).astype(int); st=41.65+.85*r[:,1]; a=np.clip((t-st)/(.95*(1.1-.2*r[:,2])),0,1); a=a**2.0; A=np.c_[Q[i]*sc,np.zeros(n)]+C0; M_=np.array([0,44.,-190.])*1.; E_=np.array([0.,7.,0.]); P=(1-a)[:,None]**2*A+(2*a*(1-a))[:,None]*M_+(a*a)[:,None]*E_; s.parts.append(parts(P,np.outer(((a>0)&(a<1))*1.,(9,5.4,2.)),.16+.9*(1-a)))
        orb(s,(0,7.,0),3.6*dn,.26,.02,60.)
    s.ly=lambda L_,t:L_.line(11,t,960,985,72,out=41.4); s.post['fade']=0.; return s
