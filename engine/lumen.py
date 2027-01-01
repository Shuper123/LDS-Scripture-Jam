import ctypes as C, numpy as np, math, os
_L=C.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),os.environ.get('LUMEN_LIB','liblumen.so'))); FP=C.POINTER(C.c_float); f4=np.float32
def _p(a): return a.ctypes.data_as(FP)
TAU=2*math.pi
# ------------------------------------------------------------------ math
def clamp(x,a=0.,b=1.): return a if x<a else b if x>b else x
def lerp(a,b,t): return a+(b-a)*t
def sm(a,b,x): t=clamp((x-a)/(b-a)) if b!=a else float(x>=a); return t*t*(3-2*t)
def lin(a,b,x): return clamp((x-a)/(b-a))
def eout(t,p=3): t=clamp(t); return 1-(1-t)**p
def ein(t,p=2): return clamp(t)**p
def eio(t): t=clamp(t); return t*t*t*(t*(6*t-15)+10)
def eback(t,s=1.70158): t=clamp(t)-1; return 1+(s+1)*t**3+s*t*t
def elast(t,f=2.6,d=5.): return 1-math.exp(-d*t)*math.cos(TAU*f*t) if t>0 else 0.
def kf(x,pts,ease=None):
    if x<=pts[0][0]: return pts[0][1]
    for (a,u),(b,v) in zip(pts,pts[1:]):
        if x<=b:
            t=(x-a)/(b-a) if b>a else 1.; t=ease(t) if ease else t*t*(3-2*t)
            return tuple(p+(q-p)*t for p,q in zip(u,v)) if isinstance(u,(tuple,list)) else u+(v-u)*t
    return pts[-1][1]
def spline(x,pts):
    """Catmull-Rom through (time, value|tuple) with monotone time param"""
    n=len(pts)
    if x<=pts[0][0]: return np.array(pts[0][1],float)
    if x>=pts[-1][0]: return np.array(pts[-1][1],float)
    i=max(k for k in range(n-1) if pts[k][0]<=x); P=[np.array(pts[min(max(k,0),n-1)][1],float) for k in (i-1,i,i+1,i+2)]; T=[pts[min(max(k,0),n-1)][0] for k in (i-1,i,i+1,i+2)]
    h=T[2]-T[1]; t=(x-T[1])/h; m1=(P[2]-P[0])/max(T[2]-T[0],1e-6)*h; m2=(P[3]-P[1])/max(T[3]-T[1],1e-6)*h
    return (2*t**3-3*t*t+1)*P[1]+(t**3-2*t*t+t)*m1+(-2*t**3+3*t*t)*P[2]+(t**3-t*t)*m2
def nrm(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-12)
def wob(t,s=0.): return math.sin(t*1.0+s)*.5+math.sin(t*1.73+s*2.1)*.3+math.sin(t*2.91+s*.7)*.2
def hexc(h): h=h.lstrip('#'); c=np.array([int(h[i:i+2],16)/255 for i in (0,2,4)]); return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def col(c): return hexc(c) if isinstance(c,str) else np.asarray(c,float)
def mixc(a,b,t): return col(a)*(1-t)+col(b)*t
I4=np.eye(4)
def T(x,y=0.,z=0.):
    if not np.isscalar(x): x,y,z=x
    M=np.eye(4); M[:3,3]=(x,y,z); return M
def S(x,y=None,z=None): M=np.eye(4); y=x if y is None else y; z=x if z is None else z; M[0,0],M[1,1],M[2,2]=x,y,z; return M
def RX(a): c,s=math.cos(a),math.sin(a); M=np.eye(4); M[1,1]=c;M[1,2]=-s;M[2,1]=s;M[2,2]=c; return M
def RY(a): c,s=math.cos(a),math.sin(a); M=np.eye(4); M[0,0]=c;M[0,2]=s;M[2,0]=-s;M[2,2]=c; return M
def RZ(a): c,s=math.cos(a),math.sin(a); M=np.eye(4); M[0,0]=c;M[0,1]=-s;M[1,0]=s;M[1,1]=c; return M
def align_y(p0,p1,r0=1.,r1=None):
    """unit-y shape from p0 to p1, radius r"""
    p0=np.asarray(p0,float);d=np.asarray(p1,float)-p0;L=max(np.linalg.norm(d),1e-6);y=d/L;a=np.array([1.,0,0]) if abs(y[0])<.8 else np.array([0,0,1.]);x=np.cross(a,y);x/=np.linalg.norm(x);z=np.cross(x,y);M=np.eye(4);M[:3,0]=x*r0;M[:3,1]=y*L;M[:3,2]=z*r0;M[:3,3]=p0;return M
