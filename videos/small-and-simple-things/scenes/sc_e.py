from film import *
from sc_a import _xfi,sprout,flowers5,eback_v,scaled,night_sky,CURV
from stage import hug as hug_,gd
from sc_c import put_gtree,greatwords,ringwave,word3,slam,heart,umbrella
from sc_d import mixp,IDLE,Walk,stride,bench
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
SEAM=mat(flags=SEA,em=1.)
def boatm(up=0.):
    n=25; m_=9; s=np.linspace(-1,1,n); P=[]
    def shell(k,c,inset=0.):
        Q=[]
        for q in s:
            w=(.56-inset)*(1-abs(q)**2.6)**.62; y0=-.22+.30*abs(q)**3+inset; y1=.22+.26*abs(q)**2.2
            for a in np.linspace(-1,1,m_): Q.append((q*(1.45-inset),y0+(y1-y0)*abs(a)**2.2,math.copysign(abs(a)**.72,a)*w))
        M=Mesh(vtx(Q,(0,1,0),c),grid_faces(n,m_)[:,::k]); 
        from world import _renorm
        _renorm(M); return M
    P=[shell(1,'#a8643c'),shell(-1,'#7a4428',.035)]; 
    for sd in(-1,1): P.append(tube(np.array([(q*1.45,.225+.26*abs(q)**2.2,sd*.56*max(1-abs(q)**2.6,0)**.62) for q in s]),.030,7,'#e8c08a'))
    for x in(-.55,.45): P.append(rbox(.22,.04,.86,.012,'#c8905a').xf(T(x,.10,0)))
    yd=.028; D=[] # floor boards above the waterline
    for q in np.linspace(-.90,.90,19): w=.525*(1-abs(q)**2.6)**.62; y0=-.185+.30*abs(q)**3; y1=.22+.26*abs(q)**2.2; hw=min(max((yd-y0)/(y1-y0),0.),1.)**(.72/2.2)*w; D+=[(q*1.415,yd,-hw),(q*1.415,yd,hw)]
    P.append(Mesh(vtx(D,(0,1,0),hexc('#8a5432')),[f for i in range(18) for f in ((2*i,2*i+1,2*i+2),(2*i+1,2*i+3,2*i+2))]))
    P.append(tube([(-1.25,.30,0),(-1.28,1.05+up,0),(-1.16,1.22+up,0),(-1.0,1.20+up,0)],.022,12,'#6a4028')); return merge(P)
def traveler(): return memo('trav',lambda:Person(skin=1,hair='short',hairc='#3a2418',hat='hood',hatc='#4a6a9a',style='robe',top='#4a6a9a',trim='#35507a',buttons=False))
def rain(s,t,n,o,box=(9,6,9),c=(.45,.6,1.),k=1.,sl=.22):
    r=memo(('rn',n),lambda:rnd(101).uniform(0,1,(n,3))); L=np.array(box,float); y=L[1]-((t*9.5+r[:,1]*L[1])%L[1]); x=(r[:,0]-.5)*L[0]+o[0]; z=(r[:,2]-.5)*L[2]+o[2]; s.lines.append(np.c_[x+sl*y,y,z,x+sl*(y+.42),y+.42,z,np.tile(np.array(c)*.55*k,(n,1)),np.tile(np.array(c)*.12*k,(n,1)),np.full(n,.008),np.full(n,.7)].astype(f4))
