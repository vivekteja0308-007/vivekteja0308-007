"""Blender headless 3D city. Usage: blender -b -t 8 -P this.py -- data.json outdir frames width samples."""
import bpy, math, json, sys, os, random
from mathutils import Vector
from pathlib import Path

args=sys.argv[sys.argv.index('--')+1:]
data=json.loads(Path(args[0]).read_text(encoding='utf-8'))
out=Path(args[1]);out.mkdir(parents=True,exist_ok=True)
frames=int(args[2]) if len(args)>2 else 20
width=int(args[3]) if len(args)>3 else 900
samples=int(args[4]) if len(args)>4 else 12
daily=sorted(data['days'],key=lambda d:d['date'])
assert len({d['date'] for d in daily})==len(daily)
active=[d for d in daily if d['count']>0]
peak=max([d['count'] for d in active],default=1)
n=max(1,len(active));cols=math.ceil(math.sqrt(n*2.4));rows=math.ceil(n/cols)
spacing=1.42
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=samples
scene.cycles.use_denoising=False;scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2;scene.cycles.glossy_bounces=3
scene.render.resolution_x=width;scene.render.resolution_y=round(width*.64);scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
scene.render.threads_mode='FIXED';scene.render.threads=min(8,os.cpu_count() or 4)
try: scene.view_settings.view_transform='AgX'
except TypeError: scene.view_settings.view_transform='Filmic'
scene.world.color=(.015,.02,.04)

def mat(name,color,metal=.0,rough=.4,emit=None,strength=0):
    m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
    if emit:
        p.inputs['Emission Color' if 'Emission Color' in p.inputs else 'Emission'].default_value=(*emit,1);p.inputs['Emission Strength'].default_value=strength
    return m
colors=[(.018,.68,.85),(.09,.24,.88),(.52,.10,.84),(.98,.45,.075)]
glass=[];framesmat=[];windows=[];roof=[]
for i,c in enumerate(colors):
    glass.append(mat('Reflective architectural glass '+str(i),tuple(v*.33+.015 for v in c),.66,.16))
    framesmat.append(mat('Metal facade '+str(i),tuple(v*.38+.08 for v in c),.75,.24))
    windows.append(mat('Lit windows '+str(i),tuple(v*.6 for v in c),.25,.22,c,1.7))
    roof.append(mat('Roof beacon '+str(i),c,.25,.18,c,3.5))
