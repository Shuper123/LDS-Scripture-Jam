"""frames from the finished pieces: grabf.py out.jpg W COLS t..."""
from _start import *; o,W,C=ARG[1],int(ARG[2]),int(ARG[3]); ims=[]
for t in ARG[4:]:
    im=finished(float(t)); im=np.zeros((1080,1920,3),np.uint8) if im is None else im
    im=cv2.resize(im,(W,W*9//16),interpolation=cv2.INTER_AREA); cv2.putText(im,t,(6,16),0,.5,(255,255,255),1,cv2.LINE_AA); ims.append(im)
while len(ims)%C: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(o,np.vstack([np.hstack(ims[i:i+C]) for i in range(0,len(ims),C)]),[1,92])
