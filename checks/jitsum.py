"""jitsum2.py A GAP files... : unnatural jerks. A = size of the second difference between motion-blur steps (px); natural gestures stay under about .3"""
import pickle,sys,numpy as np,collections
TA,TG=float(sys.argv[1]),float(sys.argv[2]); J=['shL','elbowL','handL','shR','elbowR','handR','hipL','kneeL','footL','hipR','kneeR','footR']
ALL=[]
for fn in sys.argv[3:]:
    O=pickle.load(open(fn,'rb'))
    for sh,(f0,f1,TR) in O.items():
        for key,d in TR.items():
            fr=sorted({a for a,_ in d}); nj=min(len(v[0]) for v in d.values()); XS={}
            for f in fr:
                S=[d.get((f,k)) for k in range(8)]
                if all(q is not None for q in S): XS[f]=(np.array([q[0][:nj] for q in S]).astype(float),S[0][1])
            for f,(X,h) in XS.items():
                hpx=h*X[0,0,2]
                if hpx<40: continue
                a=np.linalg.norm(X[2:,:,:2]-2*X[1:-1,:,:2]+X[:-2,:,:2],axis=2).max(0); gp=np.zeros(nj)
                if f+1 in XS:
                    Y=XS[f+1][0]; v=((X[-1]-X[-4])/3+(Y[3]-Y[0])/3)/2; gp=np.linalg.norm((Y[0]-X[-1]-9*v)[:,:2],axis=1)
                for j in range(nj):
                    x,y=X[0,j,0],X[0,j,1]
                    if not(-60<x<1980 and -60<y<1140): continue
                    if a[j]>TA: ALL.append((sh,key,J[j],'jerk',f,round(float(a[j]),1),round(float(x)),round(float(y)),round(float(hpx))))
                    if gp[j]>TG: ALL.append((sh,key,J[j],'gap',f,round(float(gp[j]),1),round(float(x)),round(float(y)),round(float(hpx))))
G=collections.OrderedDict()
for a in ALL: G.setdefault((a[0],a[1],a[2]),[]).append(a)
rows=[]
for k,v in G.items():
    v.sort(key=lambda a:a[4]); runs=[[v[0]]]
    for a in v[1:]:
        if a[4]-runs[-1][-1][4]<=3: runs[-1].append(a)
        else: runs.append([a])
    for r in runs:
        mj=max([a[5] for a in r if a[3]=='jerk'],default=0); mg=max([a[5] for a in r if a[3]=='gap'],default=0); rows.append((k[0],k[1],k[2],r[0][4],r[-1][4],len(r),mj,mg,r[0][6],r[0][7],r[0][8]))
for r in rows: print(f'{r[0]:5s} {r[1][0]+("#"+str(r[1][1]) if r[1][1]>1 else ""):10s} {r[2]:7s} {r[3]/30:7.2f}-{r[4]/30:7.2f} n{r[5]:3d} jerk {r[6]:6.1f} gap {r[7]:6.1f} at {r[8]},{r[9]} fig {r[10]}')
print('places',len(rows))
