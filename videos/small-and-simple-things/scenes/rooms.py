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
        if not (moon and math.hypot(x-moon[0],y-moon[1])<moon[2]*1.5): P.append(sphere(q,6,4,(2.2,2.0,1.5),em=1.6).xf(T(x,y,.004)))   # little balls, so that they are round from the side as well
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
    K.add('clay',lathe([(0,0),(.036,0),(.044,.03),(.040,.09),(.046,.10),(.038,.10),(.032,.03),(0,.02)],20,'#b8704a').xf(T(.62,.835,-.25)),lathe([(0,0),(.03,0),(.062,.034),(.066,.042),(.056,.040),(0,.014)],22,'#8a5a44').xf(T(.74,.835,.12)),jar(.20,'#c07a4c',('#4a2c24','#f0d8a8'),5).xf(T(.80,.835,-.22)))
    K.add('wood',*[tube([(.62,.86,-.25),(.62+a,1.03+b,-.25+c)],[.004,.0055],7,d) for a,b,c,d in ((.035,.02,-.02,'#8a5a3a'),(-.03,.00,-.03,'#b89060'),(.01,.03,.03,'#5a4030'))])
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
# ------------------------------------------------------------------ the girl's bedroom under the roof
MATS.setdefault('paper',mat(namp=.14,nscale=9,nbump=.05,rim=.14,wrap=.25)); MATS.setdefault('paint',mat(flags=VG.GRAIN,namp=.16,nbump=.25,rim=.24,wrap=.30,spec=.10,gloss=18)); MATS.setdefault('fur',mat(namp=.45,nscale=34,nbump=.35,rim=.45,wrap=.42)); MATS.setdefault('glaze',mat(spec=.7,gloss=42,rim=.35,wrap=.25)); MATS.setdefault('linen',mat(flags=VG.WEAVE|TWO,namp=.34,nscale=13.,nbump=.30,wrap=.38,rim=.24)); MATS.setdefault('drape',mat(flags=VG.WEAVE|TWO,namp=.55,nscale=3.2,nbump=.7,wrap=.40,rim=.20,trans=.35))
WX,WY,WW,WH=.35,1.52,1.30,1.28        # her window: its middle and its size
Z0=-2.05                              # the wall the window is in
SEAT=(-.90,1.42,.53,-1.17)            # the window seat: left end, right end, top of the cushion, front edge
TRIM,OAK='#f1e6d2','#8a5e44'
def sheet(P,c,out=(0,0,1)):
    """a grid of points P[i,j] as a smooth surface that shows its face towards `out`"""
    P=np.asarray(P,float); n,m=P.shape[:2]; M=Mesh(vtx(P.reshape(-1,3),(0,1,0),np.broadcast_to(col(c) if isinstance(c,str) else c,P.shape).reshape(-1,3)),grid_faces(n,m)); _renorm(M)
    if M.V[:,3:6].mean(0)@np.asarray(out,float)<0: M.F=M.F[:,::-1]; M.V[:,3:6]*=-1
    return M
def pillow(w,h,d,c,trim=None,n=31,seed=0):
    """a stuffed pillow standing in the x-y plane: plump in the middle, its seams pulled in between the corners"""
    u=np.sin(np.linspace(-1,1,n)*math.pi/2); U,V=np.meshgrid(u,u,indexing='ij'); k=1-.075*(np.abs(U*V)**5); X=U*w/2*(1-.060*(1-V*V))*k; Y=V*h/2*(1-.060*(1-U*U))*k; b=((1-U*U)*(1-V*V))**.42*d/2*(1+.05*np.sin(U*3+seed)*np.sin(V*3-seed)); C=col(c)*(.84+.20*((1-U**6)*(1-V**6)))[...,None]; o=[sheet(np.stack([X,Y,s*b],-1),C,(0,0,s)) for s in (-1,1)]
    if trim: e=np.r_[np.c_[X[:,0],Y[:,0]],np.c_[X[-1],Y[-1]][1:],np.c_[X[::-1,-1],Y[::-1,-1]][1:],np.c_[X[0,::-1],Y[0,::-1]][1:]]; o.append(tube(np.c_[e,0*e[:,0]],.0080,7,trim))
    return merge(o)
QUILT=['#d8584a','#f2c25a','#3f8f94','#f3e4cc','#7a6ab8','#e8986a','#5fa87a']
def quilt(x0,x1,z0,z1,y,drop=.34,q=.215,cell=13,seed=0):
    """a patchwork quilt over a bed: every patch is stuffed and has its own print, and the side towards -x hangs down"""
    r=rnd(1600+seed); W=x1-x0; nx,nz=int(round(W/q)),int(round((z1-z0)/q)); qx=W/nx; qz=(z1-z0)/nz; nd=2; s=np.linspace(-drop,W,int((W+drop)/qx*cell)); v=np.linspace(0,z1-z0,nz*cell+1); A,B=np.meshgrid(s,v,indexing='ij'); i=np.floor(A/qx).astype(int); j=np.minimum((B/qz).astype(int),nz-1); fu=A/qx-i-.5; fv=B/qz-j-.5; puff=((1-(2*np.abs(fu))**6)*(1-(2*np.abs(fv))**6)).clip(0,1)**.6
    pi=(i*3+j*5+r.randint(0,3,(64,64))[i%64,j%64])%7; C=np.array([col(c) for c in QUILT])[pi]; k=(i*7+j*3+i*j)%5; dots=(np.hypot((fu*4+.5)%1-.5,(fv*4+.5)%1-.5)<.24)&(k==1); stripes=(((fu*5)%1)<.42)&(k==3); check=((((fu*4)%1<.5)^((fv*4)%1<.5)))&(k==4); C=np.where(dots[...,None],col('#fff4e0'),C); C=np.where(stripes[...,None],C*.72,C); C=np.where(check[...,None],C*1.22+.03,C); C=C*(.62+.40*puff)[...,None]
    R=.05; a=np.clip(-A/R,0,math.pi/2*1.0)*(A<0); dn=np.maximum(-A-R*math.pi/2,0); fold=np.sin(B*17+1.)*.5+.5*np.sin(B*29); X=np.where(A>=0,x0+A,x0-R*np.sin(a)-dn*.10-.016*fold*np.clip(dn/.2,0,1)); Y=np.where(A>=0,y,y-R*(1-np.cos(a))-dn); nrmx=-np.sin(a); nrmy=np.cos(a); h=.021*puff; P=np.stack([X+nrmx*h,Y+nrmy*h,z0+B],-1); return sheet(P,C,(-.3,1,0))
