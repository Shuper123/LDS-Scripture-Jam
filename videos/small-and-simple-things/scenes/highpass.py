"""The eastern pass, at the edge of the map: the river comes down here to the lake, the road climbs out over the mountains, and behind it the sun rises.

Stage coordinates: -z is east on the map, the water of the river lies at y=0. The crest of the pass is at z=TOP. Nothing in here moves except the
falling water; the lanterns that drift through belong to the shot (s13 in sc_e.py), which flies along path(z)."""
from film import *
from world import _renorm
import town as TN, village as VG, landmarks as LM
from village import MATS,put,rows,many
from scipy.spatial import cKDTree
Z0,SPEED=20.,26.5                                  # where the flight starts, and how fast it goes
TOP=Z0-SPEED*(bar(73)-128.95)                      # it reaches the crest on the downbeat
FALL=(-13.5,TOP+27.)                               # where the waterfall lands
HUT=(-52.,13.5)                                    # the hut across the river: z, and how far from the water
PLACE=lambda: TN.Place(372.,204.,-math.pi/2,TN.WATER)
def _s(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def path_x(z): return 9*np.sin(z*.030+.3)*np.clip((z-TOP-4)/40,0,1)
def path_y(z): return 9+6*np.clip((Z0-z)/100,0,1)+20*np.exp(-np.clip(z-TOP-1,0,999)**2/560.)*(z>=TOP+1)+20*(z<TOP+1)
def riv(z): """x of the middle of the river"""; k=_s(TOP+84,TOP+36,z); return (path_x(z)-2.4+1.5*np.sin(z*.085+1))*(1-k)+FALL[0]*k
def _road():
    """the road out of the valley: along the river, then up to the crest in hairpins -> points (x,y,z)"""
    z=np.arange(66.,TOP+50,-2.); v=np.c_[riv(z)+8.6+1.0*np.sin(z*.061),1.15+0*z,z]; e=v[-1]
    up=np.array([(6,1.5,TOP+44),(15,3.0,TOP+38),(25,5.6,TOP+33),(28.2,7.0,TOP+30.2),(25,8.4,TOP+27.8),(13,11.6,TOP+23.4),(3.6,14.2,TOP+19.6),(1.0,15.2,TOP+17.),(3.8,16.3,TOP+14.6),(14,19.2,TOP+10.6),(21.6,21.4,TOP+7.4),(23.4,22.4,TOP+5.),(20.6,23.4,TOP+2.8),(12,25.6,TOP-1.4),(6.5,27.2,TOP-5.6),(5.6,27.6,TOP-9.5),(8,25,TOP-19)],float)
    P=np.concatenate([v[:-3],up]); return TN._smooth(P,700)
def road(): return memo('pass_road',_road)
def _base(x,z):
    """the valley before road, water and hut are cut into it"""
    n1=fbm(x*.021+3,z*.021,0*x,4); n2=fbm(x*.07+9,z*.07,0*x,4); n3=fbm(x*.26,z*.26+4,0*x,3); rg=1-np.abs(2*fbm(x*.016+20,z*.016,0*x,4)-1)
    a=np.abs(x-riv(z)*(1-_s(TOP+60,TOP+20,z))-2.5)-11.5-6*_s(TOP+60,TOP+20,z); a=a+15*(n1-.5)+4*(n2-.5); w=np.maximum(a,0)
    wall=58*(1-np.exp(-(w/30)**1.25))*(.62+.62*rg)+np.maximum(a-46,0)*.55*rg
    end=28*_s(TOP+46,TOP-7,z)*(1+.10*(n1-.5)); cl=_s(-27,-20,x)*_s(-3.,-8.5,x+1.5*(n2-.5)); e=20.5*_s(FALL[1]+1.6,FALL[1]-2.2,z+2.2*(n2-.5))+7*_s(TOP+18,TOP-6,z); end=end*(1-cl)+e*cl   # the crest, with the cliff of the waterfall on its left
    h=np.maximum(1.1+.9*(n2-.5),0)+np.maximum(wall,end)+.35*np.minimum(wall,end)*_s(TOP+70,TOP+10,z)
    S_=5.6; q=(h+.05*x+.03*z)/S_+.55*(n2-.5); f=q-np.floor(q); g=(np.floor(q)+.22*f+.78*_s(.46,.86,f)-.55*(n2-.5))*S_-.05*x-.03*z; k=_s(3,9,h)*(.80-.45*cl); h=h*(1-k)+g*k+1.5*(n3-.5)*_s(2,8,h)
    return h-62*_s(TOP-12,TOP-56,z)*(1-.55*_s(34,80,np.abs(x)))
def height(x,z,full=False):
    x,z=np.broadcast_arrays(np.asarray(x,float),np.asarray(z,float)); h=_base(x,z); hz,hd=HUT; hx=riv(hz)-hd; k=_s(9.,5.,np.hypot(x-hx,(z-hz)*.9)); h=h*(1-k)+1.15*k
    R=road(); t=memo('pass_roadT',lambda:cKDTree(R[:,[0,2]])); d,i=t.query(np.c_[x.ravel(),z.ravel()],k=1); d=d.reshape(x.shape); y=R[i,1].reshape(x.shape); k=_s(5.2,1.35,d); h=h*(1-k)+y*k
    r=np.abs(x-riv(z)); v=_s(FALL[1]-1.2,FALL[1]+2.5,z); wd=2.9+.5*np.sin(z*.21)+3.0*np.exp(-((z-FALL[1]-4)/6.)**2); b=_s(wd+1.7,wd-.6,r)*v; h=h*(1-b)-1.1*b
    t_=_s(2.4,1.2,np.abs(x-FALL[0]))*(1-v)*_s(TOP-16,TOP-2,z); h=h-.75*t_                                                # the bed of the stream above the waterfall
    return (h,d,r) if full else h
def h1(x,z): return float(height(np.array([x]),np.array([z]))[0])
def _land():
    """-> dict(meadow, rock, snow): the ground in three meshes, one for each surface pattern"""
    u=np.linspace(-1,1,330); X=u*46*(1+2.4*np.abs(u)**5); Z=np.linspace(62,TOP-58,470); X,Z=np.meshgrid(X,Z,indexing='ij'); Y,d,r=height(X,Z,True); m=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,1,0)),grid_faces(*X.shape)); _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,4:5]+1e-9)
    ny=m.V[:,4].reshape(X.shape); n=fbm(X*.09,Z*.09,0*X,4); n2=fbm(X*.35+3,Z*.35,Y*.3,3); by=(Y+.05*X+.03*Z)/5.6; lay=.5+.5*np.sin(np.floor(by*2+.8*(n-.5))*2.4+1.1)
    rock=(hexc('#8b8a9e')*(1-lay[...,None])+hexc('#b09c92')*lay[...,None])*(.46+.90*n2[...,None]); gr=(hexc('#2f6e52')*(1-n[...,None])+hexc('#6f9e5c')*n[...,None])*(.62+.62*n2[...,None]); sn=np.array([.80,.87,1.02])*(.90+.16*n2[...,None]); lane=hexc('#b39a80')*(.62+.55*n2[...,None])
    kr=np.clip((.80-ny+.14*(n-.5))*5.5,0,1); ks=np.clip((Y-19.5-15*(n-.5))/3.5,0,1)*np.clip((ny-.62)*6,0,1); kl=_s(1.45,1.0,d+.5*(n2-.5)); pb=_s(1.3,.2,np.abs(Y-.25))*(ny>.5)*(r<9)
    c=gr*(1-kr[...,None])+rock*kr[...,None]; c=c*(1-ks[...,None])+sn*ks[...,None]; c=c*(1-.7*pb[...,None])+hexc('#a89c92')*(.55+.6*n2[...,None])*.7*pb[...,None]; c=c*(1-kl[...,None])+lane*kl[...,None]; m.V[:,6:9]=c.reshape(-1,3)
    f=m.F; kf=kr.reshape(-1)[f].mean(1); sf=(ks*(1-kl)).reshape(-1)[f].mean(1); s=sf>.5; q=(kf>.5)&~s; return dict(meadow=Mesh(m.V,f[~s&~q]),rock=Mesh(m.V,f[q]),snow=Mesh(m.V,f[s]))
