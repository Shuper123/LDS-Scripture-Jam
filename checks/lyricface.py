"""sung words that cross a face: lyricface.py [step] [t0 t1]. Prints shot, whose face, when, and how much of the face the words cover (in %)"""
from _start import *; from people import *
ST=float(ARG[1]) if len(ARG)>1 else .2; T0,T1=(float(ARG[2]),float(ARG[3])) if len(ARG)>3 else (0,1e9); log=[]; draw_=Person.draw; L=film.Lyr(); H_=film.H
def draw(s,shot,M,p): draw_(s,shot,M,p); log.append((s,s.headM.copy()))
Person.draw=draw; Y_,X_=np.mgrid[0:H_:4,0:W:4]
for s in film.SHOTS:
    hit={}
    for t in np.arange(max(T0,s[0]+.05),min(T1,s[1]-.02),ST):
        FT[0]=t; log.clear(); sh=s[2](t); C=sh.cam; nm=names()
        if not getattr(sh,'ly',None): continue
        L.begin(); sh.ly(L,t)
        if not L.used: continue
        L.surf.flush(); m=(np.frombuffer(L.surf.get_data(),np.uint8).reshape(H_,W,4)[::4,::4,3]>150).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,9),np.uint8))>0   # a word counts as one block
        for P,H in log:
            sc=np.linalg.norm(H[:3,0]); c=xfp(H,(0,-.10,.88)); n=nrm(H[:3,2]); v=nrm(C.eye-c)
            if n@v<.20 or (c-C.eye)@C.F<.2: continue
            X,Y,f=C.px(c,W,H_); R=.62*sc*f
            if R<16 or not(-R<X<W+R and -R<Y<H_+R): continue
            d=((X_-X)/max(.45,n@v))**2+(Y_-Y)**2<R*R
            if d.sum()>3 and m[d].mean()>.04: hit.setdefault(nm.get(id(P),'?'),[]).append((t,m[d].mean(),R))
    for f_,v in sorted(hit.items(),key=lambda a:-sum(x[1]*x[2] for x in a[1])):
        b=max(v,key=lambda x:x[1]); print(f'{s[2].__name__:5s} {f_:8s} {v[0][0]:.1f}-{v[-1][0]:.1f} ({len(v)*ST:.1f} s) worst {b[1]*100:.0f}% at {b[0]:.2f}, face {b[2]:.0f} px',flush=True)
print('done')
