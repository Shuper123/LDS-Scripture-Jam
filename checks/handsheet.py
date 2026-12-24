"""close-ups of every hand in the film, so bad grips are easy to see: handsheet.py out_prefix t0 t1 step [min size in px]"""
from _start import *; from people import *
OUT,T0,T1,ST=ARG[1],float(ARG[2]),float(ARG[3]),float(ARG[4]); MIN=float(ARG[5]) if len(ARG)>5 else 40.; Q=230
R=Renderer(W,H); ids=names; log=[]; draw_=Person.draw
def draw(s,shot,M,p): draw_(s,shot,M,p); log.append((s,shot,dict(s.hands),dict(s.handM)))
Person.draw=draw; tiles=[]
for s in film.SHOTS:
    ts=[t for t in np.arange(max(T0,s[0]+.15),min(T1,s[1]-.05),ST)]
    for t in ts:
        FT[0]=t; log.clear(); sh=s[2](t); C=sh.cam; got=[]; nm=names()
        for P,_,hd,hm in list(log):
            for sd,x in hd.items():
                if (np.asarray(x)-C.eye)@C.F<.1: continue
                X,Y,k=C.px(x,W,H); d=.10*P.k*k
                if d>=MIN and 0<X<W and 0<Y<H: got.append((nm.get(id(P),'?')+sd,X,Y,d))
        if not got: continue
        im=film.frame(R,float(t),2)
        for n,X,Y,d in got:
            r=max(int(d*1.5),30); a=cv2.copyMakeBorder(im,r,r,r,r,cv2.BORDER_CONSTANT); x,y=int(X),int(Y); c=cv2.resize(a[y:y+2*r,x:x+2*r],(Q,Q),interpolation=cv2.INTER_AREA if 2*r>Q else cv2.INTER_CUBIC)
            for w_,q in ((3,(0,0,0)),(1,(255,255,255))): cv2.putText(c,f'{t:.2f} {n}',(4,14),0,.42,q,w_,cv2.LINE_AA)
            tiles.append(c)
        print(s[2].__name__,round(t,2),len(got),flush=True)
N=8*6
for i in range(0,len(tiles),N):
    g=tiles[i:i+N]; g+=[np.zeros((Q,Q,3),np.uint8)]*(-len(g)%8); cv2.imwrite(f'{OUT}{i//N:02d}.jpg',np.vstack([np.hstack(g[j:j+8]) for j in range(0,len(g),8)]),[1,90])
print(len(tiles),'hands')
