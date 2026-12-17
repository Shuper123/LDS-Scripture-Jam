import json,sys,collections
E=[]; [E.extend(json.load(open(f))) for f in sys.argv[2].split(',')]; mn=float(sys.argv[1]); only=sys.argv[3].split(',') if len(sys.argv)>3 else None
g=collections.defaultdict(list); [g[(e[1],e[2],e[3],e[4],e[5],e[6] if e[2]!='prop' else '')].append(e) for e in E]
o=collections.defaultdict(list)
for k,v in g.items():
    m=max(v,key=lambda e:e[8]); 
    if m[8]<mn or (only and k[0] not in only): continue
    o[k[0]].append((m[8],k,min(e[0] for e in v),max(e[0] for e in v),len(set(e[0] for e in v)),m))
for s,L in o.items():
    print(f'--- {s}')
    for px,k,a,b,n,m in sorted(L,key=lambda q:-q[0])[:int(sys.argv[4]) if len(sys.argv)>4 else 40]: print(f'  {px:5.0f}px {m[7]:.3f}  {k[1]:4s} {k[2]}.{k[3]} x {k[4]}{"."+k[5] if k[5] else ""}  {a:.1f}-{b:.1f} ({n}) worst {m[0]:.2f}s at {m[9]},{m[10]}')
