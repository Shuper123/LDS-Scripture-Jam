from film import *
from world import _renorm
import town as TN, village as VG
from village import MATS,merge,rows
# ================================================================ 1. the light lets go  (0 - 8.5)
def _cosmos():
    def f(d):
        n=fbm(d[:,0]*2.2,d[:,1]*2.2+3,d[:,2]*2.2,5)[:,None]; m=fbm(d[:,0]*1.3+9,d[:,1]*1.3,d[:,2]*1.3,5)[:,None]; w=np.clip((n-.45)*3.2,0,1)**1.6; v=np.clip((m-.48)*3.5,0,1)**1.5
        return hexc('#070a1e')*.8+w*hexc('#3a2a78')*.42+v*hexc('#1f5a7a')*.26+(w*v)*hexc('#e08a5a')*.30
    return sky('cosmos',f,640)
def goldleaf():
    """one leaf for the lens, a little cupped, with a stalk, a midrib and side veins. It grows from the origin along +y and faces +z"""
    nu,nv=13,26; v=np.linspace(0,1,nv); u=np.linspace(-1,1,nu); U,V=np.meshgrid(u,v,indexing='ij'); w=.29*np.sin(math.pi*np.clip(V,0,1)**.78)**.9*(1+.035*np.sin(V*40)*np.abs(U)**3); X=U*w; Y=.16+V*.90; Z=.42*np.abs(U)**1.5*w-.20*(V-.12)**2+.007*np.sin(V*38-np.abs(U)*7)
    side=np.exp(-((((V*8-np.abs(U)*2.)%1)-.5)/.13)**2)*(np.abs(U)<.92); vein=np.exp(-(U/.085)**2)+.42*side; c=np.array([1.,.94,.82])*(.66+.30*V[...,None])*(1-.30*np.abs(U)[...,None]**3)+vein[...,None]*np.array([.36,.38,.32]); m=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,0,1),c.reshape(-1,3)),grid_faces(nu,nv)); _renorm(m); m.V[:,10]=Y.ravel()
    return merge([m,tube(np.array([(0,0,0),(.004,.07,.014),(0,.13,.010),(0,.22,-.004),(0,.60,-.046)]),np.array([.015,.011,.011,.011,.004]),6,'#d8a860')])
def _bough():
    """the end of a low bough of the great tree, right at the lens -> bark, leaves (rows of goldleaf), buds of light, and the tip of the twig that holds the light"""
    r=rnd(41); B=TN._smooth([(3.2,2.05,-1.2),(2.45,1.50,-.62),(1.85,1.12,-.24),(1.28,.90,-.05),(.80,.86,.06),(.42,.95,.12),(.16,.98,.16)],70); rad=np.linspace(.105,.013,70); W=[VG.barktube(B,rad,np.zeros(70),22,5,depth=.07)]; L,C,D=[],[],[]; pal=[hexc(c) for c in ('#e8951e','#f2b233','#ffd368','#d9741c','#ffe7a0','#c98a2a')]; tip=np.array([1.04,.31,0.])
    def twig(P,rd,leaf=True):
        n=len(P); W.append(tube(P,np.linspace(rd,rd*.34,n),8,'#a87448')); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); ln=float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum()); k=max(int(ln/.052),4)
        for i in range(k+1):
            u=.16+.84*i/k; j=min(int(u*(n-1)),n-1); last=i==k; s=(-1)**i; side=np.cross(t[j],[0,0,1.]); side/=max(np.linalg.norm(side),1e-6); y=nrm(t[j]*(1. if last else .55)+side*(0. if last else .9*s)+np.array([0,-.32,0])+r.normal(0,.22,3)); z=nrm(np.array([0,.10,1.])+r.normal(0,.50,3)); z=nrm(z-y*(z@y)); M=np.eye(4); M[:3,0]=np.cross(y,z); M[:3,1]=y; M[:3,2]=z; M[:3,3]=P[j]; sz=r.uniform(.17,.27)*(1.12-.40*abs(u-.55)); c=M[:3,3]+y*sz*.6
            if leaf and (np.hypot(*(c-[1.02,-.04,0])[:2])<.25 or abs(c[0]-1.03)<.10 and -.1<c[1]<.26 and c[2]>-.12): continue
            if leaf: L.append(M@S(sz)); C.append(pal[min(int(abs(r.normal(0,1.9))),5)]*r.uniform(.80,1.15))
            if r.rand()<.34: D.append(P[j]+r.normal(0,.022,3)+[0,0,.02])
    for k,s in enumerate(np.linspace(.16,.965,17)):
        i=int(s*69); d=nrm((B[min(i+1,69)]-B[i-1])*9+np.array([r.normal(-.05,.30),(-1. if k%3 else .85)*r.uniform(.55,1.),r.normal(.05,.50)])); l=r.uniform(.42,.80)*(1.05-.42*s); u=np.linspace(0,1,16)[:,None]; twig(B[i]+d*l*u+np.array([0,-.34*l,0])*u**2+np.c_[.018*np.sin(u*7+k),0*u,.018*np.cos(u*6+k*2)],.017*(1.2-.5*s))
    i=47; u=np.linspace(0,1,16)[:,None]; twig(B[i]*(1-u)+tip*u+np.c_[.05*np.sin(u*math.pi),0*u,.03*np.sin(u*math.pi)],.013); return merge(W),rows(L,np.array(C)),np.array(D),tip
DIVE=.95                                              # how far the roots of the tree of light reach down
def lighttree():
    """the tree of light, out of focus behind the bough: the same tree that carries the little planet at the end"""; return memo('worldtree',lambda:VG.BigTree(seed=3,gold=1.,n=170000,size=.098,fine=True,dive=DIVE,moss=0.))
