"""The one map. Every outdoor shot of the film stands somewhere on it, so the hill, the tree, the streets and the lake are always where they were.

World axes in metres: +x east, +z south, y up. The great tree stands at (0,0) on Tree Hill, whose flat top is y=0. The town lies 8 m lower, round
the hill and down Main Street to the lake in the south. A shot keeps its own coordinates (its stage is flat at y=0) and says where on the map that
stage is and which way it is turned: P=place('dock'); draw(s,P,...) then puts the whole town round it."""
from film import *
from world import _renorm
import village as VG, landmarks as LM
from village import MATS,put,Kit,merge,many,rows,TWO,SOFTN,xfi as _xfi
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline,RegularGridInterpolator
LOW=-8.; WATER=-10.2; GS=4.4; YOUNG=2.2      # height of the streets, of the lake; size of the great tree, and of the young one that broke the old tower
HOME=(47.,41.,.80)                # the girl's house: where, and which way its door looks
def _s(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def lake(x,z): """below 1 on the water, above 1 on land"""; a=np.arctan2((z-242.)/92.,x/190.); return np.hypot(x/190.,(z-242.)/92.)/(1+.045*np.sin(3*a+1)+.03*np.sin(5*a+2)+.02*np.sin(9*a))
STREAM=np.array([(-190,-215),(-140,-150),(-104,-100),(-80,-45),(-73,10),(-62,52),(-50,91),(-56,122),(-55.2,138.7),(-50.6,150),(-42,167)],float)
def _smooth(P,n): P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; c=CubicSpline(L,P); return c(np.linspace(0,L[-1],n))
_stT=cKDTree(_smooth(STREAM,700))
SPRING=np.array([(-222,-388),(-212,-360),(-196,-331),(-200,-304),(-214,-276),(-212,-246)],float)     # the same stream higher up: it winds down over the slope at the foot of the mountains
def _upper(n=90):
    """the middle of the stream above the valley; it runs into STREAM without a bend"""
    P=_smooth(STREAM,700); Q=np.r_[SPRING,P[:1]]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]; e=P[1]-P[0]; return CubicSpline(L,Q,bc_type=((2,np.zeros(2)),(1,e/np.linalg.norm(e))))(np.linspace(0,L[-1],n))