def stormsky(): return sky('storm',lambda d: grad(d,[(-.2,'#1a2440',.5),(0,'#33456a',.5),(.2,'#1f2c50',.42),(.6,'#121a38',.42),(1,'#0a1028',.4)])*(.55+.95*fbm(d[:,0]*2.6,d[:,1]*5,d[:,2]*2.6,5))[:,None])
def dawnsea(): return sky('dawnsea',lambda d: grad(d,[(-.2,'#7a5a6a',.6),(0,'#ffc070',.95),(.07,'#ff9a78',.80),(.2,'#d878a0',.58),(.42,'#7a78c8',.5),(1,'#2f52a8',.5)])+cosdir(d,(.46,.10,-.88))**9*hexc('#ffd080')*.8+np.clip(fbm(d[:,0]*2.2,d[:,1]*10,d[:,2]*2.2,5)-.50,0,1)[:,None]*hexc('#ffb090')*1.6)
DRK=103.80
@shot(101.38,111.18,8)
def s11a(t):
    cal=sm(106.6,109.4,t); A=lerp(1.0,.55,sm(103.8,104.8,t))*(1-.80*cal); dk=sm(DRK,DRK+.25,t)*(1-sm(107.0,109.0,t)); dn=sm(107.1,109.6,t); st=(1-sm(103.7,104.1,t))
    turn=eio(lin(105.45,107.25,t)); yaw=lerp(math.pi-.25,.80,turn); x0=-1.5*(t-101.4)*(1-turn*0)+0.; bxp=kf(t,[(101.38,3.0),(103.8,.4),(105.4,-.2),(107.2,-.1),(111.2,7.5)]); bz=0.
    h,dx,dz=[float(q) for q in seah(np.array(bxp),np.array(bz),t,A)]; hb=h+.06; B=T(bxp,hb,bz)@RZ(math.atan(dx)*.75)@RX(-math.atan(dz)*.75)@RY(yaw+.10*math.sin(t*1.1)*A)
    fl=.11+.13*sm(101.45,102.0,t)*(1-sm(102.0,103.1,t)); cr=eio(lin(107.2,110.8,t)); u=lin(101.38,111.2,t)
    eye=np.array([bxp+lerp(.4,-1.7,turn)-2.2*cr,lerp(1.5,1.75,turn)+.8*cr,lerp(5.2,4.7,turn)+1.6*cr])+shake(t,.030*st); tg=np.array([bxp+lerp(-.25,.95,turn)+1.4*cr,lerp(.72,.85,turn)+.45*cr,-.2*(1-turn)-1.6*turn-1.2*cr]); eye[1]=max(eye[1],float(seah(np.array(eye[0]),np.array(eye[2]),t,A)[0])+.55); cam=Cam(eye,tg,40,roll=.05*math.sin(t*1.3)*A*st,focus=float(np.linalg.norm(eye-[bxp,.6,0])),ap=.03)
    f3=lambda a,b,k: tuple(np.array(a)*(1-k)+np.array(b)*k); e=Env(keydir=nrm((lerp(.9,.46,dn),lerp(.35,.30,dn),lerp(-.35,-.85,dn))),keycol=f3(np.array([.16,.22,.42])*(1+9*fl)*(1-.85*dk)+.006,(2.9,1.65,.85),dn),sky=f3(np.array([.060,.085,.16])*(1+3.5*fl)*(1-.75*dk),(.22,.22,.36),dn),gnd=f3(np.array([.012,.02,.04])*(1-.6*dk),(.10,.08,.09),dn),rimcol=f3(np.array([.2,.3,.6])*(1-.6*dk),(1.,.6,.4),dn),shc=(bxp,.4,0),shr=4.5,shn=1024,fogd=.016,fogcol=f3(np.array([.045,.065,.12])*(1-.75*dk),(.36,.24,.28),dn),fogsun=f3(np.array([.05,.07,.13])*(1-.75*dk),(1.0,.56,.30),dn),sund=nrm((.46,.085,-.88)),skyA=stormsky(),skyB=dawnsea(),skymix=dn,skygain=lerp((1+2.5*fl)*(1-.75*dk),1.,dn),suncol=(3.,1.7,.8),sunhalo=.55*dn,sunhp=70.,sunsize=.0011*dn,wamp=.16*(.35+.65*A),wscale=1.5,wspeed=1.3)
    q_=cam.px(cam.eye+nrm((.46,.085,-.88))*100,1,1); s=Shot(cam,e,exposure=lerp(1.12,.86,dn),bloom=.5,vig=.5,rays=.32*dn,rx=float(q_[0])/16*9+.5*(1-9/16),ry=float(q_[1]),rthr=.9); deep=hexc('#08182a')*(1-dn)+hexc('#1a4a6a')*dn; crest=hexc('#24506c')*(1-dn)+hexc('#3f8a9a')*dn; s.draw(seamesh(t,A,bxp,0.,deep,crest,B=B),I4,SEAM)
    s.draw(memo('farsea',lambda:rbox(900,.1,900,.01)),T(0,-.40,0),gmat(SEAM,tint=deep*1.2)); s.draw(memo('boat_t',lambda:boatm(.46)),B,gmat(CL,namp=.3,nscale=8,nbump=.08))
    up=sm(107.6,108.6,t); hd=sm(104.95,105.6,t); p=dict(hip=-.20*(1-up),lean=lerp(.30,-.04,max(up,hd*.7)),head=(lerp(.35,-.20,hd),-.5*hd*(1-turn)*1.,0),face='sad' if t<105.1 else 'wow' if t<107.4 else 'happy',hL=(lerp(.24,.46,up),lerp(.60,1.52+.03*math.sin(t*5),up),lerp(.25,.10,up)),hR=(-lerp(.24,.46,up),lerp(.60,1.52-.03*math.sin(t*5),up),lerp(.25,.10,up))); traveler().draw(s,B@T(.05,.03,0)@RY(math.pi/2)@S(.86),p)
    on=(1-sm(DRK-.10,DRK+.22,t))*(.92+.05*math.sin(t*6.1))+sm(107.0,107.6,t); lp=xfp(B,(-1.0,1.50+.02*math.sin(t*4),.06*math.sin(t*3.2)*A)); s.draw(memo('lant',lantern),T(lp)@RZ(.35*math.sin(t*3.2)*A)@S(.85),mat(em=.05+.8*on,flags=NOSH,trans=.4)); 
    if on>.02: e.light(lp,WARM*1.1*on,.10,.004,5.); s.parts.append(part(lp,np.array([2.4,1.3,.45])*on,.16))
    if st>0: rain(s,t,620,(bxp,0,0),(12,6.5,11),k=st*1.35)
    # the far light that turns him around
    far=np.array([bxp+24.,5.2,-46.]); a=sm(104.75,105.5,t); g=a*(1+.25*math.sin(t*2.6))*(1-.75*dn); 
    if a>0: s.parts.append(np.concatenate([part(far,np.array([15,9.,3.6])*g,.42),part(far,np.array([2.4,1.35,.5])*g,1.9),part(far,np.array([.34,.19,.07])*g,8.)])); e.light(far,GOLD*150*g,2.,.004,160.); m=60; q=np.linspace(.03,1,m); bx2=far[0]*q+eye[0]*(1-q); bz2=far[2]*q+eye[2]*(1-q); hh=seah(bx2,bz2,t,A)[0]; tw=np.clip(np.sin(np.arange(m)*2.7+t*6)+.4,0,1); s.parts.append(parts(np.c_[bx2+.5*np.sin(np.arange(m)*5+t*3)*q,hh*np.clip(1.2-np.hypot(bx2-bxp,bz2)/46,0,1)+.05,bz2],np.outer(tw*g*(1-.6*dn),(2.6,1.5,.55)),.05+.22*q))
    # others were out there too
    for i,(ox,oz,ph) in enumerate(((9,-9,.3),(16,-15,1.2),(12,-22,2.1),(24,-12,.7),(27,-26,1.7),(5,-17,2.6),(34,-20,.2))):
        k=sm(107.5+.35*i,108.2+.35*i,t); X=ox+bxp*.6-1.; hh,ddx,_=[float(v) for v in seah(np.array(X),np.array(oz*1.),t,A)]; M=T(X,hh*.9+.05,oz)@RZ(math.atan(ddx)*.7)@RY(.15*math.sin(ph*5)); s.draw(memo('boat',boatm),M@S(max(k,1e-4)),CL); n_=['dad','mom','teen','gran','man','oldman','boy'][i]; cast(n_).draw(s,M@T(.05,.03,0)@RY(math.pi/2)@S(.86*max(k,1e-4)),dict(hip=-.1,face='happy')); lq=xfp(M,(-1.,1.05,0)); s.parts.append(part(lq,np.array([5,2.8,1.])*k,.17))
    s.ly=lambda L,t:(L.line(29,t,960,906,70,out=105.1),L.line(30,t,960,990,70,out=106.9),L.line(31,t,960,985,70,out=111.0,shade=1.6)); return s
# ================================================================ better every day (111.2 - 114.65): one beat, one day
DAYB=[111.18]+[beat_t(60*4+1),beat_t(60*4+2),beat_t(60*4+3),beat_t(61*4),beat_t(61*4+.5)]+[beat_t(61*4+1+.5*k) for k in range(7)]
def _plot():
    f=lambda x,z:.10*np.sin(x*.7)*np.cos(z*.6)+.35*np.exp(-((x-1)**2+(z+3)**2)/22)-.012*(x*x+z*z)*.35
    return f,terrain(f,-26,26,-26,9,130,120,lambda X,Y,Z,N:hexc('#5aa06a')*(.62+.6*fbm(X*.7,Z*.7,0*X,4))[...,None]*np.array([1,1,.9]))
