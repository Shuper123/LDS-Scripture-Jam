from film import *
from stage import hug,clear,clasp,cling,upto,Way,Steps,rod
from sc_a import _xfi,put_trees,put_village,eback_v,scaled,flowers5,sprout,night_sky,_nightland,CURV,_hill
import town as TN
# ================================================================ the great tree
def gtree(): return memo('gt',lambda:Tree(seed=3,leaves=44000,lights=2600))
GS=2.75
def put_gtree(s,t,g=1.,M=None,gold=.3,n=44000,size=.135,em=.05,lk=1.,pal=('#2f8f6a','#4fb487','#8fdcae'),wind=1.,lg=.05):
    tr=gtree(); M=T(0,-.1,0)@S(GS) if M is None else M; s.draw(tr.mesh,M,gmat(WOOD,g=g,gw=.05,nscale=3.,rim=.5),static=True); L=tr.leaves(g,size,pal=pal,gold=gold,n=n); s.draw(LEAFQ,_xfi(L,M),gmat(LEAFM,em=em,wamp=.06*wind))
    gp=memo(('gp',round(float(M[0,0]),3),round(float(M[0,3]),2),round(float(M[2,3]),2),round(float(M[1,3]),2)),lambda:tr.gp@M[:3,:3].T+M[:3,3]); k=np.clip((g-tr.gb)/.05,0,1)*(.55+.45*np.sin(t*2.2+tr.gr*40))*lk; s.parts.append(parts(gp,np.outer(k*(.6+1.6*tr.gr),(5.2,3.0,1.0)),lg*(.7+.8*tr.gr))); return tr
def meadow():
    r=rnd(61); n=5200; a=r.uniform(0,TAU,n); q=1.2+44*r.rand(n)**.62; x,z=q*np.cos(a),q*np.sin(a); G=insts(np.c_[x,_hill(x,z)-.02,z],r.uniform(1.3,2.6,n),r.uniform(0,6,n),np.c_[r.uniform(.75,1.1,n),r.uniform(.85,1.1,n),r.uniform(.8,1.1,n)],r.rand(n)); m=2200; a=r.uniform(0,TAU,m); q2=2+40*r.rand(m)**.7; x,z=q2*np.cos(a),q2*np.sin(a); F=insts(np.c_[x,_hill(x,z)-.02,z],r.uniform(1.6,3.0,m),r.uniform(0,6,m),1.,r.rand(m)); return G,q,F,q2,r.randint(0,5,m)
def put_meadow(s,rad=99.,static=True,curv=0.,fl=1.,gh=.30):
    G,q,F,q2,kd=memo('meadow',meadow); gp=memo(('gpatch2',gh),lambda:grass_patch(40,3,gh,('#2a7a5a','#6fc08a'),.5,.030)); k=eback_v((rad-q)/2.2); k2=eback_v((rad-q2-.8)/2.2); full=rad>60
    s.draw(gp,G if full else scaled(G,np.maximum(k,1e-9)),gmat(GRASSM,curv=curv),static=full)
    for j,m in enumerate(flowers5()): I=memo(('mf',j),lambda:F[kd==j]); s.draw(m,I if full else scaled(I,np.maximum(k2[kd==j],1e-9)),gmat(GRASSM,wamp=.06,trans=.8,curv=curv,tint=(fl,fl,fl)),static=full)
def night_env(t,gl=1.,**k):
    e=Env(keydir=nrm((-.45,.70,.55)),keycol=(.34,.40,.78),sky=(.060,.078,.175),gnd=(.03,.028,.045),rimcol=(.30,.36,.70),shc=(0,5,4),shr=26,shn=2048,soft=.03,fogd=.0045,fogcol=(.055,.07,.16),fogsun=(.09,.11,.2),skyA=night_sky(),aon=768,curvx=0,curvz=0); 
    if gl>0: e.light((0,10.5,0),np.array([1.,.60,.24])*30*gl,2.6,.0065,60.); e.light((0,3.2,3.6),np.array([1.,.58,.25])*5*gl,1.2,.0015,26.)
    e.__dict__.update(k); return e
def put_land(s,em=1.1,trees=True,vill=True):
    land,H_,P_=memo('nland',_nightland); s.draw(land,I4,gmat(GROUND,curv=CURV,nscale=.5),static=True)
    if vill: put_village(s,H_,em)
    if trees: put_trees(s,P_)
def word3(w,size,depth=.5,c='#ffcf7a',side='#a85226',em=.22): return memo(('w3',w,size,depth,c,side,em),lambda:(lambda m,W_:(m[0][0],W_))(*text_mesh(w,HERO,size,depth,c,side,em,.01,sem=.02)))
def slam(t,s,d=.24,o=2.2): return eback(lin(s-.07,s-.07+d,t),o)
def ringwave(s,t,t0,c=(0,.15,0),v=26.,life=1.5,col_=(6,3.6,1.3),n=260,w=.16,h=.5,P=None):
    a=t-t0
    if not 0<a<life: return
    th=np.arange(n)/n*TAU; r=.9+v*eout(a/life,2)*1.; k=(1-a/life)**1.3*sm(.05,.26,a); x,z=c[0]+np.cos(th)*r,c[2]+np.sin(th)*r; s.parts.append(parts(np.c_[x,(TN.H(x,z) if P is None else P.h(x,z))+c[1]+.1*np.sin(th*19+t*9),z],np.array(col_)*k,w*(1+a*2)))
# ---------------------------------------------------------------- 43.46 the young tree becomes the great tree
def hillgrass(s,t,rad=99.,n=5200,fl=1500,R=43.,**k):
    """grass and flowers over the whole of Tree Hill, up to the distance rad from the tree"""
    TN.grass(s,TN.place('tree'),(0.,0.),R,n,61,h=1.5,flowers=fl,grow=None if rad>60 else (lambda q:np.maximum(eback_v((rad-q)/2.6),1e-5)),key='hill',**k)
@shot(bar(23),45.42,28)   # the whirl: with fewer moments the lit windows show as combs
def s6a(t):
    P=TN.place('tree'); u=(t-bar(23))/(45.42-bar(23)); k=eio(lin(-.10,1.02,u))**1.25; sc=lerp(TN.YOUNG,TN.GS*.94,k)*(1+.05*math.sin(u*math.pi)); a=.5+4.6*u; top=6.04*sc; hh=lerp(1.5,28.,k); R=lerp(13.,27.,k**.8); cam=Cam(np.array([math.cos(a)*R,hh,math.sin(a)*R]),(0,lerp(6.4,15.,k),0),lerp(64,60,u),roll=-.16*math.sin(u*3.1),focus=R,ap=.02)
    e=TN.night_env(P,shc=(0,6,0),shr=44); e.light((0,top*.62,0),np.array([1.,.62,.26])*lerp(26,95,k),3.2,.0055,90); s=Shot(cam,e,exposure=1.1,bloom=.46,vig=.42,knee=1.15); TN.draw(s,P,t,[(math.cos(q)*r_,h_,math.sin(q)*r_) for q,r_,h_ in ((.5,13,1),(2,18,10),(3.5,23,20),(5,27,28))],night=1.,tree=None,lamplight=0,hi=30,mid=80); hillgrass(s,t,4.+40*u)
    TN.put_ruin(s,P); TN.put_tree(s,P,t,'green',1.2,1.35,.025,P.M@S(sc),sc,1.2)
    n=420; r=memo('spir',lambda:rnd(23).uniform(0,1,(n,5))); b=((t-43.2)*(.40+.35*r[:,0])+r[:,1])%1; th=r[:,2]*TAU+b*5+t*1.4; rr=(1.2+2.8*r[:,3])*(1+b*1.6)*lerp(.62,1.,k)*1.6; Q=np.c_[np.cos(th)*rr,b*(top*1.15+.5),np.sin(th)*rr]; s.parts.append(parts(Q,np.outer(np.sin(b*math.pi)*(.5+r[:,4]),(5,2.9,1.0))*nearfade(Q,cam.eye,R*.45,R*.80),(.05+.05*r[:,4])*lerp(.7,1.,k))); ringwave(s,t,bar(23),v=36)
    s.parts.append(stars(t,900,3,420,eye=cam.eye,lo=.02)); s.ly=lambda L,t:L.line(12,t,960,930,74,out=45.35); return s
