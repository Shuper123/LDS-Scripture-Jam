"""the film: song timing, lights and particles, lyrics, the shot list, and frame/clip/sheet rendering"""
import json, sys, subprocess, time, os, importlib, cv2, cairocffi as cairo
from world import *
# ------------------------------------------------------------------ which video (set VIDEO=folder-name to work on another one)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); VIDEO=os.environ.get('VIDEO','small-and-simple-things'); VDIR=f'{ROOT}/videos/{VIDEO}'; OUTDIR=f'{ROOT}/out/{VIDEO}'
META=json.load(open(f'{VDIR}/video.json')); sys.path.insert(0,f'{VDIR}/scenes')
SONG=json.load(open(f'{VDIR}/song.json')); BEATS=np.array(SONG['beats']); DOWN=np.array(SONG['down']); LINES=SONG['lines']; ENV_={k:np.array(v) for k,v in SONG['env'].items()}; DUR=SONG['dur']; FPS=30; NFRAMES=int(DUR*FPS)
HITS=np.array(SONG['hits'])
from endcard import EndCard
CARD=EndCard(META['endcard']) if META.get('endcard',{}).get('start') is not None else None   # the closing scripture page (engine/endcard.py)
# ------------------------------------------------------------------ film time and video time
# Scenes, lyrics and song.json all count in film seconds (the song the film was cut to). When a new mix of the song
# keeps the words but drifts in tempo, video.json's "sync" lists [film second, second in the new mix] pairs, and every
# video frame is drawn at the film second that lines up with it. Without "sync" the two clocks are the same.
from scipy.interpolate import PchipInterpolator
_SP=np.array(META['sync']['points'],float) if 'sync' in META else None
def _mk(a,b):
    f=PchipInterpolator(a,b); d=f.derivative()
    return (lambda x: float(f(x)) if a[0]<=x<=a[-1] else float(x-a[0]+b[0] if x<a[0] else x-a[-1]+b[-1])), (lambda x: float(d(x)) if a[0]<=x<=a[-1] else 1.)
if _SP is not None: _ftv,_rate=_mk(_SP[:,1],_SP[:,0]); _vtf,_=_mk(_SP[:,0],_SP[:,1])
else: _ftv=_vtf=lambda x:x; _rate=lambda x:1.
def film_t(v): """video (= audio) second -> film second"""; return _ftv(v)
def video_t(t): """film second -> video second"""; return _vtf(t)
def film_rate(v): """film seconds that pass per video second at video second v (below 1 where the new mix is slower)"""; return _rate(v)
NFRAMES=int(video_t(max(DUR,CARD.end if CARD else 0))*FPS)
def ev(k,t): a=ENV_[k]; x=clamp(t*100,0,len(a)-1.001); i=int(x); return float(a[i]+(a[i+1]-a[i])*(x-i))
def swell(d,tau,at=.10):
    """an accent that rises over three frames and then fades, so nothing ever jumps in a single frame"""
    if d<-at*.4: return 0.
    a=min((d+at*.4)/at,1.); return a*a*(3-2*a)*math.exp(-max(d-at*.6,0.)/tau)
def pulse(t,tau=.22,every=1,off=2,lead=0.):
    """decaying pulse on the beat grid (off=2 -> downbeat phase)"""
    b=BEATS[(off%every)::every]; i=np.searchsorted(b,t+lead,side='right')-1; a=swell(t+lead-b[i],tau) if i>=0 else 0.; return max(a,swell(t+lead-b[i+1],tau)) if i+1<len(b) else a
def beatpos(t): i=int(clamp(np.searchsorted(BEATS,t,side='right')-1,0,len(BEATS)-2)); return i-2+(t-BEATS[i])/(BEATS[i+1]-BEATS[i])
def beat_t(n): n+=2; i=int(clamp(math.floor(n),0,len(BEATS)-2)); return float(BEATS[i]+(BEATS[i+1]-BEATS[i])*(n-i))
def bar(k): return float(DOWN[k])
def hitd(t,ts,tau=.25): return swell(t-ts,tau)
def shake(t,a,s=0.): return np.array([math.sin(t*13+s)*.6+math.sin(t*23+s*2)*.4,math.sin(t*15+1.3+s)*.6+math.sin(t*25+s)*.4,0])*a
# ------------------------------------------------------------------ light helpers
GOLD=np.array([1.,.66,.24]); WARM=np.array([1.,.52,.20]); COOL=np.array([.45,.62,1.])
def part(p,c,s,disc=0.): return np.array([[p[0],p[1],p[2],c[0],c[1],c[2],s,disc,0.]],f4)
def parts(P,c,s,disc=0.):
    P=np.asarray(P,float); n=len(P); o=np.zeros((n,9),f4); o[:,:3]=P; o[:,3:6]=c; o[:,6]=s; o[:,7]=disc; return o