def xfp(M,p): p=np.asarray(p,float); return M[:3,:3]@p+M[:3,3]
def xfd(M,v): return nrm(M[:3,:3]@np.asarray(v,float))   # a direction
def inst(M,tint=(1,1,1),ph=0.):
    o=np.empty((1,16),f4); o[0,:12]=np.asarray(M)[:3].reshape(12); o[0,12:15]=tint; o[0,15]=ph; return o
def insts(pos,scale=1.,yaw=0.,tint=(1,1,1),ph=0.,sy=None,up=None):
    pos=np.asarray(pos,float); n=len(pos); o=np.zeros((n,16),f4); s=np.broadcast_to(scale,n); y=np.broadcast_to(yaw,n); h=s if sy is None else np.broadcast_to(sy,n); c,q=np.cos(y),np.sin(y)
    if up is None:
        o[:,0]=c*s;o[:,2]=q*s;o[:,5]=h;o[:,8]=-q*s;o[:,10]=c*s
    else:
        u=np.asarray(up,float);u=u/np.linalg.norm(u,axis=1,keepdims=True);a=np.where(np.abs(u[:,:1])<.8,[[1.,0,0]],[[0,0,1.]]);x=np.cross(a,u);x/=np.linalg.norm(x,axis=1,keepdims=True);z=np.cross(x,u);x2=x*c[:,None]+z*q[:,None];z2=-x*q[:,None]+z*c[:,None]
        o[:,[0,4,8]]=x2*s[:,None];o[:,[1,5,9]]=u*h[:,None];o[:,[2,6,10]]=z2*s[:,None]
    o[:,[3,7,11]]=pos; o[:,12:15]=tint; o[:,15]=ph; return o
# ------------------------------------------------------------------ engine structs
view_dt=np.dtype([('eye','f4',3),('R','f4',3),('U','f4',3),('F','f4',3),('f','f4'),('cx','f4'),('cy','f4'),('nearz','f4'),('W','i4'),('H','i4'),('lensx','f4'),('lensy','f4')])
shad_dt=np.dtype([('on','i4'),('persp','i4'),('N','i4'),('eye','f4',3),('R','f4',3),('U','f4',3),('F','f4',3),('s','f4'),('zfar','f4'),('bias','f4'),('nbias','f4'),('pen','f4')])
env_dt=np.dtype([('time','f4'),('keydir','f4',3),('keypos','f4',3),('keycol','f4',3),('keytype','i4'),('cone0','f4'),('cone1','f4'),('keyrange','f4'),('sky','f4',3),('gnd','f4',3),('aostr','f4'),('aodir','f4',3),('fogcol','f4',3),('fogsun','f4',3),('fogsunp','f4'),('fogd','f4'),('fogh','f4'),('fogy','f4'),('fogstart','f4'),('fogmax','f4'),('rimcol','f4',3),('rimp','f4'),('skymix','f4'),('skygain','f4'),('sund','f4',3),('suncol','f4',3),('sunsize','f4'),('sunhalo','f4'),('sunhp','f4'),('nl','i4'),('lp','f4',96),('lc','f4',96),('lr','f4',32),('lf','f4',32),('lrange','f4',32),('watery','f4'),('wdeep','f4',3),('wshal','f4',3),('wamp','f4'),('wscale','f4'),('wspeed','f4'),('wrefl','f4'),('nring','i4'),('ring','f4',96),('curvx','f4'),('curvz','f4'),('hasrefl','i4'),('farz','f4'),('ssr','f4'),('ssa','f4'),('ssg','f4'),('filldir','f4',3),('fillcol','f4',3),('wave','f4',4),('wavecol','f4',3),('bend','f4',4),('gap','f4',5),('dark','f4',8)])
assert [_L.sizes(i) for i in range(4)]==[view_dt.itemsize,shad_dt.itemsize,80,env_dt.itemsize],([_L.sizes(i) for i in range(4)],view_dt.itemsize,shad_dt.itemsize,env_dt.itemsize)
TWO,NOSH,REFLONLY,NOREFL,WATER,UNLIT,NOKEY,SEA,SOFTN,GLASS,KEEP,STRAIGHT,CLEAN=1,2,4,8,16,32,64,128,256,8192,16384,32768,65536   # KEEP: stays in colour outside the colour wave and outside the circle of light (dark); CLEAN: gets dim there, but not dirty; STRAIGHT: stays as it is when the world is bent into a ball
GRAIN,PLASTER,MEADOW,COBBLE,BARK,KNIT,BRICK,STRATA,WEAVE,GRAINX,GRAINZ=[(i+1)<<9 for i in range(11)]   # surface patterns: use as a flag together with namp (colour) and nbump (relief), nscale 6 = natural size
def mat(flags=0,tint=(1,1,1),em=0.,wrap=.25,spec=0.,gloss=24.,rim=.35,trans=0.,namp=0.,nscale=6.,nbump=0.,wamp=0.,wfreq=1.6,g=0.,gw=0.,curv=0.,fogk=1.,aok=1.):
    t=col(tint); return np.array([flags,t[0],t[1],t[2],em,wrap,spec,gloss,rim,trans,namp,nscale,nbump,wamp,wfreq,g,gw,curv,fogk,aok],f4)
