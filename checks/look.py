"""a moment of the film from other cameras, to see from the side or from above whether hands, feet and props really touch:
look.py OUT.jpg COLS WIDTH HEIGHT SECOND VIEW VIEW ... [SECOND VIEW ...]
a view is  p:NAME@ANGLE[@DISTANCE[@HEIGHT]]  someone's chest from that many degrees round (0 = from the front),
           p:NAME@top[@DISTANCE]             from above,
           ex,ey,ez/tx,ty,tz/FOV             a camera in the space of the shot: eye, target, angle"""
from _start import *
from people import Person
OUT,COLS,W,H=ARG[1],*map(int,ARG[2:5]); R=Renderer(W,H); I=[]; log=[]; draw_=Person.draw; t=None
def draw(s,shot,M,p): draw_(s,shot,M,p); log.append((s,s.bodyM.copy()))
Person.draw=draw
for a in ARG[5:]:
    if '/' not in a and ':' not in a: t=float(a); continue
    film.FT[0]=t; f=film.find(t)[2]; log.clear(); f(t); N=names()
    if a.startswith('p:'):
        q=a[2:].split('@'); B=next(B for P,B in log if str(N.get(id(P),'?'))==q[0]); d=float(q[2]) if len(q)>2 else 2.2; to=xfp(B,(0,float(q[3]) if len(q)>3 else .85,0)); fw=nrm(B[:3,2]*[1,0,1]); fov=38
        if q[1]=='top': eye=to+np.array([0,d,0])-fw*.02
        else: g=math.radians(float(q[1])); eye=to+nrm(np.array([fw[0]*math.cos(g)+fw[2]*math.sin(g),.25,-fw[0]*math.sin(g)+fw[2]*math.cos(g)]))*d
    else: e,g,fov=a.split('/'); eye,to=(np.array([float(x) for x in v.split(',')]) for v in (e,g)); fov=float(fov)
    cam=Cam(tuple(eye),tuple(to),fov,focus=float(np.linalg.norm(eye-to)),ap=0.)
    def view(ts,first): film.FT[0]=t; s=f(t); s.cam=cam; s.lines=[]; s.parts=[]; return s
    im=R.frame(view,t,4,0.,None,dict(ovglow=.16)).copy()
    for w,c in ((4,(0,0,0)),(1,(255,255,255))): cv2.putText(im,f'{t} {a}',(6,18),0,.5,c,w,cv2.LINE_AA)
    I.append(im)
I+=[np.zeros_like(I[0])]*(-len(I)%COLS); cv2.imwrite(OUT,np.vstack([np.hstack(I[i:i+COLS]) for i in range(0,len(I),COLS)]),[1,92])