def daysky(n): return {0:sky('day',lambda d: grad(d,[(-.2,'#8ab0b0',.7),(0,'#d8f0f4',.95),(.12,'#a0d0f0',.85),(.5,'#5a9ae0',.75),(1,'#2f6ac8',.7)])+np.clip(fbm(d[:,0]*2.4,d[:,1]*6,d[:,2]*2.4,5)-.5,0,1)[:,None]*1.5),1:night_sky()}[n]
@shot(111.18,114.62,8,.8)
def s11b(t):
    f,g=memo('plot',_plot); i=int(np.searchsorted(DAYB,t,side='right')-1); a0=DAYB[i]; a1=DAYB[i+1] if i+1<len(DAYB) else 114.62; u=clamp((t-a0)/(a1-a0)); U=lin(111.18,114.62,t); ang=math.pi*lerp(.17,.76,U); day=1.; low=1-sm(.1,.75,math.sin(ang))
    cam=Cam((.4-.9*U,1.75+.25*U,6.2-1.0*U),(.15,1.02,-.6),40,focus=6.3-1.*U,ap=.03); dirn=nrm((-math.cos(ang),max(math.sin(ang),.06)*1.05,.42)); kc=np.array([2.7,2.3,1.75])*(1-low)+np.array([2.6,1.25,.55])*low; wh=ein(lin(113.9,114.62,t),2)
    e=Env(keydir=dirn,keycol=tuple(kc*day+np.array([.20,.26,.5])*(1-day)),sky=tuple(np.array([.36,.44,.60])*day+np.array([.06,.08,.17])*(1-day)),gnd=(.12,.14,.09),rimcol=(.5,.5,.6),shc=(0,.8,-.8),shr=6.2,shn=1536,fogd=.0035,fogcol=tuple(np.array([.45,.55,.62])*day+np.array([.06,.08,.16])*(1-day)),fogsun=tuple(np.array([.9,.6,.4])*day+np.array([.06,.08,.16])*(1-day)),sund=dirn,skyA=daysky(0),skyB=daysky(1),skymix=1-day); s=Shot(cam,e,exposure=.80+.25*wh,bloom=.40+.2*wh,vig=.42,contrast=1.08); s.draw(g,I4,GROUND,static=True); gp=memo('gpd',lambda:grass_patch(46,9,.20,('#3a8a4f','#8fd08a'),.5,.024)); G=memo('gpdi',lambda:(lambda r:(lambda x,z:insts(np.c_[x,f(x,z)-.01,z],r.uniform(.8,1.4,900),r.uniform(0,6,900),np.c_[r.uniform(.8,1.1,900),r.uniform(.9,1.1,900),r.uniform(.8,1,900)],r.rand(900)))(r.uniform(-8,8,900),r.uniform(-9,4.2,900)))(rnd(5))); s.draw(gp,G,GRASSM)
    hs=memo('houses',houses); s.draw(hs[0],T(3.4,float(f(3.4,-4.6))-.05,-4.8)@RY(-.45)@S(1.75),gmat(PAPER,em=.12+.9*(1-day)),static=False)
    n=i+1; pop=lambda k: eback(lin(0,.22,t-DAYB[k]),2.2) if k<len(DAYB) and t>=DAYB[k] else 0.
    tr=memo('dtree',lambda:Tree(seed=14,H=3.4,R0=.20,levels=5,leaves=5200,lights=10,first=4)); pg=clamp((n-1+eout(u))/11.5); gr=lerp(.70,1.,pg); Mt=T(-1.7,float(f(-1.7,-1.7))-.03,-1.7)@S(.95*lerp(.17,1.,pg)); s.draw(tr.mesh,Mt,gmat(WOOD,g=gr,gw=.06)); s.draw(LEAFQ,_xfi(tr.leaves(gr,.20*lerp(1.5,1.,pg),pal=('#3f9a5f','#6fc078','#b0e09a')),Mt),LEAFM)
    fl=flowers5(); R_=memo('dfl',lambda:(lambda r:(r.uniform(-3.6,3.6,130),r.uniform(-.6,2.4,130),r.uniform(1.2,2.0,130),r.randint(0,5,130),r.randint(0,12,130),r.uniform(0,6,130)))(rnd(15))); x,z,sc,kd,bd,yw=R_; far_=np.min(np.hypot(x[:,None]-np.array([-.15,.65,-1.,1.45,-1.75,.45,2.2,2.95,1.05,1.65]),z[:,None]-np.array([.55,.35,-.2,-.35,.4,-.75,-.1,.28,-1.5,-1.5])),axis=1)>.50; k=far_*np.array([pop(b) for b in range(13)])[bd]
    for j in range(5): q=kd==j; s.draw(fl[j],scaled(insts(np.c_[x[q],f(x[q],z[q])-.01,z[q]],sc[q],yw[q]),np.maximum(k[q],1e-6)),GRASSM)
    fc=memo('fence',lambda:merge([rbox(.10,.62,.035,.015,'#fff2dc',True).xf(T(.19*i,0,0)) for i in range(5)]+[rbox(.98,.06,.03,.01,'#f2e2c4').xf(T(.38,y,-.03)) for y in(.2,.45)]))
    for j in range(5): s.draw(fc,T(-4.6+.97*j,float(f(-4.2+.97*j,-2.9)),-2.9)@S(1,max(pop(1+j),1e-5),1),CL)
    s.draw(bench(),T(1.35,float(f(1.35,-1.5)),-1.5)@RY(-.25)@S(max(pop(4),1e-5)),POL); bh=memo('bhs',lambda:merge([cyl(.03,.03,1.5,8,'#8a5a3a'),rbox(.30,.28,.28,.02,'#d8584a',True).xf(T(0,1.45,0)),extrude([np.array([(-.22,0),(.22,0),(0,.20)])],.36,'#f2c25a','#f2c25a').xf(T(0,1.72,0)),sphere(.05,12,8,'#2a1a22').xf(T(0,1.60,.135)@S(1,1,.3))])); s.draw(bh,T(2.6,float(f(2.6,-1.9)),-1.9)@S(max(pop(6),1e-5)),POL)
    who=[('girl',-.15,.55,0.),('boy',.65,.35,-.2),('man',-1.0,-.2,.25),('gran',1.45,-.35,-.3),('teen',-1.75,.40,.4),('mom',.45,-.75,0.),('oldman',2.2,-.1,-.45),('dad',2.95,.28,-.55)]; st=[0,1,2,3,4,6,8,10]
    for (nm,x_,z_,a_),k0 in zip(who,st):
        q=pop(k0); 
        if q<=0: cast(nm).draw(s,T(x_,-5,z_),dict()); continue
        hp=abs(math.sin(math.pi*clamp((t-a0)/(a1-a0)))) ; w=sm(DAYB[7],DAYB[7]+.25,t); nn=i+sm(a0,a0+.22,t); cast(nm).draw(s,T(x_,float(f(x_,z_))+.05*hp,z_)@RY(a_)@S(1,min(q,1.15),1),dict(face='happy' if n>3 else 'smile',head=(-.05,0,.07*math.sin(nn*2.1+x_*3)),hL=(lerp(.27,.36,w),lerp(.62,1.30,w),.10),hR=(-.27,.62,.06)))
    s.parts.append(stars(t,300,3,300,eye=cam.eye,lo=.12,a=(1-day))); s.ly=lambda L,t:L.line(32,t,960,985,74,out=114.5,shade=2.0); s.post.update(fade=.0); return s