def drape(w,h,c,side,folds=9,hem='#f3e4cc',n=108,m=40):
    """a curtain that hangs from its rod and is tied back towards `side`; its top outer corner is at the origin"""
    U,V=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,m),indexing='ij'); g=np.exp(-((V-.64)/.13)**2); wd=w*(1-.56*g-.16*np.clip((V-.64)/.36,0,1)*(1-g)); X=-side*U*wd; f=np.sin(U*math.pi*2*folds*.5+.6*np.sin(V*3)+side); Z=(.040+.020*V)*f*(1-.45*g)+.012*np.sin(U*31+V*4); C=np.where((V>.958)[...,None],col(hem),col(c)*(.84+.16*f)[...,None]); C=np.where(((V>.925)&(V<.942))[...,None],col('#f2c25a'),C)
    a=np.linspace(0,TAU,41); A,B=np.meshgrid(a,np.linspace(-1,1,5),indexing='ij'); b=sheet(np.stack([-side*(w*.215+w*.240*np.cos(A)),-h*.64+.030*B-.030*np.cos(A),(.074+.006*(1-B*B))*np.sin(A)],-1),'#e8b84a',(0,0,1)); return merge([sheet(np.stack([X,-V*h,Z],-1),C,(0,0,1)),b,*[tube(np.c_[-side*(w*.215+w*.243*np.cos(a)),-h*.64+.030*q-.030*np.cos(a),.0765*np.sin(a)],.0045,5,'#fff0cc') for q in (-1,1)]])
def books(K,x0,x1,y,z,seed=0,h=(.20,.31),d=.17):
    """a row of books on a shelf: rounded spines with bands, pale pages"""
    r=rnd(1700+seed); x=x0; cs=['#c8584a','#e8b84a','#3f8f94','#7a6ab8','#e8986a','#5a8a6a','#4a6a9a','#a84a6a','#efe0c4']
    while x<x1-.03:
        w=r.uniform(.034,.074); hh=r.uniform(*h); c=col(cs[r.randint(9)]); lean=.16 if r.rand()<.12 else 0.; M=T(x+w/2+.5*hh*math.sin(lean)*.6,y,z)@RZ(-lean); K.add('paper',rbox(w,hh,d,.010,jit(c,r,.06),True,n=2).xf(M),rbox(w*.72,.008,d*.92,.002,'#f6ead0',n=1).xf(M@T(0,hh+.001,-.004)),*[rbox(w+.003,.010,.02,.003,'#f2d48a',n=1).xf(M@T(0,hh*q,d/2-.006)) for q in ((.14,.86) if r.rand()<.6 else (.70,.78,.86))]); x+=w+.004+(hh*math.sin(lean))
def painting(w,h,kind):
    """a child's painting in a frame, standing in the x-y plane with its middle at the origin"""
    g=lambda p,c,z: extrude([np.asarray(p,float)],.004,c,c).xf(T(0,0,z)); ci=lambda x,y,q,c,z,n=20: g(ring(n,q)+np.array([x,y]),c,z); u=np.linspace(-.5,.5,18); a,b=w-.09,h-.09
    P=[rbox(w,.05,.045,.012,OAK).xf(T(0,s*(h/2-.025),0)) for s in (-1,1)]+[rbox(.05,h-.08,.045,.012,OAK).xf(T(s*(w/2-.025),0,0)) for s in (-1,1)]; hill=lambda k,q: [(-a/2,-b/2),(a/2,-b/2)]+[(x*a,-b/2+b*(k+q*math.cos(x*3.0))) for x in u[::-1]]
    if kind=='tree': P+=[rbox(a,b,.02,.004,'#9fc8dc').xf(T(0,0,0)),ci(a*.27,b*.26,b*.10,'#f2c25a',.012),g(hill(.14,.18),'#6fae72',.014),g([(-.012,-b*.16),(.014,-b*.16),(.009,b*.06),(-.009,b*.06)],'#8a5a3a',.017)]+[ci(x*b,y*b,q*b,c,.020+i*.002) for i,(x,y,q,c) in enumerate(((-.11,.10,.12,'#3f9a6a'),(.11,.10,.12,'#4fae78'),(0,.20,.15,'#5fc088')))]+[ci(x*b,y*b,.018*b,'#ffd870',.030,8) for x,y in ((-.12,.12),(.1,.13),(.02,.25),(-.04,.16),(.05,.07))]
    else: P+=[rbox(a,b,.02,.004,'#f0c890').xf(T(0,0,0)),ci(-a*.22,b*.24,b*.09,'#e8785a',.012),g([(-a/2,-b/2),(a/2,-b/2),(a/2,-b*.14),(-a/2,-b*.14)],'#4f8fb0',.014),g([(-.075,-b*.13),(-.05,-b*.24),(.05,-b*.24),(.08,-b*.11)],'#a8603a',.017),g([(.006,-b*.10),(.066,-b*.08),(.006,b*.26)],'#fff4e0',.018),g([(-.006,-b*.10),(-.006,b*.20),(-.05,-b*.08)],'#f2d8a8',.018)]
    return merge(P)
def teddy(c='#b98a5e'):
    """a sitting bear, .42 high, facing +z"""
    d=col(c)*.80; l='#e4c69a'; P=[sphere(1,20,14,c).xf(T(0,.135,0)@S(.115,.130,.100)),sphere(1,16,10,l).xf(T(0,.130,.030)@S(.078,.092,.080)),sphere(1,22,16,c).xf(T(0,.318,.008)@S(.106,.098,.095)),sphere(1,14,10,l).xf(T(0,.292,.080)@S(.048,.038,.038)),sphere(1,10,8,'#3a2420').xf(T(0,.308,.116)@S(.017,.012,.010)),tube(bez([(-.018,.282,.113),(0,.272,.119),(.018,.282,.113)],7),.0032,5,'#3a2420')]
    for s in (-1,1): P+=[sphere(1,12,9,c).xf(T(s*.078,.392,0)@S(.036,.036,.022)),sphere(1,10,8,l).xf(T(s*.078,.392,.013)@S(.022,.022,.012)),sphere(.0125,10,8,'#1c1214').xf(T(s*.036,.330,.094)),sphere(1,14,10,c).xf(T(s*.112,.180,.030)@RZ(s*.55)@RX(-.5)@S(.036,.082,.038)),sphere(1,14,10,c).xf(T(s*.075,.045,.105)@RY(s*.28)@S(.046,.046,.092)),sphere(1,12,8,l).xf(T(s*.100,.047,.188)@RY(s*.28)@S(.034,.034,.010)),extrude([np.array([(0,0),(s*.055,.030),(s*.060,-.030)][::s])],.014,'#c8483f').xf(T(0,.232,.088))]
    return merge(P+[sphere(.013,8,6,'#c8483f').xf(T(0,.232,.098)),lathe([(.060,-.008),(.066,0),(.060,.008)],18,'#c8483f').xf(T(0,.232,.008))])
def toyboat():
    """a wooden sailing boat, .30 high"""
    u=np.linspace(-1,1,15); v=np.linspace(-1,1,9); U,V=np.meshgrid(u,v,indexing='ij'); W=(1-np.abs(U)**2.6)**.7; hull=sheet(np.stack([U*.13+.008*U*U,.052-.050*(1-V*V)*W+.014*U*U,V*.044*W],-1),'#b8543f',(0,-1,0)); return merge([hull,extrude([np.c_[u*.128,.042*(1-np.abs(u)**2.6)**.7].tolist()+np.c_[u[::-1]*.128,-.042*(1-np.abs(u[::-1])**2.6)**.7].tolist()],.006,'#d8a870','#d8a870').xf(T(0,.052,0)@RX(math.pi/2)),cyl(.005,.006,.24,8,'#8a5a3a').xf(T(0,.05,0)),extrude([np.array([(.008,.075),(.105,.085),(.008,.275)])],.004,'#fff4e0').xf(T(0,0,0)),extrude([np.array([(-.008,.250),(-.088,.082),(-.008,.078)])],.004,'#f2d8a8'),extrude([np.array([(0,.290),(.040,.278),(0,.266)])],.003,'#c8483f')])
