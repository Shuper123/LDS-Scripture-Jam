from people import *
from sculpt import sculpt,built,smin,ball_
rnd=np.random.RandomState
def jit(c,r,a=.12): c=col(c); return c*(1+r.uniform(-a,a))*(1+r.uniform(-a*.4,a*.4,3))
# ------------------------------------------------------------------ hero tree
class Tree:
    """branch mesh with growth (birth 0..1) + leaf + light anchor points"""
    def __init__(s,seed=3,H=5.2,R0=.62,levels=6,spread=.62,wood='#6a4638',wood2='#9a6a4e',leaves=26000,lights=1500,roots=True,flat=.18,up=.10,first=5):
        r=rnd(seed); tubes=[];tips=[];maxl=[0]; nodes=[]
        def br(p,d,L,R,dep,b0):
            n=max(4,7-dep); st=L/(n-1); P=[p.copy()]; dd=d.copy(); wv=r.normal(0,.10+.035*dep,3)
            for i in range(n-1):
                dd=dd+wv*.55+r.normal(0,.05+.02*dep,3)+np.array([0,up*(1 if dep<3 else -.15+r.uniform(0,.5)),0]); dd/=np.linalg.norm(dd); p=p+dd*st; P.append(p.copy())
            b1=b0+L; e=R*(.66 if dep else .60); rad=np.linspace(R,e,n); 
            if dep==0: rad=R*(1-.42*np.linspace(0,1,n)**.7)+R*.75*np.exp(-np.linspace(0,1,n)*9)
            tubes.append((np.array(P),rad,dep,np.linspace(b0,b1,n))); maxl[0]=max(maxl[0],b1); e=rad[-1]
            if dep>=levels-2: nodes.extend([(q,dd.copy(),b) for q,b in zip(P[1:],np.linspace(b0,b1,n)[1:])])
            if dep>=levels: return
            k=first if dep==0 else (3 if dep<3 and r.rand()<.55 else 2); ph=r.uniform(0,TAU)
            for i in range(k):
                a=ph+i*TAU/k+r.uniform(-.35,.35); t=spread*(1.18 if dep==0 else 1.)*r.uniform(.62,1.2); x,y,f=_b3(dd); q=dd*math.cos(t)+(x*math.cos(a)+y*math.sin(a))*math.sin(t); q[1]*=1-flat*(dep>0); q/=np.linalg.norm(q); br(p.copy(),q,L*(.80 if dep else .62)*r.uniform(.78,1.12),e*(.80 if k<3 else .70),dep+1,b1)
            if dep in(1,2,3) and r.rand()<.8:
                i=r.randint(1,n-1); a=r.uniform(0,TAU); x,y,f=_b3(dd); q=dd*.55+(x*math.cos(a)+y*math.sin(a))*.83; br(P[i].copy(),q/np.linalg.norm(q),L*.55,rad[i]*.45,dep+2,b0+L*i/(n-1))
        br(np.zeros(3),np.array([.02,1,0.]),H*.42,R0,0,0.); m=maxl[0]; s.maxl=m
        ms=[tube(P,R,max(4,11-2*d) if d else 18,birth=b/m,cols=[mixc(wood,wood2,.25+.5*(i%2)*.5+.1*d) for i in range(len(P))]) for P,R,d,b in tubes]
        s.tubes=tubes; s.rootl=[]
        if roots:
            for i in range(9):
                a=i/9*TAU+r.uniform(-.2,.2); L=r.uniform(1.4,2.6)*R0/.62; t=np.linspace(0,1,8); P=np.c_[np.cos(a+t*r.uniform(-.5,.5))*(R0*.55+t*L),.34*R0/.62*(1-t)**2.2-.05-.06*t,np.sin(a+t*r.uniform(-.5,.5))*(R0*.55+t*L)]; s.rootl.append((P,R0*.42*(1-t*.86),.02+t*.16)); ms.append(tube(P,R0*.42*(1-t*.86),8,birth=.02+t*.16,cols=[wood]*8))
        s.mesh=merge(ms); N=len(nodes); Q=np.array([q for q,_,_ in nodes]); D=np.array([d for _,d,_ in nodes]); Bt=np.array([b for _,_,b in nodes])/m
        i=r.randint(0,N,leaves); off=r.normal(0,.24*H/5.2,(leaves,3)); s.lp=Q[i]+off; u=D[i]*.5+r.normal(0,.6,(leaves,3))+np.array([0,.25,0]); s.lu=u/np.linalg.norm(u,axis=1,keepdims=True); s.lb=np.clip(Bt[i]+r.uniform(0,.06,leaves),0,1); s.ls=r.uniform(.6,1.25,leaves); s.ly=r.uniform(0,TAU,leaves); s.lr=r.rand(leaves); s.r=r
        i=r.randint(0,N,lights); s.gp=Q[i]+r.normal(0,.22*H/5.2,(lights,3)); s.gb=np.clip(Bt[i]+.02,0,1); s.gr=r.rand(lights); s.top=Q[:,1].max(); s.rad=np.percentile(np.hypot(Q[:,0],Q[:,2]),95); s.ctr=Q.mean(0)
        s.center=np.array([0,s.ctr[1],0]); s.nodes=Q
    def leaves(s,g=1.,size=.16,pal=('#2f8f6a','#4fb487','#8fdcae'),gold=0.,goldc='#f2a43a',n=None,t=0.,W=.06):
        n=n or len(s.lp); b=s.lb[:n]; k=np.clip((g-b)/W,0,1); k=np.where(k<1,1+2.7*(k-1)**3+1.7*(k-1)**2,1.)*(k>0); P=np.array([col(p) for p in pal]); idx=(s.lr[:n]*len(P)).astype(int); c=P[idx]*(.75+.5*((s.lr[:n]*37)%1))[:,None]; hy=np.clip((s.lp[:n,1]-s.ctr[1])/max(s.top-s.ctr[1],.1)*.5+.5,0,1)[:,None]; c=c*(.62+.6*hy)
        if gold>0: gg=np.clip(gold*1.4-((s.lr[:n]*53)%1)*.4,0,1)[:,None]; c=c*(1-gg)+col(goldc)*gg*(.8+.5*hy)
        return insts(s.lp[:n],size*s.ls[:n]*k,s.ly[:n],c,s.lr[:n],up=s.lu[:n])
