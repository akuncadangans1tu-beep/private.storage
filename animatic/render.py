#!/usr/bin/env python3
"""A small CPU ray tracer for the Gaciu animatic; no downloaded models/assets.
Renders 3-D ellipsoids, boxes and planes, then assemble.py animates the shots.
"""
import math, os, sys, time
os.environ['OPENBLAS_NUM_THREADS'] = '1'
import numpy as np
from PIL import Image, ImageFilter

W,H=800,450
OUT=sys.argv[1] if len(sys.argv)>1 else 'frames'
os.makedirs(OUT,exist_ok=True)
class Scene:
 def __init__(self, outside=False):
  self.objects=[]; self.outside=outside
 def ell(self, p, r, color, rough=.7, axis=None):
  # Rotation: local Z aligns with axis, for limbs and eye stalks.
  M=np.eye(3)
  if axis is not None:
   z=np.array(axis,float); z/=np.linalg.norm(z); ref=np.array([0.,1.,0.]) if abs(z[1])<.9 else np.array([1.,0.,0.]); x=np.cross(ref,z); x/=np.linalg.norm(x); y=np.cross(z,x); M=np.stack([x,y,z])
  self.objects.append(('ell',np.array(p),np.array(r),np.array(color),rough,M))
 def box(self, p, r, color, rough=.8):
  self.objects.append(('box',np.array(p),np.array(r),np.array(color),rough,None))
 def rod(self,a,b,r,color):
  a=np.array(a); b=np.array(b); self.ell((a+b)/2,(r,r,np.linalg.norm(a-b)/2+r),color,.7,b-a)

def room(s):
 s.box((0,5.05,2.35),(7,.12,2.35),(.22,.25,.27))
 # Window and moonlit panes.
 s.box((-2.0,4.88,2.58),(1.22,.10,1.03),(.055,.065,.07))
 s.box((-2.0,4.75,2.58),(1.08,.055,.91),(.13,.27,.33),.25)
 s.ell((-2.48,4.67,2.95),(.20,.035,.20),(.77,.84,.70),.35)
 for x in [-3.11,-2.,-.89]: s.box((x,4.62,2.58),(.045,.08,1.03),(.27,.22,.18))
 for z in [1.57,2.58,3.59]: s.box((-2.,4.62,z),(1.16,.08,.045),(.27,.22,.18))
 # doorway
 s.box((2.65,4.87,1.50),(.95,.13,1.50),(.095,.09,.085))
 s.box((2.65,4.71,1.50),(.80,.10,1.42),(.25,.17,.12))
 for x in [1.75,3.55]: s.box((x,4.54,1.52),(.075,.13,1.58),(.39,.30,.22))
 s.box((2.65,4.54,3.05),(.98,.13,.075),(.39,.30,.22))
 s.ell((3.15,4.49,1.40),(.055,.07,.055),(.68,.48,.20),.15)
 # sideboard with a photo and lamp
 s.box((-4.05,4.1,.78),(1.0,.45,.65),(.19,.12,.08)); s.box((-4.05,4.05,1.46),(1.1,.53,.08),(.31,.21,.13))
 s.box((-4.22,4.0,1.76),(.37,.04,.28),(.47,.32,.18)); s.box((-4.22,3.94,1.76),(.30,.025,.21),(.34,.40,.34))
 s.ell((-4.22,3.90,1.76),(.12,.025,.10),(.61,.42,.27))
 s.rod((-3.50,3.95,1.49),(-3.50,3.95,1.95),.04,(.36,.27,.15)); s.ell((-3.50,3.95,2.04),(.28,.28,.18),(.76,.61,.38))
 # skirting
 s.box((0,4.85,.10),(7,.14,.10),(.35,.29,.23))

