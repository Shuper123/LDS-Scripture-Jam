"""after changing a scene: draw its pieces again and swap them in. redo.py 2260_2373 ... (frames) or redo.py 75.3-87 ... (seconds)"""
import sys,os,re,time; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../engine')); A=sys.argv[1:]
import film; from film import *
load(MODS); D=f'{OUTDIR}/pieces'; P=113; Q=[]
for q in A:
    if '_' in q: Q.append(tuple(map(int,q.split('_'))))
    else: a,b=q.split('-'); a=float(a); b=NFRAMES/FPS if b=='end' else float(b); Q+=[(i,min(i+P,NFRAMES)) for i in range(0,NFRAMES,P) if i<b*FPS and i+P>a*FPS]   # 'end' for b means to the last frame
Q=list(dict.fromkeys(Q)); print('pieces',Q,flush=True); [os.makedirs(f'{D}/{x}',exist_ok=True) for x in ('new','previous')]
for a,b in Q:
    n=f's{a:05d}_{b:05d}.mp4'; t=time.time(); clip(a,b,f'{D}/new/{n}',1920,None,20,'medium')
    for o in os.listdir(D):   # the old piece, and any piece cut at different frames that overlaps it (the film got longer or shorter)
        m=re.fullmatch(r's(\d+)_(\d+)\.mp4',o)
        if m and int(m[1])<b and int(m[2])>a: os.rename(f'{D}/{o}',f'{D}/previous/{int(time.time())}_{o}')
    os.rename(f'{D}/new/{n}',f'{D}/{n}'); print(f'REDONE {a}-{b} {(time.time()-t)/60:.1f} min',flush=True)
print('REDO FINISHED',flush=True)
