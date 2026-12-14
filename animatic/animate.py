#!/usr/bin/env python3
"""Render genuine time-varying 3-D frames to an intermediate video.

Run from any directory: python3 animatic/animate.py /tmp/gary-frames.mp4
The intentionally limited frame rate keeps CPU rendering accessible; the
assembly step interpolates and upscales the result for delivery.
"""
import math, os, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np
import render
try:
 import imageio_ffmpeg
 ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
 ffmpeg=shutil.which('ffmpeg')
if not ffmpeg:
 raise SystemExit('Install ffmpeg or pip install imageio-ffmpeg')
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path('/tmp/gary-frames.mp4')
fps=8; duration=89.064
# Each shot's exact starting time, in song seconds.
starts=[0,8,11,22,29,37,47,54,60,66,75,82,89.064]
cmd=[ffmpeg,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{render.W}x{render.H}','-framerate',str(fps),'-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p',str(out)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
t0=time.time(); last=-1
try:
 for frame in range(math.ceil(duration*fps)):
  t=frame/fps
  idx=next(i for i in range(len(starts)-1) if starts[i]<=t<starts[i+1])
  if idx!=last:
   print(f'Shot {idx+1}/12; song {t:.1f}s; elapsed {time.time()-t0:.1f}s',flush=True); last=idx
  name,kind,eye,target,fov=render.shots[idx]
  local=t-starts[idx]; length=starts[idx+1]-starts[idx]; progress=local/length
  # Smooth 3-D camera dolly, in addition to independently animated characters.
  eye=np.array(eye,dtype=float); target=np.array(target,dtype=float)
  eye=eye+(target-eye)*(.035*progress)+np.array([.07*math.sin(local*.37),0,.035*math.sin(local*.5)])
  scene=render.scene(kind,local)
  img=render.render(scene,eye,target,fov)
  proc.stdin.write(img.tobytes())
 proc.stdin.close()
 if proc.wait()!=0: raise RuntimeError('FFmpeg could not encode the animated frames')
except BaseException:
 proc.kill(); proc.wait(); raise
print('Saved',out, 'in',round(time.time()-t0),'seconds',flush=True)
