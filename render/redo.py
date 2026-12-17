"""after changing a scene: draw its pieces again and swap them in. redo.py 2260_2373 ... (frames) or redo.py 75.3-87 ... (seconds)"""
import sys,os,time; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../engine')); A=sys.argv[1:]
import film; from film import *
load(MODS); D=f'{OUTDIR}/pieces'; P=113; Q=[]
for q in A:
    if '_' in q: Q.append(tuple(map(int,q.split('_'))))
    else: a,b=map(float,q.split('-')); Q+=[(i,min(i+P,NFRAMES)) for i in range(0,NFRAMES,P) if i<b*FPS and i+P>a*FPS]
Q=list(dict.fromkeys(Q)); print('pieces',Q,flush=True); [os.makedirs(f'{D}/{x}',exist_ok=True) for x in ('new','previous')]
for a,b in Q:
    n=f's{a:05d}_{b:05d}.mp4'; t=time.time(); clip(a,b,f'{D}/new/{n}',1920,None,20,'medium')
    if os.path.exists(f'{D}/{n}'): os.rename(f'{D}/{n}',f'{D}/previous/{int(time.time())}_{n}')
    os.rename(f'{D}/new/{n}',f'{D}/{n}'); print(f'REDONE {a}-{b} {(time.time()-t)/60:.1f} min',flush=True)
print('REDO FINISHED',flush=True)
