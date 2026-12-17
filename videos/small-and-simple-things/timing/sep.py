# isolate the vocal with the UVR MDX-Net "Voc_FT" model
import numpy as np, soundfile as sf, onnxruntime as ort, time, sys
from scipy.signal import stft, istft
y,sr=sf.read('song44.wav',dtype='float32'); y=y.T  # 2,N
so=ort.SessionOptions(); so.intra_op_num_threads=2
s=ort.InferenceSession('models/voc_ft.onnx',so,providers=['CPUExecutionProvider'])
inp=s.get_inputs()[0]; print(inp.name,inp.shape,s.get_outputs()[0].shape)
nfft,hop,dimf,dimt=7680,1024,3072,256
win=np.hanning(nfft+1)[:-1].astype('f4')
chunk=hop*(dimt-1); trim=nfft//2; gen=chunk-2*trim
N=y.shape[1]; pad=gen-N%gen
mix=np.concatenate([np.zeros((2,trim),'f4'),y,np.zeros((2,pad+trim),'f4')],1)
out=np.zeros_like(mix); cnt=np.zeros(mix.shape[1],'f4')
def st(x):
    xp=np.pad(x,((0,0),(nfft//2,nfft//2)),mode='reflect')
    fr=np.lib.stride_tricks.sliding_window_view(xp,nfft,axis=1)[:,::hop]*win
    return np.fft.rfft(fr,axis=-1)  # 2,T,F
def ist(S,L):
    fr=np.fft.irfft(S,nfft,axis=-1)*win; T=fr.shape[1]
    o=np.zeros((2,nfft+hop*(T-1)),'f4'); w=np.zeros(nfft+hop*(T-1),'f4')
    for i in range(T): o[:,i*hop:i*hop+nfft]+=fr[:,i]; w[i*hop:i*hop+nfft]+=win**2
    o=o/np.maximum(w,1e-8); return o[:,nfft//2:nfft//2+L]
t0=time.time(); pos=list(range(0,mix.shape[1]-chunk+1,gen//2*1))
fade=np.ones(chunk,'f4')
for k,i in enumerate(pos):
    S=st(mix[:,i:i+chunk])[:,:,:dimf]                 # 2,T,F
    X=np.stack([S[0].real,S[0].imag,S[1].real,S[1].imag],0).transpose(0,2,1)[None].astype('f4') # 1,4,F,T
    Y=s.run(None,{inp.name:X})[0][0].transpose(0,2,1)  # 4,T,F
    Z=np.zeros((2,Y.shape[1],nfft//2+1),'c8'); Z[0,:,:dimf]=Y[0]+1j*Y[1]; Z[1,:,:dimf]=Y[2]+1j*Y[3]
    w=ist(Z,chunk)*1.021
    out[:,i+trim:i+chunk-trim]+=w[:,trim:chunk-trim]; cnt[i+trim:i+chunk-trim]+=1
    if k%8==0: print(k,len(pos),round(time.time()-t0,1),flush=True)
v=(out/np.maximum(cnt,1))[:,trim:trim+N]
sf.write('vocal44.wav',v.T,44100); sf.write('inst44.wav',(y-v).T,44100)
print('done',round(time.time()-t0,1))
