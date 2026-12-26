"""pictures of the worst spots that clash.py found, as they look in the film: see.py OUT.jpg MIN_PIXELS out.json[,more.json] SCENE,SCENE|- MOST COLS SIZE [skip=word,word] [only=word,word]"""
import json,collections
from _start import *
OUT,MN,E,SC,MOST,COLS,Q=ARG[1],float(ARG[2]),[],ARG[4],*map(int,ARG[5:8]); [E.extend(json.load(open(f))) for f in ARG[3].split(',')]; OPT={a.split('=')[0]:a.split('=')[1].split(',') for a in ARG[8:]}
g=collections.defaultdict(list); [g[(e[1],e[2],e[3],e[4],e[5],e[6] if e[2] in ('pair','self') else '')].append(e) for e in E if e[11]>0 and (SC=='-' or e[1] in SC.split(','))]
L=[max(v,key=lambda e:e[8]) for k,v in g.items() if not any(w in ' '.join(k) for w in OPT.get('skip',[])) and (not OPT.get('only') or any(w in ' '.join(k) for w in OPT['only']))]
L=sorted(sorted((e for e in L if e[8]>=MN),key=lambda e:-e[8])[:MOST],key=lambda e:e[0]); R=Renderer(1920,1080); I=[]; last=(None,None)
for t,_,kind,a,ap,b,bp,_,px,x,y,_ in L:
    if last[0]!=t: last=(t,frame(R,t,5).copy())
    x,y=min(max(x,0),1919),min(max(y,0),1079); h=max(int(px*4),130); c=cv2.copyMakeBorder(last[1],h,h,h,h,cv2.BORDER_CONSTANT)[y:y+2*h,x:x+2*h]; c=cv2.resize(c,(Q,Q),interpolation=cv2.INTER_AREA if 2*h>Q else cv2.INTER_CUBIC); cv2.circle(c,(Q//2,Q//2),max(int(Q*px/(2*h)),10),(255,255,0),1,cv2.LINE_AA)
    for j,s in enumerate((f'{t:.2f} {px:.0f}px {kind}',f'{a}.{ap} x {b}.{bp}')):
        for w,q in ((3,(0,0,0)),(1,(255,255,255))): cv2.putText(c,s,(4,15+16*j),0,.42,q,w,cv2.LINE_AA)
    I.append(c)
if I: I+=[np.zeros((Q,Q,3),np.uint8)]*(-len(I)%COLS); cv2.imwrite(OUT,np.vstack([np.hstack(I[i:i+COLS]) for i in range(0,len(I),COLS)]),[1,91])
print(len(L),'places')
