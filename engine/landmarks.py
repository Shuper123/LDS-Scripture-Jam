"""the places everybody knows: the old tower, the white meeting house, the windmill, the stone bridge, the fountain, the dock and its boats, the mountains.
Builders return {material name: Mesh} like village.py and are drawn with its put()."""
from village import *
from village import _LOD,_rb,_renorm
MATS['block']=mat(namp=.42,nscale=4.,nbump=.20,rim=.28,wrap=.22); MATS['rock']=mat(flags=STRATA,namp=.75,nbump=.55,nscale=1.,rim=.16,wrap=.30,fogk=1.); MATS['water']=mat(tint='#4f9fc0',spec=.9,gloss=60,rim=.5,wrap=.5,namp=.25,nscale=5,nbump=.25,trans=.3); MATS['sail']=mat(flags=WEAVE|TWO,namp=.5,nscale=3,nbump=.4,wrap=.5,rim=.25,trans=.5); MATS['wool']=mat(namp=.35,nscale=14,nbump=.35,wrap=.5,rim=.4)
def ringblocks(r,y0,h,c,seed=0,course=.46,bl=.74,dep=.20,var=.09,arc=None):
    """a round wall of cut stones. arc: (a0,a1) leaves an opening"""
    q=rnd(seed); n=max(int(round(h/course)),1); hh=h/n; P=[lathe([(r-.05,y0+.01),(r-.05,y0+h-.01)],48,col(c)*.34)]
    for j in range(n):
        k=max(int(round(TAU*r/bl)),6); a0=(j%2)*.5/k*TAU+q.uniform(-.03,.03); w=2*math.pi*r/k
        for i in range(k):
            a=a0+i/k*TAU
            if arc and arc[0]<((a+math.pi)%TAU-math.pi)<arc[1]: continue
            P.append(_rb(w-.028,hh-.026,dep,.035,jit(c,q,var),n=1).xf(RY(a)@T(0,y0+(j+.5)*hh,r-dep*.42+q.uniform(-.012,.016))@RZ(q.normal(0,.004))))
    return merge(P)
def ringmould(r,y,h,out,c,seg=48): return lathe([(r-.10,y),(r+out*.55,y),(r+out,y+h*.35),(r+out,y+h*.65),(r+out*.55,y+h),(r-.10,y+h)],seg,c)
def oldtower(c='#a9a0b2'):
    """the proud old tower on the hill, in drums that can break: [(parts, foot, height, radius)]"""
    L=[]; y=0.
    for i,(r,h,k) in enumerate([(2.6,.70,'step'),(2.25,.50,'step'),(1.55,1.9,'shaft'),(1.50,1.9,'shaft'),(1.45,1.9,'shaft'),(1.40,1.8,'shaft'),(1.9,.75,'top')]):
        K=Kit()
        if k=='step': K.add('block',ringblocks(r,0,h,c,i,.36,.80),lathe([(0,h-.02),(r-.10,h-.02),(r-.10,h-.05)][::-1],48,col(c)*.92),ringmould(r-.02,h-.09,.09,.06,col(c)*1.08))
        elif k=='shaft':
            K.add('block',ringblocks(r,.14,h-.28,c,i,.40,.66),ringmould(r-.02,0,.15,.11,col(c)*1.10),ringmould(r-.02,h-.15,.15,.11,col(c)*1.10),lathe([(0,.02),(r,.02)],24,col(c)*.4),lathe([(r,h-.02),(0,h-.02)],24,col(c)*.4))
            a=.9*i+.3; M=RY(a)@T(0,h*.55,r+.005); K.add('wood',extrude([np.r_[[(-.13,-.42),(.13,-.42)],[(.13*math.cos(q),.30+.15*math.sin(q)) for q in np.linspace(0,math.pi,8)]]],.05,'#241c34','#241c34').xf(M)); K.add('block',*[_rb(.13,.24,.12,.02,jit(col(c)*1.15,rnd(i*9+j),.06),n=1).xf(M@T(s*.20,-.32+.25*j,.0)) for j in range(3) for s in (-1,1)],_rb(.56,.12,.16,.02,col(c)*1.15,n=1).xf(M@T(0,-.48,.02)),_rb(.56,.13,.13,.02,col(c)*1.15,n=1).xf(M@T(0,.50,.0)))
        else:
            K.add('block',lathe([(1.35,0),(1.45,.10),(1.75,.26),(1.95,.30),(1.97,.40),(1.90,.42),(0,.42)],48,col(c)*1.05),*[_rb(.40,.40,.24,.03,jit(col(c)*1.06,rnd(70+j),.06),n=1).xf(RY(j/18*TAU)@T(0,.60,1.78)) for j in range(18)],*[_rb(.17,.28,.26,.03,col(c)*.96,n=1).xf(RY(j/24*TAU)@T(0,.16,1.52)) for j in range(24)])
        L.append((K.done(),y,h,r)); y+=h+.01
    K=Kit(); K.add('block',ringblocks(1.18,0,.62,c,31,.31,.5,arc=None),ringmould(1.16,.60,.12,.14,col(c)*1.1)); K.add('roof',lathe([(1.36,.70),(1.36,.76),(1.30,.98),(1.10,1.30),(.78,1.62),(.36,1.86),(.13,2.02),(.10,2.30),(.05,2.34)],40,'#5a7f86'),*[tube([(1.38*math.cos(q)*f+0,g,1.38*math.sin(q)*f) for f,g in ((1.,.76),(.955,.99),(.81,1.32),(.575,1.64),(.27,1.88),(.10,2.04))],.030,5,'#7aa09f') for q in np.arange(14)/14*TAU]); K.add('iron',sphere(.17,18,12,'#e8b850').xf(T(0,2.48,0)),cyl(.02,.02,.5,6,'#e8b850').xf(T(0,2.6,0))); L.append((K.done(),y,2.9,1.3)); return L
