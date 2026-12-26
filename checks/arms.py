"""is any arm stretched out like a stick, folded flat, bent the wrong way, or short of what it should touch? Does any elbow flip over?

  python3 checks/arms.py T0 T1 [EVERY_N_FRAMES] [MIN_PIXELS]     MIN_PIXELS: only people who are at least this tall in the picture (70)

straight / folded: the inner angle of the elbow. An arm at rest has 140 to 160 degrees; above 165 it looks like a stick, below 38 it is folded flat.
short: how far the palm ends from where the pose wants it, in percent of the body's size. More than 4 means that the hand reaches for something it cannot get to
(or that a coat or a head was in the way, which moves it a little).
wrong: how far the elbow stands above the line from shoulder to palm, in percent of the body's size, while the hand is in front of the body and not raised. More than 2 looks
as if the arm bends backwards. In a hug `low` keeps that elbow down; anywhere else use pL, pR.
foot: how far a foot ends from where the step wants it, in percent of the body's size: the step is too long for the leg.
flips: how many degrees the elbow swings round the line from shoulder to palm in one frame. Only with EVERY_N_FRAMES 1."""
import collections; from _start import *
T0,T1=float(ARG[1]),float(ARG[2]); N=int(ARG[3]) if len(ARG)>3 else 3; MIN=float(ARG[4]) if len(ARG)>4 else 70.
LOG=[]; IDLE=people.IDLE
def draw(s,shot,M,p): s.parts(M,p); LOG.append((s,M,p,s.bodyM.copy(),dict(s.arms),dict(s.fore),dict(s.hands),dict(getattr(s,'step',{})),s.joints(M,M@S(s.k),s.bodyM,p)))
people.Person.draw=draw; nop=lambda *a,**k:None; lumen.Shot.draw=nop; film.Shot.draw=nop
deg=lambda a,b:math.degrees(math.acos(clamp(float(a@b)/max(np.linalg.norm(a)*np.linalg.norm(b),1e-9),-1,1)))
F=collections.defaultdict(list)                      # (scene, who, side, what) -> [(value, time, x, y)]
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1: continue
    n=s[2].__name__; last={}
    for f in range(math.ceil(s[0]*30-1e-6),math.ceil(s[1]*30-1e-6),N):
        t=f/30
        if not T0<=t<=T1: continue
        LOG.clear(); film.FT[0]=t; C=s[2](min(t+1e-4,s[1]-1e-4)).cam; nm=names(); cnt=collections.Counter(); now={}
        for P,M,p,B,arms,fore,hands,step,legs in LOG:
            w=nm.get(id(P),'?'); cnt[w]+=1; w=w if cnt[w]==1 else f'{w}#{cnt[w]}'; x,y,z=C.px(xfp(B,(0,.85,0)),1920,1080)
            if z<=0 or z*float(np.linalg.norm(B[:3,1]))*1.4<MIN or not(-60<x<1980 and -60<y<1140): continue
            for sd in 'LR':
                an=legs[sd][2] if legs else None; g=float(np.linalg.norm(an-step[sd]))/P.k*100 if legs else 0.
                if g>2: x,y,_=C.px(an,1920,1080); F[n,w,sd,'foot'].append((g,t,round(float(x)),round(float(y))))
                a,_=arms[sd]; q=p.get('w'+sd); q=xfp(B if p.get('local',True) else M@S(P.k),p.get('h'+sd,IDLE['h'+sd])) if q is None else np.asarray(q,float); x,y,_=C.px(a.a+a.d,1920,1080); at=(t,round(float(x)),round(float(y)))
                e=180-deg(a.d,fore[sd]); m=float(np.linalg.norm(hands[sd]-q))/P.k*100
                if e>165: F[n,w,sd,'straight'].append((e,)+at)
                if e<38: F[n,w,sd,'folded'].append((-e,)+at)
                if m>4: F[n,w,sd,'short'].append((m,)+at)
                L_=hands[sd]-a.a; R=B[:3,:3]/np.linalg.norm(B[:3,:3],axis=0); r=R.T@L_/P.k; h=float((a.d-L_*float(a.d@L_)/float(L_@L_))@R[:,1])/P.k*100
                if h>2 and r[2]>.10 and r[1]<.06: F[n,w,sd,'wrong'].append((h,)+at)
                u=nrm(hands[sd]-a.a); v=a.d-u*(a.d@u); now[w,sd]=(u,v)
                if N==1 and (w,sd) in last and e<160:
                    v0=last[w,sd][1]; v0=v0-u*(v0@u); g=deg(v0,v) if min(np.linalg.norm(v0),np.linalg.norm(v))>.03*P.k else 0.
                    if g>30: F[n,w,sd,'flips'].append((g,)+at)
        last=now
for (n,w,sd,k),L in sorted(F.items(),key=lambda q:(min(a[1] for a in q[1]),q[0])):
    v,t,x,y=max(L); print(f'{n:5s} {w+"."+sd:12s} {k:9s} {abs(v):4.0f}  {min(a[1] for a in L):6.2f}-{max(a[1] for a in L):6.2f} ({len(L)} looks) worst {t:.2f}s at {x},{y}')
print('done',len(F))
