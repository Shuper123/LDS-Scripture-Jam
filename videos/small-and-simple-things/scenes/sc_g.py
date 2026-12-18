from film import *
from sc_a import _xfi,_cosmos,scaled,flowers5,night_sky,drum,sprout
from sc_c import gtree,heart
from sc_f import put_crowd,kv
# ================================================================ one small world (186.5 - 218.65)
RP=46.; CP=np.array([0,-RP,0.]); KT=1400.
def nn(v): return v/np.linalg.norm(v,axis=-1,keepdims=True)
def phh(n):
    """terrain height and land mask on the unit sphere"""
    a=fbm(n[:,0]*1.7+4,n[:,1]*1.7+1,n[:,2]*1.7,5); b=fbm(n[:,0]*5+9,n[:,1]*5,n[:,2]*5,4); pol=np.exp(-((1-n[:,1])/.10)); gt=np.exp(-(np.linalg.norm(n-NT,axis=1)/.30)**2); m=np.clip((a+.16*pol+.14*gt-.470)*9,-1,1); hl=np.clip(m,0,1)*(.5+3.4*np.clip(b-.44,0,1)*6*np.clip(np.linalg.norm(n-np.array([0,1.,0]),axis=1)*1.8-.25,0,1)*(1-gt)); return np.where(m>0,hl,m*.5),m,b
NT=nn(np.array([-.10,math.cos(.36),-math.sin(.36)])); NL=nn(np.array([.55,.62,.40]))
def frame_(n,yaw=0.):
    n=np.asarray(n,float); x=nrm(np.cross(n,[0,0,1.]) if abs(n[2])<.9 else np.cross(n,[1.,0,0])); z=np.cross(x,n); M=np.eye(4); M[:3,0]=x; M[:3,1]=n; M[:3,2]=z; return M@RY(yaw)
def onp(n,h=0.,yaw=0.): M=frame_(n,yaw); M[:3,3]=CP+np.asarray(n)*(RP+h); return M
def globe(nu=340,nv=230,seed=0):
    a=np.linspace(0,TAU,nu); v=np.linspace(0,1,nv); th=math.pi*(v**1.25); A,H=np.meshgrid(a,th,indexing='ij'); n=np.stack([np.sin(H)*np.cos(A),np.cos(H),np.sin(H)*np.sin(A)],-1).reshape(-1,3); h,m,b=phh(n); P=CP+n*(RP+np.maximum(h,-.12))[:,None]; f=fbm(n[:,0]*22,n[:,1]*22,n[:,2]*22,4)[:,None]; mm=m[:,None]; hh=h[:,None]
    c=hexc('#1f5a8a')*(.62+.5*f)*(1+.6*np.clip(1+mm*2.,0,1)); sand=hexc('#e0bc8a'); gr=hexc('#3f9a5c')*(.55+.8*f); rk=hexc('#7a6a8a')*(.6+.7*f); sn=hexc('#eef2ff'); k1=np.clip(mm*14,0,1); k2=np.clip(mm*6-.25,0,1); k3=np.clip((hh-2.1)/1.0,0,1); k4=np.clip((hh-3.6)/1.0+np.clip(-n[:,1:2]-.55,0,1)*6,0,1)*(mm>0); c=c*(1-k1)+sand*k1; c=c*(1-k2)+gr*k2; c=c*(1-k3)+rk*k3; c=c*(1-k4)+sn*k4; M_=Mesh(vtx(P,n,c),grid_faces(nu,nv)); 
    from world import _renorm
    _renorm(M_); sg=np.sign((M_.V[:,3:6]*n).sum(1)+1e-9); M_.V[:,3:6]*=sg[:,None]
    if (sg<0).mean()>.5: M_.F=M_.F[:,::-1].copy()
    return M_
