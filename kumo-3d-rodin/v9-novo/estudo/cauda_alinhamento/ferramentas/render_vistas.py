"""Renderiza vistas ortográficas (superior sem a cabeça, frontal, lateral esquerda, costas) e uma perspectiva, na pose de repouso.
  blender -b modelo.blend --python render_vistas.py -- pasta_saida prefixo [wire]
Cycles CPU (Workbench pede EGL). 'wire' liga o aramado por cima."""
import bpy, sys, os, math
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; OUT, PRE = a[0], a[1]; WIRE = len(a) > 2 and a[2] == 'wire'
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; rig = bpy.data.objects['Kumo_Rig']
rig.data.pose_position = 'POSE'; rig.animation_data_create(); rig.animation_data.action = None
for pb in rig.pose.bones:
    pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False
sun = bpy.data.objects.new('sol', bpy.data.lights.new('sol', 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 2.2; sun.rotation_euler = (math.radians(50), 0, math.radians(35))
sc.render.film_transparent = False
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.9; sc.world = w
sc.render.resolution_x = 900; sc.render.resolution_y = 900; sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
if WIRE:
    for o in bpy.data.objects:
        if o.type == 'MESH': o.show_wire = True; o.show_all_edges = True
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
def olhar(pos, alvo):
    d = Vector(alvo) - Vector(pos); cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); cam.location = pos
ZOOM = os.environ.get('ZOOM') == '1'
VISTAS = {
    'superior': dict(pos=(-0.10, 0.25, 3.0), alvo=(-0.10, 0.25, 0.0), esc=1.35, clip=2.05, up=(0, 1, 0)),   # corta z>0.95
    'frontal': dict(pos=(0.0, -3.0, 0.6), alvo=(0.0, 0.0, 0.6), esc=1.35),
    'lateral': dict(pos=(3.0, 0.1, 0.6), alvo=(0.0, 0.1, 0.6), esc=1.35),
    'costas': dict(pos=(0.0, 3.0, 0.6), alvo=(0.0, 0.0, 0.6), esc=1.35),
}
if ZOOM:   # zoom na raiz da cauda
    c = (-0.05, 0.25, 0.5)
    VISTAS = {'superior': dict(pos=(c[0], c[1], 3.0), alvo=(c[0], c[1], 0.0), esc=0.6, clip=2.35),   # corta z>0.65
              'lateral': dict(pos=(3.0, c[1], c[2]), alvo=c, esc=0.6), 'costas': dict(pos=(c[0], 3.0, c[2]), alvo=c, esc=0.6),
              'frontal': dict(pos=(c[0], -3.0, c[2]), alvo=c, esc=0.6)}
for nome, v in VISTAS.items():
    cam.data.type = 'ORTHO'; cam.data.ortho_scale = v['esc']; cam.data.clip_start = v.get('clip', 0.1); cam.data.clip_end = 20
    olhar(v['pos'], v['alvo'])
    if nome == 'superior':   # cabeça do Kumo para cima na imagem (frente = -y): câmera com "cima" = -y
        d = Vector((0, 0, -1)); cam.rotation_euler = (0, 0, math.pi)  # olhando para baixo, cima da imagem = -y
        cam.rotation_euler = (0, 0, math.pi)
    sc.render.filepath = os.path.join(OUT, f'{PRE}_{nome}.png'); bpy.ops.render.render(write_still=True)
# perspectiva por trás, à esquerda
cam.data.type = 'PERSP'; cam.data.lens = 40; cam.data.clip_start = 0.1
olhar((0.6, 0.9, 0.7), (-0.05, 0.25, 0.45)) if ZOOM else olhar((0.95, 1.35, 0.95), (-0.02, 0.2, 0.5))
sc.render.filepath = os.path.join(OUT, f'{PRE}_perspectiva.png'); bpy.ops.render.render(write_still=True)
print('RENDER_OK')
