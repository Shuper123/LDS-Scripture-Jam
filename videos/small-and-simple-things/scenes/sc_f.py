from film import *
from sc_a import _xfi,flowers5,scaled,eback_v,sprout,night_sky,hold
from sc_c import word3,greatwords,ringwave,heart,bun_,can,candle,flame
from stage import apart,scatter,cKDTree
from sc_e import water,flotm,traveler,traveler2,father,lanm,CLAP
from sc_d import mixp,IDLE,pates
from people import sit,perch,kneel,Box,plant
from stage import inhand,palmto,stops,Steps,together
import town as TN
def mirror(P,k=.5): q=P.copy(); q[:,1]*=-1; q[:,3:6]*=k; q[:,8]=1; return q
def kv(t,pts): return np.array(spline(t,[(a,np.array(b,float)) for a,b in pts]),float)
# ================================================================ the bridge: a path of small lights draws a heart (143.1 - 156.2)
HK=.62; STEPS=[(143.68,9.0),(145.49,7.4),(147.31,5.8),(149.07,4.2),(150.05,2.9),(150.86,1.8),(151.76,.7)]; TIN=156.23
def hpath():
    a=np.linspace(.0,math.pi,900); x=16*np.sin(a)**3; y=13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a); P=np.c_[x*HK,-(5-y)*HK]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=44; q=np.linspace(0,s[-1],n); X=np.interp(q,s,P[:,0]); Z=np.interp(q,s,P[:,1]); return np.r_[np.c_[X,0*X,Z],np.c_[-X[1:-1],0*X[1:-1],Z[1:-1]]],np.r_[q/s[-1],q[1:-1]/s[-1]]
def gpos(t):
    z=10.5; y=0.; 
    for ts,zz in STEPS:
        u=lin(ts-.46,ts,t); 
        if u<=0: break
        y=1.12*u*(1-u) if u<1 else 0.; z0=z; z=lerp(z0,zz,.75*u+.25*eio(u)); 
        if u<1: break
    return z,y,u
def note_(): return memo('note2',lambda:merge([rbox(.22,.155,.012,.004,'#fff6e4',em=.5),extrude([np.array([(-.11,.078),(.11,.078),(0,-.01)])],.016,'#f0dcc0','#d8c0a0',em=.35),sphere(.018,10,8,'#e8483f',em=.5).xf(T(0,-.005,.01))]))
def deepsky(): return sky('deep',lambda d: grad(d,[(-.2,'#0a1030',.35),(0,'#101a44',.42),(.10,'#0c1438',.40),(.4,'#070c26',.40),(1,'#04071a',.4)])+np.clip(fbm(d[:,0]*2.,d[:,1]*2.,d[:,2]*2.,5)-.52,0,1)[:,None]*hexc('#5a4ab0')*.35)
@shot(143.12,TIN,8)
def s15(t):
    gz,gy,u=gpos(t); grow=sm(150.8,156.2,t); eye=kv(t,[(142.9,(.95,.66,13.5)),(146.2,(1.45,.80,10.1)),(149.2,(2.2,1.75,8.6)),(151.2,(1.9,5.6,9.6)),(152.6,(.6,20.,3.5)),(153.5,(0,30.5,-4.45)),(155.2,(0,29.6,-4.6))]); tg=kv(t,[(142.9,(.12,.64,9.8)),(146.2,(.0,.70,7.2)),(149.2,(-.1,.62,3.4)),(151.2,(0,.2,-1.5)),(152.6,(0,0,-4.3)),(153.5,(0,0,-4.62)),(155.2,(0,0,-4.62))]); pl=ein(lin(155.25,TIN+.02,t),2.8); eye=eye*(1-pl)+np.array([0,.05,-4.6])*pl; upk=sm(149.6,152.8,t)*3.
    roll=math.pi*eio(lin(153.45,155.45,t)); cam=Cam(eye+shake(t,.05*sm(155.6,156.2,t)),tg,lerp(40,47,sm(150,153,t)),roll=roll,focus=float(np.linalg.norm(eye-np.array([0,.4,gz]))) if t<152 else float(eye[1]),ap=.030*(1-sm(149.5,152.,t))+.001,up=(0,1,-upk))
    kf_=1-sm(149.8,151.6,t); e=Env(keydir=nrm((-.4,.8,.35)),keycol=(.13*kf_,.17*kf_,.36*kf_),soft=.2,smooth=True,fillcol=(.03*kf_,.035*kf_,.07*kf_),filldir=nrm((.3,.3,1.)),sky=(.020,.027,.065),gnd=(.01,.012,.026),rimcol=(.16,.20,.42),shc=(0,.4,gz),shr=4.,skyA=deepsky(),hasrefl=1,refl=.5,wdeep=(.003,.005,.014),wshal=(.006,.010,.024),wamp=.020,wscale=.8,wrefl=1.0,fogd=.0009,fogcol=(.030,.040,.095),fogsun=(.03,.04,.09),aon=512); s=Shot(cam,e,exposure=1.2+.25*grow,bloom=.55,vig=.55); up_=1-sm(150.7,152.2,t); TN.draw(s,TN.place('water'),t,[(0,1,9)],night=1.,lit=.26,lk=1.9,em=.16,hi=30.,mid=110.,lamplight=0,treemat=dict(lm=3.2),streammat=dict(rim=.05)) # the still lake before the town: the tree shines on its hill beyond her; the mouth of the stream lies as dark as the lake
    s.parts+=[mirror(q,.17*up_) for q in s.parts] if up_>0 else []   # the lake sees only solid things by itself: give it the lights in the tree and the street lamps too
    st=stars(t,1100,4,400,eye=(eye[0],0,eye[2]),lo=.02,a=.9); s.parts.append(st); s.parts.append(mirror(st,.35*up_)) if up_>0 else None   # their mirror images fade as we rise above the lake
    fl=flotm(); H_=hitd(t,154.42,.35); P,q=memo('hpath',hpath); ti=151.62+q*1.82; k=eback_v((t-ti)/.24)*np.clip((t-ti)/.10,0,1); hot=np.exp(-np.maximum(t-ti,0)/.35)*(t>ti)
    M=insts(P+[0,.02,0],.95*np.maximum(k,1e-5),q*40,np.outer(.8+1.5*hot+.4*H_,(1,1,1))); s.draw(fl,M,mat(flags=TWO|NOSH,em=.40,trans=.6)); g=np.clip(k,0,1)*(.8+1.6*hot+.5*H_+.08*grow*pulse(t,.35,1)); G_=parts(P+[0,.16,0],np.outer(g,(4.6,2.6,.95)),.30); s.parts.append(G_); s.parts.append(mirror(G_,.45))
    for i,(ts,z) in enumerate(STEPS):
        a=t-ts+.33; kk=eback(lin(0,.36,a),2.)*sm(0,.15,a)   # it opens over a few frames, never in one
        if kk<=0: continue
        ht=hitd(t,ts,.35); on_=sm(ts-.25,ts,t)*(1-(sm(STEPS[i+1][0]-.40,STEPS[i+1][0]-.10,t) if i<len(STEPS)-1 else 0)) # while she stands on a light it is low and soft, so that we see her shoes on it
        s.draw(fl,T(0,.02-.03*ht,z)@RY(i*.7)@S(max(kk,1e-4)*1.05),mat(flags=TWO|NOSH,em=.40+(.5-.3*on_)*ht,trans=.6)); o=parts(np.array([[0,lerp(.16,.06,on_),z]]),np.array([4.6,2.6,.95])*((.8*min(kk,1)+1.3*ht)*(1-.74*on_)),lerp(.32,.40,on_)); s.parts.append(o); s.parts.append(mirror(o,.45)); 
        if abs(z-gz)<4.5 and t<153: e.light((0,.30,z),GOLD*(.40*min(kk,1)+.75*ht),.14,.006,5.)
        if t>ts: e.rings.append((0,z,.25+1.35*(t-ts),.30*math.exp(-(t-ts)*.9),.10+.05*(t-ts),2.2*math.exp(-(t-ts)*1.4)))
    if t<144.6: e.rings.append((0,9.0,.12+1.35*(t-143.08),.34*math.exp(-(t-143.08)),.08+.05*(t-143.08),2.6*math.exp(-(t-143.08)*1.2)))
    if t>153.45: [e.rings.append((0,-4.6,1+9*(t-b),.25*math.exp(-(t-b)),.4,.7*math.exp(-(t-b)*1.1))) for b in (153.51,154.42,155.35) if t>b]
    e.rings=e.rings[-14:]; lk=sm(149.6,151.,t); dip=-.03*max([hitd(t,ts,.35) for ts,_ in STEPS]+[0])*(gy<.02)
    # she hops from light to light like over stones in a brook: knees bend, arms go back, she leaps with one leg first, lands softly and finds her balance
    i=min(sum(t>ts+.05 for ts,_ in STEPS),len(STEPS)-1); x=(1,-1)[i%2]; fly=4*u*(1-u) if 0<u<1 else 0.; W_=[t-ts for ts,_ in STEPS]; soft=lambda w: sm(-.03,.05,w)*(1-sm(.08,.40,w))   # where the hops follow each other quickly, one landing goes over into the next crouch
    cr=sum(sm(-.70,-.50,w)*(1-sm(-.46,-.36,w)) for w in W_); ld=sum(soft(w) for w in W_); air=sum(sm(-.48,-.32,w)*(1-sm(.02,.36,w)) for w in W_); bal=.05*sum(math.sin(w*11)*soft(w) for w in W_); n_=max(cr+air,1.); cr,air=cr/n_,air/n_; g_=1-cr-air
    arm=lambda sd: tuple(np.array(IDLE['h'+('L' if sd>0 else 'R')])*g_+np.array([sd*.24,.66,-.10])*cr+np.array([sd*.43,1.00-.14*ld+sd*bal,.08])*air)
    cast('girl').draw(s,T(0,.168+gy+dip,gz)@RY(math.pi+(.55-.45*lk)),dict(IDLE,hip=-.09*cr-.085*ld,head=(.34-.60*lk-.10*cr,-.20*(1-lk),.05*math.sin(t*1.3)),face='open' if t<146 else 'smile' if t<150.8 else 'wow',lean=.05+.12*cr+.07*fly+.06*ld,sway=.5*bal,hL=arm(1),hR=arm(-1),gL='open' if air>.5 else 'relax',gR='open' if air>.5 else 'relax',fL=(.10,.05*fly,(.21 if x>0 else -.21)*fly),fR=(-.10,.05*fly,(-.21 if x>0 else .21)*fly),tL=(-.2 if x>0 else .6)*fly,tR=(.6 if x>0 else -.2)*fly))
    for (ts,z,sd,ob) in ((143.68,9.,-1,0),(145.49,7.4,1,1),(147.31,5.8,-1,2)):   # what stands to her right is gone before she leaps, or it would pass in front of her legs
        a=t-ts-.05; 
        if not 0<a<2.2: continue
        kk=eback(lin(0,.38,a))*sm(0,.15,a)*(1-(sm(.90,1.28,a) if sd>0 else sm(1.5,2.1,a))); p=np.array([(.53 if sd>0 else -.46)+sd*.06*a,.34+.40*eout(a/2.),z+.10]); m=(note_(),memo('bunI',bun_),memo('hrt',heart))[ob]; s.draw(m,T(p)@RY(-.2*sd+.5*math.sin(a*2))@S((1.25,1.35,.15)[ob]*max(kk,1e-4)),mat(em=(.015,.03,.05)[ob],rim=.5,spec=.3)); s.parts.append(part(p,np.array([.5,.28,.11])*kk,.42))
    g2=sm(153.4,156.2,t)
    if g2>0:
        def inh():
            r=rnd(155); q=P[:,[0,2]]; o=np.r_[q[:44],q[44:][::-1]].astype(np.float32).reshape(-1,1,2); L=[]; 
            while len(L)<620:
                x,z=r.uniform(-10.2,10.2),r.uniform(-13.6,4.6)
                if cv2.pointPolygonTest(o,(float(x),float(z)),False)>0: L.append((x,z,r.rand(),r.rand()))
            return np.array(L)
        r=memo('inh',inh); yy=(r[:,2]*2.5+t*.35*(.5+r[:,3]))%2.5; s.parts.append(parts(np.c_[r[:,0],yy,r[:,1]],np.outer(g2*(.3+r[:,3])*np.sin(yy/2.5*math.pi),(4.2,2.5,.9)),.07+.07*r[:,3])); e.light((0,1.6,-4.6),GOLD*22*g2**2,1.5,0.,26.)
    wh=ein(lin(155.45,TIN,t),2.0); s.post['exposure']*=1+1.9*wh; s.post['bloom']+=.5*wh
    s.ly=lambda L,t:(L.line(41,t,455,392,92,out=144.75),L.line(42,t,1400,470,92,out=146.5),L.line(43,t,440,250,92,out=149.4),L.line(44,t,1400,520,84,out=151.2),L.line(45,t,960,960,76,out=153.2),L.line(46,t,960,585,84,out=156.7,shade=1.9)); return s
