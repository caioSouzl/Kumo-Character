"""Post animado (splash art em loop): o Kumo acenando, com respiração, cauda balançando e uma piscada.
48 quadros a 24 qps (2 s), em loop perfeito. Renderiza PNGs com fundo transparente e grava, para cada quadro,
onde a mão aparece na imagem (para os efeitos 2D desenhados por cima).

  blender --background kumo_v8_movimento.blend --python posts_loop.py -- <pasta> [amostras]"""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix, Quaternion
from bpy_extras.object_utils import world_to_camera_view
A = sys.argv[sys.argv.index('--') + 1:]; OUT = A[0]; AMOSTRAS = int(A[1]) if len(A) > 1 else 12
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
img = bpy.data.images.get('kumo_quad_diffuse')
if img: img.filepath = '/home/user/Kumo-Character/kumo-3d-rodin/textures/kumo_quad_diffuse.png'; img.reload()
if 'Kumo_Contorno' in bpy.data.objects: bpy.data.objects['Kumo_Contorno'].hide_render = True
rig = bpy.data.objects['Kumo_Rig']; pb = rig.pose.bones; B = rig.data.bones
if rig.animation_data: rig.animation_data.action = None
N = 48
for p_ in pb:          # pose feita à mão para o post: os limites das juntas ficam de fora
    for c in p_.constraints:
        if c.type == 'LIMIT_ROTATION': c.mute = True
def R3(n): return B[n].matrix_local.to_3x3()
def rot_mundo(n, giros):
    M = Matrix.Identity(3)
    for e, g in giros: M = Matrix.Rotation(math.radians(g), 3, e) @ M
    return (R3(n).inverted() @ M @ R3(n)).to_quaternion()
FRENTE = Vector((0, -1, 0)); X = Vector((1, 0, 0)); Z = Vector((0, 0, 1))
CAUDA = sorted(n.name for n in pb if n.name.startswith('tail_'))
def zera():
    for p in pb:
        p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0)
        if not p.name.startswith(('controle_', 'lingua_controle')): p.location = (0, 0, 0)
def pose(f):
    zera(); t = 2 * math.pi * f / N; s = math.sin(t)
    pb['spine'].rotation_quaternion = rot_mundo('spine', [(X, 1.5 * math.sin(t))])          # respira
    pb['chest'].rotation_quaternion = rot_mundo('chest', [(X, 1.5 * math.sin(t - 0.6))])
    pb['shoulder.R'].rotation_quaternion = rot_mundo('shoulder.R', [(FRENTE, -20)])          # ombro acompanha (ombro automático)
    pb['upper_arm.R'].rotation_quaternion = rot_mundo('upper_arm.R', [(FRENTE, -42), (X, -6)])
    pb['forearm.R'].rotation_quaternion = rot_mundo('forearm.R', [(FRENTE, -42 + 22 * math.sin(2 * t))])   # antebraço em pé, vaivém   # aceno: 2 vaivéns por loop
    pb['hand.R'].rotation_quaternion = rot_mundo('hand.R', [(FRENTE, 10 * math.sin(2 * t - 0.8))]) @ Quaternion((0, 1, 0), math.radians(float(os.environ.get('TORCE', '90'))))   # mão torcida: a palma olha a câmera
    for k in (1, 2, 3):
        for j in (1, 2): pb[f'dedo{k}_{j}.R'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(-35))
    pb['polegar_1.R'].rotation_quaternion = Quaternion((1, 0, 0), math.radians(-20))
    pb['upper_arm.L'].rotation_quaternion = rot_mundo('upper_arm.L', [(FRENTE, -6), (X, 4 * s)])
    pb['neck'].rotation_quaternion = rot_mundo('neck', [(FRENTE, -4 + 2 * math.sin(2 * t - 1.0))])
    pb['head'].rotation_quaternion = rot_mundo('head', [(FRENTE, -6 + 3 * math.sin(2 * t - 1.4)), (X, -4)])
    for i, n in enumerate(CAUDA):                                                            # cauda em onda
        pb[n].rotation_quaternion = Quaternion((0, 0, 1), math.radians(2.2 * math.sin(t - i * 0.22)))
    # piscada: 2 quadros fechando, 1 fechado, 3 abrindo (regra do Kumo)
    cur = {30: 0.5, 31: 1.0, 32: 1.0, 33: 0.66, 34: 0.33, 35: 0.0}.get(f, 0.0)
    pb['controle_olhos'].location = (cur, cur, 0); pb['controle_olhar'].location = (0.15, 0.1, 0)
    bpy.context.view_layer.update()
rig['ik_pernas'] = 1.0 if 'ik_pernas' in rig.keys() else 0

sc.render.engine = 'CYCLES'; sc.cycles.samples = AMOSTRAS; sc.cycles.use_denoising = False
sc.render.film_transparent = True; sc.render.resolution_x = 1080; sc.render.resolution_y = 1350
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.type = 'ORTHO'
cam.data.ortho_scale = 2.35; d = Vector((-0.45, -0.89, 0.10)).normalized(); alvo = Vector((-0.05, 0.05, 1.10))
cam.location = alvo + d * 6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
pontos = {}
for f in [int(x) for x in os.environ.get('QUADROS','').split(',') if x] or range(N):
    pose(f)
    mao = rig.matrix_world @ pb['hand.R'].tail; v = world_to_camera_view(sc, cam, mao)
    pontos[f] = [round(v.x, 4), round(1 - v.y, 4)]
    sc.render.filepath = f'{OUT}/q_{f:03d}.png'; bpy.ops.render.render(write_still=True)
json.dump(pontos, open(f'{OUT}/mao.json', 'w'))
print('LOOP ok', N)
