from film import *
from sc_a import _xfi,sprout,flowers5,eback_v,scaled,night_sky,CURV
from stage import hug as hug_,gd,arms_open,runto,Steps
from sc_c import put_gtree,greatwords,ringwave,word3,slam,heart,umbrella
from sc_d import mixp,IDLE,Walk,stride,bench,palms
from people import kneel,sit,perch,Box
import town as TN, landmarks as LM, highpass as EP
from village import bench_
# ================================================================ the storm (101.4 - 111.2)
WV=[(.50,.16,1.0,.15),(-.28,.42,1.35,1.9),(.95,-.22,1.9,4.1),(1.5,1.1,2.4,.7),(-2.2,1.5,3.1,2.2),(3.4,2.4,4.2,5.)]; WA=[.62,.42,.22,.095,.05,.026]
def seah(x,z,t,A):
    h=0*x; dx=0*x; dz=0*x
    for (a,b,w,p),k in zip(WV,WA): q=a*x+b*z+w*t+p; s=np.sin(q); h=h+k*A*(s+.25*s*s); c=np.cos(q)*(1+.5*s)*k*A; dx=dx+a*c; dz=dz+b*c
    return h,dx,dz
_sea={}
def seamesh(t,A,cx,cz,deep,crest,n=170,R=46.,foam=.8,B=None):
    if n not in _sea: u=np.linspace(-1,1,n); g=np.sign(u)*(np.abs(u)**1.7); X,Z=np.meshgrid(g*R,g*R,indexing='ij'); V=vtx(np.stack([X,0*X,Z],-1).reshape(-1,3),(0,1,0)); _sea[n]=(X.ravel(),Z.ravel(),Mesh(V,grid_faces(n,n)[:,::-1])); _sea[n][2].id
    X,Z,m=_sea[n]; x,z=X+cx,Z+cz; h,dx,dz=seah(x,z,t,A); fade=np.clip(1.25-np.hypot(X,Z)/R,0,1); h=h*fade; V=m.V; V[:,0]=x; V[:,1]=h; V[:,2]=z
    if B is not None: # the water parts around the hull, so none of it ever shows inside the boat
        I=np.flatnonzero((np.abs(x-B[0,3])<1.75)&(np.abs(z-B[2,3])<1.75)); Bi=np.linalg.inv(B); P=np.c_[x[I],h[I],z[I]]@Bi[:3,:3].T+Bi[:3,3]; q=np.abs(P[:,0])/1.47; w=.585*np.clip(1-q**2.6,0,1)**.62; a=np.abs(P[:,2])/np.maximum(w,1e-6); ok=(q<1)&(a<1); y0=-.22+.30*q**3; y1=.22+.26*q**2.2; yh=y0+(y1-y0)*np.clip(a,0,1)**3.056-.035; k=ok&(P[:,1]>yh); P[k,1]=yh[k]; W_=P[k]@B[:3,:3].T+B[:3,3]; j=I[k]; V[j,0]=W_[:,0]; V[j,1]=W_[:,1]; V[j,2]=W_[:,2]
    N=np.stack([-dx*fade,np.ones_like(x),-dz*fade],1); V[:,3:6]=N/np.linalg.norm(N,axis=1,keepdims=True); k=np.clip(h/(1.1*max(A,.25))*.5+.42,0,1)[:,None]; f=(np.clip((h/(max(A,.2)*1.0)-.62)*2.6,0,1)*fbm(x*1.7,z*1.7,0*x+t*.2,3)*foam*min(1,A*1.4))[:,None]; V[:,6:9]=deep*(1-k)+crest*k; V[:,9]=np.clip(f[:,0]*1.25,0,.95); m.update(); return m
SEAM=mat(flags=SEA|NOSH,em=1.)
def _farsea(i=45.,o=450.):
    """the calm sea beyond the waves, open in the middle, so it never shows through a trough"""
    P=[(-o,-o,o,-i),(-o,i,o,o),(-o,-i,-i,i),(i,-i,o,i)]; return Mesh(vtx([(x,0,z) for a,b,c,d in P for x,z in ((a,b),(c,b),(c,d),(a,d))],(0,1,0)),[(k+a,k+b,k+c) for k in range(0,16,4) for a,b,c in ((0,2,1),(0,3,2))])
HULLS=('#2f7f8a','#c8503f','#3f6f94','#d89a3a','#4f7f58','#7a5a94')
def put_boat(s,M,k=0,up=0.):
    """a rowing boat on the water, bow towards +x, with a hook for the lantern at (-1, 1.2+up)"""
    TN.put(s,memo(('boat3',k%6,up),lambda:LM.boat3(HULLS[k%6],up=up)),inst(M),0.,static=False)
TRAVL=dict(jaw=1.04,chin=1.15,nose=(.108,.102,.135),brow=1.25,eyec='#4a6a4a',blush=.45)
def traveler(): return memo('trav',lambda:Person(skin=1,hair='short',hairc='#3a2418',hat='hood',hatc='#4a6a9a',style='robe',top='#4a6a9a',trim='#35507a',buttons=False,look=TRAVL))
def rain(s,t,n,o,box=(9,6,9),c=(.45,.6,1.),k=1.,sl=.22):
    """n drops in a box round o; those close to the lens fade away"""
    r=memo(('rn',n),lambda:rnd(101).uniform(0,1,(n,3))); L=np.array(box,float); y=L[1]-((t*9.5+r[:,1]*L[1])%L[1]); x=(r[:,0]-.5)*L[0]+o[0]; z=(r[:,2]-.5)*L[2]+o[2]; q=np.clip((np.sqrt(((np.c_[x+sl*y,y+.2,z]-s.cam.eye)**2).sum(1))-1.3)/1.6,0,1)[:,None]; s.lines.append(np.c_[x+sl*y,y,z,x+sl*(y+.42),y+.42,z,np.array(c)*.55*k*q,np.array(c)*.12*k*q,np.full(n,.008),np.full(n,.7)].astype(f4))