class Mesh:
    def __init__(s,V,F,cen=None):
        s.V=np.ascontiguousarray(V,f4); s.F=np.ascontiguousarray(F,np.uint32); s.cen=None if cen is None else np.ascontiguousarray(cen,f4); s._id=None
    @property
    def id(s):
        if s._id is None: s._id=_L.mesh_new(_p(s.V),len(s.V),s.F.ctypes.data_as(C.POINTER(C.c_uint32)),len(s.F),None if s.cen is None else _p(s.cen))
        return s._id
    def update(s): _L.mesh_update(s.id,_p(s.V))
    def free(s):
        if s._id is not None: _L.mesh_free(s._id)
    def xf(s,M,tint=None):
        V=s.V.copy(); M=np.asarray(M); A=M[:3,:3]; V[:,:3]=s.V[:,:3]@A.T+M[:3,3]; cof=np.linalg.inv(A).T; n=s.V[:,3:6]@cof.T; V[:,3:6]=n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        if tint is not None: V[:,6:9]*=col(tint)
        F=s.F if np.linalg.det(A)>0 else s.F[:,::-1]; return Mesh(V,F,None if s.cen is None else s.cen@A.T+M[:3,3])
def merge(ms):
    ms=[m for m in ms if m is not None]; V=np.concatenate([m.V for m in ms]); o=np.cumsum([0]+[len(m.V) for m in ms[:-1]]); F=np.concatenate([m.F+k for m,k in zip(ms,o)]); cen=None
    if any(m.cen is not None for m in ms): cen=np.concatenate([m.cen if m.cen is not None else m.V[:,:3] for m in ms])
    return Mesh(V,F,cen)
_SKY={}
def sky_tex(slot,fn,N=640):
    """fn(d: (n,3) dirs)->(n,3) linear rgb"""
    g=(np.arange(N)/(N-1)*2-1); x,z=np.meshgrid(g,g); out=[]
    for s in (1,-1):
        r2=x*x+z*z; y=(1-r2)/(1+r2); k=1+y; d=np.stack([x*k,np.maximum(y,0)*s,z*k],-1).reshape(-1,3); d/=np.linalg.norm(d,axis=1,keepdims=True); out.append(np.asarray(fn(d),f4))
    a=np.ascontiguousarray(np.concatenate(out),f4); _L.sky_set(slot,_p(a),N)
def fbm(x,y,z,octv=5,lac=2.03,gain=.5):
    x,y,z=[np.ascontiguousarray(np.broadcast_to(np.asarray(q,f4),np.broadcast(x,y,z).shape),f4) for q in (x,y,z)]; o=np.empty(x.shape,f4); _L.fbm(_p(x),_p(y),_p(z),x.size,octv,C.c_float(lac),C.c_float(gain),_p(o)); return o