def archwin(K,M,w,h,trim='#ffffff',seed=0):
    """a tall window with a round top, lit from inside. M: middle of its sill"""
    a=np.linspace(0,math.pi,12); R=w/2; o=np.r_[[(-R,0),(R,0)],np.c_[np.cos(a)*R,h-R+np.sin(a)*R]]; g=extrude([o],.02,(1,1,1)); y=g.V[:,1:2]/h; g.V[:,6:9]=hexc('#e8862e')*(.5+.2*y)+hexc('#ffd88a')*np.exp(-((y-.55)/.4)**2)*.6; g.V[:,9]=1.; K.add('glass',g.xf(M@T(0,0,.060)))
    big=np.r_[[(-R-.09,-.02),(R+.09,-.02)],np.c_[np.cos(a)*(R+.09),h-R+np.sin(a)*(R+.09)]]; K.add('wood',extrude([big,o],.13,trim,trim).xf(M@T(0,0,.060)),*[rbox(.035,h-.02,.05,.01,trim,True,n=1).xf(M@T(x,0,.080)) for x in (-w/6,w/6)],*[rbox(w,.035,.05,.01,trim,n=1).xf(M@T(0,h*f,.080)) for f in (.25,.5,.72)],rbox(w+.36,.09,.24,.02,trim,n=1).xf(M@T(0,-.05,.09)))
def siding(K,w,h,M,c,b=.235,gab=0.,skip=()):
    """clapboards on a wall w wide, its foot in the middle of M's origin, z outwards. gab: height of the gable above"""
    n=int(h/b+.3) if gab<=0 else int(math.ceil((h+gab)/b)); r=rnd(int(w*100))
    for j in range(n):
        y=j*b; ww=w if y+b*.5<h or gab<=0 else w*(1-(y+b*.5-h)/gab)
        if ww<.15: continue
        K.add('beam',box0(ww,b*.985,.035,jit(c,r,.018)).xf(M@T(0,y+b/2,.022)@RX(.085)))
