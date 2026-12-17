"""flicker in the finished film: load.py VIDEO.mp4 f.npy  then  flick.py f.npy"""
from _start import *; O=ARG[1]; sh=SH; cuts=CUTS
A=np.load(O,mmap_mode='r'); n=len(A); M=np.array([A[i].mean() for i in range(n)])
name=lambda f: next((s[2] for s in sh if s[0]<=f<s[1]),'?')
print('== whole-picture brightness swings (up then down, cuts excluded) ==')
# turning points of mean brightness inside each shot
for a,b,nm in sh:
    seg=M[a:b]; ev=[]; last=seg[0]; d=0; hi=lo=seg[0]; tp=[]
    for i in range(1,len(seg)):
        if a+i in cuts: last=hi=lo=seg[i]; d=0; continue
        v=seg[i]
        if d>=0 and v>hi: hi=v; hii=i
        if d<=0 and v<lo: lo=v; loi=i
        if d>=0 and hi-v>3.0+.02*hi: tp.append((a+i,'D',hi-lo)); d=-1; lo=v
        elif d<=0 and v-lo>3.0+.02*lo: tp.append((a+i,'U',hi-lo)); d=1; hi=v
    if len(tp)>=3: 
        k=len(tp)/((b-a)/30); amp=np.percentile(seg,95)-np.percentile(seg,5); print(f'{nm:5s} {a/30:6.1f}-{b/30:6.1f}  turns {len(tp):3d}  per s {k:4.1f}  range {amp:5.1f}  at',' '.join(f'{f/30:.2f}{u}' for f,u,_ in tp[:16]))
print('== local flicker (pixels that jump and jump back) ==')
R=[]; P=np.zeros((n,18,32),np.float32)
for i in range(1,n-1):
    if any(c in cuts for c in (i,i+1)): continue
    p,q,r=A[i-1].astype(np.int16),A[i].astype(np.int16),A[i+1].astype(np.int16); s=np.abs(2*q-p-r); f=np.abs(r-p); k=np.maximum(s-f*1.5-6,0).astype(np.float32); P[i]=k.reshape(18,20,32,20).mean((1,3))
for a,b,nm in sh:
    s=P[a:b]; w=s.mean(0); y,x=np.unravel_index(np.argmax(w),w.shape); mx=s.max((1,2)); t=np.argsort(-mx)[:3]
    print(f'{nm:5s} {a/30:6.1f}-{b/30:6.1f}  mean {1000*s.mean():6.1f}  worst area {w.max():5.2f} at x{(x+.5)/32:.2f} y{(y+.5)/18:.2f}   peaks',' '.join(f'{(a+i)/30:.2f}:{mx[i]:.0f}' for i in t))