def pworld():
    r=rnd(201); H_=[]; N=[]; tr=0
    home=[(.100,-.072),(-.118,-.050),(.030,-.150),(.215,.015),(-.215,.030),(.205,-.14),(-.215,-.13),(.30,.10),(-.30,.12)]
    for x,z in home: n=nn(np.array([x,1.,z])); N.append(n)
    while len(N)<150 and tr<20000:
        tr+=1; n=nn(r.normal(0,1,3)); 
        if n[1]<.2 and r.rand()<.35: continue
        h,m,b=phh(n[None]); 
        if m[0]<.10 or h[0]>2.4 or min(np.linalg.norm(n-q) for q in N)<.112 or np.linalg.norm(n-NT)<.17 or np.linalg.norm(n-np.array([0,1.,0]))<.07 or (abs(n[0])<.20 and n[2]>0 and n[1]>.70): continue
        N.append(n)
    N=np.array(N); hh=phh(N)[0]; H_=[(i%6,onp(n,h-.12,(math.atan2(-n[0]*1.2,.9-n[2]*.4) if i<9 else r.uniform(0,TAU)))@S(1.55 if i<9 else r.uniform(1.5,1.95))) for i,(n,h) in enumerate(zip(N,hh))]
    T_=[]; tr=0; TP=np.zeros((1200,4)); hw_=np.array([1.95*1.55 if i<9 else 3.05 for i in range(len(N))])/RP
    while len(T_)<1150 and tr<60000:
        tr+=1; n=nn(r.normal(0,1,3)); h,m,b=phh(n[None]); 
        if m[0]<.12 or h[0]>3.2: continue
        sc_=r.uniform(1.1,2.3)*(1 if h[0]<2 else .8); rd=.60*sc_/RP; nt_=len(T_)
        if (np.linalg.norm(N-n,axis=1)<hw_+rd*.8).any() or (nt_ and (np.linalg.norm(TP[:nt_,:3]-n,axis=1)<.80*(TP[:nt_,3]+rd)).any()) or np.linalg.norm(n-NT)<.13 or np.linalg.norm(n-np.array([0,1.,0]))<.085 or (abs(n[0])<.13+.1*max(n[2],0) and n[2]>-.03 and n[1]>.72): continue
        TP[nt_]=(*n,rd); T_.append((*n,h[0]-.06,sc_,r.randint(0,5) if b[0]<.52 else 0,r.uniform(0,6)))
    # light network, breadth first from the girl
    G=np.r_[[[0,1.,0]],N]; D=np.linalg.norm(G[:,None]-G[None],axis=2); E=set(); 
    for i in range(len(G)):
        for j in np.argsort(D[i])[1:4]: E.add((min(i,j),max(i,j)))
    adj=[[] for _ in G]; [ (adj[i].append(j),adj[j].append(i)) for i,j in E]; lev=np.full(len(G),99); lev[0]=0; Q=[0]
    while True:
        while Q:
            i=Q.pop(0)
            for j in adj[i]:
                if lev[j]>lev[i]+1: lev[j]=lev[i]+1; Q.append(j)
        un=np.where(lev==99)[0]
        if not len(un): break
        ok=np.where(lev<99)[0]; d=D[np.ix_(un,ok)]; a,b=np.unravel_index(np.argmin(d),d.shape); i,j=int(ok[b]),int(un[a]); E.add((min(i,j),max(i,j))); adj[i].append(j); adj[j].append(i); lev[j]=lev[i]+1; Q=[j]
    L=r.normal(0,1,(900,3)); L=nn(L); h,m,_=phh(L); k=(m>.05)&(h<3); return G,H_,np.array(T_),sorted(E),lev,L[k],h[k]
def arcs(G,E,m=15):
    o=[]
    for i,j in E:
        a,b=G[i],G[j]; w=math.acos(clamp(float(a@b),-1,1)); u=np.linspace(0,1,m)[:,None]; q=(np.sin((1-u)*w)*a+np.sin(u*w)*b)/max(math.sin(w),1e-6); o.append(CP+q*(RP+1.1+.34*w*RP*np.sin(u*math.pi)+.5))
    return np.array(o)
def cosmos2():
    def f(d):
        n=fbm(d[:,0]*2.2,d[:,1]*2.2+3,d[:,2]*2.2,5)[:,None]; m=fbm(d[:,0]*1.3+9,d[:,1]*1.3,d[:,2]*1.3,5)[:,None]; w=np.clip((n-.45)*3.2,0,1)**1.6; v=np.clip((m-.48)*3.5,0,1)**1.5
        return hexc('#070a1e')*.8+w*hexc('#3a2a78')*.42+v*hexc('#1f5a7a')*.26+(w*v)*hexc('#e08a5a')*.30
    return sky('cosmos2',f)
def ktree():
    tr=gtree(); g=tr.gp; sc=g[:,2]*1.0-np.abs(g[:,0]-.9)*.7-np.abs(g[:,1]-3.5)*.9; j=int(np.argmax(sc)); M=T(CP-KT*g[j])@S(KT); W_=g*KT+(CP-KT*g[j]); d=np.linalg.norm(W_-CP,axis=1); o=np.argsort(d); return j,M,W_,d,o
LD=[(186.4,1.42),(189.8,1.08),(190.16,1.07),(190.75,3.4),(191.95,9.5),(193.7,27),(196.0,88),(198.6,182),(203.4,232),(205.6,420),(208.3,1050),(211.0,3000),(213.4,10600),(216.0,15600),(218.7,17000)]
def mdist(t): return math.exp(float(spline(t,[(a,math.log(b)) for a,b in LD])))
def lg(a,b,D): return sm(math.log(a),math.log(b),math.log(D))
T57=LINES[57]['words'][0]['s']
def HG(): return memo('hgp',lambda:float(phh(np.array([[0,1.,0]]))[0][0]))
def ws(t):
    """camera, distance and blend weights of the great pull-back"""
    D=mdist(t); w1=lg(2.2,70,D); w2=lg(30,210,D); w3=lg(1300,9000,D); az=.10*w1-.50*eio(lin(199,211,t))+.95*eio(lin(209,219.5,t)); dr=np.array([.24,.10,1.])*(1-w1)+np.array([.0,1.05,1.])*w1; dr=dr*(1-w3)+np.array([0,.10,1.])*w3; dr=nrm(RY(az)[:3,:3]@nrm(dr)); p0=np.array([.0,HG()+.80,.20]); tg=p0*(1-w2)+CP*w2; return D,w1,w2,w3,dr,tg
