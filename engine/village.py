"""what a village is made of: cottages and shops with laid tiles, beams and stones, leafy trees, pines, lamps, fences, small things for the street.
A builder returns {material name: Mesh}. Sizes are in metres: a grown-up is 1.6 tall. put() draws copies of a model."""
from sculpt import *
from world import *
from world import _renorm
MATS=dict(wall=mat(flags=PLASTER,namp=.75,nbump=.45,rim=.26,wrap=.32),roof=mat(namp=.32,nscale=9,nbump=.10,rim=.28,wrap=.25,spec=.05,gloss=14),wood=mat(flags=GRAIN,namp=.9,nbump=.8,rim=.28,wrap=.28),beam=mat(flags=GRAINX,namp=.9,nbump=.8,rim=.28,wrap=.28),
 stone=mat(namp=.45,nscale=5.5,nbump=.18,rim=.26,wrap=.22),brick=mat(flags=BRICK,namp=.75,nbump=.8,rim=.26,wrap=.25),glass=mat(flags=GLASS,em=.2,spec=.85,gloss=90,rim=.1,wrap=.3),goods=mat(em=.02,wrap=.45,rim=.25,spec=.05,namp=.10,nscale=20),
 cloth=mat(flags=WEAVE|TWO,namp=.5,nscale=4,nbump=.5,wrap=.45,rim=.3,trans=.45),leaf=mat(flags=TWO|SOFTN,trans=.45,wrap=.5,rim=.18,wamp=.012,wfreq=1.6),iron=mat(spec=.35,gloss=26,rim=.4,wrap=.2),glow=mat(flags=UNLIT|NOSH,em=1.))
_LOD=[0]; _rb=rbox   # 0 full detail, 1 middle distance (plain boxes, fewer tiles), 2 far away
def box0(sx,sy,sz,c=(1,1,1),base=False,em=0.):
    """a plain box: 12 triangles"""
    h=np.array([sx,sy,sz])/2; V=[]; F=[]
    for k in range(3):
        u,v=(k+1)%3,(k+2)%3
        for s in (-1,1): P=np.zeros((4,3)); P[:,k]=s*h[k]; P[:,u]=np.array([-1,1,1,-1])*h[u]; P[:,v]=np.array([-1,-1,1,1])*h[v]; n=np.zeros(3); n[k]=s; o=len(V)*4; V.append(vtx(P,n,c,em)); F+=[(o,o+1,o+2),(o,o+2,o+3)] if s>0 else [(o,o+2,o+1),(o,o+3,o+2)]
    V=np.concatenate(V); V[:,1]+=sy/2 if base else 0.; return Mesh(V,F)
def rbox(sx,sy,sz,r=.05,c=(1,1,1),base=False,em=0.,n=2): return box0(sx,sy,sz,c,base,em) if _LOD[0] else _rb(sx,sy,sz,r,c,base,em,n)
NIGHTLY=('glass','goods')   # these shine from inside: put(lit=) sets how strongly
def many(m,I):
    """one mesh out of many copies of m; I = rows made by insts()"""
    n,k=len(I),len(m.V); A=I[:,:12].reshape(-1,3,4).astype(float); B=A[:,:,:3]; X=m.V[:,:3].astype(float); N=m.V[:,3:6].astype(float); P=np.einsum('nij,kj->nki',B,X)+A[:,None,:,3]; C_=np.linalg.inv(B).transpose(0,2,1); Q=np.einsum('nij,kj->nki',C_,N); Q/=np.maximum(np.linalg.norm(Q,axis=2,keepdims=True),1e-9)
    V=np.tile(m.V,(n,1)); V[:,:3]=P.reshape(-1,3); V[:,3:6]=Q.reshape(-1,3); V[:,6:9]*=np.repeat(I[:,12:15],k,0); F=(m.F[None].astype(np.int64)+(np.arange(n)*k)[:,None,None]).reshape(-1,3); return Mesh(V,F)
def rows(Ms,tints=None):
    """matrices -> instance rows"""
    o=np.zeros((len(Ms),16),f4); o[:,:12]=np.array(Ms)[:,:3].reshape(-1,12); o[:,12:15]=1. if tints is None else tints; return o
class Kit:
    """collects pieces by material"""
    def __init__(s): s.P={}
    def add(s,k,*ms): s.P.setdefault(k,[]).extend(ms)
    def done(s): return {k:merge(v) for k,v in s.P.items() if v}
def move(parts,M,tint=None): return {k:m.xf(M,tint) for k,m in parts.items()}
def join(*ps):
    k=Kit(); [k.add(n,m) for p in ps for n,m in p.items()]; return k.done()
def slab_box(a,b,w,t,n,c,r=.012):
    """a plank from a to b, w wide, t thick, its face towards n"""
    a,b,n=np.asarray(a,float),np.asarray(b,float),nrm(n); d=b-a; L=np.linalg.norm(d); y=d/L; x=nrm(np.cross(y,n)); z=np.cross(x,y); M=np.eye(4); M[:3,0]=x; M[:3,1]=y; M[:3,2]=z; M[:3,3]=(a+b)/2; return rbox(w,L,t,r,c,n=1).xf(M)
def _tile(round_=True,nt=5):
    """one roof tile: x across, y down the slope from 0 to 1, z outwards; the lower edge is rounded"""
    a=np.linspace(0,math.pi,nt+2); o=np.array([(-.5,0),(.5,0)]+([(.5*math.cos(q),.66+.34*math.sin(q)) for q in a] if round_ else [(.5,1.),(-.5,1.)])); n=len(o); z=.035+.055*o[:,1]; top=vtx(np.c_[o,z],(0,-.05,1.)); F=[(0,i,i+1) for i in range(1,n-1)]; V=[top]; k=n; e=o[1:]; 
    for i in range(len(e)-1): p,q=e[i],e[i+1]; d=q-p; nn=nrm((d[1],-d[0],0.)); zp,zq=z[1+i],z[2+i]; V.append(vtx([(p[0],p[1],zp),(q[0],q[1],zq),(q[0],q[1],-.02),(p[0],p[1],-.02)],nn,(.72,.70,.70))); F+=[(k,k+2,k+1),(k,k+3,k+2)]; k+=4
    return Mesh(np.concatenate(V),F)
def tiles(Lu,Lv,c,seed=0,tw=.34,ex=.27,flare=.0,round_=True,moss=.0):
    """a tiled slope: u (x) along the ridge, v (y) down, z outwards"""
    if _LOD[0]: tw,ex,moss=tw*1.75,ex*1.75,moss*.6
    r=rnd(seed); c=col(c); I=[]; n=int(math.ceil(Lv/ex)); t=_tile(round_,2 if _LOD[0] else 5)
    for j in range(n):
        v=j*ex-.05; k=int(math.ceil(Lu/tw))+1; x0=-Lu/2+(tw*.5 if j%2 else 0.)
        for i in range(k):
            x=x0+i*tw+r.normal(0,.006); 
            if x>Lu/2+tw*.49: continue
            tone=c*(1+r.normal(0,.10))*(1+r.normal(0,.035,3)); 
            if r.rand()<.05: tone=tone*r.uniform(.62,.82)
            if moss>0: g=clamp((v/Lv-.45)*1.6)*moss*r.rand(); tone=tone*(1-g)+col('#6f8a4a')*g
            M=T(x,v,.0+r.uniform(0,.008))@RZ(r.normal(0,.018))@S(tw*.985,ex*1.52,1.); I.append((M,tone))
    m=many(t,rows([a for a,_ in I],np.array([b for _,b in I]))); V=m.V; V[:,0]=np.clip(V[:,0],-Lu/2,Lu/2); V[:,1]=np.clip(V[:,1],-.02,Lv+.05); V[:,2]+=flare*np.clip(V[:,1]/Lv,0,1)**3; return m
def prism(poly,z0,z1,n,c):
    """a flat outline pulled along z in n steps, so that it can be bent afterwards"""
    o=np.asarray(poly,float); a=.5*float((o[:,0]*np.roll(o[:,1],-1)-np.roll(o[:,0],-1)*o[:,1]).sum()); o=o if a>0 else o[::-1]; zs=np.linspace(z0,z1,n+1); P=[]
    for i in range(len(o)): p,q=o[i],o[(i+1)%len(o)]; d=q-p; nn=nrm((d[1],-d[0],0)); P.append(Mesh(vtx(np.array([(u[0],u[1],z) for z in zs for u in (p,q)]),nn,c),[t for k in range(n) for t in ((2*k,2*k+1,2*k+3),(2*k,2*k+3,2*k+2))])); 
    e=(z1-z0)*.002; P+=[extrude([o],e,c,c).xf(T(0,0,z)) for z in (z0+e/2,z1-e/2)]; return merge(P)
