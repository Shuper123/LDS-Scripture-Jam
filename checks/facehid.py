"""Does anything stand or fly in front of a face: a prop, a lantern, a flower, another person, a light?  (facecover.py does the same for hands and arms, and is faster)

  python3 checks/facehid.py T0 T1 [EVERY_N_FRAMES]     a line for each thing that hides more than 12% of a face"""
import clash; from clash import *
T0,T1=float(ARG[1]),float(ARG[2]); N=int(ARG[3]) if len(ARG)>3 else 6; Q=[None]
a_=np.linspace(0,TAU,13)[:-1]; DISC=np.array([(0,0)]+[(r*math.cos(a+r),r*math.sin(a+r)) for r in (.35,.68,.95) for a in a_])
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1: continue
    hit={}; sf=(s[0],s[1],lambda t,f=s[2]: Q.__setitem__(0,f(t)) or Q[0])
    sf[2].__name__=s[2].__name__
    for f in range(math.ceil(s[0]*30)+1,math.ceil(s[1]*30)-1,N):
        t=f/30
        if not T0<=t<=T1: continue
        cam,ps,pr,st=scene(sf,t); lights=np.concatenate([np.asarray(p,float).reshape(-1,np.asarray(p).shape[-1]) for p in Q[0].parts if len(p)]) if any(len(p) for p in Q[0].parts) else np.zeros((0,7))
        for who,own,p,P in ps:
            H=P.headM; sc=float(np.linalg.norm(H[:3,0])); c=xfp(H,(0,-.10,.88)); v=nrm(cam.eye-c); n=nrm(H[:3,2]); X,Y,fz=cam.px(c,1920,1080); R=.62*sc*fz
            if n@v<.30 or (c-cam.eye)@cam.F<.2 or R<16 or not(-R<X<1920+R and -R<Y<1080+R): continue
            pts=np.array([X,Y])+DISC*R*np.array([max(.45,n@v),1.]); inn=(pts[:,0]>0)&(pts[:,0]<1920)&(pts[:,1]>0)&(pts[:,1]<1080)
            if inn.mean()<.4: continue
            zf=float((c-cam.eye)@cam.F); fo=1080*.5/math.tan(math.radians(cam.fov)/2); W3=cam.eye+zf*(cam.F+((pts[:,:1]-960)/fo)*cam.R-((pts[:,1:]-540)/fo)*cam.U); lo,hi=np.minimum(W3.min(0),cam.eye),np.maximum(W3.max(0),cam.eye)
            for o in [o for q in ps if q[1] is not own for o in q[1]]+pr+around(st,lo,hi):
                if (o.lo>hi).any() or (o.hi<lo).any(): continue
                m=(o.hit(cam.eye,W3)<1-.10*sc/zf)&inn
                if m.any(): k=(who,o.name); hit.setdefault(k,{}).setdefault(t,[R,np.zeros(len(m),bool)])[1][:]|=m
            if len(lights):
                d=(lights[:,:3]-cam.eye)@cam.F; q=lights[(d>.15)&(d<zf-.05)]
                if len(q):
                    x,y,z=cam.px(q[:,:3],1920,1080); r=np.abs(q[:,6] if q.shape[1]>6 else q[:,3])*z; col=q[:,3:6].max(1) if q.shape[1]>6 else 0*x+1; near=np.hypot(x-X,y-Y)<R+r
                    for i in np.flatnonzero(near&(col>.12)&(r>1.5)):
                        m=(np.hypot(pts[:,0]-x[i],pts[:,1]-y[i])<r[i]*.55)&inn
                        if m.any(): hit.setdefault((who,'a light'),{}).setdefault(t,[R,np.zeros(len(m),bool)])[1][:]|=m
    for (who,w),d in sorted(hit.items(),key=lambda a:-sum(v[0]*v[1].mean() for v in a[1].values())):
        L=[(v[1].mean(),t,v[0]) for t,v in d.items() if v[1].mean()>.12]
        if L: b=max(L); print(f'{s[2].__name__:5s} {w[:30]:30s} over {who:9s} {min(q[1] for q in L):6.2f}-{max(q[1] for q in L):6.2f} ({len(L)} looks)  worst {b[0]*100:3.0f}% at {b[1]:.2f}, face {b[2]:.0f} px',flush=True)
print('done')