# ================================================================ chorus two: one drop, a lake of light (114.6 - 128.9)
def lakesky(): return sky('lake',lambda d: grad(d,[(-.3,'#2a2a5a',.5),(0,'#f5a088',.72),(.06,'#e07a98',.56),(.18,'#8a5aa8',.44),(.42,'#3a4a98',.42),(1,'#141f5a',.46)])+np.clip(fbm(d[:,0]*2.2,d[:,1]*9,d[:,2]*2.2,5)-.50,0,1)[:,None]*hexc('#ff9a9a')*1.0)
def _mts():
    r=rnd(111); P=[]
    def ridge(R,hh,c1,c2,seed,n=260):
        a=np.linspace(0,TAU,n); v=np.linspace(0,1,9); A,V_=np.meshgrid(a,v,indexing='ij'); h=hh*(.35+.9*fbm(np.cos(a)*3.2+seed,np.sin(a)*3.2,0*a,5)+.35*np.abs(np.sin(a*7+seed))**2); H_=h[:,None]*(1-V_**1.4); q=R-(1-V_)*0+V_*-hh*1.1; n2=fbm(np.cos(A)*9,np.sin(A)*9,V_*3+seed,4); H_=H_*(1+.25*(n2-.5)*(V_>0)); q=q+6*(n2-.5); M=Mesh(vtx(np.stack([np.cos(A)*q,H_-1.5,np.sin(A)*q],-1).reshape(-1,3),(0,1,0),(hexc(c1)*(1-V_[...,None])+hexc(c2)*V_[...,None]).reshape(-1,3)),grid_faces(n,9)[:,::-1]); 
        from world import _renorm
        _renorm(M); M.V[:,3:6]*=np.sign(M.V[:,4:5]+1e-9); return M
    return merge([ridge(230,62,'#8a7ac0','#4a4a8a',1.),ridge(165,34,'#5a5a9a','#2f3a6a',4.),ridge(112,15,'#3a5a7a','#1f3a52',8.)])
def water(s): s.draw(memo('wplane',lambda:Mesh(vtx([(-600,0,-600),(600,0,-600),(600,0,600),(-600,0,600)],(0,1,0),(1.,.62,.26)),[(0,2,1),(0,3,2)])),I4,mat(flags=WATER|NOSH,em=0.),static=True)
def lake_env(t,**k): e=Env(keydir=nrm((-.6,.42,-.5)),keycol=(.95,.62,.62),sky=(.16,.16,.33),gnd=(.06,.05,.09),rimcol=(.7,.45,.6),skyA=lakesky(),shc=(0,0,0),shr=12,fogd=.0022,fogcol=(.26,.18,.30),fogsun=(.5,.28,.28),hasrefl=1,refl=.5,wdeep=(.010,.018,.050),wshal=(.02,.04,.09),wamp=.030,wscale=.55,wrefl=1.15,aon=512); e.__dict__.update(k); return e
def _floats():
    r=rnd(121); n=640; a=r.uniform(0,TAU,n); q=3.5+92*r.rand(n)**.62; return np.c_[q*np.cos(a),0*a,q*np.sin(a)],q,r.uniform(0,TAU,n),r.rand(n)
def flotm(): return memo('flot',lambda:merge([leafm(.34,1.1,-.9,'#ff9a6a','#ffd9a0',5,5,.1).xf(RY(i/8*TAU+.2*(i%2))@RX(1.25-.35*(i%2))@S(1 if i%2 else .8)) for i in range(16)]+[cyl(.07,.06,.13,10,'#ffe0a0',em=1.).xf(T(0,.02,0))]))
@shot(114.62,116.64,10)
def s12a(t):
    u=(t-114.62)/2.02; d0=114.70; e=lake_env(t,wamp=.010,wscale=1.6); a=t-d0; cam=Cam((.0,.40+.20*u,2.0-.35*u),(0,.10-.04*u,-.6),38,focus=2.05-.3*u,ap=.015); s=Shot(cam,e,exposure=1.05+.08*hitd(t,d0,.3),bloom=.5,vig=.45); water(s); s.draw(memo('mts',_mts),I4,mat(tint=(.50,.46,.60),rim=.10,wrap=.4,fogk=.8),static=True)
    if a>0: e.rings=[(0,0,.04+.95*a,.42*math.exp(-a*.9),.085+.03*a,5.5*math.exp(-a*.9)),(0,0,max(.02,-.12+.95*a),.34*math.exp(-a),.075+.03*a,3.2*math.exp(-a)),(0,0,max(.02,-.32+.95*a),.26*math.exp(-a),.07+.03*a,2.*math.exp(-a))]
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
    u=(t-116.64)/5.22; W_=LINES[34]['words']; sh=sum(hitd(t,w['s'],.16)*(1.1 if i in(1,2) else .7) for i,w in enumerate(W_)); up=eio(lin(0,1,u)); rs=eio(lin(119.6,121.9,t)); cam=Cam(np.array([lerp(-3.4,3.,up),lerp(1.5,2.3,up)+9*rs,lerp(25,31,up)+6*rs])+shake(t,.08*sh),(0,lerp(5.0,4.6,up)-1.6*rs,-4),46,focus=26,ap=.03); e=lake_env(t,keydir=nrm((-.86,.42,-.20)),shc=(0,2,0),shr=26,shn=1536); s=Shot(cam,e,exposure=1.0+.025*pulse(t,.3,2),bloom=.5,vig=.42); s.draw(memo('mts',_mts),I4,mat(tint=(.50,.46,.60),rim=.10,wrap=.4,fogk=.8),static=True); water(s)
    e.rings=[(0,0,3+30*(t-b)*1.,.50*math.exp(-(t-b)*.5),.9+.35*(t-b),.82*sm(0,.18,t-b)*math.exp(-(t-b)*.75)) for b in RB if 0<t-b<4.2][-9:]
    P,q,yw,h=memo('floats',_floats); k=litby(q,t,30.); bob=.04*np.sin(t*1.8+h*9); Q=P+np.c_[.2*np.sin(t*.3+h*7),.03+bob,.2*np.cos(t*.27+h*5)]; keep=~((np.abs(P[:,0])<14.5)&(P[:,2]>-2)&(P[:,2]<3.5)); Q=Q[keep]; k=k[keep]; yw=yw[keep]; s.draw(flotm(),insts(Q,2.1*(.35+.65*k),yw,np.c_[.35+.9*k,.35+.9*k,.45+.8*k]),mat(flags=TWO|NOSH,em=.5,trans=.6)); s.parts.append(parts(Q+[0,.32,0],np.outer(k*(.7+.3*np.sin(t*5+yw*3)),(3.4,1.9,.65)),.30)); s.parts.append(np.c_[Q*[1,-1,1]+[0,-.32,0],np.outer(k*.30,(3.4,1.9,.65)),np.full(len(Q),.42),np.zeros(len(Q)),np.ones(len(Q))].astype(f4))
    greatwords(s,34,t,z=0.,y0=.60,em=.50,c='#ffd88e'); s.parts.append(stars(t,700,7,480,eye=cam.eye,lo=.10)); e.light((0,15,13),np.array([1.,.74,.52])*105,2.,0.,48.); s.ly=None; return s