TF=8.27
@shot(0,bar(4))
def s1a(t):
    sl=_cosmos(); wood,lv,bud,tip=memo('bough',_bough); ft=lighttree(); fa=max(0,t-TF); y=-3.4*fa*fa*4
    tremb=sm(6.6,8.2,t)*.010; p=np.array([1.02+math.sin(t*31)*tremb,-.02+y+.012*math.sin(t*1.3),0.]); dr=t*.02
    cam=Cam((-.18+dr,.06-.10*math.sin(t*.2),4.7-.05*t+0.),(-.08+dr*.6,.02+max(y*.62,-3.0)*sm(0,.2,fa),0),26,focus=4.7-.05*t,ap=.085)
    e=Env(keydir=nrm((-.5,-.2,.6)),keycol=(.9,.55,.30),sky=(.10,.11,.22),gnd=(.20,.11,.06),rimcol=(.75,.5,.35),rimp=2.4,shc=(0,.4,0),shr=3.5,skyA=sl,skygain=1.,ao=False,fogd=0.)
    s=Shot(cam,e,exposure=1.05*sm(.1,2.6,t),bloom=.55,vig=.5,sat=1.04); M=T(3.2,2.05,-1.2)@RZ(.006*math.sin(t*.9)+(.020*math.exp(-fa*7)*math.sin(fa*34) if fa>0 else 0.))@T(-3.2,-2.05,1.2)
    s.draw(wood,M,gmat(MATS['bark'],rim=.22,tint='#b8a49a')); s.draw(memo('goldleaf',goldleaf),_xfi(lv,M),mat(flags=TWO,trans=.95,wrap=.45,rim=.35,spec=.35,gloss=30,em=.05,wamp=.012,wfreq=1.3)); gp=bud@M[:3,:3].T+M[:3,3]; tw=memo('budk',lambda:rnd(9).rand(len(bud))); b=.55+.45*np.sin(t*1.7+tw*40)*.5+.45*pulse(t,.7,4)*(tw>.4); s.parts.append(parts(gp,np.outer(b,(5.2,3.3,1.2)),.011+.006*tw))
    # the tree itself, far out of focus
    M2=T(-3.1,-9.6,-19)@RY(.4)@S(3.15); q=ft.gp@M2[:3,:3].T+M2[:3,3]; b=(.25+.9*ft.gr+.35*pulse(t,.7,4)*(ft.gr>.72))*(.80-.36*sm(5.6,8.1,t)); s.parts.append(parts(q,np.outer(b,(2.0,1.15,.42)),.055+.055*ft.gr)); s.draw(ft.wood,M2,gmat(MATS['bark'],tint='#867672',rim=.4),static=True)   # its leaves would hide the lights, and this far out of focus nobody misses them
    s.parts.append(stars(t,700,2)); s.parts.append(dust(t,90,((-3,-2,-4),(3,2,2.5)),5,(1.6,1.,.4),.006))
    # stem, then the light
    if t<TF+.05: h=xfp(M,tip); s.lines.append(np.array([[*h,p[0],p[1]+.05,0,.5,.3,.15,.9,.55,.2,.006,.8]],f4))
    orb(s,p,(.55+.25*pulse(t,.4,2)+.4*sm(6.6,8.2,t)),.030,.004,6.,halo=1.); 
    def ly(L,t):
        L.text('Small and Simple Things',t,2.9,8.15,960,868,104,'Film Text',fi=1.3,fo=.7); L.text('Alma 37:6-8',t,4.75,8.15,960,946,44,'Film Italic',a=.92,fi=1.2,fo=.7,col_=(1.,.86,.62),track=.03)
    s.ly=ly; return s
def _xfi(I,M):
    """apply matrix to instance array"""
    M=np.asarray(M); A=np.zeros((len(I),4,4)); A[:,:3]=I[:,:12].reshape(-1,3,4); A[:,3,3]=1; B=(M@A)[:,:3].reshape(-1,12); o=I.copy(); o[:,:12]=B; return o
# ================================================================ 2. falling through the night (8.5 - 12.0)
CURV=1/(2*300.)
def _hill(x,z): r=np.sqrt(x*x+z*z); return 3.2*np.sin(x*.035+1)*np.cos(z*.031)*np.clip((r-14)/40,0,1)+1.2*np.sin(x*.09)*np.sin(z*.08+2)*np.clip((r-14)/40,0,1)
def _nightland():
    def cf(X,Y,Z,N): n=fbm(X*.05,Z*.05,0*X,5)[...,None]; r=np.sqrt(X*X+Z*Z)[...,None]; k=np.clip((r-16)/26+ (n-.5)*1.2,0,1); return (hexc('#6d6478')*(.5+.7*n))*(1-k)+(hexc('#2f6a5c')*(.45+.8*n))*k
    t=terrain(_hill,-330,330,-330,330,220,220,cf); r=rnd(8); H_=[]; n=0
    while n<46:
        a=r.uniform(0,TAU); q=r.uniform(34,120)**1.; x,z=math.cos(a)*q,math.sin(a)*q
        if abs(x)<z*.62+10 and z>-5: continue
        H_.append((n%6,x,float(_hill(x,z)),z,r.uniform(0,TAU),r.uniform(1.5,2.1))); n+=1
    P=[]
    for i in range(860):
        a=r.uniform(0,TAU); q=26+230*r.rand()**.8; x,z=math.cos(a)*q,math.sin(a)*q
        if z>0 and abs(x)<z*.62+7 and q<64: continue
        P.append((x,float(_hill(x,z))-.1,z,r.uniform(2.2,4.4),r.randint(0,3)))
    P=np.array(P); Hx=np.array([(h[1],h[3],h[5]) for h in H_]); ok=np.ones(len(P),bool)
    for i,p in enumerate(P): # no tree grows through a house or through another tree
        if (np.hypot(Hx[:,0]-p[0],Hx[:,1]-p[2])<1.75*Hx[:,2]+.58*p[3]).any(): ok[i]=False; continue
        d=np.hypot(P[:i,0]-p[0],P[:i,2]-p[2]); 
        if ((d<.46*(P[:i,3]+p[3]))&ok[:i]).any(): ok[i]=False
    P=P[ok]; hk=[j for j,h in enumerate(H_) if not any(math.hypot(h[1]-g[1],h[3]-g[3])<1.65*(h[5]+g[5]) for g in H_[:j])]; return t,[H_[j] for j in hk],P
def night_sky(): return sky('night',lambda d: grad(d,[(-.2,'#31406a',.9),(.0,'#4a5c8c',.95),(.12,'#33487e',.8),(.45,'#16245a',.65),(1,'#0a1030',.7)])+np.clip(fbm(d[:,0]*2.5,d[:,1]*5,d[:,2]*2.5,5)-.5,0,1)[:,None]*hexc('#8a7ac0')*.35)
def put_village(s,H_,em=.8,y0=0.,curv=CURV,tint=1.):
    hs=memo('houses',houses)
    for k in range(6):
        I=memo(('vi',id(H_),k),lambda:np.concatenate([inst(T(x,y-.1,z)@RY(a)@S(sc)) for kk,x,y,z,a,sc in H_ if kk==k])); s.draw(hs[k],I,gmat(PAPER,em=em,curv=curv),static=True)
def put_trees(s,P,curv=CURV,tint=(1,1,1),mt=None):
    pn=memo('pines3',lambda:[pine(seed=1),pine('#2a5a58','#4f9488',2),blobtree('#3f7f74','#7fc0a8',3)])
    for k in range(3):
        q=P[P[:,4]==k]; I=memo(('tr',id(P),k),lambda:insts(q[:,:3],q[:,3]*(.8 if k==2 else 1),q[:,0],tint)); s.draw(pn[k],I,gmat(PAPER if mt is None else mt,curv=curv),static=True)