def stormsky(): return sky('storm',lambda d: grad(d,[(-.2,'#1a2440',.5),(0,'#33456a',.5),(.2,'#1f2c50',.42),(.6,'#121a38',.42),(1,'#0a1028',.4)])*(.55+.95*fbm(d[:,0]*2.6,d[:,1]*5,d[:,2]*2.6,5))[:,None])
def dawnsea(): return sky('dawnsea',lambda d: grad(d,[(-.2,'#7a5a6a',.6),(0,'#ffc070',.95),(.07,'#ff9a78',.80),(.2,'#d878a0',.58),(.42,'#7a78c8',.5),(1,'#2f52a8',.5)])+cosdir(d,(.46,.10,-.88))**9*hexc('#ffd080')*.8+np.clip(fbm(d[:,0]*2.2,d[:,1]*10,d[:,2]*2.2,5)-.50,0,1)[:,None]*hexc('#ffb090')*1.6)
DRK=103.80
STORM=lambda:memo('stormp',lambda:TN.Place(-150.,236.,-.297,TN.WATER)); SUNR=nrm((.68,.085,-.73)) # the western end of the lake; from here the tree and the sunrise stand close together
@shot(101.38,111.18,8)
def s11a(t):
    P_=STORM()
    cal=sm(106.6,109.4,t); A=lerp(1.0,.55,sm(103.8,104.8,t))*(1-.80*cal); dk=sm(DRK,DRK+.25,t)*(1-sm(107.0,109.0,t)); dn=sm(107.1,109.6,t); st=(1-sm(103.7,104.1,t))
    turn=eio(lin(105.45,107.25,t)); yaw=lerp(math.pi-.25,.80,turn); x0=-1.5*(t-101.4)*(1-turn*0)+0.; bxp=kf(t,[(101.38,3.0),(103.8,.4),(105.4,-.2),(107.2,-.1),(111.2,7.5)]); bz=0.
    h,dx,dz=[float(q) for q in seah(np.array(bxp),np.array(bz),t,A)]; hb=h+.06; B=T(bxp,hb,bz)@RZ(math.atan(dx)*.75)@RX(-math.atan(dz)*.75)@RY(yaw+.10*math.sin(t*1.1)*A)
    fl=.11+.13*sm(101.45,102.0,t)*(1-sm(102.0,103.1,t)); cr=eio(lin(107.2,110.8,t)); u=lin(101.38,111.2,t)
    eye=np.array([bxp+lerp(.4,-1.7,turn)+.2*cr,lerp(1.5,1.75,turn)+.8*cr,lerp(5.2,4.7,turn)+1.6*cr])+shake(t,.030*st); tg=np.array([bxp+lerp(-.25,.95,turn)+1.4*cr,lerp(.72,.85,turn)+.45*cr,-.2*(1-turn)-1.6*turn-1.2*cr]); eye[1]=max(eye[1],float(seah(np.array(eye[0]),np.array(eye[2]),t,A)[0])+.55); cam=Cam(eye,tg,40,roll=.05*math.sin(t*1.3)*A*st,focus=float(np.linalg.norm(eye-[bxp,.6,0])),ap=.03)
    f3=lambda a,b,k: tuple(np.array(a)*(1-k)+np.array(b)*k); e=Env(keydir=nrm((lerp(.9,.62,dn),lerp(.35,.32,dn),lerp(-.35,-.70,dn))),keycol=f3(np.array([.16,.22,.42])*(1+9*fl)*(1-.85*dk)+.006,(2.9,1.65,.85),dn),sky=f3(np.array([.060,.085,.16])*(1+3.5*fl)*(1-.75*dk),(.22,.22,.36),dn),gnd=f3(np.array([.012,.02,.04])*(1-.6*dk),(.10,.08,.09),dn),rimcol=f3(np.array([.2,.3,.6])*(1-.6*dk),(1.,.6,.4),dn),shc=(bxp,.4,0),shr=4.5,shn=1024,fogd=lerp(.016,.0019,sm(.2,1.,dn)),fogcol=f3(np.array([.045,.065,.12])*(1-.75*dk),(.36,.24,.28),dn),fogsun=f3(np.array([.05,.07,.13])*(1-.75*dk),(1.0,.56,.30),dn),sund=SUNR,skyA=stormsky(),skyB=dawnsea(),skymix=dn,skygain=lerp((1+2.5*fl)*(1-.75*dk),1.,dn),suncol=(3.,1.7,.8),sunhalo=.55*dn,sunhp=70.,sunsize=.0011*dn,wamp=.16*(.35+.65*A),wscale=1.5,wspeed=1.3); TN.nice(e,.7)
    q_=cam.px(cam.eye+SUNR*100,1,1); s=Shot(cam,e,exposure=lerp(1.12,.86,dn),bloom=.5,vig=.5,rays=.32*dn,rx=float(q_[0])/16*9+.5*(1-9/16),ry=float(q_[1]),rthr=.9); deep=hexc('#08182a')*(1-dn)+hexc('#1a4a6a')*dn; crest=hexc('#24506c')*(1-dn)+hexc('#3f8a9a')*dn; s.draw(seamesh(t,A,bxp,0.,deep,crest,B=B),I4,SEAM)
    s.draw(memo('farsea',_farsea),T(bxp,-.35,0),gmat(SEAM,tint=deep*1.2)); put_boat(s,B,0,.46)
    # he crouches in the boat and holds his cloak shut, lifts his head when he sees the light, then gets up and throws his arms wide
    P=traveler(); up=sm(107.6,108.5,t); hd=sm(104.95,105.6,t); Mt=B@T(.05,.03,0)@RY(math.pi/2)@S(.86); v=lambda *q: xfd(Mt,q); o1,o2=sm(107.75,108.25,t),sm(108.0,108.7,t); h=lambda a,b,c: tuple((np.array(a)*(1-o1)+np.array(b)*o1)*(1-o2)+np.array(c)*o2); wv=.03*math.sin(t*5)
    kn=dict(IDLE,**kneel(P,.9)); kn.update(lean=.34-.26*hd+.03*math.sin(t*1.7)*A,sway=.05*math.sin(t*1.3)*A,head=(lerp(.30,-.18,hd),-.5*hd*(1-turn),0)); p=mixp(kn,dict(IDLE,lean=-.04,head=(-.20,0,0)),up); fist=o1<.5
    p.update(legs=1,floor=float(Mt[1,3])+.02,face='sad' if t<105.1 else 'wow' if t<107.4 else 'happy',hL=h((.060,.930,.21),(.34,.92,.24),(.44,1.46+wv,.10)),hR=h((-.052,.862,.22),(-.34,.92,.24),(-.44,1.46-wv,.10)),dL=h(v(-.80,.35,.25),v(.35,.55,.75),v(.12,1,.10)),dR=h(v(.80,.35,.25),v(-.35,.55,.75),v(-.12,1,.10)),nL=h(v(0,.1,-1),v(0,1,-.2),v(-.25,.1,1)),nR=h(v(0,.1,-1),v(0,1,-.2),v(.25,.1,1)),gL='grip' if fist else 'open',gR='grip' if fist else 'open',cL=.045,cR=.045); P.draw(s,Mt,p)
    on=(1-sm(DRK-.10,DRK+.22,t))*(.92+.05*math.sin(t*6.1))+sm(107.0,107.6,t); lp=xfp(B,(-1.0,1.50+.02*math.sin(t*4),.06*math.sin(t*3.2)*A)); s.draw(memo('lant',lantern),T(lp)@RZ(.35*math.sin(t*3.2)*A)@S(.85),mat(em=.05+.8*on,flags=NOSH,trans=.4)); 
    if on>.02: e.light(lp,WARM*1.1*on,.10,.004,5.); s.parts.append(part(lp,np.array([2.4,1.3,.45])*on,.16))
    if st>0: rain(s,t,620,(bxp,0,0),(12,6.5,11),k=st*1.35)
    # the far light that turns him around
    a=sm(104.75,105.5,t); g=a*(1+.25*math.sin(t*2.6))*(1-.75*dn); tr_=P_.loc((0.,15.,0.)); w=nrm((tr_[0],0,tr_[2])); far=np.array([bxp,4.6,0])+w*52.
    if dn>0 or a>0: TN.draw(s,P_,t,[(0,2,0)],night=1-.65*dn,lit=.26-.14*dn,water=False,lk=2.6*a*(1-.5*dn),em=.30*a*(1-.8*dn),hi=30.,mid=60.,lamplight=0,mtint=tuple(np.array([.20,.24,.36])*(1-dn)+np.array([.95,.72,.78])*dn))
    if a>0: s.parts.append(np.concatenate([part(tr_,np.array([9.,5.4,2.1])*g,2.6),part(tr_,np.array([2.4,1.35,.5])*g,10.),part(tr_,np.array([.34,.19,.07])*g,42.)])); e.light(far,GOLD*150*g,2.,.004,160.); m=60; q=np.linspace(.03,1,m); bx2=far[0]*q+eye[0]*(1-q); bz2=far[2]*q+eye[2]*(1-q); hh=seah(bx2,bz2,t,A)[0]; tw=np.clip(np.sin(np.arange(m)*2.7+t*6)+.4,0,1); s.parts.append(parts(np.c_[bx2+.5*np.sin(np.arange(m)*5+t*3)*q,hh*np.clip(1.2-np.hypot(bx2-bxp,bz2)/46,0,1)+.05,bz2],np.outer(tw*g*(1-.6*dn),(2.6,1.5,.55)),.05+.22*q))
    # others are out there too. Their lamps go out like his, and one after the other they turn round to the light
    for i,(ox,oz,ph) in enumerate(((3.2,-12,.3),(16,-15,1.2),(12,-22,2.1),(24,-12,.7),(27,-26,1.7),(5,-17,2.6),(34,-20,.2))):
        q=eio(lin(105.9+.25*i,107.9+.25*i,t)); X=ox+bxp*.6-1.; hh,ddx,ddz=[float(v)*clamp(1.25-math.hypot(X-bxp,oz)/46) for v in seah(np.array(X),np.array(oz*1.),t,A)]; M=T(X,hh+.13+.08*A,oz)@RZ(math.atan(ddx)*.7)@RX(-math.atan(ddz)*.5)@RY(lerp(math.pi-.25,.62,q)+.15*math.sin(ph*5)); put_boat(s,M,i+1); C_=cast(['dad','mom','teen','gran','man','oldman','boy'][i]); g=sm(107.8+.25*i,108.5+.25*i,t); u_=sm(108.7+.22*i,109.4+.22*i,t); ed=perch(C_)
        p=sit(C_,.163,ed); p.update(lean=.30*(1-g),head=(.25-.40*g,0,0),face='happy' if g>.5 else 'sad',hL=(lerp(.13,.40,u_),lerp(.80,1.36,u_),lerp(.27,.10,u_)),hR=(-lerp(.13,.40,u_),lerp(.80,1.36,u_),lerp(.27,.10,u_))); C_.draw(s,M@T(-.55-ed*.86,.03,0)@RY(math.pi/2)@S(.86),p); lq=xfp(M,(-1.,1.05,0)); s.parts.append(part(lq,np.array([5,2.8,1.])*((1-sm(DRK-.25+.05*i,DRK+.05+.05*i,t))*.7+sm(107.5+.25*i,108.1+.25*i,t)),.17))
    s.ly=lambda L,t:(L.line(29,t,960,906,70,out=105.1),L.line(30,t,960,990,70,out=106.9),L.line(31,t,960,985,70,out=111.0,shade=1.6)); return s
