"""Teste de post: só a mão (sem o braço) posicionada na frente do rosto do Kumo.
A mão é uma cópia do Kumo com uma máscara que deixa só os pontos da mão direita, com o próprio esqueleto, e pode ser
movida, girada e ampliada à vontade. O corpo continua em repouso.

  blender --background kumo_v8_movimento.blend --python posts_mao.py -- <pasta de saída>"""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
OUT = sys.argv[sys.argv.index('--') + 1]; os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene
img = bpy.data.images.get('kumo_quad_diffuse')
if img: img.filepath = '/home/user/Kumo-Character/kumo-3d-rodin/textures/kumo_quad_diffuse.png'; img.reload()
rig = bpy.data.objects['Kumo_Rig']; body = bpy.data.objects['Kumo']
if rig.animation_data: rig.animation_data.action = None
for n in ('Kumo_Contorno',):
    if n in bpy.data.objects: bpy.data.objects[n].hide_render = True
for p in rig.pose.bones: p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)

# ---- a mão: cópia do corpo + esqueleto próprio + máscara
rig2 = rig.copy(); rig2.data = rig.data.copy(); rig2.name = 'Rig_Mao'; sc.collection.objects.link(rig2)
mao = body.copy(); mao.data = body.data.copy(); mao.name = 'Mao_Post'; sc.collection.objects.link(mao)
mao.modifiers['Armature'].object = rig2; mao.parent = rig2; mao.matrix_parent_inverse = Matrix.Identity(4)   # a malha acompanha o esqueleto da mão
if mao.data.shape_keys: mao.shape_key_clear()     # sem correções de ombro/mão fechada: só a mão, posada à mão
gr = mao.vertex_groups.new(name='mao_post')
nomes = {g.index: g.name for g in mao.vertex_groups}
alvo = [g.name for g in mao.vertex_groups if g.name.endswith('.R') and any(k in g.name for k in ('dedo', 'polegar', 'metacarpo', 'hand', 'forearm'))]   # mão + antebraço (o antebraço sai do quadro por baixo)
vi = []
for v in mao.data.vertices:
    w = sum(g.weight for g in v.groups if nomes[g.group] in alvo)
    if w > 0.5: vi.append((v.index, w))
for i, w in vi: gr.add([i], 1.0, 'REPLACE')
m = mao.modifiers.new('SoMao', 'MASK'); m.vertex_group = 'mao_post'; m.mode = 'VERTEX_GROUP'; m.threshold = 0.5
bpy.context.view_layer.objects.active = mao
bpy.ops.object.modifier_move_to_index(modifier='SoMao', index=0)
sub = mao.modifiers.new('Suave', 'SUBSURF'); sub.levels = 1; sub.render_levels = 2; sub.uv_smooth = 'PRESERVE_BOUNDARIES'
bpy.ops.object.modifier_move_to_index(modifier='Suave', index=2)   # depois do esqueleto: a malha da mão fica mais fina e a borda da cor da palma, mais lisa
# o contorno (casca marrom) só existe na renderização; a máscara do contorno continua valendo
pb2 = rig2.pose.bones; B2 = rig2.data.bones

def zera2():
    for p in pb2: p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
def curva(nome, g): pb2[nome].rotation_quaternion = Quaternion((1, 0, 0), math.radians(g))
def dedos(d1, d2, d3, pol, abre=0):
    for k, g in ((1, d1), (2, d2), (3, d3)):
        for j in (1, 2): curva(f'dedo{k}_{j}.R', g)
    curva('polegar_1.R', pol); curva('polegar_2.R', pol)
    for k in (1, 3):   # abre os dedos de fora
        s = 1 if k == 1 else -1
        pb2[f'dedo{k}_1.R'].rotation_quaternion = pb2[f'dedo{k}_1.R'].rotation_quaternion @ Quaternion((0, 0, 1), math.radians(abre * s))

def lado_fecha(nome):
    b = B2[nome]; M = b.matrix_local.to_3x3(); Rx = M @ Matrix.Rotation(math.radians(30), 3, 'X') @ M.inverted()
    mov = (b.head_local + Rx @ (b.tail_local - b.head_local)) - b.tail_local; return mov.normalized()
Q = sum((lado_fecha(n) for n in ('dedo1_1.R', 'dedo2_1.R', 'dedo3_1.R', 'dedo1_2.R', 'dedo2_2.R', 'dedo3_2.R')), Vector()).normalized()   # palma (repouso)
Q_loc = B2['hand.R'].matrix_local.to_3x3().inverted() @ Q

def vetores():
    bpy.context.view_layer.update()
    M3 = pb2['hand.R'].matrix.to_3x3()
    pal = (rig2.matrix_world.to_3x3() @ M3 @ Q_loc).normalized()
    ponta = (rig2.matrix_world @ pb2['dedo2_2.R'].tail) - (rig2.matrix_world @ pb2['hand.R'].head)
    return ponta.normalized(), pal

def posiciona(destino, escala, rolar=0.0, palma_para=Vector((0, -1, 0))):
    rig2.matrix_world = Matrix.Identity(4); bpy.context.view_layer.update()
    f, p = vetores()
    p2 = (p - f * p.dot(f)).normalized(); S = Matrix((f, p2, f.cross(p2))).transposed()
    pt = (palma_para - Vector((0, 0, 1)) * palma_para.dot(Vector((0, 0, 1)))).normalized(); T = Matrix((Vector((0, 0, 1)), pt, Vector((0, 0, 1)).cross(pt))).transposed()
    R = (T @ S.transposed()).to_4x4(); R = Matrix.Rotation(math.radians(rolar), 4, 'Y') @ R if rolar else R
    dg = bpy.context.evaluated_depsgraph_get(); e = mao.evaluated_get(dg); me = e.to_mesh()
    pts = [mao.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear()
    c = (rig2.matrix_world @ pb2['hand.R'].head + rig2.matrix_world @ pb2['dedo2_2.R'].tail) / 2   # centro da mão (punho a ponta do dedo)
    rig2.matrix_world = Matrix.Translation(destino) @ Matrix.Scale(escala, 4) @ R @ Matrix.Translation(-c)
    bpy.context.view_layer.update()

# ---- câmera e render
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = False
sc.render.film_transparent = True; sc.render.resolution_x = 1080; sc.render.resolution_y = 1350
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); cam.data.type = 'ORTHO'
def camera(alvo, escala):
    cam.data.ortho_scale = escala; d = Vector((0, -1, 0)); cam.location = Vector(alvo) + d * 6; cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); sc.camera = cam
CABECA = Vector((0.0, -0.3, 1.32)); ESC = 1.75
POSTS = {
    'a_palma_aberta':   dict(dedos=(-30, -30, -30, -25, 12), destino=Vector((-0.28, -0.9, 1.22)), escala=2.0, rolar=-10, cam=(CABECA, ESC)),
    'b_dedo_ao_lado':   dict(dedos=(80, -20, 80, 60, 0),     destino=Vector((-0.48, -0.9, 1.10)), escala=1.9, rolar=10,  cam=(CABECA, ESC)),
    'c_punho_perto':    dict(dedos=(85, 85, 85, 70, 0),      destino=Vector((-0.45, -0.9, 0.98)), escala=2.0, rolar=-8,  cam=(CABECA, ESC)),
}
for nome, d in POSTS.items():
    zera2(); dedos(*d['dedos'][:4], abre=d['dedos'][4]); posiciona(d['destino'], d['escala'], d['rolar'])
    camera(*d['cam']); sc.render.filepath = f'{OUT}/{nome}.png'; bpy.ops.render.render(write_still=True)
print('POSTS ok')