T0B=bar(4); T1B=12.02
def fallp(v):
    """where the light is on its way down (v 1 -> 0): in from over the lake, up Main Street, onto the hill"""
    v=np.asarray(v,float); return np.stack([15*v**2*np.sin(2.4*v+.3),.05+150*v**1.55,158*v**1.42],-1)
def _clouds():
    r=rnd(4); n=150; q=np.c_[r.uniform(-120,120,n),r.uniform(48,140,n),r.uniform(-70,190,n),r.uniform(6,15,n),r.randint(0,3,n)]; P=fallp(np.linspace(0,1,160)); C_=P+np.c_[1.2+0*P[:,0],2.4+0*P[:,0],3.6+0*P[:,0]]; d=np.min(np.linalg.norm(q[:,None,:3]-C_[None],axis=2),axis=1); q=q[d>q[:,3]*1.25+13.]; v=np.array([-14.*0,-40.,-70.]) # keep the hill in sight
    k=[]
    for p in q: # no cloud between the falling camera and the hill
        u=C_[60:]; w=np.array([0,0,-14.])-u; L=np.linalg.norm(w,axis=1); f=np.clip(((p[:3]-u)*w).sum(1)/L**2,0,1); k.append(np.min(np.linalg.norm(u+w*f[:,None]-p[:3],axis=1))>p[3]*1.2+7)
    return q[np.array(k)]
@shot(T0B,T1B,lambda t:20 if t<9.3 else 12)
def s1b(t):
    P=TN.place('hill'); u=(t-T0B)/(T1B-T0B); v=1-u; p=fallp(v); d=lerp(3.6,2.5,u); eye=p+np.array([.9*v+.2,1.25+1.1*v,d]); tg=p*(1-.30*v)+np.array([0,-.35-2.2*v**.7,-.8-9*v]); cam=Cam(eye+shake(t,.03*v),tg,lerp(60,44,eio(u)),roll=.13*v*math.sin(u*5),focus=d,ap=0.)
    e=TN.nice(Env(keydir=nrm((-.45,.75,.35)),keycol=(.36,.44,.90),sky=(.075,.095,.215),gnd=(.03,.03,.055),rimcol=(.16,.22,.45),shc=(p[0]*.5,-8,p[2]*.5-10),shr=lerp(120,46,u),shn=4096,aor=70,skyA=night_sky(),fogd=.0014,fogcol=(.060,.080,.19),fogsun=(.10,.13,.25),aon=1024,wdeep=(.006,.014,.045),wshal=(.012,.028,.07)),lerp(1.6,.8,u))
    s=Shot(cam,e,exposure=1.06,bloom=.48,vig=.45,knee=1.15); TN.draw(s,P,t,[(0,30,60),(0,3,3)],night=1.,barren=True,arms=False,tree=None,lamplight=0,hi=20,mid=80); TN.put_tower3(s,P)
    ct=memo('billows',lambda:[billow(i) for i in range(3)]); r=memo('cloudpos',_clouds)
    for k in range(3): q=r[r[:,4]==k]; s.draw(ct[k],insts(q[:,:3],q[:,3],q[:,0],(.90,.97,1.24)),mat(flags=NOSH,rim=.30,wrap=.9,aok=.2),static=True)
    s.parts.append(stars(t,900,3,700,eye=cam.eye)); n=70; tt=t-np.arange(n)*.016; vv=1-np.clip((tt-T0B)/(T1B-T0B),0,1); tr=fallp(vv); k=np.exp(-np.arange(n)*.05)*(tt>T0B-.3); rr=memo('trj',lambda:rnd(1).normal(0,1,(n,3))); s.parts.append(parts(tr+rr*.05*np.arange(n)[:,None]**.5*.4,np.outer(k,(7,3.8,1.2)),.07*np.exp(-np.arange(n)*.02)))
    w=lin(T0B,T0B+.12,t)*1.; s.lines.append(np.array([[*tr[i],*tr[i+1],*(np.array([5,2.7,.8])*k[i]*w),*(np.array([5,2.7,.8])*k[i+1]*w),.05,1.] for i in range(n-1)],f4)); orb(s,p,.8,.055,.03,30.)
    s.ly=lambda L,t:None; return s
# ================================================================ 3. the field of the wise
def _fieldh(x,z): r=np.hypot(x,z); k=np.clip((6.9-r)/1.6,0,1); return (.05*np.sin(x*1.3+.4)*np.cos(z*1.1)-.035*np.exp(-(x*x+z*z)/.05))*k-.055*(1-k)-.02*np.clip(r-7.,0,1)
def _field(c1='#6f6679',c2='#8d8191'):
    m=terrain(_fieldh,-7.4,7.4,-7.4,7.4,190,190,lambda X,Y,Z,N:TN.barrencol(X,Z+14.)); q=m.V[:,:3]; m.F=np.ascontiguousarray(m.F[(np.hypot(q[m.F][:,:,0],q[m.F][:,:,2]).max(1)<7.3)]); return m
def hilltop(s,t,k=0.,green=False,fld=1.):
    """the top of Tree Hill as it was before the tree: bare ground, the old tower, the valley all round. k: how far it has turned green"""
    P=TN.place('hill'); tn=mixc((1,1,1),'#a8c08a',.6*k); TN.draw(s,P,t,[(0,1,3)],night=.55*(1-k),lit=.20*(1-k)+.05,barren=not green,arms=False,tree=None,lamplight=0,dock=False,water=True,stream=False,gmatk=dict(tint=tn) if not green else {}); s.draw(memo('field',_field),I4,gmat(mat(flags=TN.VG.STRATA,namp=.55,nbump=.55,nscale=9.,rim=.12,wrap=.3),tint=tn if not green else '#a8c08a'),static=True)
def drum(r,h,c='#a9a2b4',seed=0,fl=20):
    a=np.linspace(0,TAU,fl*4,endpoint=False); w=1-.045*np.abs(np.sin(a*fl/2))**.6; pr=[(0,0),(r*1.06,0),(r*1.08,.05),(r*1.06,.12),(r,.16),(r,h-.16),(r*1.06,h-.12),(r*1.08,h-.05),(r*1.06,h),(0,h)]; m=lathe(pr,fl*4,cols=[jit(c,rnd(seed),.03)]*10); ang=np.arctan2(m.V[:,2],m.V[:,0]); rr=np.hypot(m.V[:,0],m.V[:,2]); k=np.where((np.abs(rr-r)<.02*r),1-.05*np.abs(np.sin(ang*fl/2))**.5,1); m.V[:,0]*=k; m.V[:,2]*=k; return m