# ================================================================ through the water: the world in glory (156.2 - 158.0)
def glorysky(): return sky('glory',lambda d: grad(d,[(-.3,'#b08a70',.6),(0,'#ffc868',.72),(.06,'#ffa070',.62),(.15,'#e87aa8',.46),(.30,'#7a78d8',.38),(.55,'#2f62c8',.36),(1,'#1c48a0',.36)])+cosdir(d,(0,.22,-1))**16*hexc('#ffdc90')*.50+np.clip(fbm(d[:,0]*2.2,d[:,1]*6,d[:,2]*2.2,6)-.47,0,1)[:,None]*hexc('#ffd0c8')*.95)
GLORY=lambda:memo('gloryp',lambda:TN.Place(0.,0.,math.radians(150),0.)) # behind the hill, looking over the tree and the town to the lake
def glory_env(P,**k): b=dict(keydir=nrm((-.55,.60,.42)),keycol=(2.05,1.38,.80),sky=(.23,.24,.40),gnd=(.12,.10,.07),rimcol=(.8,.6,.45),fogd=.0011,fogcol=(.46,.34,.42),fogsun=(.95,.60,.40),sund=nrm((0,.22,-1)),skyA=glorysky(),wdeep=(.05,.06,.12),wshal=(.12,.12,.18),sunhalo=.0); b.update(k); return TN._envk(P,(0,1,0),b)
def folk(i,lo=False,sits=False):
    """one of the townspeople seen from afar: the same round-headed people as everyone else, in few triangles"""
    r=rnd(700+i); sk=SK[(i*3+1)%5]; C_=['#f2b233','#2a7f8e','#a678c4','#58a86a','#c8483f','#4a78b8','#e88a9a','#d8b07a','#8a6a48','#e8703a','#5a8a7a','#8a4a6a','#f0dcc0','#3f5a8a']; H=['#5a3018','#20151a','#cfc7d4','#1c1214','#7a3418','#cfc7bd','#3a2418','#a86a30']; c=C_[i%14]; hc=H[(i*5)%8]; st=i%8; n=9 if lo else 16; P=[]
    long=st in (1,2,6); hem=.06 if long else .17; leg=['#3b4a7a','#4a3a3a','#5a5a68'][i%3]; shoe=lambda x,z: sphere(1,8,5,'#3a2a24' if i%3 else '#e8e0d0').xf(T(x,.035,z)@S(.056,.042,.088))
    if not sits: P.append(lathe([(0,hem+.012),(.20 if long else .19,hem),(.222,hem+.03),(.200,.32),(.168,.52),(.152,.70),(.126,.82),(.074,.885),(0,.90)],n,c))
    for sx in (-1,1):
        if not sits: P.append(shoe(sx*.075,.03))
        if not long and not sits: P.append(cyl(.048,.046,.20,6,leg).xf(T(sx*.075,.04,0)))
        P.append(tube([(sx*.118,.815,0),(sx*.215,.69,.07),(sx*.085,.665,.245)],.044,5 if lo else 7,col(c)*.94)); P.append(sphere(.042,7 if lo else 9,5 if lo else 7,sk).xf(T(sx*.055,.668,.268)))
        if not lo: P+=[sphere(.021,8,6,'#20120f').xf(T(sx*.076,1.112,.192)@S(1,1.25,.6)),sphere(.036,8,6,sk).xf(T(sx*.205,1.085,-.01)),sphere(.034,8,6,'#e88a78').xf(T(sx*.118,1.052,.165)@S(1,.7,.35))]
    P.append(sphere(.212,10 if lo else 20,7 if lo else 13,sk).xf(T(0,1.095,0)))
    if not lo: P+=[sphere(.030,9,7,sk).xf(T(0,1.072,.214)),tube([(-.045,1.012,.196),(0,.996,.204),(.045,1.012,.196)],.0075,4,'#8a3a30')]
    if not long or st==6: P.append(lathe([(.095,.862),(.128,.885),(.120,.918),(.088,.935)],n,C_[(i*3+5)%14]))
    k=(10,6) if lo else (20,12); cap=lambda rr,y,z,rx,y0=-.08: sphere(rr,*k,hc,y0=y0).xf(T(0,y,z)@RX(rx))
    if st in (0,): P.append(cap(.226,1.106,-.022,-.42))
    elif st==1: P+=[cap(.226,1.106,-.022,-.42),sphere(.080,9,7,hc).xf(T(0,1.315,-.085))]
    elif st==2: P+=[cap(.228,1.108,-.020,-.40),sphere(1,*k,hc).xf(T(0,1.045,-.062)@S(.235,.200,.185))]
    elif st==3: P+=[cap(.226,1.106,-.022,-.42)]+([] if lo else [sphere(.060,7,5,hc).xf(T(.205*math.cos(a)*math.cos(e),1.12+.215*math.sin(e),-.03+.205*math.sin(a)*math.cos(e))) for a,e in [(j*TAU/9,.35) for j in range(9)]+[(j*TAU/6+.3,.95) for j in range(6)]])
    elif st==4: hc2=C_[(i*5+2)%14]; P+=[cap(.226,1.104,-.024,-.42),sphere(.236,*k,hc2,y0=.10).xf(T(0,1.120,-.012)@RX(-.20)),lathe([(.222,1.128),(.248,1.150),(.244,1.182),(.222,1.19)],n,col(hc2)*1.15).xf(T(0,1.13,0)@RX(-.20)@T(0,-1.13,0)),sphere(.052,8,6,'#fff2dc').xf(T(0,1.372,-.062))]
    elif st==5: P+=[cap(.226,1.106,-.022,-.42),sphere(1,*k,hc).xf(T(0,.985,.100)@S(.135,.115,.115))]
    elif st==6: P+=[cap(.226,1.106,-.022,-.42),*[tube([(sx*.19,1.04,-.02),(sx*.225,.92,.02),(sx*.215,.80,.05)],.034,5 if lo else 7,hc) for sx in(-1,1)]]
    else: P+=[cap(.226,1.104,-.024,-.42),lathe([(0,1.32),(.16,1.30),(.236,1.225),(.225,1.19),(0,1.20)][::-1],n,'#6a5a48'),lathe([(0,0),(.12,0),(.115,.018),(0,.02)],n,'#5a4a3a').xf(T(0,1.185,.175)@RX(.18)@S(1.1,1,.9))]
    if sits: # on a bench .24 high: the body lower, the knees over the edge of the seat
        y=.205; P=[merge(P).xf(T(0,-.12,0)),lathe([(0,y+.006),(.19,y),(.215,y+.03),(.203,y+.13),(.172,y+.25),(.152,.58),(.126,.70),(.074,.765),(0,.78)],n,c)]
        for sx in (-1,1): P+=[tube([(sx*.078,y+.052,.03),(sx*.085,y+.055,.14),(sx*.085,y+.045,.205),(sx*.085,y-.02,.222),(sx*.085,.05,.222)],.050 if not long else .062,6,c if long else leg),shoe(sx*.085,.25)]
    return merge(P)
