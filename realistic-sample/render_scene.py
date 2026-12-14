"""Procedural Blender/Cycles scene for the 3.2 second poster-painting sample.
Run: blender -b -P realistic-sample/render_scene.py -- --frames /tmp/realistic-frames
Use --preview to render one frame instead. No external models or textures.
"""
import bpy, math, random, sys, os
from mathutils import Vector
from pathlib import Path
random.seed(41)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
# Direct Python invocation with bpy is also supported.
if not args: args=sys.argv[1:]
preview='--preview' in args
out=Path('/tmp/realistic-frames')
if '--frames' in args: out=Path(args[args.index('--frames')+1])
out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=24 if preview else 16
s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=2
s.render.resolution_x=616;s.render.resolution_y=480;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.film_transparent=False
s.world=bpy.data.worlds.new('Underwater ambience');s.world.use_nodes=True
s.world.node_tree.nodes.get('Background').inputs['Color'].default_value=(.20,.36,.42,1)
s.world.node_tree.nodes.get('Background').inputs['Strength'].default_value=.30
s.view_settings.view_transform='AgX'
s.render.fps=10;s.frame_start=1;s.frame_end=32

def mat(name,color,rough=.55,metal=0,subsurface=0,noise=0,bump=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
 n=m.node_tree.nodes;l=m.node_tree.links; p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
 if 'Subsurface Weight' in p.inputs: p.inputs['Subsurface Weight'].default_value=subsurface
 if noise:
  tex=n.new('ShaderNodeTexNoise');tex.inputs['Scale'].default_value=noise;tex.inputs['Detail'].default_value=4;tex.inputs['Roughness'].default_value=.7
  ramp=n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].position=.2; ramp.color_ramp.elements[0].color=(*(c*.61 for c in color),1);ramp.color_ramp.elements[1].position=.82;ramp.color_ramp.elements[1].color=(*(min(1,c*1.2) for c in color),1)
  l.new(tex.outputs['Fac'],ramp.inputs[0]);l.new(ramp.outputs['Color'],p.inputs['Base Color'])
  if bump:
   bumpnode=n.new('ShaderNodeBump');bumpnode.inputs['Strength'].default_value=bump;bumpnode.inputs['Distance'].default_value=.055;l.new(tex.outputs['Fac'],bumpnode.inputs['Height']);l.new(bumpnode.outputs['Normal'],p.inputs['Normal'])
 return m

def sponge_mat():
 m=mat('Porous natural sea sponge',(0.74,.52,.055),.87,subsurface=.12,noise=8,bump=.18)
 n=m.node_tree.nodes;l=m.node_tree.links;p=n.get('Principled BSDF');tex=n.new('ShaderNodeTexVoronoi');tex.distance='EUCLIDEAN';tex.inputs['Scale'].default_value=16
 ramp=n.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.14;ramp.color_ramp.elements[0].color=(.05,.05,.05,1);ramp.color_ramp.elements[1].position=.33;ramp.color_ramp.elements[1].color=(.9,.9,.9,1)
 l.new(tex.outputs['Distance'],ramp.inputs[0]);b=n.new('ShaderNodeBump');b.inputs['Strength'].default_value=.75;b.inputs['Distance'].default_value=.12;l.new(ramp.outputs['Color'],b.inputs['Height']);l.new(b.outputs['Normal'],p.inputs['Normal'])
 return m
sp=sponge_mat(); pink=mat('Subsurface starfish skin',(.72,.33,.28),.8,subsurface=.22,noise=35,bump=.22); green=mat('Woven lime shorts',(.40,.57,.10),.91,noise=85,bump=.12);purple=mat('Purple flower print',(.39,.20,.43),.9,noise=70,bump=.08)
shirt=mat('Soft cotton shirt',(.83,.81,.69),.89,noise=130,bump=.12); pants=mat('Woven brown shorts',(.22,.12,.057),.9,noise=75,bump=.13); black=mat('Polished black shoes',(.028,.034,.035),.29); yellow=mat('Sponge limbs',(.78,.58,.10),.72,subsurface=.12,noise=50,bump=.11)
wall=mat('Oxidized painted steel',(.24,.41,.44),.75,metal=.16,noise=18,bump=.18); floor=mat('Underwater concrete',(.39,.46,.44),.95,noise=38,bump=.3);seams=mat('Metal seams',(.15,.24,.24),.8,metal=.2)
paper=mat('Fibrous pale paper',(.76,.77,.56),.96,noise=75,bump=.18); bluepaper=mat('Fibrous blue paper',(.47,.57,.64),.96,noise=85,bump=.15);ink=mat('Black ink',(.035,.031,.033),.95);red=mat('Aged red paint',(.47,.07,.06),.56,metal=.18,noise=20,bump=.14); heart=mat('Red heart pigment',(.58,.08,.09),.9); metal=mat('Painted bucket metal',(.43,.55,.58),.37,metal=.7,noise=48,bump=.08); handlewood=mat('Brush handle',(.41,.21,.082),.72,noise=70,bump=.08);bristles=mat('Natural brush bristles',(.64,.55,.34),.96,noise=100,bump=.2)

