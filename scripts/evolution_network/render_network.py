"""Original radial 3D architecture. Real geometry and projected paths for motion."""
import bpy, math, random, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rng=random.Random(7403)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False
scene.cycles.max_bounces=5;scene.cycles.glossy_bounces=3;scene.render.threads_mode='FIXED';scene.render.threads=8
scene.render.resolution_x=1120;scene.render.resolution_y=1000;scene.render.resolution_percentage=100
scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
try:scene.view_settings.view_transform='AgX'
except TypeError:scene.view_settings.view_transform='Filmic'
scene.world.color=(.027,.045,.075)
def mat(name,c,metal=.4,rough=.25,e=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
 return m
colors=[(.075,.29,.95),(.035,.72,.62),(.025,.56,.99),(.21,.52,.93),(.30,.22,.87),(.075,.65,.83)]
glass=[mat('Tinted glass '+str(i),tuple(v*.32+.025 for v in c),.72,.19) for i,c in enumerate(colors)]
glows=[mat('Fiber '+str(i),c,.15,.24,2.1) for i,c in enumerate(colors)]
tops=[mat('Crown '+str(i),tuple(v*.20+.065 for v in c),.73,.22) for i,c in enumerate(colors)]
metal=mat('Blue titanium',(.10,.18,.29),.8,.22)
black=mat('Obsidian',(.013,.025,.044),.78,.19)
white=mat('Ice-blue energy',(.06,.55,1),.2,.19,2.8)
def cube(name,loc,dim,m,b=.035):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:
  mod=o.modifiers.new('Bevel','BEVEL');mod.width=b;mod.segments=2;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
# batch small windows, facade details and edge trim for high geometry efficiency
batches={}
def box(pos,dim,m):
 if m.name not in batches:batches[m.name]=[m,[],[]]
 _,vs,fs=batches[m.name];i=len(vs);x,y,z=pos;a,b,c=[q/2 for q in dim]
 vs.extend([(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),(x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)])
 fs.extend(tuple(j+i for j in f) for f in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def tube(points,r,m,name):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=12;cu.bevel_depth=r;cu.bevel_resolution=3;cu.use_fill_caps=True
 sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for q,p in zip(sp.points,points):q.co=(*p,1)
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);cu.materials.append(m)
def ring(cx,cy,z,w,d,m,th=.026):
 pts=[(cx-w/2,cy-d/2,z),(cx+w/2,cy-d/2,z),(cx+w/2,cy+d/2,z),(cx-w/2,cy+d/2,z),(cx-w/2,cy-d/2,z)]
 tube(pts,th,m,'Precision light perimeter')
def tower(x,y,h,w,k,z=.20,core=False):
 d=w*rng.uniform(.80,1.14)
 cube('Floating foundation',(x,y,z-.06),(w+.20,d+.20,.17),black,.055)
 cube('Alloy deck',(x,y,z+.045),(w+.12,d+.12,.06),metal,.025)
 cube('Glass structure',(x,y,z+h/2+.10),(w,d,h),glass[k],.05)
 top=z+h+.10
 cube('Inset machined roof',(x,y,top+.025),(w*.89,d*.89,.07),tops[k],.035)
 ring(x,y,top+.067,w*.78,d*.78,glows[k],.018)
 if rng.random()>.35:
  cube('Raised glass crown',(x,y,top+.14),(w*.39,d*.39,.18),tops[k],.035)
  ring(x,y,top+.24,w*.33,d*.33,glows[k],.013)
 for sx in [-1,1]:
  for sy in [-1,1]:
   box((x+sx*w*.474,y+sy*d*.475,z+.10+h/2),(.027,.027,h*.97),glows[k] if core or rng.random()>.64 else metal)
 for j in range(max(2,int(h/.22))):
  q=z+.20+j*.19
  if q>top-.08:break
  for s in [-1,1]:
   for t in [-.24,0,.24]:
    if rng.random()>.39:box((x+t*w,y+s*(d/2+.013),q),(.105*w,.024,.085),glows[k])
    if rng.random()>.49:box((x+s*(w/2+.013),y+t*d,q),(.024,.105*d,.085),white if core else glows[k])
 return top
# Six independent floating micro-districts, ordered clockwise by dated milestone.
centers=[(-5.15,5.75),(5.15,5.75),(7.65,.1),(5.15,-5.75),(-5.15,-5.75),(-7.65,.1)]
# Central core cluster, stepped asymmetry and distinct data-processing towers.
for j,(x,y,h,w,k) in enumerate([(-.95,.66,1.62,.93,0),(.10,.9,2.25,.88,2),(1.02,.62,1.35,.85,1),(-1.07,-.32,1.25,.82,0),(.03,-.18,2.78,1.02,2),(1.06,-.34,1.51,.86,1),(-.48,-1.05,1.05,.73,4),(.52,-1.08,1.34,.72,2)]):
 tower(x,y,h,w,k,z=.16,core=True)
# Each district has an idiosyncratic footprint, varied heights and miniature satellites.
for k,(cx,cy) in enumerate(centers):
 # center cluster and nearby micro-modules. Each platform is made of separate blocks.
 for j,(dx,dy) in enumerate([(0,0),(-.83,.46),(.78,.44),(-.73,-.49),(.75,-.54),(.03,.98),(.02,-1.02),(-1.12,1.03),(1.15,-1.0),(1.27,.95),(-1.18,-.98)]):
  h=(1.15 if j==0 else .38)+rng.uniform(.03,.85);w=rng.uniform(.40,.72) if j>=7 else rng.uniform(.65,.79)
  tower(cx+dx,cy+dy,h,w,k,z=.19)
  if j==0:
   top=.19+h+.40; cube('Antenna mast',(cx,cy,top),(.07,.07,.38),metal,.015);cube('Signal beacon',(cx,cy,top+.21),(.15,.15,.10),glows[k],.025)
 for dx,dy in [(-1.16,-.87),(1.06,.88),(1.13,-.77)]:
  x,y=cx+dx,cy+dy;cube('Remote module',(x,y,.32),(.27,.26,.20),metal,.035);ring(x,y,.435,.20,.20,glows[k],.014)
 # district connections, traces spread to each facility
 for dx,dy in [(-.73,-.49),(.75,-.54),(-.83,.46),(.78,.44),(.03,.98)]:
  tube([(cx,cy,.16),(cx+dx*.60,cy+dy*.24,.16),(cx+dx,cy+dy,.16)],.018,glows[k],'Local circuit')
 # fractured floating bevel plates, not a large rectangular stand
 for dx,dy in [(-1.3,0),(1.2,-.22),(.38,1.24),(-.50,-1.21)]:
  o=cube('Satellite shard',(cx+dx,cy+dy,.07),(.35,.20,.13),tops[k],.025);o.rotation_euler[2]=rng.uniform(-.8,.8)
# Smooth data streams, offset five fibers in each ribbon. Real 3D curved geometry.
def smoothstep(t):return t*t*(3-2*t)
paths=[]
for k,(x,y) in enumerate(centers):
 v=Vector((x,y,0));n=v.normalized();side=Vector((-n.y,n.x,0))
 # curve twists naturally like a cable harness, and opens into the district.
 master=[]
 for j in range(101):
  t=j/100;rr=1.37+(v.length-2.22)*t
  bend=(.64 if k%2==0 else -.64)*math.sin(2*math.pi*t)*math.sin(math.pi*t)
  z=.24+.17*math.sin(math.pi*t)**2
  p=n*rr+side*bend;master.append(Vector((p.x,p.y,z)))
 for i in range(-2,3):
  pts=[]
  for j,p in enumerate(master):
   t=j/100;spread=.095+.023*math.sin(math.pi*t)
   q=p+side*(i*spread);q.z+=.01*i;pts.append(q)
  tube(pts,.025 if i==0 else .016,white if i==0 else glows[k],f'Data stream {k} / {i}')
 # one central guide for moving pulses; 3D -> projected 2D positions later
 paths.append(master)
# Extra orbital traces around the central nucleus, disc-like core light rings.
for r in [1.83,2.0]:
 pts=[(r*math.cos(j*2*math.pi/120),r*math.sin(j*2*math.pi/120),.10) for j in range(121)]
 tube(pts,.018,white,'Hub ring')
for name,(m,vs,fs) in batches.items():
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(vs,[],fs);mesh.update();o=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(o);mesh.materials.append(m)
def area(loc,col,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=col;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,.7))-o.location).to_track_quat('-Z','Y').to_euler()
area((-8,-8,14),(.58,.76,1),2300,11)
area((9,6,10),(.21,.64,1),2800,10)
area((1,-9,7),(.41,.26,1),1200,7)
area((0,7,11),(.83,.92,1),900,7)
bpy.ops.object.camera_add(location=(6,-21,25));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,.75))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=21.6;scene.camera=cam
bpy.context.view_layer.update()
def project(p):
 c=world_to_camera_view(scene,cam,Vector(p));return [round(c.x*1120,3),round((1-c.y)*1000,3)]
metadata={'paths':[[project(p) for p in q] for q in paths],'centers':[project((x,y,0)) for x,y in centers],'hub':project((0,0,0))}
(out/'projection.json').write_text(json.dumps(metadata))
scene.render.filepath=str(out/'network.png');bpy.ops.render.render(write_still=True)