def put_crowd(s,P,yaw,h,t,sc=1.,bob=.05,mt=None,sits=False):
    """many people at once; those near the camera are drawn finely. sits: on benches .24 high whose front edge is .14 in front of them"""
    F=memo(('folk',sits),lambda:[[folk(i,l,sits) for i in range(14)] for l in (False,True)]); y=bob*np.abs(np.sin(t*4.2+h*9)); Q=P+np.c_[0*y,y,0*y]; sc=np.broadcast_to(np.asarray(sc,float),len(P)); d=np.linalg.norm(Q-s.cam.eye,axis=1); ix=np.arange(len(P)); kd=(ix*5+ix//14*3)%14
    for l,far in enumerate((d<34,d>=34)):
        for k in range(14): i=(kd==k)&far&(sc>1e-4); s.draw(F[l][k],insts(Q[i],sc[i],yaw[i],1.,h[i]),CL if mt is None else mt) if i.any() else None
@shot(TIN,158.02,lambda t:24 if t<157. else 9)
def s16a(t):
    P_=GLORY(); a=t-TIN; u=lin(0,1.79,a); R_=lerp(38,63,eout(u,2)); cam=Cam(np.array([math.sin(.30*u-.1)*R_,lerp(4.4,21.,eout(u,2.0)),math.cos(.30*u-.1)*R_])+shake(t,.16*hitd(t,TIN,.35)),(0,lerp(13.5,8.6,u),0),lerp(70,54,eout(u)),roll=.10*(1-eout(u)),focus=R_,ap=.02); e=glory_env(P_,shc=(0,6,8),shr=52); e.light((0,17,0),GOLD*22,3.,.0010,80.); q=cam.px((0,17,0),1,1); s=Shot(cam,e,exposure=.80+.45*math.exp(-a/.45)+.02*pulse(t,.3,1),bloom=.40+.25*math.exp(-a/.5),vig=.40,contrast=1.05,rays=.14,rx=float(q[0])/16*9+.5*(1-9/16),ry=float(q[1])-.1,rthr=1.0)
    TN.draw(s,P_,t,[(0,5,40),(3,20,60)],night=.10,lit=.16,tree='blossom',lk=.85+.08*pulse(t,.4,1),em=.015,hi=34.,mid=100.,mtint=(1.05,.86,.92)); TN.grass(s,P_,(0,30.),24.,2600,31,flowers=420,pw=.5,h=1.1)
    n=1000; r=memo('glc',lambda:(lambda q:(q[:,0],q[:,1],rnd(162).rand(len(q))))(scatter(n,lambda r,m:(lambda a,d:np.c_[np.cos(a)*d,np.sin(a)*d])(r.uniform(0,TAU,m),10.2+34*r.rand(m)**.85),.92,lambda p:math.hypot(p[0]+3.8,p[1]-37.8)>6.0 and not(p[1]>30 and abs(p[0]+.10*p[1])<4.6),162))); x,z=r[0],r[1]; rd_=np.hypot(x,z); P=np.c_[x,P_.h(x,z),z]; put_crowd(s,P,np.arctan2(-x,-z),r[2],t,1.30,.16); s.parts.append(parts(P+np.c_[-x/rd_*.35,0*x+.90,-z/rd_*.35],np.outer(.7+.3*np.sin(t*6+r[2]*40),(3.0,1.75,.6)),.13))
    m=1700; rr=memo('pet',lambda:rnd(163).uniform(0,1,(m,6))); b=a+.2; P=np.c_[(rr[:,0]-.5)*92,(rr[:,1]*40-b*(1+2*rr[:,2]))%40-6,(rr[:,3]-.5)*92]; P[:,0]+=np.sin(t*1.3+rr[:,4]*9); nr_=np.linalg.norm(P-cam.eye,axis=1)>11; s.draw(LEAFQ,insts(P,(.18+.16*rr[:,5])*np.where(nr_,1,1e-4),t*2+rr[:,4]*9,np.where((rr[:,2]>.5)[:,None],(1.,.62,.72),(1.,.86,.55)),0,up=np.c_[np.sin(t*2+rr[:,4]*9),np.cos(t*1.7+rr[:,0]*9),np.sin(t*2.3+rr[:,1]*9)]),mat(flags=TWO,trans=.8,wrap=.5))
    ringwave(s,t,TIN,v=66,life=1.4,w=.26,P=P_); s.ly=lambda L,t:(L.line(46,t,960,960,84,out=157.1,shade=1.9),L.line(47,t,150,500,78,al='l',out=164.3,shade=2.0)); return s
# ================================================================ quiet: all of it, inside one drop (158.0 - 165.15)
TDR=bar(90)
def _img():
    a=cv2.GaussianBlur(cv2.imread(f'{VDIR}/assets/glory.png'),(0,0),1.1)[:,:,::-1].astype(np.float32)/255; return a**2.5*.52
def dropm():
    nr,na=300,560; r=np.linspace(0,1,nr)**.85; a=np.linspace(0,TAU,na,endpoint=False); R,A=np.meshgrid(r*math.pi*.5,a,indexing='ij'); n=np.stack([np.sin(R)*np.cos(A),np.sin(R)*np.sin(A),np.cos(R)],-1).reshape(-1,3); F=[]; i,j=np.meshgrid(np.arange(nr-1),np.arange(na),indexing='ij'); i,j=i.ravel(),j.ravel(); p=lambda i,j:i*na+j%na; F=np.r_[np.c_[p(i,j),p(i+1,j),p(i+1,j+1)],np.c_[p(i,j),p(i+1,j+1),p(i,j+1)]]; return n,Mesh(vtx(n,n),F)
def dropcol(n,wob=0.,fl=0.):
    I=memo('gimg',_img); H_,W_=I.shape[:2]; r=np.hypot(n[:,0],n[:,1]); k=.40+.085*r**2; u=.5-n[:,0]*k*(1+wob); v=.50+n[:,1]*k*(1-wob)*1.0; U=np.clip(u,0,1)*(W_-1.001); V=np.clip(1-v,0,1)*(H_-1.001); V=(H_-1.001)-V; x0=U.astype(int); y0=V.astype(int); fx=(U-x0)[:,None]; fy=(V-y0)[:,None]; c=(I[y0,x0]*(1-fx)+I[y0,x0+1]*fx)*(1-fy)+(I[y0+1,x0]*(1-fx)+I[y0+1,x0+1]*fx)*fy
    c=c*1.12*(1-.80*np.clip((r-.80)/.20,0,1)**1.5)[:,None]; h=np.exp(-(((n[:,0]+.46)/.13)**2+((n[:,1]-.52)/.085)**2)**2)*2.4+np.exp(-(((n[:,0]+.30)/.03)**2+((n[:,1]-.68)/.03)**2))*1.5; cr=np.exp(-((r-.90)/.05)**2)*np.clip(n[:,0]*.5-n[:,1]*.8,0,1)*1.6; return c+h[:,None]*np.array([1,.98,.92])+cr[:,None]*np.array([1.,.86,.55])
def leafbig():
    nu,nv=61,150; v=np.linspace(0,1,nv); u=np.linspace(-1,1,nu); U,V_=np.meshgrid(u,v,indexing='ij'); w=.62*np.sin(math.pi*np.clip(V_,0,1)**.78)**.85*(1-.12*V_)+.0; X=U*w; Y=V_*3.4; Z=.16*np.abs(U)**1.4*w*1.6-.55*(V_-.2)**2+.015*np.sin(V_*34-np.abs(U)*9); vein=np.exp(-(U/.045)**2)+.75*np.exp(-((((V_*13-np.abs(U)*3.2)%1)-.5)/.085)**2)*(np.abs(U)<.94); fine=np.abs(np.sin(X*34+Y*9)*np.sin(Y*31-X*8))**.5; w=w*(1+.030*np.sin(V_*95)); X=U*w; c=hexc('#3f8f4e')*(.58+.34*V_[...,None])*(.80+.26*fine[...,None])*(1+.16*(fbm(X*5,Y*5,0*X,4)[...,None]-.5))+vein[...,None]*hexc('#bcd98a')*.34; m=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,0,1),c.reshape(-1,3)),grid_faces(nu,nv)); 
    from world import _renorm
    _renorm(m); return m
