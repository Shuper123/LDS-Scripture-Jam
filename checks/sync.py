"""how well cuts and big movements land on the drums (run finished.py first)"""
from _start import *; D=np.load(f'{OUTDIR}/D.npy'); S=SONG; H=np.array(S['hits'])[:,0]; DN=np.array(S['down']); F=FR; hf=np.array([F(t) for t in H]); cuts=np.array(sorted(CUTS)[1:])
med=np.array([np.median(D[max(0,i-8):i+9]) for i in range(len(D))]); R=D-med; near=lambda f:np.min(np.abs(hf-f))
off=np.array([(c-hf[np.argmin(np.abs(hf-c))]) for c in cuts]); print('cuts',len(cuts),'offset to nearest drum hit in frames: median |x| %.1f, within 1 frame %d, within 3 frames %d'%(np.median(np.abs(off)),(np.abs(off)<=1).sum(),(np.abs(off)<=3).sum()))
ok=np.ones(len(D),bool); [ok.__setitem__(slice(max(c-1,0),c+2),False) for c in cuts]; idx=[i for i in np.argsort(-np.where(ok,R,-9)) if i>3]; pk=[]
for i in idx:
    if all(abs(i-j)>5 for j in pk): pk.append(i)
    if len(pk)>=120: break
pk=np.array(pk); d=np.array([min(hf-p,key=abs) for p in pk]); chance=np.mean([near(f)<=1 for f in range(60,NFRAMES-60)]); print('120 biggest picture accents (cuts excluded): %d%% land within 1 frame of a drum hit, chance would be %d%%'%(100*np.mean(np.abs(d)<=1),100*chance)); print('histogram of offsets -6..6',[int((d==k).sum()) for k in range(-6,7)])
print('largest jumps not near a hit or cut:',[(round(p/30,2),round(float(R[p]),1)) for p,x in zip(pk,d) if abs(x)>2][:30])