def slopeM(a,side,top):
    """frame of a roof side: ridge along z. side 1 = the +x side"""
    s=side; V=np.array([s*math.cos(a),-math.sin(a),0]); N=np.array([s*math.sin(a),math.cos(a),0]); U=np.cross(V,N); M=np.eye(4); M[:3,0]=U; M[:3,1]=V; M[:3,2]=N; M[:3,3]=(0,top,0); return M
def roof2(K,w,L,rh,y,c,seed=0,over=.42,flare=.22,sag=.09,lo=False,trim='#6a4238',moss=.25,tw=.34,ex=.27):
    """a two-sided roof, ridge along z, over walls w wide and L long whose top is at height y"""
    sag=0. if lo else sag; a=math.atan2(rh,w/2); Lv=math.hypot(rh,w/2)+over; Lu=L+.62; top=y+rh+.10; vv=np.linspace(0,Lv,7); fl=flare*(vv/Lv)**3; R=[]; W=[]
    for s in (1,-1):
        M=slopeM(a,s,top); Q=np.eye(4); Q[:3,0]=M[:3,1]; Q[:3,1]=M[:3,2]; Q[:3,2]=M[:3,0]; Q[:3,3]=M[:3,3]
        W.append(prism(np.r_[np.c_[vv,fl-.010],np.c_[vv,fl-.12][::-1]],-Lu/2+.02,Lu/2-.02,1 if lo else 5 if _LOD[0] else 10,trim).xf(Q))
        if lo:
            for j in range(8): v0,v1=Lv*j/8,Lv*(j+1)/8; f0,f1=[flare*(q/Lv)**3 for q in (v0,v1)]; R.append(prism(np.array([(v0-.02,f0+.0),(v1+.04,f1+.0),(v1+.04,f1+.09),(v0-.02,f0+.03)]),-Lu/2,Lu/2,3,col(c)*(1+.10*(-1)**j*.6)).xf(Q))
        else: R.append(tiles(Lu,Lv,c,seed*2+(s>0),tw,ex,flare,True,moss).xf(M))
        for e in (-1,1): W.append(extrude([np.r_[np.c_[vv,fl+.075],np.c_[vv,fl-.20][::-1]]],.07,col(trim)*.92,col(trim)*.92).xf(Q@T(0,0,e*(Lu/2+.015))))
    n=max(int(Lu/(.8 if _LOD[0] else .36)),3)
    if lo: R.append(rbox(.24,.12,Lu,.05,col(c)*.85,n=1).xf(T(0,top+.05,0)))
    else: r=rnd(seed+5); cp=lathe([(0,0),(.135,0),(.150,.02),(.150,.36),(.135,.40),(0,.40)],5 if _LOD[0] else 12); R+= [cp.xf(T(0,top+.0,-Lu/2+(i+.5)*Lu/n-.5*Lu/n)@RX(math.pi/2)@S(1,Lu/n/.36,1.),col(c)*r.uniform(.74,.98)) for i in range(n)]
    for m in R+W: z=m.V[:,2]; k=1-np.clip(np.abs(z)/(Lu/2),0,1)**2; m.V[:,1]-=sag*k*(L/5.)
    K.add('roof',*R); K.add('beam' if False else 'wood',*W); return a
def glassm(ww,hh,seed=0,n=11,arch=0.):
    """a lit window: a warm room, curtains, a plant on the sill. Painted into the glass"""
    r=rnd(900+seed); u=np.linspace(0,1,n*2+1); v=np.linspace(0,1,n+1); U,V=np.meshgrid(u,v,indexing='ij'); lx,ly=r.uniform(.3,.7),r.uniform(.45,.75); g=np.exp(-(((U-lx)/.42)**2+((V-ly)/.45)**2)); c=hexc('#e8862e')[None,None]*(.42+.30*V[...,None])+hexc('#ffd88a')[None,None]*(.75*g[...,None])
    cw=r.uniform(.12,.24)*(1+.7*(V-.25)**2); k=np.clip((np.abs(U-.5)-(.5-cw))/.05+.5,0,1)*(r.rand()<.8); f=.78+.22*np.cos(U*ww*46); cc=col(r.choice(['#ffe9c8','#ffd2a8','#f6e0d0','#ffe0b0'])); c=c*(1-k[...,None])+cc*(f*.62)[...,None]*k[...,None]
    if r.rand()<.8: pel=np.clip((V-(.90-.05*np.abs(np.sin(U*ww*9))))/.03,0,1)[...,None]; c=c*(1-pel)+cc*.45*pel
    if r.rand()<.45: q=np.clip(1.2-np.hypot((U-r.uniform(.35,.65))/.10,(V-.20)/.20),0,1)[...,None]; c=c*(1-q*.8)+hexc('#3a4a26')*.35*q*.8
    P=np.stack([(U-.5)*ww,(V-.5)*hh+arch*0,0*U],-1).reshape(-1,3); return Mesh(vtx(P,(0,0,1),c.reshape(-1,3),1.),grid_faces(n*2+1,n+1))
def blooms(w,seed=0,h=.16,c=None,n=None):
    """a box of flowers along x"""
    r=rnd(700+seed); k=Kit(); n=n or int(w*26); cs=c or [['#e8485a','#ff8a94'],['#ff9ac0','#fff0f4'],['#f2b233','#fff0b8'],['#8a6ad8','#d8c8ff'],['#ff7a4a','#ffd0a8']][seed%5]; G=[]
    lf=leafm(.17,.55,.7,'#3f7f4a','#8fc870',3,3); mid=_LOD[0]>0; n=max(int(n*(.4 if mid else 1)),3)
    for i in range(int(n*1.5)): G.append((T(r.uniform(-w/2,w/2),.0,r.uniform(-.06,.08))@RY(r.uniform(0,TAU))@RX(r.uniform(.2,1.3))@S(r.uniform(.7,1.3)),r.uniform(.75,1.2)))
    m=many(lf,rows([g for g,_ in G],np.array([[q]*3 for _,q in G]))); k.add('leaf',m); b=lathe([(0,-.030),(.030,-.022),(.046,.006),(.034,.030),(0,.040)],8) if not mid else lathe([(0,-.05),(.07,.0),(0,.06)],4); I=[(T(r.uniform(-w/2,w/2),r.uniform(.05,h),r.uniform(-.05,.12))@RX(r.uniform(-.2,.9))@S(r.uniform(.75,1.25)),col(cs[int(r.rand()<.4)])*r.uniform(.85,1.1)) for _ in range(n)]; k.add('goods0',many(b,rows([a for a,_ in I],np.array([q for _,q in I])))); return k.done()
def window(K,M,ww=.86,hh=1.05,trim='#f3ead8',shut=None,box=None,seed=0,lo=False,cross=(1,1),head=True):
    """a window standing on a wall: M puts its centre on the wall, +z outwards"""
    K.add('glass',glassm(ww,hh,seed,3 if lo else 5 if _LOD[0] else 11).xf(M@T(0,0,.012))); t=.075; fr=[rbox(ww+2*t,t,.13,.015,trim,n=1).xf(T(0,s*(hh/2+t/2),.045)) for s in (-1,1)]+[rbox(t,hh+.01,.13,.015,trim,n=1).xf(T(s*(ww/2+t/2),0,.045)) for s in (-1,1)]
    if lo: K.add('wood',*[m.xf(M) for m in fr[:0]],rbox(ww+.2,.09,.16,.02,trim,n=1).xf(M@T(0,-hh/2-.05,.06)),rbox(ww+.2,.09,.12,.02,trim,n=1).xf(M@T(0,hh/2+.05,.04)),rbox(.05,hh,.05,.01,trim,n=1).xf(M@T(0,0,.03)))
    else:
        fr+=[rbox(.036,hh,.050,.010,trim,n=1).xf(T((i+1)*ww/(cross[0]+1)-ww/2,0,.040)) for i in range(cross[0])]+[rbox(ww,.036,.046,.010,trim,n=1).xf(T(0,(i+1)*hh/(cross[1]+1)-hh/2,.040)) for i in range(cross[1])]+[rbox(ww+.30,.065,.22,.02,col(trim)*.96,n=1).xf(T(0,-hh/2-.095,.085))]
        if head: fr.append(rbox(ww+.26,.07,.17,.02,col(trim)*.98,n=1).xf(T(0,hh/2+.105,.065)))
        K.add('wood',*[m.xf(M) for m in fr])
    if shut is not None:
        sw=min(ww*.46,.44)
        for s in (-1,1):
            Q=M@T(s*(ww/2+t+sw/2+.02),0,.045)@RY(-s*.10); K.add('wood',rbox(sw,hh+.10,.045,.012,shut,n=1).xf(Q))
            if not lo and not _LOD[0]:
                for j in range(7): K.add('wood',rbox(sw-.11,.075,.03,.008,col(shut)*1.22,n=1).xf(Q@T(0,(j-3)*(hh-.06)/7,.028)@RX(.45)))
    if box is not None and not lo: K.add('wood',rbox(ww+.10,.17,.20,.02,'#8a5a3c',n=1).xf(M@T(0,-hh/2-.235,.155))); [K.add(k,m.xf(M@T(0,-hh/2-.145,.155))) for k,m in blooms(ww+.02,box).items()]