def owner(s,x,y,z=0,pose='sad'):
 skin=(.64,.42,.29); clothes=(.25,.32,.33); pants=(.10,.14,.17)
 # back-facing person with slumped posture
 s.ell((x,y,z+1.18),(.31,.20,.50),clothes)
 s.ell((x,y-.03,z+1.74),(.23,.20,.27),skin)
 s.ell((x,y+.005,z+1.90),(.24,.21,.14),(.11,.085,.07))
 for dx in [-.14,.14]:
  s.rod((x+dx,y,z+.80),(x+dx*1.15,y-.03,z+.18),.105,pants)
  s.ell((x+dx*1.15,y-.12,z+.12),(.13,.23,.10),(.065,.07,.07))
 for side in [-1,1]:
  elbow=(x+side*.43,y-.06,z+1.05); hand=(x+side*.38,y-.17,z+.79)
  if pose=='reach' and side==1: elbow=(x+.49,y-.20,z+1.30); hand=(x+.74,y-.36,z+1.18)
  s.rod((x+side*.26,y,z+1.48),elbow,.10,clothes); s.rod(elbow,hand,.075,skin); s.ell(hand,(.085,.085,.095),skin)

def snail(s,x,y,z=0,scale=1):
 def p(v): return (x+v[0]*scale,y+v[1]*scale,z+v[2]*scale)
 def e(v,r,c,rough=.6): s.ell(p(v),tuple(a*scale for a in r),c,rough)
 def rod(a,b,r,c): s.rod(p(a),p(b),r*scale,c)
 body=(.57,.61,.43); shell=(.48,.27,.19)
 e((0,0,.17),(.58,.82,.19),body); e((0,-.48,.35),(.34,.35,.36),body)
 e((0,.18,.62),(.54,.51,.58),shell,.32)
 # shell spiral, visible on the camera-facing side
 for i in range(32):
  t=i/31; ang=t*math.pi*3.5; rad=.36*(1-t)+.035
  e((math.cos(ang)*rad,-.305,.63+math.sin(ang)*rad),(.024,.018,.024),(.72,.53,.34))
 for side in [-1,1]:
  rod((side*.18,-.58,.48),(side*.23,-.59,.90),.045,body)
  e((side*.23,-.59,.96),(.12,.11,.12),(.76,.77,.60))
  e((side*.23,-.687,.96),(.048,.025,.055),(.035,.035,.025),.2)

def bowl(s,x,y):
 s.ell((x,y,.10),(.46,.35,.10),(.40,.22,.14)); s.ell((x,y-.005,.16),(.35,.26,.035),(.065,.05,.045))

def peanuts(s,x,y,z):
 s.ell((x,y,z),(.65,.43,.12),(.21,.25,.24))
 for i in range(9):
  a=i*2.4; r=.13+(i%3)*.11
  s.ell((x+math.cos(a)*r,y+math.sin(a)*r,z+.15),(.12,.065,.06),(.65,.49,.29),.9, (math.cos(a),math.sin(a),.1))

