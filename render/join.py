"""join the finished pieces and put the song under them (nothing is encoded twice)"""
import sys,os,glob,re,subprocess; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../engine'))
import film; from film import *
P=sorted(glob.glob(f'{OUTDIR}/pieces/s?????_?????.mp4')); R=[tuple(map(int,re.findall(r's(\d+)_(\d+)',os.path.basename(p))[0])) for p in P]; e=0
for a,b in R:
    if a!=e: sys.exit(f'frames {e}-{a} are missing or overlap: run farm.py first')
    e=b
if e!=NFRAMES: sys.exit(f'frames {e}-{NFRAMES} are missing: run farm.py first')
song=f"{VDIR}/{META['audio']}"
if not os.path.exists(song): sys.exit(f'the song is not here: put it at {song}')
open(f'{OUTDIR}/list.txt','w').write(''.join(f"file '{p}'\n" for p in P)); o=f"{OUTDIR}/{META['title']} - Music Video.mp4"
cp=['-c:a','copy'] if song.endswith(('.m4a','.mp4','.aac')) else ['-c:a','aac','-b:a','256k']
if NFRAMES/FPS>DUR+.1: cp=['-af','apad','-shortest','-c:a','aac','-b:a','256k']   # the scripture card runs past the song: silence under it
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{OUTDIR}/list.txt','-i',song,'-map','0:v','-map','1:a','-c:v','copy',*cp,'-movflags','+faststart',o[:-4]+'.part.mp4'],check=True); os.rename(o[:-4]+'.part.mp4',o); print(o,round(os.path.getsize(o)/1e6),'MB')