def chapel(wall='#fbf7ee',roof='#6a7284',door_='#a8443a',steeple=True,w=7.2,d=12.,h=4.4,rh=4.0,lo=False,trim='#ffffff'):
    """the white meeting house: clapboards, tall lit windows, a steeple with a bell. Front +z"""
    K=Kit(); z=d/2; tr=trim; K.add('wall',box0(w,h,d,col(wall)*.92,True),extrude([np.array([(-w/2,h-.05),(w/2,h-.05),(0,h+rh)])],d,col(wall)*.92,wall)); siding(K,w,h,T(0,0,z),wall,gab=rh); siding(K,w,h,T(0,0,-z)@RY(math.pi),wall,gab=rh); [siding(K,d,h,T(s*w/2,0,0)@RY(s*math.pi/2),wall) for s in (-1,1)]
    roof2(K,w,d,rh,h,roof,7,.45,.10,.05,lo,tr,0.,.40,.34); K.add('stone',rbox(w+.22,.55,d+.22,.05,'#a29a98',True)); K.add('wood',*[rbox(.26,h,.26,.03,tr,True,n=1).xf(T(sx*w/2,0,sz*z)) for sx in (-1,1) for sz in (-1,1)])
    n=4 if d>9 else 2
    for s in (-1,1):
        for i in range(n): archwin(K,T(s*w/2,1.35,(i-(n-1)/2)*d*.225)@RY(s*math.pi/2),.95,min(2.35,h*.54),tr,i)
    if not steeple: archwin(K,T(-w*.30,1.3,z),.9,1.9,tr); archwin(K,T(w*.30,1.3,z),.9,1.9,tr); door(K,T(0,.35,z+.02),1.15,2.3,door_,'#ffffff',step=False); K.add('stone',rbox(2.4,.36,1.2,.04,'#a89c90',True,n=1).xf(T(0,0,z+.6)),rbox(3.0,.18,1.8,.04,'#9a8e84',True,n=1).xf(T(0,0,z+.9)))
    tw=2.7 if steeple else 1.5; tz=z+.75 if steeple else 0.; ty=h+rh*.50+1.2 if steeple else h+rh+.55; y0=0. if steeple else h+rh-.9
    K.add('wall',box0(tw,ty-y0,tw,col(wall)*.92,True).xf(T(0,y0,tz)))
    for a in range(4): siding(K,tw,ty-y0,T(0,y0,tz)@RY(a*math.pi/2)@T(0,0,tw/2),wall)
    K.add('wood',*[rbox(.20,ty-y0,.20,.02,tr,True,n=1).xf(T(sx*tw/2,y0,tz+sz*tw/2)) for sx in (-1,1) for sz in (-1,1)],rbox(tw+.42,.22,tw+.42,.04,tr,True,n=1).xf(T(0,ty,tz))); bh=1.5 if steeple else 1.05; bw=tw*.80
    K.add('wood',*[rbox(.22,bh,.22,.02,tr,True,n=1).xf(T(sx*(bw/2-.11),ty+.22,tz+sz*(bw/2-.11))) for sx in (-1,1) for sz in (-1,1)],rbox(bw+.40,.18,bw+.40,.04,tr,True,n=1).xf(T(0,ty+.22+bh,tz)),*[rbox(bw-.2,.10,.06,.01,tr,n=1).xf(T(0,ty+.62,tz)@RY(a*math.pi/2)@T(0,0,bw/2-.1)) for a in range(4)]); K.add('iron',lathe([(0,.02),(.30,.0),(.34,.03),(.25,.16),(.20,.36),(.12,.46),(0,.48)],20,'#d8a040').xf(T(0,ty+.62+(.15 if steeple else -.1),tz)@S(1.15 if steeple else .8)),sphere(.06,10,8,'#b07a28').xf(T(0,ty+.70,tz)))
    top=ty+.40+bh; sh=4.6 if steeple else 1.1; R=bw*.72; K.add('roof',lathe([(R*1.12,0),(R*1.0,.10),(R*.80,.40),(R*.30,sh*.62),(.03,sh)],8,cols=[col(roof)*.8,col(roof),col(roof)*1.05,col(roof)*1.1,col(roof)*1.1]).xf(T(0,top,tz)@RY(math.pi/8))); K.add('iron',sphere(.11,12,9,'#e8b850').xf(T(0,top+sh+.05,tz)),cyl(.022,.012,.7,6,'#e8b850').xf(T(0,top+sh,tz)))
    if steeple: M=T(0,.35,tz+tw/2+.02); door(K,M,1.35,2.5,door_,'#ffffff',step=False,lamp=True); K.add('stone',rbox(2.9,.36,1.2,.04,'#a89c90',True,n=1).xf(T(0,0,tz+tw/2+.6)),rbox(3.5,.18,1.8,.04,'#9a8e84',True,n=1).xf(T(0,0,tz+tw/2+.9))); archwin(K,T(0,h*.86,tz+tw/2),.85,1.55,tr)
    return K.done()