def scene(kind):
 s=Scene(kind in ('street','snailstreet','dream'))
 if not s.outside: room(s)
 if kind=='alone': owner(s,.8,1.0); bowl(s,-.8,-.2)
 elif kind=='bowl': bowl(s,0,0); owner(s,1.6,2.5)
 elif kind=='door': owner(s,1.3,2.0,pose='reach'); bowl(s,-1.5,1.2)
 elif kind=='memory': owner(s,.8,1.5); snail(s,-.9,.25,scale=.78); bowl(s,-1.8,.7)
 elif kind=='window': owner(s,-1.2,2.2)
 elif kind=='reunion': owner(s,.4,1.8,pose='reach'); snail(s,-1.0,.0,scale=.72); bowl(s,-2.0,.7)
 elif kind=='peanut': peanuts(s,0,.1,.8); s.box((0,.1,.35),(1.2,.75,.35),(.25,.16,.10)); owner(s,1.5,2.3)
 elif kind=='ring':
  s.box((0,0,.34),(1.1,.7,.34),(.25,.16,.10)); s.box((0,-.02,.72),(.26,.22,.10),(.10,.08,.08))
  for a in np.linspace(0,2*math.pi,28,endpoint=False): s.ell((.12*math.cos(a),-.02+.12*math.sin(a),.87),(.023,.023,.025),(.82,.59,.19),.15)
  s.ell((0,-.02,.91),(.06,.06,.05),(.72,.86,.84),.05)
 elif kind=='street':
  owner(s,.7,1.5,pose='reach'); snail(s,-2,4,scale=.40)
  for i in range(8):
   x=-6+i*1.8; s.box((x,6,1.1),(0.7,.6,1.1),(.09,.13,.15)); s.box((x,5.36,1.4),(.13,.04,.18),(.51,.47,.30))
 elif kind=='snailstreet':
  snail(s,0,0,scale=1.15)
  for i in range(7): s.box((-6+i*2,6,1.2),(.8,.5,1.2),(.08,.12,.15))
 elif kind=='dream':
  # little wooden boat carrying Gaciu, on a dreamlike reflective sea
  s.ell((0,.2,.35),(1.6,.72,.27),(.33,.19,.12)); snail(s,0,.1,.48,.65)
  s.rod((.8,.3,.45),(.8,.3,2.4),.035,(.43,.29,.18)); s.box((1.15,.31,1.7),(.32,.025,.50),(.66,.66,.57))
 return s