def bedroom():
    K=Kit(); r=rnd(31); x0,x1,y0,y1=WX-WW/2,WX+WW/2,WY-WH/2,WY+WH/2; wall='#5d6ea8'
    boards(K,6.6,4.6,'#a5765a',31,T(.1,0,.1),bw=.20)
    # wallpaper with small sprigs, above a cream panelling
    for a,b,c,d in ((-3.2,x0,0,3.2),(x1,3.4,0,3.2),(x0,x1,0,y0),(x0,x1,y1,3.2)): K.add('paper',rbox(b-a,d-c,.12,.004,wall,n=1).xf(T((a+b)/2,(c+d)/2,Z0-.06)))
    for x in (-3.2,3.4): K.add('paper',rbox(.12,3.2,4.6,.004,wall,n=1).xf(T(x+math.copysign(.06,x),1.6,.1)))
    lf=lambda q,x,y,a,c: lathe([(0,0),(1,0)][::-1],10,c).xf(T(x,y,0)@RZ(a)@T(q,0,0)@S(q,q*.42,1)@RX(math.pi/2)); sp=merge([tube([(0,-.055,0),(.004,0,0),(0,.045,0)],.0030,4,'#7f92cf')]+[lf(.024,.002,-.020+.026*i,(.6 if i%2 else math.pi-.6),'#7f92cf') for i in range(3)]+[lf(.0105,0,.052,a,'#c9cdea') for a in np.arange(5)/5*TAU]+[lathe([(0,0),(.006,0)][::-1],8,'#f2d48a').xf(T(0,.052,.0012)@RX(math.pi/2))])
    I=[T(x+(.14 if j%2 else 0),1.08+.25*j,Z0+.002) for j in range(9) for x in np.arange(-3.1,3.4,.28) if not (x0-.12<x+(.14 if j%2 else 0)<x1+.12 and 1.08+.25*j<y1+.16)]+[T(-3.199,1.08+.25*j,z+(.14 if j%2 else 0))@RY(math.pi/2) for j in range(9) for z in np.arange(-1.95,2.2,.28)]+[T(3.399,1.08+.25*j,z+(.14 if j%2 else 0))@RY(-math.pi/2) for j in range(9) for z in np.arange(-1.95,2.2,.28)]; K.add('paper',many(sp,rows(I)))
    for M,a,b in ((T(0,0,Z0),-3.2,3.4),(T(-3.2,0,.1)@RY(math.pi/2),-2.3,2.3),(T(3.4,0,.1)@RY(-math.pi/2),-2.3,2.3)):
        w=b-a; m=(a+b)/2; K.add('paint',rbox(w,.80,.022,.004,'#e4d8c2',True,n=1).xf(M@T(m,.08,.010)),rbox(w,.13,.040,.012,TRIM,True).xf(M@T(m,0,.018)),rbox(w,.045,.060,.016,TRIM).xf(M@T(m,.900,.026)),rbox(w,.030,.035,.010,TRIM).xf(M@T(m,.865,.018)),rbox(w,.11,.09,.03,TRIM).xf(M@T(m,3.12,.03)),*[rbox(.016,.72,.012,.005,'#d2c4aa',True,n=1).xf(M@T(q,.13,.021)) for q in np.arange(a+.11,b,.11)])
    K.add('paper',rbox(6.9,.08,4.8,.01,'#e8dcc8').xf(T(.1,3.24,.1)))
    # the window
    for s in (-1,1): K.add('paint',rbox(.105,WH+.10,.055,.014,TRIM).xf(T(WX+s*(WW/2+.052),WY,Z0+.022)),rbox(.03,WH,.16,.006,'#e2d6c0').xf(T(WX+s*(WW/2-.008),WY,Z0-.06)),rbox(.045,WH-.02,.05,.012,TRIM).xf(T(WX+s*(WW/2-.036),WY,Z0-.045)))
    K.add('paint',rbox(WW+.30,.125,.065,.014,TRIM).xf(T(WX,y1+.062,Z0+.026)),rbox(WW+.38,.036,.115,.014,TRIM).xf(T(WX,y1+.138,Z0+.045)),rbox(WW,.030,.16,.006,'#e2d6c0').xf(T(WX,y1-.008,Z0-.06)),*[rbox(WW-.04,.045,.05,.012,TRIM).xf(T(WX,y,Z0-.045)) for y in (y0+.030,y1-.036)],rbox(.034,WH-.03,.040,.010,TRIM).xf(T(WX,WY,Z0-.045)),rbox(WW-.04,.034,.040,.010,TRIM).xf(T(WX,WY+.10,Z0-.045)),rbox(WW+.30,.042,.30,.014,TRIM).xf(T(WX,y0-.012,Z0+.075)),rbox(WW+.20,.085,.032,.010,TRIM).xf(T(WX,y0-.075,Z0+.014)))
    for s in (-1,1): K.add('drape',drape(.64,1.555,'#d8785e',s).xf(T(WX+s*(WW/2+.40),2.475,-1.885)))
    K.add('paint',tube([(WX-1.24,2.50,-1.90),(WX+1.24,2.50,-1.90)],.017,10,'#7a5240'),*[sphere(.036,14,10,'#7a5240').xf(T(WX+s*1.26,2.50,-1.90)) for s in (-1,1)],*[tube([(WX+s*1.10,2.50,-1.90),(WX+s*1.10,2.50,Z0)],.012,7,'#7a5240') for s in (-1,1)]); a=np.linspace(0,TAU,15); K.add('gold',*[tube(np.c_[np.full(15,WX+s*(WW/2+.40-.02-.60*q)),2.493+.024*np.sin(a),-1.90+.024*np.cos(a)],.0045,5,'#d8b060') for s in (-1,1) for q in np.linspace(0,1,8)])
    # the window seat: a bench with four panels, a buttoned cushion, three pillows
    a,b,h,f=SEAT; w=b-a; mx=(a+b)/2; d=f-Z0-.02; mz=(Z0+f)/2+.01; K.add('plank',rbox(w,.40,d-.03,.012,'#b08a68',True).xf(T(mx,0,mz-.015))); K.add('beam',rbox(w+.03,.035,d+.01,.012,'#a07a5a').xf(T(mx,.405,mz)),rbox(w+.02,.075,.03,.010,'#a07a5a',True).xf(T(mx,0,f-.020)))
    for i in range(4): c=a+w*(i+.5)/4; q=w/4-.055; K.add('beam',*[rbox(q,.045,.020,.006,'#c09a78').xf(T(c,y,f-.018)) for y in (.105,.355)]); K.add('plank',*[rbox(.045,.25,.020,.006,'#c09a78').xf(T(c+s*(q/2-.022),.23,f-.018)) for s in (-1,1)]); K.add('gold',sphere(.017,12,8,'#d0a050').xf(T(c+(q/2-.085)*(1 if i%2==0 else -1),.24,f-.012)))
    n1,n2=97,41; U,V=np.meshgrid(np.sin(np.linspace(-1,1,n1)*math.pi/2),np.sin(np.linspace(-1,1,n2)*math.pi/2),indexing='ij'); X=U*(w/2+.004); Z=V*(d/2+.006); c=np.array([w/8*(2*i-3) for i in range(4)]); tuft=np.exp(-(((X[...,None]-c)/.055)**2+(Z[...,None]/.055)**2)).sum(-1); Y=.424+.106*((1-np.abs(U)**26)*(1-np.abs(V)**12)).clip(0,1)**.5-.024*tuft; k=1-.02*np.abs(U)**20*np.abs(V)**8; K.add('weave',sheet(np.stack([mx+X*k,Y,mz+.012+Z*k],-1),col('#c8574c')*(1-.25*tuft)[...,None],(0,1,0))); K.add('paint',*[sphere(.013,10,7,'#f3e4cc').xf(T(mx+q,.510,mz+.012)@S(1,.5,1)) for q in c])
    e=lambda y,o: np.concatenate([np.array([(mx+sx*(w/2-.05)+math.cos(q)*(.05+o),y,mz+.012+sz*(d/2-.05)+math.sin(q)*(.05+o)) for q in np.linspace(q0,q0+math.pi/2,7)]) for sx,sz,q0 in ((1,1,0.),(-1,1,math.pi/2),(-1,-1,math.pi),(1,-1,1.5*math.pi))]+[np.array([(mx+w/2+o,y,mz+.012+d/2-.05)])]); K.add('weave',tube(e(.498,.002),.0080,7,'#f3e4cc'),tube(e(.432,.004),.0080,7,'#f3e4cc'))
    for x,z,yaw,c,tr,q in ((WX-1.02,-1.80,.30,'#e8b84a','#fff4dc',.44),(WX+.88,-1.86,-.10,'#3f8f94','#f3e4cc',.42),(WX+.86,-1.69,-.30,'#efe0c8','#c8574c',.36)): K.add('linen',pillow(q,q*.94,.19,c,tr,seed=int(x*10)).xf(T(x,h+q*.45,z)@RY(yaw)@RX(-.24)))
    # shelf, books, small treasures, paintings
    K.add('beam',rbox(1.34,.045,.27,.010,OAK).xf(T(-1.75,1.72,Z0+.14))); K.add('wood',*[extrude([np.array([(0,0),(0,-.20),(.03,-.20),(.21,-.02),(.21,0)])],.03,OAK,OAK).xf(T(-1.75+s*.50,1.70,Z0+.003)@RY(-math.pi/2)) for s in (-1,1)]); books(K,-2.36,-1.62,1.743,Z0+.13,4); K.add('paint',toyboat().xf(T(-1.46,1.743,Z0+.15)@RY(.25)@S(.92))); pot(K,T(-1.20,1.743,Z0+.14),.115)
    K.add('paint',painting(.50,.40,'boat').xf(T(-2.17,2.27,Z0+.03)),painting(.40,.50,'tree').xf(T(-1.50,2.36,Z0+.03)),painting(.44,.36,'tree').xf(T(2.62,2.02,Z0+.03)),painting(.36,.46,'boat').xf(T(2.02,2.10,Z0+.03)))
    # side table with a glazed lamp, a cup, a book
    L=T(-1.35,0,-1.45); K.add('wood',lathe([(0,0),(.055,0),(.050,.10),(.028,.16),(.036,.24),(.030,.36),(.042,.44),(.032,.52),(.060,.565),(0,.565)],22,OAK).xf(L),*[tube(bez([(0,.13,0),(math.cos(q)*.11,.13,math.sin(q)*.11),(math.cos(q)*.15,.03,math.sin(q)*.15),(math.cos(q)*.21,.012,math.sin(q)*.21)],9),np.linspace(.024,.015,9),8,OAK).xf(L) for q in np.radians((90,210,330))]); K.add('plank',lathe([(0,.560),(.235,.560),(.262,.575),(.268,.595),(.255,.612),(0,.612)],44,OAK).xf(L))
    K.add('glaze',lathe([(0,.612),(.088,.612),(.092,.628),(.050,.648),(.040,.668),(.078,.722),(.098,.785),(.084,.850),(.044,.900),(.026,.922),(.030,.935),(0,.935)],32,cols=['#2f7f86']*3+['#e8d8a8']+['#2f7f86']*2+['#4fa3a4']*2+['#2f7f86']*2+['#e8d8a8']*2).xf(L),lathe([(0,0),(.030,0),(.034,.055),(.036,.060),(.030,.058),(.026,.012),(0,.010)],20,'#e8986a').xf(L@T(.155,.612,.085)),tube(bez([(.034,.048,0),(.060,.050,0),(.058,.014,0),(.031,.014,0)],9),.0052,6,'#e8986a').xf(L@T(.155,.612,.085)@RY(-.6))); K.add('gold',cyl(.008,.008,.10,8,'#c89a4a').xf(L@T(0,.93,0))); K.add('paper',rbox(.17,.030,.125,.008,'#7a6ab8').xf(L@T(-.10,.628,.115)@RY(.35)),rbox(.155,.022,.115,.004,'#f6ead0',n=1).xf(L@T(-.096,.629,.119)@RY(.35)))
    # the bed
    bx=2.2; pf=lambda hs,hm: np.array([(-.72,0),(.72,0),(.72,hs)]+[(.72*math.cos(q),hs+(hm-hs)*math.sin(q)) for q in np.linspace(.08,math.pi-.08,17)]+[(-.72,hs)]); q=np.linspace(0,TAU,41)[:-1]; heart=np.c_[.062*np.sin(q)**3,.0039*(13*np.cos(q)-5*np.cos(2*q)-2*np.cos(3*q)-np.cos(4*q))]*1.15
    for z,hs,hm,post in ((-1.82,.86,1.06,1.06),(.72,.44,.56,.60)): K.add('plank',extrude([pf(hs,hm)]+([heart[::-1]+[0,.80]] if hm>.8 else []),.05,OAK,OAK).xf(T(bx,.08,z-.025))); K.add('beam',tube([(bx-.72+1.44*u,.08+hs+(hm-hs)*math.sin(math.pi*u)**.8,z) for u in np.linspace(0,1,19)],.032,10,'#9a6c50')); K.add('wood',*[lathe([(0,0),(.036,0),(.044,.05),(.034,.09),(.042,post*.5),(.034,post*.92),(.046,post*.95),(.030,post*.985),(.050,post+.035),(.044,post+.075),(.020,post+.098),(0,post+.102)],18,'#9a6c50').xf(T(bx+s*.735,0,z)) for s in (-1,1)])
    K.add('plank',*[rbox(.05,.20,2.50,.014,OAK).xf(T(bx+s*.725,.27,-.55)) for s in (-1,1)]); K.add('linen',rbox(1.42,.26,2.44,.08,'#f3ead8',True,n=4).xf(T(bx,.32,-.55)),rbox(1.47,.060,.26,.028,'#fff6e8',n=3).xf(T(bx,.592,-1.02)),quilt(bx-.745,bx+.745,-.94,.695,.588),pillow(.98,.52,.21,'#fff6e8','#e8d8bc',seed=3).xf(T(bx-.02,.70,-1.46)@RX(-math.pi/2+.34)),pillow(.46,.36,.15,'#e8986a','#fff4dc',seed=5).xf(T(bx-.34,.82,-1.42)@RY(.2)@RX(-.62))); K.add('fur',teddy().xf(T(bx+.27,.735,-1.33)@RY(-.42)@RX(-.10)))
    # on the floor: the rug, a doll's house like her own, blocks, a ball
    braid(K,1.18,['#3a5a8a','#e8d8b8','#c8574c','#f2c25a','#3f8f94'],T(.25,.002,.10),tw=.060)
    for k,m in TN.houses3()['home'][0].items(): K.add(k,m.xf(T(-2.42,.0,-1.60)@RY(.35)@S(.125)))
    for x,z,a,c,y in ((-.98,.62,.3,'#c8584a',0),(-.84,.70,-.2,'#e8b84a',0),(-.92,.655,.6,'#3f8f94',.13),(-1.16,.72,.9,'#7a6ab8',0)): K.add('paint',rbox(.125,.125,.125,.014,c,True,n=2).xf(T(x,y+.002,z)@RY(a)),*[rbox(.075,.075,.130,.004,'#f6ead0',n=1).xf(T(x,y+.065,z)@RY(a+q)) for q in (0,math.pi/2)])
    B=sphere(.13,32,22,'#fff0d8'); q=np.arctan2(B.V[:,2],B.V[:,0]); k=((q/TAU*6)%1); B.V[:,6:9]=np.where((k<.5)[:,None],col('#c8584a'),np.where((((q/TAU*3)%1)<.5)[:,None],col('#f2c25a'),col('#3f8f94'))); K.add('glaze',B.xf(T(-1.62,.13,.10)@RZ(.4)@RX(.5)))
    return K.done()