def windmill():
    """-> (tower, sails, where the sails turn). Front +z"""
    K=Kit(); n=8; pr=[(3.0,0),(2.95,1.8),(2.55,2.0),(1.75,8.2),(1.70,8.4)]
    K.add('block',ringblocks(2.75,0,1.9,'#a89c90',3,.40,.72),ringmould(2.75,1.86,.16,.12,'#b8aca0')); f=lathe([(2.62,1.9),(2.30,4.0),(1.98,6.2),(1.66,8.3)],8,'#f2ead8',smooth=True); P=f.V[:,:3]; 
    for i in range(8): # flat boarded sides
        a0,a1=[(i+k)/8*TAU+math.pi/8 for k in (0,1)]
        for j in range(20):
            u0,u1=j/20,(j+1)/20; y0,y1=[lerp(1.95,8.3,u) for u in (u0,u1)]; r0,r1=[lerp(2.75,1.72,u) for u in (u0,u1)]; o=.05; q=np.array([(math.cos(a0)*(r0+o),y0,math.sin(a0)*(r0+o)),(math.cos(a1)*(r0+o),y0,math.sin(a1)*(r0+o)),(math.cos(a1)*r1,y1+.03,math.sin(a1)*r1),(math.cos(a0)*r1,y1+.03,math.sin(a0)*r1)]); m=(a0+a1)/2; K.add('beam',Mesh(vtx(q,nrm((math.cos(m),.18,math.sin(m))),jit('#f0e6d2',rnd(i*20+j),.035)),[(0,2,1),(0,3,2)]))
    K.add('wood',lathe([(1.95,8.2),(2.05,8.3),(2.05,8.42),(1.9,8.5)],32,'#7a4a34')); K.add('roof',lathe([(1.98,8.45),(1.95,8.7),(1.70,9.4),(1.15,10.0),(.45,10.35),(0,10.42)],28,'#9a4a3a')); K.add('iron',sphere(.13,12,8,'#e8b850').xf(T(0,10.55,0)))
    door(K,T(0,0,2.80),1.0,1.95,'#3f6f86','#f3ead8',step=True,seed=5); [window(K,T(0,y,z)@RX(-.16),.62,.78,'#7a4a34',None,None,i) for i,(y,z) in enumerate(((4.0,2.28),(6.3,1.92)))]; ax=np.array([0,8.95,2.35]); K.add('wood',cyl(.16,.16,1.3,10,'#6a4634').xf(T(0,8.95,1.25)@RX(math.pi/2)))
    W=Kit(); W.add('wood',sphere(.30,14,10,'#6a4634').xf(S(1,1,.7)))
    for a in range(4):
        M=RZ(a*math.pi/2); W.add('wood',rbox(.15,5.4,.13,.02,'#7a5238',True,n=1).xf(M),*[rbox(1.15,.05,.05,.01,'#8a6244',n=1).xf(M@T(.42,1.0+.52*j,.03)) for j in range(9)],*[rbox(.05,4.25,.05,.01,'#8a6244',True,n=1).xf(M@T(x,.98,.03)) for x in (.98,.52)])
        g=np.linspace(0,1,8); q=np.array([(x,1.0+4.15*v,.07+.10*math.sin(v*math.pi)*(x>.3)) for x in (.10,.55,.98) for v in g]); W.add('sail',Mesh(vtx(q,(0,0,1),'#fff4dc'),grid_faces(3,8)).xf(M))
    return K.done(),W.done(),ax
def stonebridge(L=12.,w=4.4,rise=1.15,c='#a89c92'):
    """a humpbacked bridge along x, its road at y=0 at both ends"""
    K=Kit(); n=26; x=np.linspace(-L/2,L/2,n); y=rise*np.cos(x/L*math.pi)**1.5; R=2.5; a=np.linspace(math.pi,0,16); q=rnd(5)
    for s in (-1,1):
        o=np.r_[np.c_[x,y+.05][::-1],[(-L/2,-1.9),(-R,-1.9)],np.c_[np.cos(a)*R,-1.1+np.sin(a)*1.75],[(R,-1.9),(L/2,-1.9)]]; K.add('block',extrude([o],.34,c,c).xf(T(0,0,s*(w/2+.05)))); m=15; [K.add('block',_rb(.42,.36,.42,.04,jit(col(c)*1.12,q,.10),n=1).xf(T(math.cos(b)*(R+.16),-1.1+math.sin(b)*1.92,s*(w/2+.07))@RZ(b-math.pi/2))) for b in np.linspace(.05,math.pi-.05,m)]
        for i in range(24): u=(i+.5)/24; xx=lerp(-L/2,L/2,u); yy=rise*math.cos(xx/L*math.pi)**1.5; sl=math.atan(-rise*1.5*math.cos(xx/L*math.pi)**.5*math.sin(xx/L*math.pi)*math.pi/L) if abs(xx)<L/2-.01 else 0.; K.add('block',_rb(L/24*1.02-.03,.34,.30,.05,jit(c,q,.12),n=1).xf(T(xx,yy+.22,s*(w/2+.05))@RZ(sl)),_rb(L/24*1.02-.03,.24,.32,.05,jit(c,q,.12),n=1).xf(T(xx+.1*(i%2),yy+.50,s*(w/2+.05))@RZ(sl)),_rb(L/24*1.04,.10,.44,.03,col(c)*1.15,n=1).xf(T(xx,yy+.66,s*(w/2+.05))@RZ(sl)))
        for e in (-1,1): K.add('block',_rb(.55,1.25,.55,.06,col(c)*1.1,True,n=1).xf(T(e*L/2,-.25,s*(w/2+.05))),_rb(.70,.14,.70,.04,col(c)*1.2,True,n=1).xf(T(e*L/2,1.0,s*(w/2+.05))))
    N=np.c_[-np.gradient(y,x),np.ones(n),0*x]; N/=np.linalg.norm(N,axis=1,keepdims=True); V=np.concatenate([vtx(np.c_[x,y+.06,0*x+zz],N,'#b0a08c') for zz in np.linspace(-w/2,w/2,5)]); K.add('road',Mesh(V,grid_faces(5,n)[:,::-1])); return K.done()