def unit(a): return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def render(s,eye,target,fov=42):
 t0=time.time(); eye=np.array(eye,float); target=np.array(target,float)
 f=unit(target-eye); right=unit(np.cross(f,[0,0,1.])); up=unit(np.cross(right,f));
 xx,yy=np.meshgrid((np.arange(W)+.5-W/2)/(W/2),(H/2-np.arange(H)-.5)/(W/2)); dirs=unit(f[None,None,:]+math.tan(math.radians(fov/2))*(xx[:,:,None]*right+yy[:,:,None]*up)).reshape(-1,3).astype(np.float32)
 eye=eye.astype(np.float32); N=len(dirs); dist=np.full(N,1e6,np.float32); col=np.zeros((N,3),np.float32); norm=np.zeros((N,3),np.float32); rough=np.ones(N,np.float32); typ=np.zeros(N,np.int8)
 # floor plane
 with np.errstate(divide='ignore',invalid='ignore'):
  d=-eye[2]/dirs[:,2]
 mask=(d>0)&(d<dist); dist[mask]=d[mask]; norm[mask]=[0,0,1]; col[mask]=[.20,.22,.21] if s.outside else [.28,.235,.19]; typ[mask]=1
 for k,p,r,c,rf,M in s.objects:
  p=p.astype(np.float32); r=r.astype(np.float32); oc=eye-p
  if k=='ell':
   M=M.astype(np.float32); o=(M@oc)/r; v=(dirs@M.T)/r; a=np.sum(v*v,axis=1); b=v@o; disc=b*b-a*(o@o-1); hit=disc>0
   d=(-b-np.sqrt(np.maximum(disc,0)))/a; mask=hit&(d>.01)&(d<dist)
   if not np.any(mask): continue
   loc=(oc+dirs[mask]*d[mask,None])@M.T; n=(loc/(r*r))@M; norm[mask]=unit(n)
  else:
   with np.errstate(divide='ignore',invalid='ignore'):
    v1=(-r-oc)/dirs; v2=(r-oc)/dirs
   lo=np.minimum(v1,v2); hi=np.maximum(v1,v2); near=np.max(lo,axis=1); far=np.min(hi,axis=1); d=near
   mask=(far>=np.maximum(near,.01))&(near>.01)&(near<dist)
   if not np.any(mask): continue
   h=oc+dirs[mask]*d[mask,None]; axis=np.argmax(np.abs(h/r),axis=1); n=np.zeros_like(h); n[np.arange(len(h)),axis]=np.sign(h[np.arange(len(h)),axis]); norm[mask]=n
  dist[mask]=d[mask]; col[mask]=c; rough[mask]=rf; typ[mask]=2
 hit=dist<1e5; pos=eye+dirs*np.minimum(dist,100)[:,None]; n=norm
 key=unit(np.array([-3.,-4.,8.])); fill=unit(np.array([4.,1.,4.])); diff=np.maximum(n@key,0); dif2=np.maximum(n@fill,0)
 light=.24+.62*diff+.19*dif2
 # procedural material textures and grounding on the floor
 noise=(np.sin(pos[:,0]*47+np.sin(pos[:,1]*9))*np.sin(pos[:,1]*37+pos[:,2]*21))*0.015
 floor=typ==1
 # Soft contact shadows on the floor ground the models within the scene.
 fp=pos[floor]; shade=np.ones(len(fp),np.float32)
 for k,p,r,c,rf,M in s.objects:
  if p[2]-r[2] > .35 or p[2] > 1.1: continue
  rx=max(float(r[0]),.12); ry=max(float(r[1]),.12)
  if rx>2 or ry>2: continue
  d2=((fp[:,0]-p[0]-.12)/(rx*1.6))**2+((fp[:,1]-p[1]-.12)/(ry*1.6))**2
  shade*=1-.17*np.exp(-d2*1.7)
 light[floor]*=np.maximum(shade,.55)
 if s.outside:
  noise[floor]+=.035*np.sin(pos[floor,0]*15)*np.sin(pos[floor,1]*12)
 else:
  plank=np.abs(np.sin(pos[floor,0]*3.7))**45; grain=np.sin(pos[floor,0]*55+np.sin(pos[floor,1]*3))*0.026
  noise[floor]+=grain-plank*.035
 # specular response
 halfway=unit(key[None,:]-dirs); spec=np.maximum(np.sum(n*halfway,axis=1),0)**(10+50*(1-rough));
 rgb=col*(light[:,None]+noise[:,None])+spec[:,None]*(1-rough[:,None])*.26
 sky=np.clip(.5+dirs[:,2]*.8,0,1); bg=np.stack([.035+sky*.05,.065+sky*.09,.09+sky*.12],axis=1)
 rgb=np.where(hit[:,None],rgb,bg)
 # gentle distance haze, photographic exposure and vignette
 fog=np.clip((dist-9)/32,0,.32); rgb=rgb*(1-fog[:,None])+bg*fog[:,None]
 rgb=np.maximum(rgb,0)**.82; vignette=np.clip(1-.26*(xx.reshape(-1)**2+(yy.reshape(-1)*1.4)**2),.68,1); rgb*=vignette[:,None]
 arr=np.uint8(np.clip(rgb.reshape(H,W,3)*255,0,255)); im=Image.fromarray(arr)
 print('rendered in %.1fs'% (time.time()-t0),flush=True); return im

shots=[
 ('01_alone','alone',(4,-8,3.3),(0,1.4,1.0),42),
 ('02_bowl','bowl',(2.4,-4.2,2.0),(0,.5,.4),34),
 ('03_door','door',(-2.9,-6,2.9),(1.4,3.1,1.3),38),
 ('04_memory','memory',(2,-5.0,2.4),(-.2,.6,.75),38),
 ('05_window','window',(1.6,-5.2,2.5),(-1.4,3.2,1.7),36),
 ('06_street','street',(2.7,-7,3),(-.3,2,1),40),
 ('07_snail','snailstreet',(2.4,-4,1.7),(0,.2,.6),34),
 ('08_dream','dream',(3,-6,2.7),(0,.2,1),34),
 ('09_window','window',(-4,-4,2.1),(-1.5,3,1.7),38),
 ('10_reunion','reunion',(2.5,-5.3,2.3),(-.4,.7,.8),39),
 ('11_peanut','peanut',(1.7,-3.7,2.5),(0,.4,.9),32),
 ('12_ring','ring',(1.3,-3,2.1),(0,0,.8),29),
]
for name,k,eye,target,fov in shots:
 print(name,flush=True); render(scene(k),eye,target,fov).save(os.path.join(OUT,name+'.png'))