def _b3(d):
    a=np.array([1.,0,0]) if abs(d[0])<.8 else np.array([0,0,1.]); x=np.cross(a,d); x/=np.linalg.norm(x); return x,np.cross(x,d),d
LEAF=leafm(1.,.55,.5,(1,1,1),None,3,3,.22); LEAFQ=Mesh(vtx([(0,0,0),(.27,.5,.06),(0,1,0),(-.27,.5,.06)],(0,0,1),(1,1,1),0,[0,.5,1,.5]),[(0,1,2),(0,2,3)])
WOOD=mat(namp=.5,nscale=7,nbump=.28,rim=.4,wrap=.2); LEAFM=mat(flags=TWO,trans=.75,wrap=.4,rim=.35,wamp=.035,wfreq=1.7); GRASSM=mat(flags=TWO,trans=.6,wrap=.4,rim=.2,wamp=.10,wfreq=1.8); PAPER=mat(namp=.14,nscale=16,nbump=.05,rim=.35,wrap=.3); STONE=mat(namp=.34,nscale=3.2,nbump=.22,rim=.35,wrap=.18); GROUND=mat(namp=.42,nscale=2.6,nbump=.16,rim=.15,wrap=.3); GLOW=mat(flags=UNLIT|NOSH,em=1.); POL=mat(spec=.6,gloss=50,rim=.5,wrap=.25,namp=.10,nscale=10)
def gmat(m,**k): q=m.copy(); ix=dict(flags=0,em=4,wrap=5,spec=6,gloss=7,rim=8,trans=9,namp=10,nscale=11,nbump=12,wamp=13,wfreq=14,g=15,gw=16,curv=17,fogk=18,aok=19); 
for _ in (0,):
    def gmat(m,**k):
        q=m.copy(); ix=dict(flags=0,em=4,wrap=5,spec=6,gloss=7,rim=8,trans=9,namp=10,nscale=11,nbump=12,wamp=13,wfreq=14,g=15,gw=16,curv=17,fogk=18,aok=19)
        for a,b in k.items():
            if a=='tint': q[1:4]=col(b)
            else: q[ix[a]]=b
        return q