def fountain():
    K=Kit(); c='#b8aca6'; K.add('block',ringblocks(2.35,0,.55,c,8,.28,.62,.24),lathe([(2.10,.56),(2.12,.66),(2.44,.70),(2.52,.64),(2.50,.54),(2.30,.52)],48,col(c)*1.12),lathe([(.46,0),(.42,.5),(.24,.7),(.20,1.35),(.34,1.50),(1.15,1.72),(1.22,1.80),(1.10,1.82),(.2,1.66),(.17,2.3),(.26,2.42),(.62,2.55),(.66,2.62),(.58,2.63),(.1,2.52),(.08,2.95),(.16,3.02),(0,3.2)],32,col(c)*1.08),lathe([(2.2,.10),(0,.10)],24,'#3a6a80'))
    K.add('water',lathe([(2.2,.46),(0,.46)][::-1][::-1],40,(1,1,1)),lathe([(1.10,1.80),(0,1.80)],28,(1.1,1.1,1.1)),lathe([(.58,2.615),(0,2.615)],20,(1.2,1.2,1.2))); n=14
    for i in range(n): a=i/n*TAU; f=np.linspace(0,1,7); K.add('water',tube(np.c_[(1.16+.30*f)*math.cos(a),1.80-1.32*f**1.8,(1.16+.30*f)*math.sin(a)],.030-.008*f,5,(2.2,2.2,2.2)))
    for i in range(8): a=i/8*TAU+.2; f=np.linspace(0,1,6); K.add('water',tube(np.c_[(.60+.18*f)*math.cos(a),2.61-.80*f**1.8,(.60+.18*f)*math.sin(a)],.020,5,(2.2,2.2,2.2)))
    K.add('stone',rbox(6.6,.10,6.6,.04,'#a49a94',True,n=1).xf(RY(math.pi/4)@S(.86,1,.86))); return K.done()
