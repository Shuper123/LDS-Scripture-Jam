"""hands and arms that hide a face from the camera: facecover.py [step] [t0 t1]. Prints shot, who hides whom, when, and how much of the face (in %)"""
from _start import *; from people import *
ST=float(ARG[1]) if len(ARG)>1 else .2; T0,T1=(float(ARG[2]),float(ARG[3])) if len(ARG)>3 else (0,1e9); log=[]; draw_=Person.draw
def draw(s,shot,M,p): draw_(s,shot,M,p); log.append((s,s.headM.copy(),dict(s.arms),s.k))
Person.draw=draw; a_=np.linspace(0,TAU,17)[:-1]; DISC=np.array([(0,0)]+[(r*math.cos(a+r),r*math.sin(a+r)) for r in (.35,.68,.95) for a in a_])
for s in film.SHOTS:
    hit={}
    for t in np.arange(max(T0,s[0]+.05),min(T1,s[1]-.02),ST):
        FT[0]=t; log.clear(); sh=s[2](t); C=sh.cam; nm=names(); A=[]
        for P,H,ar,k in log:
            for sd,(_,lo) in ar.items():
                for u,r in ((0.,.058),(.35,.056),(.7,.055),(1.,.052),(1.18,.050)): q=lo.a+lo.d*u; A.append((nm.get(id(P),'?')+sd,id(P),q,r*k))
        for P,H,ar,k in log:
            sc=np.linalg.norm(H[:3,0]); c=xfp(H,(0,-.10,.88)); n=nrm(H[:3,2]); v=nrm(C.eye-c)
            if n@v<.30 or (c-C.eye)@C.F<.2: continue
            X,Y,f=C.px(c,W,film.H); R=.62*sc*f
            if R<14 or not(-R<X<W+R and -R<Y<film.H+R): continue
            pts=np.array([X,Y])+DISC*R*np.array([max(.45,n@v),1.]); zf=(c-C.eye)@C.F; cov={}
            for who,pid,q,r in A:
                z=(q-C.eye)@C.F
                if z<.05 or z>zf-.02: continue
                x,y,f2=C.px(q,W,film.H); m=np.hypot(pts[:,0]-x,pts[:,1]-y)<r*f2
                if m.any(): cov[who]=cov.get(who,False)|m
            for who,m in cov.items():
                if m.mean()>.12: hit.setdefault((who,nm.get(id(P),'?')),[]).append((t,m.mean(),R))
    for (w_,f_),v in sorted(hit.items(),key=lambda a:-sum(x[1]*x[2] for x in a[1])):
        b=max(v,key=lambda x:x[1]); print(f'{s[2].__name__:5s} {w_:9s} over {f_:8s} {v[0][0]:.1f}-{v[-1][0]:.1f} ({len(v)*ST:.1f} s) worst {b[1]*100:.0f}% at {b[0]:.2f}, face {b[2]:.0f} px',flush=True)