_upT=cKDTree(_upper())
def river(x,z): """distance from the middle of the river that comes down from the eastern pass into the lake"""; return np.where(x>150,np.abs(z-(242-.10*(x-190)-22*np.sin((x-190)*.011))),999.)
def H(x,z):
    """height of the ground"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); r=np.hypot(x,z); h=LOW*_s(17,46,r); q=_s(118,235,np.hypot(x*.9,z-30)); h=h+q*(9.*(fbm(x*.0085+3,z*.0085,0*x,3)-.40))+.22*(1-q)*_s(56,75,r)*np.sin(x*.11+1)*np.sin(z*.10)
    h=h+5.2*np.exp(-((x+105)**2+(z-60)**2)/(2*21.**2)); h=h+30*_s(235,430,np.hypot(x*.92,z-70))**1.6
    d=_stT.query(np.c_[x.ravel(),z.ravel()])[0].reshape(x.shape); L=lake(x,z); h=h-1.5*np.exp(-(d/(3.4+3.4*_s(1.16,.99,L)))**4)*(r>30)   # the bed of the stream opens towards the lake
    b=_s(1.055,.93,L); h=h*(1-b)+(WATER-1.8)*b; rv=river(x,z); b=_s(30,14,rv); return h*(1-b)+np.minimum(h,WATER-1.6)*b
def h1(x,z): return float(H(np.array([x]),np.array([z]))[0])
# ------------------------------------------------------------------ roads
def arm(k,r):
    """the seven footpaths that wind up Tree Hill: x,z of path k at distance r from the tree"""
    r=np.asarray(r,float); th=np.pi/2+k*TAU/7+1.25*(r-50.5)/38.5*(-1)+.10*np.sin(r*.22+k); return np.cos(th)*r,np.sin(th)*r
_rg=np.linspace(0,TAU,73)
HM=np.array([math.sin(HOME[2]),math.cos(HOME[2])]); HP=np.array(HOME[:2])
ROADS=[('main',[(0,46.5),(0,75),(0,110),(0,146)],6.6,'cobble'),('ring',list(zip(np.cos(_rg)*50.5,np.sin(_rg)*50.5)),4.4,'cobble'),('quay',[(-104,126),(-84,134),(-50,139.5),(0,140.5),(50,139.5),(84,134),(104,127)],4.6,'cobble'),
 ('west',[(-22.6,86.6),(-31,89.6),(-44,91.5),(-56,90.5),(-76,82),(-92,72),(-99,66)],4.0,'cobble'),('east',[(26.4,93),(36,93),(46,93),(70,91),(98,87),(130,76),(172,62),(225,50),(290,52),(360,60)],3.8,'lane'),('north',[(0,-50),(-4,-74),(2,-105),(16,-140),(10,-180),(-14,-215)],3.4,'lane'),
 ('orchard',[(48,-16),(66,-26),(84,-46),(96,-78),(92,-112)],2.8,'lane'),('pine',[tuple(HP+HM*q+np.array([HM[1],-HM[0]])*o) for q,o in ((4.4,1.31),(9.,1.0),(18,-1.6),(28,1.6),(39,-1.4),(50,1.2),(60,.5))],1.9,'lane'),('shorewest',[(-102.5,126.3),(-111,122.8),(-117.5,115.5),(-120.4,109.2)],2.6,'lane'),('shoreeast',[(102.5,127.2),(118,121.8),(133,111.6),(142.3,101.2)],2.6,'lane'),
 ('homelane',[tuple(HP+HM*8.4+np.array([HM[1],-HM[0]])*1.2),(43.5,51.5),(37.5,48.5),(33.,40.)],1.9,'lane')]
for _k in range(7): _r=np.linspace(50.5,12.,14); ROADS.append((f'arm{_k}',list(zip(*arm(_k,_r))),2.0,'path'))
def _roadpts(): return {n:(_smooth(P,max(int(np.linalg.norm(np.diff(np.array(P,float),axis=0),axis=1).sum()/1.1),8)),w,k) for n,P,w,k in ROADS}
def roadtree(): 
    """distance to the edge of the nearest road"""
    R=memo('town_roads',_roadpts); return memo('town_roadtree',lambda:(cKDTree(np.concatenate([p for p,_,_ in R.values()])),np.concatenate([np.full(len(p),w/2) for p,w,_ in R.values()])))
def roaddist(x,z,skip=None): t,w=roadtree(); d,i=t.query(np.c_[np.ravel(x),np.ravel(z)],k=3); return (d-w[i]).min(1)
def _doorlane():
    """in the green seasons the lane from Pine Wood runs on to her doorstep; under the snow it ends before it"""
    P=memo('town_roads',_roadpts)['pine'][0]; return _smooth(np.r_[[HP+HM*q+np.array([HM[1],-HM[0]])*o for q,o in ((3.46,-1.31),(4.5,-1.20),(6.5,.22),(8.3,.86))],P[(P-HP)@HM>9.5]],56)
def doordist(x,z):
    """distance to the edge of the part of that lane that is new, the last seven metres to her door"""
    t=memo('town_doortree',lambda:cKDTree(np.array([p for p in _smooth(memo('town_doorlane',_doorlane),400) if (p-HP)@HM<10.5]))); return t.query(np.c_[np.ravel(x),np.ravel(z)])[0]-.95
# ------------------------------------------------------------------ houses
CREAM,PINK,BLUE,SAGE,SAND,LILAC,WHITE='#f0e2cc','#e6c3b2','#b9cfd2','#cfd8b8','#ead2a8','#cdbfda','#f6f0e4'
KINDS=dict(bakery=dict(w=5.3,d=4.6,h=2.6,up=2.3,rh=2.8,wall=CREAM,roof='#b8523f',timber=True,shop='bakery',shut='#3f7a6a',dc='#c8503f',seed=2),books=dict(w=5.5,d=4.6,h=2.7,up=2.3,rh=2.3,ridge='x',wall=BLUE,roof='#6a5488',shop='books',shut='#8a3f4a',dc='#8a3f4a',seed=4,awn=('#8a3f5a','#fff2dc')),
 toys=dict(w=5.2,d=4.4,h=2.6,up=2.1,rh=3.0,wall=SAND,roof='#3f7f7a',timber=True,trim='#5a4038',shop='toys',shut='#c8503f',dc='#e0a53a',seed=6,awn=('#e0a53a','#fff2dc')),flowers=dict(w=5.0,d=4.4,h=2.7,rh=2.9,wall=PINK,roof='#8a5a78',shop='flowers',shut='#4f8f6a',dc='#4f8f6a',seed=8,awn=('#5fa878','#fff2dc'),ivy=True),
 tea=dict(w=5.4,d=4.6,h=2.6,up=2.2,rh=2.4,ridge='x',wall=SAGE,roof='#c27a3e',shop='tea',shut='#2f6f8a',dc='#2f6f8a',seed=10,awn=('#3f8fb0','#fff2dc')),clocks=dict(w=4.7,d=4.4,h=2.7,up=2.4,rh=3.2,wall=WHITE,roof='#4a5f86',timber=True,trim='#4a3a3a',shop='clocks',shut='#6a5488',dc='#6a5488',seed=12,awn=('#6a5ea8','#fff2dc')),
 fruit=dict(w=5.4,d=4.4,h=2.7,rh=2.6,ridge='x',wall=CREAM,roof='#a8483a',shop='fruit',shut='#3f7f5a',dc='#3f7f5a',seed=14,awn=('#e8704a','#fff2dc')),
 c1=dict(w=5.4,d=4.6,h=2.6,rh=2.7,ridge='x',wall='#fff6e8',roof='#c8c0c0',shut='#4f8fa0',dc='#e0a53a',seed=3,ivy=True),c2=dict(w=4.7,d=5.0,h=2.6,rh=3.0,wall='#fff6e8',roof='#c8c0c0',shut='#c8604a',dc='#2f7f8a',seed=5),c3=dict(w=5.2,d=4.8,h=2.6,up=2.3,rh=2.7,wall='#fff6e8',roof='#c8c0c0',timber=True,dc='#8a3f4a',seed=7),c4=dict(w=6.2,d=4.8,h=2.6,rh=2.8,ridge='x',wall='#fff6e8',roof='#c8c0c0',timber=False,dc='#3f7f5a',shut='#7a9a5a',seed=9),
 c5=dict(w=4.6,d=4.6,h=2.6,up=2.2,rh=3.1,wall='#fff6e8',roof='#c8c0c0',dc='#c8503f',shut='#6a5488',seed=11),c6=dict(w=5.0,d=5.0,h=2.7,rh=3.0,wall='#fff6e8',roof='#c8c0c0',timber=True,dc='#e0a53a',seed=13,ivy=True),home=dict(w=5.9,d=4.92,h=2.75,rh=3.3,wall='#f0e2cc',roof='#b8483a',dc='#2f8f8a',shut='#2f8f8a',dx=-1.31,dw=.96,dh=1.98,hole=True,seed=1,ivy=True))
WTINT=[CREAM,PINK,BLUE,SAGE,SAND,LILAC,WHITE,'#e8b8a0','#d8e0e0']; RTINT=['#b8523f','#3f6f86','#8a4a5e','#c27a3e','#4f6f58','#6a5488','#a8483a','#5a7a90']
def _houses():
    """[(kind,x,z,yaw,wall tint,roof tint)]: the whole town, house by house"""
    r=rnd(77); L=[]; hx=math.pi/2
    def add(k,x,z,a,w=None,q=None): L.append((k,float(x),float(z),float(a),w,q))
    pick=lambda:(['c1','c2','c3','c4','c5','c6'][r.randint(6)],WTINT[r.randint(len(WTINT))],RTINT[r.randint(len(RTINT))])
    def row(z0,z1,side,names=None,gap=.75,front=5.9):
        """houses along Main Street: side -1 west, 1 east; from z0 towards z1"""
        z=z0; i=0; d=1 if z1>z0 else -1
        while True:
            if names is not None:
                if i>=len(names): break
                k,wt,rt=names[i],None,None
            else: k,wt,rt=pick()
            w=KINDS[k]['w']; 
            if (z+d*w-z1)*d>.6: break
            add(k,side*(front+KINDS[k]['d']/2+(KINDS[k].get('up',0)>0)*.22),z+d*w/2,-side*hx,wt,rt); z+=d*(w+gap*r.uniform(.7,1.3)); i+=1
    row(84.2,56,-1,('bakery','toys','flowers','clocks','books'),.60); row(83.6,56,1,('tea','fruit','c3','c5','c6'),.7); L[-1]=L[-1][:4]+(PINK,'#3f6f86'); L[-2]=L[-2][:4]+(BLUE,'#8a4a5e'); L[-3]=L[-3][:4]+(SAND,'#4f6f58')
    row(103.5,136.5,-1); row(103.5,136.5,1)
    for x,k,w,q in ((14.4,'c1',SAGE,'#c27a3e'),(20.9,'c3',WHITE,'#6a5488')): add(k,x,81.6,0,w,q)                       # north side of the square
    for x,k,w,q in ((13.2,'c5',CREAM,'#3f6f86'),(19.0,'c4',PINK,'#a8483a'),(25.6,'c2',BLUE,'#8a4a5e')): add(k,x,104.6,math.pi,w,q)                                 # south side
    add('c6',29.6,86.2,-hx,LILAC,'#4f6f58'); add('c1',29.8,99.6,-hx,WHITE,'#c27a3e')
    # round the foot of the hill, looking at the tree
    for a in np.radians([18,-2,-20,-52,-68,-112,-130,-150,-170,172,152,134,118]):
        k,w,q=pick(); R=54.2+KINDS[k]['d']/2+r.uniform(0,1.4); add(k,math.cos(a)*R,math.sin(a)*R,math.atan2(-math.cos(a),-math.sin(a))+r.uniform(-.08,.08),w,q)
    # along the shore, looking at the lake
    for x in (-80,-69,-47,-37.6,-28.4,-18.8,18.8,28.6,39.,49.5,60,71.5): k,w,q=pick(); zr=float(np.interp(x,[-104,-84,-50,0,50,84,104],[126,134,139.5,140.5,139.5,134,127])); add(k,x,zr-3.6-KINDS[k]['d']/2,.0+(-1 if x>0 else 1)*.0-.14*(x/72)**3*-1,w,q)
    # West Lane, East Lane, North Lane
    for x,s in ((-30,-1),(-38,1),(-66,-1),(-72,1),(-84,1)): k,w,q=pick(); zr=float(np.interp(-x,[3,24,44,56,76,92,99],[93,93,91.5,90.5,82,72,66])); add(k,x,zr+s*(3.0+KINDS[k]['d']/2),0. if s<0 else math.pi,w,q)
    for x,s in ((40.5,-1),(39,1),(50,1),(61,1),(74,1)): k,w,q=pick(); zr=float(np.interp(x,[3,24,46,70,98],[93,93,93,91,87])); add(k,x,zr+s*(3.0+KINDS[k]['d']/2),0. if s<0 else math.pi,w,q)
    for z,s in ((-66,1),(-78,-1),(-92,1),(-108,-1),(-124,1)): k,w,q=pick(); xr=float(np.interp(-z,[50,74,105,140],[0,-4,2,16])); add(k,xr+s*(3.0+KINDS[k]['d']/2),z,-s*hx,w,q)
    # back lanes behind the shops
    for x,z,a in ((-24,66,-.2),(-22.5,76,.1),(-34,72,.5),(-24.5,108,2.9),(-23.5,118,3.3),(-35,114,2.6),(-36,125,3.2),(23.5,66,.2),(27,115,3.0),(35,107,2.7),(37,119,3.3),(48,112,3.5),(26,125,3.1),(-46,104,2.2),(-47,74,.9)): k,w,q=pick(); add(k,x,z,a,w,q)
    for x,z,a in ((-67,-66,1.0),(-118,-22,1.6),(-132,38,1.9),(112,-60,-1.3),(124,-14,-1.6),(146,96,-2.4),(-124,104,2.4),(60,-128,-.4),(-40,-138,.5)): k,w,q=pick(); add(k,x,z,a,w,q)   # farms
    add('home',HOME[0],HOME[1],HOME[2]); return L
SPECIAL=dict(chapel=(-16.2,93.6,math.pi/2),school=(12.5,-72.,-math.pi/2+.1),mill=(-105.,60.,1.15),fountain=(14.2,93.,0.),bridge=(-51.2,91.0,.16),bridge2=(-55.2,138.7,-.11))
def _models():
    M={k:[VG.cottage(**v,lod=l) for l in range(3)] for k,v in KINDS.items()}; return M
def houses3(): return memo('town_models',_models)
def houselist(): return memo('town_houses',_houses)
def _backs():
    out={}
    for k,v in KINDS.items():
        K=VG.Kit(); w,d,h,up,n=v['w'],v['d'],v['h'],v.get('up',0.),v.get('seed',0); fr=v.get('frame','#f3ead8'); zu=-d/2-(.22 if up else 0); B=lambda x,y,z: T(x,y,z)@RY(math.pi)
        VG.window(K,B(-w*.22,1.52,-d/2),.92,1.05,fr,v.get('shut'),n%5,n+31); VG.window(K,B(w*.24,1.62,-d/2),.60,.78,fr,None,None,n+32)
        if up: [VG.window(K,B(q*w*.24,h+up*.54,zu),.78,1.0,fr,None,None,n+34+q) for q in (-1,1)]
        if v.get('ridge','z')=='z': VG.window(K,B(0,h+up+v.get('rh',2.6)*.30,zu),.54,.68,fr,None,None,n+37)
        out[k]={('misc' if a=='goods0' else a):m for a,m in K.done().items()}
    return out
def backs(s,P,c,lit,R=60.):
    """windows on the walls that turn away from the street, for shots that see the houses from behind: all houses within R of the stage point c"""
    c=P.map(c)
    for k,ms in memo('town_backs',_backs).items():
        M=[P.M@T(h[1],h1(h[1],h[2])-.06,h[2])@RY(h[3]) for h in houselist() if h[0]==k and math.hypot(h[1]-c[0],h[2]-c[2])<R]
        if M: VG.put(s,ms,rows(M),lit)
def housetree():
    L=houselist(); P=[(h[1],h[2]) for h in L]; R=[.62*math.hypot(KINDS[h[0]]['w'],KINDS[h[0]]['d']) for h in L]
    for k,q in (('chapel',7.4),('school',5.2),('mill',4.),('fountain',3.6),('bridge',5.)): P.append(SPECIAL[k][:2]); R.append(q)
    return memo('town_housetree',lambda:(cKDTree(np.array(P)),np.array(R)))
def housedist(x,z): t,R=housetree(); d,i=t.query(np.c_[np.ravel(x),np.ravel(z)],k=4); return (d-R[i]).min(1)
# ------------------------------------------------------------------ lamps
def _lamps():
    P=[(s*4.95,z) for s in (-1,1) for z in (52.5,)+tuple({-1:(61.35,67.0,72.9,78.75,84.95),1:(60.2,66.1,71.6,77.9,84.6)}[s])]+[(s*4.6,z) for s in (-1,1) for z in (103,112,121,130)]+[(-5.6,99.6),(-5.6,87.6),(7.8,86.8),(7.8,99.2),(21,86.8),(21,99.2)]
    P+=[(math.cos(a)*53.4,math.sin(a)*53.4) for a in np.radians([10,-12,-36,-60,-82,-100,-122,-142,-162,180,162,143,125,108,72,56])]+[(x,143.4-.0004*x*x) for x in (-78,-62,-45,-28,-11,11,28,45,62,78)]+[(-34,95.6),(-44.5,88.4),(-60,86.8),(-78,78.6),(33,95.4),(48,90.4),(64,94.2),(-1.2,-60),(-7.5,-82),(4.2,-100)]+[tuple(HP+HM*8.2+np.array([HM[1],-HM[0]])*2.9)]
    return np.array([(x,h1(x,z),z) for x,z in P])
def lamps(): return memo('town_lamps',_lamps)
# ------------------------------------------------------------------ trees
def _trees():
    """{kind:(n,5) x,y,z,size,yaw}: garden trees, the orchard, Pine Wood, and the woods round the valley.
    Every place a tree may stand has its own random numbers, so moving one house or lane only changes the trees beside it"""
    O={k:[] for k in ('green','lime','blossom','pine','far','farpine','orchard')}; g={}
    def ok(P,hd=1.6,rd=1.4):
        x,z=P[:,0],P[:,1]; k=(housedist(x,z)>hd)&(roaddist(x,z)>rd)&(lake(x,z)>1.075)&(river(x,z)>34); d=np.minimum(_stT.query(P)[0],_upT.query(P)[0]); return k&(d>4.6)&(np.hypot(x,z)>54)&~((x>-12)&(x<28.5)&(z>83)&(z<103.5))&~sight(x,z)
    def sight(x,z): # nothing stands between the girl's garden and the tree
        o=np.zeros(len(x),bool)
        for a,b in ((43.7,45.8),(47.,41.)): L=math.hypot(a,b); u=(x*a+z*b)/L; o|=(np.abs(x*b-z*a)/L<4.2)&(u>0)&(u<L+2)
        return o|((x>-114)&(x<-50)&(np.abs(z)<9+.16*(x+114)))      # nor in front of the view across the fields
    def keep(P,dmin,most=1<<30):
        """the first places that stand at least dmin from every tree already there"""
        o=np.zeros(len(P),bool); c=8.4; m=int(math.ceil(dmin/c)); n=0
        for q,(x,z) in enumerate(P):
            i,j=int(x//c),int(z//c)
            if n>=most or any((x-a)**2+(z-b)**2<dmin*dmin for u in range(-m,m+1) for v in range(-m,m+1) for a,b in g.get((i+u,j+v),())): continue
            g.setdefault((i,j),[]).append((x,z)); o[q]=True; n+=1
        return o
    def put_(kind,P,q,s0,s1): O[kind]+=[(x,h1(x,z)-.08,z,s0+(s1-s0)*a,TAU*b) for (x,z),(a,b) in zip(P,q[:,:2])]
    def sow(P,q,dmin,hd=1.6,rd=1.4,also=None,most=1<<30): k=ok(P,hd,rd) if also is None else ok(P,hd,rd)&also; P,q=P[k],q[k]; k=keep(P,dmin,most); return P[k],q[k]
    # the orchard: rows of blossom trees north-east of the hill
    P=np.array([(74+i*7.2+.18*j*4,-98+j*6.8-.12*i*4) for i in range(6) for j in range(7)]); put_('orchard',*sow(P,rnd(91).rand(len(P),2),5.,2.5,1.6),.66,.80)
    # Pine Wood, east and south-east, open only along the path to the girl's home and the road to the pass
    q=rnd(92).rand(5200,4); P=np.c_[60+145*q[:,2],6+128*q[:,3]]; u=(P-HP)@HM; v=(P-HP)@np.array([HM[1],-HM[0]]); clr=(u>-6)&(u<64)&(np.abs(v)<4.4+1.2*np.sin(u*.3)); w=(np.hypot((P[:,0]-128)/74,(P[:,1]-62)/60)<1+.12*np.sin(P[:,0]*.09))&~clr&(np.hypot(*(P-HP-HM*10).T)>15); put_('pine',*sow(P,q,4.3,2.2,1.6,w),.82,1.45)
    # gardens and streets
    q=rnd(93).rand(5200,6); P=np.c_[-112+212*q[:,2],-122+258*q[:,3]]; e=np.hypot(P[:,0]*.9,P[:,1]-30); w=(q[:,4]<np.clip(1.15-e/150,.12,.5))&(np.hypot(*(P-HP-HM*9).T)>=13); P,q=sow(P,q,8.4,1.9,1.5,w,190); k=q[:,5]; put_('green',P[k<.50],q[k<.50],.78,1.25); w=(k>=.50)&(k<.84); put_('lime',P[w],q[w],.74,1.15); put_('blossom',P[k>=.84],q[k>=.84],.70,.95)
    # the woods round the valley
    q=rnd(94).rand(12000,5); a=TAU*q[:,2]; d=128+262*q[:,3]**.75; P=np.c_[np.cos(a)*d*1.04,60+np.sin(a)*d]; n=fbm(P[:,0]*.013+9,P[:,1]*.013,0*d,3); w=(n>.545-.13*_s(190,330,d))&(np.abs(P[:,0])<440)&~((P[:,0]<-62)&(P[:,0]>-150)&(P[:,1]>-122)&(P[:,1]<12)); P,q=sow(P,q,5.4,6.,3.,w); k=q[:,4]<.62; put_('farpine',P[k],q[k],1.0,1.7); put_('far',P[~k],q[~k],.95,1.5); return {k:np.array(v).reshape(-1,5) for k,v in O.items()}
def trees(): return memo('town_trees',_trees)
def _dot(c1,c2,fir=False):
    """a far-away tree: a few dozen triangles"""
    if fir: return merge([lathe([(1.5,.7),(.95,2.3),(.0,2.9)],7,cols=[col(c1),col(c2)*.8,col(c2)]),lathe([(1.15,2.2),(.60,4.0),(0,4.5)],7,cols=[col(c1),col(c2)*.85,col(c2)]),lathe([(.80,3.7),(.0,6.4)],7,cols=[col(c1)*1.2,col(c2)*1.1])])
    m=sphere(1,9,7,c1); p=m.V[:,:3].copy(); n=fbm(p[:,0]*1.4,p[:,1]*1.4,p[:,2]*1.4+3,3); m.V[:,:3]=p*(.78+.50*n)[:,None]*np.array([1.7,1.55,1.7]); _renorm(m); k=np.clip(p[:,1]*.5+.5,0,1)[:,None]; m.V[:,6:9]=col(c1)*(1-k)+col(c2)*k; return merge([m.xf(T(0,3.0,0)),lathe([(.16,0),(.12,1.8)],5,'#6a4a3a')])
def treemodels():
    def mk():
        o=dict(green=[[VG.roundtree(i,'#2f6a3f','#9ad06a',lo=l) for i in (0,3)] for l in (0,1)],lime=[[VG.roundtree(i,'#4a7a34','#cfe070',lo=l) for i in (1,4)] for l in (0,1)],blossom=[[VG.roundtree(i,'#b85a78','#ffd0dc',lo=l) for i in (2,)] for l in (0,1)],orchard=[[VG.roundtree(i,'#c87a8a','#fff0ee',lo=l) for i in (5,)] for l in (0,1)],pine=[[VG.pinetree(i,lo=l) for i in (1,2,3)] for l in (0,1)],pinesnow=[[VG.pinetree(i,snow=.9,lo=l) for i in (1,2,3)] for l in (0,1)])
        o['roundsnow']=[[VG.roundtree(i,'#6d8792','#f4f8ff',lo=l) for i in (0,3)] for l in (0,1)]; o['dots']=dict(far=_dot('#2f6a3f','#86be62'),green=_dot('#2f6a3f','#9ad06a'),lime=_dot('#4a7a34','#cfe070'),blossom=_dot('#b85a78','#ffd0dc'),orchard=_dot('#c87a8a','#fff0ee'),farpine=_dot('#1b4a42','#5f9e70',True),pine=_dot('#1b4a42','#5f9e70',True),snow=_dot('#7f9aa8','#f0f6ff',True),farsnow=_dot('#9ab0bc','#f4f8ff')); return o
    return memo('town_treemodels',mk)
# ------------------------------------------------------------------ the ground
SHOPDOORS=.8
def pools(x,z):
    """how much warm lamplight and window light falls on the ground here at night (0..1)"""
    L=lamps(); o=np.zeros(np.shape(x)); X=np.ravel(x); Z=np.ravel(z); t=cKDTree(np.c_[X,Z]); v=np.zeros(len(X))
    for a,_,b in L: i=t.query_ball_point((a,b),9.); v[i]+=.95*np.exp(-((X[i]-a)**2+(Z[i]-b)**2)/(2*2.7**2))
    for h in houselist():
        d=KINDS[h[0]]['d']/2; f=np.array([math.sin(h[3]),math.cos(h[3])]); c=np.array(h[1:3])+f*(d+1.2); i=t.query_ball_point(c,6.); v[i]+=(.75 if 'shop' in KINDS[h[0]] else .42)*np.exp(-((X[i]-c[0])**2+(Z[i]-c[1])**2)/(2*1.6**2))
    return np.clip(v,0,1.25).reshape(np.shape(x))
FIELDS=['#d8b860','#7fae58','#b8a0d0','#9cc070','#e0cc78','#6f9e58','#c8d080']
def barrencol(x,z): n=fbm(x*.5,z*.5,0*x,5)[...,None]; m=np.abs(fbm(x*1.6+5,z*1.6,0*x+3,4)-.5)[...,None]; return (hexc('#6f6679')*(1-n)+hexc('#8d8191')*n)*(.62+np.clip(m*9,0,.42))
def groundcol(x,z,h,snow=False,barren=False):
    n=fbm(x*.045,z*.045,0*x,5)[...,None]; m=fbm(x*.18+4,z*.18,0*x,4)[...,None]; c=hexc('#5a9c50')*(.60+.62*n)*(1-.35*m)+hexc('#b4c85c')*(.32*m)*(.6+.6*n)
    d=_stT.query(np.c_[np.ravel(x),np.ravel(z)])[0].reshape(np.shape(x)); L=lake(x,z); sand=np.maximum(_s(1.10,1.02,L+.05*(m[...,0]-.5)),_s(6.,3.2,d+2*(m[...,0]-.5))*.75)[...,None]; c=c*(1-sand)+hexc('#dcc090')*(.75+.4*n)*sand
    u=(x+z*.35)/11.; w=(x>-150)&(x<-84+.0*z)&(z>-118)&(z<8)&(d>9); i=np.floor(u).astype(int)%7; F_=np.array([col(q) for q in FIELDS])[i]; st=(.86+.16*np.sin(z*2.2+x*.5))[...,None]; e=np.clip(np.minimum(u-np.floor(u),1-(u-np.floor(u)))*11/1.2,0,1)[...,None]; q=(w*1.)[...,None]*(.35+.65*e); c=c*(1-q)+F_*st*(.75+.4*n)*q
    if barren: r=np.hypot(x,z); k=(1-_s(20,46,r+14*(m[...,0]-.5)))[...,None]; c=c*(1-k)+barrencol(x,z)*k
    if snow: c=np.array([.80,.86,.97])*(.88+.18*n)*np.ones_like(c)*(1-sand*.5)+c*sand*.12
    return c
def _grid(x0,x1,z0,z1,st,cut=None,drop=0.,snow=False,fine=True,barren=False):
    nx,nz=int((x1-x0)/st)+1,int((z1-z0)/st)+1; x=np.linspace(x0,x1,nx); z=np.linspace(z0,z1,nz); X,Z=np.meshgrid(x,z,indexing='ij'); Y=H(X,Z); e=st*.5; dx=(H(X+e,Z)-H(X-e,Z))/(2*e); dz=(H(X,Z+e)-H(X,Z-e))/(2*e); N=np.stack([-dx,np.ones_like(Y),-dz],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
    if fine: w=np.clip(1.4-(roaddist(X,Z) if snow else np.minimum(roaddist(X,Z),doordist(X,Z))).reshape(X.shape)/.9,0,1)*(np.hypot(X,Z)>14); Y=Y-.07*w; Y[[0,-1]]-=.5; Y[:,[0,-1]]-=.5   # its outer edge dives under the wide grid, so no gap shows
    m=Mesh(vtx(np.stack([X,Y-drop,Z],-1).reshape(-1,3),N.reshape(-1,3),groundcol(X,Z,Y,snow,barren).reshape(-1,3)),grid_faces(nx,nz)[:,::-1]); m.V[:,9]=pools(X,Z).ravel() if fine else 0.; P=m.V[:,:3]; k=(P[m.F][:,:,1].max(1)>WATER-.45); c=P[m.F].mean(1)
    if cut is not None: k&=~((c[:,0]>cut[0])&(c[:,0]<cut[1])&(c[:,2]>cut[2])&(c[:,2]<cut[3]))
    m.F=np.ascontiguousarray(m.F[k]); return m
def ground(snow=False,barren=False): return memo(('town_ground',snow,barren),lambda:merge([_grid(-150,150,-140,190.573,1.9,snow=snow,barren=barren),_grid(-470,470,-400,540,8.4,(-146,146,-136,186.5),.12,snow,False)]))
PAVED=((-9.2,26.6,84.9,101.4),(-5.95,5.95,55.,84.9),(-5.95,5.95,101.4,137.),(-9,9,137.,146.4))   # the square, both sides of Main Street, and the foot of the dock
def floor(x,z):
    """height of what people walk on: the ground, or the road or the paving that lies on it"""
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); h=H(x,z); o=np.zeros(x.shape); q=np.c_[x.ravel(),z.ravel()]
    for n,(P,w,k) in memo('town_roads',_roadpts).items(): d=memo(('road_tree',n),lambda P=P:cKDTree(_smooth(P,max(len(P)*4,60)))).query(q)[0].reshape(x.shape); o=np.maximum(o,(.045+(.012 if n=='main' else .006 if n in ('ring','quay') else 0.))*(d<w/2))
    for x0,x1,z0,z1 in PAVED: o=np.maximum(o,.030*((x>x0)&(x<x1)&(z>z0)&(z<z1)))
    return h+o
def floor1(x,z): return float(floor(np.array([x]),np.array([z]))[0])
ROADC=dict(cobble=('#b0a294','#c0b2a2'),lane=('#c8a678','#b8946a'),path=('#d8bc8c','#c8a878'))
def _roadmesh(snow=False):
    K=Kit()
    for n,(P,w,k) in memo('town_roads',_roadpts).items():
        cb=k=='cobble'; P=memo('town_doorlane',_doorlane) if n=='pine' and not snow else P; P=P if cb else _smooth(P,max(int(len(P)*2.6),20)); st=1.1 if cb else 1.1/2.6; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); s=np.c_[-d[:,1],d[:,0]]; m=7 if cb else 15; u=np.linspace(-1,1,m) if cb else np.linspace(-1.55,1.55,m); r=rnd(len(P)); L_=np.arange(len(P))*st
        W=np.tile(u*w/2,(len(P),1)); 
        if not cb: W=W*(np.clip(L_[::-1]/4.2,0,1)**.55)[:,None]*(1+.30*(fbm(L_*.21,0*L_+w,0*L_,3)-.5))[:,None]
        X=P[:,0:1]+s[:,0:1]*W; Z=P[:,1:2]+s[:,1:2]*W; Y=H(X,Z)+.045-.05*np.abs(u)**6*cb-.040*np.clip((np.abs(u)-.8)/.7,0,1)*(not cb)+(.012 if n=='main' else .006 if n in ('ring','quay') else 0.)
        if n=='west': br=SPECIAL['bridge']; f=np.exp(-((X-br[0])/6.2)**8); Y=Y*(1-f)+(LOW-.9)*f
        c=col(ROADC[k][0])*(1-(q:=fbm(X*.3,Z*.3,0*X,4)[...,None]))+col(ROADC[k][1])*q; c=c*(.80+.32*fbm(X*1.1,Z*1.1,0*X+5,3)[...,None]); ed=(np.abs(u)>.93)[None,:,None]*cb; c=c*(1-.28*ed)
        if not cb: e_=_s(.66,1.18,np.abs(u)[None,:]+.75*(fbm(X*1.6,Z*1.6,0*X+9,3)-.5))[...,None]; c=c*(1-e_)+groundcol(X,Z,Y,False)*e_ # the edge crumbles into the grass
        if snow: c=c*.35+np.array([.72,.78,.90])*.65
        V=vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,1,0),c.reshape(-1,3),pools(X,Z).ravel()); F=grid_faces(len(P),m); t=np.cross(V[F[0,1],:3]-V[F[0,0],:3],V[F[0,2],:3]-V[F[0,0],:3]); K.add(k,Mesh(V,F if t[1]>0 else F[:,::-1]))
    # the square, and the foot of the dock
    def paved(pts,k='cobble',st=1.4):
        x0,x1,z0,z1=pts; nx,nz=int((x1-x0)/st)+2,int((z1-z0)/st)+2; X,Z=np.meshgrid(np.linspace(x0,x1,nx),np.linspace(z0,z1,nz),indexing='ij'); Y=H(X,Z)+.030; q=fbm(X*.3,Z*.3,0*X,4)[...,None]; c=(col('#bcae9e')*(1-q)+col('#cabcae')*q)*(.80+.32*fbm(X*1.1,Z*1.1,0*X+5,3)[...,None]); c=c*.35+np.array([.72,.78,.90])*.65 if snow else c; K.add(k,Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,1,0),c.reshape(-1,3),pools(X,Z).ravel()),grid_faces(nx,nz)[:,::-1]))
    for q in PAVED: paved(q)
    zz=np.linspace(56,136,82); [K.add('kerb',LM.kerb(np.c_[0*q+x,H(0*q+x,q)+.04,q])) for x in (-3.42,3.42) for q in (zz[zz<84.6],zz[zz>101.6])]; return K.done()
def roadsm(snow=False): return memo(('town_roadmesh',snow),lambda:_roadmesh(snow))
def _lakemesh(sx=40.,sz=20.):
    """the surface of the lake and of the river that runs into it, in squares small enough to meet without a seam"""
    x=np.arange(-240,481,sx); z=np.arange(120,381,sz); X,Z=np.meshgrid(x,z,indexing='ij'); return Mesh(vtx(np.stack([X,0*X,Z],-1).reshape(-1,3),(0,1,0),(1.,.62,.26)),grid_faces(len(x),len(z))[:,::-1].copy())
def _wideh(x,z):
    """height of the wide ground mesh, which has a corner only every 8.5 m and so cannot follow the bed of the stream"""
    def mk(): X=np.linspace(-470,470,112); Z=np.linspace(-400,540,112); return RegularGridInterpolator((X,Z),H(*np.meshgrid(X,Z,indexing='ij'))-.12,bounds_error=False,fill_value=None)
    return memo('town_wideh',mk)(np.stack(np.broadcast_arrays(x,z),-1))
def _streammesh():
    U=_upper(150)[:-1]; P=np.r_[U,_smooth(STREAM,290)]; x,z=P.T; L=lake(x,z); up=np.r_[np.ones(len(U)),_s(-138,-152,z[len(U):])]; wide=(3.0+3.4*_s(1.16,.99,L))*np.r_[np.linspace(.36,1,len(U)),np.ones(290)]
    d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); u=np.linspace(-1,1,6)*wide[:,None]; X=x[:,None]-d[:,1:]*u; Z=z[:,None]+d[:,:1]*u; even=lambda y: np.convolve(np.r_[[y[0]]*4,y,[y[-1]]*4],np.ones(9)/9,'valid')
    yc=np.maximum(even(H(x,z)+.85),WATER-1.); yc=yc*(1-up)+even(_wideh(X,Z).max(1)+.22)*up     # it slips under the lake; higher up, on the wide ground, it lies level with the meadow
    q=fbm(X*.6,Z*.2,0*X,4)[...,None]; c=(.75+.6*q)*np.ones(3); k=_s(1.13,.975,L)[:,None,None]; c=c*(1-k)+c*np.array([.27,.29,.30])*k
    return Mesh(vtx(np.stack([X,np.repeat(yc[:,None],6,1),Z],-1).reshape(-1,3),(0,1,0),c.reshape(-1,3)),grid_faces(len(P),6)[:,::-1])
# ------------------------------------------------------------------ places
class Place:
    """a stage somewhere on the map: its own origin, turned by yaw (its -z looks (-sin yaw, -cos yaw) on the map)"""
    def __init__(s,x,z,yaw=0.,y=None): s.x,s.z,s.yaw=x,z,yaw; s.y=h1(x,z) if y is None else y; s.W=T(x,s.y,z)@RY(yaw); s.M=np.linalg.inv(s.W); s.key=(round(x,3),round(z,3),round(yaw,4),round(s.y,3))
    def loc(s,p): """map point (x,z) or (x,y,z) -> stage point"""; p=np.asarray(p,float); p=np.array([p[0],h1(p[0],p[1]),p[1]]) if len(p)==2 else p; return xfp(s.M,p)
    def map(s,p): """stage point -> map point"""; return xfp(s.W,p)
    def dir(s,d): return s.M[:3,:3]@nrm(d)
    def floor(s,x,z): """height at stage x,z of what people walk on, roads and paving included"""; q=s.W; return floor1(q[0,0]*x+q[0,2]*z+q[0,3],q[2,0]*x+q[2,2]*z+q[2,3])-s.y
    def h(s,x,z): """height of the ground at stage x,z (arrays), in stage metres"""; x=np.asarray(x,float); z=np.asarray(z,float); q=s.W; return H(q[0,0]*x+q[0,2]*z+q[0,3],q[2,0]*x+q[2,2]*z+q[2,3])-s.y
class Bend:
    """the town curled into a ball. k = 1/radius (0 is flat), o = the stage point where the ball touches the flat ground. The engine bends all that a shot draws; this bends points, lights and sparks in the same way"""
    def __init__(s,k,o=(0.,0.,0.)): s.k=max(float(k),1e-7); s.o=np.array(o,float); s.R=1/s.k; s.c=s.o-np.array([0,s.R,0])
    def __call__(s,p):
        p=np.asarray(p,float); q=p-s.o; r=np.hypot(q[...,0],q[...,2])+1e-9; th=np.minimum(r*s.k,3.10); h=q[...,1]*np.clip((3.10-r*s.k)*3,0,1); a=(1+h*s.k)*np.sin(th)/(r*s.k); return s.o+np.stack([q[...,0]*a,h*np.cos(th)-2*np.sin(th/2)**2*s.R,q[...,2]*a],-1)
    def frame(s,M):
        """the rigid matrix M carried along: moved to its bent place and turned with the ground there"""
        M=np.asarray(M,float); q=M[:3,3]-s.o; r=math.hypot(q[0],q[2]); th=min(r*s.k,3.10); o=np.eye(4)
        if r>1e-6: ax=np.array([q[2],0,-q[0]])/r; K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); o[:3,:3]=np.eye(3)+math.sin(th)*K+(1-math.cos(th))*K@K
        o[:3,:3]=o[:3,:3]@M[:3,:3]; o[:3,3]=s(M[:3,3]); return o
    def apply(s,sh):
        """bend the shot: its meshes in the engine, and the sparks, lines and lights it holds so far right here"""
        sh.env.bend=(s.k,*s.o)
        for i,p in enumerate(sh.parts): p=np.array(p,f4); p[:,:3]=s(p[:,:3]); sh.parts[i]=p
        for i,p in enumerate(sh.lines): p=np.array(p,f4); p[:,:3]=s(p[:,:3]); p[:,3:6]=s(p[:,3:6]); sh.lines[i]=p
        sh.env.lights=[(s(np.array(l[0],float)),*l[1:]) for l in sh.env.lights]
_m=lambda a:math.radians(a)
PLACES=dict(hill=(0.,14.,0.,.055),tree=(0.,0.,0.,0.),home=(HOME[0],HOME[1],HOME[2],None),shops=(3.98,72.7,-math.pi/2,None),street=(0.,0.,0.,None),dockend=(0.,178.,math.pi,WATER),landing=(-13.,171.2,0.,WATER),water=(0.,232.,0.,WATER),garden=None)
def place(n): return memo(('place',n),lambda:Place(*PLACES[n]))
DOCK=(0.,144.6,34.4)                                                # x, where it starts, how long
ARM=(-15.4,171.2)                                                   # the landing that turns west from it
def nearness(P,track):
    """how far each house, tree... is from the nearest point the camera visits"""
    return cKDTree(np.array([P.map(q)[[0,2]] for q in track]))
def _lodrows(P,track,snow,hi,mid):
    """the instance rows for every model in the town, seen from stage P"""
    nt=nearness(P,track); O=[]; M3=houses3()
    for kd in KINDS:
        q=[h for h in houselist() if h[0]==kd and h[0]!='home']
        if not q: continue
        d=nt.query([(h[1],h[2]) for h in q])[0]; Ms=[P.M@T(h[1],h1(h[1],h[2])-.06,h[2])@RY(h[3]) for h in q]; w=np.array([col(h[4]) if h[4] else (1,1,1) for h in q]); rf=np.array([col(h[5])*1.6 if h[5] else (1,1,1) for h in q]) if not snow else np.array([np.array([.80,.88,1.04])/np.maximum(col(KINDS[kd].get('roof','#b8523f')),.03)]*len(q))
        for l,(a,b) in enumerate(((0,hi),(hi,mid),(mid,1e9))):
            i=np.where((d>=a)&(d<b))[0]
            if len(i): I=rows([Ms[j] for j in i]); O.append(('house',M3[kd][l],I,dict(wall=w[i],roof=rf[i]),np.array([(q[j][1],q[j][2]) for j in i])))
    TM=treemodels(); TR=trees()
    for k,A in TR.items():
        d=nt.query(A[:,[0,2]])[0]; I=insts(A[:,:3],A[:,3],A[:,4]); I=_xfi(I,P.M); sn=snow; mk=('pinesnow' if k=='pine' else 'roundsnow') if sn else k
        if k in ('far','farpine'):
            nr=d<mid*.75; O.append(('dot',TM['dots'][k if not snow else 'snow' if k=='farpine' else 'farsnow'],I[~nr],None)); mk=('pinesnow' if sn else 'pine') if k=='farpine' else ('roundsnow' if sn else 'green')
            for l in (0,1): ms=TM[mk][l]; i=np.where(nr&((d<hi*.8) if l==0 else (d>=hi*.8)))[0]; [O.append(('tree',ms[j],I[i][j::len(ms)],None)) for j in range(len(ms)) if len(i[j::len(ms)])]
            continue
        for l,(a,b) in enumerate(((0,hi*.8),(hi*.8,mid*.75),(mid*.75,1e9))):
            i=np.where((d>=a)&(d<b))[0]
            if not len(i): continue
            if l==2: O.append(('dot',TM['dots'][k if not sn else 'snow' if k=='pine' else 'farsnow'],I[i],None)); continue
            ms=TM[mk][l]; [O.append(('tree',ms[j],I[i][j::len(ms)],None)) for j in range(len(ms)) if len(i[j::len(ms)])]
    return O
TR0=[(0,2,4)]
def bigtree(): return memo('town_bigtree',lambda:VG.BigTree(seed=3))
def neartree(): return memo('town_neartree',lambda:VG.BigTree(seed=3,n=230000,size=.082,fine=True)) # smaller, rounder leaves for a camera among the branches
def blosstree(): return memo('town_blosstree',lambda:VG.BigTree(seed=3,pal=('#3f8f4a','#f07aa6','#ffd6c4'),gold=.42,goldc=('#58a850','#ffb060','#ffe6a8')))
def goldtree(): return memo('town_goldtree',lambda:VG.BigTree(seed=3,gold=1.))
def specials():
    def mk(): tw,sl,ax=LM.windmill(); return dict(chapel=LM.chapel(),school=LM.chapel('#c8584a','#5a5566','#f0e2c8',False,5.6,7.6,3.1,2.4,trim='#fff4e4'),mill=tw,sails=sl,axis=ax,fountain=LM.fountain(),bridge=LM.stonebridge(),dock=LM.dock3(DOCK[2],2.7,lamps=((5.5,-1),(12.,1),(18.4,-1),(31.6,1))),arm=LM.dock3(abs(ARM[0])-1.35,2.5,3.1,lamps=((4.2,1),),seed=3,gap=(9.,14.05,1)),lamp=VG.lamp(),bench=VG.bench_(),boat=LM.boat3(),boat2=LM.boat3('#c8604a','#fff2dc'),boat3=LM.boat3('#e0b04a','#4a6a8a'),sign=LM.signpost(),stall=LM.stall(),stall2=LM.stall('#c8604a',2),sheep=LM.sheep(),fence=VG.picket(),wall=LM.drywall(),bed=[VG.flowerbed(2.,i) for i in range(4)],barrel=VG.barrel(),crate=[VG.crate(seed=i) for i in range(4)],stream=_streammesh())
    return memo('town_specials',mk)
MATS['road']=mat(flags=COBBLE,namp=.85,nbump=.7,rim=.12,wrap=.3)
SHEEP=[(-70,-14,.6),(-66,-19,2.2),(-64,-9,3.9),(-78,-27,1.),(-72,-30,5.),(-60,-28,.2),(68,-4,2.),(74,2,4.4),(71,6,.9),(-66,30,3.)]
def _props():
    """benches, walls, flower beds: (name, [matrices on the map])"""
    g=lambda x,z,a=0.,dy=0.,s=1.: T(x,h1(x,z)+dy,z)@RY(a)@S(s); r=rnd(31); B=[g(-7.4,97.8,_m(90)),g(9.4,97.6,_m(150)),g(19.4,97.4,_m(210)),g(9.6,88.4,_m(30)),g(-26,143.8,0),g(28,143.8,0),g(-10.5,143.6,0),g(10.6,143.6,0),g(12.6,7.5,_m(-110)),g(-12.2,9.,_m(125)),g(4.,-15,_m(10)),g(-54.,18,_m(-100)),g(20,-49.6,_m(-20))]
    W=[]; F=[]
    for a0,a1 in ((62,82),(98,118),(128,146),(-8,-26),(-42,-56),(-74,-86),(-94,-110),(158,176)): # low walls at the foot of the hill
        n=int(abs(a1-a0)*math.pi/180*47/3.9)
        for i in range(n): a=_m(lerp(a0,a1,i/n)); W.append(T(math.cos(a)*47.2,h1(math.cos(a)*47.2,math.sin(a)*47.2),math.sin(a)*47.2)@RY(-a-math.pi/2*(1 if a1>a0 else -1)))
    beds=[[],[],[],[]]; k=0
    for h in houselist():
        kd=KINDS[h[0]]; 
        if h[0]=='home' or 'shop' in kd: continue
        f=np.array([math.sin(h[3]),math.cos(h[3])]); sx=np.array([f[1],-f[0]]); p=np.array(h[1:3])+f*(kd['d']/2+.42)+sx*kd['w']*.20; beds[k%4].append(g(p[0],p[1],h[3],0.,.9)); k+=1
        if h[1]**2+h[2]**2>90**2 and abs(h[1])>40 and r.rand()<.8 and h[2]<112: # picket fences round the outer gardens
            for j in (-1,1): p=np.array(h[1:3])+f*(kd['d']/2+2.0)+sx*(j*2.0 if j>0 else -4.4); F.append(g(p[0],p[1],h[3]))
    return dict(bench=B,wall=W,fence=F,bed=beds)
def props(): return memo('town_props',_props)
def _I(P,Ms): return rows([P.M@m for m in Ms])
def draw(s,P,t,track,night=0.,lit=None,snow=False,arms=True,tree='green',grow=1.2,lk=0.,em=0.,hi=34.,mid=95.,mount=True,home=True,water=True,lamplight=8,skip=(),mtint=None,dock=True,town=True,stream=True,gmatk={},treemat={},streammat={},barren=False,litf=None,lampf=None,ruin=True,ball=False,stone=(1,1,1)):
    """the whole town round stage P. track: the points the camera passes on this shot (it decides what is drawn finely). night 0..1 lights the lamps. ball: the shot will be bent (see Bend), so the lake needs small squares. stone: a tint for the cobbles"""
    lit=lerp(.035,.26,night) if lit is None else lit; key=(P.key,snow,hi,mid,tuple(np.round(np.ravel(track),1))); one=lambda q:inst(q); sp=specials(); nt_=np.array([1,1,1.])*(1-night)+np.array([.58,.70,.88])*night; gt=tuple(np.array(gmatk.get('tint',(1,1,1)),float)*nt_); gmatk={k:v for k,v in gmatk.items() if k!='tint'}; ys,yc=math.sin(P.yaw),math.cos(P.yaw); I0=one(P.M); pool=.13*night
    s.draw(ground(snow,barren),I0,gmat(mat(flags=VG.MEADOW,namp=.85 if not snow else .30,nbump=.55 if not snow else .25,rim=.10,wrap=.35 if not snow else .5),em=pool,g=-ys,gw=yc,tint=gt,**gmatk),static=True)
    for k,m in roadsm(snow).items(): 
        if k=='kerb': s.draw(m,I0,MATS['block'],static=True)
        elif k!='path' or arms: s.draw(m,I0,mat(flags=(VG.COBBLE if k=='cobble' else VG.MEADOW),namp=.85 if not snow else .4,nbump=.65,rim=.10,wrap=.3,em=pool,nscale=6. if k=='cobble' else 9.,g=-ys,gw=yc,tint=tuple(nt_ if k!='cobble' or snow else (np.array([1,1,1.])*(1-night)+np.array([.42,.48,.66])*night)*np.array(stone,float))),static=True)
    if mount and 'mount' not in skip: s.draw(memo('town_mount',lambda:LM.mountains()),I0,gmat(MATS['rock'],tint=mtint if mtint is not None else tuple(np.array([1,1,1.])*(1-night)+np.array([.62,.68,.86])*night)),static=True)
    if stream: s.draw(sp['stream'],I0,gmat(MATS['water'],**{'tint':mixc('#4f9fc0','#1c3f66',night),**streammat}),static=True)
    if water: s.draw(memo('town_water_fine',lambda:_lakemesh(4.,4.)) if ball else memo('town_water',_lakemesh),one(P.M@T(0,WATER,0)),mat(flags=WATER_|NOSH,em=0.),static=True); s.env.watery=WATER-P.y
    if town:
        for w,m,I,tn,*xz in memo(('town_lod',key),lambda:_lodrows(P,track,snow,hi,mid)):
            if w=='dot': s.draw(m,I,mat(namp=.25,nscale=3,nbump=.15,rim=.15,wrap=.45),static=True)
            elif w=='house' and litf is not None:
                v=np.round(litf(xz[0][:,0],xz[0][:,1])*40)/40
                for q in np.unique(v): j=v==q; put(s,m,I[j],lit+float(q),False,tint={k:c[j] for k,c in tn.items()})
            else: put(s,m,I,lit,True,tint=tn)
    gh=lambda x,z:h1(x,z)
    for k in ('chapel','school','mill','fountain','bridge','bridge2'):
        if k in skip: continue
        x,z,a=SPECIAL[k]; m=k.rstrip('2'); put(s,sp[m],one(P.M@T(x,gh(x,z)-.04 if m!='bridge' else LOW,z)@RY(a)),lit)
    if 'mill' not in skip: x,z,a=SPECIAL['mill']; put(s,sp['sails'],one(P.M@T(x,gh(x,z)-.04,z)@RY(a)@T(*sp['axis'])@RZ(t*.55)),lit,static=False)
    pr=props(); [put(s,sp[k],memo(('town_pr',P.key,k),lambda:_I(P,pr[k])),lit) for k in ('bench','wall','fence') if k not in skip]
    for j in range(4): put(s,sp['bed'][j],memo(('town_bed',P.key,j),lambda:_I(P,pr['bed'][j])),lit)
    put(s,sp['sheep'],memo(('town_sheep',P.key),lambda:_I(P,[T(x,gh(x,z),z)@RY(a)@S(1.25) for x,z,a in SHEEP])))
    lp,fh=sp['lamp']; L=lamps(); put(s,lp,memo(('town_lampI',P.key),lambda:_I(P,[T(*p) for p in L])),lerp(.05,.55,night))
    if dock and 'dock' not in skip: put(s,sp['dock'],one(P.M@T(DOCK[0],WATER,DOCK[1])),lit); put(s,sp['arm'],one(P.M@T(-1.35,WATER,ARM[1])@RY(-math.pi/2)),lit)
    if night>.02:
        Q=L+[0,fh,0]; q=(np.c_[Q,np.ones(len(Q))]@P.M.T)[:,:3]; eye=s.cam.eye; d=np.linalg.norm(q-eye,axis=1); on=np.ones(len(L)) if lampf is None else lampf(L[:,0],L[:,2]); fd=night*on*nearfade(q,eye,.8,3.)[:,0]; s.parts.append(parts(q,np.outer(fd,(1.5,.80,.27)),.34+.0025*d)); s.parts.append(parts(q,np.outer(fd,(.20,.105,.036)),1.7+.004*d))
        i=np.argsort(d)[:lamplight]; far=d[np.argsort(d)[min(lamplight,len(d)-1)]]
        for j in i: s.env.light(q[j]+[0,-.05,0],GOLD*2.6*night*on[j]*sm(far,far*.72,d[j]),.12,.0010,13.)
    if home and 'home' not in skip: put_home3(s,P,lit,open_=0.,t=t,snow=snow)
    if tree: put_tree(s,P,t,tree,grow,lk,em,**treemat)
    if tree and ruin: put_ruin(s,P)
WATER_=16
# ------------------------------------------------------------------ skies and light: the sun rises over the eastern pass and sets in the west
def _heap(u,v,B,w,wob):
    """a heap of balls B (x,y,z,radius) melted together, seen from the front at the points u,v -> how far outside it the line of sight passes, the way the surface faces, and how open the spot is (0: deep in a fold).
    w: size of the heap; wob: how far the surface bulges at each point"""
    k,pad,h=.030*w,.19*w,.15*w; n=len(u); out=np.full(n,w,f4); N=np.tile(np.array([0,0,1],f4),(n,1)); opn=np.ones(n,f4)
    def field(p,b,wb):
        D=p[:,None]-b[None,:,:3]; l=np.sqrt((D*D).sum(-1))+1e-9; e=(b[None,:,3]-l)/k; m=e.max(1,keepdims=True); q=np.exp(e-m); t=q.sum(1); return -k*(np.log(t)+m[:,0])-wb,D,q/t[:,None]/l
    tile=np.floor(u/(.2*w)).astype(int)*4096+np.floor(v/(.2*w)).astype(int); o=np.argsort(tile,kind='stable')
    for j in np.split(o,np.where(np.diff(tile[o]))[0]+1):                       # small squares of the sky, each with only the balls near it
        x,y=u[j],v[j]; b=B[np.hypot(B[:,0]-x.mean(),B[:,1]-y.mean())<B[:,3]+pad+2*h]
        if not len(b): continue
        q=(b[:,3]+pad)**2-(x[:,None]-b[:,0])**2-(y[:,None]-b[:,1])**2; z=np.where(q>0,b[:,2]+np.sqrt(np.maximum(q,0)),-9*w).max(1); i=np.where(z>-8*w)[0]
        if not len(i): continue
        j=j[i]; p=np.c_[x[i],y[i],z[i]].astype(f4); wb=wob[j]; near=np.full(len(j),w,f4); a=np.arange(len(j))
        for _ in range(16):
            l=field(p[a],b,wb[a])[0]; near[a]=np.minimum(near[a],l); p[a,2]-=np.maximum(l,.004*w); a=a[(l>.004*w)&(p[a,2]>-.9*w)]
            if not len(a): break
        _,D,q=field(p,b,wb); g=(q[...,None]*D).sum(1); g/=np.linalg.norm(g,axis=1,keepdims=True)+1e-9; out[j]=near; N[j]=g; opn[j]=np.clip(field(p+g*h,b,wb)[0]/h,0,1)
    return out,N,opn
def cumulus(d,seed=1,n=20,lo=.05,hi=.55,size=1.,sun=(.45,.60,.62),lit=(1.22,1.16,1.06),shade=(.50,.62,.86),glow=(0,0,0),bias=1.7,avoid=None):
    """soft heaped clouds painted on the sky, lit by the sun: big balls, lumps on them and smaller lumps on those, all melted together -> (colour, cover) for the map directions d"""
    r=rnd(seed); sn=nrm(sun); lit,shade,glow=(np.array(q,float) for q in (lit,shade,glow)); C=np.zeros((len(d),3)); A=np.zeros(len(d)); ix=np.where(d[:,1]>-.03)[0]; D=d[ix]; kt=cKDTree(D); c_=np.zeros((len(D),3)); a_=np.zeros(len(D)); el=np.arcsin(np.clip(D[:,1],-1,1))
    for i,e0 in enumerate(np.sort(lo+(hi-lo)*r.rand(n)**bias)):                    # from low (far away) to high
        az=r.uniform(0,TAU); w=size*r.uniform(.11,.25)*(1.1-.55*e0/hi)
        if avoid is not None and abs((az-avoid[0]+math.pi)%TAU-math.pi)<avoid[1]+w: continue
        c0=np.array([math.cos(e0)*math.sin(az),math.sin(e0),math.cos(e0)*math.cos(az)]); X=np.array([math.cos(az),0,-math.sin(az)]); Y=np.cross(c0,X); Y*=np.sign(Y[1]); q=rnd(seed*131+i); B=[]
        for _ in range(r.randint(11,19)): x=r.uniform(-1,1); m=1-x*x; R=w*(.20+.34*m)*r.uniform(.75,1.2); B.append((x*w*1.45,R*.42+m*w*.34*r.rand(),q.uniform(-.3,.3)*w*(.4+.6*m),R))
        for few,s0,s1 in ((44,.30,.52),(90,.22,.44)):
            for b in np.array(B)[q.randint(0,len(B),few)]: g=q.normal(0,1,3); g[1]=g[1]*.8+.35; g[2]=abs(g[2])+.1; B.append((*(b[:3]+nrm(g)*b[3]*.84),b[3]*q.uniform(s0,s1)))
        B=np.array(B,f4); j=np.array(kt.query_ball_point(c0,(np.abs(B[:,0])+B[:,3]).max()*1.12),int)
        if not len(j): continue
        z=D[j]@c0; u=(D[j]@X/z).astype(f4); v=(D[j]@Y/z).astype(f4); f=fbm(u/w*2.6+7*i,v/w*2.6,0*u,4)-.5; out,N,opn=_heap(u,v,B,w,(f*.16*w+(fbm(u/w*9,v/w*9+3*i,0*u,3)-.5)*.035*w).astype(f4))
        b=np.clip((el[j]-e0+.02*f)/(.30*w),0,1); a=np.clip(.5-out/(.03*w),0,1); a=a*a*(3-2*a)*np.clip(b*3,0,1); k=a>0; j,a,N,opn,b=j[k],a[k][:,None],N[k],opn[k][:,None],b[k][:,None]
        L=np.clip((X*N[:,:1]+Y*N[:,1:2]-c0*N[:,2:])@sn*.55+.42,0,1)[:,None]; L=L*L*(3-2*L)*(.74+.26*opn); c=(shade*(1-L)+lit*L)*(.70+.30*b)*(.88+.12*opn)+glow*max(float(c0@sn),0)**6*(1-np.clip(N[:,2:],0,1))**1.5
        c_[j]=c_[j]*(1-a)+c*a; a_[j]+=a[:,0]*(1-a_[j])
    C[ix]=c_/np.maximum(a_,1e-6)[:,None]; A[ix]=a_*np.clip((D[:,1]+.01)/.04,0,1); return C,A[:,None]
def _sky(name,P,fn,N=1100): W=P.W[:3,:3].T; return sky(f'{name}{P.yaw:.3f}',lambda d:fn(np.asarray(d)@W),N)
def over(c,ca): return c*(1-ca[1])+ca[0]*ca[1]
DAY,MORN,EVE,MOON=(.45,.60,.62),(.93,.30,.22),(-.80,.34,.50),(-.40,.75,.45)      # where the light comes from, in map directions
def sky_day(P): return _sky('sky_day',P,lambda d:over(grad(d,[(-.2,'#a8c4d8',.9),(0,'#dcecf4',.92),(.10,'#a6d2f0',.86),(.42,'#5a9ce4',.76),(1,'#2a62c4',.70)]),cumulus(d,3,24,.05,.62)))
def sky_eve(P): return _sky('sky_eve',P,lambda d:over(grad(d,[(-.2,'#6a4a5a',.6),(0,'#ffb878',.88),(.09,'#f7907c',.72),(.24,'#b86aa8',.54),(.5,'#5a55a8',.48),(1,'#2a3484',.48)])+cosdir(d,(-.86,.10,.42))**7*hexc('#ffc070')*.6,cumulus(d,5,22,.06,.52,1.1,(-.86,.16,.42),(1.35,.72,.50),(.42,.26,.46),(1.2,.7,.35))))
def sky_morn(P): return _sky('sky_morn',P,lambda d:over(grad(d,[(-.3,'#8a5a78',.5),(0,'#ffc890',.92),(.07,'#ffa87c',.80),(.2,'#ea8aa8',.62),(.42,'#8a86d6',.55),(1,'#3560b8',.52)])+cosdir(d,(1,.10,.16))**9*hexc('#ffe09a')*.9,cumulus(d,7,20,.06,.50,1.05,(1,.18,.16),(1.40,.86,.62),(.52,.36,.56),(1.3,.8,.4))))
def sky_night(P): return _sky('sky_night',P,lambda d:grad(d,[(-.2,'#31406a',.9),(.0,'#4f6194',.95),(.12,'#35498a',.8),(.45,'#17265e',.66),(1,'#0a1030',.7)])+np.clip(fbm(d[:,0]*2.5,d[:,1]*5,d[:,2]*2.5,5)-.5,0,1)[:,None]*hexc('#8a7ac0')*.35,512)
def _envk(P,kd,k,**b): b.update(keydir=P.dir(kd),shn=4096,shr=60,soft=.03); b.update(k); return nice(Env(**b),k.get('ssr',.8))
def day_env(P,**k): return _envk(P,DAY,k,keycol=(1.75,1.46,1.10),sky=(.34,.42,.60),gnd=(.20,.20,.13),rimcol=(.36,.38,.46),skyA=sky_day(P),fogd=.0011,fogcol=(.46,.60,.80),fogsun=(.75,.70,.66),sund=P.dir(DAY),wdeep=(.03,.12,.20),wshal=(.08,.26,.32),wamp=.03)
def morn_env(P,**k): return _envk(P,MORN,k,keycol=(2.10,1.25,.74),sky=(.26,.27,.42),gnd=(.15,.12,.11),rimcol=(.75,.50,.38),skyA=sky_morn(P),fogd=.0017,fogcol=(.52,.42,.50),fogsun=(1.10,.70,.44),sund=P.dir((1,.10,.16)),suncol=(3.,1.8,.95),sunhalo=.30,sunhp=50.,wdeep=(.03,.07,.12),wshal=(.08,.16,.20),wamp=.03)
def eve_env(P,**k): return _envk(P,EVE,k,keycol=(1.95,1.00,.52),sky=(.20,.19,.34),gnd=(.12,.08,.09),rimcol=(.72,.42,.40),skyA=sky_eve(P),fogd=.0018,fogcol=(.36,.25,.36),fogsun=(.95,.52,.36),sund=P.dir((-.86,.10,.42)),suncol=(2.6,1.3,.6),sunhalo=.30,sunhp=30.,wdeep=(.03,.04,.09),wshal=(.07,.09,.14),wamp=.03)
def night_env(P,**k): return _envk(P,MOON,k,keycol=(.36,.44,.90),sky=(.072,.092,.21),gnd=(.03,.03,.05),rimcol=(.20,.26,.50),skyA=sky_night(P),fogd=.0014,fogcol=(.065,.085,.20),fogsun=(.10,.13,.24),wdeep=(.006,.014,.045),wshal=(.012,.028,.07),wamp=.03)
def treelight(s,P,t,k=1.):
    """the glow of the great tree at night: warm light inside the crown and at its foot"""
    c=P.loc((0,16.5,0)); f=P.loc((0,4.6,0)); s.env.light(c,np.array([1.,.60,.24])*80*k,4.2,.0065,95.); s.env.light(f+P.M[:3,2]*6.,np.array([1.,.58,.25])*12*k,1.8,.0015,42.)
def nice(e,r=.8,ao=.92,**k):
    """the better light: soft shade where things meet, and light handed on from one surface to the next"""
    e.ssa,e.ssg,e.ssr=ao,1.,r; e.__dict__.update(k); return e
TOWER=lambda:memo('town_tower',LM.oldtower)
def put_tower3(s,P,off=None,lit=.0):
    """the old tower that stood on the hill before the tree (a step east of its trunk, which leans that way as it bursts out). off(i,foot,height,radius) -> matrix that shifts drum i"""
    for i,(m,y,h,r) in enumerate(TOWER()): M=P.M@T(1.2,y,0); M=M@off(i,y,h,r) if off else M; put(s,m,inst(M),lit,static=off is None)
def _ruin():
    """what is left of the old tower once the tree has outgrown it: a broken ring of its blocks, with gaps where the paths and roots come through"""
    r=rnd(44); c='#a9a0b2'; B=[]
    for i in range(7):
        a=math.pi/2+(i+.5)*TAU/7+.40; w=r.uniform(.20,.29); n=int(2*w*8.6/.80)
        for j in range((1,2,1,1,2,1,2)[i]):
            for k in range(n-j): q=a-w+(k+.5+.5*j)*2*w/n; B.append(rbox(.77,.43,.60*(1-.1*j),.045,jit(c,r,.10),True).xf(T(math.cos(q)*8.6,-.05+.44*j,math.sin(q)*8.6)@RY(math.pi/2-q+r.uniform(-.03,.03))@RZ(r.normal(0,.012))))
        for _ in range(3): q=a+r.choice([-1,1])*r.uniform(w+.04,w+.13); h=r.uniform(7.9,10.4); B.append(rbox(.70*r.uniform(.5,1.1),.40,.50,.06,jit(c,r,.12),True).xf(T(math.cos(q)*h,-.07,math.sin(q)*h)@RY(r.uniform(0,3))@RZ(r.uniform(-.2,.2))))
    return {'block':merge(B)}
def put_ruin(s,P,k=1.): put(s,memo('town_ruin',_ruin),inst(P.M),.0)
def _verge(x,z):
    """how green the edge of a footpath is at a point of the map, 0 to 1: the same crumbling edge as in _roadmesh"""
    return _s(.66,1.18,1+roaddist(x,z)+.75*(fbm(x*1.6,z*1.6,0*x+9,3)-.5))
def _tufts(P,c,R,n,seed,rd,hd,pw,lane,verge=False):
    r=rnd(seed+500); a=r.uniform(0,TAU,n); q=R*r.rand(n)**pw; x,z=c[0]+q*np.cos(a),c[1]+q*np.sin(a); w=np.c_[x,0*x,z,0*x+1]@P.W.T; o=roaddist(w[:,0],w[:,2]); k=(o>rd if not verge else (o<.65)&(o>-.36)&(_verge(w[:,0],w[:,2])>.6))&(housedist(w[:,0],w[:,2])>hd)&(lake(w[:,0],w[:,2])>1.065)
    if lane is not None: k&=lane(x,z)
    x,z=x[k],z[k]; n=len(x); O=np.c_[x,P.h(x,z)-.015,z],r.uniform(.70,1.35,n),r.uniform(0,TAU,n),np.c_[r.uniform(.85,1.15,n),r.uniform(.92,1.12,n),r.uniform(.75,1.,n)],r.rand(n),q[k]
    k=doordist(w[k,0],w[k,2])>rd; return tuple(o[k] for o in O)   # none on the last steps to her door
def grass(s,P,c=(0.,0.),R=16.,n=1500,seed=0,rd=.12,hd=.15,pw=.62,lane=None,h=1.,cols=('#3a7a3a','#9fd068'),grow=None,flowers=0,em=0.,key=None,verge=False):
    """grass (and flowers) round the stage point c, off the roads and out of the houses. grow: function of the distance from c (0..1). verge: only along the green edges of footpaths, which show as bare patches otherwise when seen from close by"""
    kk=('tufts',P.key,tuple(np.round(c,2)),R,n,seed,rd,hd,pw,key,verge); X,sc,yw,tn,ph,q=memo(kk,lambda:_tufts(P,c,R,n,seed,rd,hd,pw,lane,verge)); g=memo(('tuftm',cols),lambda:[VG.tuft(i,54,.22,.40,cols,.012) for i in range(2)]); G=gmat(GRASSM,flags=TWO|SOFTN,wamp=.07,em=em)
    if not len(X): return
    k=np.ones(len(X)) if grow is None else grow(q)
    for i in range(2): s.draw(g[i],insts(X[i::2],np.maximum(sc[i::2]*h*k[i::2],1e-5),yw[i::2],tn[i::2],ph[i::2]),G,static=grow is None and False)
    if flowers:
        from sc_a import flowers5
        X,sc,yw,tn,ph,q=memo(kk+('fl',),lambda:_tufts(P,c,R*.95,flowers,seed+77,rd+.1,hd+.1,pw,lane)); k=np.ones(len(X)) if grow is None else grow(q)
        for j,m in enumerate(flowers5()): s.draw(m,insts(X[j::5],np.maximum(sc[j::5]*h*k[j::5],1e-5),yw[j::5],1.,ph[j::5]),gmat(GRASSM,wamp=.05,trans=.8))
def yardgrass(s,P,h=1.):
    """the grass that grass() leaves out in front of her home: right up to the wall and the doorstep, and beside the last steps of the lane"""
    H_=P.M@T(HOME[0],h1(*HOME[:2]),HOME[1])@RY(HOME[2]); M=np.linalg.inv(H_); c=xfp(H_,(.3,0,5.2))
    def bare(x,z):
        q=np.c_[x,0*x,z,0*x+1]; X,_,Z=(q@M.T)[:,:3].T; w=q@P.W.T; a,b=w[:,0],w[:,2]; hl=memo('town_hometree',lambda:cKDTree(_smooth(memo('town_roads',_roadpts)['homelane'][0],200))).query(np.c_[a,b])[0]
        return (doordist(a,b)>.12)&(hl>1.07)&((roaddist(a,b)<=.12)|(housedist(a,b)<=.15)&(Z>2.62)&~((X>-2.44)&(X<-.26)&(Z<3.52)))
    grass(s,P,(c[0],c[2]),6.2,1160,85,rd=-9,hd=-9,pw=.5,lane=bare,h=h)
def roadline(P,name):
    """the middle of a road as a function of the stage's z"""
    def mk(): q=memo('town_roads',_roadpts)[name][0]; w=np.c_[q[:,0],0*q[:,0],q[:,1],0*q[:,0]+1]@P.M.T; i=np.argsort(w[:,2]); return w[i,2],w[i,0]
    z_,x_=memo(('roadline',P.key,name),mk); return lambda z:np.interp(z,z_,x_)