# ---------------------------------------------------------------- one lantern, then thousands (121.9 - 129)
TR=121.96
def dock(n=9,w=1.5): return memo(('dock',n,w),lambda:merge([rbox(w,.06,.52,.015,jit('#8a6248',rnd(i),.16)).xf(T(0,.36,.56*i)) for i in range(n)]+[cyl(.07,.06,1.5,9,'#5a3f30').xf(T(sx*w*.46,-.95,.56*i)) for i in range(0,n,3) for sx in(-1,1)]))
def rise(a): return 1.25*a+.26*a*a
def _skl():
    r=rnd(141); n=1500; a=r.uniform(0,TAU,n); q=5+100*r.rand(n)**.62; x=q*np.cos(a); z=14+q*np.sin(a)*1.05; tl=TR+.35+np.hypot(x,z)/46+r.uniform(0,1.3,n); k=~((np.abs(x)<3)&(z<9)&(z>-12)); return x[k],z[k],tl[k],r.uniform(.85,1.35,n)[k],r.uniform(0,TAU,n)[k],r.uniform(.8,1.25,n)[k]
def lanm(em): return mat(em=em,flags=NOSH,fogk=.7)
@shot(121.86,128.95,7)
def s12c(t):
    a=max(0,t-TR); H=np.array([-.07-.26*math.sin(a*.9),.95+rise(a)*1.0,.18-.30*eout(a/1.5)]); k1=eio(lin(122.1,125.2,t)); k2=eio(lin(124.4,128.9,t)); off=np.array([1.15,.02,-2.15])*(1-k1)+np.array([3.2,-1.5,-6.8])*k1+np.array([3.0,3.4,-9.5])*k2; eye=H+off; tg=H+np.array([-.10,-.10,.5])*(1-k1)+np.array([-.3,1.0,3.0])*k1+np.array([0,2.2,9.])*k2
    cam=Cam(eye,tg,lerp(36,52,k1),focus=float(np.linalg.norm(off)),ap=.03*(1-k1)+.012); e=lake_env(t,shc=(0,lerp(1.,H[1]-4,k1),2),shr=lerp(3.4,30,k1),shn=1024,refl=.5); e.keycol=(.62,.46,.62); e.light(H+np.array([0,.2,0]),GOLD*lerp(.34,4,k1),.12,.002,16.); s=Shot(cam,e,exposure=1.05,bloom=.5,vig=.46); s.draw(memo('mts',_mts),I4,mat(tint=(.50,.46,.60),rim=.10,wrap=.4,fogk=.8),static=True); water(s); s.draw(dock(),T(0,0,.1),CL)
    sl=memo('skl',skylantern); pu=.10*pulse(t,.25,2); hs_=lerp(.62,1.15,k1); s.draw(sl,T(H)@RZ(.05*math.sin(t*2))@S(hs_),lanm(.085+pu*.4)); s.parts.append(part(H+[0,.16,0],np.array([.80,.44,.16]),.50))
    up=sm(TR-.05,TR+.5,t)*(1-.4*sm(123.4,124.5,t))
    def letgo(nm,M,L,dx,d,rest,face,hd): # both hands follow the lantern, then open smoothly as it leaves
        K=CAST[nm].get('k',1.); q=sm(.0,.34,d); p=dict(head=hd,face=face)
        for sd,sx in (('L',1),('R',-1)): h=L+np.array([-sx*dx,.05,.04]); p['w'+sd]=h*(1-q)+xfp(M@S(K),(sx*rest[0],rest[1],rest[2]))*q+M[:3,0]*sx*.11*math.sin(math.pi*q)-np.array([0,.10*math.sin(math.pi*q),0])
        cast(nm).draw(s,M,p)
    letgo('girl',T(0,.39,.62)@RY(math.pi+.12),H,.12,t-TR,(.26,.98,.24),'smile' if t<TR else 'wow' if t<123.2 else 'happy',(-.10-.45*up,.05,.04*math.sin(t*1.5)))
    for nm,x,z,tl,ry in (('boy',-.52,1.55,122.42,.18),('teen',.48,1.75,122.88,-.2),('gran',-.40,2.75,123.33,.1),('dad',.42,3.05,123.78,-.1)):
        b=max(0,t-tl); hh=CAST[nm]['k']*1.0 if 'k' in CAST[nm] else 1.; L=np.array([x+.15*(math.sin(b+x)-math.sin(x)),.39+hh*.74+rise(b),z-.40*hh**.5-.30*eout(b/1.2)]); s.draw(sl,T(L)@S(.72),lanm(.085+pu*.4)); s.parts.append(part(L+[0,.16,0],np.array([.7,.38,.14]),.46)); e.light(L+np.array([0,.2,-.1]),GOLD*.27,.12,.0012,6.); letgo(nm,T(x,.39,z)@RY(math.pi+ry),L,.14,t-tl,(.28,1.0,.20),'happy',(-.14-.32*sm(0,.5,b),0,0))
    x,z,tl,v,ph,sc=memo('sklp',_skl); b=np.maximum(0,t-tl); y=.45+2.3*v*b+.42*v*b*b; P=np.c_[x+.5*np.sin(t*.4*v+ph),y,z+.5*np.cos(t*.37*v+ph*2)]; nk=np.clip((np.linalg.norm(P-eye,axis=1)-2.4)/1.2,0,1); kk=np.clip((t-tl)*4,0,1)*nk; s.draw(sl,insts(P,sc*1.35*np.maximum(kk,1e-5),ph,1.),lanm(.095+pu*.5)); s.parts.append(parts(P+[0,.25,0],np.outer(kk*nk*(.85+.15*np.sin(t*3+ph)),(1.0,.54,.19)),.60*sc*(.35+.65*nk))); 
    P2,q,yw,h=memo('floats',_floats); s.parts.append(parts(P2+[0,.35,0],np.outer(.7+.3*np.sin(t*5+yw*3),(2.6,1.4,.5))*(q>6)[:,None],.28)); s.parts.append(stars(t,600,7,480,eye=cam.eye,lo=.10)); s.ly=lambda L,t:(L.line(35,t,960,960,74,out=123.85,shade=2.0),L.line(36,t,960,960,72,out=128.2,font='Film Italic')); return s