# ------------------------------------------------------------------ plants
def grass_patch(n=46,seed=0,h=.32,c=('#2f7f5a','#5fb37a'),spread=.5,w=.026):
    r=rnd(seed); V=[];F=[];o=0; A,B=col(c[0]),col(c[1])
    for i in range(n):
        x,z=r.uniform(-spread,spread,2); a=r.uniform(0,TAU); H=h*r.uniform(.55,1.25); ln=r.uniform(.08,.45)*H; ww=w*r.uniform(.7,1.3); dx,dz=math.cos(a),math.sin(a); px,pz=-dz,dx; k=r.uniform(.8,1.15); P=[(x-px*ww,0,z-pz*ww),(x+px*ww,0,z+pz*ww),(x-px*ww*.7+dx*ln*.3,H*.55,z-pz*ww*.7+dz*ln*.3),(x+px*ww*.7+dx*ln*.3,H*.55,z+pz*ww*.7+dz*ln*.3),(x+dx*ln,H,z+dz*ln)]
        V.append(vtx(P,(dx*.25,.95,dz*.25),np.array([A*.55,A*.55,(A+B)*.5,(A+B)*.5,B*1.1])*k,0,[0,0,.4,.4,1.])); F+=[(o,o+1,o+2),(o+1,o+3,o+2),(o+2,o+3,o+4)]; o+=5
    return Mesh(np.concatenate(V),F)
def flower(c='#ffffff',cc='#f2b84a',pet=6,h=.3,r=.085,seed=0):
    P=[tube(np.array([[0,0,0],[.012,h*.5,.01],[0,h,0]]),.008,5,'#4f9a5f',flex=[0,.5,1])]
    for i in range(pet): m=leafm(r*1.25,.75,.35,col(c)*.86,c,3,3,.12); m.V[:,10]=1; P.append(m.xf(T(0,h,0)@RY(i/pet*TAU)@RX(1.18)))
    m=sphere(r*.36,10,7,cc); m.V[:,10]=1; P.append(m.xf(T(0,h+r*.10,0)@S(1,.7,1))); 
    for s in (0,2.2): m=leafm(h*.42,.4,.5,'#4f9a5f','#7cc487',3,3); m.V[:,10]*=.4; P.append(m.xf(T(0,h*.22,0)@RY(s)@RX(.9)))
    return merge(P)
def pine(c='#2c6a5c',c2='#4a9a80',seed=0,tiers=4):
    r=rnd(seed); P=[cyl(.09,.07,.4,8,'#5a3d34')]; 
    for k in range(tiers):
        q=k/(tiers-1); y=.28+q*1.15; R=.62*(1-q*.66); h=.72*(1-q*.25); a=np.arange(18)/18*TAU; pr=[(R*.15,y+.03),(R*.99,y-.02),(R*1.0,y),(R*.62,y+h*.34),(R*.28,y+h*.72),(0,y+h)]; m=lathe(pr,18,cols=[col(c)*.6,col(c)*.7,mixc(c,c2,.35),mixc(c,c2,.5),mixc(c,c2,.8),col(c2)]); d=m.V; ang=np.arctan2(d[:,2],d[:,0]); rr=np.hypot(d[:,0],d[:,2]); w=1+.07*np.cos(ang*9)*np.clip(rr/R,0,1); d[:,0]*=w; d[:,2]*=w; P.append(m.xf(RY(r.uniform(0,6))@T(r.uniform(-.02,.02),0,r.uniform(-.02,.02))))
    return merge(P)
def blobtree(c='#4fa07a',c2='#9fe0b4',seed=0,trunk='#6a4638'):
    r=rnd(seed); P=[tube(np.array([[0,0,0],[.03,.45,.01],[-.02,.95,0]]),np.array([.10,.075,.06]),8,trunk)]
    for i in range(12):
        a=r.uniform(0,TAU); q=r.uniform(0,.46); y=1.28+r.uniform(-.28,.40); R=r.uniform(.28,.42); m=sphere(1,16,11,c); hh=np.clip(m.V[:,1:2]*.5+.5+(y-1.25)*.5,0,1); m.V[:,6:9]=col(c)*.8*(1-hh)+col(c2)*hh; P.append(m.xf(T(math.cos(a)*q,y,math.sin(a)*q)@S(R,R*.9,R)))
    return merge(P)