class Cam:
    def __init__(s,eye,tgt,fov=35.,roll=0.,focus=None,ap=0.,near=.05,up=(0,1,0),shift=(0,0)):
        s.eye=np.array(eye,float); s.tgt=np.array(tgt,float); s.fov=fov; s.roll=roll; s.focus=focus or np.linalg.norm(s.tgt-s.eye); s.ap=ap; s.near=near; s.shift=shift
        F=nrm(s.tgt-s.eye); R=nrm(np.cross(F,up)); U=np.cross(R,F); c,q=math.cos(roll),math.sin(roll); s.R=R*c+U*q; s.U=U*c-R*q; s.F=F
    def view(s,W,H,jx=0.,jy=0.,lx=0.,ly=0.):
        v=np.zeros((),view_dt); f=H*.5/math.tan(math.radians(s.fov)/2); v['eye']=s.eye+s.R*lx*s.ap+s.U*ly*s.ap; v['R']=s.R; v['U']=s.U; v['F']=s.F; v['f']=f; v['cx']=W/2+jx+s.shift[0]*H; v['cy']=H/2+jy+s.shift[1]*H; v['nearz']=s.near; v['W']=W; v['H']=H; v['lensx']=f*lx*s.ap/s.focus; v['lensy']=f*ly*s.ap/s.focus; return v
    def px(s,p,W,H):
        d=np.asarray(p,float)-s.eye; f=H*.5/math.tan(math.radians(s.fov)/2); z=d@s.F; return W/2+s.shift[0]*H+f*(d@s.R)/z, H/2+s.shift[1]*H-f*(d@s.U)/z, f/z
class Env:
    """scene lighting; plain attributes, converted on submit"""
    D=dict(time=0.,keydir=(.4,.8,.3),keypos=(0,3,0),keycol=(1,1,1),keytype=0,cone0=.9,cone1=.6,keyrange=1e3,sky=(.2,.25,.4),gnd=(.08,.07,.1),aostr=.85,fogcol=(.1,.12,.2),fogsun=(.3,.2,.15),fogsunp=6.,fogd=0.,fogh=.0,fogy=0.,fogstart=0.,fogmax=1.,rimcol=(.3,.35,.5),rimp=3.,skymix=0.,skygain=1.,sund=(0,.1,-1),suncol=(1,.8,.5),sunsize=0.,sunhalo=0.,sunhp=40.,watery=0.,wdeep=(.01,.02,.04),wshal=(.02,.05,.07),wamp=.05,wscale=.6,wspeed=1.,wrefl=1.,curvx=0.,curvz=0.,hasrefl=0,farz=900.,ssr=.6,ssa=0.,ssg=0.,filldir=(0,1,0),fillcol=(0,0,0),wave=(0,0,0,0),wavecol=(0,0,0),bend=(0,0,0,0),gap=(0,0,0,0,0),dark=(0,)*8)
    def __init__(s,**k): s.__dict__.update(Env.D); s.lights=[]; s.rings=[]; s.soft=.035; s.smooth=False; s.shc=(0,0,0); s.shr=12.; s.shn=1536; s.aon=768; s.aor=None; s.aoc=None; s.ao=True; s.keyon=True; s.keyfov=110.; s.skyA=0; s.skyB=0; s.refl=.5; s.__dict__.update(k)
    def light(s,p,c,r=.1,fog=0.,rng=40.): s.lights.append((p,c,r,fog,rng))
    def rec(s):
        e=np.zeros((),env_dt)
        for k in Env.D: e[k]=getattr(s,k)
        n=min(len(s.lights),32); e['nl']=n
        for i,(p,c,r,fg,rg) in enumerate(s.lights[:32]): e['lp'][i*3:i*3+3]=p; e['lc'][i*3:i*3+3]=c; e['lr'][i]=r; e['lf'][i]=fg; e['lrange'][i]=rg
        n=min(len(s.rings),16); e['nring']=n
        for i,r in enumerate(s.rings[:16]): e['ring'][i*6:i*6+6]=r
        return e
