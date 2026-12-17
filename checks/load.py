"""finished film as small grey frames, for flick.py: load.py VIDEO.mp4 f.npy"""
import cv2,numpy as np,sys,time
V=sys.argv[1]; O=sys.argv[2]; c=cv2.VideoCapture(V); n=int(c.get(7)); W,H=640,360
A=np.lib.format.open_memmap(O,mode='w+',dtype=np.uint8,shape=(n,H,W)); i=0; t=time.time()
while True:
    ok,im=c.read()
    if not ok: break
    A[i]=cv2.cvtColor(cv2.resize(im,(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY); i+=1
A.flush(); print(i,'frames',round(time.time()-t),'s')