def _trees():
    """firs and a few round trees wherever there is soil: [(kind, level of detail, variant, rows)]"""
    r=rnd(152); n=26000; x=np.r_[r.uniform(-42,42,n*2//3),r.uniform(-105,105,n//3)]; z=r.uniform(TOP-6,58,len(x)); y,d,w=height(x,z,True); e=.7; sl=np.hypot(height(x+e,z)-height(x-e,z),height(x,z+e)-height(x,z-e))/(2*e); g=fbm(x*.045+5,z*.045,0*x,3)
    hz,hd=HUT; hx=riv(hz)-hd; sc=r.uniform(.62,1.25,len(x))*np.clip(1.12-y/70,.5,1.1); px=np.abs(x-path_x(z)); clear=path_y(z)-(y+6.6*sc); wl=np.abs(z-FALL[1])<9
    ok=(sl<.95)&(d>2.3)&(w>5.0)&(y<31)&(y>.35)&(np.hypot(x-hx,z-hz)>7.5)&((clear>2.6)|(px>5.2))&(r.rand(len(x))<np.clip((g-.34)*4.5,.10,1)*np.clip(1.35-y/30,.12,1))&~((np.abs(z-hz)<7)&(w<9))&~(wl&(np.abs(x-FALL[0])<8)); i=np.where(ok)[0]
    t=cKDTree(np.c_[x[i],z[i]]); keep=np.ones(len(i),bool)
    for a,b in t.query_pairs(1.75): keep[max(a,b)]&=not keep[min(a,b)]
    i=i[keep]; O=[]; kind=np.where(y[i]>17+6*r.rand(len(i)),2,np.where((y[i]<5)&(r.rand(len(i))<.20),1,0)); lod=np.where((px[i]<17)&(y[i]<24),0,1); v=r.randint(0,6,len(i)); tn=np.array([1,1,1.])*r.uniform(.80,1.14,(len(i),1))*(1+r.normal(0,.05,(len(i),3)))
    for k,nm in enumerate(('pine','green','pinesnow')):
        for l in (0,1):
            M=TN.treemodels()[nm][l]; c=len(M)
            for j in range(c):
                q=(kind==k)&(lod==l)&(v%c==j); a=i[q]
                if len(a): O.append((nm,l,j,insts(np.c_[x[a],y[a]-.12,z[a]],sc[a]*(.62 if nm=='green' else 1.),v[q]*1.7+x[a],tn[q])))
    return O
def _stones():
    """boulders and pebbles in and beside the water, and at the feet of the walls"""
    r=rnd(153); n=1500; z=r.uniform(TOP+22,58,n); sd=r.choice([-1,1],n); a=np.r_[2.6+2.2*r.rand(n//2)**1.3,8+16*r.rand(n-n//2)]; x=riv(z)+sd*a; y,d,_=height(x,z,True); s=np.where(np.arange(n)<n//2,r.uniform(.16,.75,n)*r.rand(n)**.5,r.uniform(.2,1.25,n)*r.rand(n)**.8); e=.5; sl=np.hypot(height(x+e,z)-height(x-e,z),height(x,z+e)-height(x,z-e))/(2*e); k=(d>1.7+s)&(s>.12)&(sl<.55)&(y<5); I=[]
    for j in range(4): q=k&(r.randint(0,4,n)==j); g=r.uniform(.62,1.08,(q.sum(),1)); I.append(insts(np.c_[x,y-.10*s,z][q],s[q],r.uniform(0,TAU,q.sum()),np.array([.66,.62,.70])*g,sy=s[q]*r.uniform(.55,.9,q.sum())))
    return I
def lamps():
    """the lamps along the road, on the side away from the water -> their feet"""
    def mk():
        R=road(); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(R,axis=0),axis=1))]; o=[]
        for u in np.arange(14,L[-1]-16,23.): p=np.array([np.interp(u,L,R[:,k]) for k in range(3)]); q=np.array([np.interp(u+.5,L,R[:,k]) for k in range(3)]); d=nrm((q-p)*[1,0,1]); o.append(p+np.array([-d[2],0,d[0]])*1.75)
        o=np.array(o); o[:,1]=height(o[:,0],o[:,2]); return o
    return memo('pass_lamps',mk)
def _dome(X,Z,sp,r0,seed,k):
    """a field of soft half balls: spacing sp, radius about r0"""
    r=rnd(seed); a=np.arange(X.min()-2*sp,X.max()+2*sp,sp); b=np.arange(Z.min()-2*sp,Z.max()+2*sp,sp*.87); A,B=np.meshgrid(a,b,indexing='ij'); A=A+(np.arange(len(b))%2)*sp*.5; c=np.c_[A.ravel(),B.ravel()]+r.uniform(-.36*sp,.36*sp,(A.size,2)); R=r0*r.uniform(.62,1.22,len(c)); d,i=cKDTree(c).query(np.c_[X.ravel(),Z.ravel()],k=6); q=np.sqrt(np.clip(R[i]**2-d*d,0,None)); return (k*np.log(np.exp(np.clip(q/k,0,60)).sum(1))-k*math.log(6)).reshape(X.shape)
def _clouds():
    """the sea of clouds behind the pass: heaps on heaps, finest where the camera comes over the crest"""
    nx,nz=520,460; v=np.linspace(0,1,nz); D=2+66*v+520*v**2.6; u=np.linspace(-1,1,nx); U,D=np.meshgrid(u,D,indexing='ij'); X=U*(78+1.10*D); Z=TOP-12-D
    n=fbm(X*.03,Z*.03,0*X,4)-.5; wx=X+9*n; wz=Z+9*(fbm(X*.03+30,Z*.03,0*X,4)-.5); lo=fbm(X*.0085+2,Z*.0085,0*X,3)-.5; H=-31+20*lo+.62*_dome(wx,wz,31,23,1,3.)+.60*_dome(wx,wz,12.5,9.4,2,1.2); fine=np.clip(1.5-D/190,0,1); H=H+fine*(.62*_dome(wx,wz,5.2,3.9,3,.45)+.8*(fbm(X*.5,Z*.5,0*X,3)-.5))
    m=Mesh(vtx(np.stack([X,H,Z],-1).reshape(-1,3),(0,1,0)),grid_faces(nx,nz)); _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,4:5]+1e-9); q=np.clip((H+31-20*lo-6)/24,0,1); c=hexc('#8f78b0')*(1-q[...,None])**1.4+np.array([1.,.93,.91])*(1-(1-q[...,None])**1.4); m.V[:,6:9]=(c*(.90+.2*(fbm(X*.12,Z*.12,0*X,3)[...,None]-.5))).reshape(-1,3); fn=m.F; p=m.V[:,:3]; g=np.cross(p[fn[:,1]]-p[fn[:,0]],p[fn[:,2]]-p[fn[:,0]]); m.F=fn if (g[:,1]>0).mean()>.5 else fn[:,::-1].copy(); return m
