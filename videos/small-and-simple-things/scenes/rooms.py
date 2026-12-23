"""The rooms of the film: the record keeper's room, the long way of the record in a wooden cabinet of three little stages (a hall, a hill, a cabin),
and the girl's bedroom, where a book unfolds into her own town. Each builder returns parts by material, to be drawn with village.put()."""
from film import *
from world import _renorm
import town as TN, village as VG
from village import MATS,Kit,put,merge,many,rows,join,move,rbox,jit
from sculpt import bez
MATS.setdefault('plank',mat(flags=VG.GRAINZ,namp=.9,nbump=.8,rim=.18,wrap=.28)); MATS.setdefault('weave',mat(flags=VG.WEAVE|TWO,namp=.8,nscale=3.2,nbump=1.,wrap=.35,rim=.22)); MATS.setdefault('soil',mat(namp=.75,nscale=7,nbump=.50,rim=.10,wrap=.22)); MATS.setdefault('gold',mat(spec=.75,gloss=34,rim=.16,wrap=.2,namp=.16,nscale=18)); MATS.setdefault('sheet',mat(spec=.16,gloss=20,rim=.08,wrap=.25,namp=.16,nscale=18)); MATS.setdefault('clay',mat(namp=.30,nscale=9,nbump=.10,rim=.35,wrap=.28,spec=.10,gloss=16)); MATS.setdefault('night',mat(flags=NOSH,em=.125,wrap=.5,rim=0.)); MATS.setdefault('log',mat(flags=VG.GRAINX,namp=1.1,nbump=1.,rim=.22,wrap=.25)); MATS.setdefault('fire',mat(flags=UNLIT|NOSH,em=1.))
def _blocks():
    """four squared stones with soft, worn edges, one metre each way"""
    def mk():
        o=[]; g=np.sin(np.linspace(-1,1,8)*math.pi/2); U,V=np.meshgrid(g,g,indexing='ij'); f=grid_faces(8,8)
        for i in range(4):
            P=[];F=[]
            for ax in range(3):
                for s in (-1,1): q=np.zeros((8,8,3)); q[...,ax]=s; q[...,(ax+1)%3]=U; q[...,(ax+2)%3]=V; F.append((f if s>0 else f[:,::-1])+64*len(P)); P.append(q.reshape(-1,3))
            p=np.concatenate(P); p=p/(np.abs(p)**8).sum(1,keepdims=True)**.125; n=fbm(p[:,0]*1.7+i*7,p[:,1]*1.7,p[:,2]*1.7,3)-.5; m=Mesh(vtx(p*(.5+.05*n[:,None]),(0,1,0)),np.concatenate(F)); _renorm(m); o.append(m)
        return o
    return memo('blocks',mk)
def masonry(K,w,h,cs,seed=0,M=None,bh=(.20,.32),bw=(.28,.60),dep=.20,free=None,hole=None,gap=.018,mortar='#4a3c34',key='stone'):
    """a wall of squared stones, its foot in the middle at the origin and its face towards +z. hole=(x0,x1,y0,y1) is an opening the rows stop at;
    free(x0,x1,y0,y1) -> True where no stone may stand (an arch, say, whose own stones cover the gaps)"""
    r=rnd(1300+seed); M=np.eye(4) if M is None else M; I=[[],[],[],[]]; y=0.; marks=sorted([q for q in (hole[2:] if hole else ()) if 0<q<h]+[h])
    while y<h-.01:
        top=next(q for q in marks if q>y+.01); hh=min(r.uniform(*bh),top-y); hh=top-y if top-y-hh<.10 else hh; spans=[(-w/2,w/2)]
        if hole and y+hh>hole[2]+.01 and y<hole[3]-.01: spans=[(-w/2,hole[0]),(hole[1],w/2)]
        for a,b in spans:
            x=a-r.uniform(0,.45)*bw[0]
            while x<b-.01:
                q=r.uniform(*bw); x0,x1=max(x,a),min(x+q,b); x+=q
                if b-x1<.08: x1=b; x=b
                if x1-x0<.05 or (free and free(x0,x1,y,y+hh)): continue
                I[r.randint(0,4)].append((T((x0+x1)/2,y+hh/2,r.uniform(-.018,.018)-dep*.32)@RZ(r.normal(0,.008))@RY(r.normal(0,.025))@S(x1-x0-gap,hh-gap,dep),jit(cs[r.randint(len(cs))],r,.13)))
        y+=hh
    for k in range(4):
        if I[k]: K.add(key,many(_blocks()[k],rows([M@a for a,_ in I[k]],np.array([c for _,c in I[k]]))))
    if mortar:
        if hole: [K.add('soil',rbox(a,b,.06,.005,mortar,True,n=1).xf(M@T(c,d,-dep*.40))) for a,b,c,d in ((w/2+hole[0],h,(hole[0]-w/2)/2,0),(w/2-hole[1],h,(hole[1]+w/2)/2,0),(hole[1]-hole[0],h-hole[3],(hole[0]+hole[1])/2,hole[3])) if b>.02]
        elif free is None: K.add('soil',rbox(w,h,.06,.005,mortar,True,n=1).xf(M@T(0,0,-dep*.40)))
def boards(K,w,d,c,seed=0,M=None,bw=.17,key='plank',along='z'):
    """a floor of boards, its top at y=0; grain along z (plank) or x (beam)"""
    r=rnd(1400+seed); M=np.eye(4) if M is None else M; a,b=(w,d) if along=='z' else (d,w); u=-a/2
    while u<a/2-.02:
        q=min(bw*r.uniform(.85,1.18),a/2-u); v=-b/2-r.uniform(0,1.2)
        while v<b/2:
            L=r.uniform(1.3,2.4); v0,v1=max(v,-b/2),min(v+L,b/2); v+=L
            if v1-v0<.05: continue
            s=(q-.007,.05,v1-v0-.006) if along=='z' else (v1-v0-.006,.05,q-.007); p=(u+q/2,-.026+r.uniform(-.0015,.0015),(v0+v1)/2) if along=='z' else ((v0+v1)/2,-.026+r.uniform(-.0015,.0015),u+q/2); K.add(key,rbox(*s,.006,jit(c,r,.13),n=1).xf(M@T(*p)))
        u+=q