# ---------------------------------------------------------------- 45.42 bring great things to pass
def greatwords(s,li,t,z=13.,k=1.,y0=0.,rows=None,out=None,em=.22,M=I4,c='#ffcf7a'):
    """the great words, each swinging in as it is sung. They overshoot by 7 %: any more and they run into the words beside and above them"""
    W_=LINES[li]['words']; big,sm_=3.75*k,1.75*k; R=rows or [((0,),sm_,6.05*k),((1,2),big,2.85*k),((3,4),sm_,.95*k)]
    for ids,size,y in R:
        ms=[word3(W_[i]['w'].upper(),size,.55*k if size==big else .35*k,c,em=em) for i in ids]; gap=.30*size; tot=sum(w for _,w in ms)+gap*(len(ms)-1); x=-tot/2
        for i,(m,w) in zip(ids,ms):
            q=slam(t,W_[i]['s'],o=1.4); dx=x+w/2; x+=w+gap; f=1. if out is None else 1-ein(lin(out,out+.35,t))
            if q<=.001: s.draw(m,np.zeros((1,16),f4),POL); continue
            s.draw(m,M@T(dx,y0+y+1.3*k*(1-min(q,1)),z)@RX(-.10*(1-min(q,1)))@S(max(q*f,1e-4)),mat(spec=.35,gloss=40,rim=.8,wrap=.35,em=.12+.40*hitd(t,W_[i]['s'],.35),namp=.12,nscale=3))
FLY=(47.45,bar(27)-.03,1.85) # the camera takes off, the cut, how hard it speeds up
def _flight():
    """the way up: over the words, through the leaves without touching a branch, out at the top of the crown and on into the sky"""
    from scipy.interpolate import CubicSpline
    C=np.array([(2.,2.6,58.),(1.5,5.,44.),(-.78,10.5,31.),(-1.56,15.2,21.5),(-2.23,18.62,15.),(-5.9,19.81,4.89),(-2.72,27.62,-2.86),(-1.13,38.55,-8.29),(.14,52.6,-12.16)]); d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1)**.7)]; f=CubicSpline(d,C); q=f(np.linspace(0,d[-1],3000)); a=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; g=CubicSpline(a,q); return g,a[-1]
def fly(q):
    """the way at q metres; past its end it goes straight on"""
    g,L=memo('flight',_flight); q=np.asarray(q,float); return g(np.clip(q,0,L))+np.multiply.outer(np.maximum(q-L,0),nrm(g(L)-g(L-.5)))
def flyat(t): return memo('flight',_flight)[1]*.94*lin(FLY[0],FLY[1],t)**FLY[2]
def flywhen(q): return FLY[0]+(FLY[1]-FLY[0])*(q/(memo('flight',_flight)[1]*.94))**(1/FLY[2])
def around(q,a,r):
    """points at distance r from the way, at the angle a round it"""
    f=fly(q+.3)-fly(q-.3); f/=np.linalg.norm(f,axis=-1,keepdims=True); x=np.cross(f,(1.,0,0)); x/=np.linalg.norm(x,axis=-1,keepdims=True); return fly(q)+(x*np.cos(a)[:,None]+np.cross(f,x)*np.sin(a)[:,None])*np.asarray(r)[:,None]
def upstream(s,t,eye):
    """sparks and loose leaves that stream up out of the crown with the camera"""
    L=memo('flight',_flight)[1]; n=1500; r=memo('upst',lambda:rnd(26).uniform(0,1,(n,5))); q=58+(L+52)*r[:,0]*.62+3.*(t-50); Q=around(q,r[:,1]*TAU+t*.5,1.5+15*r[:,2]**1.3); s.parts.append(parts(Q,np.outer((.35+r[:,3]**2)*sm(48.9,49.8,t),(4.6,2.7,.95))*nearfade(Q,eye,.7,2.4),.035+.055*r[:,4]))
    m=110; r=memo('upleaf',lambda:rnd(27).uniform(0,1,(m,8))); a=t-flywhen(60+6*r[:,0]); k=np.clip(a/.06,0,1); b=np.maximum(a,0); Q=around(66+8*r[:,0]+(26+24*r[:,1])*b,r[:,2]*TAU+(1.5+2*r[:,3])*b,1.3+2.2*r[:,4]+(1+5*r[:,5])*b); g=t*(5+6*r[:,6])+r[:,7]*TAU
    if k.max()>0: s.draw(LEAF,insts(Q,(.26+.20*r[:,3])*np.maximum(k,1e-4),g,np.outer(.8+.6*r[:,5],(.10,.34,.10)),0,up=np.c_[np.sin(g*.7+r[:,2]*9),np.cos(g*.9+r[:,1]*9),np.sin(g*1.1)]),mat(flags=TWO,trans=.7,wrap=.5,em=.03))
def _parted(sc):
    """the leaves of the great tree near the camera's way, apart from the others, so that they can swing aside"""
    from scipy.spatial import cKDTree
    b=TN.neartree(); m=b.leaf; k=8; n=len(m.V)//k; c=m.V[:,:3].reshape(n,k,3).mean(1)*sc; L=memo('flight',_flight)[1]; q=np.linspace(0,L,1600); d,i=cKDTree(fly(q)).query(c,distance_upper_bound=3.2); near=d<3.2; e=np.where(near)[0]; F=m.F.reshape(-1,n,3).transpose(1,0,2).astype(np.int64); sub=lambda j:Mesh(m.V.reshape(n,k,-1)[j].reshape(-1,m.V.shape[1]),(F[j]-j[:,None,None]*k+np.arange(len(j))[:,None,None]*k).reshape(-1,3),m.cen.reshape(n,k,3)[j].reshape(-1,3))
    r=(c[e]-fly(q[i[e]]))/np.maximum(d[e],1e-6)[:,None]; o=sub(e); return sub(np.where(~near)[0]),o,o.V.copy(),q[i[e]],d[e],r/sc
def flown(s,P,t,sc,at,em,wide=1.25):
    """the great tree for a camera that flies through it: the leaves part a moment before it comes"""
    b=TN.neartree(); M=P.M@S(sc); far,m,V,q,d,r=memo(('parted',sc),lambda:_parted(sc)); x=np.clip((at+7.5-q)/6.,0,1); w=x*x*(3-2*x); m.V[:]=V; m.V[:,:3]+=np.repeat(r*((np.sqrt(d*d+wide*wide)-d)*w)[:,None],8,0); m.update(); mt=gmat(TN.MATS['leaf'],g=1.2,gw=.05,wamp=.018,wfreq=1.1,em=em); s.draw(b.wood,M,gmat(TN.MATS['bark'],g=1.2,gw=.05,nscale=3.)); s.draw(far,M,mt); s.draw(m,M,mt)
@shot(45.42,bar(27)-.03,16)
def s6b(t):
    """the great words before the tree. Then the camera takes off: over the words, through the leaves and out into the stars, faster and faster until the cut"""
    P=TN.place('tree'); t0=45.42; u=(t-t0)/(FLY[1]-t0); W_=LINES[13]['words']; sc=TN.GS*(.94+.06*eback(lin(45.40,46.3,t),1.6)); sh=sum(hitd(t,w['s'],.16)*(1.2 if i in(1,2) else .5) for i,w in enumerate(W_)); L=memo('flight',_flight)[1]; go=flyat(t); k=go/L
    eye=fly(go)+(np.array([7.8,-1.2,48.4])-fly(0))*(1-eout(lin(t0,FLY[0]+.5,t),2)); a=nrm(np.array([0,lerp(10.4,12.6,u),0])-eye); b=nrm(fly(go+9.)-eye); w=sm(.10,.50,k); cam=Cam(eye+shake(t,.12*sh*(1-w)),eye+10*nrm(a*(1-w)+b*w),lerp(46,64,sm(.05,.6,k)),roll=-.14*math.sin(math.pi*sm(.08,.72,k))+.9*max(k-.60,0)**1.4,focus=lerp(38,8.,sm(.15,.42,k))+40*sm(.66,.85,k),ap=.05*(1-.6*sm(.1,.4,k)))
    e=TN.night_env(P,shc=(0,8,6),shr=40,keycol=(.62,.56,.72),keydir=nrm((-.45,.55,.85))); TN.treelight(s_:=Shot(cam,e),P,t,lerp(.45,1.0,eout(lin(45.4,46.6,t)))); s=s_; s.post.update(exposure=1.05+.025*pulse(t,.3,2)+.22*ein(lin(50.35,FLY[1],t),2),bloom=.46,vig=.40,contrast=1.05,knee=1.15); upstream(s,t,eye)
    TN.draw(s,P,t,[(8,0,50),(0,4,57),(-3,20,20),(-3,32,-3),tuple(eye)],night=1.,tree=None,lamplight=6,hi=30,mid=85); hillgrass(s,t); TN.put_ruin(s,P); flown(s,P,t,TN.GS,go,.03); b_=TN.neartree(); G=b_.gp*TN.GS; r_=b_.gr; s.parts.append(parts(G,np.outer((1.5+.25*pulse(t,.35,2))*(.30+.9*r_*(.75+.25*np.sin(t*2.3+r_*40))),(2.6,1.5,.52))*nearfade(G,eye,1.2,4.),(.028+.05*r_)*TN.GS/2.75*1.15))
    greatwords(s,13,t,z=20.,k=1.6,y0=float(TN.h1(0,20.))-.1); [ringwave(s,t,w['s'],(0,.15,20),v=26 if i in(1,2) else 16,life=1.1) for i,w in enumerate(W_)]; ringwave(s,t,bar(26),v=60,life=1.8,n=420,w=.22)
    n=700; r=memo('rise',lambda:rnd(24).uniform(0,1,(n,5))); b=((t*.10*(1+r[:,0]))+r[:,1])%1; th=r[:,2]*TAU+t*.12; rr=3+36*r[:,3]; Q=np.c_[np.cos(th)*rr,b*34,np.sin(th)*rr]; s.parts.append(parts(Q,np.outer(np.sin(b*math.pi)*(.4+r[:,4]),(4.2,2.4,.8))*nearfade(Q,eye,1.,4.),.07+.07*r[:,4])); s.parts.append(stars(t,900,3,420,eye=cam.eye,lo=.02)); s.parts.append(stars(t,2600,8,420,eye=cam.eye,lo=.3,a=.75*sm(49.7,50.3,t),s=.7)); s.ly=None; return s