def dock3(L=30.,w=2.6,every=3.2,lamps=(),rope=True,c='#a57a55',seed=0,ends=(1,1),gap=None):
    """a wooden dock along +z from z=0, its boards at y=.39. lamps: distances that get a lantern post; gap: (from, to, side), a stretch without posts and ropes where boats land"""
    K=Kit(); r=rnd(seed+20); n=int(L/.262); open_=lambda s,z:gap is not None and s==gap[2] and gap[0]<z<gap[1]
    K.add('beam',*[_rb(w+r.uniform(-.05,.07),.058,.245,.012,jit(c,r,.15),n=1).xf(T(r.uniform(-.02,.02),.361+r.uniform(-.004,.004),(i+.5)*L/n)@RY(r.normal(0,.004))) for i in range(n)]); K.add('wood',*[rbox(.16,.20,L,.02,'#6a4a36',n=1).xf(T(s*w*.36,.23,L/2)) for s in (-1,0,1)]); m=max(int(round(L/every)),1); TP=[]
    for i in range(m+1):
        z=clamp(i*L/m,.12,L-.12)
        for s in (-1,1):
            h=1.02+r.uniform(-.04,.06)
            if open_(s,z): K.add('wood',cyl(.105,.105,3.55,11,'#7a563e').xf(T(s*(w/2-.02),-3.2,z))); continue
            K.add('wood',lathe([(.105,-3.2),(.105,h-.05),(.085,h),(0,h+.02)],11,jit('#7a563e',r,.08)).xf(T(s*(w/2+.06),0,z)),lathe([(.118,.62),(.128,.66),(.118,.70)],11,'#e8d8b8').xf(T(s*(w/2+.06),0,z)),lathe([(.118,.70),(.128,.74),(.118,.78)],11,'#d8c8a4').xf(T(s*(w/2+.06),0,z))); TP.append((s,z))
        K.add('beam',rbox(w+.3,.16,.12,.02,'#6a4a36',n=1).xf(T(0,.16,z)))
    if rope:
        for s in (-1,1):
            for i in range(m):
                if open_(s,i*L/m) or open_(s,(i+1)*L/m): continue
                a,b=[np.array([s*(w/2+.06),.74,clamp(k*L/m,.12,L-.12)]) for k in (i,i+1)]; u=np.linspace(0,1,9)[:,None]; P=a+(b-a)*u; P[:,1]-=.17*4*(u*(1-u))[:,0]; K.add('cloth',tube(P,.020,6,'#d8c49a'))
    for z,s in lamps: K.add('wood',cyl(.06,.05,2.5,8,'#6a4634').xf(T(s*(w/2+.06),0,z)),rbox(.62,.07,.07,.01,'#6a4634',n=1).xf(T(s*(w/2+.06)-s*.24,2.44,z))); walllamp(K,T(s*(w/2+.06)-s*.48,2.30,z-.22))
    return K.done()
def boat3(hull='#2f7f8a',stripe='#fff2dc',wood='#b07a4c',up=0.):
    """a clinker-built rowing boat, bow towards +x, 2.9 long"""
    n=33; s=np.linspace(-1,1,n); K=Kit(); ns=7
    def pt(q,a,inset=0.): # a 0 keel .. 1 gunwale
        w=(.56-inset)*(1-abs(q)**2.6)**.62; y0=-.22+.30*abs(q)**3+inset; y1=.22+.26*abs(q)**2.2; return q*(1.45-inset),y0+(y1-y0)*a**2.0,a**.70*w
    for sd in (-1,1):
        for j in range(ns): # strakes that lap over each other
            a0,a1=j/ns,(j+1)/ns; P=[]
            for q in s:
                p,g=np.array(pt(q,a0)),np.array(pt(q,min(a1+.02,1.))); o=.016*(1-abs(q)**6); P+=[(p[0],p[1]-.004,sd*(p[2]+o)),(g[0],g[1],sd*g[2])]
            c=stripe if j==ns-2 else hull; F=grid_faces(n,2); m=Mesh(vtx(P,(0,1,0),jit(c,rnd(j),.04)),F); _renorm(m); ctr=np.array([0,.1,0]); g=((m.V[:,:3]-ctr)*m.V[:,3:6]).sum(1).mean(); m=m if g>0 else Mesh(m.V*np.r_[1,1,1,-1,-1,-1,1,1,1,1,1,1].astype(f4),F[:,::-1]); K.add('beam',m)
            P=[]
            for q in s: p,g=np.array(pt(q,a0,.035)),np.array(pt(q,a1,.035)); P+=[(p[0],p[1],sd*p[2]),(g[0],g[1],sd*g[2])]
            m=Mesh(vtx(P,(0,1,0),jit(col(wood)*.9,rnd(j+9),.07)),F); _renorm(m); g=((m.V[:,:3]-ctr)*m.V[:,3:6]).sum(1).mean(); m=m if g<0 else Mesh(m.V*np.r_[1,1,1,-1,-1,-1,1,1,1,1,1,1].astype(f4),F[:,::-1]); K.add('beam',m)
        P=np.array([pt(q,1.) for q in s]); P[:,1]+=.012; P[:,2]*=sd; K.add('beam',tube(P,.030,8,col(wood)*1.15))
    for x in (-.66,.70): w=pt(x/1.45,.70)[2]; K.add('wood',rbox(.22,.040,w*2-.02,.012,jit(wood,rnd(int(x*9+20)),.05),n=1).xf(T(x,.150,0)))
    yd=.028; D=[] # floor boards above the waterline: people stand on them
    for q in np.linspace(-.90,.90,19): w=.525*(1-abs(q)**2.6)**.62; y0=-.185+.30*abs(q)**3; y1=.22+.26*abs(q)**2.2; hw=min(max((yd-y0)/(y1-y0),0.),1.)**(.35)*w; D+=[(q*1.415,yd,z*hw) for z in np.linspace(-1,1,7)]
    fl=Mesh(vtx(D,(0,1,0),col(wood)*.85),[(a,b,c) for i in range(18) for k in range(6) for a,b,c in ((7*i+k,7*i+k+1,7*i+k+7),(7*i+k+1,7*i+k+8,7*i+k+7))]); fl.V[:,6:9]*=np.tile(1+.10*np.sin(np.arange(7)*2.6),19)[:,None]; K.add('beam',fl); K.add('wood',tube(bez([(-1.25,.28,0),(-1.30,.9+up,0),(-1.30,1.30+up,0),(-1.0,1.20+up,0)],14),.022,9,'#6a4028'),sphere(.030,8,6,'#e8b850').xf(T(-1.0,1.20+up,0)))
    K.add('beam',*[tube([(q[0],q[1],sd*q[2]) for q in [pt(x/1.45,a,.047) for a in np.linspace(.42,.97,8)]],.014,6,col(wood)*.8) for x in (-.92,-.50,.56,1.02) for sd in (-1,1)]); return K.done()   # ribs along the inside of the planks
