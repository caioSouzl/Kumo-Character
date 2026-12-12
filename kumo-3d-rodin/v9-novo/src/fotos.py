"""Fotos ortográficas do v9 (frente, 3/4, lado, costas) com luz simples. Opcional: pose por ação/quadro.
  blender -b x.blend --python fotos.py -- <prefixo_saida> [acao quadro] [--vistas f,q,l,c]
"""
import bpy, sys, math
a = sys.argv[sys.argv.index('--') + 1:]
OUT = a[0]; sc = bpy.context.scene
vist = 'f,q,l,c'
if '--vistas' in a: vist = a[a.index('--vistas') + 1]; a = a[:a.index('--vistas')]
rig = bpy.data.objects.get('Kumo_Rig')
if len(a) >= 3 and rig:
    rig.animation_data_create(); rig.animation_data.action = bpy.data.actions[a[1]]; sc.frame_set(int(a[2]))
for o in bpy.data.objects:
    if o.type == 'LIGHT' or o.type == 'CAMERA': bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.device = 'CPU'
sc.render.resolution_x = 600; sc.render.resolution_y = 700; sc.render.film_transparent = False
w = bpy.data.worlds.get('W') or bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.9, 0.9, 0.9, 1); w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8
for e, rot in [(3.0, (0.7, 0, 0.5)), (1.2, (1.1, 0, -2.4))]:
    L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = e; L.rotation_euler = rot; sc.collection.objects.link(L)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 2.3
V = {'f': 0, 'q': -40, 'l': -90, 'c': 180, 'o': 90}
ims = []
for k in vist.split(','):
    r = math.radians(V[k]); cam.location = (5 * math.sin(r), -5 * math.cos(r), 0.98); cam.rotation_euler = (math.radians(90), 0, r)
    sc.render.filepath = f'{OUT}_{k}.png'; bpy.ops.render.render(write_still=True); ims.append(sc.render.filepath)
print('FOTOS', ' '.join(ims))