# ================================================================ small acts, two beats each (50.8 - 58.1)
def cyc(c1,c2,key=(1.9,1.55,1.2),sky_=(.36,.36,.46),n=''):
    sl=sky('cyc'+c1,lambda d: grad(d,[(-.3,c2,.72),(0.02,c2,.80),(.45,c1,.75),(1,c1,.5)])); e=Env(keydir=nrm((-.5,.75,.6)),keycol=key,sky=sky_,gnd=tuple(hexc(c2)*.35),rimcol=tuple(hexc(c2)*1.2+.15),shc=(0,.6,0),shr=3.4,soft=.07,fogd=.0,skyA=sl,shn=1024); return e
def cycfloor(s,c): m=memo('cfl',lambda:(lambda q:(q.V.__setitem__((slice(None),slice(3,6)),(0,1,0)),q)[1])(lathe([(16,0),(8,0),(3,0),(0,0)],56))); s.draw(m,I4,mat(tint=c,namp=.10,nscale=3,rim=0,wrap=.2),static=True)
A0=[beat_t(27*4+2*k) for k in range(9)]
INNER_CUTS=[a-.03 for a in A0[1:8]] # cuts inside one scene, for the checks
def heart(c='#e8483f'): 
    a=np.linspace(0,TAU,40,endpoint=False); return extrude([np.c_[16*np.sin(a)**3,13*np.cos(a)-5*np.cos(2*a)-2*np.cos(3*a)-np.cos(4*a)]/17],.28,c,c)
def umbrella(c='#d8483f'):
    P=[cyl(.012,.012,.86,8,'#5a4034')]; a=np.linspace(0,1,8); m=lathe([(0,.30)]+[(.62*math.sin(q*1.35)/math.sin(1.35),.30*math.cos(q*1.35)/1.+0.) for q in a[1:]],48,c); ang=np.arctan2(m.V[:,2],m.V[:,0]); rr=np.hypot(m.V[:,0],m.V[:,2]); m.V[:,1]-=.05*np.abs(np.cos(ang*4))**4*(rr/.62)**2*0+(-.03)*(np.cos(ang*8)*.5+.5)*(rr/.62)**3; sg=(np.floor((ang+math.pi)/TAU*8)%2)[:,None]; m.V[:,6:9]=col(c)*(1-sg)+col('#fff2dc')*sg; P.append(m.xf(T(0,.60,0))); return merge(P)
def bird(c='#4a90d8'): return merge([sphere(1,20,14,c).xf(S(.085,.075,.11)),sphere(.058,18,12,c).xf(T(0,.085,.075)),sphere(.05,14,9,'#fff2dc').xf(T(0,-.02,.045)@S(1.05,1.0,1.15)),rbox(.05,.015,.13,.007,col(c)*.7).xf(T(0,.02,-.14)@RX(.3)),cyl(.016,.002,.04,8,'#f2a03a').xf(T(0,.08,.128)@RX(math.pi/2)),*[sphere(.009,8,6,'#1a1420').xf(T(x*.036,.10,.117)) for x in(-1,1)]])
def wing(c='#3f78b8'): return sphere(1,14,9,c).xf(T(.075,0,-.01)@S(.085,.014,.055))
def can(): return merge([lathe([(0,0),(.085,0),(.09,.01),(.08,.15),(.06,.165),(.055,.16),(0,.15)],22,'#3f8fa8'),tube([(.07,.04,0),(.15,.10,0),(.21,.19,0)],[.018,.013,.013],8,'#3f8fa8'),cyl(.012,.032,.03,12,'#2f7088').xf(T(.205,.18,0)@RZ(-.8)),tube(np.array([[-.075,.03,0],[-.145,.07,0],[-.13,.15,0],[-.05,.155,0]]),.010,7,'#2f7088')])
def bun_(): return merge([sphere(1,18,11,'#d88a3f').xf(S(.12,.062,.075))]+[rbox(.012,.02,.09,.005,'#f2c88a').xf(T(x,.055,0)@RY(.5)) for x in(-.05,0,.05)])
def candle(lit=True): return merge([cyl(.022,.022,.20,14,'#d8c49c'),cyl(.003,.003,.03,6,'#3a2a24').xf(T(0,.20,0)),lathe([(0,0),(.055,.004),(.06,.016),(.024,.02)],18,'#d8a848')])
def flame(s,p,t,k=1.,sz=.035): 
    f=.93+.06*math.sin(t*9+p[0]*9)+.03*math.sin(t*14.3); s.draw(memo('flm',lambda:lathe([(0,0),(.55,.35),(.62,.65),(.40,1.2),(.14,1.75),(0,2.0)],14,cols=['#ffcc66','#ffb040','#ffc860','#ffe2a0','#fff2c8','#fff8e0'],em=1.)),T(p)@RZ(.05*math.sin(t*5))@S(sz*k,sz*k*f,sz*k),mat(flags=UNLIT|NOSH,em=1.1)); s.parts.append(part(np.asarray(p)+np.array([0,sz*.8,0]),np.array([2.2,1.2,.4])*k,sz*2.8))
def ps(s,n,x,z,ry,**p): cast(n).draw(s,T(x,p.pop('y',0.),z)@RY(ry),p)
SPOTS=dict(garden=(43.7,45.8,.764,None),bakery=(-4.15,81.4,math.pi/2,None),square=(2.6,93.4,math.pi/2,None),lane=(-50.3,-.6,-math.pi/2,None),orchard=(87.4,-75.2,2.284,None),steps=(-3.4,14.6,-.23,None),gate=(47+.717*6.3-.697*1.2,41+.697*6.3+.717*1.2,.80,None),dock=(0.,171.6,0.,TN.WATER+.39))
def SPOT(n): return memo(('spot',n),lambda:(lambda x,z,a,y:TN.Place(x,z,a,TN.floor1(x,z) if y is None else y))(*SPOTS[n]))
def there(P,e,cam,t,night=0.,**k):
    """the town as it looks from one of these spots"""
    TN.nice(e,.42,soft=.16,smooth=True); s=Shot(cam,e,**dict(dict(bloom=.34,vig=.36,knee=1.15),**k)); TN.draw(s,P,t,[tuple(cam.eye)],night=night,hi=32,mid=85,lk=1.2*night,em=.02*night,lamplight=8 if night else 0); 
    if night>.5: TN.treelight(s,P,t,night)
    return s
