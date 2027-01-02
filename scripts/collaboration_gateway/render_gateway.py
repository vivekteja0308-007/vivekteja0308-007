"""Original 3D collaboration portal with four separate contact-route sculptures."""
import bpy,math,sys,json
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
def mat(name,c,m=.5,r=.22,e=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e;return a
dark=mat('Obsidian glass',(.016,.031,.055),.8,.16);metal=mat('Machined alloy',(.14,.24,.38),.8,.19)
colors=[(.12,.75,1),(.19,.41,1),(.67,.20,.91),(1,.52,.13)]
glow=[mat('Signal '+str(i),c,.20,.22,2.5) for i,c in enumerate(colors)]
shell=[mat('Material '+str(i),tuple(v*.37+.06 for v in c),.73,.18) for i,c in enumerate(colors)]
ice=mat('Portal light',(.04,.65,1),.18,.2,3.4)
def cube(name,loc,dim,m,b=.055):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:md=o.modifiers.new('Machined bevel','BEVEL');md.width=b;md.segments=3;o.modifiers.new('Normals','WEIGHTED_NORMAL')
 return o
def tube(points,r,m,name='Route'):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=3;sp=cu.splines.new('POLY');sp.points.add(len(points)-1)
 for q,p in zip(sp.points,points):q.co=(*p,1)
 o=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(o);cu.materials.append(m);return o
def ball(p,r,m):
 bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=r,location=p);o=bpy.context.object;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
def torus(p,r,m,minor=.05,rot=(0,0,0)):
 bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=minor,major_segments=72,minor_segments=12,location=p,rotation=rot);o=bpy.context.object;o.data.materials.append(m);return o
# One unified suspended platform; four work pathways meet at the central portal.
cube('Floating platform',(0,.3,.10),(14.3,7.2,.24),dark,.16)
cube('Metal edge',(0,.3,.25),(14.05,6.95,.055),metal,.08)
# A broad portal ring, tilted vertically, through which the four channels emerge.
for radius,minor,m in [(1.81,.17,metal),(1.59,.07,ice),(1.99,.045,glow[1]),(1.38,.025,glow[2])]:
 torus((0,2.03,2.15),radius,m,minor,(math.pi/2,0,0))
# Ring engravings around the perimeter, geometric ports.
for j in range(24):
 t=j*2*math.pi/24;x=1.88*math.cos(t);z=2.15+1.88*math.sin(t)
 o=cube('Portal segment',(x,2.0,z),(.19,.22,.075),shell[j%4],.02);o.rotation_euler[1]=-t
# VT identity glyph suspended within the gateway; real luminous metal rods.
tube([(-.62,1.99,2.66),(-.22,1.99,1.66),(.18,1.99,2.66)],.065,ice)
tube([(.30,1.99,2.66),(1.01,1.99,2.66)],.055,glow[1]);tube([(.65,1.99,2.66),(.65,1.99,1.70)],.055,glow[1])
cube('Portal foundation',(0,2.0,.47),(4.30,1.45,.30),metal,.13)
# Four distinct symbols, each representing a public contact route.
xs=[-5.1,-1.7,1.7,5.1];ys=-2.15
for i,x in enumerate(xs):
 cube('Route platform',(x,ys,.42),(2.48,1.80,.22),dark,.13)
 cube('Circuit seam',(x,ys,.555),(2.35,1.66,.065),glow[i],.08)
 cube('Glass deck',(x,ys,.62),(2.20,1.51,.1),shell[i],.07)
 if i==0: # code branch
  pts=[(x-.70,ys-.2,.82),(x-.15,ys-.2,1.37),(x+.62,ys-.2,2.02)]
  tube(pts,.078,glow[i]);tube([(x-.15,ys-.2,1.37),(x+.65,ys-.2,1.37)],.060,metal)
  for q in pts+[(x+.65,ys-.2,1.37)]:ball(q,.15,shell[i]);torus(q,.19,glow[i],.023,(math.pi/2,0,0))
 elif i==1: # people / professional graph
  for dx,z,r in [(-.45,1.65,.28),(.45,1.65,.28),(0,2.05,.31)]:
   ball((x+dx,ys,z),r,shell[i]);torus((x+dx,ys,z),r+.064,glow[i],.025,(math.pi/2,0,0))
   cube('Connection body',(x+dx,ys,.98 if dx else 1.25),(.52,.46,.55),dark,.14)
  tube([(x-.45,ys,1.65),(x,ys,2.05),(x+.45,ys,1.65)],.03,glow[i])
 elif i==2: # portfolio monitor
  cube('Portfolio display',(x,ys,1.47),(1.86,.18,1.20),metal,.1)
  cube('Screen',(x,ys-.11,1.47),(1.70,.04,1.04),dark,.055)
  cube('Hero preview',(x-.31,ys-.14,1.53),(.70,.035,.61),shell[i],.045)
  for z,w in [(1.82,.54),(1.60,.48),(1.37,.55)]:cube('Content line',(x+.42,ys-.14,z),(w,.032,.08),glow[i],.02)
  cube('Stand',(x,ys, .83),(.22,.28,.43),metal,.03)
 else: # envelope
  cube('Message envelope',(x,ys,1.40),(1.81,.26,1.08),shell[i],.08)
  tube([(x-.88,ys-.145,1.89),(x,ys-.145,1.27),(x+.88,ys-.145,1.89)],.035,glow[i])
  tube([(x-.88,ys-.145,.90),(x-.14,ys-.145,1.45)],.023,metal)
  tube([(x+.88,ys-.145,.90),(x+.14,ys-.145,1.45)],.023,metal)
# Parallel illuminated floor tracks; emit animated pulses based on the actual projections.
routes=[]
for i,x in enumerate(xs):
 pts=[]
 for j in range(101):
  t=j/100;u=t*t*(3-2*t);pts.append((x*u,1.35-3.0*t,.36))
 for h in [-1,0,1]:
  tube([(a+h*.075,b,.36+(.013 if h==0 else 0)) for a,b,c in pts],.024 if h==0 else .015,glow[i])
 routes.append(pts)
def area(loc,c,p,s):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.shape='DISK';o.data.size=s;o.rotation_euler=(Vector((0,0,1.3))-o.location).to_track_quat('-Z','Y').to_euler()
area((-6,-7,10),(.62,.82,1),2200,9);area((6,5,7),(.27,.47,1),1850,7);area((0,-6,5),(1,.74,.48),750,5)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=54;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.render.threads_mode='FIXED';scene.render.threads=8
scene.render.resolution_x=1130;scene.render.resolution_y=650;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.world.color=(.028,.042,.08)
try:scene.view_settings.view_transform='AgX'
except TypeError:scene.view_settings.view_transform='Filmic'
bpy.ops.object.camera_add(location=(0,-18,12.2));cam=bpy.context.object;cam.rotation_euler=(Vector((0,.2,1.6))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=16.4;scene.camera=cam;bpy.context.view_layer.update()
def project(pt):
 c=world_to_camera_view(scene,cam,Vector(pt));return [c.x*1130,(1-c.y)*650]
(out/'projection.json').write_text(json.dumps({'routes':[[project(q) for q in p] for p in routes],'labels':[project((x,ys-.7,.25)) for x in xs]}))
scene.render.filepath=str(out/'gateway.png');bpy.ops.render.render(write_still=True)
