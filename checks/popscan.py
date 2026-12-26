"""does anyone, or any single prop, jump in one frame, or appear or vanish while in view?"""
import collections; from _start import *
T0,T1=float(ARG[1]),float(ARG[2]); TH=float(ARG[3]) if len(ARG)>3 else 22.
REC=[]; _od=lumen.Shot.draw; INP=[False]
_mn={}
def mname(i):
    if i not in _mn:
        _mn[i]=f'mesh{i}'
        for k,v in film._memo.items():
            for j,q in enumerate(v if isinstance(v,(list,tuple)) else [v]):
                if getattr(q,'id',None)==i and hasattr(q,'V'): _mn[i]=k if isinstance(k,str) else '_'.join(map(str,k))
    return _mn[i]
def sd(s,mesh,M,mt,tint=(1,1,1),ph=0.,static=False):
    if not INP[0]:
        A=np.asarray(M,float)
        if A.shape==(4,4): REC.append(('prop',mesh.id,A))
        elif A.ndim==2 and A.shape[1]==16 and len(A)==1: REC.append(('prop',mesh.id,np.r_[A[0,:12].reshape(3,4),[[0,0,0,1]]]))
    return _od(s,mesh,M,mt,tint,ph,static)
def pd(s,shot,M,p):
    d=shot.__dict__.setdefault('slots',{}); k=d[id(s)]=d.get(id(s),-1)+1; pr=s.parts(M,p,k); REC.append(('person',s,bones(s,pr,p))); INP[0]=True   # k: which set of clothes, as in Person.draw
    try:
        for m,X,mt,tn in pr: shot.draw(m,X,mt,tn)
    finally: INP[0]=False
lumen.Shot.draw=sd; people.Person.draw=pd; film.Shot.draw=sd
out=[]
for s in film.SHOTS:
    if s[1]<T0 or s[0]>T1: continue
    f0,f1=math.ceil(s[0]*30-1e-6),math.ceil(s[1]*30-1e-6); TR=collections.defaultdict(dict); sub=[]
    for f in range(f0,f1):
        t=min(f/30+1e-4,s[1]-1e-4); REC.clear(); film.FT[0]=f/30; S=s[2](t); cam=S.cam; N=names(); pc=collections.Counter()
        def put(key,P,size):
            x,y,fz=cam.px(P,1920,1080)
            if fz>0: TR[key][f]=(float(x),float(y),float(fz*size))
        for r in REC:
            if r[0]=='person':
                nm=N.get(id(r[1]),'?'); pc[nm]+=1; nm=nm if pc[nm]==1 else f'{nm}#{pc[nm]}'; pr=r[2]; h=float(np.linalg.norm(pr[0][:3,1]))
                put((nm,'chest'),xfp(pr[0],(0,.8,0)),h); put((nm,'head'),pr[1][:3,3],h); put((nm,'handL'),pr[4][:3,3],h); put((nm,'handR'),pr[7][:3,3],h)
                if len(pr)>13: put((nm,'footL'),pr[10][:3,3],h); put((nm,'footR'),pr[13][:3,3],h)
            else:
                k=('prop',r[1]); pc[k]+=1; A=r[2]; sz=float(np.abs(np.linalg.norm(A[:3,:3],axis=0)).max()); 
                if sz>1e-3: put((f'prop{r[1]}',pc[k]),A[:3,3],min(sz,1.))
    cutf=set(F_ for F_ in ())
    for key,d in TR.items():
        fs=sorted(d); 
        vis=lambda q: -80<q[0]<2000 and -80<q[1]<1160
        for i,f in enumerate(fs):
            if i>0 and fs[i-1]==f-1:
                a,b=d[f-1],d[f]; v=math.hypot(b[0]-a[0],b[1]-a[1]); 
                pv=math.hypot(a[0]-d[f-2][0],a[1]-d[f-2][1]) if f-2 in d else 0.; nv=math.hypot(d[f+1][0]-b[0],d[f+1][1]-b[1]) if f+1 in d else 0.
                if (vis(a) or vis(b)) and min(a[2],b[2])>40 and v-1.7*max(pv,nv)>TH and f-2 in d and f+1 in d: out.append((s[2].__name__,f/30,key,'jump',round(v),round(pv),round(nv),round(b[0]),round(b[1])))
            elif i>0 or f>f0:
                if vis(d[f]) and d[f][2]>60 and (i==0 or fs[i-1]!=f-1) and key[1] in('chest',1,2,3): out.append((s[2].__name__,f/30,key,'appears',round(d[f][2]),0,0,round(d[f][0]),round(d[f][1])))
        if fs[-1]<f1-1 and vis(d[fs[-1]]) and d[fs[-1]][2]>60 and key[1] in('chest',1,2,3): out.append((s[2].__name__,fs[-1]/30,key,'vanishes',round(d[fs[-1]][2]),0,0,round(d[fs[-1]][0]),round(d[fs[-1]][1])))
def swapped(o):
    """a prop that bends or opens is drawn as another mesh in every frame: it vanishes here and appears there, in the same place"""
    a,b=('appears','vanishes') if o[3]=='appears' else ('vanishes','appears'); d=-1 if a=='appears' else 1
    return o[3]==a and any(q[3]==b and round((q[1]-o[1])*30)==d and abs(q[7]-o[7])+abs(q[8]-o[8])<40 and abs(q[4]-o[4])<.15*o[4]+4 for q in near.get((o[0],round(o[1]*30)+d),()))
near=collections.defaultdict(list); [near[(o[0],round(o[1]*30))].append(o) for o in out]; out=[o for o in out if o[3]=='jump' or not swapped(o)]
for o in out:
    k=o[2]; nm=k[0]
    if str(nm).startswith('prop'): nm='prop '+mname(int(nm[4:]))+(f'#{k[1]}' if k[1]>1 else '')
    else: nm=f'{nm}.{k[1]}'
    print(f'{o[0]:5s} {o[1]:7.2f} {nm:22s} {o[3]:8s} {o[4]} (before {o[5]}, after {o[6]}) at {o[7]},{o[8]}')
print('done',len(out))
