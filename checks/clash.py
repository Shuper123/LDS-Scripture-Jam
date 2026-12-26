"""Who or what passes through what: people, clothes, things in their hands, things and the town, and the camera itself.

  python3 checks/clash.py EVERY_N_FRAMES T0 T1 out.json [scene,scene]      looks at every Nth frame between T0 and T1
  python3 checks/summ.py MIN_PIXELS out.json                               lists what it found, the worst first

Everything that moves (each part of each person, and every prop) is tested against everything else in the picture. For each
pair it notes the deepest point, in the measure of the world and in pixels at 1080p, and whether the camera can see that spot.
A hand that holds something goes in by a few pixels: that is a grip, not a fault. The two hands of one person in each other are one: fold them with `together`."""
import ctypes, json, time, collections
from _start import *
G=ctypes.CDLL(ROOT+'/checks/libgeomq.so'); fp=ctypes.POINTER(ctypes.c_float); ip=ctypes.POINTER(ctypes.c_int); vp=ctypes.c_void_p
G.bvh_new.restype=vp; G.bvh_new.argtypes=[fp,ctypes.c_int,ip,ctypes.c_int]; G.bvh_free.argtypes=[vp]; G.bvh_in.argtypes=[vp,fp,ctypes.c_int,ip]; G.bvh_dist.argtypes=[vp,fp,ctypes.c_int,ctypes.c_float,fp]; G.bvh_hit.argtypes=[vp,fp,fp,ctypes.c_int,fp]
fc=lambda a:np.ascontiguousarray(a,f4); P_=lambda a:a.ctypes.data_as(fp)
class Geo:
    """a mesh with its tree of boxes and a close set of points on its surface"""
    def __init__(s,m,live=False):
        s.V=fc(m.V[:,:3]); s.F=np.ascontiguousarray(m.F,np.int32); s.lo=s.V.min(0) if len(s.V) else np.zeros(3); s.hi=s.V.max(0) if len(s.V) else np.zeros(3); s.h=None; s.S={}; s.m=m
    def __del__(s):
        if s.h: G.bvh_free(s.h)
    def tree(s):
        if s.h is None: s.h=G.bvh_new(P_(s.V),len(s.V),s.F.ctypes.data_as(ip),len(s.F))
        return s.h
    def points(s,d,most=5000):
        """points on the surface, no more than about d apart"""
        k=round(math.log2(max(d,1e-6)))
        if k not in s.S:
            d=2.**k; u=np.unique(np.round(s.V/(d*.4)),axis=0,return_index=True)[1]; o=[s.V[u]]; A,B,C=(s.V[s.F[:,i]] for i in range(3)); L=np.max([np.linalg.norm(A-B,axis=1),np.linalg.norm(B-C,axis=1),np.linalg.norm(C-A,axis=1)],0)
            for i in np.flatnonzero(L>d*1.5)[:4000]:
                n=min(int(L[i]/d)+1,40); a,b=np.meshgrid(np.arange(n+1)/n,np.arange(n+1)/n); q=a+b<=1.0001; a,b=a[q][:,None],b[q][:,None]; o.append(A[i]*(1-a-b)+B[i]*a+C[i]*b)
            o=np.concatenate(o); s.S[k]=fc(o if len(o)<=most else o[np.random.RandomState(1).permutation(len(o))[:most]])
        return s.S[k]
_G={}
def geo(m,live=False):
    if live: return Geo(m)
    k=id(m)
    if k not in _G or _G[k].m is not m: _G[k]=Geo(m)
    return _G[k]