def scroll(L=.34,R=.045,c='#e0c490',tie='#a8483a'):
    """a rolled sheet along x, tied in the middle; its ends show the windings"""
    e=[(R*(1-.17*i),.0015*(i%2)) for i in range(6)]; cap=lathe([(q,y) for q,y in e[::-1]],16,cols=[col(c)*(.45 if i%2 else 1.) for i in range(6)][::-1]); return merge([lathe([(R,-L/2),(R*1.01,0),(R,L/2)],16,c),cap.xf(T(0,L/2,0)),cap.xf(T(0,-L/2,0)@RX(math.pi)),lathe([(R*1.03,-.012),(R*1.07,0),(R*1.03,.012)],16,tie)]).xf(RZ(math.pi/2))
def jar(h=.5,c='#b8683f',band=('#3a2a26','#e8d0a0'),seed=0,w=1.):
    """a clay jar with painted bands and two small ears"""
    y=np.linspace(0,1,30); R=np.interp(y,[0,.04,.18,.42,.62,.78,.86,.93,1.],[.20,.23,.33,.40,.37,.24,.17,.17,.22])*h*w; C=[jit(c,rnd(seed),.06)*(1+.10*math.sin(q*31+seed)) for q in y]
    for i,q in enumerate(y):
        if .44<q<.50 or .60<q<.63: C[i]=col(band[0])
        elif .50<=q<.56: C[i]=col(band[1])
    b=lathe([(0,0)]+list(zip(R,y*h))+[(R[-1]*.82,h),(R[-1]*.70,h*.94),(0,h*.90)],26,cols=[col(c)]+C+[col(c)*.8,col(c)*.4,col(c)*.12]); ears=[tube(bez([(s*R[22]*.98,h*.76,0),(s*R[22]*1.55,h*.80,0),(s*R[25]*1.6,h*.92,0),(s*R[27]*.98,h*.92,0)],9),.014*h/.5,7,col(c)*.92) for s in (-1,1)]; z=[sphere(.010*h/.5,7,5,band[0]).xf(T(math.cos(a)*np.interp(.53,y,R)*1.0,.53*h,math.sin(a)*np.interp(.53,y,R)*1.0)) for a in np.arange(18)/18*TAU]; return merge([b]+ears+z)
def fret(w,h,n,c1,c2,d=.012):
    """a woven or carved band of stepped spirals, w wide, h high"""
    P=[rbox(w,h,d*.6,.002,c1,n=1)]; u=w/n
    for i in range(n):
        x=-w/2+u*(i+.5); s=1 if i%2 else -1
        for a,b,e,f in ((0,-.36,.84,.13),(-.36,-.06,.12,.60),(0,.24,.60,.12),(.26,.06,.12,.36),(.10,-.09,.34,.11)): P.append(rbox(u*e,h*f,d,.002,c2,n=1).xf(T(x+s*u*a,h*b,d*.3)))
    return merge(P)
def hanging(w,h,ground='#a8402f',edge='#e0b050',seed=0,tree=True,folds=5):
    """a woven hanging, top middle at the origin: bands of stepped spirals and a golden tree"""
    u=np.linspace(-.5,.5,49); v=np.linspace(0,1,41); U,V=np.meshgrid(u,v,indexing='ij'); Z=.016*np.sin(U*folds*TAU+seed)*(.25+.75*V); c=np.broadcast_to(col(ground),(49,41,3)).copy(); b=(np.abs(U)>.44)|(V>.955); c[b]=col(edge); b=(np.abs(U)<.41)&(np.abs(U)>.385); c[b]=col('#2f5a5a')
    P=[Mesh(vtx(np.stack([U*w,-V*h,Z],-1).reshape(-1,3),(0,0,1),c.reshape(-1,3)),grid_faces(49,41)[:,::-1])]; _renorm(P[0]); P[0].V[:,3:6]*=np.sign(P[0].V[:,5:6]+1e-9); P+=[fret(w*.76,h*.11,7,'#2f5a5a','#f0d8a0',.008).xf(T(0,-h*y,.020)) for y in (.10,.88)]; r=rnd(seed); K=[P[0],*P[1:]]
    if tree:
        q=min(w,h)*.5; tk=np.array([(-.10,0),(.10,0),(.045,.16),(.04,.46),(-.04,.46),(-.045,.16)]); K.append(extrude([tk*q],.006,edge,edge).xf(T(0,-h*.80,.024)))
        for a in np.linspace(-1.15,1.15,7): K.append(tube(bez([(0,.40*q,0),(math.sin(a)*.30*q,.52*q,0),(math.sin(a)*.62*q,(.55+.42*math.cos(a))*q,0)],8),.010*q/.3,5,edge).xf(T(0,-h*.80,.026)))
        for i in range(46): a=r.uniform(-1.5,1.5); d=r.uniform(.25,1.)**.6; K.append(lathe([(0,0),(.052*q,0)][::-1],10,jit(r.choice([edge,'#f4d890','#d88a3a']),r,.08)).xf(T(math.sin(a)*.72*q*d,-h*.80+(.52+.50*math.cos(a)*d)*q,.032)@RX(math.pi/2)))
    fr=[tube([(x,-h,0),(x+.006*math.sin(x*90),-h-.045,0)],.0045,4,edge) for x in np.linspace(-w/2+.01,w/2-.01,int(w/.028))]; return {'weave':merge(K+fr),'wood':cyl(.016,.016,w+.14,10,'#6a4630').xf(T(0,.008,0)@RZ(math.pi/2)@T(0,-w/2-.07,0))}
