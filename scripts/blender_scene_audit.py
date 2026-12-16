"""Read current Blender scene without saving or modifying it."""
import argparse
import json
from pathlib import Path
import sys
import bpy

parser = argparse.ArgumentParser()
parser.add_argument('--output', required=True)
args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
output = Path(args.output).resolve()
if output.exists():
    raise RuntimeError('Audit output already exists; choose a new versioned path.')
if str(output) == bpy.data.filepath:
    raise RuntimeError('Audit output must not replace the source file.')
scenes = []
for scene in bpy.data.scenes:
    camera = scene.camera
    rate = scene.render.fps / scene.render.fps_base
    scenes.append({
        'name': scene.name, 'engine': scene.render.engine,
        'fps': rate, 'frame_start': scene.frame_start, 'frame_end': scene.frame_end,
        'duration_seconds': max(0, scene.frame_end - scene.frame_start + 1) / rate,
        'resolution': [scene.render.resolution_x, scene.render.resolution_y],
        'resolution_percentage': scene.render.resolution_percentage,
        'camera': None if camera is None else {
            'name': camera.name, 'lens_mm': camera.data.lens,
            'depth_of_field': camera.data.dof.use_dof,
            'focus_object': camera.data.dof.focus_object.name if camera.data.dof.focus_object else None,
            'focus_distance': camera.data.dof.focus_distance,
            'f_stop': camera.data.dof.aperture_fstop,
        },
        'objects': len(scene.objects),
        'rigs': [o.name for o in scene.objects if o.type == 'ARMATURE'],
        'grease_pencil_objects': [o.name for o in scene.objects if o.type in {'GPENCIL', 'GREASEPENCIL'}],
        'view_transform': scene.view_settings.view_transform,
    })
result = {'blender_version': bpy.app.version_string, 'source_file': bpy.data.filepath or None,
          'read_only_audit': True, 'scenes': scenes,
          'limits': 'Settings inventory only; no visual, rig, motion or synchronization approval.'}
output.parent.mkdir(parents=True, exist_ok=True)
with output.open('x', encoding='utf-8') as f:
    json.dump(result, f, indent=2)
    f.write('\n')
print('Audit written:', str(output))
