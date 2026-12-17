"""draws assets/glory.png (the small picture used inside a later scene): python3 videos/small-and-simple-things/assets/make_glory.py"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../engine'))
import film; from film import *
load(['sc_f']); R=Renderer(900,900); cv2.imwrite(f'{VDIR}/assets/glory.png',frame(R,157.75,16,lyr=False))
