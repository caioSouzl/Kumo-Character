"""Quadros dos vídeos: braços em cor, frente e lado (Workbench). Só leitura, não salva o .blend.
blender -b <arquivo.blend> --python src/giro_bracos/video_bracos.py -- <pasta> <rotulo> <cores.npy> <Acao> ..."""
import bpy, sys, numpy as np
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; F, R, COR, AC = a[0], a[1], np.load(a[2]), a[3:]; rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; sc = bpy.context.scene; rig.animation_data_create()
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
at = ob.data.color_attributes.new('partes', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.c_[COR[:, :3], np.ones(len(COR))].astype(np.float32).ravel()); ob.data.color_attributes.active_color = at
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_shadows = False; sh.color_type = 'VERTEX'
sc.render.resolution_x = sc.render.resolution_y = 400; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = '5'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92; cams = {}
for n, d in (('F', (0, -1, .03)), ('D', (-.75, -.7, .05))):
    c = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.ortho_scale = 2.0; d = Vector(d).normalized(); c.location = Vector((0, .05, .92)) + d * 5; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cams[n] = c
for n in AC:
    rig.animation_data.action = None
    for p in rig.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    ac = bpy.data.actions[n]; rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
    for i, q in enumerate(range(int(ac.frame_range[0]), int(ac.frame_range[1]) + 1)):
        sc.frame_set(q)
        for v, c in cams.items():
            sc.camera = c; sc.render.filepath = f'{F}/{R}_{n}_{v}_{i:03d}.jpg'; bpy.ops.render.render(write_still=True)
print('VIDEO_OK')
