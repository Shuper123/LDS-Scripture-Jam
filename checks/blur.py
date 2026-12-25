"""Does the camera move so fast that the moments blended into one frame lie far apart? Lit windows, stars and thin edges then break up into combs.

  python3 checks/blur.py [PIXELS]     every stretch where two neighbouring moments are more than PIXELS apart in the 1080p picture (7)

The cure is the third number of @shot: more moments, for the whole scene or only while it is fast (a function of t). Up to 7 px looks smooth,
except on thin bright things, which need 3."""
from _start import *
LIM=float(ARG[1]) if len(ARG)>1 else 7.; W,H=1920,1080; _init=lumen.Cam.__init__
class Got(Exception): pass
def init(s,*a,**k): _init(s,*a,**k); e=Got(); e.cam=s; raise e
lumen.Cam.__init__=init                              # a scene makes its camera first: the rest of it need not run
def cam(f,t):
    film.FT[0]=t
    try: f(t)
    except Got as g: return g.cam
def way(a,b):
    """how far the picture moves between two cameras, in pixels: the middle value of 30 spots, for things in focus, three times as far, and far away"""
    f=H*.5/math.tan(math.radians(a.fov)/2); X,Y=[q.ravel() for q in np.meshgrid(np.linspace(.08,.92,6)*W,np.linspace(.1,.9,5)*H)]; D=nrm(a.F+((X-W/2)/f)[:,None]*a.R-((Y-H/2)/f)[:,None]*a.U); o=0.
    for q in (1.,3.,1e4):
        x,y,z=b.px(a.eye+D*a.focus*q,W,H); d=np.hypot(x-X,y-Y)[z>0]; o=max(o,float(np.median(d)) if len(d) else 0.)
    return o
O=[]
for t0,t1,f,n,sh in film.SHOTS:
    for t in np.arange(t0+.004,t1-.01,1/15):
        a,b=cam(f,t),cam(f,min(t+sh/FPS,t1-1e-3)); k=n(t) if callable(n) else n
        if a and b: O.append((way(a,b)/k,t,k,f.__name__))
O=[o for o in O if o[0]>LIM]
while O:
    j=1
    while j<len(O) and O[j][3]==O[0][3] and O[j][1]-O[j-1][1]<.15: j+=1
    g,O=O[:j],O[j:]; b=max(g); print(f'{b[3]:5s} {g[0][1]:7.2f}-{g[-1][1]:7.2f}  worst {b[0]:5.1f} px from moment to moment at {b[1]:.2f}, with {b[2]} moments')