def door(K,M,dw=.92,dh=2.0,c='#2f7f8a',trim='#6a4238',lo=False,leaf=True,stones=True,lamp=True,step=True,seed=0):
    """a round-topped door in a stone arch. M puts the middle of its sill on the wall"""
    n=14; R=dw/2; hs=dh-R*.62; a=np.linspace(0,math.pi,n); arc=np.c_[np.cos(a)*R,hs+np.sin(a)*R*.62]; o=np.r_[[(-R,0),(R,0)],arc]
    if leaf:
        K.add('wood',extrude([o],.07,c,col(c)*.8).xf(M@T(0,0,.02)))
        if not lo:
            K.add('wood',*[rbox(.014,dh*.90 if abs(x)<.2 else hs*1.02,.012,.003,col(c)*.62,n=1).xf(M@T(x,dh*.46,.058)) for x in np.linspace(-R*.6,R*.6,4)],*[rbox(dw*.94,.10,.03,.01,col(c)*1.18,n=1).xf(M@T(0,y,.066)) for y in (.16,hs*.55,hs*.985)]); K.add('glass',lathe([(0,0),(.115,0)][::-1],18,'#ffb860',em=1.).xf(M@T(0,hs*.80,.066)@RX(math.pi/2))); K.add('wood',lathe([(.112,0),(.150,0),(.150,.035),(.112,.035)],20,trim).xf(M@T(0,hs*.80,.052)@RX(math.pi/2)))
            K.add('iron',sphere(.040,12,8,'#e8b850').xf(M@T(R*.68,hs*.48,.115)),*[rbox(dw*.42,.035,.018,.006,'#3a3238',n=1).xf(M@T(-R*.50,y,.084)) for y in (.40,hs*.86)])
        else: K.add('glass',rbox(.22,.22,.02,.01,'#ffb860',em=1.,n=1).xf(M@T(0,hs*.80,.06)))
    r=rnd(300+seed)
    if stones and not lo:
        for s in (-1,1):
            y=0.; j=0
            while y<hs-.04: h=min(r.uniform(.22,.32),hs-y); ww=.20 if j%2 else .27; K.add('stone',rbox(ww,h-.018,.17,.03,jit('#b8aa98',r,.10),n=1).xf(M@T(s*(R+ww/2+.01),y+h/2,.035))); y+=h; j+=1
        for i in range(7): q=(i+.5)/7*math.pi; w_=.235; K.add('stone',rbox(w_,.25,.18,.035,jit('#b8aa98' if i!=3 else '#c8bca8',r,.10),n=1).xf(M@T(math.cos(q)*(R+.13),hs+math.sin(q)*(R*.62+.13),.04)@RZ(q-math.pi/2)))
    elif lo: K.add('stone',rbox(dw+.44,dh+.24,.06,.02,'#a89a8a',True,n=1).xf(M@T(0,0,-.012)))
    if step: K.add('stone',rbox(dw+.62,.14,.62,.04,'#a89c90',True,n=1).xf(M@T(0,-.02,.34)),*([] if lo else [rbox(dw+1.0,.09,.95,.04,'#9a8e84',True,n=1).xf(M@T(0,-.06,.50))]))
    if lamp and not lo: walllamp(K,M@T(R+.52,hs*.98,0))
def walllamp(K,M):
    K.add('iron',tube(bez([(0,.10,0),(0,.20,.12),(0,.12,.22)],8),.012,6,'#2c2a36').xf(M),rbox(.07,.22,.02,.01,'#2c2a36',n=1).xf(M@T(0,.06,.01)),lathe([(.10,0),(.075,.05),(.02,.085),(0,.10)],6,'#2c2a36').xf(M@T(0,.02,.22)),lathe([(0,-.02),(.06,-.018),(.066,0)],6,'#2c2a36').xf(M@T(0,-.20,.22)),*[tube([(math.cos(q)*.066,-.20,.22+math.sin(q)*.066),(math.cos(q)*.09,.02,.22+math.sin(q)*.09)],.006,4,'#2c2a36').xf(M) for q in np.arange(6)/6*TAU]); K.add('glass',lathe([(0,-.195),(.056,-.19),(.080,.015),(0,.02)],10,'#ffc060',em=1.6).xf(M@T(0,0,.22)))
_pb=[]
def pebs():
    """four plain rounded stones, light enough to use by the hundred"""
    if not _pb:
        for i in range(4): m=sphere(1,9,7,'#ffffff'); p=m.V[:,:3]; n=fbm(p[:,0]*1.2+i*5,p[:,1]*1.2,p[:,2]*1.2,2); m.V[:,:3]=np.sign(p)*np.abs(p)**.80*(.80+.42*n)[:,None]; _renorm(m); _pb.append(m)
    return _pb
def stonebase(K,w,d,h=.42,seed=0,lo=False,skip=None):
    """a course of field stones round the foot of the walls. skip: (x0,x1) left free at the front"""
    r=rnd(500+seed); 
    if lo or _LOD[0]: K.add('stone',rbox(w+.12,h,d+.12,.04,'#a3968c',True,n=1)); return
    st=pebs(); I=[[],[],[],[]]
    def run(L,put,free=None):
        for j,(y,hh) in enumerate(((h*.24,h*.62),(h*.72,h*.60))):
            x=-L/2-.05
            while x<L/2: 
                q=r.uniform(.30,.56); m=x+q/2; x+=q*.90
                if free and free[0]<m<free[1]: continue
                k=r.randint(0,4); I[k].append((put(min(m,L/2))@T(0,y+r.uniform(-.02,.02),0)@RZ(r.normal(0,.12))@S(q*.56,hh*.56,.13),col(r.choice(['#a89c92','#b8aa98','#94908e','#a09a90','#b0a4a0']))*r.uniform(.85,1.12)))
    run(w,lambda x:T(x,0,d/2),skip); run(w,lambda x:T(x,0,-d/2)); run(d,lambda x:T(w/2,0,x)@RY(math.pi/2)); run(d,lambda x:T(-w/2,0,x)@RY(math.pi/2))
    for k in range(4):
        if I[k]: K.add('stone',many(st[k],rows([a for a,_ in I[k]],np.array([c for _,c in I[k]]))))
def chimney(K,x,z,y0,y1,s=.62,c='#b8705a',lo=False):
    K.add('brick',rbox(s,y1-y0,s,.02,c,True,n=1).xf(T(x,y0,z)),rbox(s+.12,.12,s+.12,.02,col(c)*.8,True,n=1).xf(T(x,y1-.24,z)),rbox(s+.16,.11,s+.16,.025,'#9a8f88',True,n=1).xf(T(x,y1,z)))
    if not lo and not _LOD[0]: K.add('brick',*[lathe([(.10,0),(.12,.02),(.105,.10),(.10,.34),(.125,.36),(.12,.40),(.085,.40),(.08,.1)],14,'#c87a56').xf(T(x+dx,y1+.09,z)) for dx in (-.14,.15)])
def gable(K,w,d,h,rh,c): K.add('wall',extrude([np.array([(-w/2,h-.05),(w/2,h-.05),(0,h+rh)])],d,c,c))
def timbers(K,w,y0,y1,rh,z,c,seed=0,lo=False,wx=(),ww=.80,gw=0.):
    """beams on a gable front, in the plane z. wx: window centres on the upper floor, ww their width; gw: width of the window in the gable. Beams go round the windows"""
    t=.055; n=np.array([0,0,1.]); f=lambda a,b,k=.15:K.add('wood',slab_box((a[0],a[1],z),(b[0],b[1],z),k,t*2,n,jit(c,rnd(seed),.05))); H=y1-y0
    if H>0:
        e=ww/2+.17; xs=sorted([-w/2+.075,w/2-.075]+[x+s*e for x in wx for s in (-1,1)]); [f((x,y0),(x,y1)) for x in xs]; f((-w/2,y1),(w/2,y1),.19); f((-w/2,y0+.06),(w/2,y0+.06),.17)
        for i,(p,q) in enumerate(zip(xs,xs[1:])):
            m=(p+q)/2
            if any(abs(m-x)<e*.5 for x in wx): f((p,y0+H*.24),(q,y0+H*.24),.11); f((m,y0+.1),(m,y0+H*.24),.10)
            elif q-p>.45: g=1 if m<0 else -1; f((p if g>0 else q,y0+.12),(q if g>0 else p,y1-.12),.11)
    if rh>0:
        g=lambda x:y1+rh*(1-abs(x)/(w/2)); q=y1+rh*.56; a=w/2*(1-.56); e=gw/2+.17; f((-w/2,y1),(w/2,y1),.19); f((-a,q),(a,q),.14); f((0,q),(0,g(0)-.1),.13)
        for s in (-1,1): f((s*e,y1),(s*e,q),.13); f((s*(e+.10),y1+.08),(s*min(w*.40,a+w*.06),g(min(w*.40,a+w*.06))-.12),.11)