def put_home3(s,P,lit=.05,open_=0.,t=0.,M=None,snow=False,near=False):
    """the girl's home, always the same house: cream walls, red roof, teal door. near: the camera stands right in front of it"""
    M=P.M@T(HOME[0],h1(*HOME[:2])-.05,HOME[1])@RY(HOME[2]) if M is None else M; m=memo('home_near',lambda:VG.cottage(**KINDS['home'],fine=True)) if near else houses3()['home'][0]; put(s,m,inst(M),lit); d=memo('home_door',_homedoor); put(s,d,inst(M@T(-1.31-.48,0,2.46-.05)@RY(-1.95*open_)),lit,static=False)
    if snow: put(s,memo('home_snow',_homesnow),inst(M),0.); s.draw(memo('home_slab',_homeslab),M,mat(flags=VG.MEADOW,namp=.30,nbump=.25,rim=.10,wrap=.5,em=.13,g=-math.sin(P.yaw),gw=math.cos(P.yaw),tint=(.58,.70,.88)))
def _homeslab():
    """the low slab before her door under the same snow as the ground at night, with the same lamplight on it: in any other white, a shadow on it looks like a brown stain"""
    m=rbox(2.25,.13,1.25,.055,(.78,.84,.95),True,n=3).xf(T(-1.31,-.075,3.02)); a=HOME[2]; X,Z=m.V[:,0],m.V[:,2]; m.V[:,9]=pools(HOME[0]+X*math.cos(a)+Z*math.sin(a),HOME[1]-X*math.sin(a)+Z*math.cos(a)); return m
