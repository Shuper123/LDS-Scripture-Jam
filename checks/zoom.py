"""crops drawn with the current code, before any render: zoom.py out.jpg COLS x y w h t..."""
from _start import *; A=ARG[1:]
o,C,x,y,w,h=A[0],*map(int,A[1:6]); R=Renderer(1920,1080); I=[]
for t in A[6:]:
    im=film.frame(R,float(t))[y:y+h,x:x+w].copy(); cv2.putText(im,t,(8,22),0,.7,(255,255,255),2,cv2.LINE_AA); I.append(im)
while len(I)%C: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+C]) for i in range(0,len(I),C)]),[1,93])
