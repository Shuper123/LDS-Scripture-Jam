"""brightness swings per shot: whole picture, and worst block of a 8x5 grid"""
from _start import *; FS=ARG[1:]; sh=SH; cuts=CUTS
def turns(x,f0,thr,rel):
    tp=[]; d=0; hi=lo=x[0]
    for i in range(1,len(x)):
        if f0+i in cuts: d=0; hi=lo=x[i]; continue
        v=x[i]
        if d>=0: hi=max(hi,v)
        if d<=0: lo=min(lo,v)
        if d>=0 and hi-v>thr+rel*hi: tp.append((f0+i,'D',hi-v)); d=-1; lo=v
        elif d<=0 and v-lo>thr+rel*lo: tp.append((f0+i,'U',v-lo)); d=1; hi=v
    return tp
for f in FS:
    z=np.load(f); A=z['A'].astype(np.float32); f0=int(z['f0']); n=len(A); G=A[:,:180,:320].reshape(n,5,36,8,40).mean((2,4)); M=A.mean((1,2))
    for a,b,nm in sh:
        i,j=max(a-f0,0),min(b-f0,n)
        if j-i<6: continue
        t=turns(M[i:j],f0+i,3.,.03); w=[(len(turns(G[i:j,y,x],f0+i,12.,.10)),y,x) for y in range(5) for x in range(8)]; w.sort(reverse=True); d=(j-i)/30; st=np.abs(np.diff(M[i:j])); cu=[k for k in range(len(st)) if f0+i+k+1 not in cuts]; mx=max(cu,key=lambda k:st[k]) if cu else 0
        flag='  <<<' if len(t)/d>1.6 or w[0][0]/d>3.2 or st[mx]>12 else ''
        print(f'{nm:5s} {(f0+i)/30:6.1f}-{(f0+j)/30:6.1f} mean {M[i:j].mean():5.0f} turns {len(t):2d} ({len(t)/d:3.1f}/s) | worst block {w[0][0]:2d} turns ({w[0][0]/d:3.1f}/s) at {w[0][1]},{w[0][2]} | biggest one-frame step {st[mx]:4.1f} at {(f0+i+mx+1)/30:.2f}{flag}',' '.join(f'{q[0]/30:.2f}{q[1]}{q[2]:.0f}' for q in t[:10]) if flag else '')
