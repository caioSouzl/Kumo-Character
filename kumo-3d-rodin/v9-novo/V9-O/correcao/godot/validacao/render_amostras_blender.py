"""Repete no Blender as imagens do render_amostras_godot.gd (pose final de cada osso, constraints desligadas).
Rode numa CÓPIA do e1e5: blender -b <copia.blend> --python render_amostras_blender.py -- <amostras.json> <ossos.json> <cameras.json> <pasta>"""
import bpy, sys, json, math
from mathutils import Matrix, Quaternion, Vector
a = sys.argv[sys.argv.index('--') + 1:]
A = json.load(open(a[0]))['amostras']; nomes = json.load(open(a[1])); C = json.load(open(a[2])); pasta = a[3]
g2b = lambda v: Vector((v[0], -v[2], v[1]))
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']
if rig.animation_data:
    rig.animation_data.action = None
    for fc in rig.animation_data.drivers: fc.mute = True
for pb in rig.pose.bones:
    for c in pb.constraints: c.mute = True
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
sc.render.resolution_x, sc.render.resolution_y = 1000, 800
w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (0.82, 0.84, 0.88, 1); bg.inputs[1].default_value = 0.6
sol = bpy.data.objects.new('sol_val', bpy.data.lights.new('sol_val', 'SUN')); sc.collection.objects.link(sol)
sol.rotation_euler = (math.radians(40), 0, math.radians(30))
cd = bpy.data.cameras.new('cam_val'); cd.sensor_fit = 'VERTICAL'; cam = bpy.data.objects.new('cam_val', cd); sc.collection.objects.link(cam); sc.camera = cam
pbs = [rig.pose.bones[n] for n in nomes]
for k, v in C.items():
    if 'origem' not in v: continue
    for pb, o in zip(pbs, A[v['amostra']]['ossos']):
        pb.matrix_basis = Matrix.LocRotScale(Vector(o[4:7]), Quaternion((o[3], o[0], o[1], o[2])), Vector(o[7:10]))
    bpy.context.view_layer.update()
    o, t = g2b(v['origem']), g2b(v['alvo']); cam.location = o
    cam.rotation_euler = (t - o).to_track_quat('-Z', 'Y').to_euler(); cd.angle = math.radians(v['fov'])
    sc.render.filepath = f'{pasta}/{k}_blender.png'; bpy.ops.render.render(write_still=True)
print('RENDER_BLENDER_OK')