@shot(186.50,218.64,7)
def s21(t):
    D,w1,w2,w3,dr,tg=ws(t); j,Mt,LW,dl,od=memo('ktree',ktree); tc=np.array([0,lerp(1.25,1.95,lg(9000,16000,D))*KT,0])+(Mt[:3,3]); hit=hitd(t,190.16,.35); near=D<420; space=lg(70,170,D); pk=sm(211.2,213.6,t); eye=tg*(1-w3)+tc*w3+dr*D; tg2=tg*(1-w3)+tc*w3; sh=shake(t,.012*D**.5*(.5*hitd(t,190.16,.5)+.22*hitd(t,bar(117),.3)*(D<2e4))); off=np.array([0,-.098*D*space*(1-w3),0]); cam=Cam(eye+sh+off,tg2+off,lerp(34,42,w1),roll=.05*math.sin((t-190)*.35)*w1,focus=D,ap=.030*(1-lg(1.5,9,D))+.0005,near=min(.05,D*.02) if D<100 else D*.004)
    nig=night_sky(); cos=cosmos2(); gold=pk; pt=.15*pulse(t,.35,1)
    e=Env(keydir=nrm((-.55,.50,.75)),keycol=tuple(np.array([.40,.46,.85])*(1-space)+np.array([1.25,1.05,.95])*space),sky=tuple(np.array([.055,.070,.16])*(1-space)+np.array([.10,.11,.22])*space),gnd=tuple(np.array([.03,.028,.045])*(1-space)+np.array([.10,.075,.07])*space),rimcol=tuple(np.array([.30,.36,.70])*(1-space)+np.array([.75,.55,.45])*space),shc=tuple(np.array([0,.5,0])*(1-w2)+CP*w2) if D<700 else tuple(tc),shr=float(clamp(D*.75,2.2,62.)) if D<700 else 3.6*KT,shn=2048,soft=.03,fogd=.010*(1-lg(12,90,D)),fogcol=(.06,.075,.17),fogsun=(.09,.11,.2),skyA=nig,skyB=cos,skymix=space,aon=1024,ao=D<700 or D>1500)
    s=Shot(cam,e,exposure=lerp(1.2,1.12,w1)*(1+.06*hit),bloom=.50+.16*pk,vig=.48,sat=1.04,rays=.14*pk,rx=.5,ry=.42,rthr=1.1); s.parts.append(stars(t,1500,3,60000.,eye=eye,lo=-1. if D>60 else .0,a=.9,s=.80))
    if D<5200:
        G,H_,T_,E,lev,LL,Lh=memo('pworld',pworld); s.draw(memo('globe',globe),I4,mat(spec=.10,gloss=20,namp=.30,nscale=1.2,nbump=.10 if D<60 else 0,rim=.45*space+.15,wrap=.22),static=True)
        if D<2400:
            hs=memo('houses',houses); lit=np.array([1+2.2*math.exp(-max(t-(T57+.10+.4455*lev[i+1]),0)/.5)*(t>T57+.10+.4455*lev[i+1]) for i in range(len(H_))])
            for k in range(6): I=memo(('phh',k),lambda:np.concatenate([inst(M) for kk,M in H_ if kk==k])); s.draw(hs[k],I,gmat(PAPER,em=1.0),static=True)
            pn=memo('ptr',lambda:[pine(seed=1),blobtree('#4a9a6a','#9fe0a0',3),pine('#2a6a58','#5fa890',2),blobtree('#e88ab0','#ffd0dc',5),blobtree('#e8a83a','#ffdc80',7)])
            for k in range(5):
                def mk():
                    q=T_[T_[:,5]==k]; return np.concatenate([inst(onp(v[:3],v[3],v[6])@S(v[4])) for v in q])
                s.draw(pn[k],memo(('pt',k),mk),PAPER,static=True)
            MT=onp(NT,float(phh(NT[None])[0][0])-.1)@S(2.0); tr=gtree(); s.draw(tr.mesh,MT,gmat(WOOD,g=1.,gw=.05,nscale=3.,rim=.5),static=True); s.draw(LEAFQ,memo('pgl',lambda:_xfi(tr.leaves(1.,.24,gold=.55,n=15000),MT)),gmat(LEAFM,em=.07,wamp=.05)); gp=memo('pgp',lambda:(tr.gp@MT[:3,:3].T+MT[:3,3])[:900]); s.parts.append(parts(gp,np.outer(.55+.45*np.sin(t*2.2+tr.gr[:900]*40)+.5*pt,(5.2,3.0,1.0))*(1 if D<600 else max(0,(2400-D)/1800)),.05+.0012*min(D,300))); top=xfp(MT,(0,3.6,0)); 
            if D<700: e.light(top,np.array([1.,.60,.24])*38,2.4,.006*(1-space)+.0008,42.)
            hp=G[1:]*(RP+1.6)+CP; s.parts.append(parts(hp,np.outer(lit*clamp((2400-D)/1500),(2.6,1.45,.5)),.10+.0030*min(D,300))); s.parts.append(parts(CP+LL*(RP+Lh+.35)[:,None],np.outer((.6+.4*np.sin(t*3+np.arange(len(LL))))*clamp((1600-D)/1200),(1.9,1.05,.36)),.05+.0016*min(D,300)))
            # the light travels, house to house
            if t>T57-.1:
                A=memo('parcs',lambda:arcs(G,E)); lv=np.array([min(lev[i],lev[j]) for i,j in E]); fw=np.array([lev[i]<=lev[j] for i,j in E]); te=T57+.4455*lv; u=np.clip((t-te)/.44,0,1); m=A.shape[1]; q=(np.arange(m)+.5)/m; B=np.where(fw[:,None,None],A,A[:,::-1]); on=(u[:,None]>=q[None,:]) if True else 0; hd=np.exp(-np.abs(u[:,None]-q[None,:])*9)*(u[:,None]<1)+.22+.5*np.exp(-((((t*.9-lv*.15)[:,None]-q)%1.)-.5)**2*60)*(u[:,None]>=1); bb=(on*hd*clamp((2600-D)/1400)); a0=B[:,:-1].reshape(-1,3); a1=B[:,1:].reshape(-1,3); c0=np.outer(bb[:,:-1].ravel(),(5.5,3.1,1.1)); c1=np.outer(bb[:,1:].ravel(),(5.5,3.1,1.1)); w=c0[:,0]+c1[:,0]>.02; s.lines.append(np.c_[a0,a1,c0,c1,np.full(len(a0),.05+.0006*D),np.full(len(a0),1.0)][w].astype(f4))
    if D<130: # her garden
        gl=memo('pgr',lambda:(lambda r:(lambda a,q:(lambda x,z:insts(np.c_[x,-(x*x+z*z)/(2*RP)+.30+0*x,z],r.uniform(.8,1.5,2400),r.uniform(0,6,2400),np.c_[r.uniform(.8,1.1,2400),r.uniform(.9,1.1,2400),r.uniform(.8,1,2400)],r.rand(2400)))(np.cos(a)*q,np.sin(a)*q))(r.uniform(0,TAU,2400),.28+11*r.rand(2400)**.6))(rnd(203))); hg=float(phh(np.array([[0,1.,0]]))[0][0]); D0=np.array([0,hg,0]); gl2=memo('pgr2',lambda:(lambda I:(I.__setitem__((slice(None),7),I[:,7]-.30+hg-.03),I)[1])(gl.copy())); s.draw(memo('gpp',lambda:grass_patch(34,4,.17,('#2f7a4a','#7ac078'),.5,.022)),gl2,GRASSM)
        fl=memo('pfl',lambda:(lambda r:(lambda a,q:(np.cos(a)*q,np.sin(a)*q,r.uniform(1.,1.9,330),r.uniform(0,6,330),r.randint(0,5,330)))(r.uniform(0,TAU,330),1.5+8*r.rand(330)**.8))(rnd(204))); 
        for k,fm in enumerate(flowers5()): i=(fl[4]==k)&~((np.abs(fl[0])<.9)&(fl[1]>0)&(fl[1]<5)); s.draw(fm,insts(np.c_[fl[0][i],-(fl[0][i]**2+fl[1][i]**2)/(2*RP)+hg-.02,fl[1][i]],fl[2][i],fl[3][i]),GRASSM)
        up=eio(lin(188.45,190.0,t)); op=eout(lin(190.05,191.2,t),2.4); lp=D0+np.array([0,lerp(.60,.70,up)+1.15*op+.012*math.sin(t*2.2),lerp(.36,.37,up)-.22*op]); hw=eio(lin(190.05,190.5,t)); hx,hy_,hz=lerp(.062,.385,hw),lerp(lp[1]-D0[1]-.055 if op<=0 else .645,.915,hw),lerp(.34,.07,hw); cast('girl').draw(s,T(D0),dict(head=(lerp(.40,.06,up)-.42*op,.0,.05*math.sin(t*1.1)),face='smile' if t<188.6 else 'open' if t<190.1 else 'happy',lean=.05*(1-up),wL=D0+np.array([hx,hy_,hz]),wR=D0+np.array([-hx,hy_,hz]))); pw=.16+.02*math.sin(t*2.6)+.22*hit+.22*op; orb(s,lp,pw,.013+.010*op+.0035*min(D,60),.0030,4.,lit=(.42+.5*lg(2,12,D))*(1-.66*math.exp(-((t-190.22)/.18)**2)))
        for i,(x,z) in enumerate(((1.5,1.0),(-1.7,.5),(2.3,-.9),(-2.6,-1.1))): pass
    # it is one light on the tree
    if D>150:
        br=lg(260,1200,D); wk=lg(160,330,D); nb=np.clip((np.arange(len(dl))/len(dl)),0,1); rank=np.empty(len(od),int); rank[od]=np.arange(len(od)); t0=204.43+ (np.log2(rank+1)/math.log2(len(od)))**1.35*8.9; hot=np.exp(-np.maximum(t-t0,0)/.45)*(t>t0); on=.14+.86*np.clip((t-t0)/.2,0,1); wv=.2*pulse(t-.0,.35,1)*pk; tr=gtree(); lift=np.exp(-((((t-213.33)/.89)%2.)*3.0-.4-tr.gp[:,1])**2/.35)*pk*(t<218.6); col_=np.outer(on*(.45+.75*tr.gr)*br*(1+1.2*hot+.7*lift+.35*wv),(4.4,2.6,.95)); sz=np.maximum((.030+.034*tr.gr)*KT,.0016*D); col_[(dl<150)&(D<2600)]=0.; me=np.arange(len(dl))==j; col_[me]=np.array([7.5,4.9,2.2])*lg(700,3000,D)*(1+.4*pt); sz[me]=.072*KT; nf_=np.clip((np.linalg.norm(LW-eye,axis=1)-380)/760,0,1); nf_=1-(1-nf_*nf_*(3-2*nf_))*sm(208.5,209.5,t); s.parts.append(parts(LW,col_*nf_[:,None],sz)); s.parts.append(part(CP,np.array([1.2,.7,.26])*lg(900,2600,D),.26*KT))
        # neighbouring worlds
        if D<5200:
            gm=memo('globe2',lambda:globe(90,60))
            def nbr():
                L=[]
                for i in od[1:400]:
                    if dl[i]>165 and all(np.linalg.norm(LW[i]-LW[q])>125 for q in L): L.append(i)
                    if len(L)>=14: break
                return L
            for k,i_ in enumerate(memo('nbr',nbr)):
                p=LW[i_]; a=clamp((p@p)*0+1); q=T(p)@S((.42+.5*tr.gr[i_])*max(sm(.02,.55,wk),1e-4))@RY(k*1.3)@RX(k*.7)@T(-CP); on_=clamp((t-t0[i_])/.3); s.draw(gm,q,mat(tint=tuple(np.array(((1,.86,.8),(.85,1,.95),(1,.95,.75),(.9,.85,1.1))[k%4])*wk**1.5),rim=.6*wk,wrap=.25,em=.02+.05*on_))
        for k in range(1,74):
            i=od[k]; u=lin(t0[i]-.75,t0[i],t); 
            if u<=0 or D>7000: continue
            src=CP if k<9 else LW[od[(k*7)%9]]; b=LW[i]; mid=(src+b)/2+np.array([0,.30*np.linalg.norm(b-src),0]); m=22; v=np.linspace(0,1,m)[:,None]; P=src*(1-v)**2+2*mid*v*(1-v)+b*v**2; h=np.exp(-np.abs(v[:,0]-u)*7)*(u<1)+(.16 if u>=1 else .10); h=h*(v[:,0]<=u)*clamp((7000-D)/3000); c=np.outer(h,(5.5,3.2,1.2)); s.lines.append(np.c_[P[:-1],P[1:],c[:-1],c[1:],np.full(m-1,.0011*D),np.full(m-1,1.)].astype(f4))
    if t>205.9:
        tr=gtree(); a=lg(2600,9000,D); wd=lg(1900,7500,D); g=.40+.68*eio(lin(206.6,211.5,t))
        if D>1900: s.draw(tr.mesh,Mt,gmat(WOOD,nscale=3.,rim=.8*wd,tint=tuple(np.array((1.1,.95,.9))*wd),namp=.4),static=True)
        if t<213.6:
            I=_xfi(tr.leaves(min(g,1.08),.150,pal=('#b8743a','#e0a850','#ffdc9a','#d88a5a'),n=40000,W=.10),Mt) if g<1.07 else memo('ktl',lambda:_xfi(tr.leaves(1.2,.150,pal=('#b8743a','#e0a850','#ffdc9a','#d88a5a'),n=40000,W=.10),Mt)); dq=np.sqrt((I[:,3]-eye[0])**2+(I[:,7]-eye[1])**2+(I[:,11]-eye[2])**2); s.draw(LEAF,scaled(I,np.maximum(np.clip((dq-650)/1100,0,1),1e-6)),gmat(LEAFM,em=.015+.035*pk+.02*pk*pt,wamp=0.,trans=.9,tint=(.75+.35*pk,.72+.30*pk,.72+.22*pk)))
        else: s.draw(LEAF,memo('ktl',lambda:_xfi(tr.leaves(1.2,.150,pal=('#b8743a','#e0a850','#ffdc9a','#d88a5a'),n=40000,W=.10),Mt)),gmat(LEAFM,em=.015+.035*pk+.02*pk*pt,wamp=0.,trans=.9,tint=(.75+.35*pk,.72+.30*pk,.72+.22*pk)),static=True)
        for tb in (213.33,215.10,216.87):
            b=t-tb
            if 0<b<1.78 and t<218.64: th=np.arange(1000)/1000*TAU; R_=(1.2+6.6*eout(b/1.78,1.8))*KT; c0=Mt[:3,3]+np.array([0,4.2*KT,0]); s.parts.append(parts(c0+np.outer(np.cos(th)*R_,cam.R)+np.outer(np.sin(th)*R_,cam.U),np.array([2.6,1.55,.58])*sm(0,.22,b)*(1-b/1.78)**1.3,(.026+.030*b)*KT))
        e.light(tc+np.array([0,-.2*KT,.3*KT]),np.array([1.,.62,.28])*2.2e6*(.35+.9*pk+.35*pk*pt),.5*KT,0.,6*KT)
        from sc_a import _roots
        rp=.35+.70*pk+.06*pk*pulse(t,.4,1); rg=eio(lin(205.9,209.0,t)); s.draw(memo('roots',_roots),T(Mt[:3,3]+np.array([0,.12*KT,0]))@RY(math.atan2(dr[0],dr[2]))@S(1.18*KT,1.05*KT,1.0*KT),mat(g=1.25*rg+.002,gw=.05,em=(.05+.16*rp)*a*sm(205.9,207.2,t),flags=NOSH,rim=0,tint=(1.,.9,.75)))
        n=900; r=memo('kr',lambda:rnd(205).uniform(0,1,(n,5))); b=(t*.07*(1+r[:,0])+r[:,1])%1; th=r[:,2]*TAU+t*.1; rr=(.3+3.6*r[:,3])*KT; s.parts.append(parts(Mt[:3,3]+np.c_[np.cos(th)*rr,b*6.4*KT,np.sin(th)*rr],np.outer(np.sin(b*math.pi)*(.3+r[:,4])*a*pk,(3.4,2.0,.75)),.016*KT))
    s.ly=lambda L,t:(L.line(55,t,96,905,58,al='l',out=188.45,font='Film Italic'),L.line(56,t,1824,905,58,al='r',out=192.6,font='Film Italic'),L.line(57,t,960,870,84,out=203.2),L.line(58,t,960,975,92,out=203.2),L.line(59,t,960,870,84,out=210.4),L.line(60,t,960,975,92,out=210.4),L.line(61,t,960,895,84,out=217.7),L.line(62,t,960,1000,92,out=217.7),L.line(63,t,960,150,84,out=224.2,shade=1.9)); return s

