"""Crowds of things that pass through something: sky lanterns, flowers, floating lights. clash.py leaves out everything drawn more than 60 times at once.

  python3 checks/swarm.py T0 T1 [EVERY_N_SECONDS] [SMALLEST_IN_PIXELS]      for instance: 131 136 .25 40

Tests each copy that is large enough on screen against the other copies, the people, the props and the town. Every line names the scene, the
thing and what it meets, then the worst spots: how deep in pixels at 1080p, when, where in the picture and how large the thing is there.
Grass and flowers that stand in the ground or touch a shoe, and the drops of a waterfall, are no fault."""
import clash; from clash import *
T0,T1=float(ARG[1]),float(ARG[2]); EVERY=float(ARG[3]) if len(ARG)>3 else .25; SMALL=float(ARG[4]) if len(ARG)>4 else 40.; W=collections.defaultdict(list)
def crowd(cam):
    """(object, height in pixels, place in the picture) of every copy of a thing that is drawn more than 60 times"""
    out=[]
    for k,m,I,mt in [r for r in REC if r[0]=='prop' and len(r[1].F) and not int(r[3][0])&(lumen.WATER|lumen.SEA)]:
        X,lo,hi=boxes(m,I)
        if not 60<len(X)<=30000 or mname(m).startswith('tuftm_'): continue   # tufts of grass are left out
        for j,x in enumerate(X):
            q=cam.px((lo[j]+hi[j])/2,1920,1080)
            if abs(np.linalg.det(x[:,:3]))<1e-7 or q[2]<=0 or not(-30<q[0]<1950 and -30<q[1]<1110): continue
            h=np.linalg.norm(hi[j]-lo[j])*q[2]
            if h>SMALL: out.append((Obj(geo(m),np.vstack([x,[0,0,0,1]]),mname(m),str(j)),h,q))
    return out
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1: continue
    for t in np.arange(max(T0,s[0]+.02),min(T1,s[1]),EVERY):
        cam,ps,pr,st=scene(s,float(t)); big=crowd(cam); every=[o for p in ps for o in p[1]]+pr; own={o.name for o,_,_ in big}
        for i,(o,h,q) in enumerate(big):
            for b in [b for b,_,_ in big[i+1:]]+every+[z for z in around(st,o.lo,o.hi) if z.name not in own]:
                if (o.lo>b.hi).any() or (o.hi<b.lo).any(): continue
                d=max(touch(o,b)[0],touch(b,o)[0] if len(b.g.F)<60000 else 0)*q[2]
                if d>5: W[s[2].__name__,o.name,b.name].append((round(d),round(float(t),2),round(float(q[0])),round(float(q[1])),round(h)))
for (n,a,b),v in sorted(W.items(),key=lambda w:-max(w[1])[0]): print(f'{n:5s} {a} in {b}: {len(v)} times, worst',', '.join(f'{d} px at {t:.2f}s ({x},{y}, size {h})' for d,t,x,y,h in sorted(v,reverse=True)[:4]))