def plates():
    """the record: thin sheets of gold, a little uneven, held by three rings"""
    def mk():
        r=rnd(9); n=20; P=[rbox(.30+r.normal(0,.0016),.0036,.36+r.normal(0,.0016),.0012,jit('#d8a83a',r,.10),n=1).xf(T(r.normal(0,.0018),.0056*i,r.normal(0,.0018))@RY(r.normal(0,.004))) for i in range(n)]
        for z in (-.12,0,.12): a=np.linspace(0,TAU,25); P.append(tube(np.c_[-.158+.034*np.cos(a),.056+.084*np.sin(a),np.full(25,z)],.0055,8,'#c08e2c'))
        return merge(P)
    return memo('plates3',mk)
def oillamp():
    """a clay lamp with a spout; its flame stands at (.098,.062,0)"""
    return memo('oil3',lambda:merge([lathe([(0,0),(.034,0),(.040,.006),(.070,.026),(.074,.038),(.060,.050),(.024,.056),(.020,.052),(0,.050)],26,'#b06a44').xf(S(1.12,1,.84)),tube(bez([(.050,.034,0),(.080,.036,0),(.100,.052,0)],7),np.linspace(.021,.012,7),10,'#a8603c'),lathe([(0,0),(.007,0),(.006,.016),(0,.018)],8,'#3a241c').xf(T(.098,.050,0)),tube(bez([(-.062,.046,0),(-.112,.062,0),(-.116,.022,0),(-.066,.022,0)],10),.0075,7,'#a05a38')]+[sphere(.0042,6,4,'#5a2e20').xf(T(math.cos(a)*.066*1.12,.045,math.sin(a)*.066*.84)) for a in np.arange(14)/14*TAU]))
def nightpanel(w,h,moon=None,seed=0,c=('#0c1440','#2a3f86','#5a6ab0'),n=90,hole=None):
    """a painted night sky, standing on its lower edge"""
    r=rnd(1500+seed); u=np.linspace(-.5,.5,25); v=np.linspace(0,1,25); U,V=np.meshgrid(u,v,indexing='ij'); g=V[...,None]; k=np.clip(g*2,0,1); C=(col(c[2])*(1-k)+col(c[1])*k)*(g<.5)+(col(c[1])*(2-2*g)+col(c[0])*(2*g-1))*(g>=.5); P=[Mesh(vtx(np.stack([U*w,V*h,0*U],-1).reshape(-1,3),(0,0,1),C.reshape(-1,3),1.),grid_faces(25,25))]
    for _ in range(n):
        q=.004+.011*r.rand()**3; x,y=r.uniform(-.48,.48)*w,r.uniform(.25,.98)*h
        if not (moon and math.hypot(x-moon[0],y-moon[1])<moon[2]*1.5): P.append(lathe([(0,0),(q,0)][::-1],6,(2.2,2.0,1.5),em=1.6).xf(T(x,y,.004)@RX(math.pi/2)))
    if moon: # a crescent: a disc with a smaller disc taken out of it
        x,y,R=moon; a=np.radians(np.linspace(53.1,306.9,30)); b=np.radians(np.linspace(282.7,77.3,26))[1:-1]; P.append(extrude([np.r_[np.c_[np.cos(a),np.sin(a)],np.c_[.42+.82*np.cos(b),.82*np.sin(b)]]*R],.004,(2.0,1.9,1.5),(2.0,1.9,1.5),em=1.6,sem=1.6).xf(T(x,y,.006)@RZ(math.pi+.45)))
    return merge(P)
