"""Render six original 3D engineering milestone sculptures using Blender."""
import bpy, math, sys, os
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(parents=True,exist_ok=True)
colors=[(.25,.3,1),(.1,.85,.65),(.04,.65,1),(1,.32,.11),(.76,.32,1),(.97,.64,.12)]
def material(name,c,metal=.45,rough=.24,em=0):
 m=bpy.data.materials.new(name);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=em
 return m
def cube(name,pos,dim,m,b=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=pos);o=bpy.context.object;o.name=name;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:md=o.modifiers.new('Machined edge','BEVEL');md.width=b;md.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def sphere(pos,r,m):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=pos);o=bpy.context.object;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def tube(a,b,r,m):
 a,b=Vector(a),Vector(b);v=b-a;bpy.ops.mesh.primitive_cylinder_add(vertices=20,radius=r,depth=v.length,location=(a+b)/2);o=bpy.context.object;o.rotation_euler=v.to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def ring(pos,r,m,minor=.04,rot=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=48,minor_segments=12,location=pos,rotation=rot);o=bpy.context.object;o.data.materials.append(m);return o
def light(pos,col,power,size):
 bpy.ops.object.light_add(type='AREA',location=pos);a=bpy.context.object;a.data.energy=power;a.data.color=col;a.data.shape='DISK';a.data.size=size;a.rotation_euler=(Vector((0,0,1))-a.location).to_track_quat('-Z','Y').to_euler()
for i,c in enumerate(colors):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 a=material('Jewel alloy',c,.56,.2);glow=material('Luminous edge',c,.15,.23,2.2);dark=material('Obsidian',(.025,.04,.065),.68,.21);silver=material('Titanium',(.44,.53,.66),.8,.22);white=material('Porcelain',(.7,.79,.9),.25,.29)
 cube('Floating display plinth',(0,0,.14),(3.7,2.9,.25),dark,.17);cube('Light seam',(0,0,.30),(3.52,2.72,.07),a,.12);cube('Display surface',(0,0,.39),(3.35,2.55,.14),dark,.10)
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
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=40;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5
 scene.render.threads_mode='FIXED';scene.render.threads=8
 try:scene.view_settings.view_transform='AgX'
 except TypeError:scene.view_settings.view_transform='Filmic'
 scene.world.color=(.05,.07,.12)
 light((-3,-4,6),(.75,.87,1),550,4);light((4,2,4),c,650,3);light((2,-4,3),(1,.84,.65),260,3)
 bpy.ops.object.camera_add(location=(4.8,-7.8,5.1));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.2))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=4.9;scene.camera=cam
 scene.render.resolution_x=420;scene.render.resolution_y=340;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
 scene.render.filepath=str(out/f'artifact_{i}.png');bpy.ops.render.render(write_still=True)
