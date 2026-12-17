"""is every sung word on screen long enough to read?"""
from _start import *; V={}
class Rec:
    def line(s,li,t,x,y,size=70,out=None,lead=.06,fin=.17,**k):
        if not isinstance(li,int): return
        L=LINES[li]; ws=L['words']
        if out is None: out=min(L['next']-.04,ws[-1]['s']+3.2) if 'next' in L else ws[-1]['e']+.6
        fs,fe=out,out+.28
        if str(li) in film.OUTMAX: fe=film.OUTMAX[str(li)]-.01; fs=max(min(out,fe-.24),ws[-1]['s']+.20); fe=max(fe,fs+.08)
        ao=1-sm(fs,fe,t)
        for i,w in enumerate(ws):
            if eout(lin(w['s']-lead,w['s']-lead+fin,t))*ao>.5: V.setdefault((li,i),[]).append(t)
    def __getattr__(s,n): return lambda *a,**k:None
R=Rec()
for s in film.SHOTS:
    for f in range(math.ceil(s[0]*30-1e-6),math.ceil(s[1]*30-1e-6)):
        film.FT[0]=f/30
        if f%10==0 or 'S' not in globals() or cur is not s: S=s[2](min(f/30,s[1]-1e-4)); cur=s
        if getattr(S,'ly',None): S.ly(R,f/30)
big=set(META.get('lines_3d',[])); bad=0 # lines drawn as 3D words, not as lyrics
for li,L in enumerate(LINES):
    if li in big: continue
    for i,w in enumerate(L['words']):
        v=V.get((li,i),[]); n=len(v)/30; late=(v[0]-w['s']) if v else 9
        if n<.45 or late>.12: bad+=1; print(f'line {li} "{w["w"]}" sung {w["s"]:.2f}-{w["e"]:.2f} shown {n:.2f}s starting {late:+.2f}s')
print('words checked',sum(len(L['words']) for i,L in enumerate(LINES) if i not in big),'problems',bad)
