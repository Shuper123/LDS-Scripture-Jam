from film import *
from sc_a import _xfi,_hill,_nightland,CURV,flowers5,scaled,eback_v,sprout,night_sky,put_village,put_trees
from sc_c import gtree,GS,put_gtree,put_meadow,night_env,put_land,word3,greatwords,ringwave,heart,bun_,can,candle,flame
from stage import apart,scatter,cKDTree
from sc_a import _nightland,put_village,put_trees
from sc_e import water,flotm,traveler,traveler2,father,lanm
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
        y=.26*math.sin(u*math.pi) if u<1 else 0.; z0=z; z=lerp(z0,zz,eio(u)); 
        if u<1: break
    return z,y,u
def note_(): return memo('note2',lambda:merge([rbox(.22,.155,.012,.004,'#fff6e4',em=.5),extrude([np.array([(-.11,.078),(.11,.078),(0,-.01)])],.016,'#f0dcc0','#d8c0a0',em=.35),sphere(.018,10,8,'#e8483f',em=.5).xf(T(0,-.005,.01))]))
def deepsky(): return sky('deep',lambda d: grad(d,[(-.2,'#0a1030',.35),(0,'#101a44',.42),(.10,'#0c1438',.40),(.4,'#070c26',.40),(1,'#04071a',.4)])+np.clip(fbm(d[:,0]*2.,d[:,1]*2.,d[:,2]*2.,5)-.52,0,1)[:,None]*hexc('#5a4ab0')*.35)
@shot(143.12,TIN,8)
def s15(t):
    gz,gy,u=gpos(t); grow=sm(150.8,156.2,t); eye=kv(t,[(142.9,(.95,.66,13.5)),(146.2,(1.45,.80,10.1)),(149.2,(2.2,1.75,8.6)),(151.2,(1.9,5.6,9.6)),(152.6,(.6,20.,3.5)),(153.5,(0,30.5,-4.45)),(155.2,(0,29.6,-4.6))]); tg=kv(t,[(142.9,(.12,.64,9.8)),(146.2,(.0,.70,7.2)),(149.2,(-.1,.62,3.4)),(151.2,(0,.2,-1.5)),(152.6,(0,0,-4.3)),(153.5,(0,0,-4.62)),(155.2,(0,0,-4.62))]); pl=ein(lin(155.25,TIN+.02,t),2.8); eye=eye*(1-pl)+np.array([0,.05,-4.6])*pl; upk=sm(149.6,152.8,t)*3.
    roll=math.pi*eio(lin(153.45,155.45,t)); cam=Cam(eye+shake(t,.05*sm(155.6,156.2,t)),tg,lerp(40,47,sm(150,153,t)),roll=roll,focus=float(np.linalg.norm(eye-np.array([0,.4,gz]))) if t<152 else float(eye[1]),ap=.030*(1-sm(149.5,152.,t))+.001,up=(0,1,-upk))
    kf_=1-sm(149.8,151.6,t); e=Env(keydir=nrm((-.4,.8,.35)),keycol=(.13*kf_,.17*kf_,.36*kf_),sky=(.020,.027,.065),gnd=(.01,.012,.026),rimcol=(.16,.20,.42),shc=(0,.4,gz),shr=4.,skyA=deepsky(),hasrefl=1,refl=.5,wdeep=(.003,.005,.014),wshal=(.006,.010,.024),wamp=.020,wscale=.8,wrefl=1.0,fogd=0.,aon=512); s=Shot(cam,e,exposure=1.2+.25*grow,bloom=.55,vig=.55); water(s)
    st=stars(t,1100,4,400,eye=(eye[0],0,eye[2]),lo=.02,a=.9); s.parts.append(st); s.parts.append(mirror(st,.35)) if eye[1]<12 else None
    fl=flotm(); H_=hitd(t,154.42,.35); P,q=memo('hpath',hpath); ti=151.62+q*1.82; k=eback_v((t-ti)/.22); hot=np.exp(-np.maximum(t-ti,0)/.35)*(t>ti)
    M=insts(P+[0,.02,0],.95*np.maximum(k,1e-5),q*40,np.outer(.8+1.5*hot+.4*H_,(1,1,1))); s.draw(fl,M,mat(flags=TWO|NOSH,em=.40,trans=.6)); g=np.clip(k,0,1)*(.8+1.6*hot+.5*H_+.08*grow*pulse(t,.35,1)); G_=parts(P+[0,.16,0],np.outer(g,(4.6,2.6,.95)),.30); s.parts.append(G_); s.parts.append(mirror(G_,.45))
    for i,(ts,z) in enumerate(STEPS):
        a=t-ts+.30; kk=eback(lin(0,.32,a),2.)
        if kk<=0: continue
        ht=hitd(t,ts,.35); s.draw(fl,T(0,.02-.03*ht,z)@RY(i*.7)@S(max(kk,1e-4)*1.05),mat(flags=TWO|NOSH,em=.40+.5*ht,trans=.6)); o=parts(np.array([[0,.16,z]]),np.array([4.6,2.6,.95])*(.8*min(kk,1)+1.3*ht),.32); s.parts.append(o); s.parts.append(mirror(o,.45)); 
        if abs(z-gz)<4.5 and t<153: e.light((0,.30,z),GOLD*(.40*min(kk,1)+.75*ht),.14,.006,5.)
        if t>ts: e.rings.append((0,z,.25+1.35*(t-ts),.30*math.exp(-(t-ts)*.9),.10+.05*(t-ts),2.2*math.exp(-(t-ts)*1.4)))
    if t<144.6: e.rings.append((0,9.0,.12+1.35*(t-143.08),.34*math.exp(-(t-143.08)),.08+.05*(t-143.08),2.6*math.exp(-(t-143.08)*1.2)))
    if t>153.45: [e.rings.append((0,-4.6,1+9*(t-b),.25*math.exp(-(t-b)),.4,.7*math.exp(-(t-b)*1.1))) for b in (153.51,154.42,155.35) if t>b]
    e.rings=e.rings[-14:]; mv=sm(0,.30,u)*(1-sm(.66,1.,u)); lk=sm(149.6,151.,t); dip=-.03*max([hitd(t,ts,.35) for ts,_ in STEPS]+[0])*(gy<.02); cast('girl').draw(s,T(0,.135+gy+dip,gz)@RY(math.pi+(.55-.45*lk)),dict(head=(.34-.60*lk-.12*(not mv)*0,-.20*(1-lk),.05*math.sin(t*1.3)),face='open' if t<146 else 'smile' if t<150.8 else 'wow',lean=.06,hL=(.30+.10*mv,.66+.22*mv,.10),hR=(-.30-.10*mv,.66+.22*mv,.10),fL=(.10,.12*math.sin(u*math.pi)*mv,.16*math.sin(u*math.pi)*mv),fR=(-.10,0,-.10*math.sin(u*math.pi)*mv)))
    for (ts,z,sd,ob) in ((143.68,9.,-1,0),(145.49,7.4,1,1),(147.31,5.8,-1,2)):
        a=t-ts-.05; 
        if not 0<a<2.2: continue
        kk=eback(lin(0,.35,a))*(1-sm(1.5,2.1,a)); p=np.array([sd*(.46+.06*a),.34+.40*eout(a/2.),z+.10]); m=(note_(),memo('bunI',bun_),memo('hrt',heart))[ob]; s.draw(m,T(p)@RY(-.2*sd+.5*math.sin(a*2))@S((1.25,1.35,.15)[ob]*max(kk,1e-4)),mat(em=(.015,.03,.05)[ob],rim=.5,spec=.3)); s.parts.append(part(p,np.array([.5,.28,.11])*kk,.42))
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
    s.ly=lambda L,t:(L.line(41,t,455,392,92,out=144.75),L.line(42,t,1400,470,92,out=146.5),L.line(43,t,540,470,92,out=149.4),L.line(44,t,1400,430,84,out=151.2),L.line(45,t,960,960,76,out=153.2),L.line(46,t,960,585,84,out=156.7,shade=1.9)); return s