def lawn(s,P,z=-.6,R=7.,n=900,seed=3,fl=60,h=.62,lane=None): TN.grass(s,P,(0,z),R,n,seed,flowers=fl,pw=.55,h=h,lane=lane)
def petals(s,t,c,n=70,R=5.,away=()):
    """drifting petals. away: (x, z, radius) of upright columns they float around, so none goes through a person. Call it after the people are drawn: a petal closes up while it passes in front of a face"""
    r=memo('petl',lambda:rnd(77).uniform(-1,1,(n,6))); y=(r[:,1]*2-t*(.35+.2*r[:,3]))%4.; X=np.c_[c[0]+r[:,0]*R+.3*np.sin(t+r[:,4]*9),y,c[2]+r[:,2]*R]
    for x,z,q in away: d=X[:,[0,2]]-(x,z); l=np.hypot(*d.T)[:,None]+1e-4; X[:,[0,2]]=(x,z)+d*np.sqrt(1+(q/l)**2*np.exp(-(l/q)**2))
    k=np.ones(n); W_=X-s.cam.eye; w=W_@s.cam.F
    for f,q in s.faces: d=f-s.cam.eye; D=float(d@s.cam.F); o=np.clip((np.linalg.norm(W_/np.maximum(w,.02)[:,None]-d/D,axis=1)*D/q-1.15)/.35,0,1); k*=np.where((w>.02)&(w<D),o*o*(3-2*o),1.)
    s.draw(LEAFQ,insts(X,(.075+.03*r[:,5])*np.maximum(k,1e-4),t+r[:,4]*9,(1.,.72,.80),0,up=np.c_[np.sin(t*2+r[:,4]*9),np.cos(t*1.7+r[:,0]*9),np.sin(t*2.3+r[:,1]*9)]),mat(flags=TWO,trans=.8,wrap=.5))
def act_water(u,t,d):
    P=SPOT('garden'); s=there(P,TN.day_env(P,shc=(0,1,0),shr=17),Cam((.05,.60,2.95),(.10,.96,0),43,focus=2.95,ap=.024),t,exposure=.98); TN.grass(s,P,(0,-.6),7.,900,3,flowers=60,pw=.55,lane=lambda x,z:(z<1.5)&(np.hypot(x-.42,z)>.34)&(np.hypot(x+.52,z)>.30),h=.62); k=sm(.0,.35,u); ps(s,'girl',-.52,0,math.pi/2-.35,lean=.22,head=(.28,0,0),face='smile',hL=(.08,.82,.42),hR=(-.10,.78,.38)); h=cast('girl').hands['L']; M=T(h)@RY(-.2)@RZ(-.62*k)@T(.150,-.108,0); s.draw(memo('can',can),M,POL); g=eback(lin(.25,.8,u)); s.draw(memo('bpot',lambda:lathe([(0,0),(.11,0),(.15,.18),(.17,.18),(.17,.22),(.14,.22),(0,.20)],24,'#d8704a')),T(.42,0,.05),CL); sprout(s,.45+.55*g,t,T(.42,.20,.05)@S(1.25),em=.08)
    q=xfp(M,(.215,.19,0)); a=((np.arange(26)/26+t*2.6)%1); s.parts.append(parts(np.c_[q[0]+(.42-q[0])*a+.03*np.sin(np.arange(26)*7),q[1]-(q[1]-.24)*a*a,q[2]+(.05-q[2])*a+.03*np.cos(np.arange(26)*5)],np.array([2.2,3.0,3.6])*k,.010)); orb(s,(.42,.28+.5*g,.05),.35*g+.02,.014,.004,2.); return s
def act_bread(u,t,d):
    P=SPOT('bakery'); s=there(P,TN.morn_env(P,shc=(0,1,-1),shr=9,keydir=P.dir((.80,.72,.34)),keycol=(1.95,1.32,.86)),Cam((0,1.10,3.05),(0,.98,0),39,focus=3.05,ap=.022),t,exposure=.86); k=eio(lin(.08,.60,u)); g=eio(lin(.38,.66,u)); up=.02*math.sin(t*5)*sm(.7,.8,u); L=np.array([lerp(-.115,.035,k),.80+.03*math.sin(k*math.pi)+up,.21])
    ps(s,'mom',-.48,0,math.pi/2-.45,lean=.14+.10*k,head=(.24,0,0),face='smile',wR=L+(-.075,-.085,.055),wL=L+(-.075,-.085,-.065),pL=(.4,-1,-.3),pR=(-.4,-1,-.3))
    q=np.array([.21,.66,.21])*(1-g)+(L+np.array([.085,-.080,0]))*g; ps(s,'boy',.42,0,-math.pi/2+.45,head=(-.22,0,.06*math.sin(t*9)*(u>.6)),lean=.05*g,face='happy' if u>.55 else 'open',wL=q+(0,0,.06),wR=q+(0,0,-.06),pL=(.4,-1,-.3),pR=(-.4,-1,-.3)); s.draw(memo('bun',bun_),T(L),CL); orb(s,L+np.array([0,.23+.015*math.sin(t*5),.02]),.34,.013,.004,2.2,lit=.30); return s
def act_umb(u,t,d):
    P=SPOT('square'); s=there(P,TN.night_env(P,shc=(0,1,-2),shr=16,keycol=(.52,.62,.98),sky=(.20,.24,.40),gnd=(.07,.08,.12),fogd=.010,fogcol=(.16,.20,.33),fogsun=(.18,.22,.36),skygain=1.4),Cam((0,1.15,3.9),(0,1.32,0),42,focus=3.9,ap=.022),t,exposure=1.12,night=.75); k=eback(lin(.05,.5,u),1.1); ps(s,'gran',.37,0,-.25,head=(-.18*k,-.35*k,0),face='smile' if u>.4 else 'sad',hL=(.12,.78,.20),hR=(-.12,.78,.20)); ps(s,'man',lerp(-.95,-.33,eout(lin(0,.45,u))),-.05,.5,head=(.0,.35,0),face='smile',hL=(.19,1.12,.27),dL=(.48,.10,.88),nL=(-.88,0,.48),gL='grip'); h=cast('man').hands['L']; o=.35+.65*k; s.draw(memo('umb',umbrella),T(rod(cast('man'),'L')+np.array([.0,-.10,0]))@RZ(-.10)@S(1.25*o,1.25,1.25*o),mat(flags=TWO,trans=.5,wrap=.3))
    n=170; r=memo('rain',lambda:rnd(3).uniform(0,1,(n,4))); y=3.2-((t*3.6+r[:,1]*3.2)%3.2); x=(r[:,0]-.5)*4.6; z=(r[:,2]-.5)*2.4; cov=(np.hypot(x-h[0],z-h[2])<.78*o)&(y<h[1]+.75); L=np.c_[x,y,z,x-.01,y+.16,z,np.tile(np.array([.55,.7,1.0])*.8,(n,1)),np.tile(np.array([.2,.3,.5])*.5,(n,1)),np.full(n,.006),np.full(n,.7)]; L[cov,6:12]=0
    L[:,6:12]*=np.minimum.reduce([facefree(s,np.c_[x,y+q,z],1.10,1.45) for q in(0,.08,.16)]); s.lines.append(L.astype(f4)); orb(s,(h[0]+.04,h[1]+.50,.14),.45*k,.014,.004,2.5); return s
def act_hug(u,t,d):
    P=SPOT('lane'); s=there(P,TN.eve_env(P,shc=(0,1.5,-4),shr=22),Cam((0,.92,3.55),(0,1.42,0),43,focus=3.55,ap=.024),t,exposure=.95); TN.grass(s,P,(0,-7.),9.,1100,5,flowers=170); k=eio(lin(.0,.45,u)); w=.018*math.sin(t*6)*k
    hug(s,cast('dad'),cast('teen'),0,0,math.pi/2+.88,k,D0=1.45,o=.115,pa=dict(lean=.07*k,sway=w,head=(.16*k,-.42*k,-.04*k),face='closed' if u>.35 else 'smile'),pb=dict(sway=w,head=(-.06*k,.62*k,-.02*k),face='closed' if u>.3 else 'happy'))
    h=eback(lin(.45,.8,u)); s.draw(memo('heart',heart),T(.03,2.0+.03*math.sin(t*4),.0)@RY(.25*math.sin(t*3))@S(max(.12*h,1e-4)),POL); orb(s,(.03,1.30+.48*k,.0),.26*k+1e-3,.012,.004,2.,lit=.5); return s
