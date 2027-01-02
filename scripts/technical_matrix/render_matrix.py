"""Render one 3D exploded technology-stack sculpture with exact chip counts."""
import bpy, math, json, sys, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:];data=json.loads(Path(args[0]).read_text());out=Path(args[1]);out.mkdir(exist_ok=True,parents=True)
rng=random.Random(19);bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
colors=[(.57,.20,1),(.02,.66,1),(.035,.79,.54),(.97,.58,.12),(.12,.41,1),(.72,.24,.40)]
def mat(name,c,m=.45,r=.2,e=0):
 a=bpy.data.materials.new(name);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=e;return a
dark=mat('Obsidian substrate',(.012,.024,.045),.72,.20)
titanium=mat('Titanium pins',(.25,.38,.53),.86,.19)
ice=mat('Core energy',(.07,.5,1),.12,.24,2.0)
def cube(name,loc,dim,m,b=.045):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if b:md=o.modifiers.new('Precision bevel','BEVEL');md.width=b;md.segments=3;o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
 return o
def route(pts,r,m):
 c=bpy.data.curves.new('Fiber trace','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=2;p=c.splines.new('POLY');p.points.add(len(pts)-1)
 for q,v in zip(p.points,pts):q.co=(*v,1)
 o=bpy.data.objects.new('Fiber trace',c);bpy.context.collection.objects.link(o);c.materials.append(m);return o
anchors=[]
# Each wafer has exactly one chip per listed technology, not a fabricated score.
for i,g in enumerate(data):
 c=colors[i];tint=mat('Board '+g['category'],tuple(x*.28+.026 for x in c),.76,.19);em=mat('Trace '+g['category'],c,.2,.22,2.3);cap=mat('Chip '+g['category'],tuple(x*.45+.08 for x in c),.65,.20)
 z=9.6-i*1.72
 # stepped crystalline glass plates, distinct metallic edge detail
 cube('Wafer lower',(0,0,z),(5.9,2.65,.18),dark,.13)
 cube('Luminous interlayer',(0,0,z+.13),(5.76,2.52,.075),em,.1)
 cube('Printed circuit board',(0,0,z+.23),(5.56,2.36,.17),tint,.10)
 route([(-2.55,-1.05,z+.33),(2.55,-1.05,z+.33),(2.55,1.05,z+.33),(-2.55,1.05,z+.33),(-2.55,-1.05,z+.33)],.025,em)
 n=len(g['tech'])
 for j,name in enumerate(g['tech']):
  x=(j-(n-1)/2)*.96
  cube(name+' processor',(x,-.12,z+.47),(.72,.86,.29),dark,.055)
  cube(name+' lid',(x,-.12,z+.646),(.62,.76,.08),cap,.045)
  # Tiny distinct bright inlay and microchip contacts.
  cube(name+' die',(x,-.12,z+.697),(.27,.29,.033),em,.03)
  for k in range(-2,3):
   for sy in [-1,1]:cube('Contact',(x+k*.13,-.12+sy*.49,z+.45),(.066,.20,.055),titanium,.01)
  route([(x,-.72,z+.34),(x,-.86,z+.34),(x*.63,-.95,z+.34)],.016,em)
  route([(x,.42,z+.34),(x,.80,z+.34),(x*.82,1.02,z+.34)],.017,em)
 # Tiny metallic connectors at end of each functional wafer.
 for s in [-1,1]:
  for j in range(4):cube('Edge bus',(s*2.49,-.72+j*.45,z+.39),(.23,.21,.20),cap,.028)
 anchors.append((3.0,0,z+.22))
 # vertically aligned data rails, with gaps at each layer
 if i<5:
  for s in [-1,1]:
   route([(s*2.26,.87,z-.10),(s*2.26,.87,z-.38),(s*2.26,.87,z-1.40)],.033,ice)
# bottom architecture hub
cube('Foundation',(0,0,.39),(6.35,3.02,.27),dark,.16)
cube('Foundation edge',(0,0,.56),(6.15,2.90,.07),titanium,.08)
route([(-2.93,-1.4,.59),(2.93,-1.4,.59),(2.93,1.4,.59),(-2.93,1.4,.59),(-2.93,-1.4,.59)],.025,ice)
def area(loc,c,p,s):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.data.energy=p;o.data.color=c;o.data.shape='DISK';o.data.size=s;o.rotation_euler=(Vector((0,0,5.0))-o.location).to_track_quat('-Z','Y').to_euler()
area((-7,-10,13),(.65,.82,1),2100,8);area((6,5,11),(.34,.52,1),2200,7);area((4,-7,7),(1,.85,.72),750,6)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=52;scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.render.threads_mode='FIXED';scene.render.threads=8
scene.render.resolution_x=730;scene.render.resolution_y=900;scene.render.resolution_percentage=100;scene.render.film_transparent=True;scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
scene.world.color=(.027,.041,.08)
try:scene.view_settings.view_transform='AgX'
except TypeError:scene.view_settings.view_transform='Filmic'
bpy.ops.object.camera_add(location=(7.0,-21,12.5));cam=bpy.context.object;cam.rotation_euler=(Vector((0,0,5.05))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=12.25;scene.camera=cam;bpy.context.view_layer.update()
def project(pt):
 c=world_to_camera_view(scene,cam,Vector(pt));return [c.x*730,(1-c.y)*900]
(out/'projection.json').write_text(json.dumps([project(pt) for pt in anchors]))
scene.render.filepath=str(out/'matrix.png');bpy.ops.render.render(write_still=True)