def macrosky(): return sky('macro',lambda d: grad(d,[(-.5,'#2a5a3a',.55),(-.12,'#5a9a5a',.62),(.02,'#f0d890',.78),(.16,'#f5b8a0',.70),(.4,'#b0a8e0',.62),(1,'#7a9ae0',.6)])+np.clip(fbm(d[:,0]*3,d[:,1]*3,d[:,2]*3,3)-.45,0,1)[:,None]*hexc('#ffe0a0')*.8)
@shot(158.02,TDR,8)
def s16b(t):
    u=lin(158.02,164.6,t); fa=max(0,t-164.42); fy=-2.1*fa*fa-.6*fa; str_=sm(163.2,164.42,t)*(1-sm(164.42,164.52,t)); cam=Cam((-.74+.16*u,.06+.05*math.sin(t*.4)+fy*.82,4.45-.95*eio(u)),(-.68+.28*u,.0+fy*.88,0),30,focus=4.0-.95*eio(u)+.12,ap=.11); e=Env(keydir=nrm((.35,.55,-.55)),keycol=(2.6,2.2,1.3),sky=(.36,.42,.44),gnd=(.16,.22,.12),rimcol=(.9,.9,.6),shc=(.3,.5,0),shr=3.2,skyA=macrosky(),skygain=.95,fogd=0.,ao=False); s=Shot(cam,e,exposure=.92,bloom=.42,vig=.45)
    sw=.012*math.sin(t*1.5)+.05*hitd(t,164.42,.5)*math.sin((t-164.42)*16); M=T(.36,.515+.03*hitd(t,164.42,.7)*math.cos((t-164.42)*14)-.03*str_,-.02)@RZ(-.62+sw)@RX(.50); s.draw(memo('lfb',leafbig),M,mat(flags=TWO,trans=.66,wrap=.45,spec=.5,gloss=40,rim=.4,namp=.10,nscale=9)); s.draw(memo('lfb',leafbig),T(-2.9,1.25,-2.2)@RZ(-1.9)@RX(.3)@S(1.1),mat(flags=TWO,trans=.50,wrap=.4)); s.draw(memo('lfb',leafbig),T(2.1,-2.0,-1.6)@RZ(.6)@RX(-.2)@S(1.05),mat(flags=TWO,trans=.50,wrap=.4))
    n,m=memo('dropm',dropm); w=.022*math.sin(t*5.2)*(.4+hitd(t,160.35,.7)+hitd(t,158.05,.7)); rr=.47; sy=1+w+.22*str_; sx=(1-w)*(1-.07*str_); V=m.V; top=np.clip((n[:,1]-.45)/.55,0,1); neck=top**2.2; V[:,0]=.34+n[:,0]*rr*sx*(1-.55*neck*(fa<=.02)); V[:,1]=-.02+fy*1.-.10*str_+n[:,1]*rr*sy+(.16+.10*str_)*neck*(fa<=.02); V[:,2]=n[:,2]*rr*sx*(1-.55*neck*(fa<=.02)); V[:,3:6]=n; V[:,6:9]=np.clip(dropcol(n,w),0,4); m.update(); s.draw(m,I4,mat(flags=UNLIT|NOSH))
    r=memo('bok',lambda:(lambda r:np.c_[r.uniform(-9,9,90),r.uniform(-5,5,90),r.uniform(-15,-7,90),r.uniform(.25,.62,90),r.rand(90),r.rand(90)])(rnd(158))); c=np.where((r[:,4]>.55)[:,None],(1.1,.75,.32),np.where((r[:,4]>.3)[:,None],(.45,.75,.35),(1.0,.55,.55)))*(.10+.22*r[:,5])[:,None]; P=r[:,:3].copy(); P[:,0]+=.2*np.sin(t*.3+r[:,4]*9); s.parts.append(parts(P,c*(1+.3*np.sin(t+r[:,5]*9))[:,None],r[:,3],1.)); s.parts.append(dust(t,60,((-2,-1.5,-1.2),(2,1.5,1.4)),59,(1.3,1.0,.5),.006))
    for x,y,q in ((-.10,1.02,.035),(.62,.98,.05),(.02,1.5,.028),(.95,1.52,.045)): s.draw(memo('dew',lambda:sphere(1,16,10,'#eaf6ff')),M@T(x*.5-.2,y*.9,.05)@S(q),mat(spec=2.,gloss=90,rim=1.6,wrap=.6,flags=NOSH))
    s.ly=lambda L,t:(L.line(47,t,150,500,78,al='l',out=164.3,shade=2.0),L.line(48,t,150,606,78,al='l',out=164.3,shade=2.0),L.line(49,t,960,950,80,out=167.1,shade=2.1)); return s

# ================================================================ the drop lands: colour runs through a grey world (165.15 - 172.0)
UPMAIN=lambda:memo('upmain',lambda:TN.Place(0.,143.,0.,TN.LOW)) # where Main Street meets the lake, looking up it to the tree
def greysky(): return sky('greysky',lambda d: grad(d,[(-.3,'#8a8c98',.5),(0,'#b4b6c4',.62),(.2,'#9a9cb0',.52),(1,'#5a5c74',.42)])*(.75+.55*fbm(d[:,0]*2.2,d[:,1]*6,d[:,2]*2.2,5))[:,None])
def bowsky():
    ax=nrm((-.42,-.20,-1))
    def f(d):
        a=np.degrees(np.arccos(np.clip(d@ax,-1,1))); c=grad(d,[(-.3,'#a8c898',.6),(0,'#ffe2b0',.82),(.08,'#a8d8f0',.80),(.3,'#5aa8ec',.70),(1,'#2a6ad0',.62)])+np.clip(fbm(d[:,0]*2.2,d[:,1]*6,d[:,2]*2.2,6)-.50,0,1)[:,None]*2.4*hexc('#fffaf0'); hue=np.clip((a-36.5)/6.5,0,1); B=np.array([[.5,.2,1.],[.15,.45,1.],[.1,.9,.5],[1.,.95,.15],[1.,.5,.1],[1.,.12,.12]]); k=hue*5; i=np.clip(k.astype(int),0,4); q=(k-i)[:,None]; w=(np.clip((a-36.)/1.2,0,1)*np.clip((43.6-a)/1.2,0,1))[:,None]*np.clip(d[:,1:2]*6+.15,0,1); return c*(1-.10*w)+(B[i]*(1-q)+B[i+1]*q)*w*.30
    return sky('bow',f)
