from film import *
import figure as FG
from sc_a import _xfi,sprout,flowers5,eback_v
from sc_b import room_env,put_room,outside,POT
from sc_c import heart,lampjar
import town as TN, rooms as RM
from stage import Way,cruise,stops,inhand,palmto,clasp,together
from people import onknees,kneel,sit,perch,Box,_rot
SITF=dict(hip=-.475,hL=(.17,.72,.27),hR=(-.17,.72,.27),fL=(.11,-.005,.46),fR=(-.11,-.005,.46),kL=(.1,1.,.2),kR=(-.1,1.,.2),tL=-1.1,tR=-1.1) # sitting on the floor, legs out in front
class Walk:
    """waypoints (t,x): position, walked distance, facing, how much it is moving"""
    def __init__(s,pts,ez=.16): s.p=pts; s.ez=ez
    def at(s,t):
        p=s.p; d=0.
        if t<=p[0][0]: return p[0][1],0.,1,0.
        dr=1
        for (a,x0),(b,x1) in zip(p,p[1:]):
            if x1!=x0: dr=1 if x1>x0 else -1
            if t<=b:
                u=(t-a)/(b-a); x=lerp(x0,x1,u); mv=0. if x1==x0 else min(sm(0,s.ez,t-a),sm(0,s.ez,b-t)); return x,d+abs(x-x0),dr,mv
            d+=abs(x1-x0)
        return p[-1][1],d,dr,0.
def stride(n,d,st=.25): return d/(4*st*CAST[n].get('k',1.))
def orange(): return memo('orng',lambda:merge([sphere(.062,18,12,'#f58a24'),sphere(.012,8,6,'#5a7a34').xf(T(0,.06,0)@S(1,.5,1)),leafm(.06,.6,.4,'#4f9a4f','#8fca6f',3,3).xf(T(.004,.062,0)@RZ(-1.1))]))
def bag_():
    """an open paper bag: outside, rim, inside, and the tissue paper that the oranges lie on"""
    def loop(q,n=7):   # the outline, q further in than the outside
        a=np.linspace(0,math.pi/2,n); r=.020-q; o=[]
        for k,(x,z) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))): b=a+k*math.pi/2; c=np.c_[x*.160+r*np.cos(b),z*.105+r*np.sin(b)]; o.append(c)
        o=np.concatenate(o); return o,np.concatenate([np.c_[np.cos(a+k*math.pi/2),np.sin(a+k*math.pi/2)] for k in range(4)])
    def strip(P,N,c):   # one ring of points per (distance inwards, height, how far the surface looks up, in or out)
        X,L=[],[]
        for q,y,up,o in P: a,b=loop(q); X.append(np.c_[a[:,0],np.full(len(a),y),a[:,1]]); L.append(np.c_[b[:,0]*o,np.full(len(b),up),b[:,1]*o])
        V=np.stack(X,1).reshape(-1,3); M_=np.stack(L,1).reshape(-1,3); F=grid_faces(len(X[0]),len(P),True); return Mesh(vtx(V,M_/np.linalg.norm(M_,axis=1,keepdims=True),c),F[:,::-1])
    r=rnd(5); u,v=np.meshgrid(np.linspace(-1,1,29),np.linspace(-1,1,21),indexing='ij'); y=np.zeros_like(u)
    for _ in range(26): a,b,g=r.uniform(-1.1,1.1),r.uniform(-1.1,1.1),r.uniform(0,math.pi); d=np.abs((u-a)*math.cos(g)*1.4+(v-b)*math.sin(g)); y=np.maximum(y,(1-np.clip(d/.30,0,1))*np.exp(-((u-a)**2+(v-b)**2)*2.)*r.uniform(.5,1.))   # creases
    X=np.stack([u*.172,.309+.017*y,v*.117],-1); du,dv=np.gradient(X,axis=0),np.gradient(X,axis=1); N=np.cross(dv,du); N/=np.linalg.norm(N,axis=2,keepdims=True); c=np.asarray(col('#f1e4ca'))*(.72+.28*y[...,None]); f=grid_faces(29,21); paper=Mesh(vtx(X.reshape(-1,3),N.reshape(-1,3),c.reshape(-1,3)),f[:,::-1])
    return merge([rbox(.36,.02,.25,.009,'#c79a66',True),strip([(.004,.004,-.3,1),(0,.012,0,1),(0,.120,0,1),(0,.240,0,1),(0,.359,0,1)],0,'#c79a66'),strip([(0,.359,1,1),(.0045,.359,1,-1)],0,'#d9b182'),strip([(.0045,.359,0,-1),(.006,.29,0,-1)],0,'#a87c4c'),paper,*[tube([(.08*math.cos(a),.33+.15*math.sin(a)**.8,z) for a in np.linspace(0,math.pi,15)],.007,6,'#a87a48') for z in(-.132,.132)]])
