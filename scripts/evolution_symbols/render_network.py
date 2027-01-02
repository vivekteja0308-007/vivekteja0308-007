"""Original radial 3D architecture. Real geometry and projected paths for motion."""
import bpy, math, random, json, sys
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
rng=random.Random(7403)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=54;scene.cycles.use_denoising=False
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
colors=[(.075,.29,.95),(.035,.72,.62),(.025,.56,.99),(.95,.34,.10),(.50,.22,.88),(.94,.64,.14)]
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
# The central processor embodies Vivek's integrated engineering capabilities.
cube('Core substrate',(0,0,.15),(3.0,3.0,.26),black,.15)
cube('Processor lid',(0,0,.48),(2.50,2.50,.42),metal,.15)
cube('Sapphire silicon',(0,0,.77),(2.10,2.10,.25),glass[0],.12)
ring(0,0,.91,1.98,1.98,white,.039)
for sx in [-1,1]:
 for j in range(-5,6):
  q=j*.245
  cube('Processor contact',(sx*1.55,q,.32),(.43,.10,.13),tops[2],.02)
  cube('Processor contact',(q,sx*1.55,.32),(.10,.43,.13),tops[2],.02)
bpy.ops.object.text_add(location=(-.82,-.30,.92));o=bpy.context.object;o.data.body='VT';o.data.size=1.0;o.data.extrude=.045;o.data.bevel_depth=.014;o.data.materials.append(white)
# Translate the unique milestone objects into the same 3D scene.
global_cube=cube
def artifact(i,cx,cy):
 a=glass[i];glow=glows[i];dark=black;silver=metal;white=mat('Paper/screen '+str(i),(.52,.68,.83),.22,.28)
 scale=1.18
 def pos(p):return (cx+scale*p[0],cy+scale*p[1],scale*p[2])
 def cube(name,p,dim,m,b=.05):return global_cube(name,pos(p),tuple(scale*q for q in dim),m,b*scale)
 def sphere(p,r,m):
  bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r*scale,location=pos(p));o=bpy.context.object;o.data.materials.append(m)
  for f in o.data.polygons:f.use_smooth=True
  return o
 def tube(p,q,r,m):
  p,q=Vector(pos(p)),Vector(pos(q));v=q-p;bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=r*scale,depth=v.length,location=(p+q)/2);o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
 def ring(p,r,m,minor=.04,rot=(0,0,0)):
  bpy.ops.mesh.primitive_torus_add(major_radius=r*scale,minor_radius=minor*scale,major_segments=48,minor_segments=12,location=pos(p),rotation=rot);o=bpy.context.object;o.data.materials.append(m);return o
 cube('Connected substrate',(0,0,.14),(2.95,2.3,.20),dark,.16)
 cube('Glass circuit deck',(0,0,.26),(2.8,2.15,.08),a,.10)
 if i==0:
  nodes=[(-1.12,-.46,1.12),(-.95,.66,1.65),(.9,.66,1.65),(1.13,-.46,1.12),(0,-.75,1.96)];center=(0,0,1.50)
  sphere(center,.43,a);ring(center,.52,glow,.045,(math.radians(60),0,.4))
  for k,n in enumerate(nodes):
   sphere(n,.24,glow if k==4 else a);tube(n,center,.045,silver)
  for j in range(len(nodes)-1):tube(nodes[j],nodes[j+1],.025,a)
 elif i==1:
  for j,h in enumerate([.50,.87,1.25,1.70,2.14]):
   x=(j-2)*.57
   cube('Sorted value',(x,0,.46+h/2),(.43,.88,h),a,.06)
   cube('Value cap',(x,0,.48+h),(.38,.80,.065),glow,.025)
   for k in range(int(h/.28)):cube('Array cell',(x,-.46,.61+k*.28),(.30,.035,.1),silver,.015)
  tube((-1.4,-.93,.48),(1.45,-.93,.48),.035,glow)
 elif i==2:
  cube('Portfolio display',(0,.28,1.45),(2.85,.15,1.72),silver,.10)
  cube('Glass screen',(0,.19,1.45),(2.64,.055,1.52),dark,.06)
  cube('Top panel',(0,.14,2.04),(2.4,.05,.18),a,.03)
  cube('Hero panel',(-.51,.12,1.51),(1.37,.05,.68),a,.04)
  for z,w in [(1.74,.75),(1.45,.62),(1.16,.8)]:cube('Content lines',(.64,.12,z),(w,.05,.09),glow,.02)
  cube('Stand',(0,.27,.64),(.22,.24,.44),silver,.025);cube('Foot',(0,.15,.48),(1.25,.63,.08),silver,.04)
 elif i==3:
  cube('Video body',(0,.08,1.32),(2.18,1.12,1.38),a,.15)
  for y,r in [(-.58,.63),(-.77,.52),(-.91,.41)]:
   tube((.24,y-.08,1.37),(.24,y+.13,1.37),r,dark);ring((.24,y-.09,1.37),r*.87,glow,.035,(math.pi/2,0,0))
  sphere((.24,-1.02,1.37),.26,a)
  for x in [-.55,.46]:ring((x,.18,2.02),.39,silver,.095)
  cube('Control panel',(-.69,-.52,1.26),(.34,.045,.55),dark,.04)
  for z in [1.1,1.3,1.5]:sphere((-.68,-.56,z),.055,glow)
 elif i==4:
  # Closed credential book, upright on a low plinth.
  cube('Paper block',(0,0,1.42),(1.82,.45,1.72),white,.06)
  for y in [-.26,.26]:cube('Royal cover',(0,y,1.42),(1.98,.10,1.86),a,.06)
  cube('Spine',(-.94,0,1.42),(.17,.59,1.88),dark,.07)
  for z in [1.03,1.25,1.47,1.69,1.91]:cube('Page details',(.92,0,z),(.026,.39,.015),silver,.005)
  # V monogram made from actual metal rods.
  tube((-.54,-.323,1.91),(0,-.323,.98),.095,glow);tube((0,-.323,.98),(.54,-.323,1.91),.095,glow)
  for z in [.70,2.14]:cube('Cover inlay',(0,-.32,z),(1.53,.025,.04),glow,.014)
 else:
  for x,y,h in [(-.98,-.3,.92),(0,-.3,1.56),(.98,-.3,.71),(-.55,.55,1.88),(.55,.55,1.20)]:
   cube('Tower',(x,y,.45+h/2),(.75,.70,h),a,.05)
   cube('Roof',(x,y,.45+h),(.70,.66,.06),glow,.025)
   for z in [.60+j*.23 for j in range(int(h/.23))]:
    for q in [-.20,0,.20]:
     cube('Window',(x+q,y-.36,z),(.11,.027,.095),glow,.01)
     cube('Window',(x+.385,y+q,z),(.025,.11,.095),glow,.01)

for i,(cx,cy) in enumerate(centers):artifact(i,cx,cy)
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