class Obj:
    """a mesh somewhere in the world"""
    def __init__(s,g,X,name,part='',who=None):
        s.g=g; s.A=np.asarray(X,float)[:3,:3]; s.t=np.asarray(X,float)[:3,3]; s.name=name; s.part=part; s.who=who; s.k=abs(np.linalg.det(s.A))**(1/3); c=(g.lo+g.hi)/2; h=(g.hi-g.lo)/2; w=s.A@c+s.t; r=np.abs(s.A)@h; s.lo=w-r; s.hi=w+r; s._S=None; s._i=None
    def S(s):
        if s._S is None: s._S=s.g.points(.022/max(s.k,1e-9))@s.A.T+s.t
        return s._S
    def loc(s,P):
        if s._i is None: s._i=np.linalg.inv(s.A)
        return fc((np.asarray(P,float)-s.t)@s._i.T)
    def deep(s,P):
        """how deep each of these points lies in this object (0: outside)"""
        o=np.zeros(len(P)); q=s.loc(P); f=np.empty(len(q),np.int32); G.bvh_in(s.g.tree(),P_(q),len(q),f.ctypes.data_as(ip)); i=np.flatnonzero(f)
        if len(i): z=fc(q[i]); d=np.empty(len(i),f4); G.bvh_dist(s.g.tree(),P_(z),len(z),1e9,P_(d)); o[i]=d*s.k
        return o
    def hit(s,a,P):
        """how far along the way from a to each of these points something of this object is in the way (2: nothing)"""
        P=np.asarray(P,float); A=np.broadcast_to(np.asarray(a,float),P.shape); a,b=s.loc(A),s.loc(P); o=np.empty(len(P),f4); G.bvh_hit(s.g.tree(),P_(a),P_(b),len(P),P_(o)); return o
