"""As mesmas fotos de foto_godot.gd, no Blender. Rode numa CÓPIA: blender -b <copia.blend> --python foto_blender.py -- <pasta> <Acao:quadro:t0,...>"""
import bpy, sys, math; from mathutils import Vector
P, L = sys.argv[sys.argv.index('--') + 1:]; sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1; sc.render.resolution_x, sc.render.resolution_y = 600, 640; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 4; sc.render.use_persistent_data = True
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.60, .65, .74, 1); bg.inputs[1].default_value = .9
s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3; sc.collection.objects.link(s); s.rotation_euler = (math.radians(50), 0, math.radians(30))
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.data.type = 'ORTHO'; c.data.sensor_fit = 'VERTICAL'; c.data.ortho_scale = 2.5; d = Vector((.6, -.8, .1)).normalized(); c.location = Vector((0, 0, 1.08)) + d * 6; c.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
for x in L.split(','):
    n, q, _ = x.split(':'); rig.animation_data.action = None
    for p in rig.pose.bones: p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0); p.scale = (1, 1, 1)
    ac = bpy.data.actions[n]; rig.animation_data.action = ac; rig.animation_data.action_slot = ac.slots[0]; sc.frame_set(int(ac.frame_range[0]) + int(q)); sc.render.filepath = f'{P}/{n}_{q}_blender.png'; bpy.ops.render.render(write_still=True)
print('FOTO_OK')
