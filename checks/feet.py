"""Do the people stand on the ground?  python3 checks/feet.py [t0 t1] [step]

For every shot that plays in the town, the lower foot of each person is compared with the road, paving or grass
under it. A line is printed where someone stands more than 3 cm above or below it. People on the dock, in boats,
on steps or in rooms are listed too: look at those by eye.
"""
import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f'{ROOT}/engine'); os.chdir(ROOT)
from film import *
load(MODS)
import people, town as TN

t0, t1 = (float(sys.argv[1]), float(sys.argv[2])) if len(sys.argv) > 2 else (0., 226.); step = float(sys.argv[3]) if len(sys.argv) > 3 else .5
who, place = [], []; pdraw, tdraw = people.Person.draw, TN.draw
names = {}
def spy(s, shot, M, p):
    k = s.k; feet = [people.xfp(M @ S(k), p.get(f, people.IDLE[f])) for f in ('fL', 'fR')]
    if not names: names.update({id(cast(n)): n for n in people.CAST})
    if not p.get('nolegs'): who.append((names.get(id(s), '?'), feet))
    return pdraw(s, shot, M, p)
def tspy(s, P, *a, **k): place.append(P); return tdraw(s, P, *a, **k)
people.Person.draw = spy; TN.draw = tspy; bad = {}
for t in np.arange(t0, t1, step):
    who.clear(); place.clear(); FT[0] = t
    try: f = find(t)
    except Exception: continue
    f[2](t)
    if not place or not who: continue
    P = place[-1]
    for n, feet in who:
        d = min((float(q[1]) - P.floor(q[0], q[2]) for q in feet), key=lambda v: v)
        if abs(d) > .03: bad.setdefault((f[2].__name__, n), []).append((round(float(t), 2), round(d, 3), tuple(np.round(feet[0], 1).tolist())))
for (f, n), v in bad.items(): d = [q[1] for q in v]; print(f'{f:6s} {n:8s} {len(v):3d} times  {min(d):+.3f} .. {max(d):+.3f}   first {v[0][0]} at {v[0][2]}')