def _basis(F,hint=(0,1,0)):
    F=nrm(F); h=np.array(hint,float); 
    if abs(F@h)>.97: h=np.array([1.,0,0])
    R=nrm(np.cross(F,h)); return R,np.cross(R,F),F
def _shadow(center,rad,d,N,bias=.02,nb=1.6):
    s=np.zeros((),shad_dt); d=nrm(d); s['on']=1; s['N']=N; s['eye']=np.array(center)+d*rad*3; R,U,F=_basis(-d); s['R'],s['U'],s['F']=R,U,F; s['s']=N/(2*rad); s['zfar']=rad*6; s['bias']=bias*max(rad,1)*.06; s['nbias']=nb*2*rad/N; return s
def _shadowp(pos,tgt,fov,N):
    s=np.zeros((),shad_dt); s['on']=1; s['persp']=1; s['N']=N; s['eye']=pos; R,U,F=_basis(np.array(tgt,float)-np.array(pos,float)); s['R'],s['U'],s['F']=R,U,F; s['s']=N*.5/math.tan(math.radians(fov)/2); s['zfar']=1; s['bias']=.012; s['nbias']=.012; return s
def _disc(n,k): r=math.sqrt((k+.5)/n); a=k*2.399963; return r*math.cos(a),r*math.sin(a)
def offface(p,cam,faces):
    """a spark that is a large soft disc fades out while it passes in front of a face; small sharp ones may cross"""
    if len(p)<4 or not faces: return p
    P=p[:,:3]-cam.eye; w=P@cam.F; k=np.ones(len(p))
    for c,r in faces:
        d=c-cam.eye; D=float(d@cam.F)
        if D<.2: continue
        i=np.flatnonzero((w>.02)&(w<D-.4*r))
        if not len(i): continue
        z=w[i]; off=np.linalg.norm(P[i]/z[:,None]-d/D,axis=1)*D/r; R=(p[i,6]+(cam.ap*np.abs(z-cam.focus)/cam.focus if cam.ap>0 else 0.))/z*D/r   # both in face radii, seen from the camera
        a=np.clip((off-R-.95)/.35,0,1); b=np.clip((R-.08)/.14,0,1); k[i]*=1-(1-a*a*(3-2*a))*b*b*(3-2*b)
    if k.min()>.999: return p
    p=np.array(p,f4); p[:,3:6]*=k[:,None]; return p
