#!/usr/bin/env python3
"""Procedural, approximate 3-D remake of 1.6–4.8s of the supplied reference.

Every frame is ray-traced from moving 3-D primitives. Intended as an honest
quality/motion preview, not an exact recreation or a photorealistic rendering.
"""
import math, os, shutil, subprocess, sys, time
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from PIL import ImageDraw,ImageFont
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'animatic'))
import render
render.W=616; render.H=480
try:
 import imageio_ffmpeg
 ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
except ImportError: ffmpeg=shutil.which('ffmpeg')
if not ffmpeg: raise SystemExit('Install ffmpeg or imageio-ffmpeg')
source=next(root.glob('INIJm25Z1*.mp4'))
out=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else root/'Gary-reference-3D-sample.mp4'
tmp=Path('/tmp/gary-sample-silent.mp4')
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def projected(p,eye,target,fov=42):
 eye=np.array(eye,float); f=render.unit(np.array(target,float)-eye); right=render.unit(np.cross(f,[0,0,1.])); up=render.unit(np.cross(right,f)); q=np.array(p)-eye; dep=q@f
 h=math.tan(math.radians(fov/2))*dep
 return (render.W/2+(q@right)/h*render.W/2, render.H/2-(q@up)/h*render.W/2)

def rect_world(s,p,half,c): s.box(p,half,c)

def background(s):
 s.floor_color=[.63,.72,.73]
 # Pale blue paneled wall and sidewalk joints.
 s.box((0,5,3.50),(7,.12,3.50),(.56,.73,.77))
 for x in [-6,-3,0,3,6]:
  s.box((x,4.85,3.5),(.014,.015,3.5),(.37,.55,.58))
  for z in [.35,1.0,1.65,2.3,2.95,3.6,4.25]: s.ell((x+.065,4.82,z),(.025,.012,.025),(.34,.48,.5))
 for z in [1.9,3.65]: s.box((0,4.84,z),(7,.015,.014),(.40,.57,.60))
 for x in [-6,-4,-2,0,2,4,6]: s.box((x,0,.005),(.018,6,.008),(.38,.47,.48))
 for y in [0,2,4]: s.box((0,y,.006),(7,.018,.009),(.38,.47,.48))
 # Paper placards, slightly offset in depth as pinned sheets.
 s.box((-2.5,4.78,2.64),(.55,.025,.60),(.53,.68,.72))
 s.box((-1.14,4.76,2.88),(.58,.028,.80),(.89,.89,.66))
 s.box((.56,4.74,3.20),(.57,.028,.82),(.64,.71,.82))
 for x,z in [(-2.5,3.18),(-1.14,3.61),(.56,3.95)]: s.ell((x,4.71,z),(.04,.02,.04),(.31,.33,.30))
 # Red hydrant at the far edge, modelled from rounded forms.
 s.ell((-3.75,3.9,.46),(.29,.26,.46),(.54,.12,.10),.35)
 s.ell((-3.75,3.9,.85),(.24,.23,.16),(.62,.16,.12),.35)
 s.box((-3.75,3.9,.13),(.38,.30,.10),(.39,.10,.09))
 s.rod((-4.14,3.9,.51),(-3.36,3.9,.51),.10,(.50,.12,.10))

def sponge(s,t):
 # Back of SpongeBob facing the poster, with a brush and paint bucket.
 # He paints first, then steps to the right with Patrick.
 dx=max(0,t-1.95)*1.1; x=.88+dx; y=3.35; walk=max(0,t-1.85); step=math.sin(walk*7)
 z=.04*abs(step) if walk else 0
 yellow=(.90,.75,.18); dark=(.39,.38,.08); brown=(.39,.24,.13); white=(.87,.88,.82)
 s.box((x,y,z+1.30),(.39,.20,.44),yellow)
 s.box((x,y,z+.86),(.39,.205,.11),white)
 s.box((x,y,z+.68),(.39,.21,.09),brown)
 # Organic sponge pores on his back.
 for ox,oz,r in [(-.25,1.55,.07),(.05,1.61,.05),(.25,1.48,.085),(-.15,1.27,.055),(.17,1.13,.06),(-.29,1.02,.06),(.29,1.65,.035),(.03,1.40,.032)]:
  s.ell((x+ox,y-.207,z+oz),(r,.018,r*.84),dark)
 for side in [-1,1]:
  off=step*.20*side if walk else 0
  s.rod((x+side*.20,y,z+.60),(x+side*.20,y+off,z+.16),.04,yellow)
  s.ell((x+side*.20,y+off-.11,z+.09),(.11,.19,.08),(.04,.045,.045))
 # Repeated brush strokes against the poster.
 wave=math.sin(t*5)*.11; left=(x-.64,y-.03,z+1.30+wave)
 s.rod((x-.38,y,z+1.31),(x-.52,y-.02,z+1.20+wave*.5),.045,yellow)
 s.rod((x-.52,y-.02,z+1.20+wave*.5),left,.04,yellow); s.ell(left,(.07,.065,.07),yellow)
 s.rod((left[0]-.02,left[1],left[2]),(left[0]-.10,left[1],left[2]+.22),.04,(.48,.29,.12))
 s.box((left[0]-.11,left[1],left[2]+.27),(.12,.06,.10),(.68,.61,.40))
 # Right arm holds the little bucket and its handle.
 hand=(x+.48,y-.04,z+.86); s.rod((x+.38,y,z+1.28),hand,.045,yellow); s.ell(hand,(.065,.06,.07),yellow)
 bx=x+.53; bz=z+.35+(.04*step if walk else 0)
 s.ell((bx,y,bz+.08),(.19,.16,.22),(.71,.80,.80),.4); s.ell((bx,y-.015,bz+.20),(.18,.15,.035),(.18,.39,.53))
 s.rod((bx-.16,y,bz+.19),(bx-.08,y,bz+.42),.018,(.30,.35,.35));s.rod((bx-.08,y,bz+.42),(bx+.08,y,bz+.42),.018,(.30,.35,.35));s.rod((bx+.08,y,bz+.42),(bx+.16,y,bz+.19),.018,(.30,.35,.35))