def awning(w=2.4,out=1.05,drop=.55,c='#d8584a',c2='#fff2dc',n=10,val=.20):
    g=(3,4,5,2) if _LOD[0] else (5,7,9,4)
    """striped shop awning: hangs from its back edge at the origin, +z out, with a scalloped edge"""
    P=[]; 
    for i in range(n):
        x0,x1=-w/2+w*i/n,-w/2+w*(i+1)/n; u=np.linspace(0,1,g[0]); v=np.linspace(0,1,g[1]); U,V=np.meshgrid(u,v,indexing='ij'); X=x0+(x1-x0)*U; Y=-drop*(V**1.25)-.02*np.sin(U*math.pi)*V; Z=out*V; q=np.stack([X,Y,Z],-1).reshape(-1,3); F=grid_faces(g[0],g[1]); N=normals(q,F); s=1 if N[:,1].mean()>0 else -1; cc=col(c if i%2 else c2); P.append(Mesh(vtx(q,N*s,cc),F if s>0 else F[:,::-1])); w2=np.linspace(0,1,g[3]); U,V=np.meshgrid(np.linspace(0,1,g[2]),w2,indexing='ij'); q=np.stack([x0+(x1-x0)*U,-drop-.02*np.sin(U*math.pi)-val*V*(.55+.45*np.sin(U*math.pi)**.6),out+.012+0*U],-1).reshape(-1,3); F=grid_faces(g[2],g[3]); P.append(Mesh(vtx(q,(0,0,1),cc*.96),F))
    return merge(P)
def emblem(kind):
    """a small painted sign picture, about .3 across, facing +z"""
    if kind=='bakery': return merge([sphere(1,16,10,'#d8903f').xf(S(.17,.095,.06))]+[rbox(.02,.10,.03,.008,'#f4d09a',n=1).xf(T(x,.02,.05)@RZ(-.5)) for x in (-.07,0,.07)])
    if kind=='books': return merge([rbox(.15,.20,.05,.012,'#b8463a',n=1).xf(T(s*.078,0,0)@RY(-s*.35)) for s in (-1,1)]+[rbox(.13,.17,.03,.006,'#fff4dc',n=1).xf(T(s*.075,.004,.022)@RY(-s*.35)) for s in (-1,1)])
    if kind=='toys': return merge([sphere(.095,18,12,'#c88a4f').xf(T(0,-.01,0)@S(1,1,.7)),*[sphere(.042,12,8,'#c88a4f').xf(T(s*.075,.075,0)) for s in (-1,1)],sphere(.045,12,8,'#f4dcb8').xf(T(0,-.035,.055)),sphere(.014,8,6,'#2a1a14').xf(T(0,-.02,.10)),*[sphere(.013,8,6,'#2a1a14').xf(T(s*.036,.022,.066)) for s in (-1,1)]])
    if kind=='flowers': return merge([sphere(.05,12,8,'#f2b84a').xf(S(1,1,.7))]+[sphere(.055,12,8,'#ff8aa8').xf(T(math.cos(a)*.092,math.sin(a)*.092,0)@S(1,1,.5)) for a in np.arange(6)/6*TAU])
    if kind=='tea': return merge([lathe([(0,-.10),(.07,-.10),(.125,-.02),(.135,.07),(.12,.075),(0,.06)],20,'#4a8fb0').xf(S(1,1,.6)),tube(bez([(.12,.04,0),(.20,.02,0),(.17,-.06,0),(.09,-.07,0)],8),.018,7,'#4a8fb0'),*[tube(bez([(x,.10,0),(x+.02,.14,0),(x-.01,.18,0)],6),.008,5,'#ffffff') for x in (-.05,.03)]])
    if kind=='clocks': return merge([lathe([(0,0),(.13,0),(.14,.02),(.13,.04),(0,.04)],24,'#d8a848').xf(RX(math.pi/2)),lathe([(0,.041),(.112,.041)][::-1],24,'#fff8e8').xf(RX(math.pi/2)),rbox(.014,.085,.012,.003,'#2a2430',n=1).xf(T(0,.036,.05)),rbox(.060,.014,.012,.003,'#2a2430',n=1).xf(T(.026,0,.05))])
    return merge([sphere(.085,16,10,'#f58a24').xf(T(-.045,-.02,0)@S(1,1,.7)),sphere(.080,16,10,'#e85a4a').xf(T(.055,-.025,.01)@S(1,1,.7)),leafm(.12,.5,.4,'#4f9a4f','#8fc870',3,4).xf(T(0,.05,.02)@RZ(-.7))])
def sign(K,M,kind,c='#fff0d4',edge='#7a4a34'):
    """a board hanging from an iron arm that sticks out of the wall"""
    K.add('iron',tube([(0,.36,0),(0,.36,.92)],.016,6,'#2c2a36').xf(M),tube(bez([(0,.02,0),(0,.10,.22),(0,.28,.34),(0,.36,.58)],10),.012,6,'#2c2a36').xf(M),*[tube([(0,.35,z),(0,.24,z)],.006,4,'#2c2a36').xf(M) for z in (.32,.76)]); B=M@T(0,0,.54)@RY(math.pi/2); o=np.array([(.30*math.copysign(abs(math.cos(q))**.7,math.cos(q)),.25*math.copysign(abs(math.sin(q))**.7,math.sin(q))) for q in np.arange(28)/28*TAU]); K.add('wood',extrude([o],.05,edge,edge).xf(B)); [K.add('goods0',extrude([o*.87],.012,c,c).xf(B@T(0,0,s*.026)),emblem(kind).xf(B@T(0,0,s*.036)@RY(0 if s>0 else math.pi)@S(1.05))) for s in (-1,1)]
def goods(kind,w,d,seed=0):
    """what stands on one shelf, w wide: lit from inside the shop"""
    r=rnd(1100+seed+hash(kind)%97 if False else 1100+seed+sum(map(ord,kind))); P=[]; x=-w/2+.06
    while x<w/2-.05:
        z=r.uniform(-d*.2,d*.2)
        if kind=='bakery':
            q=r.uniform(.15,.21); c=jit(r.choice(['#c98d52','#b87a42','#dba868']),r,.07); lt=col('#f2dcb0'); j=r.randint(0,4)
            if j==0: B=[sphere(1,16,10,c).xf(T(0,.06,0)@S(q*.55,.075,.080))]+[rbox(.016,.012,.10,.005,lt).xf(T(e*q*.26,.128-.018*abs(e),0)@RY(.55)) for e in (-1,0,1)]   # a loaf with three cuts
            elif j==1: B=[sphere(1,14,9,c).xf(T(e,.040+h,g)@S(.052,.040,.052)) for e,g,h in ((-.05,.03,0),(.05,.03,0),(0,-.04,0),(0,.005,.055))]                              # a heap of rolls
            elif j==2: B=[sphere(1,12,8,c).xf(T((k-2)*.036,.036+.010*(2-abs(k-2)),.022*abs(k-2)**1.5)@S(.030,.030+.008*(2-abs(k-2)),.040)) for k in range(5)]                   # a croissant
            else: B=[lathe([(0,0),(q*.46,0),(q*.52,.04),(q*.44,.095),(q*.2,.125),(0,.13)],18,cols=[c,c,c,c*1.05,lt*.95,lt])]                                                  # a round loaf dusted with flour
            P.append(merge(B).xf(T(x+q/2,0,z)))
        elif kind=='books': q=r.uniform(.035,.06); h=r.uniform(.22,.31); P.append(rbox(q*.94,h,.18,.006,jit(r.choice(['#b8463a','#2f6f8a','#d8a03a','#4f7f4a','#6a4a8a','#c86a4a']),r),True,n=1).xf(T(x+q/2,0,z*.2)))
        elif kind=='toys': q=r.uniform(.13,.19); cc=jit(r.choice(['#e8584a','#4a90d8','#f2b83a','#5fae6a','#b070c8']),r,.05); P.append([sphere(q*.45,14,9,cc).xf(T(x+q/2,q*.45,z)),rbox(q*.8,q*.8,q*.8,.015,cc,True,n=1).xf(T(x+q/2,0,z)@RY(r.uniform(-.4,.4))),lathe([(0,0),(q*.4,0),(q*.4,.03),(q*.28,.05),(q*.30,.10),(q*.18,.12),(q*.2,.17),(0,.2)],14,cc).xf(T(x+q/2,0,z))][r.randint(0,3)])
        elif kind=='flowers': q=r.uniform(.17,.22); P.append(lathe([(0,0),(.055,0),(.075,.12),(.08,.13),(0,.12)],14,jit('#c8704a',r)).xf(T(x+q/2,0,z))); cc=jit(r.choice(['#ff8aa8','#ffd25e','#fff0f4','#b9a6f2','#ff7a4a']),r,.05); P+=[sphere(.036,8,6,cc).xf(T(x+q/2+r.normal(0,.045),.20+r.uniform(0,.12),z+r.normal(0,.03))) for _ in range(8)]+[sphere(.05,8,6,'#5f9a55').xf(T(x+q/2+r.normal(0,.03),.16,z)) for _ in range(3)]
        elif kind=='tea': q=r.uniform(.12,.17); cc=jit(r.choice(['#4a8fb0','#e8e0d0','#d87a5a','#7ab09a']),r,.05); P.append(lathe([(0,0),(q*.28,0),(q*.46,.05),(q*.42,.11),(q*.2,.14),(.012,.16),(0,.17)],14,cc).xf(T(x+q/2,0,z)))
        elif kind=='clocks': q=r.uniform(.15,.22); P+=[emblem('clocks').xf(T(x+q/2,.15,z*.2)@S(q/.30))]
        else: q=r.uniform(.09,.11); P.append(sphere(q*.48,12,8,jit(r.choice(['#f58a24','#e8483f','#8ab04a','#f2c03a']),r,.05)).xf(T(x+q/2,q*.48,z)))
        x+=q*1.06
    return merge(P)
