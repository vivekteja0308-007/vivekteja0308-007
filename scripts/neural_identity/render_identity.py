"""Render an original abstract 3D neural sculpture. Not an anatomical brain model."""
import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector
args=sys.argv[sys.argv.index('--')+1:];out=Path(args[0]);out.mkdir(exist_ok=True,parents=True);frames=int(args[1]) if len(args)>1 else 24
rng=random.Random(923)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,m=.4,r=.2,e=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e;return a
black=mat('Obsidian glass',(.012,.027,.065),.77,.16);metal=mat('Silver alloy',(.24,.39,.62),.86,.18)
cyan=mat('Cyan intelligence',(.035,.65,1),.22,.2,2.7);violet=mat('Violet reasoning',(.39,.13,1),.3,.21,2.1)
blue=mat('Sapphire',(.04,.25,.77),.72,.16);gold=mat('Gold accent',(1,.63,.15),.3,.23,1.5)
def cube(name,pos,dim,m,b=.06):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:md=o.modifiers.new('Bevel','BEVEL');md.width=b;md.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def tube(points,r,m,name='Synapse'):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for q,p in zip(sp.points,points):q.co=(*p,1)
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);cu.materials.append(m);return o
def sphere(pos,r,m):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=pos);o=bpy.context.object;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
# Each hemisphere is an irregular ellipsoid with wave-shaped neural grooves.
# Build an intricate sculptural open network instead of a clinical anatomy asset.
def point(side,u,v):
 # u polar angle, v longitude; x is central fissure, y front/back, z vertical.
 r=1+.044*math.sin(7*v+3*u)+.028*math.sin(11*u-4*v)
 x=side*(.72+.66*math.sin(u)*math.cos(v)*r)
 y=1.30*math.sin(u)*math.sin(v)*r
 z=2.17+.98*math.cos(u)*r
 return Vector((x,y,z))
for side in [-1,1]:
 # translucent-ish sculptural metal lobes, with breathing valleys on exterior.
 verts=[];faces=[];U=30;V=60
 for a in range(U+1):
  u=.015+(math.pi-.03)*a/U
  for b in range(V):verts.append(point(side,u,b*2*math.pi/V))
 for a in range(U):
  for b in range(V):faces.append((a*V+b,a*V+(b+1)%V,(a+1)*V+(b+1)%V,(a+1)*V+b))
 mesh=bpy.data.meshes.new('Sculpted hemi');mesh.from_pydata(verts,[],faces);mesh.update();obj=bpy.data.objects.new('Neural hemisphere',mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(blue if side>0 else black)
 for p in mesh.polygons:p.use_smooth=True
 # Curving neural traces follow the surface; vivid wires follow the grooves.
 for j in range(11):
  phi=j*2*math.pi/11
  pts=[]
  for k in range(63):
   u=.19+2.76*k/62;v=phi+.19*math.sin(u*5+j*.3)+.1*math.sin(u*10)
   q=point(side,u,v);q=Vector((side*.72,0,2.17))+(q-Vector((side*.72,0,2.17)))*1.04;pts.append(q)
  tube(pts,.018,cyan if (j+side)%3 else violet)
  for k in [9,24,39,54]:
   if rng.random()>.22:sphere(pts[k],rng.uniform(.035,.067),cyan if j%2 else gold)
 for j in range(5):
  theta=.48+j*.43;pts=[]
  for k in range(100):
   v=k*2*math.pi/99;u=theta+.14*math.sin(v*5+j*.8);q=point(side,u,v);q=Vector((side*.72,0,2.17))+(q-Vector((side*.72,0,2.17)))*1.045;pts.append(q)
  tube(pts,.012,metal if j%2 else violet)
# Central vertical fiber bundle joins both hemispheres to the illuminated processor.
for j in range(7):
 y=(j-3)*.15;pts=[]
 for k in range(50):
  t=k/49;pts.append((.13*math.sin(t*math.pi*2+j*.4),y*(.7+t*.4),.65+t*1.03))
 tube(pts,.027,cyan if j%2==0 else violet,'Core bus')
# Precision floating processor platform.
cube('Processor base',(0,0,.24),(4.00,3.15,.30),black,.16)
cube('Polished titanium seam',(0,0,.42),(3.83,2.99,.08),metal,.08)
cube('Silicon platform',(0,0,.53),(3.6,2.78,.16),blue,.1)
for r,m,z in [(1.53,cyan,.67),(1.72,violet,.64)]:
 tube([(r*math.cos(k*2*math.pi/110),r*.67*math.sin(k*2*math.pi/110),z) for k in range(111)],.026,m,'Illuminated orbit')
for s in [-1,1]:
 for j in range(-5,6):
  cube('Core contact',(s*1.92,j*.24,.48),(.19,.10,.10),metal,.02)
# Five small crystalline orbit nodes symbolize listed focus areas.
for k in range(5):
 t=k*2*math.pi/5+.3;x=2.20*math.cos(t);y=1.48*math.sin(t);z=1.22+.23*math.sin(2*t)
 sphere((x,y,z),.13,gold if k==0 else cyan)
 tube([(x,y,z),(x*.78,y*.78,z+.18),(x*.49,y*.49,1.68)],.016,metal,'Peripheral connection')
def area(loc,col,power,size):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=power;o.data.color=col;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1.7))-o.location).to_track_quat('-Z','Y').to_euler()
area((-4,-5,6),(.57,.76,1),650,4)
area((5,3,5),(.24,.34,1),850,4)
area((2,-4,3),(.8,.92,1),200,3)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=14;scene.cycles.use_denoising=False;scene.cycles.max_bounces=4;scene.render.threads_mode='FIXED';scene.render.threads=8
scene.render.resolution_x=600;scene.render.resolution_y=520;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.world.color=(.035,.052,.09)
try:scene.view_settings.view_transform='AgX'
except TypeError:scene.view_settings.view_transform='Filmic'
bpy.ops.object.camera_add();cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=5.35;scene.camera=cam
for j in range(frames):
 t=j/frames;angle=math.radians(-68+11*math.sin(2*math.pi*t));cam.location=(9*math.cos(angle),9*math.sin(angle),5.4);cam.rotation_euler=(Vector((0,0,1.75))-cam.location).to_track_quat('-Z','Y').to_euler()
 scene.render.filepath=str(out/f'frame_{j:03d}.png');bpy.ops.render.render(write_still=True)