VZ=12.5
def zcam(a): return 4.3-VZ*(a-.5*(1-math.exp(-a/.5)))
@shot(TDR,172.02,lambda t:20 if 165.6<t<168.4 else 8)   # more on the run up the street
def s17(t):
    """the drop lands at the foot of Main Street; its ring of colour runs up the street, over the roofs and up the hill until the tree breaks into blossom"""
    P_=UPMAIN(); a=t-TDR; z=zcam(a); fly=eio(lin(166.55,168.35,t)); up=eio(lin(169.9,172.0,t)); R_=.6+(4.3-z)+15.5*eout(a/1.5,2)*(a>0)+27*eio(lin(166.7,168.5,t))+900*ein(lin(170.0,172.1,t),2.6); x=.7*math.sin(z*.05)*(1-fly); e1=eio(lin(.05,1.1,a)); zc=z-1.05*(1-sm(0,.55,a)); eye=np.array([x,float(P_.h(np.array([x]),np.array([zc]))[0])*(1-fly)+lerp(.42,2.1,e1)+.10*math.sin(t*3)*(1-fly)+9.4*fly+3.6*up,zc])   # zc: it starts far enough up the street that the yellow sand of the shore is not in the picture
    tg=np.array([x*.4,lerp(lerp(.1,2.6,eio(lin(0,.9,a))),eye[1]+1.5+.8*up,fly),lerp(-.4,z-13,eio(lin(0,.7,a)))]); cam=Cam(eye+shake(t,.10*hitd(t,TDR,.3)),tg,lerp(44,62,eio(lin(0,.9,a))),roll=.05*math.sin(t*1.9)*(1-up),focus=lerp(4.5,16+20*fly,lin(0,.6,a)),ap=.02)
    k=sm(.35,1.9,a); f3=lambda p,q: tuple(np.array(p)*(1-k)+np.array(q)*k); e=TN.day_env(P_,keydir=P_.dir((-.42,.66,.62)),keycol=f3((.62,.63,.72),(1.95,1.62,1.20)),sky=f3((.31,.32,.39),(.32,.40,.57)),gnd=f3((.12,.12,.14),(.18,.18,.12)),rimcol=f3((.3,.3,.36),(.45,.44,.44)),shc=(x,1,z-22),shr=44,fogd=.0013,fogcol=f3((.40,.41,.48),(.48,.60,.78)),fogsun=f3((.40,.41,.48),(.66,.66,.70)),skyA=greysky(),skyB=bowsky(),skymix=k); e.wave=(0.,0.,R_,2.4); e.wavecol=tuple(np.array([1.5,.95,.38])*sm(.02,.42,a)*(1-sm(171.2,171.9,t)))
    s=Shot(cam,e,exposure=.88+.06*math.exp(-a/.6)+.02*pulse(t,.3,1),bloom=.34,vig=.36,contrast=1.05); reach=lambda X,Z: np.hypot(X,Z-143.); TN.draw(s,P_,t,[(0,2+.10*max(-q-20,0),q) for q in range(4,-76,-10)],night=0.,lit=.02,litf=lambda X,Z:.20*(R_>reach(X,Z)),tree='blossom',lk=.9*(R_>143.),em=.02*(R_>143.),hi=32.,mid=95.,mtint=tuple(np.array([1,1,1.])*(.72+.28*k)))
    # flower beds spring up along the pavement as the ring goes by
    fb=memo('mainfl',lambda:(lambda r,n:(lambda z,sd:(np.c_[sd*(5.15+.45*r.rand(n)),z],r.uniform(.9,1.7,n),r.uniform(0,6,n),r.rand(n),r.randint(0,5,n)))(-r.rand(n)*92+4,np.where(r.rand(n)<.5,-1,1)))(rnd(171),2400)); X,Z=fb[0][:,0],fb[0][:,1]; vis=(Z<z+3)&(Z>z-60)&~((Z>-59)&(Z<-41)); d0=np.hypot(X,Z); I=insts(np.c_[X,P_.h(X,Z)-.01,Z],fb[1],fb[2],1.,fb[3]); kk=np.maximum(eback_v((R_-d0-.8)/2.6),1e-6)
    for j,fm in enumerate(flowers5()): i=(fb[4]==j)&vis; s.draw(fm,scaled(I[i],kk[i]),GRASSM)
    names=['man','mom','boy','oldman','teen','gran','dad','girl','heir','scribe','wise','wise2']; r=memo('vpp',lambda:rnd(172).uniform(0,1,(34,3)))
    for i in range(26):
        pz=-4.6-3.0*i-.8*r[i,0]; sd=1 if i%2 else -1; 
        if not z-52<pz<z+1.5: continue
        px=sd*(3.95+.45*r[i,1]); dd=R_-math.hypot(px,pz); nm=names[i%12]; py=P_.floor(px,pz); toc=math.atan2(x-px,(z+6)-pz)
        sad=dict(IDLE,face='sad',head=(.38,0,0),lean=.10)
        if dd<0: cast(nm).draw(s,T(px,py,pz)@RY(toc*.4),sad)
        else: # each is glad in their own way
            kk=eback(lin(0,6.6,dd),1.8)*sm(0,2.4,dd); q=abs(math.sin(beatpos(t)*math.pi+i)); w=min(1,dd/8); wv=.05*math.sin(t*11+i); joy=(dict(hL=(.46,1.34,.08),hR=(-.46,1.34,.08),gL='open',gR='open'),dict(hL=(.36+wv,1.42,.10),gL='open'),dict(hL=(.50,1.02,.18),hR=(-.50,1.02,.18),gL='open',gR='open'),dict(hR=(-.32,1.46,.05),hL=(.33,.90,.24)))[(i*3+i//4)%4]
            p=mixp(sad,dict(IDLE,face='happy',lean=-.03,**joy),kk); p.update(face='happy',head=(.38-.50*kk,0,.10*math.sin(t*5+i)),hip=-.055*(1-q)*w,fL=(.10,0,.07*q*w),fR=(-.10,0,-.06*q*w),tR=.45*q*w); cast(nm).draw(s,T(px,py+q*.16*w,pz)@RY(toc*(.4+.4*min(kk,1.))),p)
    skywords(s,50,t,-129.,2.3,31.3+2.9*sm(167.3,168.2,t))   # they rise a little, so TO stands clear of the leaves when it lands
    th=np.linspace(0,TAU,420); rx,rz=np.cos(th)*R_,np.sin(th)*R_; iv=(rz<z+4)&(np.abs(rx)<150); Pr=np.c_[rx,np.maximum(P_.h(rx,rz),0)+.3+.15*np.sin(th*40+t*9),rz][iv]; s.parts.append(parts(Pr,np.array([5.5,3.3,1.2])*(.5+.5*math.exp(-a*.4))*sm(.02,.42,a)*nearfade(Pr,cam.eye,2.2,7.),.30)); n=520; r2=memo('vsp',lambda:rnd(173).uniform(0,1,(n,5))); lag=r2[:,0]*16; an=-math.pi/2+(r2[:,1]-.5)*2.2; q=R_-lag; P=np.c_[np.cos(an)*q,0*q,np.sin(an)*q]; P[:,1]=np.maximum(P_.h(P[:,0],P[:,2]),0)+.3+lag*.30*(.3+r2[:,2])+.2*np.sin(t*4+r2[:,3]*9); s.parts.append(parts(P,np.outer((q>.2)*(1-lag/16)*(.4+r2[:,4]),(5.,3.,1.1))*nearfade(P,cam.eye,1.0,4.5),.07+.07*r2[:,3]))
    if a<1.1: n=70; r3=memo('vsl',lambda:rnd(174).uniform(0,1,(n,3))); an=r3[:,0]*TAU; v=1.2+2.2*r3[:,1]; y=(2.2+2.8*r3[:,2])*a-4.9*a*a; s.parts.append(parts(np.c_[np.cos(an)*v*a,np.maximum(y,-1),np.sin(an)*v*a],np.outer(y>0,(2.2,2.9,3.6)),.022+.02*r3[:,2])); s.parts.append(part((0,.15,0),np.array([9,5.5,2.2])*.24*sm(0,.16,a)*math.exp(-a/.45),.9))
    n=26; r4=memo('brd',lambda:rnd(175).uniform(0,1,(n,4))); ta=max(0,t-166.6); wg=memo('wingw',lambda:Mesh(vtx([(0,0,.05),(0,0,-.07),(.30,.02,-.06),(.12,0,.06)],(0,1,0),(1,1,1)),[(0,1,2),(0,2,3)])); bp=np.c_[(r4[:,0]-.5)*18+np.sin(t+r4[:,1]*9)*1.2,2+9.*fly+ta*1.3*(.6+r4[:,2])+np.sin(t*2+r4[:,3]*9)*.4,z-13-13*r4[:,1]-ta*.8]
    if ta>0:
        for sd in (-1,1): 
            M=np.array([(T(p)@RY(math.pi+.2*math.sin(i))@S(sd*1.15,1.15,1.15)@RZ(.15+.75*math.sin(t*15+i*1.7)))[:3].ravel() for i,p in enumerate(bp)]); I=np.zeros((n,16),f4); I[:,:12]=M; I[:,12:15]=1.; s.draw(wg,I,mat(flags=TWO|KEEP,wrap=.8,em=.04))
    s.ly=lambda L,t:L.line(49,t,960,950,80,out=167.1,shade=2.1); return s
def skywords(s,li,t,z,k,y0,c='#f0a01c'):
    """the great words standing in the sky over the tree, golden even while the world is still grey"""
    n0=len(s.draws); greatwords(s,li,t,z=z,k=k,y0=y0,em=.10,c=c); s.draws[n0:]=[(i,I,gmat(m,flags=int(m[0])|KEEP|NOSH,fogk=0.,spec=.10,rim=.3),st) for i,I,m,st in s.draws[n0:]]

# ================================================================ many lights, one tree (172.0 - 179.4)
TH2=bar(97); VW=1.75
def _ways():
    """the seven ways the people come, from the tree outward: down the footpaths of Tree Hill and on over the fields, the first one on down Main Street"""
    from scipy.ndimage import gaussian_filter1d as gf; O=[]
    for k in range(7):
        x,z=TN.arm(k,np.linspace(11.8,50.5 if k==0 else 66.,900))
        if k==0: q=np.arange(50.6,141,.08); x,z=np.r_[x,0*q],np.r_[z,q]
        x,z=gf(x,9,mode='nearest'),gf(z,9,mode='nearest'); l=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(z)))]; O.append((l,x,z,np.gradient(x,l),np.gradient(z,l)))
    return O