black=mat('Obsidian platform',(.013,.022,.04),.73,.19)
asphalt=mat('Midnight granite',(.018,.028,.045),.42,.32)
silver=mat('Titanium bevel',(.13,.22,.34),.8,.19)
teal=mat('Cyan luminous routes',(.015,.48,.65),.25,.3,(.03,.65,.95),2.8)
purple=mat('Violet edge',(.32,.08,.7),.3,.24,(.55,.16,1),2.3)
water=mat('Deep reflective water',(.005,.026,.046),.78,.15)
# Batched cubes keep hundreds of window meshes cheap. Faces may share a material.
batches={}
def box_data(center,scale,material):
    key=material.name
    if key not in batches:batches[key]=[material,[],[]]
    _,vs,fs=batches[key];i=len(vs);x,y,z=center;a,b,c=[v/2 for v in scale]
    vs.extend([(x-a,y-b,z-c),(x+a,y-b,z-c),(x+a,y+b,z-c),(x-a,y+b,z-c),(x-a,y-b,z+c),(x+a,y-b,z+c),(x+a,y+b,z+c),(x-a,y+b,z+c)])
    fs.extend(tuple(i+j for j in face) for face in [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def finish_batches():
    for name,(material,verts,faces) in batches.items():
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update();obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(material)
def cube(name,loc,scale,material,bevel=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(material)
    if bevel:
        mod=o.modifiers.new('Soft machined edges','BEVEL');mod.width=bevel;mod.segments=3
        mod=o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return o
W=cols*spacing+.9;D=rows*spacing+.9
cube('Floating titanium lower deck',(0,0,.34),(W+.15,D+.15,.45),black,.16)
cube('Precision alloy edge',(0,0,.62),(W+.25,D+.25,.12),silver,.065)
cube('Architectural podium',(0,0,.76),(W,D,.2),asphalt,.08)
# Realistic reflective environment plane, small height separation under platform.
cube('Water plane',(0,0,-.22),(160,160,.1),water)
for y in [-D/2,D/2]:box_data((0,y,.67),(W,.035,.045),teal)
for x in [-W/2,W/2]:box_data((x,0,.67),(.035,D,.045),purple)
for r in range(rows+1):
    y=(r-rows/2)*spacing
    box_data((0,y,.872),(cols*spacing,.025,.012),teal)
for c in range(cols+1):
    x=(c-cols/2)*spacing
    box_data((x,0,.872),(.022,rows*spacing,.012),teal)
# Buildings: every single tower is a positive-count date, height is monotonic square-root scaled.
rng=random.Random(7331)
for i,d in enumerate(active):
    r,c=divmod(i,cols)
    if r%2:c=cols-1-c
    x=(c-(cols-1)/2)*spacing;y=(r-(rows-1)/2)*spacing
    count=d['count'];k=0 if count<=2 else 1 if count<=6 else 2 if count<=14 else 3
    h=(.66+3.8*math.sqrt(count/peak))*min(1,10/max(cols,10))**.18
    f=.82+.08*((i*13)%3);w=f;dep=f*.94;z0=.91
    cube(d['date']+' / '+str(count)+' contributions',(x,y,z0+h/2),(w,dep,h),glass[k],.035)
    # Stone foundation, titanium corner mullions, glazing and stepped inset crown.
    box_data((x,y,z0-.035),(w+.16,dep+.16,.08),silver)
    for sx in [-1,1]:
        for sy in [-1,1]:box_data((x+sx*w/2,y+sy*dep/2,z0+h/2),(.036,.036,h*.98),framesmat[k])
    floors=max(3,int(h/.24))
    for j in range(floors):
        z=z0+(j+.48)*h/floors
        for s in [-1,1]:
            box_data((x,y+s*dep*.506,z-h/floors*.37),(w,.021,.027),framesmat[k])
            box_data((x+s*w*.506,y,z-h/floors*.37),(.021,dep,.027),framesmat[k])
            for q in range(3):
                if rng.random()<.64:
                    box_data((x+(q-1)*w*.25,y+s*(dep/2+.009),z),(.145,.018,h/floors*.44),windows[k])
                if rng.random()<.58:
                    box_data((x+s*(w/2+.009),y+(q-1)*dep*.25,z),(.018,.145,h/floors*.44),windows[k])
    top=z0+h
    # Height includes roofline; the small crown is an inset in the roof rather than another tower.
    box_data((x,y,top-.032),(w*.94,dep*.94,.057),silver)
    for s in [-1,1]:
        box_data((x,y+s*dep*.43,top+.003),(w*.91,.026,.016),roof[k])
        box_data((x+s*w*.43,y,top+.003),(.026,dep*.91,.016),roof[k])
    box_data((x,y,top+.005),(w*.3,dep*.3,.022),roof[k])
finish_batches()
# Controlled key, rim and fill lights, as on a physical architectural model.
def area(name,loc,color,power,size,target=(0,0,1)):
    bpy.ops.object.light_add(type='AREA',location=loc);a=bpy.context.object;a.name=name;a.data.energy=power;a.data.color=color;a.data.shape='DISK';a.data.size=size;a.rotation_euler=(Vector(target)-a.location).to_track_quat('-Z','Y').to_euler()
scale=max(W,D)/13
area('Softbox key',(-7*scale,-8*scale,13*scale),(.72,.86,1),2800*scale**2,8*scale)
area('Cyan water bounce',(-8*scale,5*scale,4*scale),(.07,.64,1),1700*scale**2,6*scale)
area('Violet rim',(7*scale,7*scale,8*scale),(.56,.16,1),2400*scale**2,7*scale)
area('Warm architectural fill',(8*scale,-7*scale,5*scale),(1,.53,.21),1000*scale**2,5*scale)
# Gentle camera orbit. True parallax, not moving a flat drawing.
bpy.ops.object.camera_add();cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=max(W*1.11,D*1.8)+3.1
target=Vector((0,0,1.43))
for j in range(frames):
    angle=math.radians(-55+5.8*math.sin(2*math.pi*j/max(frames,1)))
    dist=max(W,D)*2.1
    cam.location=(math.cos(angle)*dist,math.sin(angle)*dist,max(W,D)*.95)
    cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler()
    scene.render.filepath=str(out/f'frame_{j:03d}.png')
    bpy.ops.render.render(write_still=True)