# ================================================================ through the water: the world in glory (156.2 - 158.0)
def glorysky(): return sky('glory',lambda d: grad(d,[(-.3,'#b08a70',.6),(0,'#ffc868',.72),(.06,'#ffa070',.62),(.15,'#e87aa8',.46),(.30,'#7a78d8',.38),(.55,'#2f62c8',.36),(1,'#1c48a0',.36)])+cosdir(d,(0,.22,-1))**16*hexc('#ffdc90')*.50+np.clip(fbm(d[:,0]*2.2,d[:,1]*6,d[:,2]*2.2,6)-.47,0,1)[:,None]*hexc('#ffd0c8')*.95)
def glory_env(t,**k): e=Env(keydir=nrm((-.55,.62,.58)),keycol=(2.3,1.70,1.05),sky=(.17,.20,.36),gnd=(.08,.09,.05),rimcol=(.8,.6,.45),shc=(0,6,3),shr=26,shn=2048,soft=.04,fogd=.0011,fogcol=(.42,.32,.42),fogsun=(.85,.55,.38),sund=nrm((0,.22,-1)),skyA=glorysky(),aon=768,curvx=0,curvz=0); e.__dict__.update(k); return e
BLOS=('#2f9a50','#f27aa8','#ffb83a','#58c060','#e85a8a')
def clear_of(p,a=.62,b=1.75):
    """is this spot free of trees and houses?"""
    _,H_,P_=memo('nland',_nightland); return bool((np.hypot(P_[:,0]-p[0],P_[:,2]-p[1])>a*P_[:,3]+.35).all()) and all(math.hypot(h[1]-p[0],h[3]-p[1])>b*h[5]+.3 for h in H_)
def walkland():
    """trees and houses that stand clear of the seven walking lines"""
    _,H_,P_=memo('nland',_nightland); s=np.linspace(0,1,170); Q=[]
    for k in range(7):
        for w in np.linspace(-1.9,1.9,7): x,z,_,_,_=armpos(np.full(170,k),s,np.full(170,w),172.); Q.append(np.c_[x,z])
    Q=np.concatenate(Q); T_=cKDTree(Q); d=T_.query(P_[:,[0,2]])[0]; dh=T_.query(np.array([(h[1],h[3]) for h in H_]))[0]; return [h for h,q in zip(H_,dh) if q>1.5*h[5]+.8],P_[d>.62*P_[:,3]+.55]
def figs():
    def f(sk,hc,c,c2): return merge([lathe([(0,.92),(.085,.88),(.13,.66),(.165,.36),(.205,.04),(.19,0),(0,0)][::-1],10,c),sphere(.205,12,8,sk).xf(T(0,1.08,0)),sphere(.218,12,6,hc,y0=-.05).xf(T(0,1.10,-.03)@RX(-.45)),cyl(.035,.032,.34,6,c).xf(T(.13,.80,.02)@RX(1.15)@RZ(-.15)),cyl(.035,.032,.34,6,c).xf(T(-.13,.80,.02)@RX(1.15)@RZ(.15)),lathe([(.10,.86),(.12,.90),(.09,.94)],8,c2)])
    r=rnd(5); C_=['#f2b233','#23707e','#a678c4','#58a86a','#c8483f','#4a78b8','#e88a9a','#d8b07a','#7a5a3e','#e8703a']; H=['#5a3018','#20151a','#d9d4e2','#1c1214','#7a3418','#ece6de']; return [f(SK[i%5],H[i%6],C_[i],'#f2e6d0') for i in range(10)]
def put_crowd(s,P,yaw,h,t,sc=1.,bob=.05,mt=None):
    F=memo('figs',figs); y=bob*np.abs(np.sin(t*4.2+h*9)); Q=P+np.c_[0*y,y,0*y]; sc=np.broadcast_to(np.asarray(sc,float),len(P))
    for k in range(10): s.draw(F[k],insts(Q[k::10],sc[k::10],yaw[k::10],1.,h[k::10]),CL if mt is None else mt)
@shot(TIN,158.02,9)
def s16a(t):
    a=t-TIN; u=lin(0,1.79,a); R_=lerp(25,43,eout(u,2)); cam=Cam(np.array([math.sin(.30*u-.1)*R_,lerp(2.5,12.5,eout(u,2.0)),math.cos(.30*u-.1)*R_])+shake(t,.16*hitd(t,TIN,.35)),(0,lerp(9.5,8.8,u),0),lerp(70,52,eout(u)),roll=.10*(1-eout(u)),focus=R_,ap=.02); e=glory_env(t); e.light((0,10,0),GOLD*9,3.,.0012,50.); q=cam.px((0,11,0),1,1); s=Shot(cam,e,exposure=.80+.45*math.exp(-a/.45)+.02*pulse(t,.3,1),bloom=.42+.25*math.exp(-a/.5),vig=.40,contrast=1.06,rays=.16,rx=float(q[0])/16*9+.5*(1-9/16),ry=float(q[1])-.1,rthr=1.0)
    put_land(s,.35); put_meadow(s); put_gtree(s,t,1.,gold=.0,lk=.85+.08*pulse(t,.4,1),em=.015,pal=BLOS,size=.215); n=900; r=memo('glc',lambda:(lambda q:(q[:,0],q[:,1],rnd(162).rand(len(q))))(scatter(n,lambda r,m:(lambda a,d:np.c_[np.cos(a)*d,np.sin(a)*d])(r.uniform(0,TAU,m),6.5+24*r.rand(m)**.8),.74,lambda p:math.hypot(p[0]+2.5,p[1]-24.9)>4.2 and not(p[1]>20 and abs(p[0]+.10*p[1])<3.2) and clear_of(p),162))); x,z=r[0],r[1]; rd_=np.hypot(x,z); P=np.c_[x,_hill(x,z),z]; put_crowd(s,P,np.arctan2(-x,-z),r[2],t,1.25,.16); s.parts.append(parts(P+np.c_[-x/rd_*.35,0*x+1.25,-z/rd_*.35],np.outer(.7+.3*np.sin(t*6+r[2]*40),(3.4,2.,.7)),.13))
    m=1500; rr=memo('pet',lambda:rnd(163).uniform(0,1,(m,6))); b=a+.2; P=np.c_[(rr[:,0]-.5)*60,(rr[:,1]*26-b*(1+2*rr[:,2]))%26,(rr[:,3]-.5)*60]; P[:,0]+=np.sin(t*1.3+rr[:,4]*9); nr_=np.linalg.norm(P-cam.eye,axis=1)>9; s.draw(LEAFQ,insts(P,(.16+.14*rr[:,5])*np.where(nr_,1,1e-4),t*2+rr[:,4]*9,np.where((rr[:,2]>.5)[:,None],(1.,.62,.72),(1.,.86,.55)),0,up=np.c_[np.sin(t*2+rr[:,4]*9),np.cos(t*1.7+rr[:,0]*9),np.sin(t*2.3+rr[:,1]*9)]),mat(flags=TWO,trans=.8,wrap=.5))
    ringwave(s,t,TIN,v=46,life=1.4,w=.22); s.ly=lambda L,t:(L.line(46,t,960,960,84,out=157.1,shade=1.9),L.line(47,t,150,500,78,al='l',out=164.3,shade=2.0)); return s