def _tower():
    L=[]; y=0.; spec=[(2.6,.7),(2.25,.5),(1.55,1.9),(1.50,1.9),(1.45,1.9),(1.40,1.8),(1.9,.55)]
    for i,(r,h) in enumerate(spec): L.append((drum(r,h,seed=i),y,h,r)); y+=h+.01
    dome=merge([lathe([(1.5,0),(1.45,.5),(1.2,1.0),(.75,1.4),(.2,1.6),(.12,1.75),(.12,2.3),(0,2.35)],32,'#8f7fa6'),sphere(.26,18,12,'#d8b060').xf(T(0,2.5,0))]); L.append((dome,y,2.7,1.5)); return L
BLUR=dict(glint=0,shine=.12)   # far out of focus, the lights in the eyes would swell until they cover them
def wisewalk(s,who,x0,x1,t0,t1,z,t,**k):
    u=lin(t0,t1,t); x=lerp(x0,x1,u); d=1 if x1>x0 else -1; K=CAST[who]['k']; st=.30; ph=abs(x-x0)/(4*st*K); p=walkp(ph,st,.10,.35,.02,.04); p.update(k); M=T(x,float(_fieldh(x,z)),z)@RY(d*math.pi/2); cast(who).draw(s,M,plant(p,M,K,_fieldh))
def wiseturn(s,who,stand,x0,x1,t0,t1,z,a0,t,**k):
    """he stands, then turns and walks off, easing from one pose into the other"""
    q=max(t-t0,0.); v=(x1-x0)/(t1-t0); x=x0+v*(q-.22*(1-math.exp(-q/.22))); m=eio(lin(0,.45,q)); d=1 if x1>x0 else -1; K=CAST[who]['k']; st=.30; p=walkp(abs(x-x0)/(4*st*K),st,.10,.35,.02,.04,face=stand.get('face','open')); yaw=a0+((d*math.pi/2-a0+math.pi)%TAU-math.pi)*m; M=T(x,float(_fieldh(x,z)),z)@RY(yaw); cast(who).draw(s,M,plant(dict(mixp(stand,p,m),**k),M,K,_fieldh))
def dawn0(): return sky('dawn0',lambda d: grad(d,[(-.2,'#4a4460',.6),(0,'#a98fa6',.46),(.10,'#8078a2',.38),(.35,'#4a5488',.32),(1,'#222c58',.34)])+cosdir(d,(.6,.08,-1))**8*hexc('#f2a080')*.30)
def field_env(**k): e=Env(keydir=nrm((.65,.30,-.40)),keycol=(.50,.46,.62),sky=(.135,.16,.27),gnd=(.05,.045,.065),rimcol=(.42,.40,.62),shc=(0,.5,-3),shr=9,shn=3072,fogd=.0052,fogcol=(.20,.19,.29),fogsun=(.46,.31,.31),sund=nrm((.6,.08,-1)),skyA=dawn0(),wdeep=(.03,.04,.08),wshal=(.05,.06,.11)); e.__dict__.update(k); return TN.nice(e,.5)
def put_tower(s,off=None): TN.put_tower3(s,TN.place('hill'),off)
def pebbles(s,n=160,seed=3,R=6,c='#8a8294',clear=None):
    rk=memo('rocks',lambda:[rock(i,c) for i in range(3)]); 
    def mk(k): r=rnd(seed+k); a=r.uniform(0,TAU,n); q=.35+R*r.rand(n)**.7; x,z=q*np.cos(a),q*np.sin(a); I=insts(np.c_[x,_fieldh(x,z)+.005,z],r.uniform(.012,.05,n)*(1+(r.rand(n)>.95)*2.2),r.uniform(0,6,n)); return I if clear is None else I[np.hypot(x-clear[0],z-clear[1])>clear[2]]   # clear: (x, z, radius) of a spot without stones, right in front of the lens
    for k in range(3): s.draw(rk[k],memo(('peb',n,seed,R,k,clear),lambda:mk(k)),STONE,static=True)
def seedm(): return memo('seedm',lambda: sphere(1,20,14,'#fff0c0',em=1.).xf(S(.030,.042,.030)))
GQ=.10; GP=np.array([-.02,0,-.40])   # where she kneels beside the spot where the star fell (0,0,0), and which way she faces
def hold(c,q,w,K,R):
    """both hands round the seed at c. q 0: it is between the palms, 1.3: it lies in the bowl of both hands, w: how far the hands are off it. R: her own directions"""
    X,Y,Z=R[:3,0],R[:3,1],R[:3,2]; a=q; o={}
    for sd,x in (('L',1),('R',-1)): n=-X*x*math.cos(a)+Y*math.sin(a); o['w'+sd]=c-n*(.064*K+w)+X*x*(.046*K*math.sin(a))-Z*.012; o['n'+sd]=n; o['d'+sd]=X*(-x*.22)+Y*lerp(-.62,.16,min(q,1.))+Z*lerp(.72,.96,min(q,1.)); o['g'+sd]='cup'; o['c'+sd]=.02
    return o