def rock(seed=0,c='#8a8698',sq=.7):
    r=rnd(seed); m=sphere(1,20,13,c); p=m.V[:,:3]; n=fbm(p[:,0]*1.3+seed*7,p[:,1]*1.3,p[:,2]*1.3+seed,3); q=np.round(n*5)/5*.5+n*.5; m.V[:,:3]=p*(.68+.64*q)[:,None]; m.V[:,:3]*=(1,sq,1); _renorm(m); return m
def _renorm(m):
    P=m.V[:,:3].astype(float); F=m.F; key=np.round(P*1e4).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); N=np.zeros((inv.max()+1,3)); 
    for k in range(3): np.add.at(N,inv[F[:,k]],fn)
    N=N[inv]; m.V[:,3:6]=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-12)
# ------------------------------------------------------------------ houses
def house(w=2.2,d=2.,h=1.7,rh=1.3,wall='#e8d3b8',roof='#b8523f',trim='#7a4a3a',door='#2f7f8a',seed=0,chim=True,win=True,lit='#ffb84f',shop=None,hole=False):
    """front faces +z; windows/door-light carry emissive"""
    r=rnd(seed); P=[rbox(w,h,d,.05,wall,True)]; e=.18
    if hole: # a real doorway: walls, floor and ceiling around an empty room, so people can stand inside and walk out
        ho=.235; dh=.95; dx=-w*.22; z=d/2; tk=.10; L_=w/2+dx-ho; R_=w/2-dx-ho
        P=[rbox(L_,h,tk,.006,wall,True).xf(T(-w/2+L_/2,0,z-tk/2)),rbox(R_,h,tk,.006,wall,True).xf(T(w/2-R_/2,0,z-tk/2)),rbox(2*ho+.03,h-dh,tk,.006,wall,True).xf(T(dx,dh,z-tk/2)),rbox(tk,h,d-.02,.01,wall,True).xf(T(-w/2+tk/2,0,0)),rbox(tk,h,d-.02,.01,wall,True).xf(T(w/2-tk/2,0,0)),rbox(w-.02,h,tk,.01,wall,True).xf(T(0,0,-z+tk/2)),rbox(w-.04,.012,d-.04,.004,'#8a5a3a',True),rbox(w-.04,.05,d-.04,.01,wall,True).xf(T(0,h-.05,0))]
        P+=[rbox(.05,dh+.05,.07,.012,trim,True).xf(T(dx+s*(ho+.025),0,z)) for s in (-1,1)]+[rbox(2*ho+.16,.06,.09,.014,trim,True).xf(T(dx,dh,z)),rbox(.62,.014,.26,.006,'#a89a94',True).xf(T(dx,0,z+.13))]
    a=math.atan2(rh,w/2+.0); L=math.hypot(rh,w/2)+e
    P.append(extrude([np.array([(-w/2,h-.02),(w/2,h-.02),(0,h+rh*.98)])],d-.06,wall,wall))
    for s in (-1,1):
        m=rbox(L,.09,d+.36,.03,roof); P.append(m.xf(T(s*(L/2-.02)*math.cos(a),h+rh+.04-(L/2-.02)*math.sin(a),0)@RZ(-s*a)))
        for k in range(1,5): P.append(rbox(.035,.03,d+.37,.01,col(roof)*.72).xf(T(s*(L*k/5)*math.cos(a),h+rh+.095-(L*k/5)*math.sin(a),0)@RZ(-s*a)))
    if chim: P.append(rbox(.26,.8,.26,.03,'#9a6a5a',True).xf(T(w*.24,h+rh*.35,-d*.18))); P.append(rbox(.34,.08,.34,.02,'#6a4a44').xf(T(w*.24,h+rh*.35+.82,-d*.18)))
    z=d/2
    def window(x,y,ww,hh,zz=z,ry=0.):
        G=[rbox(ww+.10,hh+.10,.05,.015,trim).xf(T(x,y,zz+.01)),rbox(ww,hh,.04,.01,lit,em=1.).xf(T(x,y,zz+.028)),rbox(.03,hh,.03,.008,trim).xf(T(x,y,zz+.05)),rbox(ww,.03,.03,.008,trim).xf(T(x,y,zz+.05)),rbox(ww+.18,.05,.12,.015,col(trim)*1.2).xf(T(x,y-hh/2-.06,zz+.05))]; P.extend([q.xf(RY(ry)) for q in G])
    dx=-w*.22 if shop is None else w*.3
    if not hole: P.append(rbox(.56,1.02,.07,.02,trim,True).xf(T(dx,0,z))); P.append(rbox(.46,.94,.08,.03,door,True).xf(T(dx,0,z+.012))); P.append(sphere(.028,10,7,'#ffd98a').xf(T(dx+.16,.48,z+.06))); P.append(rbox(.2,.2,.05,.02,lit,em=.9).xf(T(dx,.76,z+.04))); P.append(rbox(.7,.08,.3,.03,'#a89a94',True).xf(T(dx,0,z+.14)))
    if win:
        if shop is None: window(w*(.335 if hole else .22),.86,.46,.5)
        else:
            window(-w*.16,.72,w*.46,.66)
            for k in range(6): P.append(rbox(w*.52/6*1.01,.03,.42,.01,shop if k%2 else '#fff4e0').xf(T(-w*.16+(k-2.5)*w*.52/6,1.23,z+.2)@RX(.42)))
        if h>1.9: window(-w*.2,h-.42,.36,.42); window(w*.2,h-.42,.36,.42)
        window(0,h+rh*.36,.30,.30,d/2-.03); window(-.1*d,.9,.4,.46,w/2,math.pi/2); window(.1*d,.9,.4,.46,w/2,-math.pi/2)
    return merge(P)