# ================================================================ over the mountains (129 - 136.4)
THD=bar(73); Z0M=20.; VM=26.5; RZM=Z0M-VM*(THD-128.95)
def zc(t): return Z0M-VM*(min(t,THD)-128.95)-(VM*.72*(t-THD)+VM*.28*.5*(1-math.exp(-2*(t-THD))) if t>THD else 0)
def cx_(z): return 9*np.sin(z*.030+.3)*np.clip((z-RZM-4)/40,0,1)
def py_(z): return 9+6*np.clip((Z0M-z)/100,0,1)+20*np.exp(-np.clip(z-RZM-1,0,999)**2/560.)*(z>=RZM+1)+20*(z<RZM+1)
def _mh(x,z):
    n=fbm(x*.022+3,z*.022,0*x,6); rg=(1-np.abs(2*n-1)); rg=np.clip(rg-.35,0,1)/.65; d=np.abs(x-cx_(z)); w=np.clip((d-8)/34,0,1); w=w*w*(3-2*w); h=1.5+46*rg**1.5*w+10*w*fbm(x*.01,z*.01+7,0*x,3)
    wall=np.exp(-((z-RZM+9)/15.)**2)*(25+16*(fbm(x*.03+9,z*.02,0*x,4)-.5)+12*np.clip(np.abs(x)/60,0,1)); h=np.maximum(h,wall+5*(rg-.5)); be=np.clip((RZM-18-z)/55,0,1); be=be*be*(3-2*be); return h*(1-be)+(-34+20*rg*np.clip(np.abs(x)/90-.25,0,1.5)+7*fbm(x*.02,z*.02+20,0*x,4))*be
def _mland():
    def cf(X,Y,Z,N): n=fbm(X*.09,Z*.09,0*X,4)[...,None]; y=Y[...,None]; sn=np.clip((y-15+9*(n-.5)*2)/7,0,1)*np.clip((N[...,1:2]-.50)*4,0,1); g=hexc('#2c5a58')*(.5+.8*n); rk=hexc('#6a5f88')*(.6+.7*n); k=np.clip((y-5+7*(n-.5))/9,0,1); q=g*(1-k)+rk*k; return q*(1-sn)+hexc('#e4ecff')*(.82+.3*n)*sn
    return merge([terrain(_mh,-150,150,RZM-330,50,210,330,cf)])
def dusk2(): return sky('dusk2',lambda d: grad(d,[(-.3,'#1c1c44',.5),(0,'#5a4a90',.55),(.12,'#3a3a80',.5),(.4,'#1a2460',.48),(1,'#0c1238',.5)])+cosdir(d,(0,.05,-1))**6*hexc('#ff9a7a')*.35)
def sunup(): return sky('sunup',lambda d: grad(d,[(-.4,'#8a5a78',.5),(-.05,'#e89078',.72),(0,'#ffc070',.95),(.07,'#ffa070',.82),(.2,'#e880a0',.62),(.42,'#8a7ad0',.55),(1,'#3560b8',.5)])+cosdir(d,(0,.09,-1))**10*hexc('#ffe09a')*.9+np.clip(fbm(d[:,0]*2.4,d[:,1]*11,d[:,2]*2.4,5)-.48,0,1)[:,None]*hexc('#ffc0a0')*2.0)
def _river():
    r=rnd(151); n=1000; return r.uniform(-165,7,n),r.normal(0,1,n),r.normal(0,1,n),r.uniform(0,TAU,n),r.uniform(.7,1.25,n),r.uniform(-1.5,3.2,n)
@shot(128.95,136.42,8)
def s13(t):
    z=zc(t); a=t-THD; br=sm(-.06,.55,a); gl=sm(130.5,134.6,t); x=float(cx_(z)); y=float(py_(z))+1.7+3.5*sm(0,1.8,a); x2=float(cx_(z-16)); y2=float(py_(z-16)); bank=clamp(-(x2-x)*.035,-.3,.3); eye=np.array([x+.6*math.sin(t*.8),y,z]); tg=np.array([lerp(x2,0,br),lerp(y2+.2,y-2.6,sm(-.5,.9,a)),z-16]); cam=Cam(eye+shake(t,.10*hitd(t,THD,.4)+.015),tg,lerp(62,56,br),roll=bank*(1-br),focus=14,ap=.02); sd=nrm((0,.095,-1))
    f3=lambda p,q,k: tuple(np.array(p)*(1-k)+np.array(q)*k); e=Env(keydir=nrm((.12,.30,-.95)) if br>.02 else nrm((-.5,.75,.3)),keycol=f3((.30,.32,.66),(2.6,1.45,.80),br),sky=f3((.085,.10,.24),(.20,.19,.36),br),gnd=f3((.03,.03,.06),(.16,.10,.12),br),rimcol=f3((.28,.30,.6),(1.2,.7,.45),br),shc=(x,y-4,z-30),shr=62,shn=1536,fogd=lerp(.0050,.0026,br),fogcol=f3((.085,.08,.19),(.52,.32,.36),br),fogsun=f3(np.array([.10,.09,.20])+np.array([.5,.25,.15])*gl*.7,(1.25,.70,.40),br),sund=sd,skyA=dusk2(),skyB=sunup(),skymix=max(.30*gl,br),suncol=(3.,1.8,.95),sunhalo=.18*gl+.45*br,sunhp=60.,sunsize=.0012*br); q=cam.px(eye+sd*100,1,1)
    s=Shot(cam,e,exposure=lerp(1.35,.74,br)+.14*hitd(t,THD,.45),contrast=1.06,bloom=.5+.15*hitd(t,THD,.4),vig=.45,rays=(.10*gl+.50*br*(1-.35*sm(.5,1.7,a))),rx=float(q[0])/16*9+.5*(1-9/16),ry=float(q[1]),rthr=.85); s.draw(memo('mland',_mland),I4,mat(namp=.35,nscale=.8,nbump=.12,rim=.25,wrap=.25),static=True)
    pn=memo('pines3',lambda:[pine(seed=1),pine('#2a5a58','#4f9488',2),blobtree('#3f7f74','#7fc0a8',3)]); PP=memo('mpines',lambda:(lambda r:(lambda X,Z:(lambda Y:np.c_[X,Y-.15,Z,r.uniform(2.2,4.2,len(X))][(Y<11)&(Y>-3)&(np.abs(X-cx_(Z))>5.5)])(_mh(X,Z)))(r.uniform(-60,60,2600),r.uniform(RZM-4,40,2600)))(rnd(152))); s.draw(pn[0],insts(PP[:,:3],PP[:,3],PP[:,0]),PAPER,static=True)
    dz,ox,oy,ph,sc,rv=memo('river',_river); zz=z+((dz+rv*(t-129)+165)%172)-165; far=np.clip((z-zz)/60,0,1); sp=3.4+9.*far; lim_=11.+60*np.clip((RZM+2-zz)/34,0,1); X=cx_(zz)+lim_*np.tanh(ox*sp*(1+1.6*br*np.clip((RZM-zz)/60,0,1))/lim_); Y=py_(zz)+1.2+oy*(1.5+4.2*far)+2.2*far+.4*np.sin(t*1.3+ph)-np.clip(RZM-6-zz,0,200)*.06; P=np.c_[X,Y,zz]; k=np.clip((np.linalg.norm(P-eye,axis=1)-2.6)/2,0,1)*np.clip((zz-(z-165))/20,0,1); s.draw(memo('skl',skylantern),insts(P,1.15*sc*np.maximum(k,1e-5),ph,1.),lanm(.112+.006*pulse(t,.4,2))); s.parts.append(parts(P+[0,.25,0],np.outer(k*k*(.85+.15*np.sin(t*3+ph))*(1-.72*far),(.95,.50,.17)),.58*sc*(.35+.65*k))); e.light(eye+np.array([0,-.5,-9]),GOLD*7,.5,0.,26.); e.light(eye+np.array([0,-1.5,-24]),GOLD*10,.6,0.,34.)
    ct=memo('cottons',lambda:[cotton(i,11) for i in range(3)]); C=memo('mclouds',lambda:(lambda r:np.c_[r.uniform(-190,190,260),r.uniform(-27,-13,260),RZM-38-280*r.rand(260)**.8,r.uniform(9,24,260),r.randint(0,3,260)])(rnd(153)))
    for j in range(3): q_=C[C[:,4]==j]; s.draw(ct[j],insts(np.c_[q_[:,0],q_[:,1],q_[:,2]],q_[:,3],q_[:,0],(.80,.62,.70),sy=q_[:,3]*.62),mat(flags=NOSH,rim=.5,wrap=.45,aok=.9),static=True)
    s.parts.append(stars(t,900,3,520,eye=eye,lo=.05,a=1-br)); s.ly=lambda L,t:(L.line(37,t,960,955,74,out=132.3),L.line(38,t,960,955,80,out=136.2,shade=2.1)); return s