def pot(K,M,R=.085,leaves=True):
    """a clay pot, with a small bushy plant in it if leaves"""
    K.add('clay',lathe([(0,0),(R*.66,0),(R*.90,R*1.18),(R*1.02,R*1.18),(R*1.02,R*1.48),(R*.86,R*1.48),(R*.80,R*1.30),(0,R*1.30)],26,'#c86a48').xf(M)); K.add('soil',sphere(1,16,8,'#3f2a24').xf(M@T(0,R*1.26,0)@S(R*.80,R*.12,R*.80)))
    if leaves:
        r=rnd(8); u=np.linspace(0,1,7); v=np.linspace(-1,1,4); U,V=np.meshgrid(u,v,indexing='ij'); lf=sheet(np.stack([V*.30*np.sin(U*math.pi)**.8,U,.16*V*V*np.sin(U*math.pi)-.35*U*U],-1),(col('#4f9a68')*(1-U[...,None])+col('#8fce8a')*U[...,None])*(1-.18*(1-np.abs(V))[...,None]),(0,0,1)); I=[]; C=[]
        for i in range(70): e=r.uniform(.05,1.)**.6; I.append(M@T(0,R*1.25,0)@RY(r.uniform(0,TAU))@T(0,R*.9*(1-e*.4)*r.uniform(.3,1.2),R*.25*e)@RX(1.35*e)@S(R*r.uniform(.8,1.25))); C.append(jit('#ffffff',r,.12))
        K.add('drape',many(lf,rows(I,np.array(C)*1.)))
