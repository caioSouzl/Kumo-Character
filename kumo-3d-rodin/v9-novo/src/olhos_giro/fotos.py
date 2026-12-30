"""Fotos do olhar. blender -b <copia.blend> --python src/olhos_giro/fotos.py -- <pasta> <vista> <nome:x,y,brilho> ...   x, y = controle_olhar (1 = 11 graus; x positivo = direita do Kumo); brilho = quanto ele segue o olho (0 a 1)
  Num arquivo sem o olho novo, use "nome:0,0,0". Com "nome:x,y,brilho,acao,quadro", a cabeça e as pálpebras vêm da animação."""
import bpy, sys, os, math
from mathutils import Vector
D, VI, *Q = sys.argv[sys.argv.index('--') + 1:]; os.makedirs(D, exist_ok=True); r = bpy.data.objects['Kumo_Rig']; s = bpy.context.scene
if r.animation_data: r.animation_data.action = None
for b in r.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
for o in list(bpy.data.objects):
    if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
s.render.engine = 'CYCLES'; s.cycles.samples = int(os.environ.get('AMOSTRAS', 12)); s.cycles.use_denoising = False; s.cycles.max_bounces = 2; s.view_settings.view_transform = 'Standard'; s.render.resolution_x = 520; s.render.resolution_y = 440; s.render.film_transparent = True
w = s.world or bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
L = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); L.data.energy = 1.6; L.data.angle = .3; L.rotation_euler = (math.radians(50), 0, math.radians(25)); s.collection.objects.link(L)
cd = bpy.data.cameras.new('c'); c = bpy.data.objects.new('c', cd); s.collection.objects.link(c); s.camera = c; cd.type = 'ORTHO'; cd.ortho_scale = .98 * float(os.environ.get("ZOOM", 1)); a = math.radians(float(VI)); d = Vector((math.sin(a), -math.cos(a), .04)).normalized(); c.location = Vector(eval(os.environ.get("ALVO", "(-.1, -.1, 1.47)"))) + d * 4; c.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
sys.path.insert(0, 'src/agachar/animar'); from luz import fabrica; jogo = fabrica(bpy.data.objects['Kumo'], r)                              # luz da pálpebra como no jogo
for q in Q:
    for b in r.pose.bones: b.rotation_quaternion = (1, 0, 0, 0); b.location = (0, 0, 0); b.scale = (1, 1, 1)
    n, v = q.split(':'); v = v.split(','); x, y, f = map(float, v[:3])
    if len(v) > 3: a = bpy.data.actions[v[3]]; r.animation_data_create(); r.animation_data.action = a; r.animation_data.action_slot = a.slots[0]; s.frame_set(int(v[4])); M = {b.name: b.matrix_basis.copy() for b in r.pose.bones}; r.animation_data.action = None; [setattr(r.pose.bones[k], 'matrix_basis', m) for k, m in M.items()]
    r.pose.bones['controle_olhar'].location = (x, y, 0)
    for sd in 'LR':
        if 'brilho.' + sd in r.pose.bones: r.pose.bones['brilho.' + sd].constraints[0].influence = f
    bpy.context.view_layer.update(); jogo(); s.render.filepath = f'{D}/{n}.png'; bpy.ops.render.render(write_still=True)
print('FOTOS_OK', len(Q))