def _backwall(w,h):
    u=np.linspace(0,1,13); v=np.linspace(0,1,9); U,V=np.meshgrid(u,v,indexing='ij'); g=np.exp(-((U-.5)/.42)**2-((V-.62)/.5)**2)[...,None]; c=hexc('#a8622c')*(1-g)*.75+hexc('#ffd08a')*g; return Mesh(vtx(np.stack([(U-.5)*w,(V-.5)*h,0*U],-1).reshape(-1,3),(0,0,1),c.reshape(-1,3),1.35),grid_faces(13,9))
def shopfront(K,w,z,kind,h=2.5,trim='#4a6a5a',seed=0,lo=False,x0=0.,ww=None):
    """a display window with goods on two shelves behind it, an awning and a hanging sign"""
    ww=ww or w*.52; hh=1.40; y=.62+hh/2; M=T(x0,y,z)
    if lo or _LOD[0]: K.add('glass',glassm(ww,hh,seed,3 if lo else 6).xf(M@T(0,0,.02))); K.add('wood',*[rbox(.06,hh+.04,.06,.012,trim).xf(M@T(q*ww/6,0,.05)) for q in (-3,-1,1,3)],rbox(ww+.2,.12,.16,.02,trim).xf(M@T(0,hh/2+.03,.05)))
    if lo or _LOD[0]: K.add('wood',rbox(ww+.2,.5,.14,.02,trim,True,n=1).xf(T(x0,.12,z+.03)))
    else:
        dp=.46; K.add('goods',_backwall(ww,hh).xf(M@T(0,0,.012)),*[goods(kind,ww-.08,.24,seed*3+j).xf(M@T(0,yy,.20)) for j,yy in enumerate((-hh/2+.035,.02))]); K.V=None; g=K.P['goods']; [m.V.__setitem__((slice(None),9),np.maximum(m.V[:,9],.55)) for m in g]
        K.add('wood',rbox(ww+.10,.05,dp,.012,'#c89a68',n=1).xf(M@T(0,-hh/2,dp/2)),rbox(ww-.04,.03,.26,.008,'#c89a68',n=1).xf(M@T(0,0.,.20)),rbox(ww+.18,.10,dp+.10,.02,trim,n=1).xf(M@T(0,hh/2+.05,dp/2)),*[rbox(.075,hh+.06,.075,.015,trim,n=1).xf(M@T(s*(ww/2+.02),0,dp)) for s in (-1,1)],*[rbox(.05,hh+.04,.05,.012,trim,n=1).xf(M@T(q*ww/6,0,dp)) for q in (-1,1)],*[rbox(.05,hh+.04,dp,.012,trim,n=1).xf(M@T(s*(ww/2+.03),0,dp/2)) for s in ()],rbox(ww+.22,.07,.09,.015,trim,n=1).xf(M@T(0,hh/2-.02,dp)),rbox(ww+.16,.54,dp+.04,.03,trim,True,n=1).xf(T(x0,.09,z+dp/2)),*[rbox(ww/3-.09,.30,.03,.015,col(trim)*1.35,n=1).xf(T(x0+(j-1)*ww/3,.36,z+dp+.02)) for j in range(3)])
def cottage(w=4.6,d=4.2,h=2.6,up=0.,rh=2.6,ridge='z',wall='#ead8bd',roof='#b8523f',trim='#6a4238',frame='#f3ead8',dc='#2f7f8a',shut=None,seed=0,timber=False,shop=None,awn=('#d8584a','#fff2dc'),chim=1,boxes=True,hole=False,dx=None,lo=False,dw=.92,dh=2.02,jut=.22,ivy=False,lod=None):
    """a small house, front towards +z, feet at y=0. up: height of a second storey; shop: what it sells; hole: a real open doorway with a room behind it"""
    if lod is not None:
        k={a:b for a,b in locals().items() if a not in ('lod','lo')}; _LOD[0]=lod
        try: return cottage(**k,lo=lod==2)
        finally: _LOD[0]=0
    K=Kit(); r=rnd(seed); z=d/2; dx=(w*.30 if shop else -w*.22) if dx is None else dx; W1=wall if not timber or up else wall
    if hole:
        ho=dw/2; tk=.16; L_=w/2+dx-ho; R_=w/2-dx-ho; hs=dh-ho*.62; n=12; a=np.linspace(0,math.pi,n); arc=np.c_[dx+np.cos(a)*ho,hs+np.sin(a)*ho*.62]; o=np.r_[[(-w/2,0),(dx-ho,0)],arc[::-1],[(dx+ho,0),(w/2,0),(w/2,h),(-w/2,h)]]
        K.add('wall',extrude([o],tk,wall,wall).xf(T(0,0,z-tk/2)),rbox(tk,h,d-.02,.02,wall,True,n=1).xf(T(-w/2+tk/2,0,0)),rbox(tk,h,d-.02,.02,wall,True,n=1).xf(T(w/2-tk/2,0,0)),rbox(w-.02,h,tk,.02,wall,True,n=1).xf(T(0,0,-z+tk/2)),rbox(w-.06,.06,d-.06,.01,wall,True,n=1).xf(T(0,h-.06,0))); K.add('beam',rbox(w-.06,.03,d-.06,.008,'#a8703f',True,n=1))
    else: K.add('wall',rbox(w,h,d,.05,wall,True,n=1))
    ov=jut if up else 0.; W2,D2=w+2*ov*(ridge=='x' and 0 or 1),d+2*ov; top=h+up
    if up:
        K.add('wall',rbox(W2,up,D2,.05,wall,True,n=1).xf(T(0,h,0))); K.add('wood',*[rbox(.16,.17,.42,.02,trim,n=1).xf(T(x,h-.10,z+ov-.12)) for x in (np.linspace(-w/2+.15,w/2-.15,6) if not lo else ())],rbox(W2+.06,.16,D2+.06,.02,trim,n=1).xf(T(0,h+.03,0)))
    a=None
    if ridge=='z': gable(K,W2,D2,top,rh,wall); K.add('roof'); roof2(K,W2,D2,rh,top,roof,seed,lo=lo,trim=trim)
    else:
        Q=Kit(); gable(Q,D2,W2,top,rh,wall); roof2(Q,D2,W2,rh,top,roof,seed,lo=lo,trim=trim); [K.add(k,*[m.xf(RY(math.pi/2)) for m in v]) for k,v in Q.P.items()]
    zf=z+ov; 
    if timber: timbers(K,W2,h if up else top,top,rh if ridge=='z' else 0.,zf+.02,trim,seed,lo,(-W2*.24,W2*.24) if up else (),.80,.66)
    if not up and timber is False: K.add('wood',*[rbox(.17,h,.17,.02,trim,True,n=1).xf(T(s*(w/2-.03),0,z-.03)) for s in (-1,1)] if seed%2 else [])
    stonebase(K,w,d,.44,seed,lo,(dx-dw/2-.25,dx+dw/2+.25) if not hole else (dx-dw/2-.25,dx+dw/2+.25))
    door(K,T(dx,.0,z+.0),dw,dh,dc,trim,lo,leaf=not hole,seed=seed)
    wn=lambda M,ww=.86,hh=1.05,sd=0,bx=True,sh=True,cr=(1,1):window(K,M,ww,hh,frame,shut if sh else None,(seed+sd)%5 if (boxes and bx) else None,seed*7+sd,lo,cr)
    if shop: shopfront(K,w,z,shop,h,shut or trim,seed,lo,-w*.17,w*.54); 
    else:
        x=w*.20 if dx<0 else -w*.20; wn(T(x,1.50,z),min(1.10,w*.24),1.10,0)
        if w>5.2: wn(T(w*.40 if dx<0 else -w*.40,1.50,z),.62,1.10,9,sh=False)
    if up: [wn(T(s*W2*.24,h+up*.54,zf),.80,1.0,3+j,sh=not timber) for j,s in enumerate((-1,1))]
    if ridge=='z': wn(T(0,top+rh*.30,zf),.66,.80,5,bx=not up,sh=rh>2.2 and not timber)
    elif not lo or True: # a dormer looking out of the roof
        th=math.atan2(rh,D2/2); zz=D2/2*.52; yy=top+rh*(1-zz/(D2/2)); D_=Kit(); D_.add('wall',rbox(1.15,1.05,1.5,.03,wall,True,n=1)); gable(D_,1.15,1.5,1.05,.62,wall); roof2(D_,1.15,1.5,.62,1.05,roof,seed+3,.20,.05,0.,lo,trim,0.,.26,.22); [K.add(k,*[m.xf(T(0 if not up else 0,yy-.30,zz-.32)) for m in v]) for k,v in D_.P.items()]; wn(T(0,yy-.30+.62,zz-.32+.75),.56,.66,6,bx=False,sh=False)
    for s in (-1,1): # sides
        wn(T(s*(w/2),1.5,-.15*d)@RY(s*math.pi/2),.74,1.0,10+s,bx=False,sh=not lo and shut is not None); 
        if up: wn(T(s*(W2/2),h+up*.52,.0)@RY(s*math.pi/2),.74,.95,14+s,bx=False,sh=False)
    if chim: cx,cz=(w*.26,-d*.22) if ridge=='z' else (-w*.32,-d*.12); chimney(K,cx,cz,top+(.0 if lo else .2),top+rh+.85,lo=lo)
    if shop: K.add('cloth',awning(w*.60,1.05,.50,*awn).xf(T(-w*.17,2.46,z+.04)))
    if shop and not _LOD[0]: sign(K,T(w/2-.18,2.42,z+ov*.0),shop)
    if ivy and not lo:
        q=rnd(seed+60); n=900 if not _LOD[0] else 220; x=np.clip(-w/2+np.abs(q.normal(0,.55,n)),-w/2,w*.1); y=q.uniform(.1,h-.15,n)*(1-.30*(x+w/2)/w*2); M=[T(a,b,z+.03+q.uniform(0,.07))@RZ(math.pi+q.normal(0,.7))@RX(q.uniform(-.5,.1))@S(q.uniform(.12,.20)*(1.8 if _LOD[0] else 1.)) for a,b in zip(x,np.maximum(y,.1)) if not(abs(a-dx)<dw/2+.14 and b<dh+.14)]; K.add('leaf',many(LEAFQ,rows(M,np.array([col(q.choice(['#4f8f4a','#3f7a48','#6fae5a','#7fb868']))*q.uniform(.7,1.15) for _ in M]))))
    o=K.done()
    if 'goods0' in o: g=o.pop('goods0'); o['misc']=g
    return o