def _homesnow():
    """a thick blanket of snow on the roof of the girl's home"""
    k=KINDS['home']; w,d,h,rh=k['w'],k['d'],k['h'],k['rh']; ov=.42; n,m=46,40; P=[]
    for sd in (-1,1):
        u=np.linspace(0,1,n); v=np.linspace(-1,1,m); U,V=np.meshgrid(u,v,indexing='ij'); sl=math.hypot(w/2,rh); L_=sl*(1+ov/(w/2)); edge=np.minimum(np.minimum((1-U)*L_/.22,1),np.minimum((1-np.abs(V))*(d/2+.40)/.22,1)); th=.24*np.sqrt(np.clip(1-(1-edge)**2,0,1))*(.75+.5*fbm(U*7+3*sd,V*6,0*U,3)); wob=.10*(fbm(V*5+9*sd,0*V,0*V+2,3)-.5)*U
        S0=np.stack([sd*(U+wob)*L_*(w/2)/sl,h+rh-(U+wob)*L_*rh/sl+.10,V*(d/2+.40)],-1); nn=np.array([sd*rh/sl,(w/2)/sl,0]); X=S0+nn*(.06+th)[...,None]; mm=Mesh(vtx(X.reshape(-1,3),(0,1,0),(.86,.92,1.04)),grid_faces(n,m)); P.append(_renorm(mm) or mm)
    P.append(tube([(0,h+rh+.30,-d/2-.34),(.02,h+rh+.34,0),(0,h+rh+.30,d/2+.34)],.20,10,(.86,.92,1.04)))
    return {'snow':merge(P)}
