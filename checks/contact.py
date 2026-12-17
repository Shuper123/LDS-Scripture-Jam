"""contact sheets of the whole film: contact.py 0 2.0 and contact.py 1 2.0 (two workers, one picture every 2 s)"""
from _start import *; k=int(ARG[1]); step=float(ARG[2]); os.makedirs(f'{OUTDIR}/sheets',exist_ok=True)
W=960; R=Renderer(W,W*9//16); ts=np.arange(step/2,DUR,step); per=24
for p in range(0,(len(ts)+per-1)//per):
    if p%2!=k: continue
    ims=[]
    for t in ts[p*per:(p+1)*per]:
        im=cv2.resize(frame(R,math.floor(t*30)/30,3),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(im,f'{math.floor(t*30)/30:.2f}',(6,16),0,.45,(0,0,0),3,cv2.LINE_AA); cv2.putText(im,f'{math.floor(t*30)/30:.2f}',(6,16),0,.45,(255,255,255),1,cv2.LINE_AA); ims.append(im)
    while len(ims)<per: ims.append(np.zeros_like(ims[0]))
    cv2.imwrite(f'{OUTDIR}/sheets/c{p:02d}.jpg',np.vstack([np.hstack(ims[i:i+4]) for i in range(0,per,4)]),[1,90]); print(p,flush=True)