# ------------------------------------------------------------------ the record keeper's room
WIN=(-1.06,1.10,.34,.62)              # window: middle x, sill, half width, height of the straight part
def scriberoom():
    K=Kit(); r=rnd(3); W=['#a98a6c','#9c7f66','#b89a78','#8f745e','#a5866e']; x0,y0,hw,hs=WIN; R=hw
    free=lambda a,b,c,d: b>x0-hw-.17 and a<x0+hw+.17 and d>y0-.02 and c<y0+hs+R+.16
    masonry(K,6.6,3.3,W,1,T(0,0,-1.62),free=free,mortar=None); [K.add('soil',rbox(a,b,.06,.005,'#4a3c34',True,n=1).xf(T(c,d,-1.71))) for a,b,c,d in ((3.3+x0-hw-.02,3.3,(-3.3+x0-hw-.02)/2,0),(3.3-x0-hw-.02,3.3,(3.3+x0+hw+.02)/2,0),(2*hw+.06,y0,x0,0),(2*hw+.06,3.3-y0-hs-R+.02,x0,y0+hs+R-.02))]
    for i in range(9): a=(i+.5)/9*math.pi; K.add('stone',_blocks()[i%4].xf(T(x0+math.cos(a)*(R+.10),y0+hs+math.sin(a)*(R+.10),-1.63)@RZ(a-math.pi/2)@S(.150,.21,.26),jit('#c0a684',r,.10)))
    for s in (-1,1): [K.add('stone',_blocks()[(j+s)%4].xf(T(x0+s*(hw+(.10 if j%2 else .13)),y0+(j+.5)*hs/3,-1.63)@S(.20 if j%2 else .26,hs/3-.012,.26),jit('#b89c7c',r,.10))) for j in range(3)]
    K.add('stone',rbox(2*hw+.46,.11,.42,.035,'#c0a684').xf(T(x0,y0-.055,-1.54))); K.add('iron',*[tube([(x0+x,y0,-1.68),(x0+x,y0+hs+R*.98,-1.68)],.010,6,'#2a2430') for x in (-.11,.11)])
    masonry(K,4.6,3.3,W,2,T(-2.75,0,.3)@RY(math.pi/2)); masonry(K,4.6,3.3,W,4,T(3.05,0,.3)@RY(-math.pi/2))
    masonry(K,6.2,4.8,['#8a7464','#7c685a','#96806c'],5,T(0,-.10,2.1)@RX(-math.pi/2),bh=(.42,.66),bw=(.45,.85),dep=.14,gap=.022,mortar='#3a2e28')
    # the table: three thick boards on square legs
    for j,z in enumerate((-.235,-.03,.175)): K.add('beam',rbox(1.60,.066,.198,.014,jit('#9a6238',r,.08)).xf(T(.10,.802,z)))
    for x in (-.70,.90): K.add('plank',rbox(.10,.07,.64,.016,'#8a5430').xf(T(x+(-.02 if x<0 else .02),.800,-.03)))
    for x in (-.60,.80):
        for z in (-.24,.18): K.add('wood',rbox(.085,.77,.085,.018,'#8a5632',True).xf(T(x,0,z)))
        K.add('plank',rbox(.05,.08,.42,.014,'#7c4c2c').xf(T(x,.24,-.03)))
    K.add('beam',rbox(1.40,.08,.05,.014,'#7c4c2c').xf(T(.10,.24,-.03)))
    # on it: a runner under the record, finished sheets, a cup of gravers, a bowl
    u=np.linspace(-1,1,20); w=.27; run=Mesh(vtx(np.array([(x*w+.0,y,z) for x in u for y,z in ((.8375,-.335),(.8375,.274),(.830,.290),(.700,.296))]),(0,1,0)),grid_faces(20,4)[:,::-1]); _renorm(run); q=np.abs(run.V[:,0]); run.V[:,6:9]=np.where((q>.225)[:,None],col('#e0b860'),col('#8a3a34')); run.V[:,3:6]*=np.sign(run.V[:,4:5]+run.V[:,5:6]+1e-9); K.add('weave',run,fret(.44,.045,9,'#8a3a34','#e8c878',.004).xf(T(0,.755,.299))); K.add('weave',*[tube([(x,.702,.296),(x+.003,.664,.297)],.0032,4,'#e0b860') for x in np.linspace(-w+.01,w-.01,24)])
    K.add('sheet',*[rbox(.30,.0036,.36,.0012,jit('#d8a030',r,.10),n=1).xf(T(-.50+r.normal(0,.004),.838+.0054*i,-.10+r.normal(0,.004))@RY(.22+r.normal(0,.02))) for i in range(8)])
    K.add('clay',lathe([(0,0),(.036,0),(.044,.03),(.040,.09),(.046,.10),(.038,.10),(.032,.03),(0,.02)],20,'#b8704a').xf(T(.36,.835,-.255)),lathe([(0,0),(.03,0),(.062,.034),(.066,.042),(.056,.040),(0,.014)],22,'#8a5a44').xf(T(.74,.835,.12)),jar(.20,'#c07a4c',('#4a2c24','#f0d8a8'),5).xf(T(.80,.835,-.22)))
    K.add('wood',*[tube([(.36,.86,-.255),(.36+a,1.03+b,-.255+c)],[.004,.0055],7,d) for a,b,c,d in ((.035,.02,-.02,'#8a5a3a'),(-.03,.00,-.03,'#b89060'),(.01,.03,.03,'#5a4030'))])
    # along the walls: jars, a rack of scrolls, a hanging, a basket
    K.add('clay',jar(.78,'#b8683f',seed=1).xf(T(-1.42,0,-1.22)),jar(.56,'#a8744c',('#6a2a24','#e8d0a0'),2).xf(T(-.86,0,-1.28)),jar(.42,'#c88a58',seed=3).xf(T(-1.86,0,-.98)),jar(.62,'#9a5a3c',seed=4).xf(T(1.62,0,-1.22)))
    for y in (1.78,2.16): K.add('beam',rbox(1.46,.05,.34,.014,'#7c4c2c').xf(T(1.42,y,-1.36)))
    for x in (.72,1.42,2.12): K.add('wood',rbox(.05,.62,.32,.012,'#6e4226',True).xf(T(x,1.70,-1.36)))
    cs=['#e0c490','#d0ac78','#c89a60','#ead6a8']; k=0
    for y in (1.805,2.185):
        for bx in (1.07,1.77):
            for i in range(5): K.add('misc',scroll(.32,.046,cs[(k:=k+1)%4],['#a8483a','#3f6a6a','#6a4a7a'][k%3]).xf(T(bx-.21+.105*i,y+.046,-1.36)@RY(math.pi/2+.03*math.sin(k*3))))
            for i in range(3 if y<2 else 1): K.add('misc',scroll(.31,.044,cs[(k:=k+1)%4],['#3f6a6a','#a8483a'][k%2]).xf(T(bx-.155+.105*i,y+.128,-1.355)@RY(math.pi/2+.04*math.sin(k*5))))
    h=hanging(.70,.84,'#8f382c','#dca848',1); [K.add(a,b.xf(T(1.30,1.56,-1.475))) for a,b in h.items()]
    P=[]; 
    for j in range(9): a=np.linspace(0,TAU,41); q=.19+.045*math.sin(j/8*2.6); P.append(tube(np.c_[np.cos(a)*(q+.007*np.cos(a*20+j*math.pi)),np.full(41,.016+.034*j),np.sin(a)*(q+.007*np.cos(a*20+j*math.pi))],.019,6,jit('#c09058',r,.08)))
    K.add('misc',merge(P).xf(T(.62,0,-1.20)),*[scroll(.40,.042,cs[i%4]).xf(T(.62+.07*math.sin(i*2.4),.34,-1.20+.06*math.cos(i*2.4))@RZ(1.25+.2*math.sin(i*3))@RY(i*.7)) for i in range(4)])
    for x in (-1.9,.2,2.2): K.add('plank',rbox(.20,.22,4.6,.03,'#5a3824').xf(T(x,3.12,.4)))
    return K.done()