def girlseed(t):
    """one performance for both shots: the star falls in front of her, she picks it up, shows it, and plants it -> her pose, where the seed is, how brightly it shines"""
    g=cast('girl'); K=g.k; M=T(GP)@RY(GQ); R=RY(GQ); X,Y,Z=R[:3,0],R[:3,1],R[:3,2]
    rc=sm(12.55,13.30,t); tk=sm(13.30,13.55,t); up=eio(lin(13.60,14.75,t)); sh=eio(lin(15.45,16.10,t))*(1-eio(lin(16.75,17.30,t))); dn=eio(lin(17.05,18.00,t)); ps=sm(18.00,18.28,t); cv=sm(18.22,18.50,t); lf=up*(1-dn)
    br=.012*math.sin(t*1.7); ln=.62+.20*rc*(1-up)-.62*lf+.20*dn; pt=hitd(t,18.56,.13)+hitd(t,18.86,.13)
    c0=np.array([0,.045,0.]); c1=GP+Y*(.455+br*.5)+Z*.255; c2=GP+Y*.56+Z*.235+X*.085; c=c0*(1-lf)+(c1*(1-sh)+c2*sh)*lf+Z*.05*math.sin(math.pi*clamp(lf)); c=c-Y*.105*ps
    p=dict(kneel(g,1.7),lean=ln,twist=.34*sh,head=(lerp(.10+.10*rc,.30,lf)-.62*sh-.34*dn+.03*math.sin(t*1.2),(-.05+.04*math.sin(t*.8))*(1-sh)+.62*sh,.06*math.sin(t*.9)),face='wow' if 12.15<t<13.45 else 'happy' if 15.75<t<16.8 else 'smile' if t>13.45 else 'open')
    h=hold(c+Y*.105*ps,sm(.10,.80,lf)*lerp(.72,1.25,sh),.055*(1-tk),K,R); a=xfp(M@S(K),(.060,.590,.330)); b=xfp(M@S(K),(-.060,.570,.355))   # at first she holds both hands to her chest
    for sd,x,r in (('L',1,a),('R',-1,b)):
        pat=c0+X*x*.066+Y*(.012-.022*pt+.05*math.sin(math.pi*cv))-Z*.02; w=r*(1-rc)+h['w'+sd]*rc; w=w*(1-cv)+pat*cv; p['w'+sd]=w+Y*.10*math.sin(math.pi*rc)*(1-rc)+X*x*(.032*K*math.sin(math.pi*min(1.,rc/.80))+.024*math.sin(math.pi*cv))   # a little apart on the way down, and again when they turn to press the soil, so her fingertips never run into each other
        n0=-X*x*.45-Y*.15-Z; p['n'+sd]=nrm((n0*(1-rc)+h['n'+sd]*rc)*(1-cv)-Y*cv); p['d'+sd]=nrm((X*(-x*.8)+Y*.55+Z*.10)*(1-rc)+h['d'+sd]*rc)*(1-cv)+nrm(X*(-x*.14)-Y*.25+Z*.85)*cv; p['g'+sd]='relax' if rc<.3 else 'cup' if cv<.5 else 'lay'; p['c'+sd]=lerp(.058,.02,sm(.55,.95,rc))
    return M,p,c,(1-.35*ps)*(1-cv*.55),lf,cv
def crumbs(s,cv):
    """loose soil round the spot where the star fell; cv 0..1: her hands push it together over the seed"""
    n=70; r=memo('crumbs',lambda:(lambda q:(q.uniform(0,TAU,n),q.rand(n),q.uniform(.010,.026,n),q.uniform(0,6,n)))(rnd(17))); d=lerp(.085,.0,cv)+lerp(.075,.080,cv)*r[1]**.6; x,z=d*np.cos(r[0]),d*np.sin(r[0]); s.draw(memo('crumb',lambda:rock(1,'#8a7f90')),insts(np.c_[x,_fieldh(x,z)+.004+cv*.030*(1-r[1]),z],r[2],r[3]),STONE)
def seedling(s,t,c,k,near=0.):
    """the seed itself: a small golden grain that shines, without drowning the hands that hold it. near: 1 when it is held close to her coat and face"""
    s.draw(seedm(),T(c)@RZ(.25)@S(1.),gmat(GLOW,em=1.5)); s.parts.append(np.concatenate([part(c,np.array([6.,4.,1.6])*k,.020),part(c,np.array([1.25,.72,.24])*k,.075),part(c,np.array([.30,.16,.05])*k,.20)])); s.env.light(c+np.array([0,.02,.0]),GOLD*lerp(.21,.066,near)*k,.16,.004,4.)
@shot(T1B,bar(8)-.46)
def s2a(t):
    u=t-T1B; ri=eio(lin(13.4,15.3,t)); cam=Cam((.40-.03*u,.17+.30*ri,1.86-.04*u),(-.47,.44,-.5),40,focus=2.24-.03*u,ap=.034); e=field_env(soft=.15,fillcol=(.15,.12,.10),filldir=nrm((.45,.10,1.))); s=Shot(cam,e,exposure=1.25,bloom=.42,vig=.45,knee=1.15)
    hilltop(s,t); put_tower(s); pebbles(s,clear=(.35,1.25,.85)); M,p,c,k,lf,cv=girlseed(t); crumbs(s,cv); land=hitd(t,12.05,.35); seedling(s,t,c,(1+.08*math.sin(t*2.))*k+1.2*land,lf); cast('girl').draw(s,M,p)
    wisewalk(s,'wise',-3.6,4.6,12.0,16.4,-5.0,t,head=(.25,-.75,0),**BLUR); wisewalk(s,'wise2',4.4,-.6,12.2,16.6,-3.8,t,head=(.2,.8,0),**BLUR); wisewalk(s,'wise',-6.8,2.4,12.0,17.0,-5.6,t,**BLUR)
    s.parts.append(dust(t,60,((-2,0,-3),(2,1.6,1)),6,(.9,.8,.9),.005)); s.ly=lambda L,t:(L.line(0,t,110,236,66,al='l',out=15.30),L.line(1,t,110,326,66,al='l',out=15.30)); return s
@shot(bar(8)-.46,19.30,14)
def s2b(t):
    t0=bar(8)-.46; u=t-t0; lo=eio(lin(17.0,18.2,t)); cam=Cam((1.75-.10*u,.62-.20*lo,1.55-.05*u),(-.34,.50-.02*u+.07*lo,-.32),36,focus=2.42,ap=.034); e=field_env(soft=.15,shc=(-.3,.6,-1.2),fillcol=tuple(np.array([.13,.105,.09])*(1-.8*sm(18.4,19.1,t))),filldir=nrm((.75,.12,1.))); s=Shot(cam,e,exposure=1.25*(1-.7*sm(18.75,19.27,t)),bloom=.45,vig=.42+.3*sm(18.5,19.2,t),knee=1.15)
    hilltop(s,t); put_tower(s); pebbles(s); M,p,c,k,lf,cv=girlseed(t); crumbs(s,cv); seedling(s,t,c,k,lf); cast('girl').draw(s,M,dict(p,hairshade=0))
    sh=.30*math.sin((t-15.5)*7.5)*sm(15.5,15.8,t)*(1-sm(16.9,17.2,t)); 
    for w,x,z,a,dl in (('wise',-1.25,-2.1,.55,0),('wise2',-.35,-2.9,.15,.12)):
        wiseturn(s,w,dict(head=(.42,sh*(1 if w=='wise' else -1),0),hL=(.12,.80,.30),hR=(-.12,.80,.30),lean=.06,face='sad'),x,x-4.6,17.08+dl,20.1+dl,z,a,t,**BLUR)
    s.parts.append(dust(t,60,((-2,0,-3),(2,1.6,1)),6,(.9,.8,.9),.005)); s.ly=lambda L,t:L.line(2,t,96,168,70,al='l',out=18.9); return s
