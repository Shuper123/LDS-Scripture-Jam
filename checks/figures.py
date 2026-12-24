"""every person of a frame cut out and enlarged, as the film shows them: figures.py OUT.jpg MIN_HEIGHT SIZE COLS SECOND ... [who=girl,man] [legs]
Under each picture: how far each elbow is bent (180 = straight) and, in brackets, how far the hand is from where the pose wants it (in % of their height). legs: the lower half"""
from _start import *
from people import Person,IDLE
OPT=dict((a.split('=')+[''])[:2] for a in ARG[5:] if not a[0].isdigit()); TS=[float(a) for a in ARG[5:] if a[0].isdigit()]; WHO=OPT['who'].split(',') if 'who' in OPT else None; LEGS='legs' in OPT
OUT,MINH,Q,COLS=ARG[1],float(ARG[2]),int(ARG[3]),int(ARG[4]); log=[]; draw_=Person.draw; R=Renderer(1920,1080); I=[]
def angle(a,b): return math.degrees(math.acos(clamp(float(a@b)/max(np.linalg.norm(a)*np.linalg.norm(b),1e-9),-1,1)))
def draw(s,shot,M,p):
    draw_(s,shot,M,p); o={}
    for sd in 'LR':
        c=s.arms[sd]; w=p.get('w'+sd); w=xfp(s.bodyM if p.get('local',True) else M@S(s.k),p.get('h'+sd,IDLE['h'+sd])) if w is None else np.asarray(w,float); o[sd]=180-angle(c[0].d,s.fore.get(sd,c[1].d)),float(np.linalg.norm(s.hands[sd]-w))/s.k*100
    log.append((s,s.bodyM.copy(),o))
Person.draw=draw
for t in TS:
    im=frame(R,t,4).copy(); log.clear(); film.FT[0]=t; C=film.find(t)[2](t+.001).cam; N=names(); n_={}
    for P,B,o in list(log):
        n=str(N.get(id(P),'?')); n_[n]=n_.get(n,0)+1; tag=n if n_[n]==1 else f'{n}#{n_[n]}'; c=xfp(B,(0,.33 if LEGS else .88,.05))
        if (c-C.eye)@C.F<.1 or (WHO and tag not in WHO): continue
        x,y,f=C.px(c,1920,1080); h=f*float(np.linalg.norm(B[:3,1]))
        if h<MINH or not(-60<x<1980 and -60<y<1140): continue
        k=int(h*(.45 if LEGS else .60)); x,y=int(x),int(y-h*.02); c=cv2.copyMakeBorder(im,k,k,k,k,cv2.BORDER_CONSTANT)[max(y,0):y+2*k,max(x,0):x+2*k]
        if c.size==0: continue
        c=cv2.resize(c,(Q,Q),interpolation=cv2.INTER_AREA if 2*k>Q else cv2.INTER_CUBIC)
        for w,q in ((3,(0,0,0)),(1,(255,255,255))): cv2.putText(c,f'{t:.2f} {tag}',(4,16),0,.48,q,w,cv2.LINE_AA); cv2.putText(c,' '.join(f'{s}{o[s][0]:.0f} ({o[s][1]:.0f})' for s in 'LR'),(4,Q-6),0,.48,q,w,cv2.LINE_AA)
        I.append(c)
I+=[np.zeros((Q,Q,3),np.uint8)]*(-len(I)%COLS); cv2.imwrite(OUT,np.vstack([np.hstack(I[j:j+COLS]) for j in range(0,len(I),COLS)]),[1,90]); print(len(I),'pictures')