PEAKS=((-118,-118,94,92,1),(-196,-236,128,118,2),(150,-150,104,100,3),(236,-300,138,130,4),(-92,-330,92,88,5),(108,-392,88,92,6),(-320,-430,170,150,7),(360,-470,176,156,8),(28,-560,74,96,9))   # x, distance behind the crest, height above the clouds' floor, radius, seed
def _peaks():
    """snowy heads that stand like islands in the clouds: each a few sharp ridges running out from a summit, worn by gullies"""
    O=[]
    for x0,z0,hh,R,sd in PEAKS:
        r=rnd(900+sd); na,nr=190,80; a=np.linspace(0,TAU,na); u=np.linspace(0,1,nr)**1.10; A,U=np.meshgrid(a,u,indexing='ij'); X,Z=np.cos(A)*U*R,np.sin(A)*U*R; w=.16*(fbm(X*.018+sd,Z*.018,0*X,3)-.5)*R; X2,Z2=X+w,Z-w; A2=np.arctan2(Z2,X2)+.55*U*np.sin(U*4+sd); k=r.randint(3,5); ph=np.sort(r.uniform(0,TAU,k)+np.arange(k)*TAU/k*.6); sp=np.min([np.abs((A2-p+math.pi)%TAU-math.pi) for p in ph],axis=0); rid=np.exp(-sp/.42)
        sx,sz=r.uniform(-.22,.22,2)*R; q2=np.hypot(X2-sx,Z2-sz)/R; h2=np.clip(1-q2/.72,0,1)**1.05*.80; h1_=np.clip(1-U,0,1)**1.08*(.62+.38*rid*np.clip(U*4,0,1)+.38*(1-np.clip(U*4,0,1))); n=1-np.abs(2*fbm(X2*.030+sd*3,Z2*.030,0*X,5)-1); n2=1-np.abs(2*fbm(X*.085+sd,Z*.085,0*X,4)-1); H=hh*(np.maximum(h1_,h2)+(.20*(n-.55)+.07*(n2-.5))*np.sin(np.clip(U*1.05+.06,0,1)*math.pi)**.6)
        P=np.stack([X+x0,H-34,Z+TOP+z0],-1); m=Mesh(vtx(P.reshape(-1,3),(0,1,0)),grid_faces(na,nr)[:,::-1]); _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,4:5]+1e-9); q=m.V[:,:3]; f=m.F; g=np.cross(q[f[:,1]]-q[f[:,0]],q[f[:,2]]-q[f[:,0]]); m.F=f if (g[:,1]>0).mean()>.5 else f[:,::-1].copy()
        ny=m.V[:,4].reshape(H.shape); f_=fbm(X*.06,Z*.06,H*.04,4); rk=hexc('#8a849c')*(.36+.80*f_[...,None]); k=np.clip((H-hh*.26-26*(f_-.5))/12,0,1)*np.clip((ny-.52+.40*(f_-.5))*6.5,0,1); m.V[:,6:9]=(rk*(1-k[...,None])+np.array([.82,.87,1.0])*k[...,None]).reshape(-1,3); O.append(m)
    return merge(O)
