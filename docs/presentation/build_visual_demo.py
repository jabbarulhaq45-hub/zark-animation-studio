"""Original conventional Blender illustration for the README. Not an autonomous film output.
Run: blender -b --python build_visual_demo.py -- --output /new/output/directory
"""
import bpy, math, argparse, sys, random
from pathlib import Path
from mathutils import Vector
p=argparse.ArgumentParser();p.add_argument('--output',required=True);a=p.parse_args(sys.argv[sys.argv.index('--')+1:]);out=Path(a.output);out.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=32;s.cycles.use_denoising=False
s.render.resolution_x=1200;s.render.resolution_y=800;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.view_settings.view_transform='AgX';s.render.film_transparent=False
s.world=bpy.data.worlds.new('World');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.24,.27,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.4

def mat(name,color,rough=.5,metal=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;n=m.node_tree.nodes.get('Principled BSDF');n.inputs['Base Color'].default_value=(*color,1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal;return m
shell=mat('Shell • warm chestnut',(.24,.085,.035),.32);joint=mat('Joints',(.11,.033,.016),.48);tan=mat('Face warm',(.46,.21,.09),.45);white=mat('Eye ivory',(.95,.94,.85),.2);black=mat('Pupils',(.013,.018,.022),.15);iris=mat('Iris amber',(.18,.3,.16),.22);orange=mat('Scarf • tangerine',(.88,.19,.035),.68);green=mat('Satchel • moss',(.12,.25,.15),.75);gold=mat('Buckles',(.7,.4,.1),.3,.6);groundmat=mat('Studio floor',(.72,.77,.73),.8)
char=[];environment=[]
def uv(name,loc,scale,m,group=char):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,location=loc);o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m)
 for poly in o.data.polygons:poly.use_smooth=True
 if group is not None:group.append(o)
 return o

def rod(name,points,r,m,group=char):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=16;c.bevel_depth=r;c.bevel_resolution=4;sp=c.splines.new('BEZIER');sp.bezier_points.add(len(points)-1)
 for b,co in zip(sp.bezier_points,points):b.co=co;b.handle_left_type='AUTO';b.handle_right_type='AUTO'
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);c.materials.append(m)
 if group is not None:group.append(o)
 return o

def mesh(name,verts,faces,m,group=char):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 if group is not None:group.append(o)
 return o

# All geometry and materials are conventional editable Blender objects.
uv('Abdomen',(0,.28,1.2),(.52,.6,.62),shell);uv('Thorax',(0,0,1.95),(.36,.34,.58),shell);uv('Neck',(0,-.02,2.45),(.16,.16,.2),joint);head=uv('Head',(0,-.04,2.95),(.64,.5,.64),shell)
uv('Muzzle',(0,-.405,2.75),(.4,.18,.28),tan)
eyes=[]
for sign in [-1,1]:
 x=sign*.255
 uv('Eye white',(x,-.462,3.06),(.255,.175,.32),white)
 uv('Iris',(x+sign*.012,-.614,3.04),(.126,.05,.166),iris)
 uv('Pupil',(x+sign*.012,-.651,3.04),(.067,.026,.105),black)
 uv('Catchlight',(x-.027,-.676,3.096),(.025,.012,.034),white)
 rod('Eyebrow',[(sign*.075,-.48,3.36),(sign*.28,-.49,3.43),(sign*.46,-.425,3.35)],.045,joint)
 rod('Antenna',[(sign*.31,.01,3.43),(sign*.42,-.02,3.86),(sign*.63,-.13,4.05)],.036,joint)
 uv('Antenna tip',(sign*.63,-.13,4.05),(.08,.09,.1),tan)
 # Four lower legs plus two arms = six limbs.
 for yy in [-.32,.32]:
  pts=[(sign*.26,yy*.6,1.36),(sign*.57,yy, .83),(sign*.48,yy-.12,.16)]
  rod('Leg',pts,.073,shell);uv('Knee',pts[1],(.1,.1,.1),joint);uv('Foot',(sign*.48,yy-.25,.1),(.16,.25,.1),joint)
 shoulder=(sign*.32,-.015,2.15);elbow=(sign*.72,-.06,1.94);hand=(sign*.89,-.23,2.04)
 rod('Arm',[shoulder,elbow,hand],.075,shell);uv('Elbow',elbow,(.1,.1,.1),joint);uv('Hand',hand,(.13,.105,.14),tan)
 for d in [-1,0,1]:rod('Finger',[(hand[0]+sign*.04,hand[1]-.06,hand[2]+d*.04),(hand[0]+sign*.16,hand[1]-.08,hand[2]+d*.045)],.029,tan)
rod('Smile',[(-.2,-.554,2.77),(0,-.583,2.7),(.2,-.554,2.77)],.023,joint)
rod('Scarf collar',[(.26,0,2.43),(.19,-.24,2.4),(-.18,-.25,2.4),(-.27,.04,2.43),(.04,.2,2.43),(.26,0,2.43)],.095,orange)
mesh('Scarf tail',[(-.13,-.2,2.4),(.08,-.22,2.39),(.16,-.32,1.92),(-.03,-.33,2.02)],[(0,1,2,3)],orange)
rod('Satchel strap',[(-.26,-.24,2.28),(0,-.39,1.98),(.39,-.23,1.6)],.043,green)
uv('Satchel',(.47,-.01,1.48),(.28,.18,.32),green);uv('Satchel flap',(.47,-.15,1.59),(.26,.07,.17),green);uv('Clasp',(.47,-.218,1.51),(.04,.023,.05),gold)
# Turnaround stage.
bpy.ops.mesh.primitive_plane_add(size=200);floor=bpy.context.object;floor.name='Floor';floor.data.materials.append(groundmat)
def light(name,loc,power,size,color):
 bpy.ops.object.light_add(type='AREA',location=loc);o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size;o.data.color=color;o.rotation_euler=(Vector((0,0,2))-o.location).to_track_quat('-Z','Y').to_euler();return o
