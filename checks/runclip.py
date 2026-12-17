"""who or what passes through what: runclip.py EVERY_N_FRAMES T0 T1 out.json [scene,scene]  then  summ.py MIN_PIXELS out.json  (NOPROP=name,name skips props)"""
import sys; STEP=int(sys.argv[1]); T0=float(sys.argv[2]); T1=float(sys.argv[3]); OUT=sys.argv[4]; ONLY=sys.argv[5].split(',') if len(sys.argv)>5 else None
from clip import *; from clip import _C,_od,_pd
NOPROP=os.environ.get('NOPROP','').split(','); EV=[]; ERR=collections.Counter(); t00=time.time()
def mname(m):
    for k,v in film._memo.items():
        if v is m: return k if isinstance(k,str) else '_'.join(map(str,k))
        if isinstance(v,(list,tuple)) and any(q is m for q in v if not isinstance(q,np.ndarray)): return (k if isinstance(k,str) else '_'.join(map(str,k)))+'[]'
    return f'mesh{len(m.F)}'
_mn={}
def add(t,sh,cam,kind,a,pa,b,pb,d,pt):
    x,y,f=cam.px(pt,1920,1080); 
    if f<=0 or not(-60<x<1980 and -60<y<1140): return
    EV.append((t,sh,kind,a,pa,b,pb,round(d,4),round(d*f,1),round(float(x)),round(float(y))))
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1 or (ONLY and s[2].__name__ not in ONLY): continue
    f0,f1=math.ceil(s[0]*30-1e-6),math.ceil(s[1]*30-1e-6)
    for f in range(f0,f1,STEP):
        t=f/30+1e-4; 
        if not T0<=t<=T1: continue
        REC.clear(); film.FT[0]=f/30
        try: S=s[2](min(t,s[1]-1e-4))
        except Exception as e: ERR[s[2].__name__+repr(e)[:80]]+=1; continue
        cam=S.cam; N=names(); ps=[]; pc=collections.Counter()
        for r in REC:
            if r[0]!='person': continue
            P=r[1]; nm=N.get(id(P),'?'); pc[nm]+=1; nm=nm if pc[nm]==1 else f'{nm}#{pc[nm]}'; W_=wparts(r[2]); lo=np.min([w['lo'] for w in W_],0); hi=np.max([w['hi'] for w in W_],0); c=(lo+hi)/2; x,y,fz=cam.px(c,1920,1080); 
            if fz<=0 or fz*(hi[1]-lo[1])<45 or not(-400<x<2320 and -500<y<1580): continue
            ps.append((nm,W_,lo,hi,P.k))
        # people against each other
        for i in range(len(ps)):
            for j in range(i+1,len(ps)):
                a,b=ps[i],ps[j]
                if (a[2]>b[3]).any() or (a[3]<b[2]).any(): continue
                best={}
                for A in a[1]:
                    for B in b[1]:
                        if (A['lo']>B['hi']).any() or (A['hi']<B['lo']).any(): continue
                        for X,Y in ((A,B),(B,A)):
                            d,p=pen(X,Y); k=(A['part'],B['part'])
                            if d>.012 and d>best.get(k,(0,))[0]: best[k]=(d,p)
                for (pa,pb),(d,p) in best.items(): add(f/30,s[2].__name__,cam,'pair',a[0],pa,b[0],pb,d,p)
        # a person against themselves
        for nm,W_,lo,hi,K in ps:
            g=collections.defaultdict(list); [g[w['part']].append(w) for w in W_]
            for pa,pbs in (('handL',('body','head')),('handR',('body','head')),('forearmL',('body','head')),('forearmR',('body','head')),('upperarmL',('head',)),('upperarmR',('head',)),('thighL',('forearmL','forearmR','handL','handR')),('thighR',('forearmL','forearmR','handL','handR'))):
                for pb in pbs:
                    bd=0; bp=None
                    for A in g[pa]:
                        for B in g[pb]:
                            for X,Y in ((A,B),(B,A)):
                                d,p=pen(X,Y)
                                if d>bd: bd,bp=d,p
                    if bd>.018: add(f/30,s[2].__name__,cam,'self',nm,pa,nm,pb,bd,bp)
        # people against things
        for r in (REC if s[2].__name__ not in NOPROP else []):
            if r[0]!='prop': continue
            m,M,mt=r[1],r[2],r[3]
            I=M[:,:12].reshape(-1,3,4) if (M.ndim==2 and M.shape[1]==16) else M[None,:3,:4]
            if len(I)>120 or len(m.F)>400000: continue
            cs=comps(m)
            if len(cs)>3000: continue
            if id(m) not in _mn: _mn[id(m)]=mname(m)
            for X in I:
                if abs(np.linalg.det(X[:,:3]))<1e-12: continue
                for nm,W_,lo,hi,K in ps:
                    for ci,c in enumerate(cs):
                        if not c['closed'] or c['n']<8: continue
                        cc=(c['lo']+c['hi'])/2; hh=(c['hi']-c['lo'])/2; wc=X[:,:3]@cc+X[:,3]; wh=np.abs(X[:,:3])@hh
                        if (wc-wh>hi).any() or (wc+wh<lo).any(): continue
                        V=c['V']@X[:,:3].T+X[:,3]; B=dict(V=V,F=c['F'],lo=V.min(0),hi=V.max(0),closed=True,S=V[np.linspace(0,len(V)-1,min(len(V),60)).astype(int)]); best={}
                        for A in W_:
                            if (A['lo']>B['hi']).any() or (A['hi']<B['lo']).any(): continue
                            for Z,Y in ((A,B),(B,A)):
                                d,p=pen(Z,Y)
                                if d>.015 and d>best.get(A['part'],(0,))[0]: best[A['part']]=(d,p)
                        for pa,(d,p) in best.items(): add(f/30,s[2].__name__,cam,'prop',nm,pa,_mn[id(m)],f'c{ci}',d,p)
    print(s[2].__name__,f'{time.time()-t00:.0f}s events {len(EV)}',flush=True); json.dump(EV,open(OUT,'w'))
json.dump(EV,open(OUT,'w')); print('errors',dict(ERR))
