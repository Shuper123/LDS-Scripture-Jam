"""render the whole film in pieces; run one worker per CPU core, finished pieces are kept: farm.py [FRAMES_PER_PIECE=113] [rev]"""
import sys,os,time; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../engine')); A=sys.argv[1:]
import film; from film import *
load(MODS); D=f'{OUTDIR}/pieces'; os.makedirs(D,exist_ok=True); P=int(A[0]) if A and A[0].isdigit() else 113; order=[(a,min(a+P,NFRAMES)) for a in range(0,NFRAMES,P)]
if 'rev' in A: order=order[::-1]
for a,b in order:
    o=f'{D}/s{a:05d}_{b:05d}.mp4'; l=o+'.lock'
    if os.path.exists(o): continue
    try: os.mkdir(l)
    except FileExistsError: continue
    t=time.time(); clip(a,b,o,1920,None,18,'medium'); os.rmdir(l); print(f'DONE {a}-{b} {(time.time()-t)/60:.1f} min',flush=True)
print('WORKER FINISHED',flush=True)
