"""find lyric lines that are still fading while the next line already appears in the same place"""
import json; from _start import *; film.OUTMAX.clear(); import cairocffi as cairo
srf=cairo.ImageSurface(cairo.FORMAT_ARGB32,64,64); c=cairo.Context(srf); D={}
class Rec:
    def line(s,li,t,x,y,size=70,font='Film Text',al='c',out=None,maxw=1620,lead=.06,**k):
        if not isinstance(li,int): return
        ws=LINES[li]['words']; film._font(c,font,size); txt=[w['w'] for w in ws]; adv=lambda q:c.text_extents(q)[4]; sp=adv(' ')*1.02; wd=[adv(q) for q in txt]; tot=sum(wd)+sp*(len(wd)-1)
        if tot>maxw: size*=maxw/tot; tot=maxw
        x0=x-tot/2 if al=='c' else x if al=='l' else x-tot
        if out is None: out=min(LINES[li]['next']-.04,ws[-1]['s']+3.2) if 'next' in LINES[li] else ws[-1]['e']+.6
        D.setdefault((li,cur),[]).append((t,x0,x0+tot,y-size*.75,y+size*.25,ws[0]['s']-lead,out,ws[-1]['s'],ws[-1]['e']))
    def __getattr__(s,n): return lambda *a,**k:None
R=Rec()
for k,s in enumerate(film.SHOTS):
    cur=k
    for f in range(math.ceil(s[0]*30),math.ceil(s[1]*30),4):
        film.FT[0]=f/30; S=s[2](min(f/30,s[1]-1e-4)); 
        if getattr(S,'ly',None): S.ly(R,f/30)
OUT={}
for (a,k),A in D.items():
    for (b,k2),B in D.items():
        if k2!=k or b<=a: continue
        p,q=A[0],B[0]; ov=min(p[2],q[2])-max(p[1],q[1])>8 and min(p[4],q[4])-max(p[3],q[3])>4
        if ov and q[5]<p[6]+.28: OUT[a]=min(OUT.get(a,99999),q[5]); print(f'line {a}->{b} in {film.SHOTS[k][2].__name__}: old line fades {p[6]:.2f}-{p[6]+.28:.2f}, last word sung {p[7]:.2f}-{p[8]:.2f}, new line appears {q[5]:.2f}')
json.dump(OUT,open(f'{VDIR}/outmax.json','w')); print(len(OUT),'overlaps')
