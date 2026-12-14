#!/usr/bin/env python3
"""Assemble the rendered 3-D keyframes, original audio and optional subtitles."""
from pathlib import Path
import os, shutil, subprocess, sys, tempfile
try:
 import imageio_ffmpeg
 ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
 ffmpeg = shutil.which('ffmpeg')
if not ffmpeg:
 raise SystemExit('Install ffmpeg or pip install imageio-ffmpeg')
root=Path(__file__).resolve().parent.parent
frames=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'frames'
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/'Gaciu-animatic.mp4'
audio=root/'20261208211010-c42ec0b84a-e2sy4iztv-60fps-online-video-cutter-com-1.mp4_denoise_mt_1_dry.mp3'
subs=root/'animatic'/'lyrics-pl.srt'
shots=[('01_alone',8),('02_bowl',3),('03_door',11),('04_memory',7),('05_window',8),('06_street',10),('07_snail',7),('08_dream',6),('09_window',6),('10_reunion',9),('11_peanut',7),('12_ring',7.084)]
def run(args): subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y',*map(str,args)],check=True)
with tempfile.TemporaryDirectory(prefix='gaciu-') as temp:
 temp=Path(temp); clips=[]
 for i,(name,duration) in enumerate(shots):
  print('Encoding',name,flush=True)
  image=frames/(name+'.png'); clip=temp/(f'{i:02}.mp4'); clips.append(clip)
  # A slow camera push is intentional: this is a keyframe animatic rather than full character animation.
  vf="zoompan=z='min(zoom+0.00035,1.09)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=960x540:fps=24,format=yuv420p"
  run(['-loop','1','-framerate','24','-i',image,'-t',str(duration),'-vf',vf,'-an','-c:v','libx264','-preset','veryfast','-crf','19',clip])
 listing=temp/'list.txt'; listing.write_text(''.join("file '"+str(c)+"'\n" for c in clips))
 run(['-f','concat','-safe','0','-i',listing,'-i',audio,'-i',subs,'-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','192k','-c:s','mov_text','-metadata:s:s:0','language=pol','-metadata:s:s:0','handler_name=Polish lyrics (provided)','-t','89.064','-movflags','+faststart',out])
print('Created',out)