# ------------------------------------------------------------------ the cabinet with three little stages
RW=3.5; WALNUT='#7a5844'
def column(h=2.5,R=.135,c='#d8bc94'):
    """a fluted column with a broad foot and a carved head"""
    n,m=96,18; a=np.arange(n)/n*TAU; y=np.linspace(0,1,m); A,Y=np.meshgrid(a,y,indexing='ij'); rr=R*(1-.10*Y)*(1-.055*np.clip(np.cos(A*12)*1.6-.2,0,1)); s=Mesh(vtx(np.stack([np.cos(A)*rr,.16+Y*(h-.42),np.sin(A)*rr],-1).reshape(-1,3),(0,1,0),c),grid_faces(n,m,True)[:,::-1]); _renorm(s); s.V[:,3:6]*=np.sign((s.V[:,3]*s.V[:,0]+s.V[:,5]*s.V[:,2])[:,None]+1e-9)
    return merge([s,lathe([(0,0),(R*1.75,0),(R*1.75,.07),(R*1.5,.09),(R*1.55,.12),(R*1.25,.16),(0,.16)],28,col(c)*.94),lathe([(0,0),(R*1.0,0),(R*1.12,.03),(R*1.05,.06),(R*1.45,.13),(R*1.6,.17),(0,.17)],28,col(c)*.98).xf(T(0,h-.27,0)),rbox(R*3.6,.10,R*3.6,.018,c,True).xf(T(0,h-.10,0))]+[sphere(.032,10,7,'#e0b050').xf(T(math.cos(q)*R*1.42,h-.165,math.sin(q)*R*1.42)) for q in np.arange(12)/12*TAU])
def _hall(K):
    W=['#b89670','#a88862','#c4a47c','#b08e6a']; masonry(K,RW-.16,3.1,W,11,T(0,0,-1.56),bh=(.30,.40),bw=(.50,.86),dep=.16,gap=.012,mortar='#5a4636')
    for s in (-1,1): masonry(K,2.9,3.1,W,12+s,T(s*(RW/2-.10),0,-.16)@RY(-s*math.pi/2),bh=(.30,.40),bw=(.50,.86),dep=.10,gap=.012,mortar='#5a4636'); K.add('stone',column(2.82).xf(T(s*1.12,.13,-1.20)))
    K.add('stone',rbox(RW-.2,.13,.80,.03,'#c4a884',True).xf(T(0,0,-1.18)),fret(RW-.24,.20,13,'#a8845c','#d8bc90',.05).xf(T(0,2.62,-1.44))); r=rnd(6)
    for i in range(8):
        for j in range(5): K.add('stone',rbox(.405,.05,.405,.010,jit('#c8b08c' if (i+j)%2 else '#a0705a',r,.07),n=1).xf(T(-1.45+.414*i,-.025,-.60+.414*j)))
    h=hanging(1.12,1.72,'#8f382c','#dca848',2); [K.add(a,b.xf(T(0,2.36,-1.42))) for a,b in h.items()]
    K.add('clay',jar(.66,'#b8683f',seed=11).xf(T(-1.36,0,-.42)),jar(.44,'#c88a58',seed=12).xf(T(-1.12,0,-.16)),jar(.58,'#9a5a3c',('#e8d0a0','#3a2a26'),13).xf(T(1.36,0,-.40)))
    for s in (-1,1): K.add('iron',tube(bez([(s*1.12,1.62,-1.07),(s*1.12,1.56,-.96),(s*1.12,1.70,-.90)],8),.014,7,'#3a3038'),lathe([(.040,-.02),(.052,0),(.040,.02)],14,'#3a3038').xf(T(s*1.12,1.74,-.90))); K.add('wood',cyl(.026,.040,.40,10,'#6a4630').xf(T(s*1.12,1.60,-.90))); K.add('misc',lathe([(0,0),(.050,.01),(.056,.05),(.040,.09),(0,.10)],12,'#3a2620').xf(T(s*1.12,1.98,-.90)))
