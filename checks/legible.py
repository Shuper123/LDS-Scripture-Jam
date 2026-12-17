"""measure how readable every sung line is in the finished frames: brightness of the letters against what surrounds them"""
from _start import *
lin_=lambda im:(im.astype(np.float32)/255)**2.2@np.array([.0722,.7152,.2126],np.float32)
out=[]
for i,L in enumerate(LINES):
    ws=L['words']; best=None
    for t in (ws[-1]['s']+.28,ws[-1]['s']+.6):
        f=int(round(t*30)); im=finished(f/30)
        if im is None: continue
        s=find(f/30); sh=s[2](min(f/30+.001,s[1]-1e-4)); LY.begin(); 
        class One:
            def line(q,li,*a,**k): 
                if li==i: LY.line(li,*a,**k)
            def text(q,*a,**k): pass
        if getattr(sh,'ly',None): sh.ly(One(),f/30)
        ov=LY.done()
        if ov is None: continue
        A=ov.reshape(H,W,4); al=A[...,3].astype(np.float32)/255; br=A[...,:3].max(2).astype(np.float32)/255; m=(al>.9)&(br>.6)
        if m.sum()<400: continue
        k=np.ones((13,13),np.uint8); near=(cv2.dilate(m.astype(np.uint8),k)>0)&~(cv2.dilate(m.astype(np.uint8),np.ones((5,5),np.uint8))>0); far=(cv2.dilate(m.astype(np.uint8),np.ones((61,61),np.uint8))>0)&~(cv2.dilate(m.astype(np.uint8),np.ones((41,41),np.uint8))>0); l=lin_(im); tx,n1,f1=l[m].mean(),l[near].mean(),l[far].mean(); cr=(tx+.05)/(n1+.05); cf=(tx+.05)/(f1+.05); r=(cr,cf,f/30)
        if best is None or cr>best[0]: best=r
    out.append((i,L['text'],best))
for i,x,b in sorted(out,key=lambda q:(q[2] or (99,))[0]): print(f'{i:2d} {x[:38]:38s}', 'no overlay text (3D words) or not rendered yet' if b is None else f'letters vs edge {b[0]:5.2f}:1   vs surroundings {b[1]:5.2f}:1   at {b[2]:.2f}s')