# ================================================================ better every day (111.2 - 114.65): one beat, one day
WAVES=dict(girl=('LR',.33,1.10,.25),boy=('R',.44,1.40,.12),man=('L',.38,1.44,.11),gran=('R',.36,1.16,.13),teen=('LR',.40,1.46,.11),mom=('L',.37,1.34,.11),oldman=('L',.36,1.20,.14),dad=('L',.38,1.44,.11))   # who waves with which hand; how far out, how high and how far in front
DAYB=[111.18]+[beat_t(60*4+1),beat_t(60*4+2),beat_t(60*4+3),beat_t(61*4),beat_t(61*4+.5)]+[beat_t(61*4+1+.5*k) for k in range(7)]
GARDEN=lambda:memo('gardenp',lambda:TN.Place(46.70,47.98,.62)) # in front of the girl's home, looking past it to the tree on the hill
@shot(111.18,114.62,lambda t:max([8]+[28 if t-b<.10 else 14 for b in DAYB[1:] if -.03<t-b<.20]),.8)   # every pop is a smooth blur
def s11b(t):
    P=GARDEN(); f=lambda x,z:P.h(x,z); fh=lambda x,z:float(P.h(np.array([x]),np.array([z]))[0]); i=int(np.searchsorted(DAYB,t,side='right')-1); a0=DAYB[i]; a1=DAYB[i+1] if i+1<len(DAYB) else 114.62; u=clamp((t-a0)/(a1-a0)); U=lin(111.18,114.62,t); ang=math.pi*lerp(.17,.80,U); low=1-sm(.1,.75,math.sin(ang))
    cam=Cam((.2-.7*U,1.72+.20*U,6.4-.9*U),(-.05,1.86+.10*U,-.6),42,focus=6.3-1.*U,ap=.022); dirn=P.dir((math.cos(ang),max(math.sin(ang),.10)*.95,.62)); kc=np.array([1.80,1.52,1.14])*(1-low)+np.array([2.10,1.12,.56])*low; wh=ein(lin(113.9,114.62,t),2)
    e=TN.day_env(P,keydir=dirn,keycol=tuple(kc),soft=.16,fillcol=(.36,.33,.29),filldir=(0,.15,1),shc=(0,.8,-.8),shr=12,skyB=TN.sky_eve(P),skymix=.75*low*(U>.5)+.35*low*(U<=.5)); s=Shot(cam,e,exposure=.80+.25*wh,bloom=.32+.2*wh,vig=.42,contrast=1.05)
    TN.draw(s,P,t,[(.3,1.7,6),(0,1.8,5)],lk=.0,hi=30.,mid=90.); TN.grass(s,P,(0,-.6),9.,2200,8,flowers=0,pw=.55,h=.62,lane=lambda x,z:z<4.1); TN.grass(s,P,(4.60,-1.93),.42,46,85,hd=-9,h=.72)   # the last ones stand where a corner of the lower doorstep looks out of the lawn
    n=i+1; pop=lambda k: eback(lin(0,.22,t-DAYB[k]),2.2) if k<len(DAYB) and t>=DAYB[k] else 0.
    tr=memo('dtree',lambda:Tree(seed=14,H=3.4,R0=.20,levels=5,leaves=5200,lights=10,first=4)); pg=clamp((n-1+eout(u))/11.5); gr=lerp(.70,1.,pg); Mt=T(-3.75,fh(-3.75,-1.5)-.03,-1.5)@S(.80*lerp(.17,1.,pg)); s.draw(tr.mesh,Mt,gmat(WOOD,g=gr,gw=.06)); s.draw(LEAFQ,_xfi(tr.leaves(gr,.20*lerp(1.5,1.,pg),pal=('#3f9a5f','#6fc078','#b0e09a')),Mt),LEAFM)
    fl=flowers5(); R_=memo('dfl',lambda:(lambda r:(r.uniform(-3.6,3.6,130),r.uniform(-.6,2.4,130),r.uniform(.62,1.15,130),r.randint(0,5,130),r.randint(0,12,130),r.uniform(0,6,130)))(rnd(15))); x,z,sc,kd,bd,yw=R_; onroad=memo('dflr',lambda:np.array([any(P.floor(a+q*.4,b+w*.4)-fh(a+q*.4,b+w*.4)>.004 for q in(-1,0,1) for w in(-1,0,1)) for a,b in zip(x,z)])); far_=np.min(np.hypot(x[:,None]-np.array([-.15,.65,-1.,1.45,-1.75,.45,2.2,2.95,1.05,1.65]),z[:,None]-np.array([.55,.35,-.2,-.35,.4,-.75,-.1,.28,-1.5,-1.5])),axis=1)>.50; k=far_*(~onroad)*np.array([pop(b) for b in range(13)])[bd]
    for j in range(5): q=kd==j; s.draw(fl[j],scaled(insts(np.c_[x[q],f(x[q],z[q])-.01,z[q]],sc[q],yw[q]),np.maximum(k[q],1e-6)),GRASSM)
    fc=memo('fence',lambda:merge([rbox(.10,.62,.035,.015,'#fff2dc',True).xf(T(.19*i,0,0)) for i in range(5)]+[rbox(.98,.06,.03,.01,'#f2e2c4').xf(T(.38,y,-.03)) for y in(.2,.45)]))
    for j in range(5): q=pop(1+j); s.draw(fc,T(-5.2+.97*j,fh(-4.8+.97*j,-2.9),-2.9)@(S(1,q,1) if q>0 else S(1e-6)),CL)   # pressed flat it would still show as a white line in the grass
    TN.put(s,memo('gbench',bench_),inst(T(1.9,fh(1.9,-1.6),-1.6)@RY(-.25)@S(max(pop(4),1e-5))),0.,static=False); bh=memo('bhs',lambda:merge([cyl(.03,.03,1.5,8,'#8a5a3a'),rbox(.30,.28,.28,.02,'#d8584a',True).xf(T(0,1.45,0)),extrude([np.array([(-.22,0),(.22,0),(0,.20)])],.36,'#f2c25a','#f2c25a').xf(T(0,1.72,0)),sphere(.05,12,8,'#2a1a22').xf(T(0,1.60,.135)@S(1,1,.3))])); s.draw(bh,T(-.17,fh(-.17,-2.62),-2.62)@RY(.10)@S(max(pop(6),1e-5)),POL)   # clear of the little tree, which would grow over it
    who=[('girl',-.15,.55,0.),('boy',.65,.35,-.2),('man',-1.0,-.2,.25),('gran',1.45,-.35,-.3),('teen',-1.75,.40,.4),('mom',.45,-.75,0.),('oldman',2.2,-.1,-.45),('dad',2.95,.28,-.55)]; st=[0,1,2,3,4,6,8,10]
    for (nm,x_,z_,a_),k0 in zip(who,st):
        q=pop(k0); 
        if q<=0: cast(nm).draw(s,T(x_,-5,z_),dict()); continue
        hp=abs(math.sin(math.pi*clamp((t-a0)/(a1-a0)))); j=[w_[0] for w_ in who].index(nm); nn=i+sm(a0,a0+.22,t); t1=max(DAYB[7]+.07*(j*3%8),DAYB[k0]+.10); w=sm(t1,t1+.30,t); p=dict(IDLE,face='happy' if n>3 else 'smile',head=(-.05,0,.07*math.sin(nn*2.1+x_*3)))   # near the end they all wave, each in their own way
        for sd,x1 in (('L',1),('R',-1)):
            if sd in WAVES[nm][0]: q1=np.array(IDLE['h'+sd]); q2=np.array([WAVES[nm][1]+.045*math.sin(t*11+j*2),*WAVES[nm][2:]]); q2[0]*=x1; qm=np.array([x1*.36,.88,.20]); p['h'+sd]=tuple(q1*(1-w)**2+qm*2*w*(1-w)+q2*w*w); p['g'+sd]='open' if w>.4 else 'relax'
        cast(nm).draw(s,T(x_,fh(x_,z_)+.05*hp,z_)@RY(a_)@S(1,min(q,1.15),1),p)
    s.ly=lambda L,t:L.line(32,t,960,985,74,out=114.5,shade=2.0); s.post.update(fade=.0); return s