def _fore(x): return np.minimum(2.75*np.clip((np.abs(x)-.98)/.72,0,1)**2.2,1.92)
def hilltop(x): return 2.02-.115*x*x+.05*np.sin(x*2.3+1)
def _hill(K):
    r=rnd(12); x=np.linspace(-1.655,1.655,150); y=np.linspace(0,2.2,120); X,Y=np.meshgrid(x,y,indexing='ij'); top=hilltop(X); D=top-Y; n=fbm(X*1.6,Y*1.6,0*X,4)-.5; n2=fbm(X*6,Y*6,0*X,3)-.5; q=D+.16*n; Z=-.86+.16*n+.05*n2-.62*np.exp(-((X/.66)**4+((Y-.98)/.46)**4))+_fore(X); lay=[(0,'#2f4a2c'),(.05,'#4a3024'),(.20,'#6a4430'),(.42,'#8a5a3a'),(.66,'#a8744a'),(.90,'#7c4a3c'),(1.15,'#94664c'),(1.45,'#5f4a50'),(1.8,'#75606a')]; C=np.zeros(X.shape+(3,)); C[:]=col(lay[-1][1])
    for (a,ca),(b,_) in zip(lay[:-1],lay[1:]): C[(q>=a)&(q<b)]=col(ca)
    C*=(.72+.62*(n+n2*.8+.5))[...,None]*(1-.16*np.exp(-(((q*7)%1-.5)/.12)**2))[...,None]; Yc=np.minimum(Y,top); m=Mesh(vtx(np.stack([X,Yc,Z],-1).reshape(-1,3),(0,0,1),C.reshape(-1,3)),grid_faces(150,120)); _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,5:6]+1e-9); f=m.F; keep=(Y<top+.02).reshape(-1)[f].any(1); m.F=f[keep]; K.add('soil',m)
    u=np.linspace(0,1,44); X,Uu=np.meshgrid(x,u,indexing='ij'); Zt=-1.62+(.90+_fore(X))*Uu; Yt=hilltop(X)+.05*(fbm(X*2,Zt*2,0*X,3)-.5)*(1-Uu**6)+.02-.05*np.clip((Uu-.90)/.10,0,1)**2; g=Mesh(vtx(np.stack([X,Yt,Zt],-1).reshape(-1,3),(0,1,0),(hexc('#3f7a44')*(.6+.8*fbm(X*4,Zt*4,0*X,3)[...,None])).reshape(-1,3)),grid_faces(150,44)[:,::-1]); _renorm(g); g.V[:,3:6]*=np.sign(g.V[:,4:5]+1e-9); K.add('soil',g)
    K.add('needle',*[VG.tuft(i,46,.15,.12).xf(T(a,float(hilltop(np.array(a)))+.0,b)) for i,(a,b) in enumerate([(q,-.80+float(_fore(q))+.05*math.sin(q*9)) for q in np.linspace(-1.6,1.6,38)]+[(q,-1.10+.1*math.sin(q*7)) for q in np.linspace(-1.55,1.55,22)])])
    for j,(a,yy,R) in enumerate([(-1.30,.42,.24),(-.98,1.66,.17),(1.22,.62,.25),(1.36,1.40,.16),(.72,1.72,.12),(-.42,.26,.15),(-1.42,1.12,.15),(.86,.22,.16),(-1.06,.92,.10),(1.02,1.10,.09),(.35,.18,.09),(-.72,.60,.07),(1.50,.95,.08),(-.2,1.78,.07)]): K.add('stone',VG.pebs()[j%4].xf(T(a,yy,-.80+float(_fore(a))+.05*math.sin(j))@RY(-math.atan(float(_fore(a+.05)-_fore(a-.05))/.1))@RZ(j*.7)@S(R*1.15,R*.92,R*.6),jit('#9a8c94',r,.14)))
    for i in range(16):   # roots of the little tree
        a=r.uniform(-.5,.5); L=r.uniform(.25,.72); p=[(.98+a*.12,float(hilltop(np.array(.98)))-.02,-.86)]; 
        for k in range(1,7): u=k/6; p.append((.98+a*(.2+u*.9)*L*1.5+.03*math.sin(k*2+i),p[0][1]-L*u*(1-.25*abs(a)),-.77+.03*math.sin(k*3+i)))
        K.add('wood',tube(bez(p,14),np.linspace(.016,.002,14)*r.uniform(.6,1.2),6,jit('#a87a50',r,.1)))
    t=VG.roundtree(3,lo=False); [K.add(k,m.xf(T(.98,float(hilltop(np.array(.98)))-.02,-1.06)@S(.235))) for k,m in t.items()]
    for a,b,c_,d_,ee,f_ in ((0,.62,-.9,.96,.08,.64),(-.45,.81,-.9,.08,.32,.64),(.45,.81,-.9,.08,.32,.64),(0,.81,-1.19,.92,.32,.08)): K.add('stone',rbox(d_,ee,f_,.022,'#b0a2a2').xf(T(a,b,c_)))
    K.add('night',nightpanel(RW-.16,1.75,(-.95,1.18,.13),3,('#0a1034','#1c2a66','#46568e')).xf(T(0,1.35,-1.62))); [K.add('night',nightpanel(2.6,3.1,None,4+s,('#080e2c','#141f50','#2c3a70'),50).xf(T(s*(RW/2-.10),0,-.30)@RY(-s*math.pi/2))) for s in (-1,1)]
    K.add('soil',rbox(RW-.18,.06,2.1,.01,'#5a3c2c').xf(T(0,-.03,.20))); K.add('stone',*[VG.pebs()[i%4].xf(T(r.uniform(-1.6,1.6),.0,r.uniform(-.70,-.35))@RY(i)@S(*(np.array([1.2,.7,1.])*r.uniform(.025,.075))),jit('#8a7c80',r,.15)) for i in range(34)])