# ================================================================ quiet: all of it, inside one drop (158.0 - 165.15)
TDR=bar(90)
def _img():
    a=cv2.imread(f'{VDIR}/assets/glory.png')[:,:,::-1].astype(np.float32)/255; return a**2.2
def dropm():
    nr,na=120,220; r=np.linspace(0,1,nr)**.85; a=np.linspace(0,TAU,na,endpoint=False); R,A=np.meshgrid(r*math.pi*.5,a,indexing='ij'); n=np.stack([np.sin(R)*np.cos(A),np.sin(R)*np.sin(A),np.cos(R)],-1).reshape(-1,3); F=[]; i,j=np.meshgrid(np.arange(nr-1),np.arange(na),indexing='ij'); i,j=i.ravel(),j.ravel(); p=lambda i,j:i*na+j%na; F=np.r_[np.c_[p(i,j),p(i+1,j),p(i+1,j+1)],np.c_[p(i,j),p(i+1,j+1),p(i,j+1)]]; return n,Mesh(vtx(n,n),F)
def dropcol(n,wob=0.,fl=0.):
    I=memo('gimg',_img); H_,W_=I.shape[:2]; r=np.hypot(n[:,0],n[:,1]); k=.40+.085*r**2; u=.5-n[:,0]*k*(1+wob); v=.50+n[:,1]*k*(1-wob)*1.0; U=np.clip(u,0,1)*(W_-1.001); V=np.clip(1-v,0,1)*(H_-1.001); V=(H_-1.001)-V; x0=U.astype(int); y0=V.astype(int); fx=(U-x0)[:,None]; fy=(V-y0)[:,None]; c=(I[y0,x0]*(1-fx)+I[y0,x0+1]*fx)*(1-fy)+(I[y0+1,x0]*(1-fx)+I[y0+1,x0+1]*fx)*fy
    c=c*1.12*(1-.80*np.clip((r-.80)/.20,0,1)**1.5)[:,None]; h=np.exp(-(((n[:,0]+.46)/.13)**2+((n[:,1]-.52)/.085)**2)**2)*2.4+np.exp(-(((n[:,0]+.30)/.03)**2+((n[:,1]-.68)/.03)**2))*1.5; cr=np.exp(-((r-.90)/.05)**2)*np.clip(n[:,0]*.5-n[:,1]*.8,0,1)*1.6; return c+h[:,None]*np.array([1,.98,.92])+cr[:,None]*np.array([1.,.86,.55])
def leafbig():
    nu,nv=41,90; v=np.linspace(0,1,nv); u=np.linspace(-1,1,nu); U,V_=np.meshgrid(u,v,indexing='ij'); w=.62*np.sin(math.pi*np.clip(V_,0,1)**.78)**.85*(1-.12*V_)+.0; X=U*w; Y=V_*3.4; Z=.16*np.abs(U)**1.4*w*1.6-.55*(V_-.2)**2+.015*np.sin(V_*34-np.abs(U)*9); vein=np.exp(-(U/.045)**2)+.75*np.exp(-((((V_*13-np.abs(U)*3.2)%1)-.5)/.085)**2)*(np.abs(U)<.94); c=hexc('#4fa84a')*(.62+.30*V_[...,None])*(1+.10*fbm(X*5,Y*5,0*X,4)[...,None])+vein[...,None]*hexc('#c8e88a')*.42; m=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,0,1),c.reshape(-1,3)),grid_faces(nu,nv)); 
    from world import _renorm
    _renorm(m); return m
def macrosky(): return sky('macro',lambda d: grad(d,[(-.5,'#2a5a3a',.55),(-.12,'#5a9a5a',.62),(.02,'#f0d890',.78),(.16,'#f5b8a0',.70),(.4,'#b0a8e0',.62),(1,'#7a9ae0',.6)])+np.clip(fbm(d[:,0]*3,d[:,1]*3,d[:,2]*3,3)-.45,0,1)[:,None]*hexc('#ffe0a0')*.8)
@shot(158.02,TDR,8)
def s16b(t):
    u=lin(158.02,164.6,t); fa=max(0,t-164.42); fy=-2.1*fa*fa-.6*fa; str_=sm(163.2,164.42,t)*(1-sm(164.42,164.52,t)); cam=Cam((-.74+.16*u,.06+.05*math.sin(t*.4)+fy*.82,4.45-.95*eio(u)),(-.68+.28*u,.0+fy*.88,0),30,focus=4.0-.95*eio(u)+.12,ap=.11); e=Env(keydir=nrm((.35,.55,-.55)),keycol=(2.6,2.2,1.3),sky=(.36,.42,.44),gnd=(.16,.22,.12),rimcol=(.9,.9,.6),shc=(.3,.5,0),shr=3.2,skyA=macrosky(),skygain=.95,fogd=0.,ao=False); s=Shot(cam,e,exposure=.92,bloom=.42,vig=.45)
    sw=.012*math.sin(t*1.5)+.05*hitd(t,164.42,.5)*math.sin((t-164.42)*16); M=T(.36,.515+.03*hitd(t,164.42,.7)*math.cos((t-164.42)*14)-.03*str_,-.02)@RZ(-.62+sw)@RX(.50); s.draw(memo('lfb',leafbig),M,mat(flags=TWO,trans=.95,wrap=.45,spec=.5,gloss=40,rim=.4,namp=.10,nscale=9)); s.draw(memo('lfb',leafbig),T(-2.9,1.25,-2.2)@RZ(-1.9)@RX(.3)@S(1.1),mat(flags=TWO,trans=.9,wrap=.4)); s.draw(memo('lfb',leafbig),T(2.1,-2.0,-1.6)@RZ(.6)@RX(-.2)@S(1.05),mat(flags=TWO,trans=.9,wrap=.4))
    n,m=memo('dropm',dropm); w=.022*math.sin(t*5.2)*(.4+hitd(t,160.35,.7)+hitd(t,158.05,.7)); rr=.47; sy=1+w+.22*str_; sx=(1-w)*(1-.07*str_); V=m.V; top=np.clip((n[:,1]-.45)/.55,0,1); neck=top**2.2; V[:,0]=.34+n[:,0]*rr*sx*(1-.55*neck*(fa<=.02)); V[:,1]=-.02+fy*1.-.10*str_+n[:,1]*rr*sy+(.16+.10*str_)*neck*(fa<=.02); V[:,2]=n[:,2]*rr*sx*(1-.55*neck*(fa<=.02)); V[:,3:6]=n; V[:,6:9]=np.clip(dropcol(n,w),0,4); m.update(); s.draw(m,I4,mat(flags=UNLIT|NOSH))
    r=memo('bok',lambda:(lambda r:np.c_[r.uniform(-9,9,90),r.uniform(-5,5,90),r.uniform(-15,-7,90),r.uniform(.25,.62,90),r.rand(90),r.rand(90)])(rnd(158))); c=np.where((r[:,4]>.55)[:,None],(1.1,.75,.32),np.where((r[:,4]>.3)[:,None],(.45,.75,.35),(1.0,.55,.55)))*(.10+.22*r[:,5])[:,None]; P=r[:,:3].copy(); P[:,0]+=.2*np.sin(t*.3+r[:,4]*9); s.parts.append(parts(P,c*(1+.3*np.sin(t+r[:,5]*9))[:,None],r[:,3],1.)); s.parts.append(dust(t,60,((-2,-1.5,-1.2),(2,1.5,1.4)),59,(1.3,1.0,.5),.006))
    for x,y,q in ((-.10,1.02,.035),(.62,.98,.05),(.02,1.5,.028),(.95,1.52,.045)): s.draw(memo('dew',lambda:sphere(1,16,10,'#eaf6ff')),M@T(x*.5-.2,y*.9,.05)@S(q),mat(spec=2.,gloss=90,rim=1.6,wrap=.6,flags=NOSH))
    s.ly=lambda L,t:(L.line(47,t,150,500,78,al='l',out=164.3,shade=2.0),L.line(48,t,150,606,78,al='l',out=164.3,shade=2.0),L.line(49,t,960,950,80,out=167.1,shade=2.1)); return s