def sky_before(P):
    """the hour before sunrise: rose and peach low in the east, stars still above"""
    return TN._sky('sky_before',P,lambda d: grad(d,[(-.3,'#2a2a5a',.5),(0,'#f79c84',.74),(.06,'#e67c96',.60),(.18,'#8f5cab',.46),(.42,'#3a4a98',.42),(1,'#141f5a',.46)])+cosdir(d,(1,.04,.12))**7*hexc('#ffc08a')*.42+np.clip(fbm(d[:,0]*2.2,d[:,1]*9,d[:,2]*2.2,5)-.50,0,1)[:,None]*hexc('#ff9a9a')*1.0)
def sky_sunrise(P):
    """the sun has just come over the edge of the world: gold round it, rose above, long cloud banks to both sides"""
    def f(d):
        c=grad(d,[(-.3,'#a06a80',.5),(0,'#ffc27e',.95),(.05,'#ffb074',.86),(.16,'#f08c94',.66),(.36,'#a884cc',.55),(.7,'#5a72c4',.52),(1,'#3560b8',.50)])+cosdir(d,(1,.10,.12))**14*hexc('#ffdf90')*.75; az=np.arctan2(d[:,2],d[:,0])-.12; n=fbm(az*3.2,d[:,1]*26,0*az,5); b=np.clip((n-.50)*5,0,1)*np.exp(-((d[:,1]-.16)/.085)**2)*np.clip(np.abs(az)/.30-.35,0,1); c=c*(1-.75*b[:,None])+(hexc('#ffd0a0')*1.02*np.clip(1.2-d[:,1:2]*3.2,0,1)+hexc('#c890b0')*.5*np.clip(d[:,1:2]*3.2-.2,0,1))*.75*b[:,None]
        return TN.over(c,TN.cumulus(d,12,16,.10,.60,1.0,(1,.22,.12),(1.42,.92,.70),(.50,.36,.56),(1.3,.8,.4),avoid=(math.pi/2-.12,.55)))
    return TN._sky('sky_sunrise',P,f)