WALLS=['#ead8bd','#d9b8a0','#b9cfd2','#e6c3b2','#cfd8b8','#f0e2cc','#c9b7d6']; ROOFS=['#b8523f','#3f6f86','#8a4a5e','#c27a3e','#4f6f58','#6a5488']; DOORS=['#2f7f8a','#c8503f','#e0a53a','#4a6fb0','#6f4f8a']
def houses(n=6): 
    out=[]
    for i in range(n): r=rnd(40+i); out.append(house(r.uniform(1.9,2.6),r.uniform(1.8,2.3),r.choice([1.55,1.7,2.35]),r.uniform(1.1,1.6),WALLS[i%7],ROOFS[i%6],'#6a4238',DOORS[i%5],i))
    return out
def lamppost(h=2.6,c='#2c2a44'):
    return merge([lathe([(.16,0),(.15,.06),(.07,.12),(.045,.3),(.038,h-.35),(.06,h-.32)],14,c),rbox(.30,.035,.30,.012,c).xf(T(0,h-.30,0)),cyl(.10,.135,.30,8,'#ffd58a',em=1.).xf(T(0,h-.28,0)),lathe([(.22,0),(.16,.08),(.05,.16),(0,.2)],10,c).xf(T(0,h+.02,0))]),h-.14
def lantern(c='#ffb65c',cap_='#5a3a34'):
    """paper lantern, centre at origin, ~.3 tall"""
    b=lathe([(.07,-.14),(.115,-.10),(.14,0),(.115,.10),(.07,.14)],16,cols=[col(c)*1.1,col(c)*1.25,col(c)*1.0,col(c)*.8,col(c)*.6],em=1.); return merge([b]+[lathe([(q+.004,y-.006),(q+.007,y),(q+.004,y+.006)],16,col(c)*.5,em=.5) for y,q in ((-.07,.127),(0,.14),(.07,.127))]+[cyl(.075,.07,.025,12,cap_).xf(T(0,.14,0)),cyl(.07,.075,.025,12,cap_).xf(T(0,-.165,0)),tube(np.c_[ring(9,.05)[:5],np.zeros(5)]+np.array([0,.165,0]),.006,5,cap_)])