def orb(sh,p,pw=1.,s=.05,fog=.02,rng=14.,c=GOLD,lit=1.,halo=1.):
    """the light"""
    p=np.asarray(p,float); sh.parts.append(np.concatenate([part(p,(26*pw,21*pw,13*pw),s*1.0),part(p,np.array([9,5.2,1.7])*pw,s*2.6),part(p,np.array([1.5,.8,.24])*pw*halo,s*8.)]))
    if lit>0: sh.env.light(p,c*6.*pw*lit*s/.05*.5,.06,fog*pw*.22,rng)
def nearfade(P,eye,d0=.5,d1=2.):
    """0..1 per particle: sparks dim as they come right up to the lens, so none ever bursts across the picture"""
    d=np.linalg.norm(np.asarray(P)-np.asarray(eye),axis=1); x=np.clip((d-d0)/(d1-d0),0,1); return (x*x*(3-2*x))[:,None]
def facefree(s,P,a=.90,b=1.14):
    """0..1 per spark: those that would shine in front of a head go out, as if they rose behind it, so the features stay clear. Call it after the people are drawn"""
    q=np.asarray(P,float)-s.cam.eye; w=q@s.cam.F; k=np.ones(len(q))
    for c,r in s.faces:
        d=c-s.cam.eye; D=float(d@s.cam.F)
        if D<.2: continue
        x=np.clip((np.linalg.norm(q/np.maximum(w,.02)[:,None]-d/D,axis=1)*D/r-a)/(b-a),0,1); k*=np.where((w>.02)&(w<D),x*x*(3-2*x),1.)
    return k[:,None]
_dust={}
def dust(t,n,box,seed=0,c=(2.2,1.4,.5),s=.012,sp=.12,up=.05,tw=1.):
    k=(n,seed); 
    if k not in _dust: r=rnd(seed); _dust[k]=(r.rand(n,3),r.uniform(0,TAU,(n,3)),r.uniform(.5,1.5,n))
    q,ph,w=_dust[k]; lo,hi=np.array(box[0],float),np.array(box[1],float); L=hi-lo; P=q*L; P[:,0]+=np.sin(t*.5*w+ph[:,0])*sp*3; P[:,2]+=np.cos(t*.43*w+ph[:,1])*sp*3; P[:,1]=(P[:,1]+t*up*w*L[1]*.2+np.sin(t*.7*w+ph[:,2])*sp)%L[1]; e=np.clip(np.minimum(P[:,1],L[1]-P[:,1])/(.15*L[1]),0,1); a=(.35+.65*(.5+.5*np.sin(t*2.1*w+ph[:,0]*3))**2*tw)*e
    return parts(P+lo,np.outer(a,c),s*w)
_star={}
def stars(t,n=900,seed=1,R=400.,c=(1.,1.05,1.25),lo=-.1,a=1.,s=1.,eye=(0,0,0),tw=.5):
    k=(n,seed,lo)
    if k not in _star: r=rnd(seed); y=r.uniform(lo,1,n); th=r.uniform(0,TAU,n); q=np.sqrt(1-y*y); _star[k]=(np.c_[q*np.cos(th),y,q*np.sin(th)],r.rand(n)**4,r.uniform(0,TAU,n),r.rand(n))
    d,m,ph,h=_star[k]; b=(.16+2.4*m)*(1-tw*.5+tw*.5*np.sin(t*(1.2+2*h)+ph))*a; C=np.array(c)*(1+np.outer(h-.5,[.5,0,-.5])); return parts(np.asarray(eye)+d*R,C*b[:,None]*2.2,(.55+1.5*m)*s*R/400)
def cosdir(d,s): return np.maximum(d@nrm(s),0)[:,None]
def grad(d,stops):
    h=d[:,1]; ys=[s[0] for s in stops]; cs=np.array([col(s[1])*(s[2] if len(s)>2 else 1) for s in stops]); return np.stack([np.interp(h,ys,cs[:,k]) for k in range(3)],1)
_skyslots={}
def sky(name,fn,N=512):
    """register sky textures lazily: returns slot index (8 slots, LRU)"""
    if name in _skyslots: s=_skyslots.pop(name); _skyslots[name]=s; return s
    if len(_skyslots)<8: s=len(_skyslots)
    else: old=next(iter(_skyslots)); s=_skyslots.pop(old)
    sky_tex(s,fn,N); _skyslots[name]=s; return s