# ================================================================ home by water (136.4 - 143.1)
def traveler2(): return memo('trav2',lambda:Person(skin=1,hair='man',hairc='#3a2418',style='robe',top='#4a6a9a',trim='#35507a',buttons=False))
def father(): return memo('fath',lambda:Person(skin=1,hair='short',hairc='#ece6de',beard='#f0ebe4',style='robe',top='#b8604a',trim='#e8c08a',buttons=False))
LAST2=bar(76)
def pier(): return memo('pier',lambda:merge([rbox(.52,.06,1.7,.015,jit('#9a6c4c',rnd(i),.16)).xf(T(.56*i,.36,0)) for i in range(26)]+[cyl(.08,.07,1.6,9,'#5a3f30').xf(T(.56*i,-1.0,sz*.78)) for i in range(0,26,4) for sz in(-1,1)]+[cyl(.06,.06,1.1,9,'#6a4a38').xf(T(.56*i,.36,-.80)) for i in (0,5,10,15,20)]))
def _shore():
    f=lambda x,z:-.9+2.6*np.clip((x-11)/10,0,1)**.8+.35*np.sin(z*.22+1)*np.clip((x-12)/8,0,1)+.2*np.sin(x*.5)
    return f,terrain(f,9.5,60,-46,24,90,120,lambda X,Y,Z,N:(lambda n,k:hexc('#e0b88a')*(.8+.3*n)*(1-k)+hexc('#5a9a62')*(.6+.7*n)*k)(fbm(X*.5,Z*.5,0*X,4)[...,None],np.clip((Y[...,None]-.35)/.5,0,1)))