# ================================================================ chorus two: one drop, a lake of light (114.6 - 128.9)
def lakesky(): return sky('lake',lambda d: grad(d,[(-.3,'#2a2a5a',.5),(0,'#f5a088',.72),(.06,'#e07a98',.56),(.18,'#8a5aa8',.44),(.42,'#3a4a98',.42),(1,'#141f5a',.46)])+np.clip(fbm(d[:,0]*2.2,d[:,1]*9,d[:,2]*2.2,5)-.50,0,1)[:,None]*hexc('#ff9a9a')*1.0)
def water(s): s.draw(memo('wplane',lambda:Mesh(vtx([(-600,0,-600),(600,0,-600),(600,0,600),(-600,0,600)],(0,1,0),(1.,.62,.26)),[(0,2,1),(0,3,2)])),I4,mat(flags=WATER|NOSH,em=0.),static=True)
MIDLAKE=lambda:TN.place('water'); DOCKEND=lambda:TN.place('dockend')
def lake_env(P,**k):
    """the lake after sunset: rose along the horizon, indigo above, a true mirror"""
    b=dict(keycol=(.36,.27,.38),sky=(.105,.112,.265),gnd=(.04,.035,.07),rimcol=(.50,.34,.50),skyA=lakesky(),skygain=.80,fogd=.0015,fogcol=(.145,.115,.235),fogsun=(.28,.17,.22),hasrefl=1,refl=.5,wdeep=(.010,.018,.050),wshal=(.02,.04,.09),wamp=.030,wscale=.55,wrefl=1.15,sunhalo=0.); b.update(k); return TN._envk(P,(-.78,.42,.46),b)
def shore(s,P,t,track,k=1.,**q): """the town across the water, its windows and lamps lit, the tree above it"""; o=dict(night=.95*k,lit=.27*k,lk=1.0*k,hi=34.,mid=80.,lamplight=0,streammat=dict(rim=.05)); o.update(q); TN.draw(s,P,t,track,**o)
def _floats():
    r=rnd(121); n=640; a=r.uniform(0,TAU,n); q=3.5+92*r.rand(n)**.62; return np.c_[q*np.cos(a),0*a,q*np.sin(a)],q,r.uniform(0,TAU,n),r.rand(n)
def afloat(P):
    """the lilies that lie on water, not on land"""
    def mk(): Q,q,yw,h=memo('floats',_floats); w=np.c_[Q,0*q+1]@P.W.T; k=(TN.lake(w[:,0],w[:,2])<.955)&~((np.abs(w[:,0])<3.2)&(w[:,2]<182))&~((w[:,0]>-19)&(w[:,0]<0)&(np.abs(w[:,2]-171.2)<3.4)); return Q[k],q[k],yw[k],h[k]
    return memo(('afloat',P.key),mk)
def flotm(): return memo('flot',lambda:merge([leafm(.34,1.1,-.9,'#ff9a6a','#ffd9a0',5,5,.1).xf(RY(i/8*TAU+.2*(i%2))@RX(1.25-.35*(i%2))@S(1 if i%2 else .8)) for i in range(16)]+[cyl(.07,.06,.13,10,'#ffe0a0',em=1.).xf(T(0,.02,0))]))
@shot(114.62,116.64,10)
def s12a(t):
    u=(t-114.62)/2.02; d0=114.70; P_=MIDLAKE(); e=lake_env(P_,wamp=.010,wscale=1.6,shr=14); a=t-d0; cam=Cam((.0,.40+.20*u,2.0-.35*u),(0,.10-.04*u,-.6),38,focus=2.05-.3*u,ap=.015); s=Shot(cam,e,exposure=1.05+.08*hitd(t,d0,.3),bloom=.5,vig=.45); shore(s,P_,t,[(0,.5,2)])
    if a>0: e.rings=[(0,0,.04+.95*a,.42*math.exp(-a*.9),.085+.03*a,1.0*math.exp(-a*.9)),(0,0,max(.02,-.12+.95*a),.34*math.exp(-a),.075+.03*a,.7*math.exp(-a)),(0,0,max(.02,-.32+.95*a),.26*math.exp(-a),.07+.03*a,.8*math.exp(-a))]
    y=max(.5*9.8*max(0,d0-t)**2+.0,0) if t<d0 else 0.; dr=d0-t; yy=.02+5.5*max(dr,0)+3*max(dr,0)**2; orb(s,(0,yy if a<0 else .03+.16*math.sin(min(a*5,math.pi))+.085*sm(.5,1.0,a),0),.75 if a<0 else .55+.18*hitd(t,d0,.3),.028,.004,5.); s.parts.append(stars(t,500,7,380,eye=cam.eye,lo=.12)); 
    if a>0: n=40; r=memo('spl',lambda:rnd(122).uniform(0,1,(n,3))); th=r[:,0]*TAU; v=.5+.7*r[:,1]; P=np.c_[np.cos(th)*v*a*.7,np.maximum((1.6+1.2*r[:,2])*a-5.5*a*a,-.5),np.sin(th)*v*a*.7]; s.parts.append(parts(P,np.outer((P[:,1]>0)*1.,(5,3,1.2)),.011))
    s.ly=lambda L,t:L.line(33,t,960,220,74,out=116.5,shade=1.7); return s