# ================================================================ 4. under the ground (19.3 - 21.14)
def _roots():
    r=rnd(12); ms=[]; tips=[]
    def br(p,a,L,R,dep,b):
        n=9; P=[np.array(p)]; aa=a
        for i in range(n-1): aa+=r.normal(0,.16)+.10*math.sin(aa)*0; P.append(P[-1]+np.array([math.sin(aa),-math.cos(aa),r.normal(0,.10)])*L/(n-1))
        P=np.array(P); ms.append(tube(P,np.maximum(np.linspace(R,R*.55,n),.0027),7,'#ffd27a',birth=np.linspace(b,b+L*.30,n))); tips.append((P[-1],b+L*.30))
        if dep<5:
            for k in range(3 if dep<2 else 2): br(P[-1 if k else r.randint(4,8)],aa+r.uniform(-.9,.9),L*r.uniform(.55,.82),R*.60,dep+1,b+L*.30*(1 if k else .6))
    for a in (-2.5,-1.6,-.85,-.25,.35,.95,1.7,2.55): br((0,-.02,0),a,r.uniform(.5,.75),.020,0,0.)
    m=merge(ms); m.V[:,9]=1.; return m
def _soil():
    def cf(X,Y): n=fbm(X*1.1,Y*1.1,0*X,5)[...,None]; b=np.clip(.5+Y*.16+ (n-.5)*.5,0,1)[...,0:1] if Y.ndim==3 else np.clip(.5+Y[...,None]*.16+(n-.5)*.5,0,1); return hexc('#3a2432')*(1-b)+hexc('#6b4238')*b
    x=np.linspace(-7,7,200); y=np.linspace(-6,2.2,120); X,Y=np.meshgrid(x,y,indexing='ij'); Z=-.42+.16*fbm(X*1.5,Y*1.5,0*X,4)+.05*fbm(X*6,Y*6,0*X+4,3); P=np.stack([X,Y,Z],-1).reshape(-1,3); F=grid_faces(200,120); m=Mesh(vtx(P,(0,0,1),cf(X,Y).reshape(-1,3)),F); _rn(m); r=rnd(6); ms=[m]
    for i in range(70): x,y=r.uniform(-6,6),r.uniform(-5.5,1.6); R=r.uniform(.05,.34)*(1 if abs(x)>.7 or y<-1 else .3); ms.append(rock(i%5,r.choice(['#7a6a7c','#927a78','#5c5068','#a08a80'])).xf(T(x,y,-.36)@RZ(r.uniform(0,6))@S(R*r.uniform(1,1.5),R,R*.7)))
    return merge(ms)
def _rn(m):
    from world import _renorm
    _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,5:6]+1e-9)
@shot(19.30,21.16,lambda t:8 if t<20.84 else 20 if t<20.94 else 40)
def s3a(t):
    u=t-19.30; B=[19.59,20.05,20.51,20.97]; g=.03+sum(.235*eio(lin(b-.14,b+.34,t)) for b in B); pu=.5*max([hitd(t,b,.40) for b in B]+[0]); up=ein(lin(20.86,21.16,t),2.2)
    cam=Cam((0,-.25+.04*u+.85*up,3.0+1.5*eio(lin(19.4,20.95,t))-1.5*up),(0,-.28+.06*u+.95*up,0),40,focus=3.4,ap=.02); e=Env(skyA=sky('dark',lambda d:0*d+.004),keydir=nrm((-.3,.8,.6)),keycol=(.30,.26,.34),sky=(.10,.08,.13),gnd=(.05,.03,.05),rimcol=(.5,.3,.2),shc=(0,-.5,0),shr=3.2,fogd=0)
    s=Shot(cam,e,exposure=1.25,bloom=.6,vig=.6); s.draw(memo('soil',_soil),I4,mat(namp=.5,nscale=9,nbump=.35,rim=.2),static=True); s.draw(memo('roots',_roots),I4,mat(g=g,gw=.10,em=.44+.10*pu,flags=NOSH,rim=0))
    s.draw(seedm(),S(1.5),gmat(GLOW,em=2)); orb(s,(0,0,.05),.62+.14*pu,.05,.05,7.)
    for x,y,k in ((-.9,-.7,.5),(.95,-.75,.5),(0,-1.5,.7),(-1.9,-1.4,.4),(1.95,-1.5,.4)): 
        a=sm(.3*math.hypot(x,y)*.8,.3*math.hypot(x,y)*.8+.2,g); e.light((x,y,.35),GOLD*a*(1.05+.20*pu),.1,.02,3.)
    s.parts.append(dust(t,120,((-3,-3,-.2),(3,1.2,1.2)),8,np.array([2.,1.2,.4])*(.3+g),.010)); s.ly=lambda L,t:L.line(3,t,960,1000,68,out=21.0,shade=1.9); return s
# ================================================================ 5. things come alive (21.16 - 25.1) / confound the wise (25.1 - 28.2)
def _lane(x,z,r):
    """keep plants out of the way of the low camera move, so no blade or petal ever passes through the lens"""
    dz=np.linspace(0,1,80); a=-.35+.75*dz; R=1.0+2.7*dz; px,pz=np.sin(a)*R+.1,np.cos(a)*R; return np.min(np.hypot(x[:,None]-px,z[:,None]-pz),axis=1)>r
def _bloomfield():
    r=rnd(31); n=2600; a=r.uniform(0,TAU,n); q=.16+ 15*r.rand(n)**.62; x,z=q*np.cos(a),q*np.sin(a); k=(z<6)&_lane(x,z,.62); x,z,q=x[k],z[k],q[k]; n=len(x); G=insts(np.c_[x,_fieldh(x,z)-.01,z],r.uniform(.8,1.5,n)*np.where(q<1.2,.5,1.),r.uniform(0,6,n),np.c_[r.uniform(.8,1.15,n),r.uniform(.9,1.15,n),r.uniform(.8,1.05,n)],r.rand(n))
    m=900; a=r.uniform(0,TAU,m); q2=.35+13*r.rand(m)**.75; x,z=q2*np.cos(a),q2*np.sin(a); k=_lane(x,z,.80); x,z,q2=x[k],z[k],q2[k]; m=len(x); Fl=insts(np.c_[x,_fieldh(x,z)-.01,z],r.uniform(.7,1.5,m),r.uniform(0,6,m),1.,r.rand(m)); return G,q,Fl,q2,r.randint(0,5,m)