def attach(obj,material,parent=None):
 if material: obj.data.materials.append(material)
 if parent: obj.parent=parent
 return obj

def bevel(obj,amount=.07,segments=3):
 mod=obj.modifiers.new('soft worn edges','BEVEL');mod.width=amount;mod.segments=segments
 mod2=obj.modifiers.new('weighted normals','WEIGHTED_NORMAL');mod2.keep_sharp=True

def box(name,loc,scale,ma,parent=None,b=.02):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);ob=bpy.context.object;ob.name=name;ob.dimensions=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if b: bevel(ob,b)
 return attach(ob,ma,parent)

def sphere(name,loc,scale,ma,parent=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,location=loc);ob=bpy.context.object;ob.name=name;ob.scale=scale
 for p in ob.data.polygons:p.use_smooth=True
 return attach(ob,ma,parent)

def cyl(name,a,b,r,ma,parent=None,vertices=24):
 a=Vector(a);b=Vector(b);d=b-a
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=d.length,location=(a+b)/2)
 ob=bpy.context.object;ob.name=name;ob.rotation_euler=d.to_track_quat('Z','Y').to_euler();bevel(ob,r*.18,2)
 for p in ob.data.polygons:p.use_smooth=True
 return attach(ob,ma,parent)

def empty(name,loc=(0,0,0),parent=None):
 ob=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(ob);ob.location=loc
 if parent:ob.parent=parent
 return ob

def text(name,body,loc,size,ma):
 curve=bpy.data.curves.new(name,'FONT');curve.body=body;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=size;curve.extrude=.001;curve.space_line=1.05
 ob=bpy.data.objects.new(name,curve);bpy.context.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(math.pi/2,0,0);ob.data.materials.append(ma);return ob

def heart_shape(x,y,z,size):
 # A shallow 3-D heart face against the poster.
 verts=[]
 for i in range(64):
  t=2*math.pi*i/64; vx=16*math.sin(t)**3;vz=13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t);verts.append((x+vx*size/18,y,z+vz*size/18))
 mesh=bpy.data.meshes.new('heart mesh');mesh.from_pydata(verts,[],[list(range(64))]);mesh.update();ob=bpy.data.objects.new('painted heart',mesh);bpy.context.collection.objects.link(ob);ob.data.materials.append(heart)

# environment, real geometry, textured surfaces and lights
box('sea wall',(0,4.15,3.0),(10,.22,6),wall,b=.02)
for x in [-4.5,-2.25,0,2.25,4.5]:
 box('vertical seam',(x,4.025,2.6),(.018,.012,5.2),seams,b=0)
 for z in [.35,.95,1.55,2.15,2.75,3.35,3.95,4.55]:sphere('weathered rivet',(x+.055,4.002,z),(.022,.012,.022),metal)
for z in [1.7,3.35]:box('horizontal seam',(0,4.022,z),(10,.012,.012),seams,b=0)
box('sidewalk',(0,1.0,-.105),(12,12,.2),floor,b=.04)
for x in [-6,-4,-2,0,2,4,6]:box('paving joint',(x,1,.001),(.013,12,.003),seams,b=0)
for y in [-2,0,2,4]:box('paving joint',(0,y,.002),(12,.013,.003),seams,b=0)
# pinned paper sheets with physically present text
for x,z,w,h,ma in [(-2.08,2.55,1.03,1.18,bluepaper),(-.76,2.76,1.06,1.48,paper),(.75,3.02,1.02,1.40,bluepaper)]:
 box('paper poster',(x,3.96,z),(w,.025,h),ma,b=.006);sphere('poster pin',(x,3.935,z+h*.43),(.022,.01,.022),metal)
