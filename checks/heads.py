"""turntable of the cast in people.py: heads.py out.jpg"""
from _start import *; from people import *
R=Renderer(320,320)
def mk(P,ang):
    def b(ts,first):
        e=Env(keydir=nrm((.5,.7,.8)),keycol=(1.9,1.7,1.5),sky=(.30,.32,.38),gnd=(.14,.12,.12),rimcol=(.5,.5,.6),shc=(0,1.,0),shr=1.6,fogd=0.); c=Cam((0,1.34*P.k,2.15*P.k),(0,1.24*P.k,0),28); s=Shot(c,e,exposure=1.); P.draw(s,RY(ang),dict()); return s
    return b
rows=[]
for nm in list(CAST):
    P=cast(nm)
    r=[cv2.resize(R.frame(mk(P,a),0.,6),(240,240),interpolation=cv2.INTER_AREA).copy() for a in (0,.8,math.pi/2,2.4,math.pi,-.8)]; cv2.putText(r[0],nm,(5,16),0,.5,(255,255,255),1,cv2.LINE_AA); rows.append(np.hstack(r))
h=(len(rows)+1)//2
while len(rows)<2*h: rows.append(np.zeros_like(rows[0]))
cv2.imwrite(ARG[1],np.hstack([np.vstack(rows[:h]),np.vstack(rows[h:])]),[1,90]); print(len(rows))
