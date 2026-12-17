"""first, middle and last moment of every scene, small: does it all still draw? smoke.py [out.jpg]"""
import resource; from _start import *; R=Renderer(384,216); ims=[]
for s in SHOTS:
    a=math.ceil(s[0]*30-1e-6)/30; b=(math.ceil(s[1]*30-1e-6)-1)/30
    for t in (a,(a+b)/2,b):
        im=frame(R,t,3).copy(); m=im.mean(); cv2.putText(im,f'{t:.2f} {s[2].__name__}',(5,14),0,.42,(255,255,255),1,cv2.LINE_AA); ims.append(im)
        if m<4 or m>250: print('check',s[2].__name__,f'{t:.2f} mean {m:.1f}')
print(len(ims),'frames ok; rss GB',resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6)
while len(ims)%9: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(ARG[1] if len(ARG)>1 else 'smoke.jpg',cv2.resize(np.vstack([np.hstack(ims[i:i+9]) for i in range(0,len(ims),9)]),None,fx=.5556,fy=.5556,interpolation=cv2.INTER_AREA))
