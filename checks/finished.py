"""measured checks on the finished film (size, audio sync, black or frozen frames, does it move on the drums): finished.py VIDEO.mp4"""
import json,subprocess; from _start import *; V=ARG[1]; S=SONG
p=json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',V],capture_output=True,text=True).stdout)
for s in p['streams']: print(s['codec_type'],s['codec_name'],s.get('width',''),s.get('height',''),s.get('r_frame_rate',''),'frames',s.get('nb_frames'),'dur',s.get('duration'),'kbps',int(s.get('bit_rate',0))//1000)
print('size MB',int(p['format']['size'])/1e6,'dur',p['format']['duration'])
# 1. audio: same song, zero lag
import scipy.signal as sg
def pcm(f,a='0:a:0'): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-map',a,'-ac','1','-ar','8000','-f','f32le','-'],capture_output=True).stdout,np.float32)
a,b=pcm(V),pcm(f"{VDIR}/{META['audio']}"); n=min(len(a),len(b)); c=sg.correlate(a[:n],b[:n],'full',method='fft'); lag=(np.argmax(c)-(n-1))/8000; print('audio lag %.4f s, corr %.4f, len diff %.3f s'%(lag,np.corrcoef(a[:n],b[:n])[0,1],(len(a)-len(b))/8000))
# 2. picture: frame changes, black and frozen frames
c=cv2.VideoCapture(V); pr=None; D=[]; M=[]
while True:
    ok,im=c.read()
    if not ok: break
    g=cv2.resize(im,(192,108),interpolation=cv2.INTER_AREA).astype(np.float32); M.append(g.mean()); D.append(0 if pr is None else float(np.abs(g-pr).mean())); pr=g
D,M=np.array(D),np.array(M); np.save(f'{OUTDIR}/D.npy',D); print('decoded frames',len(D))
bl=np.where(M<4)[0]; print('near-black frames:',len(bl),'ranges',[(round(x[0]/FPS,2),round(x[-1]/FPS,2)) for x in np.split(bl,np.where(np.diff(bl)>1)[0]+1) if len(x)])
fr=np.where(D[1:]<.02)[0]+1; print('frozen frames:',len(fr),[round(x/FPS,2) for x in fr[:20]])
# 3. does the picture move on the drums? compare change on the hit frame with random frames nearby
H=np.array(S['hits']); med=np.array([np.median(D[max(0,i-8):i+9]) for i in range(len(D))]); R=D/(med+.15)
def at(ts,off=0): f=np.floor(np.array(ts)*FPS+1e-6).astype(int)+1+off; f=f[(f>2)&(f<len(D)-3)]; return f
for nm,ts in (('kick+snare hits',H[:,0]),('downbeats',S['down']),('all beats',S['beats'])):
    pk=[np.median(R[at(ts,o)]) for o in range(-6,7)]; print(nm,len(ts),'median relative change by frame offset -6..+6:',' '.join(f'{x:.2f}' for x in pk))