def shade():
    """the lamp's pleated shade, standing on y=0"""
    n=120; a=np.arange(n+1)/n*TAU; y=np.linspace(0,1,9); A,Y=np.meshgrid(a,y,indexing='ij'); R=(.215-.095*Y)*(1+.022*np.sin(A*30)); c=np.array([col(q) for q in ('#ffd890','#ffc878','#ffb45c','#f09a48')]); q=Y*3; i=np.minimum(q.astype(int),2); f=(q-i)[...,None]; C=(c[i]*(1-f)+c[i+1]*f)*(1+.10*np.sin(A*30))[...,None]; m=sheet(np.stack([np.cos(A)*R,Y*.262,np.sin(A)*R],-1),C); m.V[:,3:6]*=np.sign((m.V[:,3]*m.V[:,0]+m.V[:,5]*m.V[:,2])[:,None]+1e-9); b=np.arange(33)/32*TAU; m=merge([m]+[tube(np.c_[np.cos(b)*q,np.full(33,y),np.sin(b)*q],.006,6,c_) for q,y,c_ in ((.216,.003,'#ffe2a8'),(.121,.260,'#ffc070'))]); m.V[:,9]=1.; return m
# ------------------------------------------------------------------ the pop-up book: her own town, cut out of paper
PAPER=mat(namp=.10,nscale=30,nbump=.06,rim=.30,wrap=.40,trans=.35,flags=TWO)
PAGE=.055                             # the height of the open pages above the book's foot
def cut(pts,c,d=.012,side='#fff4e2'): return extrude([np.asarray(q,float) for q in (pts if isinstance(pts,list) else [pts])],d,c,side)
def circ(x,y,r,n=28,ph=0.): return ring(n,r,ph)+np.array([x,y])
def scal(w,h,n,a):
    """a strip with a scalloped upper edge: waves, hedges, roof tiles"""
    x=np.linspace(-w/2,w/2,n*10+1); return np.r_[np.c_[x,h+a*np.abs(np.sin((x+w/2)/w*n*math.pi))**.8],[(w/2,0),(-w/2,0)]][::-1]
def stack(*L):
    """layers of card: (mesh, height above the first)"""
    return merge([m.xf(T(0,0,z)) for m,z in L])
def _peak(x,w,h,c,snow=.34):
    """a mountain of two facets with a torn cap of snow"""
    a,b,t=np.array([x-w/2,0]),np.array([x+w/2,0]),np.array([x+.04*w,h]); m=np.array([x-.02*w,0]); L=lambda p,q,k: p+(q-p)*k; o=[(cut(np.array([a,b,t]),c),0.),(cut(np.array([m,b,t]),col(c)*.80,.006,col(c)*.80),.008)]
    if snow: k=1-snow; z=[L(a,t,k),L(a,t,k+.10)+(.030*w,-.02*h),L(m,t,k-.05),L(m,t,k+.12)+(.02*w,0),L(b,t,k-.02),t]; o+=[(cut(np.array(z),'#f4f6ff',.006),.014)]
    return [(g,z) for g,z in o]
def _leafy(x,y,r,c,n=11,a=.13,ph=0.): t=np.arange(n*8)/(n*8)*TAU; q=r*(1+a*(np.abs(np.sin(t*n/2+ph))**.8-.6)); return cut(np.c_[x+q*np.cos(t),y+q*np.sin(t)],c)
def _firs(x,h,c,z=0.):
    return [(cut(np.array([(x-.010,0),(x+.010,0),(x+.010,h*.2),(x-.010,h*.2)]),'#7a5038'),z)]+[(cut(np.array([(x-h*q,h*b),(x+h*q,h*b),(x,h*(b+.42))]),col(c)*(.88+.10*i)),z+.004*(i+1)) for i,(q,b) in enumerate(((.26,.14),(.21,.34),(.15,.56)))]
