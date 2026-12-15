"""Folha de conferência: quadros de cada ação, vista de 3/4 pela frente, de frente reta e de lado (ou outras: FOLHA_VISTAS=lado,costas,cima).
  blender -b modelo.blend --python folha.py -- <pasta> <acao1,acao2,...> [quadros por ação]"""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; OUT = a[0]; ACOES = a[1].split(','); N = int(a[2]) if len(a) > 2 else 6
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']; rig.animation_data_create()
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 10; sc.cycles.use_denoising = False
sc.render.resolution_x = 360; sc.render.resolution_y = 480; sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9; sc.world = w
sun = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.2; sun.rotation_euler = (math.radians(50), 0, math.radians(-30))
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 3.0
VISTAS = {'frente': ((-1.9, -3.0, 1.3), (-0.08, 0.0, 1.05)), 'reto': ((-0.08, -4.0, 1.1), (-0.08, 0.0, 1.05)), 'lado': ((3.2, 0.3, 1.2), (-0.08, 0.2, 1.05)),
          'costas': ((2.4, 3.4, 2.3), (-0.08, 0.3, 0.8)), 'cima': ((-0.08, 0.6, 5.0), (-0.08, 0.35, 0.5))}
VISTAS = {k: VISTAS[k] for k in os.environ.get('FOLHA_VISTAS', 'frente,reto,lado').split(',')}   # escolha: FOLHA_VISTAS=lado,costas
for nome in ACOES:
    ac = bpy.data.actions[nome]; rig.animation_data.action = ac
    f0, f1 = int(ac.frame_range[0]), int(ac.frame_range[1])
    qs = sorted({round(f0 + (f1 - f0) * k / (N - 1)) for k in range(N)})
    for v, (pos, alvo) in VISTAS.items():
        cam.location = pos; cam.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat('-Z', 'Y').to_euler()
        for f in qs:
            sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f'{nome}_{v}_{f:03d}.png'); bpy.ops.render.render(write_still=True)
print('FOLHA_OK')