def touch(A,B,most=1200):
    """deepest point of A's surface inside B"""
    if (A.lo>B.hi-.003).any() or (A.hi<B.lo+.003).any(): return 0.,None
    S=A.S(); S=S[((S>B.lo)&(S<B.hi)).all(1)]
    if not len(S): return 0.,None
    if len(S)>most: S=S[::len(S)//most+1]
    d=B.deep(S); i=int(np.argmax(d)); return float(d[i]),S[d>0] if d[i]>0 else None
# ------------------------------------------------------------------ what a scene draws
import town as TN
REC=[]; _od=lumen.Shot.draw; _td=TN.draw; IN=[None]
def sd(s,mesh,M,mt,tint=(1,1,1),ph=0.,static=False):
    if IN[0]!='person': REC.append((IN[0] or ('set' if static else 'prop'),mesh,np.asarray(M,float),mt))
    return _od(s,mesh,M,mt,tint,ph,static)
def pd(s,shot,M,p):
    d=shot.__dict__.setdefault('slots',{}); k=d[id(s)]=d.get(id(s),-1)+1; pr=s.parts(M,p,k); w=IN[0]; IN[0]='person'
    REC.append(('person',s,[(nm,m,np.asarray(X,float)) for nm,x in pieces(s,pr,p) for m,X,_,_ in x],p))
    try:
        for m,X,mt,tn in pr: shot.draw(m,X,mt,tn)
    finally: IN[0]=w
def td(*a,**k):
    w=IN[0]; IN[0]='town'
    try: return _td(*a,**k)
    finally: IN[0]=w
lumen.Shot.draw=sd; film.Shot.draw=sd; people.Person.draw=pd; TN.draw=td
_mn={}
def mname(m):
    if id(m) not in _mn:
        n=None
        def look(v,d=0):
            if v is m: return True
            if d<3 and isinstance(v,(list,tuple)) and len(v)<4000: return any(look(q,d+1) for q in v)
            if d<3 and isinstance(v,dict): return any(look(q,d+1) for q in v.values())
            return d<2 and hasattr(v,'__dict__') and not isinstance(v,(lumen.Mesh,people.Person,np.ndarray)) and any(q is m for q in v.__dict__.values())
        for k,v in film._memo.items():
            if look(v): n=(k if isinstance(k,str) else '_'.join(map(str,k)))[:38]; break
        _mn[id(m)]=n or f'mesh{len(m.F)}'
    return _mn[id(m)]
def boxes(m,M):
    """the box round every copy of a mesh"""
    I=M[:,:12].reshape(-1,3,4) if M.ndim==2 and M.shape[1]==16 else M[None,:3,:4]; g=geo(m); c=(g.lo+g.hi)/2; h=(g.hi-g.lo)/2; w=I[:,:,:3]@c+I[:,:,3]; r=np.abs(I[:,:,:3])@h; return I,w-r,w+r
SELF=[(a,b) for a in ('handL','handR','forearmL','forearmR') for b in ('body','head')]+[('upperarmL','head'),('upperarmR','head'),('handL','handR'),('handL','forearmR'),('handR','forearmL'),('forearmL','forearmR')]+[(a,b+q) for a in ('thighL','thighR','shinL','shinR') for b in ('forearm','hand') for q in 'LR']+[('thighL','thighR'),('shinL','shinR'),('shoeL','shoeR'),('shoeL','shinR'),('shoeR','shinL')]
def scene(s,t,near=True):
    """-> camera, the people as [(name, [their parts as Obj], pose, Person)], the loose props, and everything else as (kind, mesh, copies, lo, hi)"""
    REC.clear(); IN[0]=None; film.FT[0]=t; Q=s[2](min(t+1e-4,s[1]-1e-4)); N=names(); ps=[]; pr=[]; st=[]; pc=collections.Counter()
    for r in REC:
        if r[0]=='person':
            P=r[1]; nm=N.get(id(P),'?'); pc[nm]+=1; nm=nm if pc[nm]==1 else f'{nm}#{pc[nm]}'; live=set(id(m) for sl in P._cp for m in sl); ps.append((nm,[Obj(geo(m,id(m) in live),X,nm,pn,P) for pn,m,X in r[2] if len(m.F)],r[3],P)); continue
        k,m,M,mt=r
        if len(m.F)==0 or (int(mt[0])&(lumen.WATER|lumen.SEA)): continue   # water is a sheet without an inside
        I,lo,hi=boxes(m,M)
        if k=='prop' and len(I)<=60 and len(m.F)<200000: pr+=[Obj(geo(m),np.vstack([X,[0,0,0,1]]),mname(m),f'{j}' if len(I)>1 else '') for j,X in enumerate(I) if abs(np.linalg.det(X[:,:3]))>1e-12]
        elif len(I)<=4000 and not mname(m).startswith('tuftm_'): st.append((k,m,I,lo,hi))   # feet and stems belong in the grass
    return Q.cam,ps,pr,st
def around(st,lo,hi):
    """the still things whose box meets this box"""
    o=[]
    for k,m,I,l,h in st:
        for j in np.flatnonzero(((l<hi)&(h>lo)).all(1))[:200]:
            if abs(np.linalg.det(I[j][:,:3]))>1e-12: o.append(Obj(geo(m),np.vstack([I[j],[0,0,0,1]]),mname(m),f'{j}' if len(I)>1 else ''))
    return o
def seen(cam,P,every,under=.03):
    """the share of these points that the camera sees (they may lie this much under a surface)"""
    P=P[::max(len(P)//12,1)][:14]; L=np.linalg.norm(P-cam.eye,axis=1); f=np.full(len(P),2.)
    for o in every:
        a,b=np.minimum(P.min(0),cam.eye),np.maximum(P.max(0),cam.eye)
        if (o.lo>b).any() or (o.hi<a).any(): continue
        f=np.minimum(f,o.hit(cam.eye,P))
    return float(((1-f)*L<under).mean())
if __name__=='__main__':
    STEP=int(ARG[1]); T0=float(ARG[2]); T1=float(ARG[3]); OUT=ARG[4]; ONLY=ARG[5].split(',') if len(ARG)>5 else None; EV=[]; ERR=collections.Counter(); t00=time.time()
    for s in film.SHOTS:
        n=s[2].__name__
        if s[1]<T0 or s[0]>T1 or (ONLY and n not in ONLY): continue
        f0,f1=math.ceil(s[0]*30-1e-6),math.ceil(s[1]*30-1e-6)
        for f in range(f0+(STEP//2 if f1-f0>STEP else 0),f1,STEP):
            t=f/30
            if not T0<=t<=T1: continue
            try: cam,ps,pr,st=scene(s,t)
            except Exception as e: ERR[n+repr(e)[:90]]+=1; continue
            every=[o for p in ps for o in p[1]]+pr; far=[None]
            def add(kind,a,b,d,P):
                p=P[len(P)//2]; x,y,fz=cam.px(P.mean(0),1920,1080)
                if fz<=0 or not(-60<x<1980 and -60<y<1140): return
                if far[0] is None: far[0]=around(st,np.minimum(cam.eye,np.min([o.lo for o in every],0)) if every else cam.eye-1,np.maximum(cam.eye,np.max([o.hi for o in every],0)) if every else cam.eye+1)
                EV.append((round(t,3),n,kind,a.name,a.part,b.name,b.part,round(d,4),round(d*fz,1),round(float(x)),round(float(y)),round(seen(cam,P,every+far[0],.004 if kind=='cloth' else .03),2)))
            def test(kind,X,Y,least,both=True):
                """the deepest place where any of X meets any of Y, one report for each pair of parts"""
                best={}
                for A in X:
                    for B in Y:
                        for U,W_ in ((A,B),(B,A)) if both else ((A,B),):
                            d,P=touch(U,W_)
                            if d>least and d>best.get((A.part,B.name,B.part),(0,))[0]: best[(A.part,B.name,B.part)]=(d,P,A,B)
                for d,P,A,B in best.values(): add(kind,A,B,d,P)
            vis=lambda o:(lambda q:q[2]>0 and -900<q[0]<2820 and -900<q[1]<1980)(cam.px((o.lo+o.hi)/2,1920,1080))
            ps=[p for p in ps if vis(p[1][0])]; pr=[o for o in pr if vis(o)]
            for i,(a,A,p,P) in enumerate(ps):
                for b,B,_,_ in ps[i+1:]: test('pair',A,B,.010)
                by=collections.defaultdict(list); [by[o.part].append(o) for o in A]
                for x,y in SELF: test('self',by[x],by[y],.004 if x[:4]=='hand' and y in ('handR','forearmR','forearmL') else .012)   # hands are small: folded wrongly, their fingers cross by less than a centimeter
                # a leg that comes through the cloth it is in
                if P.style in people.DR.TOP:
                    for q in ('thighL','thighR','shinL','shinR'):
                        for o in by[q]:
                            S_=o.S(); y=(S_-o.t)@np.linalg.inv(o.A).T; ax=np.c_[0*y[:,0],np.clip(y[:,1],0,1),0*y[:,2]]@o.A.T+o.t
                            for c in by['body'][:1]:
                                qa,qb=c.loc(ax),c.loc(S_); h=np.empty(len(S_),f4); G.bvh_hit(c.g.tree(),P_(qa),P_(qb),len(S_),P_(h)); r=np.linalg.norm(S_-ax,axis=1); e=np.where(h<=1,(1-h)*r,0); j=e>.006
                                if j.any(): add('cloth',o,c,float(e.max()),S_[j])
                lo,hi=np.min([o.lo for o in A],0),np.max([o.hi for o in A],0); test('prop',A,[o for o in pr if (o.lo<hi).all() and (o.hi>lo).all()],.010); test('town',A,around(st,lo,hi),.015)
            for i,a in enumerate(pr):
                test('things',[a],[b for b in pr[i+1:] if (b.lo<a.hi).all() and (b.hi>a.lo).all()],.012); test('things',[a],around(st,a.lo,a.hi),.015)
            e=cam.eye
            for o in around(st,e-.12,e+.12)+[o for o in every if (o.lo<e+.12).all() and (o.hi>e-.12).all()]:
                d=np.empty(1,f4); q=o.loc(e[None]); G.bvh_dist(o.g.tree(),P_(q),1,1e9,P_(d)); d=float(d[0])*o.k; inside=o.deep(e[None])[0]>0
                if d<.10 or inside: EV.append((round(t,3),n,'camera','camera','',o.name,o.part,round(-d if inside else d,3),999.,960,540,1.))
        print(n,f'{time.time()-t00:.0f}s, {len(EV)} found',flush=True); json.dump(EV,open(OUT,'w'))
    json.dump(EV,open(OUT,'w')); print('errors',dict(ERR))
