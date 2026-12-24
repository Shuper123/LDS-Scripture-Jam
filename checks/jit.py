"""jit.py OUT.pkl shot[:from-to]... : every joint of every person at all 8 sub-samples of every frame (what the motion blur really sees). from-to: only these seconds of the film. Sum it up with jitsum.py"""
import pickle,time,collections; from _start import *
REC=[]
def draw(s,shot,M,p): b=bones(s,s.parts(M,p),p); REC.append((s,np.array([x[:3,3] for x in b]),float(np.linalg.norm(b[0][:3,1]))))
people.Person.draw=draw
nop=lambda *a,**k: None
lumen.Shot.draw=nop; film.Shot.draw=nop
SUB=8; OUT={}
WANT={a.split(':')[0]:[float(x) for x in a.split(':')[1].split('-')] if ':' in a else None for a in ARG[2:]}
TN=sys.modules.get('town')
for n in ('draw','grass','treelight'): hasattr(TN,n) and setattr(TN,n,nop)   # the town stands still: leaving it out saves two thirds of the time
for s in film.SHOTS:
    if s[2].__name__ not in WANT: continue
    a,b=WANT[s[2].__name__] or s[:2]; f0,f1=math.ceil(max(a,s[0])*30-1e-6),math.ceil(min(b,s[1])*30-1e-6); TR=collections.defaultdict(dict); t0=time.time(); n=0
    for f in range(f0,f1):
        for k in range(SUB):
            t=min(f/30+(k+.5)/SUB*.5/30,s[1]-1e-4); REC.clear(); film.FT[0]=f/30; S=s[2](t); cam=S.cam; N=names(); pc=collections.Counter(); n+=1
            for per,X,h in REC:
                nm=N.get(id(per),'?'); pc[nm]+=1; key=(nm,pc[nm]); P=[cam.px(x,1920,1080) for x in X[[2,3,4,5,6,7]+([8,9,10,11,12,13] if len(X)>13 else [])]]
                TR[key][(f,k)]=(np.array(P,np.float32),h,X[[2,3,4,5,6,7]].astype(np.float32))
    OUT[s[2].__name__]=(f0,f1,dict(TR)); print(s[2].__name__,n,'builds',round(time.time()-t0),'s',{k:len(v) for k,v in TR.items()},flush=True)
pickle.dump(OUT,open(ARG[1],'wb'))
