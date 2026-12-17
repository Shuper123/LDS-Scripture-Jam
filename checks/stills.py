"""full-size stills at final quality: stills.py prefix t1 t2 ... (optional crop x,y,w,h after '@')"""
from _start import *; A=ARG[1:]; R=Renderer(1920,1080)
for a in A[1:]:
    t,_,c=a.partition('@'); im=frame(R,math.floor(float(t)*30+1e-6)/30,None)
    if c: x,y,w,h=map(int,c.split(',')); im=im[y:y+h,x:x+w]
    cv2.imwrite(f'{A[0]}_{float(t):.2f}.png',im); print(a,flush=True)
