#!/usr/bin/env python3
"""Add audio and visible Polish lyrics to the time-varying 3-D animation."""
from pathlib import Path
import shutil, subprocess, sys
try:
 import imageio_ffmpeg
 ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
 ffmpeg=shutil.which('ffmpeg')
if not ffmpeg: raise SystemExit('Install ffmpeg or pip install imageio-ffmpeg')
root=Path(__file__).resolve().parent.parent
video=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path('/tmp/gary-frames.mp4')
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/'Gaciu-animatic.mp4'
audio=root/'20261208211010-c42ec0b84a-e2sy4iztv-60fps-online-video-cutter-com-1.mp4_denoise_mt_1_dry.mp3'
subs=root/'animatic'/'lyrics-pl.srt'
# Pass a relative, controlled filename to libass so colons/quotes in a user's
# absolute working directory do not get interpreted as filter syntax.
style='FontName=DejaVu Sans,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=20'
filters="tpad=stop_mode=clone:stop_duration=0.5,minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir,scale=960:540:flags=lanczos,subtitles=animatic/lyrics-pl.srt:force_style='"+style+"',format=yuv420p"
cmd=[ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(video),'-i',str(audio),'-i',str(subs),'-filter_complex','[0:v]'+filters+'[v]','-map','[v]','-map','1:a','-map','2:s','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','192k','-c:s','mov_text','-disposition:s:0','0','-metadata:s:s:0','language=pol','-metadata:s:s:0','handler_name=Polish lyrics','-t','89.064','-movflags','+faststart',str(out)]
subprocess.run(cmd,cwd=root,check=True)
print('Created',out)
