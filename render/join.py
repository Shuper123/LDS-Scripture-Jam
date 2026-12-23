"""join the finished pieces and put the song under them (nothing is encoded twice)"""
import sys,os,glob,re,subprocess; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../engine'))
import film; from film import *
P=sorted(glob.glob(f'{OUTDIR}/pieces/s?????_?????.mp4')); R=[tuple(map(int,re.findall(r's(\d+)_(\d+)',os.path.basename(p))[0])) for p in P]; e=0
for a,b in R:
    if a!=e: sys.exit(f'frames {e}-{a} are missing or overlap: run farm.py first')
    e=b
if e!=NFRAMES: sys.exit(f'frames {e}-{NFRAMES} are missing: run farm.py first')
song=sys.argv[1] if len(sys.argv)>1 else f"{VDIR}/{META['audio']}"   # join.py other-mix.wav: the same picture under another mix
if not os.path.exists(song): sys.exit(f'the song is not here: put it at {song}')
open(f'{OUTDIR}/list.txt','w').write(''.join(f"file '{p}'\n" for p in P)); o=f"{OUTDIR}/{META['title']} - Music Video.mp4"
# the song is decoded and encoded once, in one pass, never copied: copying an Opus or odd AAC track into the MP4 can leave clicks.
# apad + -shortest: silence under the scripture card once the song is over
cp=['-af','apad','-shortest','-c:a','aac','-b:a','320k','-ar','48000']
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{OUTDIR}/list.txt','-i',song,'-map','0:v','-map','1:a','-c:v','copy',*cp,'-movflags','+faststart',o[:-4]+'.part.mp4'],check=True); os.rename(o[:-4]+'.part.mp4',o); print(o,round(os.path.getsize(o)/1e6),'MB')
# the picture alone, to lay a new mix under later without drawing anything again: join.py with another song, or any editor
v=o[:-4]+' (picture only).mp4'; subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{OUTDIR}/list.txt','-c','copy','-movflags','+faststart',v],check=True); print(v)