MATS['misc']=mat(wrap=.42,rim=.3,spec=.06,gloss=20,namp=.08,nscale=22)
def put(s,parts,I,lit=.25,static=True,tint=None,curv=0.,mats=None,skip=()):
    """draw copies of a model. lit: how brightly its windows shine"""
    for k,m in parts.items():
        if k in skip: continue
        mt=MATS[k]; 
        if k=='glass': mt=gmat(mt,em=lit)
        elif k=='goods': mt=gmat(mt,em=lit*.30)
        if curv: mt=gmat(mt,curv=curv)
        if mats and k in mats: mt=mats[k]
        J=I if tint is None or k not in tint else _tinted(I,tint[k]); s.draw(m,J,mt,static=static)
# ------------------------------------------------------------------ trees and plants
MATS['bark']=mat(flags=BARK,namp=.95,nbump=1.,rim=.3,wrap=.25); MATS['needle']=mat(flags=TWO|SOFTN,trans=.30,wrap=.45,rim=.15,wamp=.010,wfreq=1.3)
def leaves(P,N,size,c,seed=0,birth=None,cen=None,curl=.35,flex=.6,fine=False):
    """leaves at points P that face along N (n,3); every leaf is a small folded card that keeps the soft shading of the whole crown"""
    r=rnd(4000+seed); n=len(P); N=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); F_=N+r.normal(0,curl,(n,3)); F_/=np.linalg.norm(F_,axis=1,keepdims=True); d=r.normal(0,1,(n,3))+np.array([0,-.55,0]); d-=F_*(d*F_).sum(1,keepdims=True); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); x=np.cross(d,F_); s=np.broadcast_to(size,n)*r.uniform(.72,1.25,n)
    o=((0,0,0),(.24,.20,.05),(.31,.50,.07),(.17,.80,.02),(0,1.,-.10),(-.17,.80,.02),(-.31,.50,.07),(-.24,.20,.05)) if fine else ((0,0,0),(.30,.45,.07),(0,1.,-.10),(-.30,.45,.07)); h_=len(o); V=np.zeros((n,h_,12),f4); c=np.broadcast_to(c,(n,3)); 
    for k,(a,b,h) in enumerate(o): V[:,k,:3]=P+(x*a+d*(b-.4)+F_*h)*s[:,None]; V[:,k,6:9]=c*(.86+.24*b); V[:,k,10]=flex*b
    V[:,:,3:6]=N[:,None]; V[:,:,11]=0. if birth is None else np.asarray(birth)[:,None]; i=np.arange(n)[:,None]*h_; F=np.concatenate([i+np.array([[0,j,j+1]]) for j in range(1,h_-1)]); m=Mesh(V.reshape(-1,12),F)
    if birth is not None: m.cen=np.ascontiguousarray(np.repeat(P if cen is None else cen,h_,0),f4)
    return m
def crown(lumps,n,size,c1,c2,seed=0,dark=.42):
    """a leafy crown: lumps = [(centre, radii)], n leaves over their outside, shaded from c1 (below, inside) to c2 (above)"""
    r=rnd(2000+seed); L=[(np.asarray(a,float),np.asarray(b,float)) for a,b in lumps]; w=np.array([b[0]*b[1] for _,b in L]); w/=w.sum(); i=r.choice(len(L),int(n*2.2),p=w); u=r.normal(0,1,(len(i),3)); u/=np.linalg.norm(u,axis=1,keepdims=True); A=np.array([a for a,_ in L]); B=np.array([b for _,b in L]); P=A[i]+u*B[i]*r.uniform(.90,1.06,(len(i),1)); ok=np.ones(len(P),bool)
    for a,b in L: ok&=((((P-a)/b)**2).sum(1)>.80)
    ok&=~((u[:,1]<-.55)&(r.rand(len(u))<.6)); P,u,i=P[ok][:n],u[ok][:n],i[ok][:n]; ctr=(A*w[:,None]).sum(0); q=P-ctr; R=np.linalg.norm(q,axis=1).max(); N=u/B[i]*B[i].mean(1,keepdims=True)*.75+q/R*.8+np.array([0,.18,0]); y=(P[:,1]-(A[:,1]-B[:,1]).min())/((A[:,1]+B[:,1]).max()-(A[:,1]-B[:,1]).min()); k=np.clip(.15+.60*y+.28*u[:,1]+r.normal(0,.10,len(P)),0,1)[:,None]; c=(col(c1)*(1-k)+col(c2)*k)*(1+r.normal(0,.10,(len(P),1)))*(1+r.normal(0,.04,(len(P),3)))
    inner=merge([sphere(1,14,9,col(c1)*dark).xf(T(a)@S(*(b*.86))) for a,b in L]); return leaves(P,N,size,np.maximum(c,.002),seed),inner
def roundtree(seed=0,c1='#2f6a3f',c2='#9ad06a',H=4.6,R=1.55,n=4600,size=.205,lo=False):
    """a garden tree"""
    r=rnd(1500+seed); y=H-R*1.02; L=[((0,y,0),(R*.72,R*.70,R*.72))]+[((math.cos(a)*R*q,y+R*h,math.sin(a)*R*q),(R*e,R*e*.86,R*e)) for a,q,h,e in zip(np.arange(8)/8*TAU+r.uniform(-.3,.3,8),r.uniform(.42,.60,8),r.uniform(-.34,.36,8),r.uniform(.40,.54,8))]+[((r.uniform(-.2,.2),y+R*.55,r.uniform(-.2,.2)),(R*.50,R*.46,R*.50))]
    if lo: n,size=int(n*.13),size*2.4
    a,b=crown(L,n,size,c1,c2,seed); K=Kit(); K.add('leaf',a,b); t=np.linspace(0,1,7); P=np.c_[.05*np.sin(t*4+seed),t*(y-R*.1),.04*np.cos(t*3+seed)]; K.add('bark',tube(P,np.array([.24,.17,.14,.125,.115,.105,.09])*(H/4.6)**.6,8 if not lo else 5,'#7a5442'))
    if not lo: K.add('bark',*[tube(bez([P[4],P[4]+(np.array(c)-P[4])*.5+np.array([0,.1,0]),np.array(c)],6),np.linspace(.07,.03,6),6,'#7a5442') for c,_ in L[1:9:2]])
    return K.done()