# ================================================================ the drop lands: colour runs through a grey world (165.15 - 172.0)
from sc_d import bench
def cx3(z): return 3.2*np.sin(z*.045)*np.clip(-z/20,0,1)
def _vh(x,z): d=np.abs(x-cx3(z)); w=np.clip((d-5.5)/24,0,1); return .10*np.sin(x*.8+.5)*np.cos(z*.6)+w*w*(3-2*w)*(7.5+6*fbm(x*.03+2,z*.03,0*x,4))+.02*d
def vh1(x,z): return float(np.ravel(_vh(np.array([float(x)]),np.array([float(z)])))[0])
def lumg(c): c=col(c); l=float(c@np.array([.30,.55,.15])); return np.array([.92,.94,1.10])*(l*.62+.05)
def gmesh(m): q=Mesh(m.V.copy(),m.F); l=q.V[:,6:9]@np.array([.30,.55,.15]); q.V[:,6:9]=(l*.60+.05)[:,None]*np.array([.92,.94,1.10]); return q
def gcast(n):
    def mk():
        hx=lambda c:'#%02x%02x%02x'%tuple(int(255*min(1,v)**(1/2.2)) for v in lumg(c)); k=dict(CAST[n]); k['skin']=hx(SK[k['skin']]) 
        for a in ('hairc','hatc','top','trim','legs','shoe','scarf','beard'): 
            if k.get(a) is not None and isinstance(k.get(a),str): k[a]=hx(k[a])
        return Person(**k)
    return memo(('gc',n),mk)
