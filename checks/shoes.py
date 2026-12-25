"""Does anybody look sunk into the ground? Lists the people whose shoe is hidden, by a kerb or by the road itself, while the shin above it is in plain view.

  python3 checks/shoes.py T0 T1 [EVERY_N_FRAMES]     people behind others, in tall flowers or in a boat are listed too: look at those by eye"""
import clash; from clash import *
T0,T1=float(ARG[1]),float(ARG[2]); N=int(ARG[3]) if len(ARG)>3 else 12; F=collections.defaultdict(list)
def hidden(cam,P,every):
    """the share of these points that something else hides, and what hides most of them"""
    L=np.linalg.norm(P-cam.eye,axis=1); f=np.full(len(P),2.); w=np.full(len(P),-1); lo,hi=np.minimum(P.min(0),cam.eye),np.maximum(P.max(0),cam.eye)
    for i,o in enumerate(every):
        if (o.lo<hi).all() and (o.hi>lo).all(): h=o.hit(cam.eye,P); q=h<f; f[q]=h[q]; w[q]=i
    h=(f<1)&((1-f)*L>.004); return float(h.mean()),every[collections.Counter(w[h].tolist()).most_common(1)[0][0]].name if h.any() else ''
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1: continue
    for f in range(math.ceil(s[0]*30)+2,math.ceil(s[1]*30)-1,N):
        t=f/30
        if not T0<=t<=T1: continue
        cam,ps,pr,st=scene(s,t)
        for who,own,p,_ in ps:
            part=collections.defaultdict(list); [part[o.part].append(o) for o in own]; every=None
            for sd in 'LR':
                if not part['shoe'+sd] or not part['shin'+sd]: continue
                a=part['shoe'+sd][0].S(); b=part['shin'+sd][0].S(); b=b[b[:,1]>b[:,1].mean()]; a,b=a[::len(a)//40+1],b[::len(b)//30+1]
                x,y,z=cam.px(a.mean(0),1920,1080); xb,yb,_=cam.px(b.mean(0),1920,1080)
                if z<=0 or not(20<x<1900 and 0<y<1080 and 0<yb<1080) or np.ptp(a,axis=0).max()*z<14: continue
                if every is None: every=[o for q in ps if q[1] is not own for o in q[1]]+pr+around(st,np.minimum(cam.eye,a.min(0)),np.maximum(cam.eye,a.max(0)))
                h,w=hidden(cam,a,every)
                if h>.45 and hidden(cam,b,every)[0]<.35 and hidden(cam,b,part['body'])[0]<.6: F[s[2].__name__,who,sd,w].append((h,t,round(float(x)),round(float(y))))
for (n,who,sd,w),v in F.items(): b=max(v); print(f'{n:5s} {who:9s} shoe {sd} behind {w[:24]:24s} {v[0][1]:6.2f}-{v[-1][1]:6.2f} ({len(v)} looks)  worst {b[1]:.2f}s: {b[0]*100:.0f}% hidden, at {b[2]},{b[3]}')