lights=[light('Soft key',(-4,-6,7),700,5,(1,.85,.7)),light('Cool fill',(4,-2,4),400,4,(.7,.84,1)),light('Rim',(2,4,6),900,3,(1,.8,.52))]
bpy.ops.object.camera_add();cam=bpy.context.object;cam.name='Camera';s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.05

def shot(name,loc,target=(0,0,2.05),res=(850,1000),ortho=5.05):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=ortho;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(out/(name+'.png'));bpy.ops.render.render(write_still=True)
for name,loc in [('front',(0,-9,3.15)),('three-quarter',(6,-9,3.3)),('side',(9,0,3.15)),('back',(0,9,3.15))]:shot(name,loc)
# Miniature environment made of meshes and curves.
groundmat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.11,.075,.038,1)
leafmats=[mat('Leaf '+str(i),c,.68) for i,c in enumerate([(.075,.22,.065),(.16,.33,.08),(.27,.38,.08)])];stemmat=mat('Stems',(.12,.25,.06),.75);pebble=mat('Pebbles',(.22,.19,.15),.9);mushroom=mat('Mushroom cap',(.64,.18,.075),.6);mushstem=mat('Mushroom stem',(.75,.62,.37),.8)
random.seed(12)

def leaf(name,base,tip,width,idx):
 base=Vector(base);tip=Vector(tip);delta=tip-base;side=delta.cross(Vector((0,0,1))).normalized()*width
 verts=[]
 for j in range(9):
  t=j/8;center=base+delta*t+Vector((0,0,math.sin(t*math.pi)*.55));w=math.sin(t*math.pi)*side
  verts += [center-w,center+Vector((0,0,.07)),center+w]
 faces=[]
 for j in range(8):
  for k in range(2):faces.append((j*3+k,(j+1)*3+k,(j+1)*3+k+1,j*3+k+1))
 o=mesh(name,verts,faces,leafmats[idx%3],environment)
 for q in o.data.polygons:q.use_smooth=True
 sol=o.modifiers.new('Leaf thickness','SOLIDIFY');sol.thickness=.025
 rod('Leaf vein',[base,base+delta*.5+Vector((0,0,.6)),tip],.025,stemmat,environment)
for i,(base,tip,w) in enumerate([((-4,3,0),(-2,2,6),1.2),((2,4,0),(4,3,6),1.45),((4,5,0),(1.4,3,5.5),1.35),((-3,6,0),(-4,5,4.8),1.1),((.8,7,0),(-.6,6,5.5),1.7)]):
 rod('Plant stem',[base,((base[0]+tip[0])/2,base[1],tip[2]*.65),tip],.07,stemmat,environment);leaf('Canopy leaf',tip,(tip[0]-2,tip[1]-1.5,tip[2]-.8),w,i)
for i in range(24):
 x=random.uniform(-5,5);y=random.uniform(-2,7)
 if abs(x)<1.2 and y<1.2:continue
 uv('Soil pebble',(x,y,.08),(random.uniform(.08,.24),.14,.1),pebble,environment)
for x,y,z in [(-2.3,1.5,.7),(2.4,3.2,1.1),(2.9,3.7,.8)]:
 rod('Mushroom stem',[(x,y,0),(x-.07,y,z)],.11,mushstem,environment);uv('Mushroom cap',(x-.07,y,z),(.62,.55,.22),mushroom,environment)
# Small leaf bridge and dewdrops.
leaf('Foreground fallen leaf',(-3,-.5,.12),(-1.5,1,.45),.65,1)
for x,y in [(-1.9,.1),(1.8,1.2),(2.2,-.2)]:uv('Dew',(x,y,.15),(.09,.09,.1),white,environment)
for o in lights:o.data.energy*=1.25
cam.data.type='PERSP';cam.data.lens=47;cam.data.dof.use_dof=True;cam.data.dof.focus_object=head;cam.data.dof.aperture_fstop=6.3
shot('garden-hero',(7,-10,5.3),(0,.7,2.1),(1440,900))
cam.data.lens=65
shot('close-up',(4,-8,4.3),(0,-.03,2.75),(1200,900))
# Three real scene layouts for a planning contact sheet.
cam.data.dof.use_dof=False;cam.data.lens=35
shot('wide-layout',(9,-13,6),(0,1,2),(960,540))
cam.data.lens=55
shot('medium-layout',(4,-8,3.4),(0,0,2),(960,540))
cam.data.lens=75
shot('close-layout',(2.7,-6.5,3.9),(0,-.1,2.9),(960,540))
bpy.ops.wm.save_as_mainfile(filepath=str(out/'zark_original_ant_demo.blend'))
print('ZARK_VISUAL_DEMO_DONE',out)