def act_bird(u,t,d):
    P=SPOT('orchard'); s=there(P,TN.day_env(P,shc=(0,1,-3),shr=15,keycol=(1.75,1.42,1.16),keydir=nrm((-.48,.50,.72)),soft=.08),Cam((.12,.70,2.5),(.14,.90,0),42,focus=2.5,ap=.024),t,exposure=.98); TN.grass(s,P,(0,-3.),9.,1500,6,flowers=330,h=.8,lane=lambda x,z:np.hypot(x+.32,z)>.42); dip=.022*hitd(u,.60,.10); ps(s,'boy',-.32,0,.85,lean=-.05,head=(-.10,.12,.06),face='wow' if u<.55 else 'happy',wL=(.05,.70-dip,.20),dL=(.85,.10,.35),nL=(0,1.,0),gL='open',cL=.02); petals(s,t,(0,2,-3),away=((-.32,0,.42),(.10,.18,.26))); hd=cast('boy').hands['L']; k=eout(lin(0,.60,u),2.2); b=np.array([.9,1.6,-.4])*(1-k)+(hd+np.array([.030,.060*CAST['boy']['k']+.056,0]))*k; fl=math.sin(t*46)*(1-sm(.5,.62,u)); M=T(b)@RY(-.80)@RX(-.1)@S(.84); s.draw(memo('bird',bird),M,CL)
    for sd in(-1,1): s.draw(memo(('wing',sd),lambda:mirx(wing(),sd)),M@T(sd*.045,.03,0)@RZ(sd*(.15+1.0*fl-.5*sm(.5,.62,u))),gmat(CL,flags=TWO))
    orb(s,b+np.array([0,.26,0]),.35,.012,.004,2.); return s
def act_up(u,t,d):
    P=SPOT('steps'); s=there(P,TN.morn_env(P,shc=(0,2,-6),shr=24,keycol=(1.65,1.05,.86),sky=(.26,.25,.46)),Cam((.22,1.02,3.7),(.22,1.32,0),43,focus=3.65,ap=.022),t,exposure=.98); TN.grass(s,P,(0,-3.),10.,1300,7,flowers=190,h=.8,lane=lambda x,z:(z<1.7)&~((x>-.45)&(x<2.2)&(np.abs(z)<1.1))); st=memo('ledge',lambda:rbox(1.7,.36,1.5,.07,'#a9a0b2',True,n=3).xf(T(1.00,0,0))); TN.put(s,{'block':st},inst(I4)); k=eio(lin(.10,.66,u)); Hh=.36
    gx=lerp(-.08,.35,eio(lin(.30,.95,k))); gy=Hh*eout(lin(0,.62,k),2)+.12*math.sin(math.pi*lin(.0,1.,k)); mx=lerp(.62,.95,eio(lin(.0,.85,k))); H=np.array([lerp(.21,.655,eio(lin(.15,1.,k))),lerp(.91,1.15,eout(k,1.6))+.04*math.sin(math.pi*k),.17])
    p=walkp(-(mx-.62)/(4*.15),.15,.05,0.,0.,0.); p.update(lean=.40*(1-.80*eout(k,1.8)),hip=-.02-.05*(1-k),head=(.12-.14*k,.15,0),face='smile'); q=dict(y=gy,lean=.10*(1-k),head=(-.24+.08*k,0,0),face='happy' if u>.4 else 'open',tL=.5*math.sin(math.pi*k),tR=.7*math.sin(math.pi*k)); clasp(cast('man'),p,'L',cast('girl'),q,'R',H,(-.86,-.40,.15),(.86,.46,-.10),(-.35,.92,.1))
    cast('man').draw(s,T(mx,Hh,0)@RY(-math.pi/2+.40),p); ps(s,'girl',gx,.06,math.pi/2-.35,**q); orb(s,H+np.array([.02,-.17,.09]),.34,.013,.004,2.5,lit=.22); return s
def act_note(u,t,d):
    P=SPOT('gate'); s=there(P,TN.day_env(P,shc=(0,1,-2),shr=9),Cam((-.05,1.10,3.2),(0,1.05,0),40,focus=3.2,ap=.022),t,exposure=.96); lawn(s,P,-.4,7.,1100,8,150,.55,lambda x,z:(z<1.9)&(np.hypot(np.abs(x)-.5,z)>.34)); TN.yardgrass(s,P,.55); k=eio(lin(.05,.5,u)); g=eio(lin(.25,.55,u)); N=np.array([lerp(-.14,.10,k),.80+.05*k,.24])
    def verge(x,z): w=np.c_[x,0*x,z,0*x+1]@P.W.T; q=TN.doordist(w[:,0],w[:,2]); return (q>.14)&(q<.85)&(np.hypot(x+.5,z-.06)>.21)&(np.hypot(x-.5,z-.04)>.34)
    TN.grass(s,P,(-.25,.35),1.15,110,33,rd=-9,pw=.5,h=.38,lane=verge)   # short grass round her shoes: the edge of the lane beside them drew a dark line on the lawn
    ps(s,'girl',-.50,.05,math.pi/2-.40,lean=.10+.06*k,head=(-.16,0,0),face='smile',wL=N*(1-g)+np.array([-.16,.78,.16])*g+(-.085*(1-g),-.03,-.02),wR=N*(1-g)+np.array([-.16,.78,.28])*g+(-.085*(1-g),-.045,.045*(1-g)))
    ps(s,'oldman',.50,0,-math.pi/2+.42,lean=.10,head=(.22,.05,.05),face='happy' if u>.5 else 'open',wL=np.array([.22,.80,.30])*(1-g)+(N+np.array([.118,-.03,.040]))*g,wR=np.array([.24,.80,.06])*(1-g)+(N+np.array([.110,-.035,-.045]))*g)
    nt=memo('note',lambda:merge([rbox(.22,.155,.012,.004,'#fff6e4'),extrude([np.array([(-.11,.078),(.11,.078),(0,-.01)])],.016,'#f0dcc0','#d8c0a0')])); M=T(N)@RY(.10)@RX(-.20); s.draw(nt,M,CL); s.draw(memo('heart',heart),M@T(0,.0,.012)@S(.032),POL)
    h=eback(lin(.5,.85,u)); s.draw(memo('heart',heart),T(-.09,1.26+.16*u,.22)@RY(.4*math.sin(t*3))@S(max(.075*h,1e-4)),POL); orb(s,N+np.array([-.01,.22,.04]),.30,.012,.004,2.,lit=.35); return s
def act_candle(u,t,d):
    P=SPOT('dock'); s=there(P,TN.night_env(P,shc=(0,.8,-1),shr=6,hasrefl=1,refl=.5),Cam((0,.92,2.75),(0,.98,0),38,focus=2.75,ap=.026),t,exposure=1.25,bloom=.5,vig=.45,night=1.); e=s.env; k=eio(lin(.02,.42,u))*(1-.9*eio(lin(.62,.95,u))); l2=sm(.42,.56,u); p2=np.array([.070,.640,.28]); r1=-.62*k; tip=lambda r:np.array([-.225*math.sin(r),.225*math.cos(r),0]); p1=np.array([-.11,.60,.30])*(1-k)+(p2+np.array([0,.225,0])-tip(r1)+np.array([-.012,.012,0]))*k
    M1=T(p1)@RZ(r1); up=M1[:3,1]; d1=nrm(M1[:3,0]*.93+np.array([0,0,.30])); d2=np.array([-.952,0,.307]); under=lambda p,n,d,k: p-(np.asarray(n)+d)*.030*k; ps(s,'teen',-.47,0,math.pi/2-.55,head=(.22,0,0),lean=.10,face='smile',wL=under(p1,up,d1,cast('teen').k),nL=up,dL=d1,gL='open',cL=.02); ps(s,'boy',.45,0,-math.pi/2+.55,head=(.04,0,0),face='wow' if u<.5 else 'happy',wR=under(p2,(0,1.,0),d2,cast('boy').k),nR=(0,1.,0),dR=d2,gR='open',cR=.02); cd=memo('cdl',candle); s.draw(cd,M1,CL); s.draw(cd,T(p2),CL); f1=xfp(M1,(0,.225,0)); f2=p2+np.array([0,.225,0]); flame(s,f1,t); e.light(f1+np.array([0,.05,.12]),WARM*.26,.06,.006,3.)
    if l2>.01: flame(s,f2,t,l2*(1+.25*hitd(u,.5,.12))); e.light(f2+np.array([0,.05,.12]),WARM*.26*l2,.06,.006,3.)
    return s
ACTS=[act_water,act_bread,act_umb,act_hug,act_bird,act_up,act_note,act_candle]
@shot(bar(27)-.03,bar(31)-.28,lambda t:28 if A0[5]+.08<t<A0[5]+.50 else 10)   # more while the girl is pulled up onto the stone
def s6c(t):
    i=int(clamp(np.searchsorted(A0,FT[0]+.03,side='right')-1,0,7)); a=A0[i]-.03; d=(A0[i+1]-A0[i]); u=(t-a)/d; s=ACTS[i](u,t,d); z=1-.035*u; s.cam=Cam(s.cam.tgt+(s.cam.eye-s.cam.tgt)*(1.04*z),s.cam.tgt,s.cam.fov,focus=s.cam.focus*1.04*z,ap=s.cam.ap); s.post['exposure']*=1+.05*hitd(t,a,.2)
    s.ly=lambda L,t:(L.line(14,t,960,960,74,out=52.62,shade=2.1),L.line(15,t,960,960,74,out=57.2,font='Film Italic',shade=2.1)); return s

