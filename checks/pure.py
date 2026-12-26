"""does a moment of the film always look the same, whatever was drawn before it? The film is drawn in pieces, in any order, so it must.

  python3 checks/pure.py [T0 T1] [STEP]

Every shot is played forwards in one process and backwards in another. A line is printed for each person or thing that is
not in the same place both times: something was kept from an earlier moment, for example the arms of someone who is drawn later."""
import pickle,tempfile,collections
from _start import *
T0,T1=(float(ARG[1]),float(ARG[2])) if len(ARG)>2 else (0.,1e9); STEP=float(ARG[3]) if len(ARG)>3 else .2
def play(s,ts):
    """{second: [(what, matrix or points)]}"""
    REC=[]; TN=sys.modules.get('town'); od=lumen.Shot.draw; pd=people.Person.draw; IN=[0]
    for n in ('draw','grass','treelight'): setattr(TN,n,lambda *a,**k:None)
    def draw(q,m,M,mt,tint=(1,1,1),ph=0.,static=False):
        if not IN[0] and m is not None: REC.append((f'thing with {len(m.F)} faces',np.array(M,float)))
    def person(P,shot,M,p):
        IN[0]=1; pd(P,shot,M,p); IN[0]=0; REC.append((P,np.concatenate([P.bodyM[:3,3],P.headM[:3,3],P.hands['L'],P.hands['R'],*[np.ravel(v)[:3] for v in getattr(P,'step',{}).values()]]).reshape(-1,3)))
    lumen.Shot.draw=film.Shot.draw=draw; people.Person.draw=person; o={}
    for t in ts: REC.clear(); film.FT[0]=t; q=s[2](t); N=names(); o[t]=[(str(N.get(id(w),'?')) if not isinstance(w,str) else w,m) for w,m in REC]+[('camera',np.array([q.cam.eye,q.cam.F],float))]
    return o
bad=0
for s in film.SHOTS:
    ts=[round(float(t),3) for t in np.arange(max(s[0],T0)+.05,min(s[1],T1)-.05,STEP)]
    if not ts: continue
    f=[tempfile.mktemp() for _ in range(2)]; k=[]
    for p,o in zip(f,(ts,ts[::-1])):
        c=os.fork()
        if c==0:
            try: pickle.dump(play(s,o),open(p,'wb'))
            except Exception as e: print(s[2].__name__,repr(e)[:200],flush=True)
            os._exit(0)
        k.append(c)
    for c in k: os.waitpid(c,0)
    if not all(map(os.path.exists,f)): continue
    A,B=(pickle.load(open(p,'rb')) for p in f); [os.remove(p) for p in f]; w=collections.defaultdict(list)
    for t in ts:
        a,b=A[t],B[t]
        if [x[0] for x in a]!=[x[0] for x in b]: w['other things are drawn'].append((9.,t)); continue
        for (n,x),(_,y) in zip(a,b):
            d=float(np.abs(x-y).max()) if x.shape==y.shape else 9.
            if d>1e-4: w[n].append((d,t))
    for n,v in w.items(): d,t=max(v); bad+=1; print(f'{s[2].__name__:5s} {n:28s} {len(v)} of {len(ts)} moments, {min(q[1] for q in v):.2f} - {max(q[1] for q in v):.2f}, up to {d:.3f} m at {t:.2f}',flush=True)
print('done,',bad,'things that depend on what was drawn before')