def onway(k,s,w):
    """x, z and heading of people s metres from the tree on way k (one number), w metres to the side"""
    l,x,z,dx,dz=memo('ways',_ways)[k]; f=lambda v:np.interp(s,l,v); tx,tz=f(dx),f(dz); n=np.hypot(tx,tz)+1e-9; return f(x)-tz/n*w,f(z)+tx/n*w,np.arctan2(-tx,-tz)
def _walkers():
    W=memo('ways',_ways); r=rnd(181); O=[]
    for k,q in enumerate(W): L=q[0][-1]; n=int(L*3.1); O.append(np.c_[np.full(n,k),r.uniform(0,L,n),np.clip(r.normal(0,1,n),-1.9,1.9)*.62,r.rand(n),r.uniform(1.08,1.32,n)])
    A=np.concatenate(O); return A[~((A[:,0]==3)&(A[:,1]>17)&(A[:,1]<46))]
def coated():
    """the people in long robes, in coats that let them walk up a hill and sit at a table"""
    return memo('seatcoat',lambda:{**{n:Person(**dict(CAST[n],style='coat',legs='#6a4a3a',shoe='#4a3022')) for n in ('scribe','heir')},'father':Person(skin=1,hair='short',hairc='#cfc7bd',beard='#d6cec4',style='coat',top='#b8604a',trim='#e8c08a',buttons=False,girth=1.08,legs='#6a4a3a',shoe='#4a3022',look=dict(lines=1,nose=(.120,.108,.142),brow=1.4,browc='#d8d2c8',eyec='#4a6a4a',blush=.6,beard=.12))})
@shot(172.02,179.38,7)
def s18(t):
    P_=TN.place('tree'); a=t-172.02; b=t-TH2; br=sm(-.10,.60,b); rise_=eio(lin(172.6,177.4,t)); hh=lambda x,z:float(P_.h(np.array([float(x)]),np.array([float(z)]))[0])
    gx,gz,_=onway(3,np.array([28.4-VW*(min(t,175.)-172.02)]),0.); g_=np.array([float(gx[0]),0,float(gz[0])]); gn=g_/np.linalg.norm(g_); e0=g_+gn*4.7+np.array([gn[2],0,-gn[0]])*-.6; e0[1]=hh(e0[0],e0[2])+1.12; ang=math.atan2(gn[2],gn[0])-.62*eio(lin(172.9,179.6,t)); R_=lerp(52,74,rise_)+7*sm(0,1.6,b); e1=np.array([math.cos(ang)*R_,lerp(13,35,rise_)+6*sm(0,1.6,b),math.sin(ang)*R_]); bl=eio(lin(172.6,175.6,t)); eye=e0*(1-bl)+e1*bl; tg=(g_*.80+np.array([0,hh(g_[0],g_[2])+2.7,0]))*(1-bl)+np.array([0,lerp(9.,4.6,rise_)+5.0*sm(-.1,1.2,b),0])*bl; cam=Cam(eye+shake(t,.16*hitd(t,TH2,.4)),tg,lerp(46,50,rise_),focus=lerp(4.9,R_,sm(.5,2.4,a)),ap=.04*(1-rise_)+.01)
    pl=.03*pulse(t,.35,1); e=TN.night_env(P_,keydir=P_.dir((-.50,.62,.60)),keycol=(.27,.32,.66),sky=(.056,.068,.165),gnd=(.05,.045,.05),shc=(eye[0]*.5*(1-bl),0,eye[2]*.5*(1-bl)),shr=lerp(26,62,bl)); s=Shot(cam,e,exposure=1.06+.10*hitd(t,TH2,.7),bloom=.46+.12*hitd(t,TH2,.7),vig=.42,rays=.20*br,rx=.5,ry=.30,rthr=1.1)
    TN.draw(s,P_,t,[(8,2,-34),(-20,20,-58),(-46,38,-66)],night=1.,lit=.22,tree='gold' if b>0 else 'green',lk=1.15+1.2*br*(.95+.05*pulse(t,.35,1)),em=.05+.10*br,hi=30.,mid=90.,lamplight=0); TN.treelight(s,P_,t,.95+.85*br+pl); [TN.grass(s,P_,(g_[0]+gn[0]*1.5,g_[2]+gn[2]*1.5),15.,9000 if v else 2300,181+v,flowers=170*(not v),key='s18',h=1-sm(.60,.97,bl),verge=v) for v in (False,True)] if bl<.97 else None   # it sinks into the hill while we rise, never in one frame
    A=memo('walkers',_walkers); L=np.array([q[0][-1] for q in memo('ways',_ways)])[A[:,0].astype(int)]; so=(A[:,1]-VW*a)%L; x,z,yw=[np.zeros(len(A)) for _ in range(3)]
    for k in range(7): i=A[:,0]==k; x[i],z[i],yw[i]=onway(k,so[i],A[i,2])
    x,z=apart(x,z,.78); h,sc=A[:,3],A[:,4]; al=np.clip(so/3,0,1)*np.clip((L-so)/4,0,1)*(TN.housedist(x,z)>.6); P=np.c_[x,TN.floor(x,z)-P_.y,z]; far=np.linalg.norm(P-eye,axis=1)>3.4; ok=al*far; put_crowd(s,P,yw,h,t,sc*np.where(ok>.02,np.maximum(ok,.3),0),.05); wv=np.exp(-((np.hypot(x,z)-44*max(b,0))/5.)**2)*(b>0); Lp=np.c_[x+np.sin(yw)*.34*sc,P[:,1]+.74*sc,z+np.cos(yw)*.34*sc]; s.parts.append(parts(Lp,np.outer(ok*(.80+.25*np.sin(t*5+h*40)+1.3*wv+.5*br),(5.6,3.1,1.1)),.15+.16*wv+.0016*np.linalg.norm(Lp-eye,axis=1)))
    # those we know, walking beside us
    for i,(nm,s0,w0) in enumerate((('girl',28.2,.35),('boy',27.65,-.05),('man',28.85,-.45),('gran',29.45,.30),('mom',30.0,-.30),('teen',27.0,.40),('oldman',30.6,.25),('dad',26.4,-.35),('heir',31.2,-.3),('scribe',25.8,.3))):
        X,Z,yy=[float(q[0]) for q in onway(3,np.array([s0-VW*a]),np.array([w0]))]; K=CAST[nm].get('k',1.); ph=a*VW/(4*.20*K)+i*.37; M=T(X,P_.floor(X,Z),Z)@RY(yy); p=plant(walkp(ph,.20,.10,.0,.03,.05),M,K,P_.floor); o=xfp(M@S(K),(0,.865+.008*math.sin(t*4+i*2),.315)); p.update(hold(o,1.3,.004,K,M[:3,:3]),face='happy' if i%2 else 'smile',head=(-.12+.10*(i%3),.0,.03*math.sin(t*2+i))); coated().get(nm,cast(nm)).draw(s,M,p); o=o+np.array([0,.03*K,0]); s.parts.append(np.concatenate([part(o,np.array([13,9,4.5]),.05),part(o,np.array([1.7,.95,.33])*(1+1.5*hitd(t,TH2,.5)),.27)]))   # everyone carries a light in the bowl of both hands
        if i<6: e.light(o+np.array([0,.06,0]),GOLD*.36,.12,.0016,5.)
    # up to heaven
    if b>0:
        n=1700; r=memo('col',lambda:rnd(182).uniform(0,1,(n,5))); yy=(r[:,0]*90+b*(26+30*r[:,1]))%90; kk=np.clip(b*3-yy/46,0,1)*np.clip((90-yy)/36,0,1); th=r[:,2]*TAU+yy*.09+t*.8; rr=(1.2+8.*r[:,3]**1.5)*(1+.012*yy); s.parts.append(parts(np.c_[np.cos(th)*rr,3+yy,np.sin(th)*rr],np.outer(kk*(.4+r[:,4]),(5.5,3.4,1.3)),.13+.15*r[:,4])); [ringwave(s,t,tt,v=66,life=1.9,n=620,w=.32,c=(0,.5,0),P=P_) for tt in (TH2,bar(97)+.9)]
        up=memo('upl',lambda:rnd(183).uniform(0,1,(len(h),2))); u=np.clip((b-np.hypot(x,z)/50-.1)/1.6,0,1.2); s.parts.append(parts(np.c_[Lp[:,0]*(1-.25*u),Lp[:,1]+u*u*26*(.5+up[:,0]),Lp[:,2]*(1-.25*u)],np.outer((u>0)*(1.2-u)*al,(3.2,1.9,.7)),.20))
    s.parts.append(stars(t,1100,3,420,eye=cam.eye,lo=.02)); s.ly=lambda L,t:(L.line(51,t,960,955,78,out=175.35),L.line(52,t,960,955,82,out=179.2)); return s