# ================================================================ lights over the village (57.8 - 61.5), the storm breaks (61.5 - 65.3)
VF=23.
MAINST=lambda:memo('mainst',lambda:TN.Place(0.,42.,math.pi,TN.LOW)) # at the top of Main Street, looking down it to the lake
def lead(t): q=(t-57.78)*VF/27.; return np.array([2.3*math.sin(1.15*q+.2),3.35+.6*math.sin(2.1*q),-8-27.*q])
@shot(bar(31)-.28,61.50,20)
def s6d(t):
    """the light leaves the hill and flies down Main Street to the lake; every window and lamp comes on as it goes by"""
    P=MAINST(); L=lead(t); L2=lead(t+.32); L3=lead(t-.34); eye=L3+np.array([0,2.0,0.]); dx=(L2-L3)[0]; cam=Cam(eye+shake(t,.02),L2+np.array([0,-.9,-2.]),58,roll=-.05*dx,focus=10,ap=.02)
    e=TN.night_env(P,shc=tuple(L+np.array([0,-2,-14])),shr=34); e.light(L,GOLD*4.6,.8,.0022,24); e.light(lead(t-.15),GOLD*2.4,.8,.0008,16); s=Shot(cam,e,exposure=1.05,bloom=.42,vig=.5)
    def when(x,z): tp=57.78+(z-42-8)/VF+.05+np.maximum(np.abs(x)-9,0)/55.; i=np.clip(np.searchsorted(BEATS,tp-.12),0,len(BEATS)-1); return np.where(np.abs(x)<10,BEATS[i],tp)
    def on(x,z): u=np.clip((t-when(x,z))/.30,0,1); return u*u*(3-2*u)
    TN.draw(s,P,t,[(0,4,-8-7*k) for k in range(15)],night=1.,lit=.02,litf=lambda x,z:on(x,z)*(.30+.16*np.exp(-np.clip(t-when(x,z),0,9)/.35)),lampf=lambda x,z:.12+.88*on(x,z-3),tree=None,lamplight=10,hi=30.,mid=80.)
    n=420; r=memo('swarm',lambda:rnd(72).uniform(0,1,(n,6))); lag=r[:,0]**1.6*.75; q=np.array([lead(t-l) for l in lag]); w=.4+2.6*lag; Q=q+np.c_[np.sin(t*3*(.5+r[:,1])+r[:,2]*9),np.cos(t*2.7*(.5+r[:,3])+r[:,4]*9)*.6,np.sin(t*2.2+r[:,5]*9)]*w[:,None]*.9; s.parts.append(parts(Q,np.outer((1-.75*lag)*(.5+r[:,1]),(7,4.,1.4))*nearfade(Q,cam.eye,1.2,3.5),.045+.06*r[:,3])); orb(s,L,1.1,.12,.004,10.,lit=0.); s.parts.append(stars(t,900,3,420,eye=cam.eye,lo=.10)); s.ly=lambda L_,t:L_.line(16,t,960,930,76,out=61.4,shade=2.0); return s
TB=bar(34)
FARM=lambda:memo('farm',lambda:TN.Place(-80.,0.,-math.pi/2)) # in the fields west of the hill, looking east: the tree stands in the middle, dawn breaks behind it
def _wall():
    r=rnd(81); n=190; x=r.uniform(-95,95,n); y=r.uniform(-4,58,n); z=-78-.10*y+r.uniform(-12,9,n)-.002*x*x; c=np.array([0,3.,26.]); return (np.c_[x,y,z]-c)*2.3+c,r.uniform(8.5,16,n)*2.3,r.uniform(0,6,n),r.randint(0,3,n),r.rand(n)
@shot(61.50,65.30,lambda t:16 if TB-.05<t<TB+.5 else 8)   # more while the clouds part
def s6e(t):
    a=t-TB; p_=FARM(); br=eout(lin(0,1.5,a),2.2); P,sc,yw,kd,h=memo('stormw',_wall); u=(t-61.5)/3.8; cam=Cam(np.array([0.,3.2+.6*u,26-5.5*u])+shake(t,.035*hitd(t,TB,.5)+.004),(0,17+3*u,-60),54,focus=60,ap=0.); fl=.30*sm(61.55,62.0,t)*(1-sm(62.0,62.9,t))
    e=TN.night_env(p_,shc=(0,0,-60),shr=80,fogd=.0016); e.sky=tuple(np.array([.045,.056,.125])*(1+2*fl)+np.array([.14,.115,.12])*br); e.keydir=nrm(p_.dir(TN.MOON)*(1-br)+p_.dir((.93,.34,.30))*br); e.keycol=tuple(np.array([.20,.24,.5])*(1+4*fl)*(1-br)+np.array([2.1,1.25,.74])*br); c=np.array([0,48.,-204.]); glow=sm(62.2,TB,t); fb=sm(TB-.10,TB+.28,t)*math.exp(-max(t-TB-.28,0)/.55); e.light(c,GOLD*(60*glow**2+130*fb+70*br)*4.2,14.,.0020+.0035*br+.006*fb,340.); e.skyB=sky('break',lambda d: grad(d,[(-.2,'#4a4460',.5),(0,'#ffb878',.85),(.10,'#e8809a',.62),(.28,'#7a62b0',.50),(.6,'#2a3f86',.46),(1,'#12205a',.5)])+cosdir(d,(0,.16,-1))**14*hexc('#ffc070')*.8); e.skymix=.92*br
    s=Shot(cam,e,exposure=1.1+.10*hitd(t,TB,.3),bloom=.55,vig=.5,rays=.55*br*(1-.4*lin(.6,1.6,a)),rx=.5,ry=.40,rthr=.7); TN.draw(s,p_,t,[(0,3,26),(0,3,20)],night=1-.75*br,lk=.9*(1-.5*br),tree='green',hi=30.,mid=110.); TN.backs(s,p_,(0,0,-30),lerp(.035,.26,1-.75*br),95.); hillgrass_(s,p_,cam); ct=memo('billows',lambda:[billow(i) for i in range(3)])
    d=P-c; dn=np.linalg.norm(d,axis=1)/2.3; up=np.maximum(d[:,1],0); H=345*br+90*max(a-.45,0); far=np.hypot(np.hypot(d[:,0],up),H)/(np.hypot(d[:,0],up)+1e-3); Q=c+np.c_[d[:,0]*far,np.where(d[:,1]>0,up*far,d[:,1]),d[:,2]]+np.array([0,0,1.])*(5.5*(t-61.5))*(1-br)+np.c_[np.sin(t*.6+h*9),np.cos(t*.5+h*7),0*h]*1.8; gl=np.clip(glow*1.2-dn/52,0,1)**1.5+br*.8; tint=np.outer(1-gl,hexc('#454c78')*(1.3+1.2*fl))+np.outer(gl,np.array([1.5,.85,.38])*(1-br)+np.array([2.4,1.70,1.36])*br)
    for q in range(3): i=kd==q; s.draw(ct[q],insts(Q[i],sc[i]*(1-.15*br),yw[i],tint[i]),mat(flags=NOSH,rim=.08+.35*br,wrap=.25+.3*br,aok=.35))
    n=900; r=memo('charge',lambda:rnd(82).uniform(0,1,(n,6))); st=61.35+r[:,0]*2.1; b=np.clip((t-st)/(1.15+.3*r[:,1]),0,1); S0=np.c_[(r[:,2]-.5)*46,1+r[:,3]*15,34+r[:,4]*10]; tg=c+np.c_[(r[:,2]-.5)*78,(r[:,3]-.5)*55,0*b]; pp=S0*(1-b)[:,None]+tg*b[:,None]+np.c_[0*b,np.sin(b*math.pi)*9,0*b]; s.parts.append(parts(pp,np.outer(np.clip(b/.12,0,1)*np.clip((1-b)/.10,0,1)*(.5+r[:,5]),(7,4,1.4))*nearfade(pp,cam.eye,6.,16.),(.10+.10*r[:,5])*(1+1.3*b)))
    if a>0: m=700; r2=memo('burst',lambda:rnd(83).normal(0,1,(m,4))); v=r2[:,:3]/np.linalg.norm(r2[:,:3],axis=1,keepdims=True)*(18+26*np.abs(r2[:,3:4]))*2.3; s.parts.append(parts(c+v*eout(a/2.4,2)+np.array([0,-6*a*a,0]),np.full((m,1),max(0,1-a/2.2)**1.2)*np.array([8,4.6,1.6]),.50))
    s.parts.append(stars(t,900,3,420,eye=cam.eye,lo=.05,a=.2+.9*br)); s.ly=lambda L_,t:L_.line(17,t,960,930,80,out=65.15); return s