FLC=['#fff6ea','#f7b0c4','#ffd25e','#b9a6f2','#ff9a7a']
def flowers5(): return memo('fl5',lambda:[flower(c,'#f2a83a' if i!=2 else '#b8682a',[7,5,8,6,5][i],.34+.05*(i%3),.085+.012*(i%2)) for i,c in enumerate(FLC)])
def scaled(I,k): o=I.copy(); o[:,:3]*=k[:,None]; o[:,4:7]*=k[:,None]; o[:,8:11]*=k[:,None]; return o
def wavef(t): return max([0]+[R*eout((t-b)/.9,2.2) for b,R in ((21.43,1.6),(21.9,2.6),(22.36,4.0),(22.81,6.),(23.27,8.),(23.73,10.),(24.19,13.),(24.65,17.))if t>b])
HOPS=(22.81,23.27,23.73,24.19,24.65)
def girl3b(t):
    """she kneels by the sprout, leans in to look, then springs up and hops on every beat -> where she stands, her pose"""
    g=cast('girl'); ar=sm(22.56,22.90,t); e=eio(lin(22.50,23.05,t)); q=[clamp((t-b)/.42) for b in HOPS]; j=.20*sum(math.sin(math.pi*x) for x in q); a=clamp(j/.05); w=math.sin(t*6.8); c=sm(21.75,22.15,t)
    pk=dict(kneel(g,1.7),lean=.42-.10*c,head=(.16-.10*c,.02+.05*math.sin(t*1.3),.05*math.sin(t*1.1)),hL=(.085,.62+.20*c,.28),hR=(-.085,.62+.20*c,.28),dL=(-.45,.45+.4*c,.5),dR=(.45,.45+.4*c,.5))
    pj=dict(hip=-.085+.075*a,lean=-.03,head=(-.14,.1,.08*w),sway=.04*w,hL=(.48,1.33+.03*w,-.03),hR=(-.48,1.33-.03*w,-.03),pL=(.55,-.35,-.75),pR=(-.55,-.35,-.75),dL=(.25,1.,.1),dR=(-.25,1.,.1),gL='open',gR='open',fL=(.10,0,-.03*a),fR=(-.10,0,-.03*a),tL=.35*a,tR=.35*a)
    return T(-.62-.10*e,j*ar,-1.20+.42*e)@RY(.47-.12*ar),dict(mixp(pk,pj,ar),face='happy' if t>22.7 else 'wow',shine=.10)
def _faceclear():
    """which flowers never stand between the moving camera and her face, nor where she kneels, hops and waves"""
    _,_,Fl,_,kind=memo('bloomf',_bloomfield); sc=np.linalg.norm(Fl[:,4:7],axis=1); top=Fl[:,[3,7,11]]+np.c_[0*sc,(.34+.05*(kind%3))*sc,0*sc]; ok=np.ones(len(Fl),bool)
    for t in np.arange(21.3,24.9,.1):
        dz=eio(lin(21.2,24.9,t)); a=-.35+.75*dz; R=lerp(1.0,3.7,dz); eye=np.array([math.sin(a)*R+.1,.16+1.0*dz,math.cos(a)*R]); M,p=girl3b(t); hd=xfp(cast('girl').solid(M,p).H,(0,0,0)); ok&=(np.linalg.norm(top-hd,axis=1)>.25+.19*sc)&(np.hypot(top[:,0]-M[0,3],top[:,2]-M[2,3])>.24+.15*sc); d=hd-eye; D=np.linalg.norm(d); d/=D; v=top-eye; w=v@d; off=np.linalg.norm(v-w[:,None]*d,axis=1)*D/np.maximum(w,1e-3); ok&=~((w>.05)&(w<D-.1)&(off<.235+.15*sc*D/np.maximum(w,1e-3)))
    return ok
SCHOLARS=(('wise',-1.9,-6.4,2.75,0.),('wise2',-.2,-7.2,3.1,.06),('wise',1.6,-6.2,-2.75,.1))   # who, x, z, which way, how late
def _coatclear():
    """the flowers of that field that do not reach into a scholar's coat, also not when he steps back"""
    Fl=memo('bloomf',_bloomfield)[2]; x,z=Fl[:,3],Fl[:,11]; return np.all([np.hypot(x-a,z-np.clip(z,b,b+.7))>.62 for _,a,b,_,_ in SCHOLARS],0)
def put_bloom(s,t,rad,pop=1.,keep=None):
    G,q,Fl,q2,kind=memo('bloomf',_bloomfield); Fl,q2,kind=(Fl,q2,kind) if keep is None else (Fl[keep],q2[keep],kind[keep]); k=eback_v((rad-q)/.9); i=k>.01; gp=memo('gpatch',lambda:grass_patch(42,1,.26,('#2f8a5f','#86d08a'),.42,.022)); s.draw(gp,scaled(G[i],k[i]) if i.any() else G[:1]*0,GRASSM)
    k2=eback_v((rad-q2-.4)/1.1)
    for j,m in enumerate(flowers5()): ii=(kind==j)&(k2>.01); s.draw(m,scaled(Fl[ii],k2[ii]) if ii.any() else Fl[:1]*0,gmat(GRASSM,wamp=.05,trans=.8))
def eback_v(x): x=np.clip(x,0,1)-1; return np.where(x>-1,1+2.4*x**3+1.4*x**2,0)
def sprout(s,g,t,M=I4,lit=1.,em=.12,fl=0,lv=None):
    """young shoot: g 0..1"""
    h=.42*eout(g,2); sw=.02*math.sin(t*1.9); P=np.array([[0,0,0],[.012,h*.35,.01],[-.010+sw*.5,h*.7,.0],[sw,h,0]]); m=tube(np.array([spline(q,[(i/3,P[i]) for i in range(4)]) for q in np.linspace(0,1,17)]),np.linspace(.017,.009,17)*(.4+.6*g),14,'#6fc078'); s.draw(m,M,mat(flags=fl,trans=.5,wrap=.4,em=em)); lf=memo('splf',lambda:leafm(1,.62,.55,'#5fb86c','#b8ec9a',5,9,.2))
    for i,(f,a,z) in enumerate(lv or ((.98,.2,1.),(.98,.2+math.pi,1.),(.62,1.6,.72),(.60,1.6+math.pi,.66),(.99,.9,.5))):
        k=eback(lin(.18+.14*i,.52+.14*i,g),1.4); 
        if k>.01: p=spline(f,[(j/3,P[j]) for j in range(4)]); s.draw(lf,M@T(p)@RY(a)@RX(1.45-.75*k+.04*math.sin(t*2+i))@S(.21*z*k),mat(flags=TWO|fl,trans=.9,wrap=.4,em=em))
    return M@np.array([sw,h,0,1.])