def skylantern(c='#ffb052',lo=False):
    """a paper lantern that floats: eight paper panels over thin ribs, a cane hoop below with a little flame on crossed wires. The paper is brightest round the flame. lo: a plain one for the distance"""
    n,rw=(40,16) if not lo else (12,7); pr=np.array([(.152,0),(.172,.06),(.190,.13),(.206,.21),(.214,.29),(.212,.36),(.198,.42),(.165,.468),(.110,.498),(.050,.512),(0,.516)]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]; u=np.linspace(0,1,rw); u=u if lo else np.sort(np.r_[u,.018]); m=len(u); R=np.interp(u*L[-1],L,pr[:,0]); Y=np.interp(u*L[-1],L,pr[:,1]); th=np.arange(n)/n*TAU; A,U=np.meshgrid(th,u,indexing='ij'); sm_=np.abs(np.sin(A*4)); seam=(1-np.clip(sm_/.30,0,1))**1.5 if not lo else 0*A
    k=np.clip(U*6,0,1); r=R[None]*(1+(.020*np.minimum(sm_*1.6,1)-.012-.022*seam)*k) if not lo else R[None]+0*A; X,Z=np.cos(A)*r,np.sin(A)*r; Yg=np.broadcast_to(Y[None],X.shape); f=fbm(X*9+3,Yg*7,Z*9,4)-.5; hot=np.exp(-((Yg-.10)/.17)**2); br=(.40+.66*hot+.30*np.exp(-((Yg-.30)/.16)**2))*(1-.42*seam)*(1+.42*f); g=np.clip(hot*1.1,0,1)[...,None]
    c_=(col(c)*np.array([1.,.74,.52])*(1-g)+np.array([1.,.58,.19])*g)*br[...,None]; q=np.stack([X,Yg,Z],-1); b=Mesh(vtx(q.reshape(-1,3),(0,1,0),c_.reshape(-1,3),em=1.),grid_faces(n,m,True)); _renorm(b); o=(b.V[:,3:6]*(b.V[:,:3]-[0,.25,0])).sum(1).mean()
    if o<0: b.V[:,3:6]*=-1; b.F=b.F[:,::-1].copy()
    if lo: return merge([b,lathe([(.155,-.012),(.16,0),(.155,.012)],12,'#7a4a2a')])
    h=lathe([(.148,-.009),(.159,-.006),(.164,0),(.159,.006),(.148,.009)],30,'#8a5a34'); w=[tube(np.array([[-.15,0,0],[0,-.012,0],[.15,0,0]]),.0028,5,'#4a3a34').xf(RY(a)) for a in (.4,.4+math.pi/2)]; inn=b.xf(S(.985)); inn.V[:,3:6]*=-1; inn.V[:,6:9]*=np.array([1.25,1.2,1.1]); inn.F=inn.F[:,::-1].copy(); return merge([b,inn,h]+w+[cyl(.030,.034,.030,14,'#e8d8c0').xf(T(0,-.020,0)),sphere(.020,12,9,(1.6,1.05,.42),em=2.6).xf(T(0,.052,0)@S(1,1.9,1))])
def billow(seed=0):
    """a heaped cloud about 4 wide and 2 high: round lumps melted together, darker in the folds and underneath"""
    def mk():
        r=rnd(300+seed); B=[]
        for k in range(8): a=r.uniform(0,TAU); d=r.uniform(.15,1)**.6*1.15; q=.42+.42*(1-d/1.15)*r.uniform(.7,1.2); B.append((math.cos(a)*d*1.5,q*.45+r.uniform(-.05,.15),math.sin(a)*d*.75,q*.98))
        for k in range(34): b=B[r.randint(8)]; n=r.normal(0,1,3); n[1]=abs(n[1])*.8+.1; n/=np.linalg.norm(n); B.append((*(np.array(b[:3])+n*b[3]*.90),b[3]*r.uniform(.24,.46)))
        def f(P):
            o=ball_(P,B[0][:3],B[0][3])
            for b in B[1:]: o=smin(o,ball_(P,b[:3],b[3]),.10)
            return o
        m=sculpt(f,(-2.7,-1.0,-1.9),(2.7,1.9,1.9),.075); P,N=m.V[:,:3],m.V[:,3:6]; ao=sum(np.clip(f(P+N*e)/e,0,1) for e in (.10,.22,.45))/3; m.V[:,6:9]=((.30+.70*ao**1.3)*(.62+.38*N[:,1]))[:,None]; return m
    return built(('billow',seed),mk)
SKY0={}
