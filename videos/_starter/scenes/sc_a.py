from film import *
from people import *

@shot(0,12)                                  # on screen from 0 s to 12 s
def opening(t):                              # t = song time in seconds; draw that moment, remember nothing
    cam=Cam((0,1.5,5.2-.12*t),(0,.8,0),34)   # eye, target, field of view
    env=Env(keydir=nrm((.5,.8,.6)),keycol=(2.2,1.8,1.4),sky=(.25,.30,.42),gnd=(.12,.10,.10),shc=(0,.8,0),shr=4.)
    s=Shot(cam,env)
    s.draw(memo('floor',lambda:cyl(6,6,.1,64,'#5a7a5a')),T(0,-.1,0),mat())
    girl=cast('girl'); girl.draw(s,T(0,0,0)@RY(.3*math.sin(t)),dict(head=(.1,0,0)))
    orb(s,(.9,1.1+.1*pulse(t),.4),.5)        # a light that bumps on the beat
    def ly(L,t): L.line(0,t,960,960,size=64)  # sung line 0, each word appears as it is sung
    s.ly=ly
    return s
