import numpy as np, librosa, soundfile as sf, json
from scipy.ndimage import gaussian_filter1d
exec(open('beats.py').read().split('# tempo curve')[0].replace("print","(lambda *a,**k:None)"))
z=np.load('beatwork.npz'); b=z['b']
# refine beats: local fit to smooth grid (robust running linear fit), then extend to the ends
i=np.arange(len(b)); sb=np.array([np.polyval(np.polyfit(i[max(0,k-8):k+9],b[max(0,k-8):k+9],1),k) for k in i]); print('beat jitter vs smooth grid: median %.3f max %.3f'%(np.median(abs(sb-b)),abs(sb-b).max()))
beats=sb; down=beats[2::4]
E_={'full':env(full),'voc':env(voc),'low':env(low),'mid':env(mid),'high':env(high),'harm':env(H)}
db=lambda a:20*np.log10(a+1e-5)
print('bar  time   full  voc  low  mid high')
for k in range(0,len(down)-1):
    a,c=int(down[k]*100),int(down[k+1]*100); print(k,f"{down[k]:.2f}",*[f"{db(np.sqrt((E_[q][a:c]**2).mean())):.0f}" for q in ['full','voc','low','mid','high']],end=' ; ' if (k+1)%4 else '\n')
np.savez('env.npz',beats=beats,down=down,**E_,fl=fl,fm=fm,fh=fh)
