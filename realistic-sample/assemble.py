#!/usr/bin/env python3
"""Combine Blender frames with the reference's matching audio and supplied lyric."""
from pathlib import Path
import shutil, subprocess, sys
try:
 import imageio_ffmpeg
 ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
 ffmpeg=shutil.which('ffmpeg')
if not ffmpeg: raise SystemExit('Install FFmpeg or imageio-ffmpeg')
root=Path(__file__).resolve().parent.parent
frames=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path('/tmp/realistic-frames')
out=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else root/'Gary-realistic-3D-sample.mp4'
source=next(root.glob('INIJm25Z1*.mp4'))
style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=14'
filters="tpad=stop_mode=clone:stop_duration=0.4,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc,subtitles=reference-sample/sample-lyrics.srt:force_style='"+style+"',format=yuv420p"
cmd=[ffmpeg,'-hide_banner','-loglevel','error','-y','-framerate','10','-start_number','1','-i',str(frames/'%04d.png'),'-ss','1.6','-i',str(source),'-filter_complex','[0:v]'+filters+'[v]','-map','[v]','-map','1:a:0','-t','3.2','-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out)]
subprocess.run(cmd,cwd=root,check=True)
print('Created',out)