def _cottage(x,w,h,wall,roof,door,y=0.,z=0.,chim=True,lit=True):
    """a paper house with a scalloped roof and lit windows"""
    r=h*.62; o=[(cut(np.array([(x-w/2,y),(x+w/2,y),(x+w/2,y+h),(x,y+h+r*.86),(x-w/2,y+h)]),wall),z)]
    if chim: o.append((cut(np.array([(x+w*.20,y+h+r*.2),(x+w*.33,y+h+r*.2),(x+w*.33,y+h+r*.95),(x+w*.20,y+h+r*.95)]),'#a85a48'),z-.006))
    a=np.array([(x-w*.64,y+h-.02),(x,y+h+r)]); e=np.array([(x+w*.64,y+h-.02),(x,y+h+r)]); th=.24*r+.018; o.append((cut(np.array([a[0],a[0]+(0,-th*.2),(x,y+h+r-th),e[0]+(0,-th*.2),e[0],(x,y+h+r)]),roof),z+.008)); n=5
    for s in (-1,1):
        for k in range(n): u=(k+.5)/n; p=np.array([x+s*w*.64*(1-u),y+h-.02+(r+.02)*u]); o.append((cut(circ(p[0],p[1]-th*.42,th*.40,14),col(roof)*(1.10 if k%2 else .92),.004),z+.013))
    o+=[(cut(np.r_[[(x-w*.13,y),(x+w*.13,y),(x+w*.13,y+h*.44)],[(x+w*.13*math.cos(q),y+h*.44+w*.13*math.sin(q)) for q in np.linspace(.2,math.pi-.2,8)],[(x-w*.13,y+h*.44)]],door),z+.010),(cut(circ(x+w*.08,y+h*.28,.006,8),'#f2d48a'),z+.017)]
    for s in (-1,1): o+=[(cut(np.array([(x+s*w*.33-w*.11,y+h*.38),(x+s*w*.33+w*.11,y+h*.38),(x+s*w*.33+w*.11,y+h*.74),(x+s*w*.33-w*.11,y+h*.74)]),'#fff4dc'),z+.008),(cut(np.array([(x+s*w*.33-w*.082,y+h*.42),(x+s*w*.33+w*.082,y+h*.42),(x+s*w*.33+w*.082,y+h*.70),(x+s*w*.33-w*.082,y+h*.70)]),'#ffd25e'),z+.012),(cut(np.array([(x+s*w*.33-w*.010,y+h*.42),(x+s*w*.33+w*.010,y+h*.42),(x+s*w*.33+w*.010,y+h*.70),(x+s*w*.33-w*.010,y+h*.70)]),'#fff4dc',.004),z+.015)]
    return o
def doll(kind,h):
    """a paper figure of someone from the town: gran, mom, dad, the girl, the boy"""
    d=dict(dad=('#4a78b8','#e8b48c','#4a2c18'),mom=('#c8483f','#e8b48c','#7a3418'),girl=('#f2b233','#f2c4a0','#5a3018'),boy=('#58a86a','#8a5a3c','#1c1214'),gran=('#a678c4','#f2c8ac','#d8d4e0'))[kind]; coat,skin,hair=d; o=[]; skirt=kind in ('mom','girl','gran'); q=lambda P,c,z,t=.008: o.append((cut(np.asarray(P,float)*h,c,t),z))
    for s in (-1,1): q([(s*.05,0),(s*.15,0),(s*.15,.16),(s*.05,.16)][::s],'#3a3350' if kind!='boy' else '#4a5a92',-.004); q(circ(s*.115,.012,.058,12)*[1,.62],'#4a3022',.002); q([(s*.20,.60),(s*.30,.57),(s*.47,.36),(s*.39,.31),(s*.20,.46)][::s],col(coat)*.90,-.006); q(circ(s*.445,.315,.055,12),skin,-.002)
    q([(-.33,.10),(.33,.10),(.20,.62),(-.20,.62)] if skirt else [(-.25,.12),(.25,.12),(.21,.62),(-.21,.62)],coat,.004)
    if kind=='gran': q([(-.17,.12),(.17,.12),(.12,.46),(-.12,.46)],'#f6ead8',.011)
    if kind in ('mom','girl','dad'): q([(-.17,.555),(.17,.555),(.15,.64),(-.15,.64)],dict(mom='#f6e2c0',girl='#2f9a94',dad='#f2c25a')[kind],.013)
    for y in (.24,.34,.44): 
        if kind!='gran': q(circ(0,y,.018,8),'#fff4dc',.012,.004)
    q(circ(0,.80,.205),hair if kind not in ('dad','boy') else skin,-.001) if kind!='boy' else q((lambda t: np.c_[(.225+.022*np.cos(t*11))*np.cos(t),.83+(.215+.022*np.cos(t*11))*np.sin(t)])(np.arange(66)/66*TAU),hair,-.001)
    if kind=='girl': [q(circ(s*(.215+.012*i),.72-.075*i,.045-.004*i,10),hair,.002+.001*i) for s in (-1,1) for i in range(4)]; [q(circ(s*.262,.435,.030,8),'#c8402f',.008) for s in (-1,1)]
    if kind=='mom': q([(-.225,.62),(.225,.62),(.235,.86),(-.235,.86)],hair,.000)
    if kind=='gran': q(circ(0,1.02,.075,14),hair,.000)
    q(circ(0,.775,.180)*[1.,1.],skin,.010); a=np.linspace(.12,math.pi-.12,15); lo=dict(dad=.86,mom=.86,girl=.87,boy=.88,gran=.87)[kind]
    q(np.r_[np.c_[.192*np.cos(a),.785+.205*np.sin(a)],[(-.19,.80),(-.10,lo+.03),(0,lo-.005 if kind!='mom' else lo+.05),(.10,lo+.03),(.19,.80)]],hair,.016)
    for s in (-1,1): q(circ(s*.070,.775,.021,12),'#2a1a22',.017,.004); q(circ(s*.076,.783,.0065,8),'#ffffff',.020,.003); q(circ(s*.112,.725,.030,12),'#f08a80',.016,.003)
    b=np.linspace(math.pi*1.18,math.pi*1.82,9); q(np.r_[np.c_[.060*np.cos(b),.735+.050*np.sin(b)],np.c_[.050*np.cos(b[::-1]),.742+.040*np.sin(b[::-1])]],'#8a3a34',.017,.004)
    if kind=='dad': q([(-.062,.722),(0,.712),(.062,.722),(.035,.750),(0,.742),(-.035,.750)],hair,.019,.004)
    if kind=='gran':
        for s in (-1,1): t=np.linspace(0,TAU,25); o.append((tube(np.c_[(s*.074+.050*np.cos(t))*h,(.775+.050*np.sin(t))*h,np.full(25,.022)],.0016,5,'#7a5a86'),0.))
    return stack(*o)