def _cabin(K):
    r=rnd(14)
    for j in range(12): 
        c=jit('#98745a',r,.10); K.add('log',cyl(.135,.135,RW-.16,18,c).xf(T(RW/2-.08,.13+.262*j,-1.62)@RZ(math.pi/2)))
        for s in (-1,1): K.add('plank',cyl(.135,.135,2.9,18,jit('#98745a',r,.10)).xf(T(s*(RW/2-.04),.0+.262*j,-1.61)@RX(math.pi/2)))
    K.add('wall',rbox(RW-.2,3.1,.05,.005,'#b8a890',True,n=1).xf(T(0,0,-1.575)),*[rbox(.05,3.1,2.9,.005,'#b8a890',True,n=1).xf(T(s*(RW/2-.10),0,-.16)) for s in (-1,1)])
    boards(K,RW-.2,2.9,'#a08468',21,T(0,0,-.16),bw=.20)
    # fireplace
    x=.74
    masonry(K,1.34,1.30,['#9a8c8c','#86797c','#a89a94','#7c7074'],22,T(x,0,-1.22),bh=(.15,.25),bw=(.18,.36),dep=.26,hole=(-.38,.38,-.1,.80),gap=.012,mortar='#4a4044'); masonry(K,1.02,1.85,['#9a8c8c','#86797c','#a89a94'],23,T(x,1.36,-1.30),bh=(.16,.25),bw=(.18,.36),dep=.24,gap=.012,mortar='#4a4044'); K.add('misc',rbox(.80,.84,.05,.01,'#090506',True,n=1).xf(T(x,0,-1.44)),*[rbox(.05,.84,.34,.01,'#120a0a',True,n=1).xf(T(x+s*.39,0,-1.28)) for s in (-1,1)])
    K.add('stone',rbox(.98,.15,.30,.03,'#8f8286').xf(T(x,.86,-1.18)),rbox(1.44,.07,.62,.03,'#8a7e80',True).xf(T(x,-.01,-.98))); K.add('beam',rbox(1.56,.10,.42,.025,'#8a5836').xf(T(x,1.36,-1.20)))
    for a,b,c in ((-.17,.05,.5),(.10,.02,.55),(-.03,.13,.42)): K.add('log',cyl(.050,.050,c,12,'#6a4430').xf(T(x+a+c/2,.09+b,-1.12-b*.4)@RZ(math.pi/2+a*.35)))
    K.add('iron',tube([(x-.40,.74,-1.16),(x+.40,.74,-1.16)],.012,6,'#2a2430'),tube(bez([(x+.10,.74,-1.16),(x+.10,.66,-1.16)],4),.006,5,'#2a2430'),lathe([(0,0),(.075,.01),(.095,.05),(.085,.11),(.092,.12),(.07,.12),(0,.11)],18,'#2c2830').xf(T(x+.10,.50,-1.16)),tube([(x+.10+.088*math.cos(a),.61+.075*math.sin(a),-1.16) for a in np.linspace(0,math.pi,12)],.005,5,'#2c2830'))
    # on the mantel: a clock, candlesticks, pewter
    K.add('wood',rbox(.24,.34,.13,.02,'#7a4a2e',True).xf(T(x,1.41,-1.22)),extrude([np.array([(-.15,0),(.15,0),(0,.12)])],.15,'#6a3e26','#6a3e26').xf(T(x,1.75,-1.22))); K.add('misc',lathe([(0,0),(.088,0)][::-1],24,'#fff4dc').xf(T(x,1.61,-1.152)@RX(math.pi/2)),rbox(.010,.065,.006,.002,'#2a2430',n=1).xf(T(x,1.635,-1.146)),rbox(.045,.010,.006,.002,'#2a2430',n=1).xf(T(x+.02,1.61,-1.146)))
    for s in (-1,1): K.add('gold',lathe([(0,0),(.048,0),(.050,.012),(.014,.024),(.012,.10),(.026,.11),(.026,.125),(0,.125)],16,'#c89a4a').xf(T(x+s*.42,1.41,-1.18))); K.add('misc',cyl(.013,.013,.12,10,'#fff2d8').xf(T(x+s*.42,1.53,-1.18)))
    K.add('iron',lathe([(0,.008),(.070,.006),(.082,.014),(.118,.020),(.120,.026),(.080,.020),(.066,.012),(0,.014)][::-1],28,'#c4c0cc').xf(T(x+.63,1.535,-1.30)@RX(math.pi/2-.22)))
    # window with snow outside, curtains, a quilt on the wall
    wx=-.62; K.add('night',nightpanel(.80,.80,(.095,.60,.062),8,n=30).xf(T(wx,1.42,-1.475))); K.add('wood',*[rbox(.09,.98,.12,.02,'#7a4e30',True).xf(T(wx+s*.43,1.33,-1.45)) for s in (-1,1)]); K.add('beam',rbox(1.06,.09,.16,.02,'#7a4e30').xf(T(wx,1.36,-1.42)),rbox(1.0,.09,.12,.02,'#7a4e30').xf(T(wx,2.26,-1.45)),rbox(.80,.035,.05,.008,'#8a5c3a').xf(T(wx,1.82,-1.45))); K.add('wood',rbox(.035,.82,.05,.008,'#8a5c3a',True).xf(T(wx,1.40,-1.45))); K.add('snow',*[sphere(1,14,8).xf(T(wx+a,1.425,-1.45)@S(b,c,.05)) for a,b,c in ((-.22,.20,.055),(.18,.24,.07),(-.02,.16,.04))])
    for s in (-1,1):
        u=np.linspace(0,1,40); v=np.linspace(0,1,24); U,V=np.meshgrid(u,v,indexing='ij'); g=1-.55*np.exp(-((V-.62)/.16)**2); X=wx+s*(.46-.30*U*g); Y=2.28-.98*V; Z=-1.375+.026*np.sin(U*24)*(.5+.5*V); c=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,0,1),(np.where((V>.93)[...,None],col('#fff4e0'),col('#c8584a'))).reshape(-1,3)),grid_faces(40,24)); _renorm(c); c.V[:,3:6]*=np.sign(c.V[:,5:6]+1e-9); K.add('weave',c)
    # a chair for the mother, a braided rug, firewood, a basket of wool
    [K.add(a,m.xf(T(-.62,0,-.72)@RY(.30))) for a,m in rocker().items()]
    braid(K,1.02,['#8a3a34','#e0cca0','#3f5f78','#c89a50','#5a7a5a'],T(-.38,.002,-.02)@S(1.05,1,.72))
    for i in range(9): K.add('log',cyl(.055,.055,.36,12,jit('#8a5c3c',r,.12)).xf(T(1.56,.06+.10*(i//3),-.96+.115*(i%3)+(.055 if (i//3)%2 else 0))@RZ(math.pi/2)))
    K.add('misc',*[sphere(.075,14,10,c).xf(T(-1.42+a,.17+b,-1.05+d)) for a,b,d,c in ((-.07,.0,.0,'#c8584a'),(.07,.0,.02,'#e0b050'),(0,.06,-.02,'#4f7f8a'))],lathe([(0,0),(.13,0),(.17,.12),(.165,.17),(.15,.17),(.12,.02),(0,.02)],20,'#b08850').xf(T(-1.42,0,-1.05)))
def rocker(c='#8a5836'):
    """a low rocking chair, its seat .25 above the floor"""
    K=Kit(); K.add('beam',rbox(.54,.045,.47,.018,'#9a6440').xf(T(0,.225,.01)),*[rbox(.46,.07,.022,.010,'#9a6440').xf(T(0,.47+.17*j,-.245-.035*j)) for j in range(4)],rbox(.52,.11,.026,.020,'#9a6440').xf(T(0,1.13,-.385)))
    for s in (-1,1):
        x=s*.235; K.add('wood',tube(bez([(x,.105,-.60),(x,.035,-.36),(x,.018,0),(x,.026,.28),(x,.050,.42)],16),.020,8,c),*[sphere(.0205,8,6,c).xf(T(x,a,b)) for a,b in ((.050,.42),(.105,-.60))],*[cyl(.020,.022,.20,10,c).xf(T(x,.028,z)) for z in (-.20,.20)],tube([(x,.22,-.215),(x,.66,-.285),(x,1.18,-.395)],.021,8,c),cyl(.016,.018,.24,9,c).xf(T(x,.24,.17)),tube(bez([(x,.50,-.255),(x*1.06,.52,-.05),(x*1.06,.485,.20),(x*1.04,.45,.235)],10),[.020]*3+[.026]*4+[.024]*2+[.012],8,c))
    return K.done()
def _tongue(c0,c1,c2,em):
    """a tongue of flame, one metre high"""
    y=np.linspace(0,1,14); R=.30*np.sin(np.clip(y*1.12+.10,0,1)**.62*math.pi)**.9*(1-y)**.45+.004; k=y[:,None]; C=np.where(k<.45,col(c0)*(1-k/.45)+col(c1)*k/.45,col(c1)*(1-(k-.45)/.55)+col(c2)*(k-.45)/.55); return lathe([(0,0)]+list(zip(R,y)),12,cols=[C[0]]+list(C),em=em)
def hearth(s,p,t,w=.36,h=.34):
    """a fire on the logs: five tongues that lick and lean, each with a brighter heart"""
    a=memo('tng',lambda:_tongue('#ffb040','#ff8426','#e8481c',.32)); b=memo('tng2',lambda:_tongue('#fff0b8','#ffd870','#ffa038',.75)); p=np.asarray(p,float)
    for i in range(5):
        u=(i-2)/2; q=.5+.5*math.sin(t*(7.1+i*.9)+i*2.1); q2=math.sin(t*(4.3+i*.6)+i*4.); H=h*(1-.42*u*u)*(.78+.30*q); M=T(p+[u*w*.5,0,.03*math.sin(i*2.3)])@RZ(-.16*u+.12*q2); s.draw(a,M@S(H*.62,H,H*.62),MATS['fire']); s.draw(b,T(0,.004,.022)@M@S(H*.36,H*.60,H*.36),MATS['fire'])
    s.parts.append(part(p+[0,h*.35,.06],np.array([1.5,.72,.20])*.55,w*.62))
    f=np.arange(9); y=(t*.55+f*.37)%1.; s.parts.append(parts(np.c_[p[0]+w*.4*np.sin(f*5.1)+.05*np.sin(t*3+f),p[1]+.10+.55*y,p[2]+.02*np.cos(f)],np.outer((1-y)*np.minimum(1,y*6),(5.,2.2,.5)),.0045))
def braid(K,R,cs,M,n=None,tw=.052):
    """a round rug of braided cloth"""
    n=n or int(R/tw); a=np.linspace(0,TAU,73); 
    for i in range(n): q=tw*(i+.5); c=cs[(i//2)%len(cs)] if (i//2)%2==0 else cs[((i//2)+1)%len(cs)]; m=lathe([(q-tw*.52,0),(q-tw*.36,.011),(q,.017),(q+tw*.36,.011),(q+tw*.52,0)],72,col(c)); th=np.arctan2(m.V[:,2],m.V[:,0]); m.V[:,6:9]*=(1+.16*np.sin(th*round(q*70)+i))[:,None]; K.add('weave',m.xf(M))
def cabinet():
    """a walnut case with three open rooms side by side"""
    K=Kit()
    for i in range(4): K.add('wood',rbox(.16,3.5,3.02,.02,jit(WALNUT,rnd(i),.05),True).xf(T(RW*(i-.5),-.2,-.20)),rbox(.26,3.9,.10,.035,jit('#8a6650',rnd(i+9),.04),True).xf(T(RW*(i-.5),-.4,1.32)))
    K.add('beam',rbox(RW*3+.3,.18,3.02,.02,WALNUT).xf(T(RW,-.145,-.20)),rbox(RW*3+.3,.18,3.02,.02,WALNUT).xf(T(RW,3.18,-.20)),rbox(RW*3+.6,.26,.12,.04,'#8a6650').xf(T(RW,-.150,1.33)),rbox(RW*3+.6,.26,.12,.04,'#8a6650').xf(T(RW,3.20,1.33)),rbox(RW*3+.9,.10,.20,.035,'#7a4a2c').xf(T(RW,-.33,1.36))); K.add('wood',rbox(RW*3+.3,3.6,.05,.01,'#5a3822',True,n=1).xf(T(RW,-.2,-1.76)))
    for i,f in enumerate((_hall,_hill,_cabin)): k=Kit(); f(k); [K.add(a,m.xf(T(RW*i,0,0))) for a,m in k.done().items()]
    return K.done()