def patrick(s,t):
 # Patrick enters from the right, then moves away with SpongeBob.
 x=3.5-min(max(t-.65,0),1.0)*.95+max(t-1.95,0)*1.1; y=3.5
 pink=(.88,.48,.42); green=(.66,.82,.23); purple=(.57,.34,.66); walk=math.sin(t*7)
 s.ell((x,y,.98),(.43,.28,.58),pink)
 # Smooth tapered head. The cone overlaps the rounded body.
 s.objects.append(('cone',np.array((x,y,1.53)),np.array((.39,.29,.62)),np.array(pink),.8,None))
 s.ell((x,y,.61),(.42,.29,.21),green)
 for dx in [-.22,.22]:
  s.ell((x+dx,y-.04,.61),(.11,.035,.08),purple)
  s.rod((x+dx,y,.50),(x+dx,y+walk*dx*.6,.19),.11,pink)
  s.ell((x+dx,y+walk*dx*.6-.08,.13),(.16,.19,.11),pink)
 for side in [-1,1]: s.rod((x+side*.32,y,1.25),(x+side*.57,y-.05,.90+side*walk*.05),.11,pink)

def add_posters(im,eye,target):
 draw=ImageDraw.Draw(im)
 def text(pos,label,size,color):
  p=projected(pos,eye,target); font=ImageFont.truetype(fontpath,size)
  draw.text(p,label,font=font,fill=color,anchor='mm',align='center',stroke_width=0)
 def heart(pos,scale):
  x,y=projected(pos,eye,target); d=ImageDraw.Draw(im); r=scale; c=(186,53,67)
  d.ellipse((x-r,y-r*.65,x,y+r*.35),fill=c);d.ellipse((x,y-r*.65,x+r,y+r*.35),fill=c);d.polygon([(x-r,y-.1*r),(x+r,y-.1*r),(x,y+r)],fill=c)
 text((-2.5,4.69,2.70),'YOU',19,(24,24,30)); heart((-2.5,4.69,2.47),13)
 text((-1.14,4.68,3.12),'PLEASE',17,(24,26,30));text((-1.14,4.68,2.76),'COME',20,(24,26,30));heart((-1.14,4.68,2.49),10)
 text((.56,4.67,3.40),'HOME',22,(24,26,42)); text((.56,4.67,2.95),'! ! !',25,(24,26,42))

fps=10; start=1.6; duration=3.2; frames=round(fps*duration)
cmd=[ffmpeg,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{render.W}x{render.H}','-framerate',str(fps),'-i','pipe:0','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',str(tmp)]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
t0=time.time()
try:
 for frame in range(frames):
  t=frame/fps; eye=(.1+t*.16,-7.1,2.90); target=(.1+t*.16,3.5,1.95)
  s=render.Scene(False,t,'sample');s.ambient_adjust=.16;background(s);sponge(s,t);patrick(s,t)
  img=render.render(s,eye,target,42);add_posters(img,eye,target);p.stdin.write(img.tobytes())
  if frame%10==0: print(f'frame {frame}/{frames}, elapsed {time.time()-t0:.1f}s',flush=True)
 p.stdin.close()
 if p.wait(): raise RuntimeError('Frame encoding failed')
except BaseException:
 p.kill();p.wait();raise
# Put the exact corresponding audio excerpt under the freshly animated pictures.
# Motion-interpolate the rendered frames to a more fluid 30 fps.
sub=root/'reference-sample'/'sample-lyrics.srt'
style='FontName=DejaVu Sans,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00101010,BorderStyle=1,Outline=2,Shadow=1,Alignment=2,MarginV=14'
filt="tpad=stop_mode=clone:stop_duration=0.4,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc,subtitles=reference-sample/sample-lyrics.srt:force_style='"+style+"',format=yuv420p"
subprocess.run([ffmpeg,'-hide_banner','-loglevel','error','-y','-i',str(tmp),'-ss',str(start),'-i',str(source),'-filter_complex','[0:v]'+filt+'[v]','-map','[v]','-map','1:a:0','-t',str(duration),'-c:v','libx264','-preset','veryfast','-crf','18','-c:a','aac','-b:a','160k','-movflags','+faststart',str(out)],cwd=root,check=True)
print('Created',out,flush=True)