text('you','YOU',(-2.08,3.932,2.68),.25,ink);heart_shape(-2.08,3.929,2.36,.13)
text('please','PLEASE',(-.76,3.932,3.03),.215,ink);text('come','COME',(-.76,3.932,2.70),.25,ink);heart_shape(-.76,3.929,2.39,.11)
text('home','HOME',(.75,3.932,3.22),.28,ink);text('exclamation','! ! !',(.75,3.932,2.81),.31,ink)
# red hydrant
cyl('hydrant base',(-3.45,2.7,.08),(-3.45,2.7,.22),.36,red);cyl('hydrant barrel',(-3.45,2.7,.22),(-3.45,2.7,.84),.24,red);sphere('hydrant cap',(-3.45,2.7,.84),(.25,.25,.17),red);cyl('hydrant spout',(-3.80,2.7,.52),(-3.10,2.7,.52),.10,red)

# SpongeBob, seen from behind while painting.
sb=empty('SpongeBob rig',(.72,2.45,0))
box('porous sponge body',(0,0,1.36),(.84,.42,.94),sp,sb,b=.07)
box('shirt',(0,0,.84),(.84,.43,.18),shirt,sb,b=.025);box('shorts',(0,0,.66),(.84,.44,.18),pants,sb,b=.035)
# belt loops on rear
for x in [-.27,-.09,.09,.27]:box('belt segment',(x,-.228,.70),(.11,.015,.035),black,sb,b=.005)
# deeper pore impressions on back, partly embedded
pore=mat('Shadow within sponge pores',(.29,.23,.03),.95)
for _ in range(16):
 x=random.uniform(-.34,.34);z=random.uniform(.98,1.76);r=random.uniform(.027,.065)
 sphere('sponge pore',(x,-.212,z),(r,.008,r*.73),pore,sb)
for side in [-1,1]:
 leg=empty('SpongeBob leg pivot',(side*.22,0,.59),sb)
 cyl('leg',(0,0,0),(0,0,-.35),.038,yellow,leg)
 cyl('sock',(0,0,-.30),(0,0,-.44),.045,shirt,leg)
 sphere('leather shoe',(0,-.10,-.485),(.13,.23,.09),black,leg)
 for f in [1,18,21,24,27,30,32]:
  leg.rotation_euler[0]=0 if f<=18 else side*.42*math.sin((f-18)*1.1)
  leg.keyframe_insert(data_path='rotation_euler',frame=f)
# hanging bucket arm
cyl('right upper arm',(.4,0,1.49),(.51,-.03,1.09),.045,yellow,sb);sphere('right hand',(.52,-.03,1.05),(.075,.065,.07),yellow,sb)
cyl('paint bucket',(.58,-.02,.40),(.58,-.02,.73),.18,metal,sb);cyl('bucket blue rim',(.58,-.02,.72),(.58,-.02,.76),.185,seams,sb)
for k in range(16):
 a=math.pi*k/16;b=math.pi*(k+1)/16
 cyl('bucket handle',(.58+.18*math.cos(a),-.02,.74+.23*math.sin(a)),(.58+.18*math.cos(b),-.02,.74+.23*math.sin(b)),.009,metal,sb,12)
# animated raised arm and paint brush
arm=empty('painting arm pivot',(-.40,-.01,1.42),sb)
cyl('paint arm',(0,0,0),(-.28,-.03,.09),.042,yellow,arm);sphere('hand',(-.30,-.03,.10),(.068,.065,.07),yellow,arm)
cyl('brush handle',(-.32,-.03,.12),(-.42,-.03,.35),.034,handlewood,arm)
box('brush ferrule',(-.435,-.03,.37),(.14,.07,.09),metal,arm,b=.01);box('brush bristles',(-.46,-.03,.44),(.16,.075,.13),bristles,arm,b=.025)
for f,a in [(1,-.10),(5,.32),(10,-.16),(15,.27),(20,-.1),(24,.10),(32,-.06)]:arm.rotation_euler[1]=a;arm.keyframe_insert(data_path='rotation_euler',frame=f)
for f,x in [(1,.72),(18,.72),(26,1.10),(32,1.85)]:sb.location.x=x;sb.keyframe_insert(data_path='location',frame=f)