@shot(136.42,143.12,8)
def s14(t):
    bx=kf(t,[(136.4,-6.6),(139.15,-1.32),(139.5,-1.28),(143.2,-1.28)],eout) if False else lerp(-6.8,-1.30,eout(lin(136.2,139.45,t),2.0)); bob=.03*math.sin(t*2.1); fo=sm(141.80,142.75,t); hug=eio(lin(139.45,LAST2+.06,t)); a=t-LAST2; k2=eio(lin(140.2,142.9,t)); trk=eio(lin(136.4,139.6,t))
    cam=Cam((lerp(-4.9,.75,trk)-1.9*k2,lerp(1.05,1.38,trk)+1.5*k2,lerp(4.5,4.6,trk)+3.4*k2),(lerp(-2.6,.62,trk)+.2*k2,lerp(1.15,1.24,trk)+.10*k2,lerp(-1.2,0,trk)),lerp(44,39,trk),focus=lerp(4.6,4.6,trk)+3.6*k2,ap=.035); sd=nrm((-.30,.10,-1)); e=Env(keydir=nrm((-.45,.50,.42)),keycol=tuple(np.array([1.55,1.05,.74])*(1-fo)),sky=tuple(np.array([.26,.24,.36])*(1-fo*.97)),gnd=tuple(np.array([.15,.10,.11])*(1-fo*.97)),rimcol=tuple(np.array([1.3,.78,.5])*(1-fo*.95)),shc=(0,.8,0),shr=6.5,fogd=.0022,fogcol=tuple(np.array([.44,.28,.36])*(1-fo)),fogsun=tuple(np.array([1.15,.66,.40])*(1-fo)),sund=sd,skyA=sunup(),skygain=1-fo,suncol=(3.,1.8,.95),sunhalo=.30,sunhp=70.,sunsize=0.,hasrefl=1,refl=.5,wdeep=(.02,.035,.06),wshal=(.04,.07,.11),wamp=.045,wscale=.7,wrefl=1.1,aon=512); q=cam.px(cam.eye+sd*100,1,1)
    s=Shot(cam,e,exposure=.80*(1+.05*hitd(t,LAST2,.4)),bloom=.45,vig=.45,contrast=1.06,rays=.16*(1-fo),rx=float(q[0])/16*9+.5*(1-9/16),ry=float(q[1]),rthr=.95); water(s); s.draw(memo('mts',_mts),I4,mat(tint=(.85,.66,.80),rim=.25,wrap=.4),static=True); s.draw(pier(),T(-.10,0,0),CL,static=True); sf,sg=memo('shore',_shore); s.draw(sg,I4,GROUND,static=True); hs=memo('houses',houses)
    for k,x,z,ry,sc in ((1,17,-7,-1.0,2.),(3,21,-15,-.8,2.),(4,19.5,2.5,-1.4,1.9),(0,28,-9,-1.2,2.1),(5,27,-24,-.7,2.)): s.draw(hs[k],T(x,float(sf(x,z))-.1,z)@RY(ry)@S(sc),gmat(PAPER,em=.5*(1-fo)),static=False)
    # his boat
    step=eio(lin(138.74,139.40,t)); B=T(bx,.10+bob,1.02)@RX(.03*math.sin(t*1.7)); s.draw(memo('boat',boatm),B,gmat(CL,namp=.3,nscale=8,nbump=.08)); lp=xfp(B,(-1.0,1.04,0)); s.draw(memo('lant',lantern),T(lp)@RZ(.1*math.sin(t*2))@S(.85),mat(em=.45*(1-fo),flags=NOSH,trans=.4)); s.parts.append(part(lp,np.array([2.,1.1,.4])*(1-fo),.15)); w0=xfp(B,(.05,.05,0)); P1=np.array([.02,.39,.02]); th_=math.pi/2-.16; hu=np.array([math.sin(th_),0,math.cos(th_)]); hv=np.array([hu[2],0,-hu[0]]); pos=w0*(1-step)+(P1+hv*.15)*step+np.array([0,.30*math.sin(step*math.pi),0]); hx=.215; fx=lerp(7.6,P1[0]+.45,eio(lin(137.2,LAST2+.02,t))); run=fx>P1[0]+.47
    # they meet in the middle of the dock: bodies touch, nobody overlaps
    wv=.018*math.sin(t*3.2)*hug; lk=sm(LAST2-.30,LAST2+.10,t); trv,fat=traveler2(),father(); k=hug; gap=gd(trv,fat,.15); Cx=P1[0]+.25; zm=.02
    pt=dict(lean=lerp(.02,.05,k),sway=wv,head=(lerp(-.05,.14,k),-.34*lk,-.04*k),face='happy' if t<139.9 else 'closed'); walkin=run
    fp=walkp((7.6-fx)/(4*.34),.34,.16,.6,.05,.16) if run else dict(lean=.04); fp.update(sway=wv,head=(lerp(-.05,.12,k),.40*lk,-.04*k),face='wow' if t<138.6 else 'happy' if t<139.95 else 'closed')
    if t<139.46:
        wq=sm(137.55,137.95,t)*(1-sm(138.70,139.10,t))
        if wq>0: pt.update(hR=(lerp(-.27,-.20,wq),lerp(.62,1.24+.05*math.sin(t*7),wq),lerp(.06,.42,wq)))
        mxq=lambda a,b,q: tuple(np.asarray(a,float)*(1-q)+np.asarray(b,float)*q); q=sm(139.05,139.42,t)
        if q>0:
            for sd,x_ in (('L',1),('R',-1)): pt['h'+sd]=mxq(pt.get('h'+sd,(x_*.27,.62,.06)),(x_*.32,.97,.40),q); pt['p'+sd]=mxq((x_*.9,-.35,-.6),(x_*1.,.55,-.15),q); fp['h'+sd]=mxq(fp.get('h'+sd,(x_*.27,.62,.06)),(x_*.32,.80,.40),q); fp['p'+sd]=mxq((x_*.9,-.35,-.6),(x_*1.,-.75,-.15),q)
            pt['local']=fp['local']=True
        dd_=fx-P1[0]; wz=1-sm(.6,2.8,dd_); trv.draw(s,T(pos)@RY(th_),pt); fat.draw(s,T(P1[0]+dd_*hu[0]-hv[0]*.15,.39,zm+(dd_*hu[2]-hv[2]*.15)*wz)@RY(th_+math.pi),fp)
    else: hug_(s,trv,fat,P1[0],zm,th_,eio(lin(139.46,LAST2+.04,t)),D0=lerp(7.6,P1[0]+.45,eio(lin(137.2,LAST2+.02,139.46)))-P1[0],o=.15,y=.39,pa=pt,pb=fp,ha=.97,hb=.80,part=0.)
    for nm,x,z,t0_,ry in (('gran',8.2,-.35,138.5,-1.2),('girl',6.4,.30,138.2,-1.3),('boy',7.4,.52,138.35,-1.25),('mom',9.2,.1,138.7,-1.2)):
        tgx={'gran':1.75,'girl':1.02,'boy':1.56,'mom':2.3}[nm]; X=lerp(x,tgx,eio(lin(t0_,140.9,t))); K=CAST[nm].get('k',1.); p=mixp(dict(hL=(.24,.95,.16),hR=(-.24,.95,.16)),walkp((x-X)/(4*.26*K),.26,.12,.5,.04,.08),sm(.015,.42,X-tgx)); p.update(face='happy',head=(-.08,.15,.06*math.sin(t*4+x))); 
        cast(nm).draw(s,T(X,.39,z)@RY(-math.pi/2+.35),p)
    orb(s,(P1[0]+.23,2.34+.05*math.sin(t*3)-1.91*eio(lin(142.35,143.1,t)),lerp(.10,.66,eio(lin(141.9,142.6,t)))),(.45+.35*hitd(t,LAST2,.45))*sm(139.9,140.1,t)+1e-4,.024,.003,5.,lit=.8+1.2*fo); 
    if a>0: n=160; r=memo('hugp',lambda:rnd(161).uniform(0,1,(n,4))); th=r[:,0]*TAU+a*1.2; R_=.42+1.9*eout(a/1.6)*(.4+.6*r[:,1]); s.parts.append(parts(np.c_[P1[0]+.23+np.cos(th)*R_,2.25+1.1*r[:,2]*eout(a/2)+.05*np.sin(t*3+r[:,3]*9),.05+np.sin(th)*R_*.7],np.outer(np.clip(1-a/3.2,0,1)*(.4+.6*r[:,3])*(1-fo),(4.5,2.6,.9)),.018)); e.rings=[(P1[0]+.2,.6,.3+5*(t-b),.20*math.exp(-(t-b)),.16+.1*(t-b),1.2*math.exp(-(t-b)*1.4)*(1-fo)) for b in (LAST2,LAST2+.9) if t>b]
    for i,(X0,Z0,nm,sp) in enumerate(((-10,-9,'mom',.9),(-16,-17,'teen',1.1),(-6,-20,'man',1.),(-24,-12,'oldman',1.2),(-13,-30,'dad',1.3),(-30,-26,'gran',1.2),(2,-34,'boy',1.),(-40,-40,'heir',1.4))):
        X=X0+sp*(t-136.4); M=T(X,.10+.03*math.sin(t*1.9+i),Z0)@RY(-.35); s.draw(memo('boat',boatm),M,CL); cast(nm).draw(s,M@T(.05,.03,0)@RY(math.pi/2)@S(.86),dict(hip=-.1,face='happy',head=(0,.4,0))); lq=xfp(M,(-1.,1.05,0)); s.parts.append(part(lq,np.array([4.5,2.5,.9])*(1-fo*.6),.15))
    s.parts.append(stars(t,600,7,480,eye=cam.eye,lo=.10,a=fo)); s.ly=lambda L,t:(L.line(39,t,960,960,72,out=138.3),L.line(40,t,960,960,74,out=141.9)); return s
