"""every check starts here: it loads the film of the chosen video (VIDEO=folder-name)"""
import sys,os,glob; ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,ROOT+'/engine'); ARG=sys.argv[:]
import film; from film import *
film.load(film.MODS); import people,lumen
FR=lambda t:int(np.ceil(t*30-1e-6)); SH=[(FR(s[0]),FR(s[1]),s[2].__name__) for s in film.SHOTS]; CUTS=set([s[0] for s in SH]+[FR(a) for a in film.innercuts()])
def finished(t):
    """a frame of the rendered pieces, or None"""
    f=int(round(t*30))
    for p in glob.glob(f'{OUTDIR}/pieces/s?????_?????.mp4'):
        a,e=int(os.path.basename(p)[1:6]),int(os.path.basename(p)[7:12])
        if a<=f<e: c=cv2.VideoCapture(p); c.set(1,f-a); return c.read()[1]
def names():
    d={id(p):n for n,p in people._P.items()}
    for k,v in film._memo.items():
        if isinstance(v,people.Person): d[id(v)]=k if isinstance(k,str) else '_'.join(map(str,k))
        if isinstance(v,dict): d.update({id(q):n for n,q in v.items() if isinstance(q,people.Person)})
    return d
PN=['body','head','upperarmL','forearmL','handL','upperarmR','forearmR','handR','thighL','shinL','shoeL','thighR','shinR','shoeR']
def pieces(P,pr,p):
    """what Person.parts drew, by body part: [(name, [parts])] in the order of PN. The body and the head are several meshes, and how many depends on the clothes and on the face"""
    a=len(P.body()); b=a+len(P.head(p.get('face','open'))); return list(zip(PN,[pr[:a],pr[a:b],*[[x] for x in pr[b:]]]))
def bones(P,pr,p): """one matrix per body part, in the order of PN"""; return [x[0][1] for _,x in pieces(P,pr,p)]