def hillgrass_(s,P,cam): TN.grass(s,P,(cam.eye[0],14.),26.,1500,5,flowers=260,pw=.55,h=1.15)
# ================================================================ home at last (65.3 - 72.55)
WOODS=lambda:memo('woods',lambda:TN.Place(71.68,67.26,.80))    # on the path through Pine Wood: the girl's home is ahead, the hill with the tree behind it
DOORWAY=lambda:memo('doorway',lambda:TN.Place(49.42,44.25,.80)) # at the front door
def drifts(s,P,road,z0,z1,seed=3):
    """banks of soft snow shovelled up along both sides of the path"""
    def mk():
        O=[]
        for sd in (-1,1):
            z=np.linspace(z0,z1,int(abs(z0-z1)/.13)); d=np.linspace(0,1,17); Z,D=np.meshgrid(z,d,indexing='ij'); n=fbm(Z*.55+7*sd,D*1.4,0*Z,4); m=fbm(Z*1.9+3*sd,D*3,0*Z+4,3); wd=1.5+.9*(fbm(Z*.31,0*Z+sd*5,0*Z,3)-.5); X=road(Z)+sd*(.86+.30*(n-.5)+D*wd); h=np.sin(np.pi*np.clip(D,0,1)**.62)**1.15*(.30+.46*(n-.35))+.05*(m-.5); q=Mesh(vtx(np.stack([X,P.h(X,Z)-.05+np.maximum(h,0)*1.0,Z],-1).reshape(-1,3),(0,1,0),(.80,.87,1.02)),grid_faces(len(z),17)); TN._renorm(q); f=q.V[:,4]<0; q.V[f,3:6]*=-1; O.append(q)
        return merge(O)
    s.draw(memo(('drift',P.key,z0,z1),mk),I4,gmat(TN.MATS['snow'],nbump=.25,nscale=3.,namp=.12),static=True)
def snowfall(s,t,n=420,box=((-9,-1,-12),(9,7,6)),o=(0,0,0),c=(.9,1.0,1.3)):
    r=memo(('snw',n),lambda:rnd(91).uniform(0,1,(n,5))); lo,hi=np.array(box[0],float),np.array(box[1],float); L=hi-lo; q=r[:,:3]*L; q[:,1]=(q[:,1]-t*(.55+.5*r[:,3]))%L[1]; q[:,0]=(q[:,0]+.35*np.sin(t*.9+r[:,4]*9)+t*.12-o[0])%L[0]; q[:,2]=(q[:,2]-o[2])%L[2]; s.parts.append(parts(q+lo+np.array([o[0],0,o[2]]),np.outer(.5+.6*r[:,4],c),.010+.012*r[:,3]))
def snow_env(t,**k): e=Env(keydir=nrm((-.5,.6,.35)),keycol=(.22,.28,.58),sky=(.055,.072,.165),gnd=(.05,.06,.11),rimcol=(.25,.32,.65),skyA=night_sky(),shc=(0,1,-6),shr=13,shn=1536,fogd=.020,fogcol=(.045,.06,.14),fogsun=(.07,.09,.17)); e.__dict__.update(k); return e
def put_home(s,P,em,dopen,t,near=False):
    """the girl's home in the snow with its door open by dopen; returns the middle of the doorway"""
    M=P.M@T(TN.HOME[0],TN.h1(*TN.HOME[:2])-.05,TN.HOME[1])@RY(TN.HOME[2]); TN.put_home3(s,P,em,open_=dopen,t=t,snow=True,near=near)
    if dopen>0: s.draw(memo('hall',_hall),M,mat(em=.85*dopen+.01,wrap=.6,rim=.1),static=False)
    return xfp(M,(-1.31,1.02,2.66))
def _hall():
    """what is seen through the open door: a papered wall with a picture, a lamp on a small table, a rug, coats on their hooks"""
    x,L_=-1.31,-2.76; W='#e8b878'; P=[rbox(2.9,2.6,.05,.01,W,True).xf(T(x,.02,.10)),rbox(2.9,.60,.08,.01,'#8a5a3a',True).xf(T(x,.02,.13)),rbox(.04,2.6,2.2,.01,W,True).xf(T(L_,.02,1.2)),rbox(.07,.60,2.2,.01,'#8a5a3a',True).xf(T(L_+.02,.02,1.2)),rbox(1.9,.02,1.5,.01,'#b8483a').xf(T(x-.35,.035,1.35)),rbox(1.6,.024,1.2,.01,'#e8c078').xf(T(x-.35,.037,1.35)),rbox(1.3,.028,.9,.01,'#b8483a').xf(T(x-.35,.038,1.35))]
    P+=[rbox(.40,.05,.80,.015,'#7a4a30').xf(T(L_+.26,.74,.92)),*[rbox(.05,.74,.05,.01,'#7a4a30',True).xf(T(L_+.26+a*.15,0,.92+b*.34)) for a in(-1,1) for b in(-1,1)],lathe([(0,0),(.07,0),(.05,.05),(.03,.14),(0,.15)],16,'#3f8f94').xf(T(L_+.26,.765,.72)),lathe([(.16,0),(.10,.17),(0,.17)],18,'#ffe2a0').xf(T(L_+.26,.90,.72)),lathe([(0,0),(.05,0),(.065,.09),(.04,.13),(0,.12)],14,'#d8584a').xf(T(L_+.26,.765,1.12)),*[sphere(.05,10,7,q).xf(T(L_+.26+u,.765+.20+v,1.12+w)) for u,v,w,q in((0,.03,0,'#ffd25e'),(.05,0,.04,'#ff9ab0'),(-.03,.01,.06,'#fff0f4'),(.01,.02,-.06,'#ff9ab0'))]]
    P+=[rbox(.03,.60,.48,.01,'#7a4a30').xf(T(L_+.035,1.62,1.05)),rbox(.034,.52,.40,.005,'#a8d0c8').xf(T(L_+.037,1.62,1.05)),sphere(.12,14,9,'#4f9f6a').xf(T(L_+.054,1.70,1.05)@S(.12,1,1.1)),rbox(.036,.16,.035,.004,'#7a4a30').xf(T(L_+.039,1.52,1.05)),rbox(.04,.09,1.0,.01,'#7a4a30').xf(T(x,1.72,.16)@RY(math.pi/2))]+[rbox(.26,.62,.10,.05,q,True).xf(T(x-.34+.34*j,1.08,.22)) for j,q in enumerate(('#c8483f','#3f6f94','#e0a53a'))] # a small table with a lamp and flowers, a picture of the tree, coats on their hooks
    return merge(P)
def _porch(q):
    """height of what one walks on in front of the door of her home, q in front of its middle: the rug in the hall, the stone step, the low slab under the snow, the ground"""
    return .024*(1-sm(-.62,-.50,q))+.094*sm(-.24,-.15,q)*(1-sm(.42,.52,q))+.029*sm(.42,.52,q)*(1-sm(.93,1.03,q))