def signpost(names=4):
    K=Kit(); K.add('wood',lathe([(.09,0),(.08,2.5),(.11,2.55),(0,2.75)],9,'#7a5640')); 
    for i,(y,a,c) in enumerate(((2.25,.15,'#f3e2c0'),(1.95,2.7,'#e8b85a'),(1.65,-1.2,'#9ac0b8'),(1.38,1.6,'#f0c8a8'))[:names]): K.add('beam',extrude([np.array([(0,-.12),(.95,-.12),(1.14,0),(.95,.12),(0,.12)])],.05,c,col(c)*.6).xf(T(0,y,0)@RY(a)@T(-.12,0,.06)))
    return K.done()
def stall(c='#3f8f9a',kind=0):
    """a market stall with a striped roof and crates of fruit"""
    K=Kit(); K.add('wood',*[rbox(.09,2.35 if z>0 else 2.75,.09,.015,'#8a5e40',True,n=1).xf(T(x,0,z)) for x in (-1.15,1.15) for z in (-.6,.6)]); K.add('beam',rbox(2.5,.08,1.0,.02,'#b8845a',n=1).xf(T(0,.86,.15)),*[rbox(2.4,.14,.03,.01,jit('#b8845a',rnd(i),.08),n=1).xf(T(0,.12+.16*i,.64)) for i in range(5)]); K.add('cloth',awning(2.6,1.75,.55,c,'#fff2dc',9,.18).xf(T(0,2.78,-.72)))
    for i,x in enumerate((-.8,0.,.8)): [K.add(k,m.xf(T(x,.90,.25)@RX(.28)@S(1.05))) for k,m in crate(seed=i+kind).items()]
    return K.done()
def sheep(seed=0):
    r=rnd(seed); b=merge([sphere(1,14,9,'#fff8ea').xf(T(*p)@S(q)) for p,q in [((0,.56,0),.34),((.20,.60,.06),.24),((-.22,.58,-.04),.26),((.05,.74,-.05),.22),((-.05,.52,.14),.24),((.08,.54,-.16),.23)]]); K=Kit(); K.add('wool',b,sphere(.13,12,8,'#fff8ea').xf(T(.44,.84,0))); K.add('misc',sphere(1,14,10,'#4a3a38').xf(T(.50,.72,0)@RZ(-.35)@S(.17,.12,.11)),*[sphere(.022,8,6,'#ffffff').xf(T(.58,.75,s*.075)) for s in (-1,1)],*[sphere(1,8,6,'#4a3a38').xf(T(.42,.77,s*.13)@RX(s*.5)@S(.05,.025,.07)) for s in (-1,1)],*[cyl(.038,.032,.34,7,'#4a3a38').xf(T(x,0,z)) for x in (-.18,.18) for z in (-.12,.12)]); return K.done()