def _vale():
    nx,nz=150,360; u=np.linspace(-1,1,nx); gx=np.sign(u)*np.abs(u)**1.8*95; gz=np.linspace(16,-230,nz); X,Z=np.meshgrid(gx,gz,indexing='ij'); Y=_vh(X,Z); P=np.stack([X,Y,Z],-1); m=Mesh(vtx(P.reshape(-1,3),(0,1,0)),grid_faces(nx,nz)); 
    from world import _renorm
    _renorm(m); sg=np.sign(m.V[:,4:5]+1e-9); m.V[:,3:6]*=sg
    if (sg<0).mean()>.5: m.F=m.F[:,::-1].copy()
    n=fbm(X*.3,Z*.3,0*X,5)[...,None]; pth=np.clip(1.9-np.abs(X-cx3(Z)),0,1)[...,None]; c=hexc('#4fae5a')*(.50+.85*n)*(1-pth)+hexc('#e0b27c')*(.75+.4*n)*pth; g=(c@np.array([.3,.55,.15]))[...,None]*np.array([.92,.95,1.12])*.72+.02; r=rnd(171); H_=[]
    for i in range(30):
        z=-9-6.6*(i//2)-r.uniform(0,2); sd=1 if i%2 else -1; x=float(cx3(z))+sd*r.uniform(7.2,9.6); H_.append((r.randint(0,6),x,vh1(x,z)-.15,z,-sd*math.pi/2+sd*.35+r.uniform(-.2,.2),r.uniform(1.5,1.95)))
    T_=[]; 
    while len(T_)<330:
        z=r.uniform(-215,6); x=float(cx3(z))+r.choice([-1,1])*(8.8+50*r.rand()**1.5); 
        if min(math.hypot(x-h[1],z-h[3]) for h in H_)<3.4: continue
        T_.append((x,vh1(x,z)-.1,z,r.uniform(1.7,3.4),r.randint(0,4)))
    n=5200; x=r.normal(0,1,n)*9; z=r.uniform(-120,4.5,n); x=cx3(z)+np.where(np.abs(x)<1.5,np.sign(x)*(1.5+r.rand(n)*3),x); G=insts(np.c_[x,_vh(x,z)-.02,z],r.uniform(1.0,1.9,n),r.uniform(0,6,n),np.c_[r.uniform(.8,1.15,n),r.uniform(.9,1.15,n),r.uniform(.75,1.,n)],r.rand(n)); m2=3600; x=r.normal(0,1,m2)*7; z2=r.uniform(-130,4,m2); x=cx3(z2)+np.where(np.abs(x)<2.9,np.sign(x)*(2.9+r.rand(m2)*2.5),x); F=insts(np.c_[x,_vh(x,z2)-.02,z2],r.uniform(1.2,2.5,m2),r.uniform(0,6,m2),1.,r.rand(m2)); return m,c.reshape(-1,3),g.reshape(-1,3),H_,np.array(T_),G,F,r.randint(0,5,m2)
def greysky(): return sky('greysky',lambda d: grad(d,[(-.3,'#8a8c98',.5),(0,'#b4b6c4',.62),(.2,'#9a9cb0',.52),(1,'#5a5c74',.42)])*(.75+.55*fbm(d[:,0]*2.2,d[:,1]*6,d[:,2]*2.2,5))[:,None])
def bowsky():
    ax=nrm((-.42,-.20,-1))
    def f(d):
        a=np.degrees(np.arccos(np.clip(d@ax,-1,1))); c=grad(d,[(-.3,'#a8c898',.6),(0,'#ffe2b0',.82),(.08,'#a8d8f0',.80),(.3,'#5aa8ec',.70),(1,'#2a6ad0',.62)])+np.clip(fbm(d[:,0]*2.2,d[:,1]*6,d[:,2]*2.2,6)-.50,0,1)[:,None]*2.4*hexc('#fffaf0'); hue=np.clip((a-36.5)/6.5,0,1); B=np.array([[.5,.2,1.],[.15,.45,1.],[.1,.9,.5],[1.,.95,.15],[1.,.5,.1],[1.,.12,.12]]); k=hue*5; i=np.clip(k.astype(int),0,4); q=(k-i)[:,None]; w=(np.clip((a-36.)/1.2,0,1)*np.clip((43.6-a)/1.2,0,1))[:,None]*np.clip(d[:,1:2]*6+.15,0,1); return c*(1-.10*w)+(B[i]*(1-q)+B[i+1]*q)*w*.30
    return sky('bow',f)
def zcam(a): return 4.3-16.*(a-.5*(1-math.exp(-a/.5)))
@shot(TDR,172.02,8)
def s17(t):
    a=t-TDR; z=zcam(a); up=eio(lin(169.9,172.0,t)); R_=.6+(4.3-z)+15.5*eout(a/1.5,2)*(a>0)+190*ein(lin(169.6,171.9,t),1.7); x=float(cx3(z)); eye=np.array([x,vh1(x,z)+lerp(.42,2.1,eio(lin(.05,1.1,a)))+.12*math.sin(t*3)+15*up,z]); z2=z-13; tg=np.array([float(cx3(z2)),lerp(.1,2.5,eio(lin(0,.9,a)))+16.5*up,lerp(-.4,z2,eio(lin(0,.7,a)))]); cam=Cam(eye+shake(t,.10*hitd(t,TDR,.3)),tg,lerp(44,62,eio(lin(0,.9,a))),roll=.05*math.sin(t*1.9)*(1-up),focus=lerp(4.5,13,lin(0,.6,a)),ap=.02)
    k=sm(.35,1.9,a); f3=lambda p,q: tuple(np.array(p)*(1-k)+np.array(q)*k); e=Env(keydir=nrm((.45,.72,.50)),keycol=f3((.55,.56,.66),(2.35,1.95,1.45)),sky=f3((.30,.31,.38),(.28,.36,.52)),gnd=f3((.10,.10,.12),(.14,.17,.08)),rimcol=f3((.3,.3,.36),(.8,.75,.6)),shc=(x,1,z-15),shr=24,shn=2048,fogd=.0042,fogcol=f3((.36,.37,.44),(.50,.62,.78)),fogsun=f3((.36,.37,.44),(.62,.66,.74)),skyA=greysky(),skyB=bowsky(),skymix=k,aon=768); s=Shot(cam,e,exposure=.86+.06*math.exp(-a/.6)+.02*pulse(t,.3,1),bloom=.36,vig=.36,contrast=1.05)
    m,c,g,H_,T_,G,F,kd=memo('vale',_vale); d0=np.hypot(m.V[:,0],m.V[:,2]); q=np.clip((R_-d0)/1.6,0,1)[:,None]; ed=np.exp(-((R_-d0-.6)/.9)**2)[:,None]; m.V[:,6:9]=g*(1-q)+c*q+ed*np.array([1.3,.85,.35])*.9; m.update(); s.draw(m,I4,gmat(GROUND,nscale=1.6,namp=.3))
    vis=lambda Z:(Z<z+3)&(Z>z-85); dG=np.hypot(G[:,3],G[:,11]); w=vis(G[:,11]); s.draw(memo('gpv',lambda:grass_patch(34,4,.20,('#3a9a50','#9ae080'),.55,.026)),scaled(G[w],np.maximum(eback_v((R_-dG[w])/2.4),1e-6)),GRASSM); s.draw(memo('gpvg',lambda:gmesh(grass_patch(34,4,.20,('#3a9a50','#9ae080'),.55,.026))),scaled(G[w][::2],np.maximum((R_<dG[w][::2])*.8,1e-6)),GRASSM)
    dF=np.hypot(F[:,3],F[:,11]); 
    for j,fm in enumerate(flowers5()): i=(kd==j)&vis(F[:,11]); s.draw(fm,scaled(F[i],np.maximum(eback_v((R_-dF[i]-.8)/2.6),1e-6)),GRASSM)
    tm=memo('vtree',lambda:[blobtree('#4fae62','#b0f08a',3),blobtree('#f08ab0','#ffd0dc',5),pine('#2f8a5a','#6fd08a',2),blobtree('#f2b03a','#ffe08a',7)]); tg_=memo('vtreeg',lambda:[gmesh(q) for q in tm]); dT=np.hypot(T_[:,0],T_[:,2]); on=R_>dT; pop=1+.35*np.exp(-np.maximum(R_-dT,0)/5)*on*np.sin(np.maximum(R_-dT,0)*.9)
    for j in range(4): i=T_[:,4]==j; s.draw(tm[j],insts(T_[i,:3],T_[i,3]*np.where(on[i],pop[i],1e-5),T_[i,0]),PAPER); s.draw(tg_[j],insts(T_[i,:3],T_[i,3]*np.where(on[i],1e-5,1),T_[i,0]),PAPER)
    hs=memo('houses',houses); hg=memo('housesg',lambda:[gmesh(q) for q in hs])
    for kk,hx,hy,hz,ha,hc in H_:
        if hz>z+6: continue
        dd=R_-math.hypot(hx,hz); M=T(hx,hy,hz)@RY(ha); s.draw(hs[kk] if dd>0 else hg[kk],M@S(hc*(1+(.10*math.exp(-dd/6)*math.sin(dd*.8) if dd>0 else 0))),gmat(PAPER,em=.25*(dd>0)))
    names=['man','mom','boy','oldman','teen','gran','dad','girl','heir','scribe','wise','wise2']; r=memo('vpp',lambda:rnd(172).uniform(0,1,(34,3)))
    for i in range(34):
        pz=-5.5-3.35*i-.8*r[i,0]; sd=1 if i%2 else -1; 
        if not z-58<pz<z+1.5: continue
        px=float(cx3(pz))+sd*(2.0+.55*r[i,1]); dd=R_-math.hypot(px,pz); nm=names[i%12]; py=vh1(px,pz); toc=math.atan2(x-px,(z+6)-pz)
        if dd<0: gcast(nm).draw(s,T(px,py,pz)@RY(toc*.4),dict(face='sad',head=(.38,0,0),lean=.10,hL=(.20,.56,.10),hR=(-.20,.56,.10)))
        else: kk=eback(lin(0,6,dd),1.8); hp=abs(math.sin(beatpos(t)*math.pi+i))*.16*min(1,dd/8); cast(nm).draw(s,T(px,py+hp,pz)@RY(toc*.8),dict(face='happy',head=(-.12*kk,0,.10*math.sin(t*5+i)),lean=-.03,hL=(lerp(.2,.46,kk),lerp(.56,1.36,kk),.08),hR=(-lerp(.2,.46,kk),lerp(.56,1.36,kk),.08)))
    gt=lerp(.34,1.0,eio(lin(168.6,171.5,t))); Mg=T(float(cx3(-178.)),vh1(float(cx3(-178.)),-178.)-.5,-178.)@S(7.6); put_gtree(s,t,gt,M=Mg,gold=.0,lk=.8*(R_>178),lg=.17,pal=BLOS if R_>176 else ('#70727e','#84868f','#5e606c'),size=.20,em=.01,n=26000)
    zg=zcam(170.55-TDR); greatwords(s,50,t,z=zg,k=1.26,y0=6.4,em=.34,M=T(float(cx3(zg)),0,0),c='#ffd070')
    th=np.linspace(0,TAU,360); rx,rz=np.cos(th)*R_,np.sin(th)*R_; iv=(rz<z+4); Pr=np.c_[rx,_vh(rx,rz)+.3+.15*np.sin(th*40+t*9),rz][iv]; s.parts.append(parts(Pr,np.array([5.5,3.3,1.2])*(.5+.5*math.exp(-a*.4))*sm(.02,.42,a)*nearfade(Pr,cam.eye,2.2,7.),.30)); n=520; r2=memo('vsp',lambda:rnd(173).uniform(0,1,(n,5))); lag=r2[:,0]*16; an=-math.pi/2+(r2[:,1]-.5)*2.2; q=R_-lag; P=np.c_[np.cos(an)*q,0*q,np.sin(an)*q]; P[:,1]=_vh(P[:,0],P[:,2])+.3+lag*.30*(.3+r2[:,2])+.2*np.sin(t*4+r2[:,3]*9); s.parts.append(parts(P,np.outer((q>.2)*(1-lag/16)*(.4+r2[:,4]),(5.,3.,1.1))*nearfade(P,cam.eye,1.0,4.5),.07+.07*r2[:,3]))
    if a<1.1: n=70; r3=memo('vsl',lambda:rnd(174).uniform(0,1,(n,3))); an=r3[:,0]*TAU; v=1.2+2.2*r3[:,1]; y=(2.2+2.8*r3[:,2])*a-4.9*a*a; s.parts.append(parts(np.c_[np.cos(an)*v*a,np.maximum(y,-1),np.sin(an)*v*a],np.outer(y>0,(2.2,2.9,3.6)),.022+.02*r3[:,2])); s.parts.append(part((0,.15,0),np.array([9,5.5,2.2])*.24*sm(0,.16,a)*math.exp(-a/.45),.9))
    bd=memo('bird',lambda:None) or None
    n=26; r4=memo('brd',lambda:rnd(175).uniform(0,1,(n,4))); ta=max(0,t-166.6); wg=memo('wingw',lambda:Mesh(vtx([(0,0,.05),(0,0,-.07),(.30,.02,-.06),(.12,0,.06)],(0,1,0),(1,1,1)),[(0,1,2),(0,2,3)])); bp=np.c_[x+(r4[:,0]-.5)*16+np.sin(t+r4[:,1]*9)*1.2,2+ta*1.6*(.6+r4[:,2])+np.sin(t*2+r4[:,3]*9)*.4+up*9,z-11-13*r4[:,1]-ta*.8]
    if ta>0:
        for sd in (-1,1): 
            M=np.array([(T(p)@RY(math.pi+.2*math.sin(i))@S(sd*1.15,1.15,1.15)@RZ(.15+.75*math.sin(t*15+i*1.7)))[:3].ravel() for i,p in enumerate(bp)]); I=np.zeros((n,16),f4); I[:,:12]=M; I[:,12:15]=1.; s.draw(wg,I,mat(flags=TWO,wrap=.8,em=.04))
    s.ly=lambda L,t:L.line(49,t,960,950,80,out=167.1,shade=2.1); return s

# ================================================================ many lights, one tree (172.0 - 179.4)
TH2=bar(97)
def _arms():
    r=rnd(181); n=2100; k=r.randint(0,7,n); return k,r.uniform(0,1,n),r.normal(0,1,n),r.rand(n),r.uniform(1.15,1.5,n)
def armpos(k,q,w,t,v=1.75):
    L=62.; s=(q*L-v*(t-172.))%L; r=7.5+s; th=k*TAU/7+.052*s+.35*np.sin(s*.11+k); w2=w*(.9+.030*s); x=np.cos(th)*r-np.sin(th)*w2; z=np.sin(th)*r+np.cos(th)*w2; dth=.052+.0385*np.cos(s*.11+k); dx=np.cos(th)-np.sin(th)*r*dth; dz=np.sin(th)+np.cos(th)*r*dth; return x,z,np.arctan2(-dx,-dz),r,np.clip(s/3,0,1)*np.clip((L-s)/4,0,1)
@shot(172.02,179.38,7)
def s18(t):
    a=t-172.02; b=t-TH2; br=sm(-.10,.60,b); rise_=eio(lin(172.6,177.4,t)); GX,GZ,_,_,_=armpos(np.array([1]),np.array([31.7/62.]),np.array([0.]),min(t,175.)); g_=np.array([float(GX[0]),0,float(GZ[0])]); gn=g_/np.linalg.norm(g_); cv=lambda p: float(_hill(p[0],p[2]))-float(p[0]**2+p[2]**2)*CURV; e0=g_+gn*4.6+np.array([gn[2],0,-gn[0]])*-.6; e0[1]=cv(e0)+1.05; ang=math.atan2(gn[2],gn[0])-.80*eio(lin(172.9,179.6,t)); R_=lerp(44,55,rise_)+6*sm(0,1.6,b); e1=np.array([math.cos(ang)*R_,lerp(9,25.5,rise_)+5*sm(0,1.6,b),math.sin(ang)*R_]); bl=eio(lin(172.6,175.6,t)); eye=e0*(1-bl)+e1*bl; t0_=g_*.86+np.array([0,cv(g_)+2.0,0]); tg=t0_*(1-bl)+np.array([0,lerp(6.,3.6,rise_)+3.6*sm(-.1,1.2,b),0])*bl; cam=Cam(eye+shake(t,.16*hitd(t,TH2,.4)),tg,lerp(44,50,rise_),focus=lerp(4.7,R_,sm(.5,2.4,a)),ap=.04*(1-rise_)+.01)
    e=night_env(t,1.05+.5*br+.03*pulse(t,.35,1)); e.keycol=(.26,.30,.62); e.shr=42; e.sky=(.052,.060,.150); e.shc=(eye[0]*.5*(1-bl),4,eye[2]*.5*(1-bl)); e.shr=lerp(26,44,bl); e.gnd=(.05,.045,.05); s=Shot(cam,e,exposure=1.05+.10*hitd(t,TH2,.7),bloom=.48+.12*hitd(t,TH2,.7),vig=.44,rays=.22*br,rx=.5,ry=.30,rthr=1.1); put_land(s,1.1,trees=False,vill=False); Hw,Pw=memo('walkland',walkland); put_village(s,Hw,1.1); put_trees(s,Pw); put_meadow(s,curv=CURV,fl=.55,gh=.17); put_gtree(s,t,1.,gold=.55+.45*br,lk=1.2+1.45*br*(.95+.05*pulse(t,.35,1)),em=.05+.10*br,size=.17)
    k,q,w,h,sc=memo('arms',lambda:(lambda A:tuple(v[~((A[0]==1)&(A[1]*62>21)&(A[1]*62<47))] for v in A))(_arms())); x,z,yw,r,al=armpos(k,q,np.clip(w,-1.9,1.9),t); x,z=apart(x,z,.74); y=_hill(x,z); P=np.c_[x,y,z]; far=np.linalg.norm(P-eye,axis=1)>3.2; put_crowd(s,P,yw,h,t,sc*np.maximum(al*far,1e-5),.06,gmat(CL,curv=CURV)); wv=np.exp(-((np.hypot(x,z)-34*max(b,0))/4.)**2)*(b>0); Lp=np.c_[x+np.sin(yw)*.42*sc,y+1.12*sc-(x*x+z*z)*CURV,z+np.cos(yw)*.42*sc]; s.parts.append(parts(Lp,np.outer(al*far*(.75+.25*np.sin(t*5+h*40)+1.3*wv+.5*br),(5.2,2.95,1.05)),.19+.16*wv))
    # those we know, walking beside us
    for i,(nm,k_,s0,w0) in enumerate((('girl',0,31.5,.35),('boy',0,30.95,-.05),('man',0,32.15,-.45),('gran',0,32.75,.30),('mom',0,33.3,-.30),('teen',0,30.3,.40),('oldman',0,33.9,.25),('dad',0,29.7,-.35),('heir',0,34.5,-.3),('scribe',0,29.1,.3))):
        X,Z,yy,rr,_=armpos(np.array([1]),np.array([s0/62.]),np.array([w0]),t); X,Z,yy=float(X[0]),float(Z[0]),float(yy[0]); K=CAST[nm].get('k',1.); ph=a*1.75/(4*.28*K)+i*.37; c_=float(X*X+Z*Z)*CURV; M=T(X,float(_hill(X,Z))-c_,Z)@RY(yy); p=walkp(ph,.28,.10,.0,.03,.05); p.update(hL=(.13,.86,.30),hR=(-.13,.86,.30),face='happy' if i%2 else 'smile',head=(-.12,.0,.03*math.sin(t*2+i))); cast(nm).draw(s,M,p); o=xfp(M@S(K),(0,.95,.36)); s.parts.append(np.concatenate([part(o,np.array([13,9,4.5]),.05),part(o,np.array([1.9,1.05,.36])*(1+1.5*hitd(t,TH2,.5)),.34)])); 
        if i<6: e.light(o+np.array([0,.06,0]),GOLD*.36,.12,.0016,5.)
    # up to heaven
    if b>0:
        n=1500; r=memo('col',lambda:rnd(182).uniform(0,1,(n,5))); yy=(r[:,0]*70+b*(26+30*r[:,1]))%70; kk=np.clip(b*3-yy/46,0,1)*np.clip((70-yy)/30,0,1); th=r[:,2]*TAU+yy*.09+t*.8; rr=(.8+5.2*r[:,3]**1.5)*(1+.012*yy); s.parts.append(parts(np.c_[np.cos(th)*rr,3+yy,np.sin(th)*rr],np.outer(kk*(.4+r[:,4]),(5.5,3.4,1.3)),.10+.12*r[:,4])); [ringwave(s,t,tt,v=66,life=1.9,n=480,w=.26,c=(0,.5,0)) for tt in (TH2,bar(97)+.9)]
        up=memo('upl',lambda:rnd(183).uniform(0,1,(len(h),2))); u=np.clip((b-np.hypot(x,z)/34-.1)/1.6,0,1.2); s.parts.append(parts(np.c_[Lp[:,0]*(1-.25*u),Lp[:,1]+u*u*22*(.5+up[:,0]),Lp[:,2]*(1-.25*u)],np.outer((u>0)*(1.2-u)*al,(3.2,1.9,.7)),.16))
    s.parts.append(stars(t,1100,3,420,eye=cam.eye,lo=.02)); s.ly=lambda L,t:(L.line(51,t,960,955,78,out=175.35),L.line(52,t,960,955,82,out=179.2)); return s
# ================================================================ every one home: the long table (179.4 - 186.6)
def _table():
    P=[]; 
    for i in range(44): P.append(rbox(1.36,.07,1.18,.02,jit('#a8704a',rnd(i),.10)).xf(T(0,.66,2.2-1.2*i)))
    for i in range(0,44,2): P+= [rbox(.10,.66,.10,.02,'#6a4432').xf(T(sx*.52,.33,2.2-1.2*i)) for sx in(-1,1)]
    P.append(rbox(.44,.006,54,.002,'#f4e2c4').xf(T(0,.70,-23.6)))
    # the left bench has a gap: the place that was kept for him
    P+=[rbox(.40,.06,54,.02,'#8a5a3e').xf(T(1.10,.40,-23.6)),rbox(.40,.06,6.28,.02,'#8a5a3e').xf(T(-1.10,.40,.26)),rbox(.40,.06,46.85,.02,'#8a5a3e').xf(T(-1.10,.40,-27.205))]
    for sx in(-1,1): P+=[rbox(.34,.40,.08,.02,'#6a4432').xf(T(sx*1.10,.2,2.4-2.4*i)) for i in range(22)]
    return merge(P)
def _food():
    r=rnd(191); P=[]; pl=lathe([(0,.0),(.10,.0),(.15,.02),(.14,.028),(.09,.014),(0,.012)][::-1],18,'#f4ecdc'); bowl=lathe([(0,.0),(.07,.0),(.13,.07),(.12,.075),(.06,.02),(0,.02)][::-1],18,'#4a8a9a'); cup=lathe([(0,0),(.035,0),(.042,.09),(.036,.09),(.03,.02),(0,.02)][::-1],12,'#e0a24a')
    for i in range(62):
        z=1.8-.85*i
        for sx in(-1,1): P.append(pl.xf(T(sx*.46,.70,z))); P.append(cup.xf(T(sx*.40,.70,z-.24))); P.append(sphere(1,10,7,r.choice(['#e8a04a','#d8584a','#8ab04a','#f0c86a'])).xf(T(sx*.46+r.uniform(-.03,.03),.735,z)@S(.05,.035,.05)))
        if i%3==0: P.append(bun_().xf(T(r.uniform(-.05,.05),.75,z+.1)@RY(r.uniform(0,3))@S(1.2)))
        if i%3==1: P.append(bowl.xf(T(0,.70,z))); P+=[sphere(.045,10,7,c).xf(T(x,.79+y,z+q)) for x,y,q,c in((-.04,0,.02,'#f0902a'),(.04,0,-.03,'#f0902a'),(0,.04,0,'#f5a03a'))]
    return merge(P)
@shot(179.38,186.50,8)
def s19(t):
    k2=eio(lin(183.1,186.5,t)); k1=eio(lin(179.3,182.6,t)); eye=np.array([lerp(3.05,2.35,k1)+1.1*k2,lerp(1.42,1.58,k1)+2.0*k2,lerp(3.2,-1.3,k1)+5.2*k2]); tg=np.array([lerp(-.4,-.75,k1)+.45*k2,lerp(.92,1.05,k1)+1.75*k2,lerp(-1.6,-3.1,k1)-5.5*k2]); dk=sm(185.5,186.45,t); cam=Cam(eye,tg,40,focus=float(np.linalg.norm(eye-np.array([-1.,1.0,-3.0])))+2.5*k2,ap=.04*(1-.6*k2))
    e=Env(keydir=nrm((.55,.75,.35)),keycol=tuple(np.array([.30,.30,.52])*(1-.8*dk)),sky=tuple(np.array([.11,.10,.19])*(1-.85*dk)),gnd=tuple(np.array([.10,.06,.05])*(1-.85*dk)),rimcol=tuple(np.array([.5,.38,.45])*(1-.8*dk)),shc=(0,.8,-3),shr=7,shn=1536,fogd=.012,fogcol=tuple(np.array([.10,.075,.15])*(1-dk)),fogsun=tuple(np.array([.30,.18,.16])*(1-dk)),sund=(0,.1,-1),skyA=night_sky(),skygain=1-.8*dk); s=Shot(cam,e,exposure=1.18,bloom=.45,vig=.48,contrast=1.04); g=memo('tgr',lambda:terrain(lambda x,z:-.02+.10*np.sin(x*.4+1)*np.cos(z*.3)*np.clip(np.abs(x)/3-1,0,1),-40,40,-90,20,80,90,lambda X,Y,Z,N:hexc('#3f7a52')*(.6+.7*fbm(X*.8,Z*.8,0*X,4))[...,None])); s.draw(g,I4,GROUND,static=True); G=memo('tgg',lambda:(lambda r:(lambda x,z:insts(np.c_[x,0*x-.03,z],r.uniform(.7,1.2,2600),r.uniform(0,6,2600),1.,r.rand(2600)))(np.where(r.rand(2600)<.5,-1,1)*(1.7+14*r.rand(2600)**1.6),r.uniform(-60,4,2600)))(rnd(192))); s.draw(memo('gpt',lambda:grass_patch(34,4,.20,('#2f7a4a','#7ac078'),.55,.026)),G,GRASSM,static=False); s.draw(memo('ltab',_table),I4,gmat(CL,namp=.3,nscale=7,nbump=.08,spec=.12),static=True); s.draw(memo('lfood',_food),I4,POL,static=True)
    put_gtree(s,t,1.,M=T(0,-.3,-64)@S(4.6),gold=.55,lk=1.2*(1-dk),lg=.11,size=.19,em=.06*(1-dk),n=24000)
    fw_=nrm(tg-eye); LN=memo('tlan',lambda:np.array([(x+.12*math.sin(i*3),2.65+.30*math.cos(i*1.3)+.16*abs(x),2.4-1.5*i+x*.3) for i in range(34) for x in(-1.7,0,1.7)])); on=.93+.04*pulse(t,.4,2); s.draw(memo('lant',lantern),insts(LN,.95,LN[:,2],1.),mat(em=.40*on*(1-dk)+.01,flags=NOSH,trans=.4)); s.parts.append(parts(LN,np.tile(np.array([1.7,.92,.32])*on*(1-dk),(len(LN),1)),.30)); s.lines.append(np.array([[*LN[i],*LN[i+1],.16,.12,.10,.16,.12,.10,.008,.6] for i in range(len(LN)-1) if i%3<2 and min((LN[i]-cam.eye)@fw_,(LN[i+1]-cam.eye)@fw_)>2.6],f4).reshape(-1,14))
    for zc in np.arange(2,-34,-3.2): 
        if len(e.lights)<15 and zc<eye[2]+2.5: e.light((0,2.3,zc),WARM*1.55*on*(1-dk),.25,.0009,6.5)
    cd=memo('cdl',candle); 
    for i in range(14): 
        z=1.35-2.55*i; s.draw(cd,T(.0,.70,z),CL); 
        if i<9: flame(s,(0,.925,z),t+i*1.7,1-.9*dk,.028)
    e.light((0,1.05,-2.4),WARM*.42*flick(t)*(1-dk),.08,.002,3.2); SEAT=-3.35; Lft=[('oldman',1.75),('dad',.90),('gran',.05),('boy',-.80),('man',-1.65),('girl',-2.50),(None,SEAT),('father',-4.20),('mom',-5.05),('scribe',-5.90),('teen',-6.75)]; Rgt=[('pio',-4.00),('wise',-5.02),('wise2',-6.14),('kid2',-7.05)]; hv=sm(182.75,183.2,t)
    from sc_d import pates
    def seat(P,nm,x,z,ry,i):
        K=P.k; nod=math.sin(t*1.8+i*2.1); lk=0.; d_=SEAT-z; 
        if t>181.2 and nm!='x': lk=clamp(math.atan2(-(d_)*(1 if x<0 else -1),2.0 if x>0 else .9),-1.0,1.0)*sm(181.3,182.3,t)
        hipd=(.46-.42*K)/K-.02; arm=hv*(1 if i%2 else .85); fl=.0; P.draw(s,T(x,0,z)@RY(ry),dict(hip=hipd,lean=.06+.03*nod*(1-hv),head=(.02+.05*nod-.10*hv,lk if abs(lk)>.02 else .28*math.sin(t*.7+i*1.9),.06*math.sin(t*2.3+i)),face='happy' if (i+int(t*1.1))%3 or hv>.5 else 'smile',hL=(lerp(.20,.35,arm),lerp(.70,1.47+.04*math.sin(t*6+i),arm),lerp(.38,.15,arm)),hR=(lerp(-.20,-.35,arm),lerp(.70,1.47-.04*math.sin(t*6+i),arm),lerp(.38,.15,arm)),fL=(.10,-hipd*0+.0,.40),fR=(-.10,0,.40),hipy=.46))
    ex=memo('extras',pates); SC=memo('seatcoat',lambda:{**{n:Person(**dict(CAST[n],style='coat',legs='#6a4a3a',shoe='#4a3022')) for n in ('scribe','heir')},'father':Person(skin=1,hair='short',hairc='#ece6de',beard='#f0ebe4',style='coat',top='#b8604a',trim='#e8c08a',buttons=False,legs='#6a4a3a',shoe='#4a3022')}); get=lambda nm: SC[nm] if nm in SC else ex[nm] if nm in ex else cast(nm)
    for i,(nm,z) in enumerate(Lft):
        if nm: seat(get(nm),nm,-1.10,z,math.pi/2,i)
    for i,(nm,z) in enumerate(Rgt): seat(get(nm),nm,1.10,z,-math.pi/2,i+20)
    u=eio(lin(180.7,182.45,t)); sit=eio(lin(182.45,182.98,t)); x=lerp(-4.3,-1.10,u); p=mixp(dict(hL=(lerp(.27,.36,hv),lerp(.62,1.46,hv),.14),hR=(-lerp(.27,.36,hv),lerp(.62,1.46,hv),.14)),walkp((x+4.3)/(4*.30),.30,.10,.5,.04,.05),1-sm(.88,1.,u)); p.update(face='smile' if t<182.2 else 'happy',head=(-.04,0,0),hip=-.0*sit,lean=.05*sit); 
    traveler2().draw(s,T(x,0,SEAT)@RY(math.pi/2),p); orb(s,(-1.0,1.95+.05*math.sin(t*3),SEAT+.02),.5*sm(182.9,183.1,t)*(1-dk)+.5*hitd(t,182.98,.3)*(t>182.98)+1e-4,.020,.002,3.)
    n=110; r=memo('tcr',lambda:rnd(193).uniform(0,1,(n,2))); i=np.arange(n); z=-7.7-.43*i; sd=np.where(i%2==0,-1,1); z=-7.7-.86*(i//2); put_crowd(s,np.c_[sd*1.12,0*z-.10+.14*hv*np.abs(np.sin(t*8+r[:,0]*9)),z],np.where(sd<0,math.pi/2,-math.pi/2),r[:,0],t,.98,.03); s.parts.append(dust(t,110,((-3,.4,-9),(3,3.0,2.5)),57,np.array([1.8,1.1,.45])*(1-dk),.006))
    s.ly=lambda L,t:(L.line(53,t,960,965,74,out=181.2),L.line(54,t,960,965,78,out=185.6)); return s
def flick(t): return .95+.022*math.sin(t*3.3)+.016*math.sin(t*5.7+2)