def mirx(m,sd=-1):
    """a true mirrored copy of a mesh (left/right), so light falls on it correctly"""
    if sd>0: return m
    V=m.V.copy(); V[:,0]*=-1; V[:,3]*=-1; return Mesh(V,m.F[:,::-1].copy())
_memo={}
def memo(k,fn):
    if k not in _memo: _memo[k]=fn()
    return _memo[k]
# ------------------------------------------------------------------ lyrics
W,H=1920,1080
KEY=set(META['gold_words'])
def _font(c,f,s): c.select_font_face(f); c.set_font_size(s)
CREAM_=(1.,.957,.878); GOLD_=(1.,.80,.42)
def _c(v): return tuple(float(x) for x in v)
OUTMAX=json.load(open(f'{VDIR}/outmax.json')) if os.path.exists(f'{VDIR}/outmax.json') else {}
class Lyr:
    """draws sung words; each word ignites as it is sung"""
    def __init__(s): s.surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); s.buf=None; s.used=False
    def begin(s): 
        s.c=c=cairo.Context(s.surf); c.set_operator(cairo.OPERATOR_CLEAR); c.paint(); c.set_operator(cairo.OPERATOR_OVER); s.used=False; s.soft=[]; return c
    def glow(s,path,k,size):
        """remember these letters for the soft shadow laid under bright-scene lyrics"""
        if not s.soft: s.ss=cairo.ImageSurface(cairo.FORMAT_A8,W,H); s.sc=cairo.Context(s.ss)
        s.soft.append(size); c=s.sc; c.set_matrix(s.c.get_matrix()); c.append_path(path); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_source_rgba(0,0,0,k); c.set_line_width(size*.09); c.stroke_preserve(); c.fill()
    def done(s):
        if not s.used: return None
        s.surf.flush(); d=np.frombuffer(s.surf.get_data(),np.uint8)
        if not s.soft: return d
        s.ss.flush(); st=s.ss.get_stride(); m=np.frombuffer(s.ss.get_data(),np.uint8).reshape(H,st)[:,:W]; ry=np.where(m.max(1)>0)[0]; rx=np.where(m.max(0)>0)[0]
        if not len(ry): return d
        z=max(s.soft); g=int(z*.9); y0,y1,x0,x1=max(ry[0]-g,0)//4*4,min(ry[-1]+g,H),max(rx[0]-g,0)//4*4,min(rx[-1]+g,W); q=cv2.resize(m[y0:y1,x0:x1],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype(np.float32)/255
        a=1-(1-np.minimum(cv2.GaussianBlur(q,(0,0),z*.045)*.95,.60))*(1-np.minimum(cv2.GaussianBlur(q,(0,0),z*.015)*.70,.50)); a=cv2.resize(a,(x1-x0,y1-y0),interpolation=cv2.INTER_LINEAR)
        o=d.reshape(H,W,4).copy(); r=o[y0:y1,x0:x1].astype(np.float32); v=a*(255-r[...,3]); r[...,0]+=v*.085; r[...,1]+=v*.030; r[...,2]+=v*.035; r[...,3]+=v; o[y0:y1,x0:x1]=np.clip(r,0,255).astype(np.uint8); return o.ravel()
    def line(s,li,t,x,y,size=70,font='Film Text',al='c',out=None,col_=CREAM_,key=GOLD_,maxw=1620,fin=.17,rise=16,shade=1.,stay=.45,track=0.,ups=False,lead=.06,hot=1.,keys=None,wave=0.):
        L=LINES[li] if isinstance(li,int) else li; ws=L['words']; t0=ws[0]['s']-lead; 
        if out is None: out=min(L['next']-.04,ws[-1]['s']+3.2) if 'next' in L else ws[-1]['e']+.6
        fs,fe=out,out+.28
        if isinstance(li,int) and str(li) in OUTMAX: fe=OUTMAX[str(li)]-.01; fs=max(min(out,fe-.24),ws[-1]['s']+.20); fe=max(fe,fs+.08) # gone before the next line lands on the same spot
        if t<t0 or t>fe+.02: return
        c=s.c; s.used=True; txt=[w['w'].upper() if ups else w['w'] for w in ws]; _font(c,font,size); 
        adv=lambda q: c.text_extents(q)[4]+track*size*len(q)
        sp=adv(' ')*1.02; wd=[adv(q) for q in txt]; tot=sum(wd)+sp*(len(wd)-1)
        if tot>maxw: size*=maxw/tot; _font(c,font,size); sp=adv(' ')*1.02; wd=[adv(q) for q in txt]; tot=sum(wd)+sp*(len(wd)-1)
        px=x-tot/2 if al=='c' else x if al=='l' else x-tot; ao=1-sm(fs,fe,t); ks=KEY if keys is None else keys
        for i,(w,q) in enumerate(zip(ws,txt)):
            a=lin(w['s']-lead,w['s']-lead+fin,t); 
            if a>0:
                e=eout(a); yy=y+rise*(1-e)-6*(1-ao)+(wave*math.sin(t*2.2+i*.8) if wave else 0); ht=hot*math.exp(-max(0,t-w['s'])/.38); k=w['w'].strip(',?.').strip() in ks or w['w'].lower().strip(',?.') in ks; base=np.array(key if k else col_); cl=base*(1-ht*.6)+np.array([1.,.93,.70])*ht*.6; al_=e*ao
                c.save(); c.translate(px+wd[i]/2,yy); z=1+.07*(1-e)+.025*ht; c.scale(z,z); c.translate(-wd[i]/2,0)
                if track: 
                    c.new_path(); xx=0
                    for ch in q: c.move_to(xx,0); c.text_path(ch); xx+=c.text_extents(ch)[4]+track*size
                else: c.move_to(0,0); c.text_path(q)
                c.set_line_join(cairo.LINE_JOIN_ROUND)
                if shade>1.3: s.glow(c.copy_path(),al_*ao*min((shade-.6)/1.4,1.),size)
                for lw,aa in ((.34,.07),(.22,.10),(.12,.16),(.05,.26)): c.set_source_rgba(.035,.03,.085,min(aa*al_*ao*min(shade,1.35),.9)); c.set_line_width(size*lw); c.stroke_preserve()
                c.set_source_rgba(*_c(np.clip(cl,0,1)),al_); c.fill(); c.restore()
            px+=wd[i]+sp
    def text(s,txt,t,t0,t1,x,y,size,font='Film Text',a=1.,col_=CREAM_,fi=.8,fo=.8,track=0.,al='c',shade=1.):
        k=sm(t0,t0+fi,t)*(1-sm(t1-fo,t1,t))*a
        if k<=.003: return
        c=s.c; s.used=True; _font(c,font,size); w=sum(c.text_extents(ch)[4]+track*size for ch in txt) if track else c.text_extents(txt)[4]; px=x-w/2 if al=='c' else x; c.save(); c.new_path()
        if track:
            for ch in txt: c.move_to(px,y); c.text_path(ch); px+=c.text_extents(ch)[4]+track*size
        else: c.move_to(px,y); c.text_path(txt)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        for lw,aa in ((.3,.07),(.18,.10),(.08,.16)): c.set_source_rgba(.035,.03,.085,aa*k*shade); c.set_line_width(size*lw); c.stroke_preserve()
        c.set_source_rgba(*col_,k); c.fill(); c.restore()