def bag(): return memo('bag',bag_)
OR=.052 # radius of an orange in the street
SLOTS=[np.array([.106*(i%3-1),.372+.010*(i%2),.053*(2*(i//3)-1)]) for i in range(6)] # how the six oranges lie in the top of the bag
def box_(c='#c89a68'): return memo(('bx',c),lambda:merge([rbox(.42,.28,.34,.02,c,True),rbox(.06,.285,.345,.004,'#e8d4a8',True),rbox(.43,.02,.35,.005,col(c)*.85).xf(T(0,.275,0))]))
def bench(): return memo('bench',lambda:merge([rbox(1.5,.05,.12,.015,'#a86a44').xf(T(0,.46,z)) for z in(-.14,0,.14)]+[rbox(1.5,.09,.04,.015,'#a86a44').xf(T(0,y,-.25)@RX(-.12)) for y in(.66,.80)]+[rbox(.05,.46,.36,.015,'#3a3450',True).xf(T(x,0,0)) for x in(-.64,.64)]+[rbox(.05,.46,.05,.015,'#3a3450',True).xf(T(x,.42,-.23)) for x in(-.64,.64)]))
# ================================================================ the street: one act of kindness sets off the next (72.5 - 87.2)
def dusk(): return sky('dusk',lambda d: grad(d,[(-.2,'#6a4a5a',.6),(0,'#ffb070',.86),(.09,'#f78a78',.70),(.24,'#b86aa8',.52),(.5,'#5a55a8',.46),(1,'#2a3484',.46)])+cosdir(d,(.9,.10,-.45))**7*hexc('#ffc070')*.55+np.clip(fbm(d[:,0]*2.2,d[:,1]*9,d[:,2]*2.2,5)-.52,0,1)[:,None]*hexc('#ff9a80')*1.1)
def _streetset():
    r=rnd(5); P=[]; 
    def cf(X,Y,Z,N): 
        n=fbm(X*1.2,Z*1.2,0*X,4)[...,None]; return hexc('#8a7a94')*(.62+.6*n)
    g=terrain(lambda x,z:0*x,-14,40,-9,9,160,60,cf); P.append(g)
    # cobbled walk: staggered rounded stones
    st=[rbox(.46,.05,.30,.022,c,n=1) for c in('#b8a4ac','#a890a0','#c4b0b4','#9c86a0')]; 
    for i in range(112):
        for j in range(7): P.append(st[r.randint(0,4)].xf(T(-13+i*.475+(j%2)*.23,.012+r.uniform(-.006,.006),-1.62+j*.325)@RY(r.uniform(-.03,.03))))
    P.append(rbox(54,.10,.14,.02,'#85707e').xf(T(13,.03,.74)))
    return merge(P)
SHOPS=[(-5.6,0,'#d8584a'),(-.6,1,'#3f8f94'),(4.6,2,'#e8a53a'),(10.2,3,'#7a6ab8'),(15.4,4,'#d8584a'),(20.8,5,'#4a9a6a'),(26.,0,'#3f8f94')]
def _shops(): return [house(2.35,1.9,[1.75,2.35,1.6,2.2,1.7,2.3][i%6],[1.3,1.1,1.5,1.2,1.4,1.0][i%6],WALLS[(i*2)%7],ROOFS[(i*5+1)%6],'#6a4238',DOORS[i%5],50+i,True,True,'#ffb84f',c) for i,(x,_,c) in enumerate(SHOPS)]
def put_street(s,t,em=.5,lampk=1.):
    s.draw(memo('strset',_streetset),I4,mat(namp=.14,nscale=5,nbump=.06,rim=.15,wrap=.25),static=True)
    for i,m in enumerate(memo('shops',_shops)): s.draw(m,T(SHOPS[i][0],0,-4.1)@S(1.95),gmat(PAPER,em=em),static=True)
    lp,ly=memo('lampp',lamppost); pn=memo('strtree',lambda:[blobtree('#b8604a','#f2a868',6),blobtree('#5a8a6a','#a8d0a0',7)]); lx=[-8,-2.9,2.2,7.5,12.9,18.3,23.6]
    for i,x in enumerate(lx): s.draw(lp,T(x,0,-1.72),mat(em=.15+.9*lampk,rim=.4),static=True); s.env.light((x,ly,-1.60),WARM*1.5*lampk,.12,.0016,7.); s.parts.append(part((x,ly,-1.6),np.array([2.6,1.5,.55])*lampk,.16))
    for i,x in enumerate((-8.4,-3.2,2.1,7.4,12.8,18.1,23.4,29)): s.draw(pn[i%2],T(x,0,-3.6-(i%3)*.5)@S(2.0+.25*(i%2)),PAPER,static=True)
PC={}
@shot(72.52,87.12,10)
def s8(t):
    # --- camera rides with the light
    cx=spline(t,[(72.5,-.4),(74.4,1.1),(75.8,2.9),(76.6,2.75),(77.6,1.9),(79.0,2.0),(80.6,4.4),(81.8,5.8),(82.6,6.3),(83.7,9.2),(84.6,10.4),(85.6,13.0),(86.3,14.4),(87.2,15.6)]); cx=float(cx); up=eio(lin(85.9,87.12,t)); near=sm(76.2,77.4,t)*(1-sm(78.9,79.8,t))*.55+sm(81.3,81.8,t)*(1-sm(82.3,82.9,t))*.35
    cam=Cam((cx+.15-2.6*up,1.34+3.4*up-.14*near,5.0+2.6*up-1.05*near),(cx+.15+1.2*up,1.06+.30*up-.16*near,-.75),38+6*up,focus=5.0-1.0*near+1.2*up,ap=.045)
    P=TN.place('shops'); e=TN.eve_env(P,shc=(cx,1.2,-1.),shr=11,keydir=P.dir((-.66,.44,.56)),keycol=(1.80,.92,.48),sky=(.165,.16,.31),soft=.16,smooth=True,fillcol=(.15,.125,.10),filldir=(0,.15,1))
    s=Shot(cam,e,exposure=.80,bloom=.30,vig=.48,contrast=1.08); TN.draw(s,P,t,[(0,1.3,5),(5,1.3,5),(10,1.3,5),(15.6,3.,6.5)],night=.62,lit=.17,lk=0.,hi=26.,mid=70.,lamplight=6)
    Z=-.30; GL=[]   # glowing hearts
    fy=P.floor
    def glow(p,k): 
        if k>.01: GL.append((np.asarray(p,float),k))
    def chest(P,h,dz):
        """the light rides on the body itself, so it follows every bend and step"""
        return xfp(P.bodyM,(0,h/P.k,0))+np.array([0,0,dz])
    dn,up_=np.array([0,-1.,0]),np.array([0,1.,0]); face_=lambda y:np.array([math.sin(y),0,math.cos(y)]); left_=lambda y:np.array([math.cos(y),0,-math.sin(y)])
    on=lambda x,z,h=0.:np.array([x,fy(x,z)+h,z])
    def hop(a,b,t0,t1):
        """the light goes from heart to heart, in front of everyone and below their faces. It swells out of the one and melts into the other, so that it never blinks"""
        k=eio(lin(t0,t1,t)); w=sm(t0-.17,t0,t)*(1-sm(t1,t1+.20,t))
        if w>1e-3: orb(s,np.asarray(a)*(1-k)+np.asarray(b)*k+np.array([0,.10,.26])*math.sin(k*math.pi),.7*w,.020,.001,3.,lit=.2)
    # --- gran, her bag and the oranges that rolled out of it. 0,1,2,4 she picks up herself, 3 and 5 the man
    gr=cast('gran'); G0=np.array([1.76,0,Z+.14]); y0=1.0; f0,l0=face_(y0),left_(y0); at=lambda f,l:on(*(G0+f0*f+l0*l)[[0,2]],OR); way=memo('s8gran',lambda:Way([G0,(2.22,0,Z-.40),(2.95,0,Z-.66),(3.80,0,Z-.36),(4.60,0,Z-.06),(5.90,0,Z-.05)])); ga,gb=79.25,81.42
    gd=way.L*cruise(lin(ga,gb,t)); gm=min(sm(0,.2,t-ga),sm(0,.2,gb-t)); gpos=way.at(gd); tw=sm(79.05,79.5,t); gM=T(gpos[0],fy(gpos[0],gpos[2]),gpos[2])@RY(lerp(y0,way.yaw(max(gd,.12)),tw)); kn=sm(72.9,73.45,t)*(1-sm(78.66,79.16,t))
    Mm0=np.array([2.84,0,Z+.30]); ym=-1.30; fm,lm=face_(ym),left_(ym); man=lambda f,l:on(*(Mm0+fm*f+lm*l)[[0,2]],OR); lie=[at(.30,-.29),at(.42,-.34),at(.30,.27),man(.42,.13),at(.46,.30),man(.40,-.17)]
    lift_=eio(lin(78.74,79.22,t)); bg=G0+f0*.525; bag0=T(on(bg[0],bg[2]))@RY(y0); giv=sm(81.5,81.9,t)*(1-sm(82.25,82.7,t)); held=_rot(gM); held[:3,3]=xfp(gM,(0,.46,.385+.05*giv)); BM=held.copy() if lift_>=1 else T(bag0[:3,3]*(1-lift_)+held[:3,3]*lift_)@RY(lerp(y0,math.atan2(gM[0,2],gM[2,2]),lift_))
    dip=lambda *q:min(1.,sum(math.exp(-((t-c)/.24)**4) for c in q)); up1=sm(77.58,77.86,t)*(1-sm(78.42,78.66,t)) # she bends to every orange, then sits up to see what he does
    stand=dict(IDLE,hL=(.21,.84,.28),hR=(-.21,.84,.28),face='sad'); bow=dip(74.05,74.98,76.78,77.06); low=dict(IDLE,**kneel(gr,1.7,leg=(.42,.185))); low.update(lean=.30+.40*bow-.26*up1,head=(.30-.34*bow-.42*sm(76.15,76.4,t)*(1-sm(76.5,76.7,t))-.40*up1,.22*sm(76.1,76.4,t)*(1-sm(76.5,76.7,t))+.10*up1,0),hL=(.11,.46,.23),hR=(-.11,.46,.23),face='sad' if t<76.4 else 'smile')
    p=mixp(dict(stand,face='happy') if t>78.6 else stand,low,kn)
    if t>ga: p=mixp(dict(stand,face='happy'),walkp(stride('gran',gd),.25,.09,.15,.02,.05,face='happy'),gm)
    if 0<kn: onknees(gr,gM,p,kn)
    p['lean']=p.get('lean',0.)+.28*giv
    if giv>0: p['head']=(.16*giv,-.05*giv,0)
    slot=lambda i,h=0.:xfp(BM,SLOTS[i]+np.array([0,h,0])); reach_=lambda c,y:palmto(gr,c,face_(y)+.35*dn,dn,OR); side=lambda x:xfp(BM,(x*.206,.25,.0)); bd=xfd(BM,(0,.35,1.)); GIVE=on(6.47,Z+.22,.75)
    take=lambda a,i,g='cup':(a,a+.10,reach_(lie[i],y0),f0+.35*dn,dn,g,.05); drop=lambda a,i:(a,a+.10,reach_(slot(i,.115),y0),f0+.35*dn,dn,'cup',.10); rest=lambda a,b:(a,b,None,None,None,'relax',.04)
    stops(gr,gM,p,'R',t,[rest(0,73.62),take(74.0,0),drop(74.62,0),rest(75.1,76.42),take(76.72,1),drop(77.14,1),rest(77.52,78.30),(78.62,81.28,side(-1),bd,xfd(BM,(1.,0,0)),'lay',.03),(81.55,81.64,palmto(gr,slot(3),bd-1.1*up_,-up_,OR),bd-1.1*up_,dn,'cup',.14),(81.94,82.10,palmto(gr,GIVE,(1.,-.1,.1),dn,OR),(1.,-.1,.1),dn,'cup',.09),(82.62,999.,side(-1),bd,xfd(BM,(1.,0,0)),'lay',.10)])
    stops(gr,gM,p,'L',t,[rest(0,74.55),take(74.92,2),drop(75.5,2),rest(76.0,76.72),take(77.02,4),drop(77.44,4),rest(77.80,78.30),(78.60,81.35,side(1),bd,xfd(BM,(-1.,0,0)),'lay',.03),(81.48,81.50,xfp(BM,(.250,-.03,-.02)),xfd(BM,(-.3,-.2,1.)),xfd(BM,(-1.,.8,0)),'lay',.0),(81.64,82.35,xfp(BM,(.10,-.024,-.02)),xfd(BM,(-.75,0,.65)),up_,'lay',.0),(82.50,82.52,xfp(BM,(.250,-.03,-.02)),xfd(BM,(-.3,-.2,1.)),xfd(BM,(-1.,.8,0)),'lay',.0),(82.70,999.,side(1),bd,xfd(BM,(-1.,0,0)),'lay',.0)])
    if t>78.32: q_=sm(78.32,78.60,t); p['avoid']=(Box(BM@T(0,.18*q_,0),(.18*q_,.18*q_,.125*q_)),)
    gr.draw(s,gM,p); s.draw(bag(),BM,CL)
    # --- the man: hurries past behind her, slows, turns back, helps
    mn=cast('man'); w1=memo('s8man',lambda:Way([(-4.1,0,Z-.20),(-2.,0,Z-.20),(-.7,0,Z-.22),(.9,0,Z-.68),(2.,0,Z-.74),(3.12,0,Z-.66)])); w2=memo('s8man2',lambda:Way([(3.12,0,Z-.66),(3.06,0,Z-.20),Mm0])); u1,u2=lin(71.6,75.6,t),lin(76.38,77.18,t); d1,d2=w1.L*cruise(u1,.10),w2.L*cruise(u2,.2); md=d1+d2; mm=min(sm(0,.16,t-71.6),sm(0,.16,75.6-t)) if t<76 else min(sm(0,.16,t-76.38),sm(0,.16,77.18-t))
    mp=w1.at(d1) if t<76.2 else w2.at(d2); look=sm(75.0,75.45,t)*(1-sm(75.8,76.2,t)); km=sm(77.12,77.60,t)*(1-sm(78.62,79.08,t)); my=lerp(lerp(lerp(w1.yaw(d1),-.30,eio(lin(75.75,76.35,t))),ym,sm(76.85,77.3,t)),math.pi/2-.3,sm(79.0,79.4,t)); mM=T(mp[0],fy(mp[0],mp[2]),mp[2])@RY(my)
    fc='open' if t<75.6 else 'wow' if t<76.25 else 'happy' if t>79. else 'smile'; rs=dict(IDLE,face=fc,head=(-.02,-.95*look,0)); mbow=sm(77.5,77.78,t)*(1-.60*sm(77.90,78.12,t))*(1-sm(78.30,78.55,t)); lw=dict(IDLE,**kneel(mn,1.7)); lw.update(lean=.12+.56*mbow,head=(.10-.40*mbow,-.05,0),face=fc,hL=(.13,.56,.24),hR=(-.13,.56,.24)); w=walkp(stride('man',md),.27,.10,.45,.028,.07,face=fc); w['head']=(-.03,-1.0*look,0); p=mixp(mixp(rs,lw,km),w,mm)
    mt=lambda c:palmto(mn,c,fm+.35*dn,dn,OR); mtake=lambda a,i:(a,a+.10,mt(lie[i]),fm+.35*dn,dn,'cup',.05); mdrop=lambda a,i:(a,a+.12,mt(slot(i,.115)),fm+.35*dn,dn,'cup',.20)
    if 0<km: onknees(mn,mM,p,km)
    stops(mn,mM,p,'L',t,[rest(0,77.42),mtake(77.80,3),mdrop(78.30,3),(78.52,78.53,mt(slot(3,.20))+.12*(-fm),fm+.2*dn,dn,'relax',.0),rest(78.80,999.)]); stops(mn,mM,p,'R',t,[rest(0,77.42),mtake(77.78,5),mdrop(78.22,5),(78.46,78.47,mt(slot(5,.20))+.12*(-fm),fm+.2*dn,dn,'relax',.0),rest(78.74,999.)])
    if t>79.9: wv=sm(80.25,80.65,t); a=.32*math.sin(t*8.5)*wv; p.update(head=(-.05*wv,.1*wv,0)); f_=mM[:3,2]; l_=mM[:3,0]; stops(mn,mM,p,'L',t,[rest(0,80.2),(80.65,999.,xfp(mM,(.36+.05*math.sin(t*8.5),1.27,.17)),up_+l_*a,f_,'open',.0)])
    mn.draw(s,mM,p); mh=chest(mn,.95,.30); ks=sm(75.3,76.1,t); glow(mh,ks*(1-.55*sm(79.0,79.6,t)))
    # every orange: rolls out, waits, is taken in a hand, falls into the bag. Number 3 is the one she gives away
    pick=[(gr,'R',74.05,74.70),(gr,'R',76.77,77.22),(gr,'L',74.97,75.58),(mn,'L',77.85,78.38),(gr,'L',77.07,77.52),(mn,'R',77.83,78.30)]
    for i,(who,sd,ta,tb) in enumerate(pick):
        tl=RZ([.7,-.9,.5,-.6,1.,-.3][i])@RX([.5,.2,-.6,.4,-.3,.6][i])   # the stalk never lies underneath
        if t<ta: a=t-72.05-.03*i; k=eout(clamp(a/1.1),2); o0=bag0[:3,3]+nrm((lie[i]-bag0[:3,3])*[1,0,1])*.20; o0[1]=lie[i][1]; q=T(o0*(1-k)+lie[i]*k+np.array([0,abs(math.sin(min(a*5,math.pi*2)))*.07*math.exp(-a*2.6),0]))@RZ((lie[i][0]-o0[0])*(1-k)*19)@tl
        elif t<tb: q=T(inhand(who,sd,OR))@tl
        else: k=ein(lin(tb,tb+.13,t),2); q=T(slot(i,.115)*(1-k)+slot(i)*k)@tl
        if i==3 and t>81.6: continue
        s.draw(orange(),q@S(OR/.062),POL)
    # the light that stops him
    if t<76.15: a=lin(72.5,75.3,t); q=mp+np.array([.80+.16*math.sin(t*2.1),1.52-mp[1]+.16*math.sin(t*3.3),.30]); b=eio(lin(75.35,76.0,t)); q=q*(1-b)+mh*b+np.array([0,0,.2])*math.sin(math.pi*b); fo=1-sm(75.85,76.15,t); orb(s,q,.62*fo+1e-4,.020,.001,3.,lit=.3)
    gh=chest(gr,.86,.26); hop(mh,gh,78.9,79.35)
    glow(gh,sm(79.3,79.5,t)*(1-.5*sm(82.0,82.6,t)))
    # --- the boy on the step: gets the orange, runs, catches a box. He stays .3 m behind the kerb, which is higher than the paving and would hide his shoes
    bo=cast('boy'); wB=Walk([(82.62,6.82),(83.84,9.90),(99,9.90)]); bx,bd,bf,bm=wB.at(t); on_=1-sm(82.24,82.56,t); ch=sm(81.75,82.0,t); st_=memo('step',lambda:rbox(1.1,.26,.55,.04,'#a89aa8',True,n=3)); fs=fy(6.89,Z-.22); s.draw(st_,T(6.89,fs,Z-.22),STONE,static=True); hopb=.10*max(0,math.sin(math.pi*lin(82.24,82.6,t))); edge=Z-.22+.275; zs=edge-perch(bo); o_=.40*sm(7.1,9.0,bx); bz=lerp(Z+.24,zs,on_)+min(o_,.03+.15*(1-math.exp(-max(0,o_-.03)/.15))); bg_=fy(bx,Z); bM=T(bx,bg_+hopb,bz)@RY(lerp(math.pi/2-.1,-.12*sm(81.45,81.85,t),on_)); bfc='sad' if t<81.8 else 'happy'
    seat=dict(IDLE,**sit(bo,fs+.26-bg_,edge-zs,(.10+.05*math.sin(t*2.),.10-.05*math.sin(t*2.)))); tn=sm(81.45,81.85,t); seat.update(lean=.16*(1-ch)+.08*sm(81.60,81.92,t)*(1-sm(82.14,82.46,t)),twist=-.05*tn,sway=.05*ch,head=(lerp(.40,-.12,ch),-.45*tn-.10*ch,.05*math.sin(t*8)*ch),face=bfc,hL=(.10,.70,.24),hR=(-.10,.70,.24)); run=walkp(stride('boy',bd,.30),.30,.14,.55,.05,.12,flex=1.5,face='happy'); p=mixp(mixp(dict(IDLE,face=bfc),seat,on_),run,bm); ct=sm(83.70,83.95,t)
    bf_=lambda v:xfd(bM,v); lap=xfp(bM,(0,.50,.29)); box2=_rot(bM); box2[:3,3]=lap; hold_=(83.95,999.)
    if t<82.62: stops(bo,bM,p,'R',t,[rest(0,81.42),(81.86,82.10,palmto(bo,GIVE,(-.75,.1,.45),up_,OR),(-.75,.1,.45),up_,'cup',.0),(82.34,999.,xfp(bM,(-.10,.50,.27)),bf_((.35,.25,.9)),bf_((.15,1.,-.1)),'cup',.04)])
    else: c=math.cos(TAU*stride('boy',bd,.30))*bm*(1-ct); stops(bo,bM,p,'R',t,[(0,83.62,xfp(bM,(-.17,.50+.05*c,.24+.05*c)),bf_((.25,.25,.95)),bf_((.10,1.,-.1)),'cup',.0),(*hold_,lap+bf_((-.105,0,0))*.105-up_*.014-bM[:3,2]*.085,bf_((.12,.08,1.)),up_,'lay',.0)]); stops(bo,bM,p,'L',t,[rest(0,83.55),(*hold_,lap+bf_((.105,0,0))*.105-up_*.014-bM[:3,2]*.085,bf_((-.12,.08,1.)),up_,'lay',.0)])
    if ct>0: p['head']=tuple(np.asarray(p['head'],float)*(1-ct)+np.array([-.22,0,0])*ct); p['avoid']=(Box(box2@T(0,.111,0),(.168,.111,.137)),) if t>83.95 else ()
    bo.draw(s,bM,p)
    if t>81.6: # from her hand to his, and at last on top of the box
        a=inhand(gr,'R',OR); b=inhand(bo,'R',OR); g2=sm(82.02,82.10,t); q=a*(1-g2)+b*g2; k3=sm(83.80,84.10,t); q=q*(1-k3)+(lap+up_*(.222+OR))*k3+up_*.16*math.sin(math.pi*k3); s.draw(orange(),T(q)@S(OR/.062),POL)
    bhp=chest(bo,.62,.26); hop(gh,bhp,81.9,82.25)
    glow(bhp,sm(82.2,82.4,t)*(1-.5*sm(84.4,84.9,t)))
    # --- mom and her tower of boxes: the top one falls into the boy's arms, the next one she gives to the old man
    fb=fy(14.7,Z-.2); ol=cast('oldman'); edge=Z-.28+.20; OMP=np.array([14.55,fb,edge-perch(ol)*.95]); yo=-.86; far=1.03; mo=cast('mom'); wO=Walk([(81.0,8.3),(83.55,10.45),(84.70,10.45),(85.95,OMP[0]+far*math.sin(yo)),(99,OMP[0]+far*math.sin(yo))]); ox,od,of,om=wO.at(t); oz=lerp(Z,OMP[2]+far*math.cos(yo),sm(11.2,13.7,ox)); wb=.05*math.sin(t*5.2)*(1-sm(83.9,84.2,t)); turnm=sm(83.9,84.2,t)*(1-sm(84.5,84.8,t)); ft=sm(85.65,86.02,t); oM=T(ox,fy(ox,oz),oz)@RY(lerp(math.pi/2-.10-.85*turnm,yo+math.pi,ft)); mf_='wow' if 83.35<t<84.0 else 'happy' if t>84. else 'open'
    p=mixp(dict(IDLE,head=(.10*turnm+.12*ft,-.35*turnm,wb)),walkp(stride('mom',od,.22),.22,.08,.1,.02,-.03,head=(-.05,0,wb)),om); p.update(face=mf_,sway=wb*.5); BS=.78; Bx=[]
    for k in range(3): q=_rot(oM)@RY(.10*(k-1))@RX(-wb*.25); q[:3,3]=xfp(oM,(wb*.4*(k+1),.70+.223*k,.385)); Bx.append(q)
    for sd,x in (('L',1),('R',-1)): p['w'+sd]=xfp(Bx[0],(x*.105,-.020,-.095)); p['d'+sd]=xfd(Bx[0],(-x*.15,.06,1.)); p['n'+sd]=up_; p['g'+sd]='lay'; p['c'+sd]=.03
    p['avoid']=(Box(Bx[0]@T(0,.22,0),(.172,.22,.140)),); mo.draw(s,oM,p)
    if t>83.42: k=lin(83.42,83.93,t); ff=k*k*(3-2*k)*.5+k*.5; b0=Bx[2][:3,3].copy(); q=_rot(oM)@RX(1.0*math.sin(k*math.pi)); e1=sm(.5,1.,k); q=T(b0*(1-ff)**2+2*ff*(1-ff)*(b0+np.array([.02,.20,.92]))+lap*ff*ff)@RY(lerp(math.atan2(oM[0,2],oM[2,2]),math.atan2(bM[0,2],bM[2,2]),e1))@RX(1.0*math.sin(k*math.pi)); Bx[2]=q if k<1 else box2
    # --- the old man on the bench, alone until she comes: both hands take the box and set it on his knees
    s.draw(bench(),T(14.75,fb,Z-.28),POL,static=True); hp_=sm(86.15,86.5,t); tn=sm(85.45,85.95,t); yw=lerp(-.05,-.30,tn); lM=T(OMP)@RY(yw); sw=.10*math.sin(t*2.1); p=dict(IDLE,**sit(ol,.51,perch(ol),(.12+sw*.5,.12-sw*.5))); tk=eio(lin(86.22,86.72,t)); rc=sm(85.85,86.12,t)*(1-tk); p.update(twist=(yo-yw)*tn,lean=.12*(1-hp_)*(1-rc)+.32*rc,head=(.34*(1-sm(85.5,86.,t))+.05,-.15*sm(85.4,85.7,t)*(1-sm(85.9,86.1,t)),0),face='sad' if t<86.1 else 'happy')
    b1=Bx[1].copy(); a1=lerp(yw,yo,.35)+math.pi; lp=T(xfp(lM,(-.03,.700,.345)))@RY(a1); a0=math.atan2(b1[0,2],b1[2,2]); a1=a0+((a1-a0+math.pi)%TAU-math.pi)
    if tk>0: Bx[1]=T(b1[:3,3]*(1-tk)+lp[:3,3]*tk+up_*.12*math.sin(math.pi*tk))@RY(lerp(a0,a1,tk))
    kf=xfd(lM,(0,-.12,1.)); tf=face_(yw+p['twist'])
    for sd,x in (('L',-1),('R',1)): stops(ol,lM,p,sd,t,[(0,85.72,xfp(lM@S(ol.k),(-x*.105,.755,.245)),kf,-up_,'lay',.0),(86.10,999.,xfp(Bx[1],(x*.198,.10,-.02)),tf+.1*up_,xfd(Bx[1],(-x,0,0)),'lay',.06)])
    if t>85.70: q_=sm(85.70,86.02,t); p['avoid']=(Box(Bx[1]@T(0,.111*q_,0),(.168*q_,.111*q_,.137*q_)),)
    ol.draw(s,lM,p)
    for k,c in enumerate(('#c89a68','#d8b078','#b88a5a')): s.draw(box_(c),Bx[k]@S(BS),CL)
    oh=chest(mo,.95,.26); hop(bhp,oh,84.15,84.5)
    glow(oh,sm(84.45,84.65,t)*(1-.4*sm(86.4,86.8,t))); oh2=chest(ol,.92,.26); hop(oh,oh2,86.2,86.55)
    glow(oh2,sm(86.5,86.7,t))
    for q,k in GL: orb(s,q,.36*k*(1+.25*pulse(t,.25,2)),.015,.0008,1.8,lit=.35)
    s.parts.append(dust(t,130,((cx-5,.1,-2.5),(cx+5,3.2,2.2)),41,(1.6,.95,.5),.007))
    s.ly=lambda L,t:(L.line(20,t,960,965,70,out=75.4),L.line(21,t,960,965,70,out=78.75),L.line(22,t,960,965,70,out=81.6),L.line(23,t,960,965,70,out=87.0)); return s
from people import _rot

# ================================================================ preserved: the record through time (87.1 - 94.2)
GOLDM=RM.MATS['gold']
def bookc(c='#7a2f3a'): return memo(('bkc',c),lambda:merge([rbox(.26,.014,.34,.005,c).xf(T(0,.0,0)),rbox(.245,.05,.325,.004,'#f4e6c8').xf(T(.004,.030,0)),rbox(.26,.014,.34,.005,c).xf(T(0,.060,0)),rbox(.016,.066,.34,.006,col(c)*.8).xf(T(-.128,.030,0)),rbox(.10,.004,.012,.001,'#e8c05a').xf(T(.0,.069,-.05)),rbox(.14,.004,.012,.001,'#e8c05a').xf(T(.0,.069,-.02))]))
def longago(): return sky('longago',lambda d:grad(d,[(-.2,'#1c2858',.5),(.1,'#2c448c',.6),(.5,'#142058',.6),(1,'#0a1030',.6)]))
def flicker(t,s=0.): return .96+.022*math.sin(t*3.1+s)+.016*math.sin(t*5.3+s*2)
def scribe_(s,t,M,pen,x):
    """the record keeper bends over the plates: the pen sits between thumb and first finger, its tip on the line; x 0..1 = how far along the line"""
    P=cast('scribe'); q=sm(88.2,89.0,t); Mr=T(-.02+.085*sm(87.4,90.4,t),.03,-.580)@RY(.02-.12*sm(87.4,90.4,t)); f=nrm((.56,-.28,.78)); n=nrm((.46,-.87,-.18)); o,ax=FG.PEN; o,L=o*1.12,.040
    p=dict(lean=.17,head=(.12+.02*math.sin(t*1.4),.16-.12*(x-.5),0),face='smile',avoid=(Box(T(.10,.802,-.03),(.80,.034,.304)),Box(M@T(0,.054,0),(.155,.056,.185))),gR='write',cR=.028,dR=f,nR=n,pR=(-1.,.10,-.35),cL=.034,mL=1.3,wL=xfp(M,(.140+.050*q,.151,-.045)),dL=(-.62+.30*q,-.10,.78),nL=(-.10-.10*q,-1.,-.05),pL=(1.,-.25,-.1)); w=pen+np.array([-.08,.09,-.04])
    for _ in range(5): P.parts(Mr,dict(p,wR=w)); H=P.handM['R']; w=P.hands['R']+pen-xfp(H,o+ax*L)   # from where the palm really is, or a palm that is kept off the page sinks through it
    P.draw(s,Mr,dict(p,wR=w)); H=P.handM['R']; a=xfp(H,o+ax*L); d=nrm(xfp(H,o-ax*.15)-a); s.draw(memo('stylus',lambda:tube([(0,0,0),(0,.05,0),(0,.155,0),(0,.168,0),(0,.185,0)],[.0018,.0042,.0050,.0085,.0060],9,'#c8ccd8')),align_y(a,a+d,1.),GOLDM); s.parts.append(part(a,np.array([9,5.,1.8])*.62,.007))
@shot(87.12,90.55,8)
def s9a(t):
    u=(t-87.12)/3.43; e=TN.nice(Env(keytype=1,keypos=(.62,1.42,.22),shc=(.0,.8,-.3),keycol=np.array([1.,.60,.29])*1.20*flicker(t),cone0=.2,cone1=-.3,keyfov=140,soft=.02,sky=(.040,.046,.092),gnd=(.045,.030,.022),rimcol=(.17,.21,.44),aoc=(0,.8,-.3),aor=2.6,skyA=longago()),.45); e.light((-1.06,1.62,-1.30),np.array([.34,.48,1.])*.85,.12,.010,3.4); cam=Cam((.62-.75*u,1.50+.02*u,1.35+.62*u),(-.02-.16*u,.95+.10*u,-.16),34+4*u,focus=1.55+.60*u,ap=.026); s=Shot(cam,e,exposure=1.25,bloom=.45,vig=.55); RM.put(s,memo('scr3',RM.scriberoom),inst(I4),0.); s.parts.append(stars(t,700,5,60,lo=-.1,a=.8))
    M=T(.0,.842,-.115)@RY(.08); s.draw(RM.plates(),M,GOLDM); RZ_=lambda r:.135-.027*r; lf=T(.56,.835,-.06); s.draw(RM.oillamp(),lf@RY(2.2),CL); fl=xfp(lf@RY(2.2),(.098,.062,0)); flame_(s,fl,t,.9,.022); e.light(fl+np.array([0,.05,.05]),WARM*.30*flicker(t),.06,.003,3.)
    n=7; k=lin(87.3,90.2,t)*n; row=min(int(k),n-1); fx=k-row; ret=.34; back=row>0 and fx<ret; rw_=RZ_(row) if not back else lerp(RZ_(row-1),RZ_(row),sm(0,ret,fx)); ink=fx if row==0 else max(0.,(fx-ret)/(1-ret)); fp_=1-sm(0,ret,fx) if back else ink; pen=xfp(M,(-.11+.22*fp_,.1115,rw_)); pen[1]+=.004*abs(math.sin(t*14))+(.022*math.sin(math.pi*lin(0,ret,fx)) if back else 0)
    for r in range(n): 
        w=1. if r<row else ink if r==row else 0.; 
        if w>.02: a=xfp(M,(-.11,.1102,RZ_(r))); b=xfp(M,(-.11+.22*w,.1102,RZ_(r))); m=int(26*w)+1; q=np.linspace(0,1,m)[:,None]; P=a*(1-q)+b*q; P=P+np.c_[0*q,0*q,.006*np.sin(np.arange(m)*2.4+r)[:,None]]; g=.25+.9*np.exp(-((w-q[:,0])*9)**2)*(r==row); s.parts.append(parts(P,np.outer(g,(3.,1.6,.5)),.0034))
    scribe_(s,t,M,pen,fp_)
    s.parts.append(dust(t,90,((-1.5,.3,-1.2),(1.5,2.2,1.2)),51,(1.2,.75,.35),.0045)); s.ly=lambda L,t:L.line(24,t,960,960,70,out=90.45); return s
def palms(yaw,d,n):
    """both hands alike: where the fingers point and the palms face, seen from the left hand of someone who faces yaw"""
    o={}
    for sd,x in (('L',1),('R',-1)): o['d'+sd]=xfd(RY(yaw),(x*d[0],d[1],d[2])); o['n'+sd]=xfd(RY(yaw),(x*n[0],n[1],n[2]))
    return o
def flame_(s,p,t,k=1.,sz=.03):
    from sc_c import flame
    flame(s,p,t,k,sz)
RW=RM.RW
def pates():
    """the pioneer family: mother, small boy, girl"""
    return dict(pio=Person(skin=1,hair='bun',hairc='#6a4028',style='dress',top='#6f86a8',trim='#4a5f80',legs='#4a3a3a',shoe='#3a2a24',apron='#f2e8d4',k=.95),kid2=Person(skin=0,hair='short',hairc='#b87a3a',style='shirt',top='#b8604a',legs='#5a4a3a',shoe='#4a3022',k=.62,hs=1.26),sis=Person(skin=1,hair='braids',hairc='#8a4a24',style='dress',top='#6f8f6a',trim='#4f6f52',legs='#efe4d0',shoe='#3a2a24',apron='#f4ead6',k=.74,hs=1.18,look=dict(lash=3,freckles=8,blush=.7,nose=(.085,.072,.088),eyec='#5a7a50')))
@shot(90.55,94.20,lambda t:24 if 91.4<t<93.9 else 8)   # more while it slides from room to room
def s9b(t):
    way=lambda t:float(spline(t,[(90.5,.05),(91.7,.12),(92.45,RW),(92.95,RW+.03),(93.72,2*RW+.02),(94.2,2*RW+.10)])); cx=way(t); v=(way(t+.01)-way(t-.01))/.02; cam=Cam((cx,1.18,4.35),(cx,1.02,-.5),40,focus=4.6,ap=.028*math.exp(-v*v))   # no lens blur while it slides, or the stars draw little squiggles
    e=TN.nice(Env(keydir=nrm((.22,.62,.9)),keycol=(.42,.36,.38),sky=(.085,.080,.125),gnd=(.055,.042,.04),rimcol=(.24,.22,.32),shc=(cx,1.2,-.5),shr=3.4,skyA=sky('dark',lambda d:0*d+.004)),.5); s=Shot(cam,e,exposure=1.15,bloom=.45,vig=.5); RM.put(s,memo('cabinet',RM.cabinet),inst(I4),0.); fk=flicker(t)
    for p,c,r_ in (((-1.12,2.22,-.74),WARM*1.15*fk,3.6),((1.12,2.22,-.74),WARM*1.15*flicker(t,1),3.6),((2*RW+.74,.62,-.62),WARM*1.45*flicker(t,2),4.2),((2*RW-.9,2.1,.2),WARM*.5,4.)): e.light(p,c,.15,.002,r_)
    for x in(-1.12,1.12): flame_(s,np.array([x,2.10,-.90]),t+x,1.,.062)
    # handing on
    k=eio(lin(90.82,91.50,t)); q=np.array([-.115,.90,.03])*(1-k)+np.array([.085,.85,.03])*k+np.array([0,.045*math.sin(k*math.pi),0]); X=T(q)@RY(.10)@S(.80); s.draw(RM.plates(),X,GOLDM); up_=np.array([0,1.,0])
    for n,x,dk,le in (('scribe',-1,1-k,.10),('heir',1,k,.12)): # both hands under his side of it. The old man lets go only when the young one holds it
        P=cast(n); go=sm(.62,1.,k) if x<0 else 1-sm(0,.40,k); pM=T(x*(.52 if x<0 else .50),0,-.02)@RY(-x*(math.pi/2-.16)); f=pM[:3,2]; p=dict(lean=le*(1-go*.5),head=(.16-.06*k if x<0 else .10+.12*k,0,0),face='smile'); y0=xfp(X,(0,-.003,0))[1]
        for sd,sx in (('L',1),('R',-1)): w=xfp(X,(x*.115,-.028,sx*x*.115)); w=w+go*(np.array([x*.12,-.06,0])); p['w'+sd]=w; p['d'+sd]=nrm(f+pM[:3,0]*(-sx*.25)); p['n'+sd]=up_; p['g'+sd]='book'; p['c'+sd]=.03
        P.draw(s,pM,p)
    orb(s,q+np.array([0,.165,.06]),.40,.013,.001,2.4,lit=.4)
    # kept in the hill
    gl=sm(91.9,92.5,t); p1=np.array([RW,.70,-.86]); s.draw(RM.plates(),T(p1)@S(1.15),GOLDM); lid=eio(lin(92.55,93.0,t)); s.draw(memo('lid',lambda:rbox(1.04,.08,.76,.02,'#b4a6a6')),T(RW+.75*(1-lid),1.0+.10*math.sin(lid*math.pi)+.12*(1-lid),-.86)@RZ(-.22*(1-lid)),STONE); e.light(p1+np.array([0,.28,.25]),GOLD*(1.5*gl)*(1-.35*lid),.1,.006,2.4); s.parts.append(dust(t,60,((RW-.5,.7,-1.),(RW+.5,2.2,-.2)),52,np.array([3.2,1.9,.7])*gl,.006))
    # the cabin
    RM.hearth(s,(2*RW+.74,.17,-1.13),t)
    cb=2*RW; fam=memo('pioneers',pates); pio,kid,sis=fam['pio'],fam['kid2'],fam['sis']; lg=(.42,.185); ed=perch(pio,lg); pM=T(cb-.62,0,-.72)@RY(.30)@T(0,0,.245-ed); rk=.03*math.sin(t*1.6); bp=pM@T(0,.80,.305)@RX(-.62+rk*.5); p=sit(pio,.249,ed,(.05,.05),leg=lg); p.update(lean=.05+rk*.4,head=(.26,.05+.12*math.sin(t*.9),0),face='smile')
    for sd,x in (('L',1),('R',-1)): p['w'+sd]=xfp(bp,(x*.192,-.022,-.035)); p['d'+sd]=xfd(bp,(-x*.90,0,.42)); p['n'+sd]=xfd(bp,(0,1,0)); p['g'+sd]='book'
    pio.draw(s,pM,p); s.draw(memo('book',_bkopen),bp@RY(math.pi)@S(.85),RM.PAPER)
    def onrug(P,x,z,y,**k): p=sit(P,.018,1.,leg=lg if P.style=='dress' else None); w=.05*math.sin(t*1.5+x); p.update(tL=p['tL']+w,tR=p['tR']-w); p.update(k); P.draw(s,T(x,0,z)@RY(y),p)
    hy=.53+.086; onrug(kid,cb+.12,-.12,-.75,head=(-.22,.1,.06*math.sin(t*2)),lean=-.06,face='wow',hL=(.13,hy+.058,.19),hR=(-.13,hy+.058,.19),gL='lay',gR='lay',cL=.03,cR=.03,**palms(-.75,(-.15,0,1),(0,-1,0)))
    onrug(sis,cb-1.22,-.05,.95,head=(-.14,.1,0),lean=.03,face='smile',hL=(.036,.640,.262),hR=(-.040,.625,.225),gL='lay',gR='lay',cL=.03,cR=.02,**palms(.95,(-.90,-.12,.25),(.1,-.25,-1))); orb(s,xfp(bp,(.02,.17,.10)),.38,.013,.001,2.4,lit=.30)
    s.ly=lambda L,t:(L.line(25,t,960,985,74,out=91.68,shade=1.7),L.line(26,t,960,985,70,out=94.15,shade=1.7)); return s
def _bkopen():
    from sc_b import bookm
    return bookm()
# ================================================================ how much we can remember: the pop-up book (94.2 - 101.35)
BOOK=T(.42,.533,-1.56)@S(.5)         # the big book on her window seat, below the window that looks at Tree Hill
@shot(94.20,101.38,lambda t:40 if t>99.84 else 24 if t>99.6 else 8)   # more on the dive into the book, or the bright paper edges show as rows of lines
def s10(t):
    k=eio(lin(94.5,97.4,t)); z2=eio(lin(99.2,101.38,t)); B=BOOK; mix=lambda a,b,q: np.asarray(a,float)*(1-q)+np.asarray(b,float)*q
    eye=mix(mix((-.02,1.14,.74),(.12,.86,.20),k),xfp(B,(.44,.28,.70)),z2); tg=mix(mix((.10,.93,-1.70),(.14,.972,-1.70),k),xfp(B,(.45,.20,-.04)),z2); cam=Cam(eye,tg,lerp(lerp(42,43,k),36,z2),focus=float(np.linalg.norm(eye-xfp(B,(lerp(0,.44,z2),.25,lerp(-.05,-.04,z2))))),ap=lerp(lerp(.014,.010,k),.009,z2))
    gl=sm(94.6,95.6,t); nt=sm(100.1,101.38,t); e=room_env(t,1.,keypos=(.95,2.35,.60),shc=(.28,.62,-1.6),keycol=np.array([1.,.80,.60])*4.2*(1-nt)+np.array([.42,.58,1.])*3.0*nt,cone0=.93,cone1=.70,keyfov=66,soft=.16,shn=2048,rimcol=(.30,.32,.55),aoc=(.3,.6,-1.6),aor=1.4); TN.nice(e,.45); s=Shot(cam,e,exposure=1.15,bloom=.40,vig=.45,knee=1.15); put_room(s,t); outside(s,t,True); sprout(s,1.,t,T(POT[0],POT[1]+.105,POT[2])@S(.72))
    # the cover swings open to the left
    op=eio(lin(94.24,94.78,t)); s.draw(memo('leafR',lambda:RM.bookleaf(1)),B,RM.PAPER); s.draw(memo('leafL',lambda:merge([RM.bookleaf(-1),RM.bookcover2()])),B@T(0,.052*(1-op),0)@RZ(-math.pi*(1-op)*.985),RM.PAPER); bp=beatpos(t)
    for i,(m,x,y,z,t0,kd) in enumerate(memo('popups',RM.popups)):
        q=eback(lin(t0-.06,t0+.30,t),2.0); y+=RM.PAGE
        if t<t0-.06: s.draw(m,S(1e-6),RM.PAPER); continue
        if kd=='hang': dy=1.0*(1-min(q,1.15)); a=.09*math.sin(t*1.7+x*5); M=T(x,y+.55+dy,z)@RZ(a)@T(0,-.55,0); s.lines.append(np.array([[*xfp(B@M,(0,.06,0)),*xfp(B@T(x,y+.55+dy,z),(0,1.1,0)),.16,.14,.12,.16,.14,.12,.002,.7]],f4))
        elif kd in('wave','wave2'): sg=1 if kd=='wave' else -1; M=T(x+.035*sg*math.sin(bp*math.pi/2),y+.012*math.sin(bp*math.pi+(0 if sg>0 else 2)),z)@RX(-math.pi/2*(1-q))
        elif kd=='ship': M=T(x,y-.03+.022*math.sin(bp*math.pi/2+.6),z)@RZ(.10*math.sin(bp*math.pi/2))@RX(-math.pi/2*(1-q))
        elif kd=='sails': M=T(x,RM.PAGE,z-.025)@RX(math.pi/2*(1-q))@T(0,y-RM.PAGE,.025)@RZ(-t*1.1)
        else: M=T(x,RM.PAGE,z)@RZ(.03*math.sin(bp*math.pi+i)*(z>.1))@RX((1 if z<-.35 else -1)*math.pi/2*(1-q))@T(0,y-RM.PAGE,0)
        s.draw(m,B@M,RM.PAPER)
    # she sits beside it and looks on
    g=cast('girl'); br=.012*math.sin(t*1.7); yw=.62; p=sit(g,0.,1.); w_=.05*math.sin(t*1.7); p.update(tL=p['tL']+w_,tR=p['tR']-w_,lean=.10+br,twist=.12,head=(.20-.10*sm(95.,96.4,t)+.03*math.sin(t*1.3),.42+.10*math.sin(t*.8),.05*math.sin(t*1.1)),face='happy' if t>97.8 else 'wow' if t>94.9 else 'open')
    # hands folded in her lap before the book opens. They fly up to her chest when it does, one laid over the other in wonder, and clap softly for joy: palms turned to each other, so that no shadow of one hand lies on the other
    up=sm(94.36,94.80,t); c0,c1=beat_t(211),beat_t(214); cl=sm(c0-.48,c0,t)*(1-sm(c1,c1+.6,t)); M=T(-.47,.53,-1.53)@RY(yw)
    together(g,M,p,lerp(.655,.875-.055*sm(95.6,97.0,t),up),lerp(.285,.300,up),.050*(.5-.5*math.cos(beatpos(t)*TAU))*(c0<t<c1),'R',tilt=lerp(1.1,lerp(.90,.20,cl),up),roll=lerp(.35,lerp(.50,.90,cl),up),turn=lerp(.75,.50,up)); g.draw(s,M,p)
    e.light(xfp(B,(-.1,.70,.25)),GOLD*.20*gl*(1-.8*nt),.10,.003,1.6); s.parts.append(dust(t,170,(tuple(xfp(B,(-1.,.05,-.45))),tuple(xfp(B,(1.,1.5,.6)))),53,np.array([2.8,1.8,.7])*gl,.0030)); s.ly=lambda L,t:(L.line(27,t,960,985,72,out=97.82,shade=2.1),L.line(28,t,960,985,72,out=100.9,shade=2.1)); return s
