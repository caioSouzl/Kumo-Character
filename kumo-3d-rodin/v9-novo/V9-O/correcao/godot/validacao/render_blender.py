"""Repete no Blender as câmeras do render_godot.gd, para comparar lado a lado. Rode numa CÓPIA do e1e5.
blender -b <copia.blend> --python render_blender.py -- <cameras.json> <pasta>"""
import bpy, sys, json, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; C = json.load(open(a[0])); pasta = a[1]
g2b = lambda v: Vector((v[0], -v[2], v[1]))           # Godot (Y para cima) -> Blender (Z para cima)
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False   # EEVEE pede EGL
sc.render.resolution_x, sc.render.resolution_y = 1000, 800; sc.render.film_transparent = False
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.82, 0.84, 0.88, 1); bg.inputs[1].default_value = 0.6
sol = bpy.data.objects.new('sol_val', bpy.data.lights.new('sol_val', 'SUN')); sc.collection.objects.link(sol)
sol.rotation_euler = (math.radians(40), 0, math.radians(30))
cd = bpy.data.cameras.new('cam_val'); cd.sensor_fit = 'VERTICAL'; cam = bpy.data.objects.new('cam_val', cd); sc.collection.objects.link(cam); sc.camera = cam
for k, v in C.items():
    if 'origem' not in v: continue
    nome, quadro, vista = k.rsplit('_', 2) if not k.endswith('tres_quartos') else (k[:-len('_tres_quartos')].rsplit('_', 1) + ['tres_quartos'])
    ac = bpy.data.actions[nome]
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    rig.animation_data_create(); rig.animation_data.action = ac
    if hasattr(rig.animation_data, 'action_slot') and ac.slots: rig.animation_data.action_slot = ac.slots[0]
    sc.frame_set(int(ac.frame_range[0]) + int(quadro))
    o, t = g2b(v['origem']), g2b(v['alvo']); cam.location = o
    cam.rotation_euler = (t - o).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(v['fov'])
    sc.render.filepath = f'{pasta}/{k}_blender.png'; bpy.ops.render.render(write_still=True)
print('RENDER_BLENDER_OK')
