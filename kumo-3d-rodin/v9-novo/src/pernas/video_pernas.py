"""Quadros para os vídeos de antes e depois (Workbench, câmera parada). Só leitura.
blender -b <arquivo.blend> --python src/pernas/video_pernas.py -- <pasta> <rotulo> <Acao> ..."""
import bpy, sys, os
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; F, R, AC = a[0], a[1], a[2:]; rig = bpy.data.objects['Kumo_Rig']; ob = bpy.data.objects['Kumo']; sc = bpy.context.scene; rig.animation_data_create()
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.show_cavity = True; sh.show_shadows = False; sh.color_type = 'SINGLE'; sh.single_color = (.52, .47, .43)
sc.render.resolution_x, sc.render.resolution_y = 480, 480; sc.view_settings.view_transform = 'Standard'; sc.display.render_aa = '5'; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
cams = {}
for n, d, al, s in (('E', (1, -.25, .05), (-.07, .13, .72), 1.95), ('T', (.8, 1, .15), (-.02, .13, .42), 1.0)):
    c = bpy.data.objects.new(n, bpy.data.cameras.new(n)); sc.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.ortho_scale = s; d = Vector(d).normalized(); c.location = Vector(al) + d * 4; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cams[n] = c
d = Vector((-1, -.25, .05)).normalized(); c = bpy.data.objects.new('D', bpy.data.cameras.new('D')); sc.collection.objects.link(c); c.data.type = 'ORTHO'; c.data.ortho_scale = 1.95; c.location = Vector((-.07, .13, .72)) + d * 4; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); cams['D'] = c
for n in AC:
    rig.animation_data.action = None
    for p in rig.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    ac = bpy.data.actions[n]; rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]
    for i, q in enumerate(range(int(ac.frame_range[0]), int(ac.frame_range[1]) + 1)):
        sc.frame_set(q)
        for v, c in cams.items(): sc.camera = c; sc.render.filepath = f'{F}/{R}_{n}_{v}_{i:03d}.jpg'; bpy.ops.render.render(write_still=True)
print('VIDEO_OK')