def case_(): return memo('case',lambda:merge([rbox(.16,.30,.42,.03,'#8a5a38'),rbox(.165,.31,.03,.008,'#5a3820').xf(T(0,0,.12)),rbox(.165,.31,.03,.008,'#5a3820').xf(T(0,0,-.12)),tube([(0,.15,-.06),(0,.20,-.05),(0,.20,.05),(0,.15,.06)],.010,6,'#5a3820')]))
def lampjar(): return merge([lathe([(0,0),(.075,0),(.085,.02),(.085,.17),(.065,.20),(.07,.215),(0,.215)],16,'#ffc878',em=.9)])
@shot(65.30,bar(37)-.05,14)   # soft moon shadows on the snow need more moments
def s7a(t):
    P=WOODS(); _pathx=TN.roadline(P,'pine'); _snowh=lambda x,z:P.h(np.array([float(x)]),np.array([float(z)]))[0]; u=t-65.3; spd=1.02; zo=-.5-spd*u; px=float(_pathx(zo)); y0=float(_snowh(px,zo)); cam=Cam((px-1.25,y0+1.36+.05*u,zo+3.75),(px*.35+.10,y0+1.62,zo-9.),40,focus=3.9,ap=.030); e=TN.night_env(P,shc=(px,.8,zo-2),shr=14,soft=.2,smooth=True,keycol=(.30,.37,.74),fogd=.0032,fogstart=14.,fogcol=(.065,.085,.205)); s=Shot(cam,e,exposure=1.18,bloom=.55,vig=.55)
    TN.draw(s,P,t,[(px,1.3,1.-3*k) for k in range(4)],night=1.,lit=.30,snow=True,lk=1.1,home=False,hi=30.,mid=80.,lamplight=2); TN.treelight(s,P,t,1.); drifts(s,P,_pathx,6.,-34.); hd=put_home(s,P,.34,0,t); e.light(hd+np.array([2.0,1.2,.5]),GOLD*2.2,.2,.0025,14)
    st=.23; ph=spd*u/(4*st*CAST['oldman']['k']); dirx=float(_pathx(zo-.4)-_pathx(zo+.4))/-.8; cast('oldman').draw(s,T(px,y0+.02,zo)@RY(math.pi+math.atan2(-dirx,1)*-1*0+math.atan(dirx)),walkp(ph,st,.08,.25,.02,.12,head=(.10-.30*sm(66.3,67.4,t),.12*math.sin(t*.8),0),hR=(-.40,.63,.08),gR='grip',dR=(0,-1.,0),nR=(-1.,0,0)))
    s.draw(case_(),T(rod(cast('oldman'),'R')+np.array([0,-.20,0])),CL)
    jb=[65.49+.4575*k for k in range(9)]; jr=memo('jar',lampjar)
    for k in range(9):
        z=-2.2-2.9*k; on=sm(0,.35,t-jb[k]); 
        for sd in (-1,1): x=float(_pathx(z))+sd*1.28; y=float(_snowh(x,z))+.03; p=np.array([x,y,z+(1.0 if sd>0 else 0)]); s.draw(jr,T(p)@S(1.25),mat(em=.02+.9*on+.10*hitd(t,jb[k],.3)*on,flags=NOSH)); 
        if on>0: q=np.array([float(_pathx(z)),float(_snowh(_pathx(z),z))+.30,z+.5]); e.light(q+np.array([-1.1,.05,-.4]),WARM*.55*on,.12,.0012,5); e.light(q+np.array([1.1,.05,.4]),WARM*.55*on,.12,.0012,5); s.parts.append(parts(np.array([q+np.array([-1.28,-.12,-.5]),q+np.array([1.28,-.12,.5])]),np.array([2.4,1.3,.45])*on,.09))
    snowfall(s,t,460,((px-8,y0-.2,-13),(px+8,y0+6,5)),(0,0,zo)); s.parts.append(stars(t,500,3,420,eye=cam.eye,lo=.14)); s.ly=lambda L_,t:(L_.line(18,t,960,160,70,out=67.40),L_.line(19,t,960,160,70,out=70.6)); return s
@shot(bar(37)-.05,72.52,8)
def s7b(t):
    a=t-bar(37); op=eio(lin(-.02,.50,a)); cam=Cam((3.35-.16*a,1.36-.02*a,2.35-.10*a),(-.50,1.12,.02),38,focus=4.35-.18*a,ap=.035); P=DOORWAY(); e=TN.night_env(P,shc=(-.4,.8,0.),shr=7.,keycol=(.30,.37,.74),fogd=.006,fogstart=8.,fogcol=(.075,.095,.215)); s=Shot(cam,e,exposure=1.02,bloom=.42,vig=.5); TN.draw(s,P,t,[(3.3,1.4,2.3)],night=1.,lit=.24,snow=True,lk=1.1,home=False,hi=24.,mid=70.,lamplight=2)
    hd=put_home(s,P,.14,op,t,near=True); dx=hd[0]; e.light((dx,1.05,hd[2]+.55),np.array([1.,.60,.27])*2.3*op,.95,.0016,11.); e.light((dx-.35,1.5,hd[2]-.75),np.array([1.,.64,.32])*3.0*op,.6,.0,3.0); e.light(hd+np.array([.95,.95,.55]),GOLD*.50,.14,.0010,5.)
    # she is already behind the door, and only comes out once it stands open
    om,gr=cast('oldman'),cast('gran'); k=eio(lin(.34,1.42,a)); lk=sm(1.05,1.5,a); D0=2.95; zc=hd[2]+2.02; H_=dict(D0=D0,o=.115,ha=1.,hb=.80,part=0.,low='AR',bent=.90); porch=lambda x,z:_porch(z-hd[2])
    def ends():
        """where the two children end up: she at his back, he at her back, both seen from the side"""
        pa,pb={},{}; A,B=hug(None,om,gr,dx-.02,zc,math.pi,1.,draw=None,**H_); SO,SG=om.solid(T(A)@RY(math.pi),dict(sway=-.18)),gr.solid(T(B),dict(sway=-.18)); rods=[c for q in (om,gr) for sd in 'LR' for c in q.arms[sd]]; f={}
        for nm,to,u in (('girl',A,(-.30,0,-.95)),('boy',B,(-.55,0,.84))): f[nm]=upto(cast(nm),dict(head=(-.18,0,0)),to,nrm(u),(SO,SG),rods),nrm(u)
        return f,SO,SG,B
    fin,SO,SG,B1=memo(('homehug',round(dx,3),round(zc,3)),ends); z1=zc-D0; gw=Steps(lambda r:np.array([B1[0],0,z1+r]),lambda r:0.,B1[2]-z1,gr.k,.32,.42,hd[2]+.12-z1,porch,start=True)
    gp=gw.body(k*gw.L,.4,.75,.02,.08); gp.update(head=(.02*lk,.30*lk,-.03*lk),sway=gp['sway']+.016*math.sin(t*3)*lk,face='closed' if a>1.5 else 'happy',feet=lambda M,p:gw.feet(float(M[2,3]-z1),M,p,.10))
    hug(s,om,gr,dx-.02,zc,math.pi,k,pa=dict(lean=.05*lk,sway=.016*math.sin(t*3)*lk,head=(.10*lk,.22*lk,-.04*lk),face='closed' if a>1.5 else 'happy'),pb=gp,floor=lambda x,z:gw.ground(z-z1),**H_)
    arms=[c for q in (om,gr) for sd in 'LR' for c in q.arms[sd]]
    # the children run out after her and hold on to both of them
    for nm,t0,t1,Q,SQ,h in (('girl',.66,2.10,om,SO,.60),('boy',1.02,2.24,gr,SG,.60)):
        K_=cast(nm); (F,u),z0=fin[nm],hd[2]; yf=math.atan2(u[0],u[2])
        def run(yf=yf):   # yf: kept as it is now, the loop goes on to the next child
            w=Way([(dx+(.36 if nm=='girl' else -.36),0,z0-1.35),(dx+.06,0,z0+.05)]+([(dx+.72,0,zc-.78),(dx+.86,0,zc+.10)] if nm=='girl' else [(dx+.42,0,zc-1.05)])+[F]); yaw=lambda r:(lambda y:y+((yf-y+math.pi)%TAU-math.pi)*sm(.80,1.,r/w.L))(w.yaw(r))
            return Steps(w.at,yaw,w.L,K_.k,.34,.33,next(r for r in np.linspace(0,w.L,400) if w.at(r)[2]>z0+.12),porch)
        w=memo(('homerun',nm,round(dx,3)),run); r=eio(lin(t0,t1,a))*w.L; bl=sm(.80,1.,r/w.L); p=w.body(r); p.update(face='happy' if a<t1+.35 else 'closed'); p['head']=(p['head'][0]-.20*bl,p['head'][1],p['head'][2]+.04); M=T(w.at(r)+np.array([0,w.ground(r),0]))@RY(w.yaw(r)); w.feet(r,M,p); hg=sm(t1-.16,t1+.30,a)
        if hg>0: cling(K_,M,p,Q,SQ,h,hg); p['avoid']=(SO,SG)+tuple(arms)
        K_.draw(s,M,p)
    s.draw(case_(),T(dx+.33,.17,zc+.98)@RY(.5),CL); orb(s,(dx,1.98+.04*math.sin(t*3),zc-.24),.5*lk+.001,.022,.003,3.); snowfall(s,t,340,((-5,-.2,-5),(5,5,4.2))); s.ly=lambda L_,t:L_.line(19,t,960,160,70,out=71.9); return s