def drywall(L=4.,h=.72,seed=0,c=('#a89c92','#b8aa98','#94908e','#a09a90')):
    """a low wall of loose field stones along x"""
    r=rnd(800+seed); st=pebs(); I=[[],[],[],[]]; ys=[(h*.20,h*.50),(h*.52,h*.46),(h*.82,h*.40)]
    for y,hh in ys:
        x=0.
        while x<L: q=r.uniform(.28,.55); k=r.randint(0,4); I[k].append((T(min(x+q/2,L),y+r.uniform(-.02,.02),r.uniform(-.03,.03))@RY(r.uniform(-.2,.2))@S(q*.58,hh*.58,.20),col(c[r.randint(0,4)])*r.uniform(.85,1.12))); x+=q*.88
    return {'stone':merge([many(st[k],rows([a for a,_ in I[k]],np.array([q for _,q in I[k]]))) for k in range(4) if I[k]])}
def mountains(seed=4,ctr=(0,70),R0=372.,R1=980.,hs=104.,gaps=((0.30,.20),),na=720,nr=60,snow=50.,low=((-math.pi/2,.26,.9),(math.pi/2,.40,.8))):
    """a ring of mountains with wooded feet and snow on their heads. gaps: (angle, half width) where a valley leads out; low: (angle, share taken off, width)"""
    a=np.linspace(0,TAU,na); u=np.linspace(0,1,nr)**1.12; A,U=np.meshgrid(a,u,indexing='ij'); R=R0+(R1-R0)*U; X,Z=np.cos(A)*R,np.sin(A)*R; w=70*(fbm(X*.0035+seed,Z*.0035,0*X,3)-.5); X2,Z2=X+w,Z-w; n=fbm(X2*.0040+seed,Z2*.0040,0*X,3); rg=np.clip(1-np.abs(2*n-1)*1.55,0,1)**1.15; n2=fbm(X2*.013,Z2*.013+seed,0*X,4); rg2=np.clip(1-np.abs(2*n2-1)*1.4,0,1); n3=fbm(X2*.045,Z2*.045+seed,0*X,3); big=.50+1.0*fbm(np.cos(A)*1.5+seed,np.sin(A)*1.5,0*A,2); env=np.sin(np.clip(U*1.15,0,1)*math.pi)**.75; H_=hs*big*env*(.22+.78*rg+.24*rg2*(.3+rg)+.05*n3)
    for g,k,wd in low: d=np.abs((A-g+math.pi)%TAU-math.pi)/wd; H_=H_*(1-k*np.exp(-d*d))
    for g,hw in gaps: d=np.abs((A-g+math.pi)%TAU-math.pi)/hw; k=np.clip(d-.25,0,1); H_=H_*(k*k*(3-2*k)*.97+.03)
    P=np.stack([X+ctr[0],H_,Z+ctr[1]],-1); m=Mesh(vtx(P.reshape(-1,3),(0,1,0)),grid_faces(na,nr)[:,::-1]); _renorm(m); m.V[:,3:6]*=np.sign(m.V[:,4:5]+1e-9); F=m.F; q=P.reshape(-1,3); fn=np.cross(q[F[:,1]]-q[F[:,0]],q[F[:,2]]-q[F[:,0]]); m.F=F if (fn[:,1]>0).mean()>.5 else F[:,::-1].copy()
    ny=m.V[:,4].reshape(H_.shape); f=fbm(X*.05,Z*.05,H_*.03,4); gr=hexc('#3f7f5a')[None,None]*(.50+.8*f[...,None]); rk=hexc('#8f86ae')[None,None]*(.50+.85*n2[...,None]); sn=np.array([.80,.87,1.02])[None,None]*np.ones_like(f)[...,None]; k=np.clip((H_-22-22*(f-.4))/14+(.86-ny)*1.2,0,1)[...,None]; c=gr*(1-k)+rk*k; k2=np.clip((H_-snow-26*(f-.5)-12*(1-rg2))/9,0,1)*np.clip((ny-.52)*6,0,1); k2=k2[...,None]; c=c*(1-k2)+sn*k2; m.V[:,6:9]=c.reshape(-1,3); return m
def kerb(P,c='#b8aca0',seed=0,L=.92,h=.10):
    """a line of kerb stones along the points P (x,y,z), one every L metres"""
    r=rnd(seed+60); P=np.asarray(P,float); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=int(s[-1]/L); O=[]
    for i in range(n): a,b=[np.array([np.interp(u,s,P[:,k]) for k in range(3)]) for u in (i*L,(i+1)*L)]; d=b-a; O.append((T((a+b)/2+[0,h*.18,0])@RY(math.atan2(-d[2],d[0])),col(c)*r.uniform(.82,1.12)*np.array([1,1,1])))
    return many(_rb(L-.03,h,.20,.02,(1,1,1),n=1),rows([a for a,_ in O],np.array([q for _,q in O])))
