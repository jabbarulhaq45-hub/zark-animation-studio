"""Disposable engineering fixture, not approved film art or a character-quality sample."""
import argparse
from pathlib import Path
import sys
import bpy
from mathutils import Vector

p = argparse.ArgumentParser()
p.add_argument('--output', required=True)
args = p.parse_args(sys.argv[sys.argv.index('--') + 1:])
out = Path(args.output).resolve()
if out.exists():
    raise RuntimeError('Use a new rehearsal folder; no overwrites')
out.mkdir(parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 4
scene.cycles.use_denoising = False
scene.render.resolution_x, scene.render.resolution_y = 320, 180
scene.render.resolution_percentage = 100
scene.render.fps = 24
scene.frame_start, scene.frame_end = 1, 12
scene.render.image_settings.file_format = 'PNG'
scene.render.filepath = str(out / 'frame_')
scene.world = bpy.data.worlds.new('FixtureWorld')
scene.world.use_nodes = True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value = (.12, .16, .24, 1)
bpy.ops.mesh.primitive_cube_add(location=(0, 0, 1))
cube = bpy.context.object
cube.name = 'TechnicalFixture_NotFilmCharacter'
material = bpy.data.materials.new('FixedFixtureBlue')
material.diffuse_color = (.06, .35, .8, 1)
cube.data.materials.append(material)
bpy.ops.object.armature_add(location=(0, 0, 0))
rig = bpy.context.object
rig.name = 'FixtureRig'
group = cube.vertex_groups.new(name='Bone')
group.add(list(range(len(cube.data.vertices))), 1.0, 'REPLACE')
mod = cube.modifiers.new('FixtureDeformation', 'ARMATURE')
mod.object = rig
bone = rig.pose.bones['Bone']
bone.rotation_mode = 'XYZ'
for frame, angle in [(1, -.35), (12, .35)]:
    bone.rotation_euler.z = angle
    bone.keyframe_insert('rotation_euler', frame=frame)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, -.05))
bpy.ops.object.light_add(type='AREA', location=(2, -3, 6))
bpy.context.object.data.energy = 800
bpy.context.object.data.shape = 'DISK'
bpy.context.object.data.size = 5
bpy.ops.object.camera_add(location=(5, -7, 4))
camera = bpy.context.object
camera.rotation_euler = (Vector((0, 0, .8)) - camera.location).to_track_quat('-Z', 'Y').to_euler()
camera.data.lens = 45
camera.data.dof.use_dof = True
camera.data.dof.focus_object = cube
camera.data.dof.aperture_fstop = 4
scene.camera = camera
project = str(out / 'technical_fixture.blend')
bpy.ops.wm.save_as_mainfile(filepath=project)
bpy.ops.wm.open_mainfile(filepath=project)
bpy.ops.render.render(animation=True)
assert len(list(out.glob('frame_*.png'))) == 12
print('REHEARSAL_OK: saved, reloaded, rigged, keyframed and rendered 12 technical frames')
