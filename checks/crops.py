"""full-size crops from the finished pieces: crops.py out.jpg COLS W x y w h t..."""
from _start import *; fr=finished
o,C,W,x,y,w,h=sys.argv[1],*map(int,sys.argv[2:8]); I=[]
for t in sys.argv[8:]:
    im=fr(float(t))[y:y+h,x:x+w]; im=cv2.resize(im,(W,int(W*h/w)),interpolation=cv2.INTER_LANCZOS4); cv2.putText(im,t,(8,22),0,.7,(255,255,255),2,cv2.LINE_AA); I.append(im)
while len(I)%C: I.append(np.zeros_like(I[0]))
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+C]) for i in range(0,len(I),C)]),[1,93])