RB=[114.70,116.52,117.43,118.33,119.24,120.15,121.05]
def litby(q,t,v=26.):
    k=np.zeros(len(q)); 
    for b in RB: a=t-b; k=np.maximum(k,np.clip((v*a-q)*.5+.5,0,1)*(a>0)) if b<116.6 else k
    return k
@shot(116.64,121.86,8)
def s12b(t):
    u=(t-116.64)/5.22; W_=LINES[34]['words']; sh=sum(hitd(t,w['s'],.16)*(1.1 if i in(1,2) else .7) for i,w in enumerate(W_)); up=eio(lin(0,1,u)); rs=eio(lin(119.6,121.9,t)); cam=Cam(np.array([lerp(-3.4,3.,up),lerp(1.5,2.3,up)+9*rs,lerp(25,31,up)+6*rs])+shake(t,.08*sh),(0,lerp(5.0,4.6,up)-1.6*rs,-4),46,focus=26,ap=.03); P_=MIDLAKE(); e=lake_env(P_,shc=(0,2,0),shr=30,fogd=.0052); s=Shot(cam,e,exposure=1.0+.025*pulse(t,.3,2),bloom=.5,vig=.42); shore(s,P_,t,[(0,2,28),(0,9,34)])
    e.rings=[(0,0,3+30*(t-b)*1.,.50*math.exp(-(t-b)*.5),.9+.35*(t-b),.82*sm(0,.18,t-b)*math.exp(-(t-b)*.75)) for b in RB if 0<t-b<4.2][-9:]
    P,q,yw,h=afloat(P_); k=litby(q,t,30.); bob=.04*np.sin(t*1.8+h*9); Q=P+np.c_[.2*np.sin(t*.3+h*7),.03+bob,.2*np.cos(t*.27+h*5)]; keep=~((np.abs(P[:,0])<14.5)&(P[:,2]>-2)&(P[:,2]<3.5)); Q=Q[keep]; k=k[keep]; yw=yw[keep]; s.draw(flotm(),insts(Q,2.1*(.35+.65*k),yw,np.c_[.35+.9*k,.35+.9*k,.45+.8*k]),mat(flags=TWO|NOSH,em=.5,trans=.6)); s.parts.append(parts(Q+[0,.32,0],np.outer(k*(.7+.3*np.sin(t*5+yw*3)),(3.4,1.9,.65)),.30)); s.parts.append(np.c_[Q*[1,-1,1]+[0,-.32,0],np.outer(k*.30,(3.4,1.9,.65)),np.full(len(Q),.42),np.zeros(len(Q)),np.ones(len(Q))].astype(f4))
    greatwords(s,34,t,z=0.,y0=1.45,em=.50,c='#ffc860'); s.parts.append(stars(t,700,7,480,eye=cam.eye,lo=.10)); e.light((0,15,13),np.array([1.,.72,.46])*62,2.,0.,48.); s.ly=None; return s

# ---------------------------------------------------------------- one lantern, then thousands (121.9 - 129)
TR=121.96
def rise(a): return 1.25*a+.26*a*a
def _skl():
    """where the other lanterns rise: from the lake, the shore and the streets of the town; each starts clear of ground and roofs. One is left out: it would rise through another one in full view"""
    r=rnd(141); P=DOCKEND(); n=1700; a=r.uniform(0,TAU,n); q=5+112*r.rand(n)**.62; x=q*np.cos(a); z=22+q*np.sin(a)*1.05; w=np.c_[x,0*x,z,0*x+1]@P.W.T; hd=TN.housedist(w[:,0],w[:,2]); y0=np.maximum(P.h(x,z),0)+np.where(hd<1.2,9.,1.4)*(TN.lake(w[:,0],w[:,2])>1); tl=TR+.35+np.hypot(x,z)/46+r.uniform(0,1.3,n); k=~((np.abs(x)<3)&(z<9)&(z>-12)); k[np.flatnonzero(k)[553]]=False; return x[k],z[k],tl[k],r.uniform(.85,1.35,n)[k],r.uniform(0,TAU,n)[k],r.uniform(.8,1.25,n)[k],y0[k]
def lanm(em): return mat(em=em,flags=NOSH,fogk=.7)
def lanterns(s,I,em,near=16.):
    """paper lanterns at the instance rows I: finely made ones near the camera, plain ones beyond"""
    I=np.asarray(I,np.float32); d=np.linalg.norm(I[:,[3,7,11]]-s.cam.eye,axis=1); q=d<near; s.draw(memo('skl',skylantern),I[q],lanm(em)); s.draw(memo('skl_lo',lambda:skylantern(lo=True)),I[~q],lanm(em))
@shot(121.86,128.95,7)
def s12c(t):
    a=max(0,t-TR); H=np.array([-.07-.26*math.sin(a*.9),.95+rise(a)*1.0,.255-.375*eout(a/1.5)]); k1=eio(lin(122.1,125.2,t)); k2=eio(lin(124.4,128.9,t)); off=np.array([1.15,.02,-2.15])*(1-k1)+np.array([3.2,-1.5,-6.8])*k1+np.array([3.0,3.4,-9.5])*k2; eye=H+off; tg=H+np.array([-.10,-.10,.5])*(1-k1)+np.array([-.3,1.0,3.0])*k1+np.array([0,2.2,9.])*k2
    cam=Cam(eye,tg,lerp(36,52,k1),focus=float(np.linalg.norm(off))+.25*(1-k1),ap=.012*(1-k1)+.010); P_=DOCKEND(); e=lake_env(P_,shc=(0,lerp(1.,H[1]-4,k1),2),shr=lerp(5.,30,k1),keycol=(.34,.27,.42)); e.light(H+np.array([0,.2,0]),GOLD*lerp(.34,4,k1),.12,.002,16.); s=Shot(cam,e,exposure=1.05,bloom=.5,vig=.46); shore(s,P_,t,[(1.,1.,-2),(3,1.5,-6.5),(3,8,-9)])
    pu=.10*pulse(t,.25,2); hs_=lerp(.62,1.15,k1); LI=[inst(T(H)@RZ(.05*math.sin(t*2))@S(hs_))]; s.parts.append(part(H+[0,.16,0],np.array([.80,.44,.16]),.50))
    up=sm(TR-.05,TR+.5,t)*(1-.4*sm(123.4,124.5,t))
    def letgo(nm,M,L,dx,d,rest,face,hd): # both hands follow the lantern, then open smoothly as it leaves
        K=CAST[nm].get('k',1.); q=sm(.0,.34,d); p=dict(head=hd,face=face)
        for sd,sx in (('L',1),('R',-1)): h=L+np.array([-sx*dx,.05,.04]); p['w'+sd]=h*(1-q)+xfp(M@S(K),(sx*rest[0],rest[1],rest[2]))*q+M[:3,0]*sx*.11*math.sin(math.pi*q)-np.array([0,.10*math.sin(math.pi*q),0]); R,U,F=M[:3,0]*sx,M[:3,1],M[:3,2]; p['d'+sd]=nrm((F*.85+U*.45-R*.10)*(1-q)+(F*.50+U*.75+R*.30)*q); p['n'+sd]=nrm(-R*(1-q)+(U*.55+F*.35-R*.45)*q); p['g'+sd]='cup' if q<.35 else 'open'; p['c'+sd]=.02+.035*q   # palms on its sides, then open hands that look after it
        cast(nm).draw(s,M,p)
    letgo('girl',T(0,.39,.62)@RY(math.pi+.12),H,.12,t-TR,(.26,.98,.24),'smile' if t<TR else 'wow' if t<123.2 else 'happy',(-.10-.45*up,.05,.04*math.sin(t*1.5)))
    for nm,x,z,tl,ry,sg in (('boy',-.52,1.55,122.42,.18,-1),('teen',.48,1.75,123.66,-.2,1),('gran',-.40,2.75,123.96,.1,-1),('dad',.42,3.05,124.18,-.1,1)):   # the boy's goes up beside his face, the others let go once the camera has left their faces
        b=max(0,t-tl); hh=CAST[nm]['k']*1.0 if 'k' in CAST[nm] else 1.; L=np.array([x+.15*(math.sin(b+x)-math.sin(x))+sg*(.06+.38*sm(0,.32,b)),.39+hh*.74+rise(b),z-.40*hh**.5-.30*eout(b/1.2)]); LI.append(inst(T(L)@RY(x)@S(.72))); s.parts.append(part(L+[0,.16,0],np.array([.7,.38,.14]),.46)); e.light(L+np.array([0,.2,-.1]),GOLD*.27,.12,.0012,6.); letgo(nm,T(x,.39,z)@RY(math.pi+ry),L,.14,t-tl,(.28,1.0,.20),'happy',(-.14-.32*max(sm(0,.5,b),.8*sm(122.25,122.8,t)),0,0))
    x,z,tl,v,ph,sc,y0=memo('sklp',_skl); b=np.maximum(0,t-tl); y=y0+.45+2.3*v*b+.42*v*b*b; P=np.c_[x+.5*np.sin(t*.4*v+ph),y,z+.5*np.cos(t*.37*v+ph*2)]; nk=np.clip((np.linalg.norm(P-eye,axis=1)-2.4)/1.2,0,1); kk=np.clip((t-tl)*4,0,1)*nk; lanterns(s,np.concatenate(LI+[insts(P,sc*1.35*np.maximum(kk,1e-5),ph,1.)]),.090+pu*.45); s.parts.append(parts(P+[0,.25,0],np.outer(kk*nk*(.85+.15*np.sin(t*3+ph)),(1.0,.54,.19)),.60*sc*(.35+.65*nk))); 
    P2,q,yw,h=afloat(P_); s.parts.append(parts(P2+[0,.35,0],np.outer(.7+.3*np.sin(t*5+yw*3),(2.6,1.4,.5))*(q>6)[:,None],.28)); s.parts.append(stars(t,600,7,480,eye=cam.eye,lo=.10)); s.ly=lambda L,t:(L.line(35,t,1400,960,74,out=123.85,shade=2.0),L.line(36,t,960,960,72,out=128.2,font='Film Italic')); return s