class Renderer:
    def __init__(s,W,H): s.W,s.H=W,H; s.out=np.empty((H,W,3),np.uint8); s.sig=None
    def frame(s,build,t,sub=8,shutter=.5/30,overlay=None,post=None):
        """build(ts, first)->Shot with cam, env, draws, parts, lines"""
        W,H=s.W,s.H; _L.frame_begin(W,H); s.sig=None; w=1./sub; keep=[]; mid=None; prev=None
        for k in range(sub):
            ts=t+(k+.5)/sub*shutter; sh=build(ts,k==0); cam,env=sh.cam,sh.env; mid=mid or sh
            jx,jy=((k*.754877666+.5)%1)-.5,((k*.569840291+.5)%1)-.5; lx,ly=_disc(sub,k); v=cam.view(W,H,jx,jy,lx,ly); env.time=ts; a=_disc(sub,(k*5+2)%sub if sub%5 else (k*3+1)%sub)
            if env.keytype==0:
                d=nrm(env.keydir); R,U,_=_basis(-d); d2=nrm(d+(R*a[0]+U*a[1])*env.soft); kd=env.keydir; env.keydir=tuple(d2); ks=_shadow(env.shc,env.shr,d2,env.shn); ks['pen']=env.soft*1.3/math.sqrt(sub) if env.smooth else 0.   # smooth: wide soft shadows without steps
            else:
                kp=env.keypos; tg=np.array(env.shc,float); dd=tg-np.array(kp,float); R,U,_=_basis(dd); p2=np.array(kp,float)+(R*a[0]+U*a[1])*env.soft; env.keypos=tuple(p2); env.keydir=tuple(nrm(-dd)); ks=_shadowp(p2,tg,env.keyfov,env.shn)
            if not env.keyon: ks['on']=0
            u=(k+.5)/sub; ph=k*2.399963+.4; sy=math.sqrt(1-u*.94); cr=math.sqrt(max(0,1-sy*sy)); ad=(cr*math.cos(ph),sy,cr*math.sin(ph)); ash=_shadow(env.aoc or env.shc,env.aor or env.shr,ad,env.aon,nb=2.2); ash['on']=1 if env.ao else 0
            e=env.rec(); e['aodir']=ad; e['ssg']=env.ssg*(sub/(sub-1.) if k else 0.)  # bounced light comes from the sub-sample before, so the first has none
            if env.keytype==0: env.keydir=kd
            else: env.keypos=kp
            sig=[(d[0],len(d[1])) for d in sh.draws]
            if sig!=s.sig:
                _L.draws_reset(); s.sig=sig
                for (m,i,mt,st) in sh.draws: _L.draw_add(m,_p(i),len(i),_p(mt)); keep.append((i,mt))
            else:
                for j,(m,i,mt,st) in enumerate(sh.draws):
                    if not st: _L.draw_update(j,_p(i),_p(mt)); keep.append((i,mt))
            cs=float(v['f'])*cam.ap/cam.focus if cam.ap>0 else 0.; cmx=H*.06
            _L.sub_render(v.ctypes.data_as(C.c_void_p),e.ctypes.data_as(C.c_void_p),ks.ctypes.data_as(C.c_void_p),ash.ctypes.data_as(C.c_void_p),env.skyA,env.skyB,C.c_float(w),C.c_float(env.refl),C.c_float(cam.focus),C.c_float(cs),C.c_float(cmx))
            vc=cam.view(W,H,jx,jy)
            cur=[]
            for j,p in enumerate(sh.parts):
                p=np.ascontiguousarray(offface(p,cam,sh.faces),f4); cur.append(p)
                if len(p):
                    q=prev[1][j] if prev is not None and j<len(prev[1]) and len(prev[1][j])==len(p) else None
                    _L.particles(vc.ctypes.data_as(C.c_void_p),_p(p),prev[0].ctypes.data_as(C.c_void_p) if q is not None else None,_p(q) if q is not None else None,len(p),C.c_float(w),C.c_float(cam.focus),C.c_float(cs),C.c_float(cmx))
            prev=(vc,cur)
            for p in sh.lines:
                if len(p): p=np.ascontiguousarray(p,f4); _L.lines(vc.ctypes.data_as(C.c_void_p),_p(p),len(p),C.c_float(w))
        pp=dict(exposure=1.,contrast=1.04,sat=1.06,shadow=(0,0,0),high=(0,0,0),vig=.35,grain=.013,fadecol=(0,0,0),fade=0.,bloom=.55,ovglow=0.,lift=0.,rays=0.,rx=.5,ry=.4,rthr=.8,knee=0.); pp.update(mid.post); pp.update(post or {})
        P=np.array([pp['exposure'],pp['contrast'],pp['sat'],*pp['shadow'],*pp['high'],pp['vig'],pp['grain'],*pp['fadecol'],pp['fade'],pp['bloom'],int(t*1000)%100000,pp['ovglow'],pp['lift'],.5,.5],f4)
        X=np.array([1.35/math.sqrt(sub) if mid.cam.ap>0 else 0.,pp['rays'],pp['rx'],pp['ry'],pp['rthr'],pp['knee']],f4)
        ov=None if overlay is None else overlay.ctypes.data_as(C.c_void_p)
        _L.frame_end(ov,_p(P),_p(X),s.out.ctypes.data_as(C.c_void_p)); return s.out
    def stats(s): a=(C.c_long*3)(); _L.stats(a); return list(a)
class Shot:
    def __init__(s,cam,env,**post): s.cam,s.env=cam,env; s.draws=[]; s.parts=[]; s.lines=[]; s.faces=[]; s.post=post   # faces: center and radius of every head in the picture
    def draw(s,mesh,M,mt,tint=(1,1,1),ph=0.,static=False):
        M=np.asarray(M); i=M if M.ndim==2 and M.shape[1]==16 else inst(M,tint,ph); s.draws.append((mesh.id,i if i.dtype==f4 and i.flags['C_CONTIGUOUS'] else np.ascontiguousarray(i,f4),mt,static))