# ================================================================ every one home: the long table (179.4 - 186.6)
TT,BT,BX,GAP=.58,.24,1.04,(-3.74,-2.88)   # height of the table top and of the benches, how far out the benches stand, and the gap in the left one: the place that was kept for him
MUGS={'oldman':(-1,0),'scribe':(-1,9),'wise':(1,8)}   # who has a hand round their cup, on which side of the table, and at which plate
PLATES={(-1,5):-2.66,(-1,7):-4.05,(1,9):-6.10,(1,10):-7.0}   # plates that do not lie .85 apart like all the others, because someone sits a little to the side
def _mug(): return lathe([(0,0),(.041,0),(.052,.120),(.045,.120),(.036,.022),(0,.022)][::-1],16,'#e0a24a')
def _table():
    P=[rbox(1.36,.07,1.18,.02,jit('#a8704a',rnd(i),.10)).xf(T(0,TT-.04,2.2-1.2*i)) for i in range(44)]
    for i in range(0,44,2): P+=[rbox(.10,TT-.05,.10,.02,'#6a4432').xf(T(sx*.52,(TT-.05)/2,2.2-1.2*i)) for sx in(-1,1)]
    P+=[rbox(.44,.006,1.2,.002,'#d8c09c').xf(T(0,TT,2.2-1.2*i)) for i in range(44)]
    for sx,a,b in ((1,3.4,-50.6),(-1,3.4,GAP[1]),(-1,GAP[0],-50.6)): n=max(1,round((a-b)/2.4)); w=(a-b)/n; P+=[rbox(.40,.06,w-.004,.02,'#8a5a3e').xf(T(sx*BX,BT-.03,a-(j+.5)*w)) for j in range(n)]
    for sx in(-1,1): P+=[rbox(.34,BT-.04,.08,.02,'#6a4432').xf(T(sx*BX,(BT-.04)/2,2.4-2.4*i)) for i in range(22)]
    return merge(P)
def _food():
    r=rnd(191); P=[]; pl=lathe([(0,.0),(.10,.0),(.15,.02),(.14,.028),(.09,.014),(0,.012)][::-1],18,'#f4ecdc'); bowl=lathe([(0,.0),(.07,.0),(.13,.07),(.12,.075),(.06,.02),(0,.02)][::-1],18,'#4a8a9a'); cup=_mug()
    for i in range(62):
        z=1.8-.85*i
        for sx in(-1,1): 
            zz=PLATES.get((sx,i),z); P.append(pl.xf(T(sx*.46,TT,zz))); P.append(sphere(1,10,7,r.choice(['#e8a04a','#d8584a','#8ab04a','#f0c86a'])).xf(T(sx*.46+r.uniform(-.03,.03),TT+.035,zz)@S(.05,.035,.05)))
            if (sx,i) not in MUGS.values(): P.append(cup.xf(T(sx*.40,TT,zz-.24)))
        if i%3==0: P.append(bun_().xf(T(r.uniform(-.05,.05),TT+.05,z+.1)@RY(r.uniform(0,3))@S(1.2)))
        if i%3==1: P.append(bowl.xf(T(0,TT,z))); P+=[sphere(.045,10,7,c).xf(T(x,TT+.09+y,z+q)) for x,y,q,c in((-.04,0,.02,'#f0902a'),(.04,0,-.03,'#f0902a'),(0,.04,0,'#f5a03a'))]
    return merge(P)
FEAST=lambda:memo('feast',lambda:TN.Place(0.,103.,0.,None)) # beside the square: the table runs up Main Street to the foot of Tree Hill
def fz(z):
    """height of the paving under the table at z"""
    q=memo('feastfloor',lambda:(lambda v:np.c_[v,TN.floor(0*v,103.+v)-FEAST().y])(np.arange(-56.,8.,.5))); return np.interp(z,q[:,0],q[:,1])
def onfloor(m): m.V[:,1]+=fz(m.V[:,2]); return m
def _strings():
    """garlands of lanterns across the street, each hung between two ribboned poles -> (lantern places, cords, poles)"""
    LN,C,Q=[],[],[]
    for i in range(16):
        z=1.6-3.15*i; u=np.linspace(0,1,13); y=3.72-.92*4*u*(1-u); p=np.c_[lerp(-4.05,4.05,u),y,z+.10*np.sin(u*9+i)]; C.append(np.c_[p[:-1],p[1:]]); p[:,1]+=fz(z); C[-1]=np.c_[p[:-1],p[1:]]; LN+=[p[j]-np.array([0,.20,0]) for j in (1,3,5,7,9,11) if (i,j)!=(0,9)]; Q+=[(sx*4.05,z) for sx in (-1,1)]
    m=merge([cyl(.036,.030,3.80,8,'#d8c4a4'),sphere(.055,10,7,'#e8c08a').xf(T(0,3.82,0)),tube([(.034*math.cos(a),.20+a*.105,.034*math.sin(a)) for a in np.linspace(0,33.5,170)],.013,5,'#c8503f')]); return np.array(LN),np.concatenate(C),Q,m
