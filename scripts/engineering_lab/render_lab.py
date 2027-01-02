"""Original 3D project exhibits for the Engineering Intelligence Lab."""
import bpy, math, random, sys
from pathlib import Path
from mathutils import Vector
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
colors=[(.64,.15,1),(.95,.25,.55),(.03,.64,1),(1,.32,.07),(.02,.85,.54)]
def mat(name,c,metal=.45,rough=.22,e=0):
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF')
 p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e
 return m
def cube(name,loc,dim,m,b=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:md=o.modifiers.new('Soft titanium bevel','BEVEL');md.width=b;md.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def ball(loc,r,m,ico=False):
 if ico:bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=loc)
 else:bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=20,radius=r,location=loc)
 o=bpy.context.object;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def line(points,r,m):
 cu=bpy.data.curves.new('Signal',type='CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3
 sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for v,p in zip(sp.points,points):v.co=(*p,1)
 o=bpy.data.objects.new('Signal',cu);bpy.context.collection.objects.link(o);cu.materials.append(m);return o
def ring(pos,r,m,minor=.035,rot=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=64,minor_segments=12,location=pos,rotation=rot);o=bpy.context.object;o.data.materials.append(m);return o
def chip(pos,w,m,glow):
 x,y,z=pos;cube('Microprocessor',(x,y,z),(w,w,.20),m,.07);cube('Silicon',(x,y,z+.13),(w*.68,w*.68,.10),glow,.045)
 for k in range(-2,3):
  for s in [-1,1]:
   cube('Contact',(x+s*w*.57,y+k*w*.15,z),(.17,.08,.10),metal,.014)
   cube('Contact',(x+k*w*.15,y+s*w*.57,z),(.08,.17,.10),metal,.014)
def light(pos,col,power,size):
 bpy.ops.object.light_add(type='AREA',location=pos);o=bpy.context.object;o.data.energy=power;o.data.color=col;o.data.shape='DISK';o.data.size=size;o.rotation_euler=(Vector((0,0,1.5))-o.location).to_track_quat('-Z','Y').to_euler()
for i,c in enumerate(colors):
 bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
 a=mat('Tinted chrome',tuple(q*.46+.045 for q in c),.72,.18);glow=mat('Active light',c,.20,.22,2.5);metal=mat('Titanium',(.22,.34,.50),.85,.22);dark=mat('Obsidian',(.018,.032,.059),.72,.2);white=mat('Ice',(.26,.65,1),.12,.22,1.8)
 cube('Engineering instrument base',(0,0,.15),(5.7,4.0,.26),dark,.17)
 cube('Precision alloy edge',(0,0,.31),(5.5,3.83,.08),a,.12)
 # Five individually designed project sculptures.
 if i==0:
  # Multi-agent organization evolving through three topologies.
  groups=[(-1.7,-.2,.76),(.0,.2,1.40),(1.7,.45,2.0)]
  for j,(x,y,z) in enumerate(groups):
   ball((x,y,z),.35,glow if j==2 else a,True)
   ring((x,y,z),.49,glow,.03,(.7,.1,0))
   for k in range(3+j):
    t=k*2*math.pi/(3+j);n=(x+.84*math.cos(t),y+.64*math.sin(t),z+.27*math.sin(2*t))
    ball(n,.18 if j<2 else .20,a,True);line([(x,y,z),n],.035,metal)
   if j<2:line([(x+.45,y,z),(groups[j+1][0]-.48,groups[j+1][1],groups[j+1][2])],.046,glow)
  ring((0,.2,.44),1.72,glow,.026)
 elif i==1:
  # Upright conversation device, heart sculpture, reflection/insight signal.
  cube('Phone',(-.65,.34,1.83),(1.85,.28,2.73),metal,.14)
  cube('OLED',(-.65,.176,1.83),(1.65,.055,2.49),dark,.10)
  for x,z,w in [(-.88,2.58,1.03),(-.40,2.02,.90),(-.92,1.45,.96)]:
   cube('Conversation bubble',(x,.13,z),(w,.06,.35),a,.075)
   for k in [0,.10]:cube('Text line',(x,.09,z+k-.055),(w*.67,.024,.04),white,.008)
  pts=[]
  for k in range(121):
   t=2*math.pi*k/120;x=16*math.sin(t)**3/18;y=(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/18
   pts.append((1.05+x*.82,.03,1.95+y*.82))
  line(pts,.08,glow);ball((1.05,.13,1.90),.32,a)
  line([(-2.3,-1.2,.51),(-1.7,-1.2,.51),(-1.45,-1.2,.80),(-1.14,-1.2,.41),(-.80,-1.2,1.02),(-.46,-1.2,.51),(1.9,-1.2,.51)],.05,glow)
 elif i==2:
  # Orchestrator, specialist chips, evidence fan-in and final decision.
  chip((0,.30,1.38),1.14,a,glow)
  for j,(x,y,z) in enumerate([(-1.75,.0,.65),(-.98,1.1,.75),(1.15,1.05,.75),(1.77,-.1,.65)]):
   chip((x,y,z),.72,metal,white)
   line([(x,y,z+.09),(x*.68,y,.82),(0,.3,1.40)],.044,glow)
  cube('Decision output',(0,-1.15,.78),(1.44,.54,.76),a,.09)
  cube('Output field',(0,-1.44,.80),(1.18,.03,.48),dark,.035)
  line([(-.34,-1.47,.78),(-.10,-1.47,.61),(.38,-1.47,.98)],.060,white)
  line([(0,.2,1.38),(0,-.3,1.10),(0,-1.1,.92)],.06,glow)
 elif i==3:
  # Solar sphere + magnetic loops, observation satellite and X-ray time series.
  sun=mat('Solar photosphere',(1,.25,.025),.05,.37,1.8)
  p=sun.node_tree.nodes.get('Principled BSDF');noise=sun.node_tree.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=9;noise.inputs['Detail'].default_value=4
  ramp=sun.node_tree.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.22;ramp.color_ramp.elements[0].color=(.30,.025,.005,1);ramp.color_ramp.elements[1].position=.76;ramp.color_ramp.elements[1].color=(1,.61,.08,1)
  sun.node_tree.links.new(noise.outputs['Fac'],ramp.inputs[0]);sun.node_tree.links.new(ramp.outputs[0],p.inputs['Base Color']);sun.node_tree.links.new(ramp.outputs[0],p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'])
  ball((-1.1,.38,1.64),1.06,sun)
  for j in range(4):
   ang=j*.5;pts=[(-1.1+math.cos(t)*(.98+.22*j)*math.cos(ang),.38+math.cos(t)*(.98+.22*j)*math.sin(ang),1.64+math.sin(t)*(1.22+.12*j)) for t in [math.pi*k/60 for k in range(61)]];line(pts,.028,glow)
  cube('Solar observatory',(1.30,.5,1.86),(.62,.62,.62),metal,.08)
  for s in [-1,1]:
   cube('Solar panel',(1.30+s*.95,.5,1.86),(1.05,.62,.045),a,.025)
   for k in range(4):cube('Solar cell',(1.3+s*.95-.43+k*.28,.5,1.896),(.024,.55,.015),white,.004)
  for k in range(4):line([(-.4,.2,2.2),(1.00-k*.05,.5,1.86)],.014,white)
  vals=[.1,.16,.13,.25,.22,.66,.38,.95,.44,.31,.21,.4,.19,.18,.22]
  line([(x*.30-2.1,-1.37,.44+v*.90) for x,v in enumerate(vals)],.045,glow)
  line([(-2.25,-1.39,.40),(2.35,-1.39,.4)],.025,metal)
 else:
  # Array with highlighted pair and a separate nested stack to visualize problem solving.
  vals=[.65,1.45,.95,1.9,1.2,2.12,.58]
  for j,h in enumerate(vals):
   x=(j-3)*.66;cube('Array element',(x,.15,.42+h/2),(.52,1.05,h),glow if j in (1,4) else a,.07)
   cube('Index plate',(x,-.85,.46),(.49,.46,.12),metal,.035)
   for q in range(int(h/.24)):cube('Value band',(x,-.39,.59+q*.24),(.35,.028,.08),white,.012)
  line([(-1.32,-.88,.65),(-1.32,-1.35,.66),(.66,-1.35,.66),(.66,-.88,.65)],.055,glow)
  for z in [.52,.71,.90]:cube('Stack frame',(2.36,1.2,z),(.50,.65,.14),metal,.035)
 scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=48;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5
 scene.render.threads_mode='FIXED';scene.render.threads=8
 try:scene.view_settings.view_transform='AgX'
 except TypeError:scene.view_settings.view_transform='Filmic'
 scene.world.color=(.025,.037,.07)
 light((-4,-6,8),(.68,.82,1),1250,6);light((4,3,6),c,1600,5);light((3,-5,5),(1,.82,.68),450,4)
 bpy.ops.object.camera_add(location=(5.5,-9.7,6.4));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,1.25))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=7.0;scene.camera=cam
 scene.render.resolution_x=710;scene.render.resolution_y=590;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
 scene.render.filepath=str(out/f'lab_{i}.png');bpy.ops.render.render(write_still=True)
