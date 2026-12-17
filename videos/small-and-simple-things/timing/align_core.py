import numpy as np, soundfile as sf, onnxruntime as ort, re, json, time
from scipy.signal import resample_poly
v,sr=sf.read('vocal44.wav',dtype='float32'); v=v.mean(1); v16=resample_poly(v,160,441).astype('f4'); sf.write('vocal16.wav',v16,16000)
raw=[]
for b in open('subs.srt').read().strip().split('\n\n'):
    L=b.split('\n'); g=list(map(int,re.match(r'(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)',L[1]).groups()))
    raw.append((g[0]*3600+g[1]*60+g[2]+g[3]/1000,g[4]*3600+g[5]*60+g[6]+g[7]/1000,' '.join(L[2:]).strip()))
secs=[];cur=None
for s,e,x in raw:
    if x.startswith('['): cur=dict(name=x.strip('[]').split(' - ')[0],t=s,lines=[]); secs.append(cur); continue
    cur['lines'].append(dict(text=x.strip('()').strip(),cue=s,echo=x.startswith('(')))
for i,c in enumerate(secs): c['end']=secs[i+1]['t'] if i+1<len(secs) else 225.9
so=ort.SessionOptions(); so.intra_op_num_threads=2
def viterbi(lp,tok,blank):
    T=lp.shape[0]; L=len(tok); S=2*L+1; st=[blank]*S
    for i,t in enumerate(tok): st[2*i+1]=t
    st=np.array(st); D=np.full(S,-1e9); D[0]=lp[0,st[0]]; D[1]=lp[0,st[1]]; bp=np.zeros((T,S),'i1')
    can2=np.zeros(S,bool); 
    for s in range(2,S): can2[s]= st[s]!=blank and st[s]!=st[s-2]
    for t in range(1,T):
        a=D; b=np.concatenate([[-1e9],D[:-1]]); c=np.concatenate([[-1e9,-1e9],D[:-2]]); c=np.where(can2,c,-1e9)
        m=np.stack([a,b,c]); k=m.argmax(0); D=m[k,np.arange(S)]+lp[t,st]; bp[t]=k
    s=int(S-1 if D[S-1]>D[S-2] else S-2); path=np.zeros(T,'i4')
    for t in range(T-1,-1,-1): path[t]=s; s=int(s)-int(bp[t,s])
    return path,st