def pinetree(seed=0,c1='#1b4a42',c2='#6fae7c',H=6.4,R=1.75,tiers=9,snow=0.,lo=False):
    """a fir: full drooping boughs in loose tiers, each one a fan of needle sprays, and a cap of snow along every bough if asked"""
    r=rnd(1700+seed); K=Kit(); P=[];N=[];C_=[];Sz=[];D=[];SV=[];SF=[]; k0=0; y0=.55; m_=11 if not lo else 6; tiers=tiers if not lo else 7
    for j in range(tiers*2):
        q=(j+.5)/(tiers*2); q=clamp(q+(.030 if j%2 else -.012)+r.uniform(-.008,.008)); y=y0+(H-y0-.35)*q**.94; Rj=(R*(1-q)**.88+.16)*(1. if j%2==0 else .86); n=max(int(m_*(1-q*.55)),4); ph=r.uniform(0,TAU)
        for i in range(n):
            a=ph+i/n*TAU+r.uniform(-.16,.16); L=Rj*r.uniform(.88,1.12); m=max(int(L/(.21 if not lo else .46))+1,2); d=np.array([math.cos(a),0,math.sin(a)]); x=np.array([-d[2],0,d[0]]); dr=.42+.25*(1-q); at=lambda f:d*L*f+np.array([0,y+.16*L*f-dr*L*f**1.7,0])
            for k in range(m):
                f=.16+.84*(k+.5)/m; p=at(f); tn=nrm(at(f+.05)-at(f-.05))
                for sd in ((-1,0,1) if not lo else (-1,1)): P.append(p+x*sd*.06); D.append(nrm(tn*(1.-.25*abs(sd))+x*sd*.95*(1.1-f*.45)+np.array([0,-.10,0]))); N.append(nrm(d*.65+np.array([0,.62,0])+x*sd*.30)); g=clamp(.25*f+.75*f*f); C_.append((col(c1)*(1-g)+col(c2)*g)*(.50+.62*f)*(.82+.30*q)*r.uniform(.84,1.14)); Sz.append((.50 if not lo else .92)*(1.08-.42*q)*(.78+.34*(1-f)))
            if snow>0 and r.rand()<snow: # a soft ridge of snow lying along the bough
                f=np.linspace(.22,1.02,6 if not lo else 3); w=.20*(1.1-.45*q)*np.sin(np.clip((f-.10)/.98,0,1)*math.pi)**.45*r.uniform(.8,1.2); c=np.array([at(u) for u in f])+np.array([0,.035,0]); pr=((-1.,0),(-.62,.55),(0,.80),(.62,.55),(1.,0)) if not lo else ((-1.,0),(0,.75),(1.,0)); h=len(pr)
                G=np.array([[c[u]+x*w[u]*e[0]+np.array([0,w[u]*e[1],0]) for e in pr] for u in range(len(f))]); Nn=np.array([[nrm(x*e[0]*.8+np.array([0,.35+e[1],0])+d*.15) for e in pr] for u in range(len(f))]); SV.append(vtx(G.reshape(-1,3),Nn.reshape(-1,3),(.86,.92,1.))); fc=grid_faces(len(f),h); t_=np.cross(G[1,1]-G[0,1],G[0,2]-G[0,1]); fc=fc if t_[1]<0 else fc[:,::-1]; SF.append(fc+k0); k0+=len(f)*h
    P,N,C_,Sz,D=[np.array(q) for q in (P,N,C_,Sz,D)]; x=np.cross(D,N); x/=np.linalg.norm(x,axis=1,keepdims=True); o=((0,0,0),(.23,.42,.02),(0,1.,-.12),(-.23,.42,.02)); V=np.zeros((len(P),4,12),f4)
    for k,(a,b,h) in enumerate(o): V[:,k,:3]=P+(x*a+D*(b-.22)+N*h)*Sz[:,None]; V[:,k,6:9]=C_*(.70+.46*b); V[:,k,10]=.5*b
    V[:,:,3:6]=N[:,None]; i=np.arange(len(P))[:,None]*4; K.add('needle',Mesh(V.reshape(-1,12),np.concatenate([i+np.array([[0,1,2]]),i+np.array([[0,2,3]])])),lathe([(0,.50),(R*.50,.62),(R*.46,H*.16),(R*.26,H*.48),(R*.10,H*.78),(0,H*.95)],10 if not lo else 6,col(c1)*.42)); K.add('bark',lathe([(.24,0),(.17,.2),(.15,.9)],9 if not lo else 5,'#6a4a3a'))
    if SV: K.add('snow',Mesh(np.concatenate(SV),np.concatenate(SF)))
    return K.done()
MATS['snow']=mat(flags=TWO,wrap=.6,rim=.35,namp=.06,nscale=8)
def barktube(P,rad,birth,seg=40,seed=0,c1='#5a3a2c',c2='#a87a58',depth=.10,flare=0.):
    """a trunk or a heavy limb with deep, twisting ridges of bark"""
    P=np.asarray(P,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(int(L[-1]/.055),12); s=np.linspace(0,L[-1],n); from scipy.interpolate import CubicSpline
    C=np.c_[[CubicSpline(L,P[:,k])(s) for k in range(3)]].T; R=np.interp(s,L,rad); R=R*(1-.30*np.clip((s/L[-1]-.90)/.10,0,1)**2) if flare>0 else R; B=np.interp(s,L,birth); m=tube(C,R,seg,(1,1,1),B); th=np.repeat(np.arange(seg)/seg*TAU,n); y=np.tile(s,seg); ct=m.cen.copy(); N=(m.V[:,:3]-ct)/np.maximum(np.tile(R,seg),1e-6)[:,None]; k=max(int(round(R[0]*TAU/.085)),5)/TAU
    q=th+.35*np.sin(y*.9+seed)+.16*y; a=np.cos(q)*k,np.sin(q)*k; f=fbm(a[0]*1.0+seed*3.1,a[1]*1.0,y*.55+seed,4); f2=fbm(a[0]*2.6+seed,a[1]*2.6,y*1.5+seed*2,3); rg=1-np.abs(2*f-1)*2.2; rg=np.clip(rg,0,1)**.8; h=rg*.75+f2*.45; d=(h-.55)*depth*2
    if flare>0: e=np.exp(-y/(.62*R[0]/.62+.2)); d=d+flare*e*(np.maximum(np.cos(th*3.5+seed*1.3+.6*np.sin(th)),0)**1.6+.10)
    rr=np.tile(R,seg)*(1+d); m.V[:,:3]=ct+N*rr[:,None]; _renorm2(m,seg,n); g=np.clip(h*.95,0,1)[:,None]; m.V[:,6:9]=col(c1)*(.42+.40*g)*(1-g)+col(c2)*(.55+.55*g)*g; return m
def _renorm2(m,seg,n):
    P=m.V[:,:3].reshape(seg,n,3).astype(float); a=np.roll(P,-1,0)-np.roll(P,1,0); b=np.gradient(P,axis=1); N=np.cross(a,b); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); o=(N*(P-m.cen.reshape(seg,n,3))).sum(-1).mean(); m.V[:,3:6]=(N*(1 if o>0 else -1)).reshape(-1,3)