# Patrick: rounded starfish body, tapered head, rough microstructure, shorts.
pa=empty('Patrick rig',(3.15,2.58,0))
# Single continuous tapered starfish mesh rather than overlapping primitives.
profile=[(.52,.16),(.58,.29),(.70,.38),(.88,.44),(1.05,.45),(1.22,.40),(1.40,.31),(1.60,.22),(1.80,.13),(2.03,.025)]
verts=[]; faces=[]; count=40
for z,r in profile:
 for i in range(count):
  a=2*math.pi*i/count; verts.append((r*math.cos(a),r*.70*math.sin(a),z))
for j in range(len(profile)-1):
 for i in range(count):
  a=j*count+i;b=j*count+(i+1)%count;faces.append((a,b,b+count,a+count))
faces.append(tuple(range(count-1,-1,-1))); faces.append(tuple((len(profile)-1)*count+i for i in range(count)))
mesh=bpy.data.meshes.new('continuous starfish skin');mesh.from_pydata(verts,[],faces);mesh.update()
body=bpy.data.objects.new('continuous starfish',mesh);bpy.context.collection.objects.link(body);attach(body,pink,pa)
for q in mesh.polygons:q.use_smooth=True
sub=body.modifiers.new('smooth organic skin','SUBSURF');sub.levels=2;sub.render_levels=2
sphere('shorts',(0,0,.64),(.46,.30,.24),green,pa)
# purple tropical flower accents on shorts
for x in [-.25,.18]:
 for k in range(5):
  angle=2*math.pi*k/5;sphere('flower print',(x+.07*math.cos(angle),-.283,.65+.06*math.sin(angle)),(.035,.011,.025),purple,pa)
for side in [-1,1]:
 cyl('starfish arm',(side*.30,0,1.34),(side*.58,-.05,.87),.105,pink,pa);sphere('arm tip',(side*.58,-.05,.87),(.10,.10,.12),pink,pa)
 leg=empty('Patrick leg pivot',(side*.23,0,.53),pa)
 cyl('starfish leg',(0,0,0),(side*.02,0,-.35),.13,pink,leg);sphere('starfish foot',(side*.02,-.08,-.40),(.17,.20,.11),pink,leg)
 for f in [1,5,9,13,17,22,26,30,32]:
  leg.rotation_euler[0]=side*.30*math.sin(f*.8) if f<15 or f>23 else 0
  leg.keyframe_insert(data_path='rotation_euler',frame=f)
for f,x in [(1,3.25),(7,2.75),(15,2.25),(23,2.25),(32,3.1)]:pa.location.x=x;pa.keyframe_insert(data_path='location',frame=f)
for ob in [sb,pa]:
 for f in range(1,33,4):ob.location.z=.025*abs(math.sin(f*.8));ob.keyframe_insert(data_path='location',frame=f,index=2)

# Soft area lights give physically plausible bounced and contact shadows.
def area(name,loc,power,size,color,target):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size;data.color=color;ob=bpy.data.objects.new(name,data);bpy.context.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
area('soft blue daylight',(-3,-3,7),800,5,(.69,.85,1),(0,2,1));area('warm reflected light',(3,-1,5),500,4,(1,.84,.60),(1,2,1.2));area('top rim',(1,4,6),350,3,(.52,.85,1),(1,2,1))
camdata=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',camdata);bpy.context.collection.objects.link(cam);s.camera=cam
cam.location=(.0,-7.6,3.25);target=Vector((0,3.0,2.02));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();camdata.lens=46;camdata.sensor_width=36
# Slow camera move, while both character rigs and the brush are also animated.
for f,x in [(1,0),(32,.35)]:cam.location.x=x;cam.keyframe_insert(data_path='location',frame=f)
if preview:
 s.frame_set(13);s.render.filepath=str(out/'preview.png');bpy.ops.render.render(write_still=True)
else:
 for f in range(1,33):
  s.frame_set(f);s.render.filepath=str(out/f'{f:04}.png');bpy.ops.render.render(write_still=True)
  print(f'Finished frame {f}/32',flush=True)