# ================================================================ and one of them lands in your hands (218.6 - 226)
def hand(side=1):
    """a right/left hand seen by its owner: palm up, fingers curling away and up"""
    c=col('#c98a60'); tipc=mixc('#c98a60','#e8a08a',.5); P=[]
    # palm: a shallow dish
    nu,nv=26,40; u=np.linspace(0,1,nu); v=np.linspace(0,TAU,nv,endpoint=False); U,Vv=np.meshgrid(u,v,indexing='ij'); ex=.178*np.abs(np.cos(Vv))**.85*np.sign(np.cos(Vv)); ez=.205*np.abs(np.sin(Vv))**.85*np.sign(np.sin(Vv)); 
    def surf(top):
        r=np.sin(U*math.pi/2); x=ex*r; z=ez*r; rim=.052; y=(.030+.050*r**3.0*(1-.35*np.clip(z/.2,0,1)) if top else -.055+.085*r**2.2)-(0 if top else 0); y=np.where(U>=.999,.060,y) if False else y; return np.stack([x,y,z],-1).reshape(-1,3)
    i,j=np.meshgrid(np.arange(nu-1),np.arange(nv),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j:i*nv+j%nv; F=np.r_[np.c_[q(i,j),q(i+1,j),q(i+1,j+1)],np.c_[q(i,j),q(i+1,j+1),q(i,j+1)]]
    from world import _renorm
    for top in (1,0):
        M_=Mesh(vtx(surf(top),(0,1 if top else -1,0),c),F if not top else F[:,::-1].copy()); _renorm(M_); sg=np.sign((M_.V[:,4]*(1 if top else -1)).mean()+1e-9); M_.V[:,3:6]*=sg; M_.F=M_.F if sg>0 else M_.F[:,::-1].copy(); P.append(M_)
    P.append(tube(np.c_[.172*np.cos(np.linspace(0,TAU,41)),np.full(41,.052),.199*np.sin(np.linspace(0,TAU,41))],np.full(41,.036),12,c,caps=False))
    P.append(sphere(1,24,16,c).xf(T(.118,.030,.085)@RZ(.35)@RY(-.4)@S(.075,.062,.130))) # thumb mound
    for k,(x,L,fan,w) in enumerate(((-.128,.215,-.10,.042),(-.044,.262,-.03,.046),(.044,.255,.05,.046),(.126,.205,.14,.042))):
        s_=np.linspace(0,1,13); th=.10+1.50*s_**1.25; dz=-np.cumsum(np.r_[0,np.cos((th[1:]+th[:-1])/2)])*L/12; dy=np.cumsum(np.r_[0,np.sin((th[1:]+th[:-1])/2)])*L/12; z0=-.165+.030*abs(k-1.4)**1.3*.6; pts=np.c_[x+fan*s_*L*1.1,.050+dy,z0+dz]; r_=w*(1-.16*s_)*(1+.05*np.cos(s_*TAU*1.5)); cs=[c*(1-.5*q_)+tipc*.5*q_ for q_ in s_]; P.append(tube(pts,r_,14,cols=cs)); P.append(sphere(1,16,11,c*.5+tipc*.5).xf(T(pts[-1])@S(r_[-1]))); P.append(sphere(1,14,10,c).xf(T(pts[0])@S(w*1.02)))
    s_=np.linspace(0,1,12); pts=np.c_[.150+.085*np.sin(s_*2.0)-.02*s_,.050+.175*s_**1.1,.060-.150*s_]; r_=.050*(1-.20*s_); P.append(tube(pts,r_,14,c)); P.append(sphere(1,16,11,tipc*.5+c*.5).xf(T(pts[-1])@S(r_[-1]))); P.append(sphere(1,16,11,c).xf(T(pts[0])@S(.052)))
    w=np.linspace(0,1,9); wp=np.c_[.02+.10*w,.005-.24*w,.15+.75*w]; P.append(tube(wp,np.interp(w,[0,.15,.4,1],[.098,.085,.088,.10]),22,c)); P.append(sphere(1,20,14,c).xf(T(.02,.012,.155)@S(.105,.060,.09))); sv=np.linspace(0,1,8); sp=np.c_[.060+.10*sv,-.075-.22*sv,.40+.70*sv]; P.append(tube(sp,np.interp(sv,[0,.08,1],[.118,.135,.165]),26,'#3f6f86')); P.append(tube(sp[:2]+np.array([[0,.0,-.012],[0,0,-.055]]),[.140,.140],26,'#f2e6d0'))
    m=merge(P); return m if side>0 else m.xf(S(-1,1,1))
TLN=220.66; HDY=0.; HDZ=.03
@shot(218.64,226.0,8)
def s22(t):
    a=t-218.64; dn=eio(lin(218.64,TLN+.35,t)); push=eio(lin(220.8,225.8,t)); fd=0. if CARD else sm(224.55,225.80,t); up=eio(lin(218.8,220.5,t)); g=eio(lin(222.18,224.3,t)); hit=hitd(t,222.22,.5)
    pth=lambda u:np.array([.55*math.sin(u*5.2)*(1-u)**1.2,2.9*(1-u)**1.15+.145,-2.6*(1-u)**1.3-.06]); u=eio(lin(218.64,TLN,t)*.5+.5)*2-1 if False else 1-(1-lin(218.64,TLN,t))**1.55; p=pth(u); hv=.02*math.sin(t*1.6); hy=-.62*(1-up)+.012*math.sin(t*1.25)-.030*hitd(t,TLN,.30)*math.sin(min((t-TLN)*9,math.pi)) 
    cam=Cam((0,.80-.10*push,.98-.16*push),kv(t,[(218.6,(0,1.75,-2.4)),(219.6,(0,1.0,-1.3)),(220.5,(0,.33,-.12)),(226,(0,.37,-.10))]),lerp(44,37,dn),focus=lerp(3.2,float(np.linalg.norm(np.array([0,.80-.10*push,.98-.16*push])-np.array([0,.17,-.06]))),dn),ap=.032)
    L=.46+.34*sm(TLN-.15,TLN+.35,t)+.45*hit+.10*g; kL=(1-fd); e=Env(keydir=nrm((-.3,.8,-.4)),keycol=(.13,.13,.24),sky=(.030,.034,.075),gnd=(.018,.015,.028),rimcol=(.55,.36,.26),rimp=2.6,shc=(0,.1,-.05),shr=.9,skyA=cosmos2(),skygain=1.,fogd=0.,ao=True,aoc=(0,.1,0),aor=.8); s=Shot(cam,e,exposure=1.12*(1-.0*fd),bloom=.52+.08*hit,vig=.52,fade=fd,fadecol=(.003,.003,.008))
    tr=gtree(); M=T(0,-14.5,-17)@RY(.4+t*.012)@S(4.7); q=tr.gp@M[:3,:3].T+M[:3,3]; gl=.22+.62*tr.gr; fadeT=1-.30*sm(220.5,222,t)+.45*hitd(t,222.22,.9); s.parts.append(parts(q,np.outer(gl*fadeT*(.8+.2*np.sin(t*2+tr.gr*60)),(2.2,1.28,.46)),.07+.07*tr.gr)); s.draw(tr.mesh,M,gmat(WOOD,tint='#5a4a5a',rim=.5)); s.parts.append(stars(t,700,2,400.,eye=cam.eye,lo=-1.,a=.8))
    import hands as HD
    for q_ in memo('hands2',HD.pair)[:2]: s.draw(q_,T(0,hy+HDY,HDZ),mat(wrap=.50,rim=.30,spec=.16,gloss=22,namp=.05,nscale=42,nbump=.02))
    P_=np.array([0,.024+hy,-.06]); lp=p if u<1 else P_+np.array([0,.121+.012*math.sin(t*2.2)+.215*g,0]); orb(s,lp,(.36+.16*hit+.03*pulse(t,.4,2))*1.0,.0125,.0022,2.2,lit=0.); e.light(lp+np.array([0,.035,.0]),np.array([1.,.64,.30])*.085*L*2.0*(1+.45*g),.06,.0012,2.4)
    if u<1: n=46; uu=np.clip(u-np.arange(n)*.010,0,1); Q=np.array([pth(v) for v in uu]); k=np.exp(-np.arange(n)*.075)*(uu>0); jr=memo('trl',lambda:rnd(221).normal(0,1,(n,3))); s.parts.append(parts(Q+jr*.012*np.arange(n)[:,None]**.6*.5,np.outer(k,(1.8,1.0,.36)),.010)); c_=np.outer(k,(3.0,1.7,.6)); s.lines.append(np.c_[Q[:-1],Q[1:],c_[:-1],c_[1:],np.full(n-1,.006),np.full(n-1,1.)][k[1:]>0].astype(f4))
    if t>=TLN: n=70; r=memo('lnd',lambda:rnd(222).uniform(0,1,(n,4))); b=t-TLN; th=r[:,0]*TAU; v=.10+.25*r[:,1]; s.parts.append(parts(P_+np.c_[np.cos(th)*v*eout(b/1.5),.05+.34*r[:,2]*eout(b/2.)+.02*np.sin(t*3+r[:,3]*9),np.sin(th)*v*eout(b/1.5)],np.outer(np.clip(1.6-b*.8,0,1)*(.3+r[:,3]),(3.,1.8,.65)),.0055))
    sd=eback(lin(TLN-.05,TLN+.30,t),1.2)
    if sd>.02: s.draw(memo('seedm',lambda:sphere(1,36,24,'#c98a4a')),T(P_+np.array([0,.004,0]))@RZ(.10)@S(.034*sd,.021*sd,.026*sd),mat(wrap=.5,rim=.5,spec=.3,gloss=24,em=.10+.25*hit,flags=NOSH,namp=.10,nscale=60))
    if g>0: sprout(s,.15+.85*g,t,T(P_+np.array([0,.010,0]))@RY(math.pi/2-.2)@S(.60),em=.05,fl=NOSH,lv=((.98,.2,1.),(.98,.2+math.pi,1.),(.60,.2-.62,.62),(.56,.2+math.pi-.62,.56)))
    if t>222.2: n=220; th=np.arange(n)/n*TAU; b=t-222.22; R_=.05+.19*eout(b/1.5,2); s.parts.append(parts(P_+np.c_[np.cos(th)*R_,0*th+.06,np.sin(th)*R_],np.array([3.0,1.75,.65])*sm(0,.12,b)*max(0,1-b/.62)**1.3*.5,.008+.003*b)); n=160; r=memo('fin',lambda:rnd(223).uniform(0,1,(n,4))); yy=.05+1.1*r[:,1]*eout(b/3.2); th=r[:,0]*TAU+b*.5; rr=.05+.55*r[:,2]*eout(b/2.6); s.parts.append(parts(P_+np.c_[np.cos(th)*rr,yy,np.sin(th)*rr],np.outer(np.clip(1.25-b/3.2,0,1)*(.3+r[:,3]),(2.8,1.65,.6)),.0055))
    s.ly=lambda L_,t:(L_.line(63,t,960,150,84,out=224.2,shade=1.9),L_.line(64,t,960,258,92,out=224.5,shade=1.6)); return s