def popups():
    """[(mesh, x, y, z, song second it stands up, kind)]: the town of the map, from the mountains at the back to the flowers in front"""
    o=[]; add=lambda L,x,z,t,kind='hinge',y=0.: o.append((stack(*L) if isinstance(L,list) else L,x,y,z,t,kind)); m=np.array
    far=[p for a in ((-.74,.46,.44),(-.40,.52,.60),(.02,.56,.50),(.40,.54,.63),(.76,.44,.46)) for p in [(g,z-.012) for g,z in _peak(*a,'#8f9fd8')]]; near=[p for a in ((-.60,.44,.34),(-.18,.46,.40),(.22,.44,.36),(.60,.46,.42)) for p in [(g,z+.010) for g,z in _peak(*a,'#6f82c4',.26)]]; add(far+near,0.,-.50,94.74)
    x=np.linspace(-.92,.92,61); hy=lambda x: .13+.045*np.sin(x*5.2+.6)+.03*np.sin(x*9.); hill=np.r_[[(-.92,0),(.92,0)],np.c_[x,hy(x)][::-1]]; add([(cut(hill,'#5aa88a'),0.)]+[p for a,h in ((-.86,.17),(-.74,.21),(.04,.18),(.15,.22),(.26,.17),(.56,.17),(.88,.20)) for p in [(g.xf(T(0,float(hy(a))-.02,0)),z-.012) for g,z in _firs(a,h,'#2f7a68')]],0.,-.41,95.20)
    # Tree Hill: the hump with its winding path, and the great tree with its lights
    a=np.linspace(0,math.pi,41); hump=np.c_[.40*np.cos(a),.175*np.sin(a)**.80]; path=lambda y0,y1,x0,x1,w: np.r_[np.c_[np.linspace(x0,x1,12),y0+(y1-y0)*np.linspace(0,1,12)**1.2],np.c_[np.linspace(x1,x0,12),w+y0+(y1-y0)*np.linspace(1,0,12)**1.2]]; r=rnd(5); H=[(cut(hump,'#6fb878'),0.),(cut(path(.012,.060,-.20,.22,.022),'#f3e4c0',.005),.010),(cut(path(.112,.066,-.10,.21,.018)[::-1],'#f3e4c0',.005),.010),(cut(path(.108,.160,-.09,.03,.014),'#f3e4c0',.005),.010)]+[(cut(circ(r.uniform(-.30,.30),r.uniform(.015,.10),.0085,7),['#f7b0c4','#ffd25e','#ffffff'][i%3],.004),.012) for i in range(20)]
    tr=[(cut(m([(-.075,0),(-.03,.022),(0,.006),(.035,.022),(.080,0),(.040,.070),(.033,.17),(.085,.270),(.066,.284),(.022,.225),(.014,.330),(-.014,.330),(-.020,.220),(-.075,.285),(-.090,.268),(-.034,.165),(-.040,.070)]),'#8a5a3a'),0.)]; lay=((-.17,.33,.115,'#3f9a6a',-.006),(.17,.33,.115,'#3f9a6a',-.006),(0,.47,.150,'#3f9a6a',-.006),(-.105,.405,.120,'#4fae78',.008),(.110,.410,.120,'#4fae78',.010),(0,.505,.115,'#66c48c',.016),(-.045,.355,.090,'#5fbd84',.022),(.070,.350,.080,'#5fbd84',.024)); tr+=[(_leafy(x,y,q,c,11+i%3,.13,i),z) for i,(x,y,q,c,z) in enumerate(lay)]
    for i in range(34): x_,y_,q,_,z=lay[r.randint(8)]; b=r.uniform(0,TAU); e=r.uniform(.1,.85)*q; tr.append((cut(circ(x_+e*math.cos(b),y_+e*math.sin(b),.0105,10),(1.35,1.02,.42),.005,(1.3,.95,.4)),z+.014))
    add(H,-.44,-.30,95.43); add(tr,-.44,-.29,95.65,y=.165)
    # her house with its fence, then the neighbours, the meeting house and the windmill
    fence=[(cut(m([(x-.010,0),(x+.010,0),(x+.010,.050),(x,.062),(x-.010,.050)]),'#fff8ea',.005),.030) for x in np.r_[np.linspace(-.20,-.06,6),np.linspace(.06,.20,6)]]+[(cut(m([(a,y),(b,y),(b,y+.009),(a,y+.009)]),'#fff8ea',.004),.026) for a,b in ((-.205,-.05),(.05,.205)) for y in (.016,.036)]
    add(_cottage(0,.26,.17,'#f3e4c8','#c8483f','#2f8f8a')+[(_leafy(-.16,.030,.042,'#4fae78',7),.020),(_leafy(.17,.026,.036,'#5fbd84',7),.020)]+fence,-.03,-.13,96.10)
    ch=[(cut(m([(-.085,0),(.085,0),(.085,.15),(0,.235),(-.085,.15)]),'#f0ead8'),0.),(cut(m([(-.108,.142),(0,.252),(.108,.142),(.108,.166),(0,.276),(-.108,.166)][::-1]),'#5a6a9a'),.008),(cut(m([(-.034,.18),(.034,.18),(.034,.34),(-.034,.34)]),'#fff6e4'),.012),(cut(m([(-.046,.335),(.046,.335),(0,.485)]),'#5a6a9a'),.018),(cut(np.r_[[(-.024,0),(.024,0),(.024,.075)],[(.024*math.cos(q),.075+.030*math.sin(q)) for q in np.linspace(.2,math.pi-.2,8)],[(-.024,.075)]],'#8a5a3a'),.012),(cut(circ(0,.285,.017,14),'#ffd25e',.005),.020)]+[(cut(np.r_[[(s*.052-.013,.05),(s*.052+.013,.05),(s*.052+.013,.105)],[(s*.052+.013*math.cos(q),.105+.016*math.sin(q)) for q in np.linspace(.2,math.pi-.2,6)],[(s*.052-.013,.105)]],'#ffd25e',.005),.010) for s in (-1,1)]; add(ch,.235,-.27,96.33)
    add(_cottage(-.10,.19,.13,'#cfe0e8','#7a5a8a','#c8503f')+_cottage(.115,.18,.14,'#f0c8b8','#4f7a94','#e0a53a',z=.004),.60,-.31,96.56); add([(cut(m([(-.062,0),(.062,0),(.040,.24),(-.040,.24)]),'#f3ead8'),0.),(cut(m([(-.052,.232),(.052,.232),(0,.315)]),'#b8523f'),.008),(cut(m([(-.018,0),(.018,0),(.018,.06),(-.018,.06)]),'#7a4a3a'),.008),(cut(circ(0,.150,.014,12),'#ffd25e',.005),.009)],.85,-.36,96.78); add(stack(*[(cut((m([(-.007,0),(.007,0),(.007,.175),(-.007,.175)])@m([[math.cos(q),math.sin(q)],[-math.sin(q),math.cos(q)]])),'#8a5a3a',.005),0.) for q in np.arange(4)*math.pi/2],*[(cut((m([(.007,.045),(.050,.045),(.050,.170),(.007,.170)])@m([[math.cos(q),math.sin(q)],[-math.sin(q),math.cos(q)]])),'#fff4dc',.005),.002) for q in np.arange(4)*math.pi/2],(cut(circ(0,0,.013,10),'#c8483f',.006),.008)),.85,-.335,96.78,'sails',.242)
    # sun and clouds on threads
    ray=lambda n,a,b: np.concatenate([np.array([(a*math.cos(q),a*math.sin(q)),(b*math.cos(q+TAU/2/n),b*math.sin(q+TAU/2/n))]) for q in np.arange(n)/n*TAU]); add([(cut(ray(16,.150,.100),'#ffb63e'),0.),(cut(ray(16,.118,.092),'#ffd25e'),.006),(cut(circ(0,0,.082),'#ffe59a'),.012)],-.64,-.46,96.56,'hang',1.14)
    for x_,y_,t_,q in ((-.21,1.26,96.8,.95),(.15,1.02,97.0,.72),(.90,1.06,97.1,.80)): add([(cut(circ(a*q,b*q,c*q),k),z) for a,b,c,k,z in ((-.085,0,.050,'#e8eefa',0.),(.088,-.004,.052,'#e8eefa',0.),(0,.022,.074,'#fffaf0',.005),(-.045,-.010,.046,'#fffaf0',.010),(.048,-.012,.048,'#fffaf0',.012))],x_,-.38,t_,'hang',y_)
    # the lake: waves, dock, boat
    foam=lambda w,h,n,a,c: [(cut(scal(w,h,n,a),c),0.),(cut(np.r_[scal(w,h,n,a)[2:],(scal(w,h,n,a)[2:]-[0,.012])[::-1]],'#e8f4fa',.004),.009)]; add(foam(.95,.080,7,.030,'#3f7fc0'),.44,-.10,97.0,'wave'); add([(cut(m([(-.17,.072),(-.118,0),(.118,0),(.182,.092),(.05,.062),(-.05,.060)]),'#b0633a'),0.),(cut(m([(-.155,.056),(.166,.070),(.176,.084),(.05,.056),(-.05,.054),(-.166,.066)]),'#e8c088',.005),.008),(cut(m([(-.008,.06),(.008,.06),(.007,.40),(-.007,.40)]),'#6a4028'),0.),(cut(m([(.016,.092),(.148,.118),(.016,.372)]),'#fff4e0'),.006),(cut(m([(.016,.180),(.118,.184),(.102,.214),(.016,.214)]),'#e8785a',.004),.012),(cut(m([(-.016,.102),(-.016,.335),(-.126,.122)]),'#f2d8a8'),.006),(cut(m([(0,.398),(.078,.424),(0,.450)]),'#d8584a'),0.)],.46,-.04,97.45,'ship',.085); add(foam(.95,.060,8,.026,'#5aa0d8'),.44,.02,97.0,'wave2'); add(foam(.95,.040,9,.022,'#8ac4ec'),.44,.10,97.0,'wave')
    dk=[(cut(m([(-.17,.050),(.10,.050),(.10,.066),(-.17,.066)]),'#a8744a'),0.)]+[(cut(m([(x-.008,0),(x+.008,0),(x+.008,.092),(x-.008,.092)]),'#8a5a3a',.008),.006) for x in (-.15,-.03,.09)]; add(dk,.02,.09,97.23)
    for i,(k,h) in enumerate((('dad',.31),('mom',.29),('girl',.225),('boy',.215),('gran',.27))): add(doll(k,h),-.78+.172*i,.24+.012*(i%2),97.91+.23*i)
    for i in range(9):
        x_=(-.86+.125*i) if i<5 else .20+.19*(i-5); t=np.arange(40)/40*TAU; c=['#f7b0c4','#ffd25e','#ff9a7a','#c9a8ea'][i%4]; add([(cut(m([(-.005,0),(.005,0),(.005,.085),(-.005,.085)]),'#4f9a5f',.006),0.),(cut(m([(0,.022),(.034,.050),(.012,.054)]),'#6fbf74',.005),.003),(cut(np.c_[(.031+.012*np.cos(t*5))*np.cos(t),.108+(.031+.012*np.cos(t*5))*np.sin(t)],c),.004),(cut(circ(0,.108,.012,10),'#fff0b8',.005),.011)],x_,.42+.02*(i%2),95.40+.2*i)
    return o