def alive_sky(k): return sky('alive',lambda d: grad(d,[(-.2,'#6a5a6a',.6),(0,'#ffc890',.80),(.08,'#f5a07c',.66),(.25,'#b07cae',.50),(.55,'#5a6cb6',.46),(1,'#2f4796',.44)])+cosdir(d,(.5,.12,-1))**10*hexc('#ffb870')*.45)
def alive_env(k,**q):
    m=lambda a,b:tuple(np.array(a)*(1-k)+np.array(b)*k); e=Env(keydir=nrm((.50,.34,-.62)),keycol=m((.5,.46,.62),(2.9,1.75,.90)),sky=m((.135,.16,.27),(.24,.27,.44)),gnd=m((.05,.045,.065),(.10,.10,.07)),rimcol=m((.42,.40,.62),(.9,.5,.3)),shc=(0,.6,-3),shr=10,shn=3072,fogd=lerp(.0052,.0036,k),fogcol=m((.17,.17,.25),(.36,.27,.31)),fogsun=m((.42,.28,.28),(.70,.40,.24)),sund=nrm((.5,.12,-1)),skyA=dawn0(),skyB=alive_sky(0),skymix=k,suncol=(1.7,.9,.38),sunhalo=.35*k,sunhp=22.,wdeep=(.03,.04,.08),wshal=(.05,.06,.11)); e.__dict__.update(q); return TN.nice(e,.5)
@shot(21.16,25.07)
def s3b(t):
    u=t-21.16; k=sm(21.2,23.2,t); rad=wavef(t); dz=eio(lin(21.2,24.9,t)); a=-.35+.75*dz; R=lerp(1.0,3.7,dz); cam=Cam((math.sin(a)*R+.1,.16+1.0*dz,math.cos(a)*R),(0,.24+.42*dz,-.15-.5*dz),lerp(36,42,dz),focus=lerp(1.0,3.6,dz),ap=lerp(.02,.028,dz)); e=alive_env(k); s=Shot(cam,e,exposure=lerp(1.25,.86,k),bloom=lerp(.5,.36,k),vig=.4,contrast=1.07)
    hilltop(s,t,k); put_tower(s); pebbles(s); crumbs(s,1.); put_bloom(s,t,rad,keep=memo('bloomfc',_faceclear)); g=sum(.26*elast(t-b,1.7,6) for b in (21.2,21.6,22.0,22.6) if t>b); tip=sprout(s,clamp(g,0,1.12),t); orb(s,tip[:3]+np.array([0,.03,0]),.58+.08*pulse(t,.35,1),.016,.012,5.)
    cast('girl').draw(s,*girl3b(t))
    n=200; r=memo('polr',lambda:(rnd(2).uniform(0,TAU,n),rnd(3).rand(n),rnd(4).uniform(.4,1.5,n))); q=.25+r[1]**.5*rad*1.05; P=np.c_[np.cos(r[0])*q,.1+((t*.35*r[2]+r[1]*3)%1.6)*.9,np.sin(r[0])*q]; s.parts.append(parts(P,np.outer(sm(.3,2.4,rad)*np.sin(np.clip(((t*.35*r[2]+r[1]*3)%1.6)/1.6,0,1)*math.pi),(2.6,1.7,.6)),.008))
    s.ly=lambda L,t:(L.line(4,t,1290,250,78,out=22.66,shade=1.9),L.line(5,t,1300,150,70,out=25.0,shade=1.7)); return s
CRK=[25.11,26.02,26.94]
@shot(25.07,28.12)
def s4(t):
    u=t-25.07; rad=20.; amp=sum(hitd(t,b,.16) for b in CRK)*.05; cam=Cam(np.array([-3.4+.25*u,1.05+.1*u,3.2-.2*u])+shake(t,amp),(-.2,3.9+.1*u,-9.5),50,focus=10,ap=.03); e=alive_env(1.,shc=(0,4,-12),shr=10.5,shn=2048); s=Shot(cam,e,exposure=.80,bloom=.34,vig=.42,contrast=1.08); hilltop(s,t,1.,True); put_bloom(s,t,rad,keep=memo('bloomcc',_coatclear))
    g=.15*elast(t-CRK[0],1.6,5)+.35*elast(t-CRK[1],1.6,5)+.62*elast(t-CRK[2],1.5,4.5); r=memo('twr',lambda:rnd(5).uniform(-1,1,(9,5)))
    def off(i,y,h,rr): q=r[i]; return T(q[0]*.62*g*(i>0),(.42*i+.15)*g*(i>0),q[1]*.5*g*(i>0))@RZ(q[2]*.16*g*(i>0))@RX(q[3]*.12*g*(i>0))@RY(q[4]*.4*g)
    put_tower(s,off); gg=clamp(.18+.22*eout(lin(25.1,25.9,t))+.25*eout(lin(26.0,26.8,t))+.40*eout(lin(26.9,27.8,t)),0,1.)*1.06; YT=T(0,-.1,-14)@S(TN.YOUNG); TN.put_tree(s,TN.place('hill'),t,'green',gg,1.1,0.,YT,TN.YOUNG)
    n=150; rr=memo('deb',lambda:rnd(7).normal(0,1,(n,6))); P=[];C_=[]
    for b in CRK:
        a=t-b
        if 0<a<1.8: d=rr[:,:3]*np.array([1.6,1.4,1.4]); p=np.array([0,5.5,-14])+np.array([0,3.4,0])*rr[:,3:4]+d*(.35+.65*eout(lin(0,.25,a))+a*1.4)+np.array([0,-4.4,0])*a*a+np.array([0,2.2,0])*a; P.append(p); C_.append(np.full(n,sm(0,.12,a)*(1-a/1.8)))   # they fly out of the wall, they don't pop up round it
    dk=memo('chip',lambda:rock(2,'#b6aec0')); 
    if P: P=np.concatenate(P); C_=np.concatenate(C_); s.draw(dk,insts(P,.10*np.abs(np.tile(rr[:,4],len(P)//n))*C_+.0001,P[:,0]*3),STONE)
    else: s.draw(dk,np.zeros((1,16),f4),STONE)
    sc=sm(26.9,27.15,t); hp=.55*max(0,math.sin(math.pi*lin(26.95,27.75,t)))
    for w,x,z,a,dl in SCHOLARS:
        fl=sc*1.; tr_=.04*math.sin(t*38)*sum(hitd(t-dl,b,.2) for b in CRK); cast(w).draw(s,T(x+tr_,float(_fieldh(x,z)),z+.35*sc*2)@RY(a),dict(head=(-.50,0,tr_*2),lean=-.06-.14*fl,hL=(lerp(.27,.40,fl),lerp(.56,1.34,fl),lerp(.10,.16,fl)),hR=(-lerp(.27,.40,fl),lerp(.56,1.34,fl),lerp(.10,.16,fl)),dL=(.2,lerp(-1.,1.,fl),lerp(.3,.05,fl)),dR=(-.2,lerp(-1.,1.,fl),lerp(.3,.05,fl)),gL='open' if fl>.4 else 'relax',gR='open' if fl>.4 else 'relax',face='wow'))
    s.ly=lambda L,t:(L.line(6,t,1400,520,84,out=27.10,shade=1.8),L.line(7,t,1400,520,108,out=28.05,shade=1.8)); return s