def draw(s,P,t,night=1.,far=0.):
    """the pass and all that stands in it. night 0..1: lamps and windows; far 0..1: how far the camera is over the crest (nothing of the valley is drawn once it is behind us)"""
    nt=np.array([1,1,1.])*(1-night)+np.array([.60,.68,.88])*night; tn=tuple(nt); L=memo('pass_land',_land); I0=inst(np.eye(4)); ys,yc=math.sin(P.yaw),math.cos(P.yaw)
    s.draw(L['meadow'],I0,mat(flags=VG.MEADOW,namp=.85,nbump=.55,rim=.10,wrap=.35,tint=tn),static=True); s.draw(L['rock'],I0,gmat(MATS['rock'],tint=tn,nbump=1.1),static=True); s.draw(L['snow'],I0,mat(namp=.10,nscale=5,nbump=.10,rim=.22,wrap=.5,tint=tn),static=True)
    if far<1:
        gm=[(TN.treemodels()[nm][l][j],I) for nm,l,j,I in memo('pass_trees',_trees)]
        for m,I in gm: put(s,m,I,0.,True,tint={k:nt for k in m})
        for j,I in enumerate(memo('pass_stones',_stones)): s.draw(VG.pebs()[j],I,mat(namp=.45,nscale=3.5,nbump=.18,rim=.2,wrap=.25,tint=tn),static=True)
        sp=TN.specials(); bz=-45.; put(s,sp['bridge'],inst(T(float(riv(bz)),.95,bz)@S(1.02,.92,.80)),.2)
        hz,hd=HUT; hx=float(riv(hz))-hd; hut=TN.houses3()['c2'][0]; put(s,hut,inst(T(hx,1.12,hz)@RY(math.pi/2-.12)),.30*night+.03,True,tint=dict(wall=col('#f0dcc0'),roof=col('#6f8a8f')*nt))
        put(s,sp['sign'],inst(T(4.1,h1(4.1,TOP-6.),TOP-6.)@RY(.5)@S(1.15)),0.)
        lp,fh=sp['lamp']; Q=lamps(); put(s,lp,memo('pass_lampI',lambda:rows([T(*p) for p in Q])),lerp(.05,.55,night)); q=Q+[0,fh,0]; d=np.linalg.norm(q-s.cam.eye,axis=1); fd=night*nearfade(q,s.cam.eye,.8,3.)[:,0]; s.parts.append(parts(q,np.outer(fd,(1.5,.80,.27)),.34+.0025*d)); s.parts.append(parts(q,np.outer(fd,(.20,.105,.036)),1.7+.004*d))
        fall(s,t,night)