SEAT=-3.31
WELCOME=dict(oldman='mug',dad='clap',gran='heart',boy='cheer',man='wave',girl='clap',father='heart',mom='clap',scribe='mug',teen='wave',pio='clap',wise='mug',wise2='clap',kid2='cheer')   # how each of them greets him
@shot(179.38,186.50,lambda t:11 if t<180.2 else 8)
def s19(t):
    k2=eio(lin(183.1,186.5,t)); k1=eio(lin(179.3,182.6,t)); eye=np.array([lerp(3.05,2.35,k1)+1.1*k2,lerp(1.28,1.45,k1)+2.13*k2,lerp(3.2,-1.3,k1)+5.2*k2]); tg=np.array([lerp(-.4,-.75,k1)+.45*k2,lerp(.78,.95,k1)+1.85*k2,lerp(-1.6,-3.1,k1)-5.5*k2]); dk=sm(185.5,186.45,t); cam=Cam(eye,tg,40,focus=float(np.linalg.norm(eye-np.array([-1.,1.0,-3.0])))+2.5*k2,ap=.04*(1-.6*k2))
    P_=FEAST(); L0,CO,PQ,pm=memo('strings',_strings); e=TN.night_env(P_,keydir=P_.dir((.50,.72,.42)),keycol=(.34,.38,.72),sky=(.060,.066,.150),gnd=(.075,.05,.045),rimcol=(.42,.32,.40),shc=(0,.8,-3),shr=7.5,fogd=.0016,fogcol=(.085,.080,.17),soft=lerp(.16,.035,sm(179.98,180.2,t))); s=Shot(cam,e,exposure=1.0*(1-.985*dk),bloom=.38,vig=.46,contrast=1.07)
    TN.draw(s,P_,t,[(3,1.5,3),(2.4,1.6,-1.3),(3.4,3.6,3.9)],night=1.,lit=.22,tree='gold',lk=1.25,em=.07,hi=36.,mid=95.,lamplight=0); TN.treelight(s,P_,t,1.1); s.draw(memo('ltab',lambda:onfloor(_table())),I4,gmat(CL,namp=.3,nscale=7,nbump=.08,spec=.12),static=True); s.draw(memo('lfood',lambda:onfloor(_food())),I4,POL,static=True); s.draw(pm,insts(np.array([(x,fz(z),z) for x,z in PQ]),1.,0.,1.),CL,static=True)
    on=.93+.04*pulse(t,.4,2); dl=np.linalg.norm(L0-cam.eye,axis=1); nf=np.clip((dl-1.2)/1.2,0,1); s.draw(memo('lant',lantern),insts(L0,.95*np.maximum(nf,1e-3),L0[:,2],1.),mat(em=.40*on+.01,flags=NOSH,trans=.4)); s.parts.append(parts(L0,np.outer(on*nf,(1.7,.92,.32)),.30)); s.lines.append(np.c_[CO,np.tile([.16,.12,.10,.16,.12,.10,.008,.6],(len(CO),1))][np.minimum(((CO[:,:3]-cam.eye)@nrm(tg-eye)),((CO[:,3:6]-cam.eye)@nrm(tg-eye)))>1.0].astype(f4))
    for zc in np.arange(2,-34,-3.2): 
        if len(e.lights)<15 and zc<eye[2]+2.5: e.light((0,2.3,zc),WARM*1.55*on,.25,.0009,6.5)
    cd=memo('cdl',candle); 
    for i in range(14): 
        z=1.35-2.55*i; s.draw(cd,T(.0,TT+fz(z),z),CL); 
        if i<9: flame(s,(0,TT+.225+fz(z),z),t+i*1.7,1.,.028)
    e.light((0,TT+.42,-2.4),WARM*.30*flick(t),.10,.002,3.2)
    ex=memo('extras',pates); SC=coated(); get=lambda nm: SC[nm] if nm in SC else ex[nm] if nm in ex else cast(nm); mug=memo('mug',_mug); beat=abs(math.sin(math.pi*beatpos(t))); posed={}
    def guest(nm,sx,z,i):
        """someone on the bench of side sx (-1: the far one, facing us). They eat and talk, look round when he comes, and each welcomes him in their own way"""
        P=get(nm); K=P.k; y=fz(z); leg=(.42,.185) if P.style=='dress' else None; ed=perch(P,leg); x=sx*(BX-.20+ed+.02*(leg is not None)); yw=-sx*math.pi/2; M=T(x,y,z)@RY(yw); X,Z=M[:3,0],M[:3,2]; d=min(abs(z-SEAT),5.); t0=182.62+.07*d; hv=sm(t0,t0+.42,t); v=np.array([-1.,0,SEAT])-(x,0,z); lk=clamp(math.atan2(v@X,v@Z),-1.1,.62 if nm=='girl' else .92)*sm(181.15+.05*d,182.0+.06*d,t); nod=math.sin(t*1.8+i*2.1)*(1-hv)
        p=sit(P,BT,ed,leg=leg); p['hip']+=.022*beat*hv*(i%3>0); p.update(lean=(.14 if leg is None else .09)+.03*nod,twist=.28*lk,head=(.03+.05*nod-.08*hv,.68*lk+.24*math.sin(t*.7+i*1.9)*(1-hv),.05*math.sin(t*2.3+i)),face='happy' if hv>.4 or (i+int(t*1.1))%3 else 'smile',avoid=[Box(T(0,y+TT-.04,z),(.68,.035,3.))])
        up=lambda sd,x_,h: {'h'+sd:((1 if sd=='L' else -1)*x_,h,.0),'g'+sd:'open'}; act,free=dict(
            clap=(together(P,M,dict(p),max(.86,(TT+.05)/K+.12-p['hip']),.33,.075*beat,**dict(CLAP,top='L' if nm in ('mom','pio') else 'R',roll=.6 if nm=='girl' else .9)) if WELCOME[nm]=='clap' else {},'LR'),
            heart=(dict(hR=(.035,.865,.255),gR='lay',cR=.03,dR=xfd(M,(.80,.55,.15)),nR=-Z),'R'),
            wave=(up('R',.46+.05*math.sin(t*10+i),1.27),'R'), cheer=(dict(**up('L',.49,1.27+.06*beat),**up('R',.49,1.27+.06*beat)),'LR'), mug=({},'')).get(WELCOME[nm])
        p.update(act); lay=lambda sd,x_,q: (xfp(M,((1 if sd=='L' else -1)*max(x_*K,.195),TT-.005+.037*K+.11*max(K-1,0),abs(x)-q)),nrm(Z*.94+X*(-.34 if sd=='L' else .34)),(0,-1.,0))
        for sd in 'LR':
            if WELCOME[nm]=='mug' and sd=='LR'[sx>0]: # a hand round the cup, which goes up to greet him
                q=X if sd=='R' else -X; m0=xfp(M,(-q@X*.19,TT+.004,abs(x)-.55)); c_=m0+hv*(Z*-.05-q*.05+np.array([0,.33+.035*beat,0])); s.draw(mug,T(c_),POL); p.update({'w'+sd:palmto(P,c_+np.array([0,.050,0]),nrm(Z+q*.10),q,.046),'d'+sd:nrm(Z+q*.10),'n'+sd:q,'g'+sd:'cup','c'+sd:.02}); continue
            w,f,n=lay(sd,.20,.62); to=(xfp(P.frame(M,p)[2],p['h'+sd]),p['d'+sd],p['n'+sd]) if WELCOME[nm]=='clap' else (None,None,None); stops(P,M,p,sd,t,[(-9,t0 if sd in free else 1e3,w,f,n,'lay',0.),(t0+.42 if sd in free else 1e4,1e4,*to,p.get('g'+sd,'relax'),0.)]); p['m'+sd]=lerp(1.35,p.get('m'+sd,.95),sm(t0,t0+.2,t)*(sd in free))
        P.draw(s,M,p); posed[nm]=(P,M,p)
    for i,(nm,z) in enumerate((('oldman',1.80),('dad',.95),('gran',.10),('boy',-.75),('man',-1.60),('girl',-2.66),('father',-4.05),('mom',-5.0),('scribe',-5.83),('teen',-6.70))): guest(nm,-1,z,i)
    for i,(nm,z) in enumerate((('pio',-4.15),('wise',-5.02),('wise2',-6.10),('kid2',-7.0))): guest(nm,1,z,i+20)
    # the traveler comes in through the gap and stands among them, a hand on his father's shoulder and one on the girl's
    r=3.28*eio(lin(180.7,182.40,t)); x=r-4.3; so=traveler2(); W=Steps(lambda r:np.array([r-4.3,0,SEAT]),lambda r:math.pi/2,3.28,so.k,.30,.46,.2,P_.floor); M=T(x,W.ground(r),SEAT)@RY(math.pi/2); lk=lerp(.36,-.55,sm(183.45,184.15,t))*sm(182.2,182.7,t); p=W.body(r,.55,.65,.03,.05); p.update(lean=p['lean']+.03,legs=1,floor=M[1,3],face='smile' if t<182.2 else 'happy',head=(-.04+.12*abs(lk),lk,.05*math.sin(t*3)),twist=p['twist']+.2*lk); W.feet(r,M,p,.10); (fa,Mf,pf),(gi,Mg,pg)=posed['father'],posed['girl']; p['avoid']=[fa.solid(Mf,pf),gi.solid(Mg,pg)]; B=fa.bodyM; a=fa.arms['R'][0]; n=nrm(B[:3,0]-a.d*(a.d@B[:3,0])/a.l2); f=np.cross(n,nrm(a.d))   # n: from his palm into the sleeve, f: his fingers go round it
    stops(so,M,p,'L',t,[(-9,182.36,None,None,None,'relax',0.),(182.86,1e4,a.a+.34*a.d-n*(a.r+.036),f*(1 if f[0]>0 else -1),n,'cup',.10)])
    B=gi.bodyM; stops(so,M,p,'R',t,[(-9,182.36,None,None,None,'relax',0.),(182.90,1e4,xfp(B,(.02,.90,-.265)),-B[:3,0]+.25*B[:3,1],B[:3,2],'lay',.05)])
    so.draw(s,M,p); orb(s,(-1.0,1.98+.05*math.sin(t*3),SEAT+.02),.5*sm(182.9,183.1,t)*(1-dk)+.5*hitd(t,182.98,.3)*(t>182.98)+1e-4,.020,.002,3.)
    n=94; r=memo('tcr',lambda:rnd(193).uniform(0,1,(n,2))); i=np.arange(n); sd=np.where(i%2==0,-1,1); z=-7.9-.86*(i//2); put_crowd(s,np.c_[sd*(BX-.06),fz(z)+.05*sm(182.9,183.4,t)*np.abs(np.sin(t*8+r[:,0]*9)),z],np.where(sd<0,math.pi/2,-math.pi/2),r[:,0],t,1.12+.14*r[:,1],.012,sits=True); s.parts.append(dust(t,110,((-3,.4,-9),(3,3.0,2.5)),57,np.array([1.8,1.1,.45]),.006))
    s.ly=lambda L,t:(L.line(53,t,960,965,74,out=181.2),L.line(54,t,960,965,78,out=185.6)); return s
def flick(t): return .95+.022*math.sin(t*3.3)+.016*math.sin(t*5.7+2)