# ================================================================ over the eastern pass, into the sunrise (129 - 136.4)
THD=bar(73)
def zc(t): return EP.Z0-EP.SPEED*(min(t,THD)-128.95)-(EP.SPEED*.72*(t-THD)+EP.SPEED*.28*.5*(1-math.exp(-2*(t-THD))) if t>THD else 0)
def _river():
    r=rnd(151); n=1000; dz,ox,oy,ph,sc,rv=r.uniform(-165,7,n),r.normal(0,1,n),r.normal(0,1,n),r.uniform(0,TAU,n),r.uniform(.7,1.25,n),r.uniform(-1.5,3.2,n)
    sc[[99,225,413,457,521,523,535,608,633,705,757,762,813,909,958]]=1e-4; return dz,ox,oy,ph,sc,rv   # left out: each would fly through another one in full view
def flown(t,z,br):
    """where the lanterns are: they drift up the valley with the wind and stream over the crest -> points, how far ahead (0..1), phase, size"""
    dz,ox,oy,ph,sc,rv=memo('river',_river); zz=z+((dz+rv*(t-129)+165)%172)-165; far=np.clip((z-zz)/60,0,1); sp=3.4+9.*far; lim_=11.+60*np.clip((EP.TOP+2-zz)/34,0,1)
    X=EP.path_x(zz)+lim_*np.tanh(ox*sp*(1+1.6*br*np.clip((EP.TOP-zz)/60,0,1))/lim_); Y=EP.path_y(zz)+1.2+oy*(1.5+4.2*far)+2.2*far+.4*np.sin(t*1.3+ph)-np.clip(EP.TOP-6-zz,0,200)*.06
    h=EP.height(X,zz)+.45; d=Y-h; Y=h+np.where(d>1,d,np.clip((d+1)/2,0,1)**2); return np.c_[X,Y,zz],far,ph,sc   # low ones follow the ground instead of flying into it
@shot(128.95,136.42,8)
def s13(t):
    P_=EP.PLACE(); z=zc(t); a=t-THD; br=sm(-.06,.55,a); gl=sm(130.5,134.6,t); x=float(EP.path_x(z)); y=float(EP.path_y(z))+1.7+3.5*sm(0,1.8,a); x2=float(EP.path_x(z-16)); y2=float(EP.path_y(z-16)); bank=clamp(-(x2-x)*.035,-.3,.3); eye=np.array([x+.6*math.sin(t*.8),y,z]); low=1-sm(130.6,133.2,t)
    tg=np.array([lerp(x2,1.1,br),lerp(y2+.2-1.9*low,y-2.6,sm(-.5,.9,a)),z-16]); cam=Cam(eye+shake(t,.10*hitd(t,THD,.4)+.015),tg,lerp(62,56,br),roll=bank*(1-br),focus=14,ap=.02); sd=P_.dir((1,.10,.12)); f3=lambda p,q,k: tuple(np.array(p)*(1-k)+np.array(q)*k)
    e=TN.nice(Env(keydir=P_.dir((.95,.26,.16)) if br>.02 else P_.dir((-.42,.74,.42)),keycol=f3((.40,.35,.56),(3.0,1.62,.86),br),sky=f3((.120,.120,.225),(.22,.20,.38),br),gnd=f3((.04,.035,.055),(.15,.10,.13),br),rimcol=f3((.50,.32,.48),(1.2,.7,.45),br),shc=(x,y-9,z-30),shr=62,shn=2048,fogd=lerp(.0042,.0021,br),fogcol=f3((.115,.095,.215),(.56,.38,.44),br),fogsun=f3(np.array([.20,.13,.20])+np.array([.5,.26,.17])*gl*.7,(1.25,.74,.46),br),sund=sd,skyA=EP.sky_before(P_),skyB=EP.sky_sunrise(P_),skymix=br,suncol=(3.,1.8,.95),sunhalo=.10*gl+.40*br,sunhp=60.,sunsize=.0012*br,hasrefl=int(z>EP.TOP+22),refl=.5,watery=0.,wdeep=(.012,.022,.055),wshal=(.03,.05,.10),wamp=.045,wscale=.9,wrefl=1.2),1.2); q=cam.px(eye+sd*100,1,1)
    s=Shot(cam,e,exposure=lerp(1.12,.76,br)+.14*hitd(t,THD,.45),contrast=1.06,bloom=.45+.15*hitd(t,THD,.4),vig=.45,rays=(.08*gl+.44*br*(1-.35*sm(.5,1.7,a))),rx=float(q[0])/16*9+.5*(1-9/16),ry=float(q[1]),rthr=.85)
    EP.draw(s,P_,t,night=1-br,far=float(z<EP.TOP-26)); s.draw(memo('pass_water',lambda:Mesh(vtx([(-60,0,EP.TOP+20),(60,0,EP.TOP+20),(60,0,62),(-60,0,62)],(0,1,0)),[(0,2,1),(0,3,2)])),I4,mat(flags=WATER|NOSH),static=True)
    if z<EP.TOP+75: s.draw(memo('pass_clouds',EP._clouds),I4,mat(flags=NOSH,rim=.35,wrap=.55,trans=.45,aok=.9,namp=.10,nscale=.9,nbump=.10),static=True); s.draw(memo('pass_peaks',EP._peaks),I4,gmat(TN.MATS['rock'],nscale=2.4),static=True)
    P,far,ph,sc=flown(t,z,br); k=np.clip((np.linalg.norm(P-eye,axis=1)-2.6)/2,0,1)*np.clip((P[:,2]-(z-165))/20,0,1); lanterns(s,insts(P,1.15*sc*np.maximum(k,1e-5),ph,1.),.105+.006*pulse(t,.4,2)); s.parts.append(parts(P+[0,.25,0],np.outer(k*k*(.85+.15*np.sin(t*3+ph))*(1-.72*far),(.95,.50,.17)),.58*sc*(.35+.65*k)))
    # one in ten carries a real light: on the firs, the rocks and the river. Each fades in far ahead and out as it passes the lens
    j=np.arange(4,len(P),10); d=z-P[j,2]; w=k[j]*np.clip((d-1.)/5,0,1)*np.clip((50-d)/16,0,1)*(1-.55*br); o=np.argsort(-w)[:31]
    for i in o: 
        if w[i]>.004: e.light(P[j[i]]+[0,.1,0],GOLD*13*float(w[i]),.7,.0004,24.)
    s.parts.append(stars(t,900,3,520,eye=eye,lo=.05,a=1-br)); s.ly=lambda L,t:(L.line(37,t,960,955,74,out=132.3),L.line(38,t,960,955,80,out=136.2,shade=2.1)); return s