def bookleaf(side):
    """one half of the open book, its spine on x=0: cover, a block of pages, the printed ground of the town"""
    s=side; P=[rbox(.985,.026,1.24,.010,'#23607a').xf(T(s*.492,-.018,0)),rbox(.030,.034,1.24,.012,'#1c4c62').xf(T(s*.012,-.018,0))]+[rbox(.950-.005*k,.0095,1.165-.005*k,.003,'#fff2d8' if k%2 else '#eddcb8').xf(T(s*(.480-.0015*k),.001+.0098*k,0)) for k in range(5)]+([rbox(.046,.040,1.150,.012,'#eddcb8').xf(T(0,.018,0))] if s>0 else []); F=lambda q,c,y,d=.004: cut(np.asarray(q,float),c,d).xf(T(0,y,0)@RX(-math.pi/2)); cl=lambda q: np.c_[np.clip(q[:,0]*s,0,.935)*s,np.clip(q[:,1],-.565,.565)]
    P.append(F(cl(np.array([(-.94,-.56),(.94,-.56),(.94,.56),(-.94,.56)]))[::1],'#b8dca8',.0475)); a=np.arange(60)/60*TAU
    if s>0: P+=[F(np.c_[np.clip(.46+.50*np.cos(a),.02,.93),-.02+.235*np.sin(a)+.02*np.sin(a*5)],'#e8dcb0',.0500),F(np.c_[np.clip(.46+.47*np.cos(a),.03,.93),-.02+.205*np.sin(a)+.02*np.sin(a*5)],'#7fbce4',.0525)]
    else: x=np.linspace(-.90,-.02,30); w=lambda x: -.20+.05*np.sin(x*7); P.append(F(np.r_[np.c_[x,w(x)-.028],np.c_[x[::-1],w(x[::-1])+.028]],'#f3e4c0',.0500))
    r=rnd(40+s); P+=[F(circ(s*r.uniform(.04,.90),r.uniform(-.53,-.27) if s>0 else r.uniform(-.53,.50),.007,6),['#8fc488','#f7e0a0','#f7c4d0'][i%3],.0505,.003) for i in range(46)]; return merge(P)
def bookcover2():
    """the front of the closed book, lying at the back of its left leaf: a frame, a tree with its lights, a hill"""
    g='#e6b45c'; F=lambda q,c,d=.004: extrude([np.asarray(q,float)],d,c,c).xf(T(0,-.0325,0)@RX(math.pi/2)); a=np.arange(40)/40*TAU; P=[]; Q=[]; X=-.50
    for x0,x1,z0,z1 in ((-.90,-.10,-.545,-.530),(-.90,-.10,.530,.545),(-.90,-.885,-.545,.545),(-.115,-.10,-.545,.545)): P.append(F([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],g))
    Q+=[F(np.c_[X+.26*np.cos(np.linspace(0,math.pi,25)),-.30+.09*np.sin(np.linspace(0,math.pi,25))],g),F([(X-.035,-.23),(X+.035,-.23),(X+.022,.06),(X-.022,.06)],g)]+[F(np.c_[X+x+q*np.cos(a),y+q*np.sin(a)],g) for x,y,q in ((-.13,.06,.095),(.13,.06,.095),(0,.19,.125),(0,.05,.10))]; return merge(P+[m.xf(T(X,0,0)@RY(math.pi)@T(-X,0,0)) for m in Q])
