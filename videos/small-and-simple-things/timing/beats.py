import numpy as np, librosa, soundfile as sf, json
from scipy.signal import butter, sosfiltfilt, find_peaks
from scipy.ndimage import gaussian_filter1d
y,sr=sf.read('inst44.wav',dtype='float32'); y=y.mean(1); voc,_=sf.read('vocal44.wav',dtype='float32'); voc=voc.mean(1); full,_=sf.read('song44.wav',dtype='float32'); full=full.mean(1)
hop=441 # 100 Hz
def env(x): n=len(x)//hop; return np.sqrt((x[:n*hop].reshape(n,hop)**2).mean(1)+1e-12)
H,P=librosa.effects.hpss(y,margin=1.0)
def band(x,lo,hi): 
    if lo<=0: s=butter(4,hi,'low',fs=sr,output='sos')
    elif hi>=sr/2: s=butter(4,lo,'high',fs=sr,output='sos')
    else: s=butter(4,[lo,hi],'band',fs=sr,output='sos')
    return sosfiltfilt(s,x).astype('f4')
low,mid,high=band(y,0,130),band(P,180,2500),band(P,6000,1e9)
def flux(x,s=1.0):
    e=env(x); d=np.maximum(np.diff(np.log(e+1e-4),prepend=np.log(e[0]+1e-4)),0); d2=np.maximum(np.diff(e,prepend=e[0]),0); return gaussian_filter1d(d2,s)
fl,fm,fh=flux(low),flux(mid),flux(high)
on=librosa.onset.onset_strength(y=y,sr=sr,hop_length=hop); on=on[:len(fl)] if len(on)>len(fl) else np.pad(on,(0,len(fl)-len(on)))
nov=on/on.std()+fl/fl.std()*.6+fm/fm.std()*.6
# tempo curve: autocorrelation in 12 s windows around 125-142 bpm
T=len(nov)/100
for c in range(10,220,15):
    w=nov[max(0,c*100-700):c*100+700]; w=w-w.mean(); ac=np.correlate(w,w,'full')[len(w)-1:]; best=max(((ac[int(round(l))]+ac[int(round(2*l))]+ac[int(round(4*l))]+ac[int(round(8*l))]),60/(l/100)) for l in np.arange(40,50,.125)); print(c,'bpm %.1f'%best[1],end=' | ')
print()
# DP beat tracking with slowly varying period
def dp(nov,p0=45.8,lo=42.5,hi=48.5,alpha=90):
    n=len(nov); D=np.zeros(n); B=np.full(n,-1); nv=gaussian_filter1d(nov,1.2); nv=nv/nv.std(); ks=np.arange(int(lo),int(hi)+2)
    for t in range(n):
        if t>ks[-1]:
            c=[D[t-k]-alpha*np.log(k/p0)**2 for k in ks]; j=int(np.argmax(c)); D[t]=nv[t]+c[j]; B[t]=t-ks[j]
        else: D[t]=nv[t]
    t=int(np.argmax(D[-60:])+n-60); out=[]
    while t>=0: out.append(t); t=B[t]
    return np.array(out[::-1])/100
b=dp(nov); ib=np.diff(b); print(len(b),'beats; first',b[:8],'median ibi',np.median(ib)); 
sm=gaussian_filter1d(ib,6); print('smoothed ibi at:',[(round(b[i],1),round(60/sm[i],1)) for i in range(0,len(sm),35)])
cue=[43.31,45.51,50.67,57.95,61.57,65.31,67.46,72.58,75.79,78.91,81.81,87.22,101.38,114.59,116.72,121.87,129.02,132.59,136.27,143.15,157.95,164.99,172.06,175.6,179.23,186.43,196.87]
for q in cue:
    i=int(np.argmin(abs(b-q))); print(f"{q:.2f}->beat#{i} {b[i]:.2f} ({b[i]-q:+.2f})",end='  ')
print()
np.savez('beatwork.npz',b=b,fl=fl,fm=fm,fh=fh,nov=nov)