LY=Lyr()
# ------------------------------------------------------------------ hero 3D words
HERO=f'{ROOT}/fonts/FilmHero.ttf'
def hero(li,size=2.,depth=.5,c='#ffd690',side='#a8582a',em=.25,ups=True,key=None,sem=0.):
    """per word meshes for a line: list of (mesh, x, sung time)"""
    def mk():
        ws=LINES[li]['words']; s=' '.join(w['w'] for w in ws); s=s.upper() if ups else s; m,w=text_mesh(s,HERO,size,depth,c,side,em,.01,sem=sem); return [(a,x,q['s']) for (a,x),q in zip(m,ws)],w
    return memo(('hero',li,size,depth,str(c),str(side),em,ups,key),mk)
# ------------------------------------------------------------------ shots
SHOTS=[]
def shot(t0,t1,sub=8,shutter=.5):
    """a scene from t0 to t1. sub: how many moments blend into one frame, a number or a function of t (thin bright things that fly past need more, or they show as a row of lines)"""
    def d(f): SHOTS.append((t0,t1,f,sub,shutter)); return f
    return d
def load(mods):
    SHOTS.clear()
    for m in mods: importlib.import_module(m)
    SHOTS.sort(key=lambda s:s[0]); return SHOTS
MODS=sorted(f[:-3] for f in os.listdir(f'{VDIR}/scenes') if f.startswith('sc_') and f.endswith('.py'))
def innercuts(): return [x for m in MODS for x in getattr(sys.modules.get(m),'INNER_CUTS',[])]
def find(t):
    for s in SHOTS:
        if s[0]<=t<s[1]: return s
    return None
