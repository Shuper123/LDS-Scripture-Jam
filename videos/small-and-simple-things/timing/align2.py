import numpy as np, soundfile as sf, onnxruntime as ort, re, json, librosa, time
from scipy.signal import resample_poly
from align_core import *
mix,_=sf.read('song44.wav',dtype='float32'); m16=resample_poly(mix.mean(1),160,441).astype('f4')
srcs={'voc':v16,'mix':m16,'blend':(v16*.75+m16*.25).astype('f4')}
DUR=len(v16)/16000
def lsm(l): l=l-l.max(-1,keepdims=True); return l-np.log(np.exp(l).sum(-1,keepdims=True))
def sliding(run,x,stride,V,win=11.0,hop=5.5):
    T=int(DUR/stride)+2; A=np.zeros((T,V),'f4'); Wt=np.zeros(T,'f4'); a=0.
    while a<DUR-1:
        b=min(DUR,a+win); lp=run(x[int(a*16000):int(b*16000)]); n=lp.shape[0]; w=np.minimum(np.arange(n)+1,np.arange(n)[::-1]+1).astype('f4'); w=np.minimum(w/ (n*.25),1)**2+1e-3
        i0=int(round(a/stride)); k=min(n,T-i0); A[i0:i0+k]+=lp[:k]*w[:k,None]; Wt[i0:i0+k]+=w[:k]; a+=hop
    return A/np.maximum(Wt,1e-6)[:,None]
# omni
tokO={}
for l in open('models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-2025-11-12/tokens.txt',encoding='utf8'):
    k,i=l.rstrip('\n').rsplit(' ',1); tokO.setdefault(k if k!='' else ' ',int(i))
chars=sorted(set("abcdefghijklmnopqrstuvwxyz'")); keep=[0,tokO[' ']]+[tokO[c] for c in chars]; mapO={' ':1,**{c:i+2 for i,c in enumerate(chars)}}
sO=ort.InferenceSession('models/sherpa-onnx-omnilingual-asr-1600-languages-300M-ctc-2025-11-12/model.onnx',so,providers=['CPUExecutionProvider'])
def runO(x): x=(x-x.mean())/(x.std()+1e-7); return lsm(sO.run(None,{'x':x[None].astype('f4')})[0][0])[:,keep]
# nemo conformer (bpe pieces)
tokN={}
for l in open('models/sherpa-onnx-nemo-ctc-en-conformer-large/tokens.txt',encoding='utf8'):
    k,i=l.rstrip('\n').rsplit(' ',1); tokN[k]=int(i)
sN=ort.InferenceSession('models/sherpa-onnx-nemo-ctc-en-conformer-large/model.onnx',so,providers=['CPUExecutionProvider'])
fb=librosa.filters.mel(sr=16000,n_fft=512,n_mels=80,fmin=0,fmax=8000,norm='slaney',htk=False)
def runN(x):
    y=np.concatenate([x[:1],x[1:]-.97*x[:-1]]); S=np.abs(librosa.stft(y,n_fft=512,hop_length=160,win_length=400,window='hann',center=True))**2
    M=np.log(fb@S+2**-24); M=(M-M.mean(1,keepdims=True))/(M.std(1,keepdims=True)+1e-5); M=M[None].astype('f4')
    return sN.run(None,{'audio_signal':M,'length':np.array([M.shape[2]],'i8')})[0][0]
def bpe(w):
    s='▁'+w; o=[]
    while s:
        for n in range(min(len(s),6),0,-1):
            if s[:n] in tokN: o.append(tokN[s[:n]]); s=s[n:]; break
        else: s=s[1:]
    return o
LP={}
for name,x in srcs.items():
    t0=time.time(); LP['O_'+name]=(sliding(runO,x,.02,len(keep)),.02,'O'); LP['N_'+name]=(sliding(runN,x,.04,129),.04,'N'); print(name,round(time.time()-t0,1),flush=True)
np.savez_compressed('lp.npz',**{k:v[0] for k,v in LP.items()})
# group cues into alignment units (echo joins previous line)
units=[]
for c in secs:
    for i,l in enumerate(c['lines']):
        if l['echo']: units[-1]['lines'].append(l); continue
        units.append(dict(sec=c['name'],secT=c['t'],t=l['cue'],lines=[l]))
for i,u in enumerate(units): u['end']=units[i+1]['t'] if i+1<len(units) else 225.9
res=[]
for u in units:
    a,b=max(0,u['t']-.30),min(225.9,u['end']+.22); words=[(li,w) for li,l in enumerate(u['lines']) for w in l['text'].split()]; cand=[]
    for k,(lp,st_,kind) in LP.items():
        seg=lp[int(a/st_):int(b/st_)]; seq=[];own=[]
        for wi,(li,w) in enumerate(words):
            cl=re.sub(r"[^a-z']",'',w.lower())
            if kind=='O':
                if wi: seq.append(1);own.append(-1)
                for ch in cl: seq.append(mapO[ch]);own.append(wi)
            else:
                for q in bpe(cl): seq.append(q);own.append(wi)
        if len(seg)<len(seq)+2: continue
        p,st=viterbi(seg,seq,0 if kind=='O' else 128); W=[]
        for wi in range(len(words)):
            fr=[t for t in range(len(p)) if p[t]%2==1 and own[p[t]//2]==wi]; W.append((a+fr[0]*st_,a+(fr[-1]+1)*st_,float(np.mean([seg[t,st[p[t]]] for t in fr]))))
        cand.append((k,float(np.mean([x[2] for x in W])),W))
    u['words']=[w for _,w in words]; u['li']=[l for l,_ in words]; u['cand']=cand; res.append(u)
import pickle; pickle.dump(res,open('cand.pkl','wb'))
for u in res:
    best={k:max([c for c in u['cand'] if c[0][0]==k],key=lambda c:c[1]) for k in 'ON'}
    print(f"{u['t']:7.2f} {u['sec'][:6]:6s} O:{best['O'][0][2:]:5s}{best['O'][1]:6.2f} N:{best['N'][0][2:]:5s}{best['N'][1]:6.2f} | "+' '.join(f"{w}:{o[0]-u['t']:+.2f}/{n[0]-u['t']:+.2f}" for w,o,n in zip(u['words'],best['O'][2],best['N'][2])))
