from film import *
from sc_a import _xfi,sprout,flowers5,eback_v
from sc_c import heart,lampjar
import town as TN
IDLE=dict(hL=(.27,.62,.06),hR=(-.27,.62,.06),fL=(.10,0,0),fR=(-.10,0,0),hip=0.,lean=0.,sway=0.,twist=0.,head=(0,0,0),tL=0.,tR=0.)
SITF=dict(hip=-.475,hL=(.17,.72,.27),hR=(-.17,.72,.27),fL=(.11,-.005,.46),fR=(-.11,-.005,.46),kL=(.1,1.,.2),kR=(-.1,1.,.2),tL=-1.1,tR=-1.1) # sitting on the floor, legs out in front
def mixp(a,b,w):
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
def bag(): return memo('bag',lambda:merge([rbox(.30,.36,.18,.02,'#c79a66',True),rbox(.27,.02,.15,.005,'#7a5634').xf(T(0,.355,0)),*[tube([(.07*math.cos(a),.35+.135*math.sin(a)**.8,z) for a in np.linspace(0,math.pi,15)],.007,6,'#a87a48') for z in(-.07,.07)]]))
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
@shot(72.52,87.12,7)
def s8(t):
    # --- camera rides with the light
    cx=spline(t,[(72.5,-.4),(74.4,1.1),(75.8,2.9),(76.6,2.75),(77.6,1.9),(79.0,2.0),(80.6,4.4),(81.8,5.8),(82.6,6.3),(83.7,9.2),(84.6,10.4),(85.6,13.0),(86.3,14.4),(87.2,15.6)]); cx=float(cx); up=eio(lin(85.9,87.12,t)); near=sm(76.2,77.4,t)*(1-sm(78.9,79.8,t))*.55+sm(81.3,81.8,t)*(1-sm(82.3,82.9,t))*.35
    cam=Cam((cx+.15-2.6*up,1.34+3.4*up-.14*near,5.0+2.6*up-1.05*near),(cx+.15+1.2*up,1.06+.30*up-.16*near,-.75),38+6*up,focus=5.0-1.0*near+1.2*up,ap=.045)
    P=TN.place('shops'); e=TN.eve_env(P,shc=(cx,1.2,-1.),shr=11,keydir=P.dir((-.66,.44,.56)),keycol=(1.80,.92,.48),sky=(.165,.16,.31))
    s=Shot(cam,e,exposure=.80,bloom=.30,vig=.48,contrast=1.08); TN.draw(s,P,t,[(0,1.3,5),(5,1.3,5),(10,1.3,5),(15.6,3.,6.5)],night=.62,lit=.17,lk=0.,hi=26.,mid=70.,lamplight=6)
    Z=-.30; GL=[]   # glowing hearts
    fy=P.floor
    def glow(p,k): 
        if k>.01: GL.append((np.asarray(p,float),k))
    def chest(P,h,dz):
        """the light rides on the body itself, so it follows every bend and step"""
        return xfp(P.bodyM,(0,h/P.k,0))+np.array([0,0,dz])
    # --- gran and the spilled oranges
    gr=cast('gran'); wG=Walk([(79.35,1.62),(81.35,5.62),(99,5.62)]); gx,gd,gf,gm=wG.at(t); kn=sm(72.9,73.4,t)*(1-sm(78.55,79.1,t)); pick=.5+.5*math.sin(t*3.4); p=dict(IDLE,hip=-.30*kn,lean=.42*kn,head=(.25*kn-.1*sm(78.0,78.6,t)*kn,.15*sm(76.3,76.9,t)*kn,0),face='sad' if t<76.9 else 'smile',hL=(lerp(.295,.20,kn),lerp(.80,.40+.10*pick,kn),lerp(.345,.38,kn)),hR=(lerp(-.095,-.16,kn),lerp(.80,.44-.1*pick,kn),lerp(.345,.36,kn)),nolegs=kn>.80)
    if t>=79.1: w=walkp(stride('gran',gd),.25,.09,.15,.02,.05); w.update(hL=(.295,.80,.345),hR=(-.095,.80,.345),face='happy'); p=mixp(dict(p,face='happy'),w,gm)
    giv=sm(81.35,81.75,t)*(1-sm(82.3,82.7,t)); gM=T(gx,fy(gx,Z),Z-.05-.52*sm(1.62,2.15,gx)*(1-sm(3.35,4.2,gx)))@RY(math.pi/2-.45*(1-gm)-.1+.75*gm*(sm(1.62,1.9,gx)*(1-sm(1.9,2.25,gx))-sm(3.3,3.7,gx)*(1-sm(3.8,4.2,gx))))
    if giv>0: p.update(hR=(lerp(-.095,-.22,giv),lerp(.80,.80,giv),lerp(.345,.40,giv)),lean=.08*giv,head=(.14*giv,-.1*giv,0))
    bg0=np.array([1.80,fy(1.80,Z+.43),Z+.43]); lift_=sm(78.70,79.15,t); bp=bg0*(1-lift_)+xfp(gM,(.09,.46,.345))*lift_ if t<79.35 else xfp(gM,(.09,.46,.345)); hk=sm(78.45,78.75,t)
    if hk>0: # both hands take the bag by its sides and lift it with her
        ax=gM[:3,0]; up_=np.array([0,.30,0]); h0={sd:gr.hw(gM,p,sd) for sd in 'LR'}; p['wL']=h0['L']*(1-hk)+(bp+ax*.195+up_)*hk; wr=(bp-ax*.195+up_)*(1-giv)+xfp(gM@S(gr.k),(-.24,.82,.42))*giv; p['wR']=h0['R']*(1-hk)+wr*hk
    gr.draw(s,gM,p); s.draw(bag(),T(bp)@(_rot(gM) if t>79.15 else RY(.2*(1-lift_)+(math.atan2(gM[0,2],gM[2,2])*lift_))),CL)
    O=[(2.20,-.40,72.1,77.55),(2.44,-.24,72.15,78.0),(2.24,-.10,72.2,77.8),(2.47,.02,72.05,78.3),(2.12,-.26,72.25,75.2),(2.28,.13,72.2,78.55)]
    for i,(ox,oz,ta,tb) in enumerate(O):
        f0,f1=fy(2.03,Z+.36)+.045,fy(ox,oz)+.045
        if t<ta: q=np.array([2.03,f0,Z+.36])
        elif t<tb: a=t-ta; k=eout(a/1.1,2); q=np.array([lerp(2.03,ox,k),lerp(f0,f1,k)+abs(math.sin(min(a*5,math.pi*2)))*.10*math.exp(-a*2.4),lerp(Z+.36,oz,k)])
        else: a=lin(tb,tb+.40,t); q=np.array([ox,f1,oz])*(1-a)+(bp+np.array([.088*(i%3-1),.385+.012*(i%2),.044*(2*(i//3)-1)]))*a+np.array([.06,.42,.34])*math.sin(a*math.pi); 
        if t>tb+.40: q=bp+np.array([.088*(i%3-1),.385+.012*(i%2),.044*(2*(i//3)-1)])
        s.draw(orange(),T(q)@RZ(-(q[0]-1.95)*15 if t<tb else 0)@S(.84),POL)
    # --- the man: hurries past, slows, turns back
    mn=cast('man'); wM=Walk([(72.0,-4.1),(75.55,3.10),(76.45,3.10),(77.25,3.00),(99,3.00)]); mx,md,mf,mm=wM.at(t); turn=eio(lin(76.15,76.6,t)); look=sm(75.0,75.45,t)*(1-sm(76.2,76.5,t)); km=sm(77.15,77.6,t)*(1-sm(78.6,79.0,t)); yaw=lerp(math.pi/2,-math.pi/2+.35,turn); slow=1-sm(74.6,75.5,t)*.0
    rest=dict(IDLE,hip=-.34*km,lean=.48*km,head=(.18*km-.02,-.95*look*(1-turn),0),face='open' if t<75.6 else 'wow' if t<76.25 else 'smile',hL=(lerp(.27,.10,km),lerp(.62,.30+.1*math.sin(t*5),km),lerp(.06,.46,km)),hR=(lerp(-.27,-.12,km),lerp(.62,.34-.1*math.sin(t*5),km),lerp(.06,.42,km)),nolegs=km>.80); w=walkp(stride('man',md),.27,.10,.45,.028,.07,face=rest['face']); w['head']=(-.03,-1.0*look*(1-turn),0); p=mixp(rest,w,mm)
    if km>0: p.update(fL=(.11,0,-.20*km),fR=(-.11,0,-.30*km))
    if t>79.0: wv=sm(80.30,80.70,t); p.update(hL=(lerp(.27,.24,wv),lerp(.62,1.27+.05*math.sin(t*8),wv),lerp(.06,.41,wv)),head=(-.05,.1*wv,0),face='happy')
    mn.draw(s,T(mx,fy(mx,Z+.3),lerp(Z+.82,Z+.30,turn))@RY(lerp(yaw,math.pi/2-.3,sm(79.0,79.35,t))),p); mh=chest(mn,.95,.30); ks=sm(75.3,76.1,t); glow(mh,ks*(1-.55*sm(79.0,79.6,t)))
    # the light that stops him
    if t<76.15: a=lin(72.5,75.3,t); q=np.array([mx+.55+.25*math.sin(t*2.1),1.55+.16*math.sin(t*3.3),Z+.72]); b=eio(lin(75.35,76.0,t)); q=q*(1-b)+mh*b; fo=1-sm(75.85,76.15,t); orb(s,q,.62*fo+1e-4,.020,.001,3.,lit=.3)
    gh=chest(gr,.86,.26); j1=lin(78.9,79.35,t); 
    def hop(a,b,k,h=.5): return np.asarray(a)*(1-k)+np.asarray(b)*k+np.array([0,h*math.sin(k*math.pi),.12*math.sin(k*math.pi)])
    if 0<j1<1: orb(s,hop(mh,gh,eio(j1)),.8,.022,.001,3.,lit=.22)
    glow(gh,sm(79.3,79.5,t)*(1-.5*sm(82.0,82.6,t)))
    # --- the boy on the step
    bo=cast('boy'); wB=Walk([(82.52,6.55),(83.84,9.90),(99,9.90)]); bx,bd,bf,bm=wB.at(t); sit=1-sm(82.15,82.5,t); ch=sm(81.75,82.0,t); st_=memo('step',lambda:rbox(1.1,.26,.55,.04,'#a89aa8',True,n=3)); s.draw(st_,T(6.62,fy(6.62,Z-.42),Z-.42),STONE,static=True); p=dict(IDLE,hip=-.16*sit*0,head=(lerp(.42*sit,-.15,ch),-.45*ch*sit,.05*math.sin(t*8)*ch),face='sad' if t<81.8 else 'happy',lean=.16*sit*(1-ch),hL=(lerp(.27,.15,sit),.62,lerp(.06,.26,sit)),hR=(-lerp(.27,.15,sit),.62,lerp(.06,.26,sit)))
    if sit>.01: p.update(fL=(.10,0,.28*sit),fR=(-.10,0,.28*sit),hip=lerp(0,-.10,sit)); 
    w=walkp(stride('boy',bd,.30),.30,.14,.7,.05,.12,face='happy'); p=mixp(p,w,bm); hopb=.14*max(0,math.sin(math.pi*lin(82.15,82.5,t))); ct=sm(83.75,84.0,t)
    if ct>0: mx_=lambda a,b: tuple(np.asarray(a,float)*(1-ct)+np.asarray(b,float)*ct); p.update(hL=mx_(p['hL'],(.20,1.0,.44)),hR=mx_(p['hR'],(-.20,1.0,.44)),head=mx_(p['head'],(-.22,0,0)))
    bM=T(bx,fy(bx,Z)+lerp(0,.012,sit)+hopb,lerp(Z+.02,Z-.26,sit)+.62*sm(6.9,9.0,bx))@RY(lerp(lerp(math.pi/2,.0,sit),math.pi/2-.1,bm if sit<=0 else 0)); bo.draw(s,bM,p)
    if t>81.35: k=sm(81.4,81.8,t); ho=gr.hands['R']; a=ho+nrm(np.array([bx-ho[0],.9,0]))*.09; b=bo.hands['R']+np.array([0,.045,.052]); g2=sm(81.85,82.12,t); q=a*(1-g2)+b*g2+np.array([0,.10*math.sin(math.pi*g2),0]); k3=sm(83.86,84.12,t); q=q*(1-k3)+(xfp(bM,(0,.715,.40))+np.array([0,.236+.045,0]))*k3+np.array([0,.10,.25])*math.sin(math.pi*k3); s.draw(orange(),T(q)@S(.84),POL)
    else: s.draw(orange(),S(1e-5),POL)
    bhp=chest(bo,.62,.26); j2=lin(81.9,82.25,t); 
    if 0<j2<1: orb(s,hop(gh,bhp,eio(j2)),.8,.022,.001,3.,lit=.22)
    glow(bhp,sm(82.2,82.4,t)*(1-.5*sm(84.4,84.9,t)))
    # --- mom and her tower of boxes
    fb=fy(14.7,Z-.2); mo=cast('mom'); wO=Walk([(81.0,8.3),(83.55,10.45),(84.75,10.45),(86.0,13.55),(99,13.55)]); ox,od,of,om=wO.at(t); w=walkp(stride('mom',od,.22),.22,.08,.1,.02,-.04); wb=.07*math.sin(t*5.2)*(1-sm(83.9,84.2,t)); hb=dict(hL=(.155,.725,.375),hR=(-.155,.725,.375)); gv=sm(86.0,86.35,t); p=mixp(dict(IDLE,face='wow' if 83.4<t<84.0 else 'happy' if t>84 else 'open',head=(-.06,-.9*sm(83.9,84.2,t)*(1-sm(84.6,84.9,t)),wb)),dict(w,head=(-.05,0,wb)),om); p.update(hb,face='wow' if 83.35<t<84.0 else 'happy' if t>84. else 'open',sway=wb*.6); turnm=sm(83.9,84.2,t)*(1-sm(84.55,84.85,t))
    if gv>0: p.update(lean=.10*gv,head=(.15*gv,0,0))
    oM=T(ox,fy(ox,Z),Z)@RY(math.pi/2-.25-.7*turnm); mo.draw(s,oM,p); base=xfp(oM,(0,.755,.450)); BS=.78; fall=lin(83.45,83.95,t)
    for k,c in enumerate(('#c89a68','#d8b078','#b88a5a')):
        q=T(base+np.array([wb*.5*(k+1),.236*k,0]))@_rot(oM)@RY(.12*(k-1))@RX(-wb*.35)
        if k==2 and t>83.45: a=xfp(bM,(0,.715,.40)); b0=base+np.array([0,.472,0]); ff=fall*fall*(3-2*fall)*.5+fall*.5; pp=b0*(1-ff)**2+2*ff*(1-ff)*(b0+np.array([.22,.34,.62]))+a*ff*ff; q=T(pp)@_rot(oM)@RX(1.1*math.sin(fall*math.pi))
        if k==2 and t>84.75: a=xfp(bM,(0,.715,.40)); q=T(a)@_rot(bM)
        if k==1 and t>86.0: gq=eio(lin(86.02,86.50,t)); lap=xfp(T(14.62,fb+.155,Z-.22)@RY(-.60),(0,.60,.44)); q=T(q[:3,3]*(1-gq)+lap*gq+np.array([0,.26*math.sin(math.pi*gq),0]))@RY(lerp(math.pi/2-.25,-.60,gq))
        s.draw(box_(c),q@S(BS),CL)
    oh=chest(mo,.95,.26); j3=lin(84.15,84.5,t); 
    if 0<j3<1: orb(s,hop(bhp,oh,eio(j3)),.8,.022,.001,3.,lit=.22)
    glow(oh,sm(84.45,84.65,t)*(1-.4*sm(86.4,86.8,t)))
    # --- old man alone on the bench
    s.draw(bench(),T(14.75,fb,Z-.28),POL,static=True); hp_=sm(86.25,86.6,t); cast('oldman').draw(s,T(14.62,fb+.155,Z-.22)@RY(-.25-.35*sm(85.4,85.8,t)),dict(lean=.10*(1-hp_),head=(.34*(1-hp_)+.06*hp_,-.5*sm(85.5,86.,t)*(1-.6*hp_),0),face='sad' if t<86.3 else 'happy',hL=(lerp(.14,.19,hp_),lerp(.70,.66,hp_),lerp(.30,.40,hp_)),hR=(-lerp(.14,.19,hp_),lerp(.70,.66,hp_),lerp(.30,.40,hp_)),fL=(.11,.06+.015*math.sin(t*2.1),.36),fR=(-.11,.06-.015*math.sin(t*2.1),.36),hipy=.42)); 
    oh2=np.array([14.62,1.0+fb,Z+.06]); j4=lin(86.2,86.55,t)
    if 0<j4<1: orb(s,hop(oh,oh2,eio(j4)),.8,.022,.001,3.,lit=.22)
    glow(oh2,sm(86.5,86.7,t))
    for q,k in GL: orb(s,q,.36*k*(1+.25*pulse(t,.25,2)),.015,.0008,1.8,lit=.35)
    s.parts.append(dust(t,130,((cx-5,.1,-2.5),(cx+5,3.2,2.2)),41,(1.6,.95,.5),.007))
    s.ly=lambda L,t:(L.line(20,t,960,965,70,out=75.4),L.line(21,t,960,965,70,out=78.75),L.line(22,t,960,965,70,out=81.6),L.line(23,t,960,965,70,out=87.0)); return s
from people import _rot

# ================================================================ preserved: the record through time (87.1 - 94.2)
def plates(): return memo('plates',lambda:merge([rbox(.30,.006,.36,.002,jit('#d8a83a',rnd(i),.10)).xf(T(.003*math.sin(i*3),.009*i,.002*math.cos(i*5))) for i in range(13)]+[tube(np.c_[-.165+.030*np.cos(np.linspace(0,TAU,13)),.058+.085*np.sin(np.linspace(0,TAU,13)),np.full(13,z)],.006,6,'#b8862a') for z in(-.12,0,.12)]))
GOLDM=mat(spec=1.3,gloss=46,rim=.7,wrap=.2,namp=.12,nscale=20)
def bookc(c='#7a2f3a'): return memo(('bkc',c),lambda:merge([rbox(.26,.014,.34,.005,c).xf(T(0,.0,0)),rbox(.245,.05,.325,.004,'#f4e6c8').xf(T(.004,.030,0)),rbox(.26,.014,.34,.005,c).xf(T(0,.060,0)),rbox(.016,.066,.34,.006,col(c)*.8).xf(T(-.128,.030,0)),rbox(.10,.004,.012,.001,'#e8c05a').xf(T(.0,.069,-.05)),rbox(.14,.004,.012,.001,'#e8c05a').xf(T(.0,.069,-.02))]))
def stonewall(w,h,c,seed=0,bw=.42,bh=.24,dep=.10):
    r=rnd(seed); P=[]
    for j in range(int(h/bh)+1):
        x=-w/2-(j%2)*bw*.5
        while x<w/2: bb=bw*r.uniform(.8,1.2); P.append(rbox(bb-.02,bh-.02,dep*r.uniform(.8,1.2),.025,jit(c,r,.14),n=1).xf(T(x+bb/2,j*bh+bh/2,0))); x+=bb
    return merge(P)
def oillamp(): return memo('oil',lambda:merge([sphere(1,18,12,'#a8603a').xf(T(0,.035,0)@S(.075,.038,.055)),cyl(.012,.018,.05,10,'#a8603a').xf(T(.065,.04,0)@RZ(-1.2)),tube([(-.07,.045,0),(-.11,.06,0),(-.07,.02,0)],.008,6,'#8a4a2c')]))
def _scriberoom():
    P=[stonewall(6.5,3.2,'#8a7460',1).xf(T(0,0,-1.5)),stonewall(4,3.2,'#7a6656',2).xf(T(-2.6,0,.2)@RY(math.pi/2)),rbox(8,.1,5,.01,'#6a5646').xf(T(0,-.05,.5))]; r=rnd(3)
    P+=[rbox(1.6,.07,.62,.025,'#7a4e30').xf(T(.10,.80,-.03))]+[rbox(.09,.80,.09,.02,'#63402a',True).xf(T(.10+x,0,-.03+z)) for x in(-.7,.7) for z in(-.22,.22)]; P+=[rbox(1.5,.05,.30,.015,'#63402a').xf(T(1.3,1.75,-1.30))]
    for i in range(9): P.append(cyl(.045,.045,.34,12,r.choice(['#e0c490','#d0ac78','#c89a60'])).xf(T(.75+.12*i,1.83+(.085 if i%3==1 else 0),-1.42)@RX(math.pi/2)))
    for x,c,h in((-.9,'#b8683f',.5),(-1.35,'#9a7a4a',.38)): P.append(lathe([(0,0),(.09,0),(.17,h*.35),(.15,h*.7),(.06,h*.88),(.08,h),(0,h)],22,c).xf(T(x,0,-1.0)))
    return merge(P)
def flicker(t,s=0.): return .96+.022*math.sin(t*3.1+s)+.016*math.sin(t*5.3+s*2)
@shot(87.12,90.55,8)
def s9a(t):
    u=(t-87.12)/3.43; e=Env(keytype=1,keypos=(.62,1.42,.22),shc=(.0,.8,-.3),keycol=np.array([1.,.58,.25])*1.5*flicker(t),cone0=.2,cone1=-.3,keyfov=140,soft=.02,sky=(.030,.028,.050),gnd=(.04,.025,.018),rimcol=(.10,.10,.20),aoc=(0,.8,-.3),aor=2.6,skyA=sky('dark',lambda d:0*d+.004)); cam=Cam((.62-.75*u,1.50+.02*u,1.35+.62*u),(-.02-.16*u,.95+.10*u,-.16),34+4*u,focus=1.55+.60*u,ap=.026); s=Shot(cam,e,exposure=1.25,bloom=.45,vig=.55); s.draw(memo('scr',_scriberoom),I4,STONE,static=True)
    M=T(.0,.842,-.115)@RY(.08); s.draw(plates(),M,GOLDM); RZ_=lambda r:.135-.027*r; lf=T(.56,.835,-.06); s.draw(oillamp(),lf@RY(2.2),CL); fl=xfp(lf@RY(2.2),(.098,.062,0)); flame_(s,fl,t,.9,.022); e.light(fl+np.array([0,.05,.05]),WARM*.30*flicker(t),.06,.003,3.)
    n=7; k=lin(87.3,90.2,t)*n; row=min(int(k),n-1); fx=k-row; ret=.34; back=row>0 and fx<ret; rw_=RZ_(row) if not back else lerp(RZ_(row-1),RZ_(row),sm(0,ret,fx)); ink=fx if row==0 else max(0.,(fx-ret)/(1-ret)); fp_=1-sm(0,ret,fx) if back else ink; pen=xfp(M,(-.11+.22*fp_,.121,rw_)); pen[1]+=.004*abs(math.sin(t*14))+(.022*math.sin(math.pi*lin(0,ret,fx)) if back else 0)
    for r in range(n): 
        w=1. if r<row else ink if r==row else 0.; 
        if w>.02: a=xfp(M,(-.11,.1195,RZ_(r))); b=xfp(M,(-.11+.22*w,.1195,RZ_(r))); m=int(26*w)+1; q=np.linspace(0,1,m)[:,None]; P=a*(1-q)+b*q; P=P+np.c_[0*q,0*q,.006*np.sin(np.arange(m)*2.4+r)[:,None]]; g=.25+.9*np.exp(-((w-q[:,0])*9)**2)*(r==row); s.parts.append(parts(P,np.outer(g,(3.,1.6,.5)),.0034))
    s.draw(memo('stylus',lambda:tube([(0,0,0),(-.020,.085,-.030),(-.050,.215,-.078)],[.002,.005,.006],7,'#c8ccd8')),T(pen),GOLDM); s.parts.append(part(pen,np.array([9,5.,1.8])*.62,.007))
    cast('scribe').draw(s,T(-.01,.03,-.635)@RY(.02),dict(lean=.19,head=(.17+.02*math.sin(t*1.4),.06-.10*(fp_-.5),0),face='smile',wR=pen+np.array([-.028,.098,-.052]),wL=xfp(M,(.175,.150,.0)),pL=(1.,-.5,-.2),pR=(-1.,-.5,-.2)))
    s.parts.append(dust(t,90,((-1.5,.3,-1.2),(1.5,2.2,1.2)),51,(1.2,.75,.35),.0045)); s.ly=lambda L,t:L.line(24,t,960,960,70,out=90.45); return s
def flame_(s,p,t,k=1.,sz=.03):
    from sc_c import flame
    flame(s,p,t,k,sz)
RW=3.5
def _ages():
    P=[]; 
    for i in range(4): P.append(rbox(.22,3.3,3.0,.02,'#efe2cc').xf(T(RW*(i-.5),1.6,-.2)))
    P.append(rbox(RW*3+.4,.24,3.0,.02,'#efe2cc').xf(T(RW,-.12,-.2))); P.append(rbox(RW*3+.4,.24,3.0,.02,'#efe2cc').xf(T(RW,3.2,-.2)))
    # 0 ancient hall
    P.append(stonewall(RW-.2,3.1,'#a08264',11).xf(T(0,0,-1.6))); 
    for x in(-1.15,1.15): P.append(lathe([(.17,0),(.17,.1),(.12,.14),(.11,2.5),(.17,2.6),(.18,2.75)],22,'#c8a884').xf(T(x,0,-1.25)))
    # 1 a stone box in the hill
    r=rnd(12); 
    def cf(X,Y): return hexc('#4a3038')*(.7+.7*fbm(X*2,Y*2,0*X,4)[...,None])
    x=np.linspace(-1.65,1.65,60); y=np.linspace(0,3.1,60); X,Y=np.meshgrid(x,y,indexing='ij'); Z=-.95+.25*fbm(X*2.2,Y*2.2,0*X,4)-.55*np.exp(-((X/.75)**2+((Y-1.0)/.55)**2)**2); m=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,0,1),cf(X,Y).reshape(-1,3)),grid_faces(60,60)); 
    from world import _renorm
    _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,5:6]+1e-9); P.append(m.xf(T(RW,0,0)))
    for i in range(22): q=r.uniform(-1.5,1.5); yy=r.uniform(.1,2.6); 
    for q,yy,R in [(-1.2,.5,.22),(-.95,1.9,.26),(1.15,.7,.24),(1.25,1.7,.18),(.6,2.3,.2),(-.3,2.45,.15),(-1.35,1.25,.15),(.95,.2,.14)]: P.append(rock(int(abs(q*10))%5,'#7a6672').xf(T(RW+q,yy,-.72)@S(R*1.3,R,R*.8)))
    for a,b,c_,d_,ee,f_ in ((0,.62,-.9,.92,.07,.62),(-.44,.80,-.9,.07,.32,.62),(.44,.80,-.9,.07,.32,.62),(0,.80,-1.18,.9,.32,.07)): P.append(rbox(d_,ee,f_,.015,'#a89a9c').xf(T(RW+a,b,c_)))
    for i in range(26): x=-1.6+3.2*i/25; P.append(tube([(RW+x,3.06,-.3),(RW+x+.03*math.sin(i*3),2.9-.18*abs(math.sin(i*1.7)),-.28),(RW+x+.06*math.sin(i*5),2.72-.3*abs(math.sin(i*1.7)),-.3)],[.012,.008,.003],5,'#8a6a4a'))
    # 2 pioneer cabin
    for j in range(11): P.append(cyl(.15,.15,RW-.2,12,jit('#9a6a42',rnd(j),.10)).xf(T(2*RW-RW/2+.1,.15+.29*j,-1.62)@RZ(-math.pi/2)))
    P.append(stonewall(1.25,1.3,'#8a7a78',14,.3,.2,.2).xf(T(2*RW+.72,0,-1.30))); P.append(rbox(.75,.70,.22,.03,'#1c1214',True).xf(T(2*RW+.72,.1,-1.18))); P.append(rbox(1.5,.10,.42,.03,'#6a442a').xf(T(2*RW+.72,1.36,-1.24)))
    for a_ in(-.5,.1,.6): P.append(cyl(.045,.045,.5,9,'#5a3a26').xf(T(2*RW+.50,.16,-1.04)@RZ(-math.pi/2+a_*.4)@T(0,0,a_*.12)))
    P.append(rbox(1.0,.44,.42,.03,'#7a4e30',True).xf(T(2*RW-.62,0,-.75)))
    return merge(P)
@shot(90.55,94.20,8)
def s9b(t):
    cx=float(spline(t,[(90.5,.05),(91.7,.12),(92.45,RW),(92.95,RW+.03),(93.72,2*RW+.02),(94.2,2*RW+.10)])); cam=Cam((cx,1.18,4.35),(cx,1.02,-.5),40,focus=4.6,ap=.028); e=Env(keydir=nrm((.15,.55,.9)),keycol=(.30,.27,.32),sky=(.055,.05,.08),gnd=(.04,.03,.03),rimcol=(.2,.18,.25),shc=(cx,1.2,-.5),shr=3.4,skyA=sky('dark',lambda d:0*d+.004)); s=Shot(cam,e,exposure=1.15,bloom=.45,vig=.5); s.draw(memo('ages',_ages),I4,gmat(STONE,nscale=6,namp=.22),static=True); fk=flicker(t)
    for p,c,r_ in (((-1.1,2.2,-.7),WARM*1.5*fk,4.),((1.1,2.2,-.7),WARM*1.5*fk,4.),((2*RW+.72,.50,-.70),WARM*2.0*flicker(t,2),4.2),((2*RW-.9,2.1,.2),WARM*.5,4.)): e.light(p,c,.15,.002,r_)
    for x in(-1.1,1.1): flame_(s,np.array([x,2.06,-.82]),t,1.,.06); s.draw(memo('torch',lambda:cyl(.03,.05,.34,10,'#5a3a28')),T(x,1.74,-.82),CL)
    # handing on
    k=eio(lin(90.75,91.55,t)); a=np.array([-.20,.93,.10]); b=np.array([.16,.90,.10]); q=a*(1-k)+b*k+np.array([0,.06*math.sin(k*math.pi),0]); s.draw(plates(),T(q)@RY(.2)@S(.80),GOLDM); cast('scribe').draw(s,T(-.58,0,-.02)@RY(math.pi/2-.25),dict(lean=.12,head=(.14,.0,0),face='smile',wL=q+np.array([lerp(-.10,-.30,sm(.45,1.,k)),lerp(-.035,-.10,sm(.45,1.,k)),-.10]),wR=q+np.array([lerp(-.10,-.30,sm(.45,1.,k)),lerp(-.035,-.10,sm(.45,1.,k)),.10]))); cast('heir').draw(s,T(.56,0,-.02)@RY(-math.pi/2+.25),dict(lean=.08,head=(.05,0,0),face='smile',wL=q+np.array([lerp(.22,.10,sm(.15,.6,k)),-.035,.10]),wR=q+np.array([lerp(.22,.10,sm(.15,.6,k)),-.035,-.10]))); orb(s,q+np.array([0,.22,0]),.45,.015,.001,2.4,lit=.4)
    # kept in the hill
    gl=sm(91.9,92.5,t); p1=np.array([RW,.70,-.86]); s.draw(plates(),T(p1)@S(1.15),GOLDM); lid=eio(lin(92.55,93.0,t)); s.draw(memo('lid',lambda:rbox(1.04,.08,.76,.02,'#b4a6a6')),T(RW+.75*(1-lid),1.0+.10*math.sin(lid*math.pi)+.12*(1-lid),-.86)@RZ(-.22*(1-lid)),STONE); e.light(p1+np.array([0,.28,.25]),GOLD*(1.5*gl)*(1-.35*lid),.1,.006,2.4); s.parts.append(dust(t,60,((RW-.5,.7,-1.),(RW+.5,2.2,-.2)),52,np.array([3.2,1.9,.7])*gl,.006))
    # the cabin
    fl=np.array([2*RW+.72,.22,-.95]); 
    for i,x in enumerate((-.14,.0,.15)): flame_(s,fl+np.array([x,0,.02*i]),t+i*1.7,1.,.085-.012*i)
    cb=2*RW; pa=cast('dad'); pio=memo('pio',lambda:Person(skin=1,hair='bun',hairc='#6a4028',style='dress',top='#6f86a8',trim='#4a5f80',legs='#4a3a3a',shoe='#3a2a24',apron='#f2e8d4',k=.95)); kid=memo('kid2',lambda:Person(skin=0,hair='short',hairc='#b87a3a',style='shirt',top='#b8604a',legs='#5a4a3a',shoe='#4a3022',k=.62,hs=1.26)); bq=np.array([cb-.50,1.13,-.275]); pio.draw(s,T(cb-.62,.265,-.66)@RY(.30),dict(lean=.06,head=(.24,.05,0),face='smile',wL=bq+np.array([.135,-.045,-.02]),wR=bq+np.array([-.135,-.045,.04]),fL=(.1,.085,.36),fR=(-.1,.085,.36),hipy=.31,tL=-.2,tR=-.2)); s.draw(memo('book',_bkopen),T(bq)@RY(.30+math.pi)@RX(-.5)@S(.85),PAPER)
    kid.draw(s,T(cb+.12,0,-.12)@RY(-.75),dict(SITF,head=(-.22,.1,.06*math.sin(t*2)),face='wow')); cast('teen').draw(s,T(cb-1.22,0,-.05)@RY(.95),dict(SITF,head=(-.16,.1,0),face='smile')); orb(s,bq+np.array([.30,.20,.10]),.42,.015,.001,2.4,lit=.30)
    s.ly=lambda L,t:(L.line(25,t,960,985,74,out=91.68,shade=1.7),L.line(26,t,960,985,70,out=94.15,shade=1.7)); return s
def _bkopen():
    from sc_b import bookm
    return bookm()
# ================================================================ how much we can remember: the pop-up book (94.2 - 101.35)
def cut(pts,c,d=.012,side='#fff4e2'): return extrude([np.asarray(q,float) for q in (pts if isinstance(pts,list) else [pts])],d,c,side)
def circ(x,y,r,n=28,ph=0.): return ring(n,r,ph)+np.array([x,y])
def scal(w,h,n,a): 
    x=np.linspace(-w/2,w/2,n*10+1); y=h+a*np.abs(np.sin((x+w/2)/w*n*math.pi))**.8; return np.r_[np.c_[x,y],[(w/2,0),(-w/2,0)]][::-1]
def doll(c,skin,hair,h=.2,skirt=False):
    P=[cut(circ(x,.82,.026,10)*h,'#2a1a22').xf(T(0,0,.0105)) for x in(-.075,.075)]+[cut(np.array([(-.5,0),(.5,0),(.28,.62),(-.28,.62)] if skirt else [(-.30,0),(-.04,0),(-.02,.26),(.02,.26),(.04,0),(.30,0),(.28,.62),(-.28,.62)])*h,c),cut(circ(0,.80,.20)*h,skin).xf(T(0,0,.004)),cut(np.r_[circ(0,.80,.225)[3:12]]*h,hair).xf(T(0,0,.008))]; 
    for s in(-1,1): P.append(cut(np.array([(s*.22,.60),(s*.62,.40),(s*.58,.32),(s*.22,.46)][::s])*h,skin).xf(T(0,0,-.005)))
    return merge(P)
def _pops():
    o=[]; m=np.array; add=lambda mesh,z,t,x=0.,kind='hinge',y=0.: o.append((mesh,x,y,z,t,kind))
    r=rnd(2); 
    mt=np.r_[[(-.88,0)],np.c_[np.linspace(-.88,.88,13),[.18,.42,.28,.56,.36,.70,.46,.62,.34,.52,.26,.40,.16]],[(.88,0)]][::-1]; add(cut(mt,'#7a8fd0'),-.50,94.74); add(merge([cut(m([(x-.06,y-.085),(x+.06,y-.085),(x,y)]),'#f4f6ff').xf(T(0,0,.009)) for x,y in((-.147,.70),(-.44,.56),(.147,.62))]),-.50,94.74)
    add(cut(scal(1.76,.16,3,.16),'#5aa88a'),-.40,95.20); 
    tr=[cut(m([(-.05,0),(.05,0),(.032,.34),(-.032,.34)]),'#8a5a3a')]+[cut(circ(x,y,q),c).xf(T(0,0,.006*k)) for k,(x,y,q,c) in enumerate(((-.13,.40,.12,'#3f9a6a'),(.13,.40,.12,'#4fae78'),(0,.52,.17,'#5fc088'),(0,.38,.13,'#48a470')))]+[cut(circ(x,y,.017,12),'#ffd25e').xf(T(0,0,.03)) for x,y in((-.12,.42),(.1,.45),(.02,.58),(-.04,.44),(.14,.36),(-.06,.55),(.07,.35))]; add(merge(tr),-.26,95.65,-.42)
    hs=[cut(m([(-.13,0),(.13,0),(.13,.18),(-.13,.18)]),'#f0d8b4'),cut(m([(-.17,.17),(.17,.17),(0,.33)]),'#d8584a').xf(T(0,0,.006)),cut(m([(-.03,0),(.03,0),(.03,.10),(-.03,.10)]),'#3f8f94').xf(T(0,0,.008)),cut(m([(.055,.07),(.105,.07),(.105,.12),(.055,.12)]),'#ffd25e').xf(T(0,0,.008)),cut(m([(-.105,.07),(-.055,.07),(-.055,.12),(-.105,.12)]),'#ffd25e').xf(T(0,0,.008))]; add(merge(hs),-.22,96.10,-.10)
    add(cut(np.concatenate([np.r_[[(.16*math.cos(a),.16*math.sin(a))],[(.105*math.cos(a+TAU/32),.105*math.sin(a+TAU/32))]] for a in np.arange(16)/16*TAU]),'#ffc24a'),-.46,96.56,.52,'hang',.86); add(cut(circ(0,0,.085),'#ffe08a').xf(T(0,0,.008)),-.46,96.56,.52,'hang',.86)
    for x,y,t_,s_ in((-.62,.84,96.8,1.),(.215,1.0,97.0,.72),(.86,.70,97.1,.8)): add(merge([cut(circ(a*s_,b*s_,q*s_),'#fffaf0').xf(T(0,0,.004*k)) for k,(a,b,q) in enumerate(((-.08,0,.05),(0,.02,.07),(.08,0,.05)))]),-.36,t_,x,'hang',y)
    add(cut(scal(.95,.075,7,.030),'#3f7fc0'),-.10,97.0,.42,'wave'); sh=[cut(m([(-.16,.07),(-.115,0),(.115,0),(.17,.085),(.05,.06),(-.05,.06)]),'#a8603a'),cut(m([(-.008,.06),(.008,.06),(.008,.36),(-.008,.36)]),'#6a4028'),cut(m([(.015,.09),(.135,.115),(.015,.34)]),'#fff4e0').xf(T(0,0,.006)),cut(m([(-.015,.10),(-.015,.31),(-.115,.12)]),'#f2d8a8').xf(T(0,0,.006)),cut(m([(.0,.36),(.07,.385),(.0,.41)]),'#d8584a')]; add(merge(sh),-.04,97.45,.44,'ship',.05); add(cut(scal(.95,.055,8,.026),'#5aa0d8'),.02,97.0,.42,'wave2'); add(cut(scal(.95,.035,9,.022),'#8ac4ec'),.10,97.0,.42,'wave')
    for i,(c,sk,hr,h,sk2) in enumerate((('#4a78b8',SK[1],'#4a2c18',.30,False),('#d8584a',SK[1],'#7a3418',.28,True),('#f2b233',SK[0],'#5a3018',.21,True),('#58a86a',SK[3],'#1c1214',.20,False),('#a678c4',SK[0],'#e8e4ee',.26,True))): add(doll(c,sk,hr,h,sk2),.22+.01*(i%2),97.91+.23*i,-.74+.165*i)
    for i in range(7): add(merge([cut(m([(-.005,0),(.005,0),(.005,.09),(-.005,.09)]),'#4f9a5f'),cut((lambda a:np.c_[(.030+.012*np.cos(a*5))*np.cos(a),.11+(.030+.012*np.cos(a*5))*np.sin(a)])(np.arange(40)/40*TAU),['#f7b0c4','#ffd25e','#ff9a7a'][i%3])]),.36,95.4+.2*i,-.80+.10*i+(.0 if i<5 else .55))
    return o
def _openbook():
    P=[rbox(1.96,.03,1.22,.012,'#23607a').xf(T(0,-.02,0))]
    for s in(-1,1):
        for k in range(5): P.append(rbox(.955-.006*k,.010,1.16-.006*k,.003,'#fff2d8' if k%2 else '#f0dfc0').xf(T(s*.482,.001+.010*k,0)))
    g=cut(np.array([(-.94,-.56),(.94,-.56),(.94,.56),(-.94,.56)]),'#bfe0b0',.004).xf(T(0,.050,0)@RX(-math.pi/2)); P.append(g); P.append(cut(np.r_[circ(.42,-.02,.5,40)*np.array([1,.42])+np.array([.0,-.03])],'#8ac4ec',.004).xf(T(0,.054,0)@RX(-math.pi/2))); return merge(P)
def _rugroom(): return merge([rbox(9,.05,7,.01,'#8a5a44').xf(T(0,-.075,0))]+[lathe([(r_,0),(r_-.02,.006+.003*k),(0,.007+.003*k)],60,c).xf(T(0,-.05,0)) for k,(r_,c) in enumerate(((2.3,'#3a4a80'),(2.05,'#e8d4b0'),(1.8,'#b8483f'),(1.45,'#3a4a80')))])
@shot(94.20,101.38,8)
def s10(t):
    u=t-94.2; k=eio(lin(94.6,97.6,t)); z2=eio(lin(99.2,101.38,t)); eye=np.array([lerp(-.25,.10,k)+.34*z2,lerp(1.35,.78,k)-.50*z2,lerp(3.1,2.05,k)-1.38*z2]); tg=np.array([lerp(0,0,k)+.44*z2,lerp(.42,.40,k)-.22*z2,lerp(-.25,-.12,k)+.08*z2]); cam=Cam(eye,tg,lerp(40,36,k),focus=float(np.linalg.norm(eye-np.array([.1*(1-z2)+.44*z2,.25,lerp(-.1,-.04,z2)]))),ap=lerp(.030,.020,z2))
    e=Env(keytype=1,keypos=(-1.5,2.3,1.5),shc=(0,.2,-.2),keycol=np.array([1.,.80,.60])*9.0,cone0=.90,cone1=.55,keyfov=74,soft=.07,shn=1536,sky=(.11,.12,.24),gnd=(.08,.055,.05),rimcol=(.5,.4,.5),aoc=(0,.3,-.1),aor=1.5,skyA=sky('rugdark',lambda d:grad(d,[(-1,'#1a1838',.4),(.1,'#2a2654',.45),(1,'#1a1a3c',.4)]))); s=Shot(cam,e,exposure=1.1,bloom=.45,vig=.5); s.draw(memo('rugr',_rugroom),I4,mat(namp=.3,nscale=14,nbump=.12,rim=.1),static=True)
    op=eback(lin(94.25,94.8,t),.6); s.draw(memo('obk',_openbook),S(max(op,.02),1,1),PAPER)
    for i,(m,x,y,z,t0,kd) in enumerate(memo('pops',_pops)):
        b=lin(t0-.06,t0+.30,t); q=eback(b,2.0); 
        if b<=0: s.draw(m,S(1e-6),PAPER); continue
        if kd=='hang': 
            M=T(x,y+1.1*(1-min(q,1.15)),z)@RZ(.10*math.sin(t*1.7+x*5))@S(1.)
            s.lines.append(np.array([[x,y+1.1*(1-min(q,1.15)),z,x,2.2,z,.16,.14,.12,.16,.14,.12,.004,.7]],f4))
        elif kd in('wave','wave2'): bp=beatpos(t); M=T(x+(.035 if kd=='wave' else -.035)*math.sin(bp*math.pi/2),.055+.012*math.sin(bp*math.pi+(0 if kd=='wave' else 2)),z)@RX(-math.pi/2*(1-q))
        elif kd=='ship': bp=beatpos(t); M=T(x,.075+.022*math.sin(bp*math.pi/2+.6),z)@RZ(.10*math.sin(bp*math.pi/2))@RX(-math.pi/2*(1-q))
        else: sw=.03*math.sin(beatpos(t)*math.pi+i)*(z>.1); M=T(x,.055,z)@RZ(sw)@RX((1 if z<-.39 else -1)*math.pi/2*(1-q))
        s.draw(m,M,gmat(PAPER,trans=.35,nscale=40,flags=TWO))
    g=cast('girl'); rs=.04*math.sin(t*1.3); wow=t>94.9; g.draw(s,T(-.05,.10,-1.0),dict(hip=-.34,lean=.14,head=(.20-.16*sm(95.,96.5,t)+rs,.18*math.sin(t*.8),.06*math.sin(t*1.1)),face='happy' if t>97.8 else 'wow' if wow else 'open',hL=(.24,.52,.24),hR=(-.24,.52,.24),nolegs=True))
    e.light((0,.75,.1),GOLD*.55*sm(94.7,95.6,t),.2,.004,2.6); s.parts.append(dust(t,170,((-1.,.05,-.6),(1.,1.5,.6)),53,np.array([2.8,1.8,.7])*sm(94.7,95.8,t),.0055)); s.ly=lambda L,t:(L.line(27,t,960,985,72,out=97.82,shade=2.1),L.line(28,t,960,985,72,out=100.9,shade=2.1)); return s

def pates(): return dict(pio=Person(skin=1,hair='bun',hairc='#6a4028',style='dress',top='#6f86a8',trim='#4a5f80',legs='#4a3a3a',shoe='#3a2a24',apron='#f2e8d4',k=.95),kid2=Person(skin=0,hair='short',hairc='#b87a3a',style='shirt',top='#b8604a',legs='#5a4a3a',shoe='#4a3022',k=.62,hs=1.26))