def _homedoor():
    """the door leaf, hung on its left edge at the origin"""
    K=Kit(); VG.door(K,T(.48,0,-.03),.90,1.95,'#2f8f8a','#f3ead8',False,True,False,False,False); return K.done()
def put_tree(s,P,t,kind='green',grow=1.2,lk=0.,em=0.,M=None,size=GS,lm=1.,light=0.):
    """the great tree on its hill. lk: how brightly its lights shine, em: how much the leaves glow by themselves"""
    b=dict(gold=goldtree,blossom=blosstree,near=neartree).get(kind,bigtree)(); M=P.M@S(size) if M is None else M; ys,yc=0.,1.; s.draw(b.wood,M,gmat(MATS['bark'],g=grow,gw=.05,nscale=3.)); s.draw(b.leaf,M,gmat(MATS['leaf'],g=grow,gw=.05,wamp=.018,wfreq=1.1,em=em))
    if lk>0: q=b.gp@M[:3,:3].T+M[:3,3]; k=np.clip((grow-b.gb)/.05,0,1); s.parts.append(parts(q,np.outer(k*lk*(.30+.9*b.gr*(.75+.25*np.sin(t*2.3+b.gr*40))),(2.6,1.5,.52)),(.028+.05*b.gr)*size/2.75*lm))
    return M