class BigTree:
    """the great tree: old bark, heavy roots, and a crown of small leaves in clouds round every twig. Grows through g (0..1) like Tree"""
    def __init__(s,seed=3,n=120000,size=.115,H=5.2,R0=.62,pal=('#1f5f3a','#3f9150','#a8d86a'),gold=0.,goldc=('#b8621c','#f0a030','#ffe08a'),lights=2600,fine=False,**k):
        t=Tree(seed=seed,H=H,R0=R0,leaves=10,lights=lights,**k); s.t=t; r=rnd(seed+70); Q=t.nodes; m=len(Q); ctr=np.array([0,np.percentile(Q[:,1],45),0]); R=np.percentile(np.linalg.norm((Q-ctr)*[1,1.15,1],axis=1),92); b0=np.zeros(m); i=r.randint(0,m,n); u=r.normal(0,1,(n,3)); u/=np.linalg.norm(u,axis=1,keepdims=True); q=.25*H/5.2*r.uniform(.35,1.15,(n,1))**.6; P=Q[i]+u*q*np.array([1.15,.80,1.15]); out=(P-ctr)/R; N=u*.62+out*.95+np.array([0,.20,0]); y=np.clip((P[:,1]-Q[:,1].min())/(Q[:,1].max()-Q[:,1].min()),0,1); d=np.clip(np.linalg.norm(out,axis=1),0,1.2); cl=r.normal(0,.13,m)[i]
        W=[]
        for j,(P_,R_,dep,b_) in enumerate(t.tubes):
            if dep==1: # the heavy limbs start well inside the trunk, so no joint shows
                d_=P_[1]-P_[0]; P_=np.r_[[P_[0]-np.array([d_[0]*.10,.42*H/5.2,d_[2]*.10])],P_]; R_=np.r_[R_[0]*1.18,R_[0]*1.12,R_[1:]]; b_=np.r_[b_[0],b_]
            if dep<=2: W.append(barktube(P_,R_,b_/t.maxl,[52,30,20][dep],j+seed,depth=[.105,.095,.08][dep],flare=.50 if dep==0 else 0.))
            else: W.append(tube(P_,R_,max(5,10-dep),birth=b_/t.maxl,cols=['#7a5642']*len(P_)))
        for j,(P_,R_,b_) in enumerate(t.rootl): W.append(barktube(P_,R_,b_,20,j+40+seed,depth=.09))
        s.wood=merge(W); k=np.clip(.05+.42*y+.30*u[:,1]*.8+.34*d**2-.05+cl+r.normal(0,.08,n),0,1)[:,None]; mix=lambda p:np.where(k<.5,col(p[0])*(1-2*k)+col(p[1])*2*k,col(p[1])*(2-2*k)+col(p[2])*(2*k-1)); c=mix(pal); cg=mix(goldc); w=np.clip(gold*1.5-(.30*(1-y)+.35*r.rand(n)),0,1)[:,None]*(gold>0); c=c*(1-w)+cg*w; c=c*(1+r.normal(0,.08,(n,1)))*(1+r.normal(0,.03,(n,3)))
        tb=memo_birth(t,Q); s.leaf=leaves(P,N,size*H/5.2,np.maximum(c,.002),seed,np.clip(tb[i]+r.uniform(0,.05,n),0,1),Q[i],.40,fine=fine); s.gp,s.gb,s.gr=t.gp,t.gb,t.gr; s.top,s.rad,s.ctr=t.top,t.rad,ctr
def memo_birth(t,Q):
    """when each twig appears: read back from the wood nearest to it"""
    from scipy.spatial import cKDTree
    return t.mesh.V[cKDTree(t.mesh.V[:,:3]).query(Q)[1],11]
def tuft(seed=0,n=60,h=.24,spread=.42,c=('#2f6f3a','#8fc860'),w=.013):
    """a tuft of fine grass, soft enough to sit in a meadow without glittering"""
    m=grass_patch(n,seed,h,c,spread,w); m.V[:,3:6]=nrm((.15,1.,.10)); return m
# ------------------------------------------------------------------ things that stand about
def lamp(h=3.1):
    """a street lamp with a glazed head. -> parts, height of its flame"""
    K=Kit(); c='#26303a'; K.add('iron',lathe([(.19,0),(.19,.05),(.13,.09),(.10,.34),(.075,.40),(.052,.52),(.042,h-.62),(.070,h-.58),(.050,h-.52),(.040,h-.44)],14,c),lathe([(0,h-.46),(.10,h-.45),(.115,h-.42),(.10,h-.40)],6,c),lathe([(.245,h+.02),(.250,h+.045),(.16,h+.15),(.055,h+.20),(.03,h+.26),(.045,h+.29),(0,h+.34)],6,c),*[tube([(math.cos(q)*.105,h-.41,math.sin(q)*.105),(math.cos(q)*.205,h+.03,math.sin(q)*.205)],.011,4,c) for q in np.arange(6)/6*TAU],*[tube(bez([(s*.04,h-.62,0),(s*.26,h-.66,0),(s*.30,h-.80,0),(s*.20,h-.84,0)],9),.012,5,c) for s in (-1,1)]); K.add('glass',lathe([(0,h-.40),(.090,h-.39),(.185,h+.01),(0,h+.02)],12,'#ffc468',em=1.5)); return K.done(),h-.16
def bench_():
    K=Kit(); K.add('beam',*[rbox(1.6,.045,.11,.012,jit('#9a6a42',rnd(i),.08),n=1).xf(T(0,.45,z)) for i,z in enumerate((-.14,0,.14))],*[rbox(1.6,.10,.035,.012,jit('#9a6a42',rnd(i+5),.08),n=1).xf(T(0,y,-.20-.03*i)@RX(-.18)) for i,y in enumerate((.66,.82))]); K.add('iron',*[tube(bez([(x,0,.18),(x,.42,.16),(x,.44,-.14),(x,.90,-.28)],10),.020,6,'#2c3038') for x in (-.66,.66)],*[tube([(x,0,-.24),(x,.44,-.14)],.020,6,'#2c3038') for x in (-.66,.66)]); return K.done()
def picket(L=2.4,h=.82,c='#f4efe4',seed=0):
    """a length of white fence along x, starting at 0"""
    r=rnd(seed); n=int(L/.17); o=np.array([(-.052,0),(.052,0),(.052,h-.09),(0,h),(-.052,h-.09)]); P=[extrude([o*np.array([1,1+r.uniform(-.03,.03)])],.024,jit(c,r,.03),col(c)*.8).xf(T((i+.5)*L/n,.04,.018)@RZ(r.normal(0,.012))) for i in range(n)]+[rbox(L,.06,.035,.008,col(c)*.94,n=1).xf(T(L/2,y,-.012)) for y in (.26,.62)]+[rbox(.09,h+.10,.09,.015,c,True,n=1).xf(T(0,0,-.02)),sphere(.062,10,7,c).xf(T(0,h+.13,-.02))]; return {'wood':merge(P)}
def barrel(c='#8a5a38'): return {'wood':lathe([(0,0),(.24,0),(.25,.02),(.30,.25),(.31,.38),(.30,.52),(.25,.75),(.24,.77),(.21,.75),(0,.74)],20,c),'iron':merge([lathe([(r_+.004,y-.022),(r_+.012,y),(r_+.004,y+.022)],20,'#4a4650') for r_,y in ((.275,.14),(.306,.30),(.306,.48),(.272,.64))])}
def crate(kind='fruit',seed=0,w=.62):
    K=Kit(); K.add('beam',*[rbox(w,.075,.022,.006,jit('#b8854f',rnd(seed+i),.08),n=1).xf(T(0,.05+.092*(i%3),(-1 if i<3 else 1)*.20)) for i in range(6)],*[rbox(.022,.27,.42,.006,'#a87848',True,n=1).xf(T(s*w/2,0,0)) for s in (-1,1)],rbox(w,.02,.40,.004,'#8a6038',True,n=1)); r=rnd(seed+9); c=['#f58a24','#e8483f','#8ab04a','#f2c03a','#d8b070'][seed%5]
    K.add('misc',many(sphere(1,11,8,'#ffffff'),rows([T(x+r.uniform(-.01,.01),y,z+r.uniform(-.01,.01))@S(.052) for y,k in ((.20,0),(.275,1)) for x in np.arange(-w/2+.07+.03*k,w/2-.05,.098) for z in np.arange(-.14+.03*k,.17,.095)],None))); m=K.P['misc'][-1]; m.V[:,6:9]*=np.repeat([col(c)*r.uniform(.82,1.15) for _ in range(len(m.V)//(len(sphere(1,11,8).V)))],len(sphere(1,11,8).V),0); return K.done()
def flowerbed(L=2.,seed=0,w=.5): return {k if k!='goods0' else 'misc':m for k,m in join(*[move(blooms(L,seed+i,.24,n=int(L*22)),T(0,0,(i-.5)*w*.5)@S(1.,1.35,1.5)) for i in range(2)]).items()}
def bunting(a,b,sag=.5,n=14,seed=0):
    """a string of little flags from a to b"""
    a,b=np.asarray(a,float),np.asarray(b,float); u=np.linspace(0,1,n*3+1); P=a+(b-a)*u[:,None]; P[:,1]-=sag*4*u*(1-u); d=nrm((b-a)*[1,0,1]); K=Kit(); K.add('iron',tube(P,.007,4,'#e8dcc8')); cs=['#e8584a','#f2b83a','#4a9ab8','#fff2dc','#6fb06a','#e88aa0']; V=[];F=[]
    for i in range(n): p,q=P[i*3],P[i*3+2]; m=(p+q)/2-np.array([0,.30,0]); k=len(V)*3; V.append(vtx([p,q,m],np.cross(d,[0,1,0]),cs[(i+seed)%6],0.,[0,0,1])); F.append((k,k+1,k+2))
    K.add('cloth',Mesh(np.concatenate(V),F)); return K.done()
def xfi(I,M):
    """apply a matrix to instance rows"""
    M=np.asarray(M); A=np.zeros((len(I),4,4)); A[:,:3]=I[:,:12].reshape(-1,3,4); A[:,3,3]=1; o=I.copy(); o[:,:12]=(M@A)[:,:3].reshape(-1,12); return o
def _tinted(I,c): o=np.array(I,f4); o=o if o.ndim==2 and o.shape[1]==16 else inst(o); o=o.copy(); o[:,12:15]*=c; return o