FT=[0.]
def frame(R,t,sub=None,lyr=True,rate=1.):
    """the picture at film second t; rate shortens the shutter where film time runs slow"""
    if CARD and CARD.alpha(t)>0:
        k=CARD.alpha(t); return CARD.frame(t,None if k>=1 or find(t) is None else _frame(R,t,sub,lyr,rate),R.W,R.H)
    return _frame(R,t,sub,lyr,rate)
def _frame(R,t,sub=None,lyr=True,rate=1.):
    FT[0]=t; s=find(t)
    if s is None: return np.zeros((R.H,R.W,3),np.uint8)
    t0,t1,f,n,sh=s; n=n(t) if callable(n) else n; LY.begin(); b=lambda ts,first: f(min(ts,t1-1e-4))
    sh0=f(min(t+.001,t1-1e-4)); 
    if lyr and getattr(sh0,'ly',None): sh0.ly(LY,t)
    ov=LY.done()
    if ov is not None and (R.W,R.H)!=(W,H): ov=np.ascontiguousarray(cv2.resize(ov.reshape(H,W,4),(R.W,R.H),interpolation=cv2.INTER_AREA)).ravel()
    return R.frame(b,t,sub or n,sh/FPS*rate,ov,dict(ovglow=sh0.post.get('ovglow',.16)))
def sheet(ts,out,w=640,cols=3,sub=5,lab=True):
    R=Renderer(w,w*9//16); ims=[]; tt=time.time()
    for t in ts:
        im=frame(R,t,sub).copy(); 
        if lab: cv2.putText(im,f'{t:.2f}',(8,20),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1,cv2.LINE_AA)
        ims.append(im)
    while len(ims)%cols: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(out,np.vstack([np.hstack(ims[i:i+cols]) for i in range(0,len(ims),cols)])); print('sheet',out,f'{(time.time()-tt)/len(ts):.2f}s/frame')
STILL=math.ceil(video_t(CARD.still)*FPS) if CARD else NFRAMES   # the first frame of the finished scripture page: from here to the end the picture stands still
def ranges(n=113):
    """the film cut into pieces of n frames; the page that stands still is one long piece"""
    e=STILL//n*n; return [(a,a+n) for a in range(0,e,n)]+[(a,NFRAMES) for a in (e,) if e<NFRAMES]
def clip(f0,f1,out,w=1920,sub=None,crf=14,preset='veryfast'):
    # a key frame every 2 s, but none while the page stands still: there each one would show as a tiny pulse
    R=Renderer(w,w*9//16); tmp=out[:-4]+'.part.mp4'; p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{w}x{w*9//16}','-r',str(FPS),'-i','-','-c:v','libx264','-preset',preset,'-crf',str(crf),*(['-maxrate','32M','-bufsize','64M'] if w>=1920 else []),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','9999','-force_key_frames',','.join(f'{(f-f0)/FPS:.4f}' for f in range(f0,f1,60) if f==f0 or f<STILL),tmp],stdin=subprocess.PIPE); t0=time.time()
    for f in range(f0,f1):
        v=f/FPS; p.stdin.write(frame(R,film_t(v),sub,rate=film_rate(v)).tobytes())   # frames count in video time
        if (f-f0)%60==0: print(f'{f} ({f/FPS:.1f}s) {f-f0}/{f1-f0} {(time.time()-t0)/(f-f0+1):.2f}s/f',flush=True)
    p.stdin.close(); assert p.wait()==0; os.rename(tmp,out)
if __name__=='__main__':
    sys.modules['film']=sys.modules['__main__']; a=sys.argv[1:]; load(a[a.index('-m')+1].split(',') if '-m' in a else MODS)
    if '-m' in a: i=a.index('-m'); a=a[:i]+a[i+2:]
    if a[0]=='sheet': sheet([float(x) for x in a[4:]],a[1],int(a[2]),int(a[3]))
    elif a[0]=='still': R=Renderer(int(a[3]) if len(a)>3 else 1280,(int(a[3]) if len(a)>3 else 1280)*9//16); cv2.imwrite(a[2],frame(R,float(a[1]),int(a[4]) if len(a)>4 else 8)); print(R.stats())
    elif a[0]=='clip': clip(int(float(a[1])*FPS+.5),int(float(a[2])*FPS+.5),a[3],int(a[4]),int(a[5]) if len(a)>5 else None)
    elif a[0]=='frames': clip(int(a[1]),int(a[2]),a[3],int(a[4]))