# ================================================================ home by water (136.4 - 143.1)
def traveler2(): return memo('trav2',lambda:Person(skin=1,hair='man',hairc='#3a2418',style='robe',top='#4a6a9a',trim='#35507a',buttons=False,look=TRAVL))
def father(): return memo('fath',lambda:Person(skin=1,hair='short',hairc='#cfc7bd',beard='#d6cec4',style='robe',top='#b8604a',trim='#e8c08a',buttons=False,girth=1.08,look=dict(lines=1,nose=(.120,.108,.142),brow=1.4,browc='#d8d2c8',eyec='#4a6a4a',blush=.6,beard=.12)))
LAST2=bar(76)
@shot(136.42,143.12,lambda t:24 if 138.66<t<139.40 else 8)   # more while the son leaps ashore: his arms fly, and so do their shadows on his robe
def s14(t):
    bx=lerp(-7.25,-1.75,eout(lin(136.2,139.45,t),2.0)); off=max(0.,t-138.80); rk=math.exp(-1.6*off)*sm(0,.10,off); bob=.03*math.sin(t*2.1)-.045*rk*math.cos(off*7.5); fo=sm(141.80,142.75,t); a=t-LAST2; k2=eio(lin(140.2,142.9,t)); trk=eio(lin(136.4,139.6,t))
    cam=Cam((lerp(-5.35,.75,trk)-1.9*k2,lerp(1.05,1.38,trk)+1.5*k2,lerp(5.43,5.10,trk)+3.4*k2),(lerp(-3.05,.62,trk)+.2*k2,lerp(1.15,1.24,trk)+.10*k2,lerp(-.27,.50,trk)),lerp(44,39,trk),focus=4.6+3.6*k2,ap=.035); P_=TN.place('landing'); d_=1-fo; sd=P_.dir((.80,.11,-.60)); e=TN.morn_env(P_,keydir=P_.dir((.10,.52,.60)),keycol=tuple(np.array([1.62,1.08,.76])*d_),soft=.16,fillcol=tuple(np.array([.18,.14,.125])*d_),filldir=(0,.15,1),shc=(0,.8,0),shr=9.,fogd=.0015,sund=sd,skygain=d_,hasrefl=1,refl=.5,wamp=.040,wscale=.7,wrefl=1.1,wdeep=(.02,.035,.06),wshal=(.04,.07,.11),rimcol=tuple(np.array([1.3,.78,.5])*(1-fo*.95)))
    for k_ in ('sky','gnd','fogcol','fogsun','suncol'): setattr(e,k_,tuple(np.array(getattr(e,k_))*(1-fo*.97)))
    s=Shot(cam,e,exposure=.86*(1+.05*hitd(t,LAST2,.4)),bloom=.40,vig=.45,contrast=1.06); TN.draw(s,P_,t,[(-3,1.2,5.4),(.8,1.4,5.1),(-1,2.8,8.5)],night=.12*d_,lit=.10*d_+1e-4,lk=.0,hi=30.,mid=80.)
    # his boat glides in along the landing, and rocks when he leaps out of it
    B=T(bx,.10+bob,1.96)@RX(.03*math.sin(t*1.7)+.075*rk*math.sin(off*7.5)); put_boat(s,B,0); lp=xfp(B,(-1.0,1.04,0)); s.draw(memo('lant',lantern),T(lp)@RZ(.1*math.sin(t*2))@S(.85),mat(em=.45*(1-fo),flags=NOSH,trans=.4)); s.parts.append(part(lp,np.array([2.,1.1,.4])*(1-fo),.15))
    # father and son: one runs, the other waves, leaps out of the boat and runs as well. Both throw their arms wide, and meet in the middle of the landing
    trv,fat=traveler2(),father(); P1=np.array([.02,.39,.52]); th_=math.pi/2-.16; hu=np.array([math.sin(th_),0,math.cos(th_)]); hv=np.array([hu[2],0,-hu[0]]); H_=dict(y=.39,o=.115,ha=.97,hb=.76,part=1.,wide=(.50,1.07,.30)); dm=memo('reunion',lambda:(lambda A,B:float((A-B)@hu))(*hug_(None,fat,trv,P1[0],P1[2],th_+math.pi,1.,draw=None,**H_)))
    T0,TL,T1=137.25,139.14,139.70; run=lambda t: runto(lin(T0,LAST2,t)); D=lambda t: dm+6.9*(1-run(t)); K=lambda t: clamp((D(T1)-D(t))/(D(T1)-dm)); k=K(t); lk=sm(LAST2-.30,LAST2+.10,t); wv=.018*math.sin(t*3.2)*sm(LAST2,LAST2+.6,t)
    step=1-runto(1-lin(138.70,TL,t),.24); fly=4*step*(1-step); c1=sm(138.44,138.70,t); dn=c1*(1-sm(138.72,138.84,t)); ld=sm(TL-.02,TL+.05,t)*(1-sm(TL+.06,TL+.26,t)); w0=xfp(B,(.34,.05,0)); w1=np.array([-.62,.39,1.02]); w2=P1+hv*.115; deck=lambda x,z:.39
    ty=lambda r:th_+.60*(1-sm(.35,.95,r/tL)); tL=float(np.linalg.norm(w2-w1)); tw=Steps(lambda r:lerp(w1,w2,r/tL),ty,tL,trv.k,.31,.33,.33*.62*trv.k,deck); tr=tL*(1-(1-lin(TL,T1,t))**2.2); yw=th_+.60*sm(138.40,138.72,t) if step<1 else ty(tr); Mt=T(w0*(1-step)+w1*step+np.array([0,.30*fly,0]) if step<1 else tw.at(tr))@RY(yw) # he lands running, on his left foot
    fL_=6.9; fat_=lambda r:(lambda d:np.array([P1[0]+d*hu[0]-hv[0]*.115,.39,P1[2]+(d*hu[2]-hv[2]*.115)*(1-sm(2.2,4.5,d))]))(dm+fL_-r); fw=Steps(fat_,lambda r:th_+math.pi,fL_,fat.k,.34,.33,fL_-.62*.68*fat.k,deck)
    wq=sm(137.15,137.50,t)*(1-sm(138.18,138.46,t)); h0=np.array(IDLE['hR'])*(1-wq)+np.array([-.24,1.36,.33+.06*math.sin(t*13)])*wq; up=sm(138.72,138.94,t); hold=lambda h,x: tuple((np.array(h)*(1-c1)+np.array([x*.25,.70,-.15])*c1)*(1-up)+np.array([.36,1.21,.41] if x>0 else [-.53,.89,-.25])*up+np.array([x*.14,0,0])*math.sin(math.pi*up)) # arms: down, both back for the leap, then one forward and one back
    if step<1: ld0=tw.feet(0.,T(w1)@RY(ty(0.)),{}); key=lambda f,*k: tuple(spline(step,((-.3,f),(0,f),*k,(1.3,k[-1][1])))); rn=dict(fL=key((.095,0,0),(.45,(.095,.09,.25)),(1,ld0['fL'])),fR=key((-.095,0,0),(.35,(-.095,.02,-.22)),(.70,(-.09,.13,-.30)),(1,ld0['fR'])),tL=float(spline(step,((0,0.),(.45,-.10),(1,ld0['tL'])))),tR=float(spline(step,((0,0.),(.35,.65),(.70,1.),(1,ld0['tR'])))),**{q:v*sm(.35,1.,step) for q,v in tw.body(0.,0.,.65,.03,.06).items() if q in ('hip','lean','sway')})
    else: rn=tw.body(tr,0.,.65,.03,.06); tw.feet(tr,Mt,rn); q=(t-TL)/.12; rn['hip']-=.11*q*math.exp(1-q)
    pt=dict(IDLE,legs=1,floor=float(lerp(w0[1],.39,sm(.45,.7,step)))+.005,hip=-.11*dn+rn.get('hip',0.),lean=.02+.18*dn+.08*fly+.10*ld+rn.get('lean',0.)+.02*k,sway=wv+rn.get('sway',0.),head=(-.06-.10*dn+.18*k,-.42*lk,-.04*k),face='smile' if t<137.2 else 'happy' if t<139.95 else 'closed',hL=hold(IDLE['hL'],1),hR=hold(h0,-1),gL='open' if up>.4 else 'relax',gR='open' if max(wq,up)>.35 else 'relax'); pt.update({q:v for q,v in rn.items() if q[0] in 'fteu' and q[1:] in ('L','R')})
    if wq>0: pt.update(dR=(.10,1,-.10),nR=hu,vR=wq)
    fr=fL_*run(t); fp=fw.body(fr,.6,1.45,.045,.12); fp.update(legs=1,lean=fp['lean']+.05,sway=fp['sway']+wv,head=(-.08+.14*k,.40*lk,-.04*k),face='wow' if t<138.5 else 'happy' if t<139.95 else 'closed')
    if t<T1: Mf=T(fat_(fr))@RY(th_+math.pi); fw.feet(fr,Mf,fp); trv.draw(s,Mt,arms_open(trv,Mt,pt,.76,sm(139.08,139.46,t),H_['wide'])); fat.draw(s,Mf,arms_open(fat,Mf,fp,.97,sm(138.95,139.48,t),H_['wide']))
    else: fp['feet']=lambda M,p:fw.feet(dm+fL_-float((M[:3,3]-P1)@hu),M,p); hug_(s,fat,trv,P1[0],P1[2],th_+math.pi,k,D0=D(T1),pa=fp,pb=pt,soft=[K(t+j/30) for j in range(-3,4)] if t<LAST2+.2 else (),**H_)
    # the family comes running after him: the girl claps, the boy cheers, the women can hardly believe it
    for nm,x,x1,z,t0_,t1_ in (('gran',8.2,2.10,.26,138.4,140.75),('girl',6.4,1.00,.84,138.1,140.25),('boy',7.4,1.55,1.00,138.25,140.45),('mom',9.2,2.70,.70,138.5,140.90)):
        C_=cast(nm); lw=x-x1; cw=Steps(lambda r:np.array([x-r,.39,z]),lambda r:-math.pi/2+.35*sm(lw-.8,lw,r),lw,C_.k,.33,.33,lw-.66*C_.k*.6,deck); r=lw*runto(lin(t0_,t1_,t)); q=sm(t1_-.22,t1_+.16,t); yw=cw.yaw(r); b_=max(0.,t-t1_); p=cw.body(r,.6,1.45,.04,.10); M=T(cw.at(r))@RY(yw)
        cp=.050*(.5-.5*math.cos((t-LAST2)/.4515*TAU))*sm(0,.3,b_); hop=.13*C_.k*abs(math.sin(math.pi*b_/.4515))*(1-sm(1.80,1.81,b_)) if nm=='boy' else 0.
        e_=dict(girl=dict(hL=(.024+cp,.88,.262),hR=(-.024-cp,.88,.262),gL='pray',gR='pray',cL=.03,cR=.03,**palms(yw,(0,.80,.60),(-1,0,0))),boy=dict(hL=(.34,.93,.20),hR=(-.48-.16*math.sin(math.pi*q),1.28+.025*math.sin(t*14),.05+.20*math.sin(math.pi*q)),pR=(-.55,-.35,-.75),gR='open'),gran=dict(hL=(-.015,.885,.245),hR=(.025,.850,.275),gL='lay',gR='lay',cL=.03,cR=.03,**palms(yw,(-.80,.45,.20),(0,-.1,-1))),mom=dict(hL=(.024+cp,.86,.285),hR=(-.024-cp,.86,.285),gL='pray',gR='pray',cL=.03,cR=.03,**palms(yw,(0,.80,.60),(-1,0,0))))[nm]
        p=mixp(p,dict(IDLE,**e_),q); cw.feet(r,M,p); p.update(face='happy',head=(-.06,.05,.06*math.sin(t*4+x))); C_.draw(s,T(0,hop,0)@M,p)
    u=eio(lin(141.75,143.05,t)); W_=[np.array(q) for q in ((P1[0]+.23,2.34+.05*math.sin(t*3),.60),(-1.1,2.75,.9),(-1.6,.45,1.9),(.12,.47,1.30))]   # at last the light sinks past the son's back, clear of their heads, and shines on them from below
    orb(s,(1-u)**3*W_[0]+3*u*(1-u)**2*W_[1]+3*u*u*(1-u)*W_[2]+u**3*W_[3],(.45+.35*hitd(t,LAST2,.45))*sm(139.9,140.1,t)+1e-4,.024,.003,5.,lit=.8+1.2*fo)
    if a>0: n=160; r=memo('hugp',lambda:rnd(161).uniform(0,1,(n,4))); th=r[:,0]*TAU+a*1.2; R_=.42*eout(lin(0,.22,a))+1.9*eout(a/1.6)*(.4+.6*r[:,1]); s.parts.append(parts(np.c_[P1[0]+.23+np.cos(th)*R_,2.25+1.1*r[:,2]*eout(a/2)+.05*np.sin(t*3+r[:,3]*9),.55+np.sin(th)*R_*.7],np.outer(np.clip(1-a/3.2,0,1)*(.4+.6*r[:,3])*(1-fo),(4.5,2.6,.9)),.018))
    for i,(X0,Z0,nm,sp) in enumerate(((-10,-5,'mom',.9),(-16,-8.6,'teen',1.1),(-6,-10,'man',1.),(-24,-6.4,'oldman',1.2),(-13,-14.5,'dad',1.3),(-30,-12.7,'gran',1.2),(2,-16.5,'boy',1.),(-40,-17,'heir',1.4))):
        X=X0+sp*(t-136.4); M=T(X,.10+.03*math.sin(t*1.9+i),Z0)@RY(-.35); put_boat(s,M,i+1); C_=cast(nm); ed=perch(C_); C_.draw(s,M@T((-.55,.81)[i%2]-.86*ed,.03,0)@RY(math.pi/2)@S(.86),sit(C_,.163,ed)|dict(face='happy',head=(0,.4,0))); lq=xfp(M,(-1.,1.05,0)); s.parts.append(part(lq,np.array([4.5,2.5,.9])*(1-fo*.6),.15))
    s.parts.append(stars(t,600,7,480,eye=cam.eye,lo=.10,a=fo)); s.ly=lambda L,t:(L.line(39,t,960,960,72,out=138.3),L.line(40,t,960,960,74,out=141.9)); return s
