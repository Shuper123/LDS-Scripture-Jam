"""what clash.py found, the worst first: summ.py MIN_PIXELS out.json[,more.json] [scene,scene] [most per scene] [all]
(all: also what the camera cannot see)"""
import json,sys,collections
A=[a for a in sys.argv[1:] if a!='all']; E=[]; [E.extend(json.load(open(f))) for f in A[1].split(',')]; mn=float(A[0]); only=A[2].split(',') if len(A)>2 and A[2] else None; ALL='all' in sys.argv
g=collections.defaultdict(list); [g[(e[1],e[2],e[3],e[4],e[5],e[6] if e[2] in('pair','self') else '')].append(e) for e in E if ALL or e[11]>0]
o=collections.defaultdict(list)
for k,v in g.items():
    m=max(v,key=lambda e:e[8])
    if m[8]<mn or (only and k[0] not in only): continue
    o[k[0]].append((m[8],k,min(e[0] for e in v),max(e[0] for e in v),len(set(e[0] for e in v)),m))
for s,L in o.items():
    print(f'--- {s}')
    for px,k,a,b,n,m in sorted(L,key=lambda q:-q[0])[:int(A[3]) if len(A)>3 else 40]: print(f'  {px:5.0f}px {m[7]:.3f}  {k[1]:6s} {k[2]}{"."+k[3] if k[3] else ""} x {k[4]}{"."+k[5] if k[5] else ""}  {a:.1f}-{b:.1f} ({n}) worst {m[0]:.2f}s at {m[9]},{m[10]} seen {m[11]:.0%}')
