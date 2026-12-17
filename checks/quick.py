"""small fast render of a stretch of the film, saved as brightness frames, to find flicker before the full render: quick.py T0 T1 q.npz  then  swing.py q.npz"""
from _start import *; f0,f1=int(float(ARG[1])*30),int(float(ARG[2])*30); O=ARG[3]; R=film.Renderer(320,180); A=np.zeros((f1-f0,180,320),np.uint8)
for i,f in enumerate(range(f0,f1)): A[i]=cv2.cvtColor(np.ascontiguousarray(film.frame(R,f/30,2,False)).reshape(180,320,3),cv2.COLOR_BGR2GRAY)
np.savez_compressed(O,A=A,f0=f0); print(O,len(A))