def _sheet():
    x0,z0=FALL; top=h1(x0,z0-3.4); u=np.linspace(0,1,26); v=np.linspace(-1,1,15); U,V=np.meshgrid(u,v,indexing='ij'); n=fbm(V*5+7,U*.5,0*U,3); X=x0+V*1.55*(1+.35*U)+.10*np.sin(U*7+V*3); Y=top*(1-U**1.55)+.03; Z=z0-2.6+2.55*U**.6-.10*np.abs(V)+.14*n; m=Mesh(vtx(np.stack([X,Y,Z],-1).reshape(-1,3),(0,0,1)),grid_faces(26,15)); _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,5:6]+1e-9); m.V[:,6:9]=(np.array([.52,.63,.86])*(.55+.9*n[...,None])).reshape(-1,3); return m
def fall(s,t,night=1.):
    """the waterfall: a thin sheet, long drops that slide down over it, foam where they land and spray above"""
    x0,z0=FALL; tn=tuple(np.array([.80,.86,1.0])*night+np.array([1,1,1.])*(1-night)); s.draw(memo('pass_sheet',_sheet),I4,mat(flags=TWO|NOSH,wrap=.8,rim=.3,trans=.4,em=.012,tint=tn),static=True)
    n=1500; ox,ph,v,ln,sh=memo('pass_fall',lambda:(lambda r:(np.clip(r.normal(0,.66,n),-1.5,1.5),r.rand(n),r.uniform(.8,1.25,n),r.uniform(.6,1.4,n),r.rand(n)))(rnd(154))); top=memo('pass_lip',lambda:h1(x0,z0-3.4)); u=(ph+t*.62*v)%1.; y=top*(1-u**1.55)+.05; z=z0-2.52+2.75*u**.6; x=x0+ox*(1+.35*u); ends=np.clip(u*12,0,1)*np.clip((1-u)*14,0,1)
    s.draw(memo('pass_drop',lambda:sphere(1,7,6)),insts(np.c_[x,y,z],np.maximum((.09+.10*sh)*ends,1e-5),0.,np.outer(.55+.75*sh,(.80,.90,1.05)),sy=np.maximum(ln*(.45+1.5*u)*ends,1e-5)),mat(wrap=.8,rim=.5,flags=NOSH,em=.02,tint=tn))
    q=memo('pass_spray',lambda:(lambda r:(r.uniform(-2.8,2.8,120),r.rand(120),r.uniform(-1.,3.4,120),r.rand(120)))(rnd(155))); a=(q[1]+t*.35)%1.; s.parts.append(parts(np.c_[x0+q[0]*(1+.5*a),.2+2.8*a*(.4+q[3]),z0+q[2]],np.outer(np.sin(math.pi*a)*(.35+.3*q[3]),(.13,.14,.20)),.55+.80*a))
