import pickle, json, numpy as np, re
from scipy.ndimage import gaussian_filter1d
res=pickle.load(open('cand.pkl','rb')); z=np.load('env.npz')
fix={(153.31,'at'):155.49,(153.31,'last'):156.17,(143.15,'words'):143.65,(186.43,'at'):189.73,(186.43,'last'):190.09}
lines=[];
for u in res:
    best={k:max([c for c in u['cand'] if c[0][0]==k],key=lambda c:c[1]) for k in 'ON'}
    st=[]
    for w,o,n in zip(u['words'],best['O'][2],best['N'][2]):
        s=(o[0]+n[0])/2 if abs(o[0]-n[0])<.16 else n[0]
        if w=='Small' and abs(o[0]-n[0])<.16: s=o[0]+.03
        key=(round(u['t'],2),w); s=fix.get(key,s); st.append([s,max(o[1],n[1])])
    st[0][0]=max(st[0][0],u['t']-.05)
    for i in range(1,len(st)): st[i][0]=max(st[i][0],st[i-1][0]+.08)
    for li,l in enumerate(u['lines']):
        idx=[i for i,q in enumerate(u['li']) if q==li]; ws=[]
        for i in idx:
            nx=st[i+1][0] if i+1<len(st) else min(u['end'],st[i][0]+2.2); ws.append(dict(w=u['words'][i],s=round(st[i][0],3),e=round(max(min(nx,st[i][1]+.25),st[i][0]+.1),3)))
        lines.append(dict(text=l['text'],sec=u['sec'],echo=l['echo'],s=ws[0]['s'],words=ws))
for i,l in enumerate(lines): l['next']=lines[i+1]['s'] if i+1<len(lines) else 226.0
def nz(a,lo,hi): d=20*np.log10(a+1e-5); return np.clip((d-lo)/(hi-lo),0,1)
def ds(a): return [round(float(x),3) for x in a]
b=z['beats']; hits=[]
fl,fm,fh=z['fl'],z['fm'],z['fh']; nl,nm=np.percentile(fl,98),np.percentile(fm,98)
for i in range(len(b)):
    k=int(round(b[i]*100)); L=float(fl[max(0,k-5):k+6].max()/nl) if k<len(fl) else 0; M=float(fm[max(0,k-5):k+6].max()/nm) if k<len(fm) else 0; hits.append([round(float(b[i]),3),round(min(L,1.5),2),round(min(M,1.5),2)])
env=dict(full=ds(gaussian_filter1d(nz(z['full'],-34,-14),6)),slow=ds(gaussian_filter1d(nz(z['full'],-30,-15),45)),low=ds(gaussian_filter1d(nz(z['low'],-42,-18),3)),voc=ds(gaussian_filter1d(nz(z['voc'],-38,-18),4)),high=ds(gaussian_filter1d(nz(z['high'],-52,-32),3)))
json.dump(dict(dur=225.9735,beats=[h[0] for h in hits],down=[round(float(x),3) for x in z['down']],hits=hits,lines=lines,env=env),open('../song.json','w'))
print(len(lines),'lines',sum(len(l['words']) for l in lines),'words')
for l in lines: print(f"{l['s']:.2f} {'(e)' if l['echo'] else ''} "+' '.join(f"{w['w']}@{w['s']:.2f}" for w in l['words'])) if l['s']>140 or l['echo'] else None
