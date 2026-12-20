"""Fotos da passagem pescoço → peito para comparar o e1e5 com a cópia experimental hc (só leitura; não salva o .blend).
blender -b <arquivo.blend> --python src/fotos_pescoco_hc.py -- <pasta_saida> <rotulo> [pose1,pose2,...]
Poses (as mesmas nos dois arquivos):
  repouso; pescoço girando 16° e 24° (constraints desligadas = livre); pescoço girando 24° e inclinando 24° de lado
  com o estabilizador da cabeça ligado; trote no quadro de maior giro do pescoço e no quadro com mais diferença entre
  os dois; braços erguidos de lado a 150° (constraints desligadas); aceno no quadro com o braço mais alto (rig como está).
Vistas: frente, lado direito do Kumo e trás, um pouco de baixo (a cabeça cobre o pescoço), só da região do pescoço, em argila (sem textura, para ver a forma).
Também grava mapas de esticamento (vermelho estica, azul encolhe) e medidas da forma:
  giro     em faixas de altura de 2 cm, quanto da rotação do pescoço a pele acompanha (atrás e dos lados), %
  aneis    perímetro do pescoço em 5 alturas, em relação ao repouso (afundamento < 0, inchaço > 0), %
  (a malha tem bordas abertas na boca e nos olhos, então o volume do corpo não serve de medida)"""
import bpy, sys, math, json, os
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; PASTA, ROT = a[0], a[1]; os.makedirs(PASTA, exist_ok=True)
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices); sc = bpy.context.scene
cons0 = {(pb.name, c.name): c.mute for pb in rig.pose.bones for c in pb.constraints}
act0 = rig.animation_data.action if rig.animation_data else None


def modo(m):   # 'livre': todas desligadas; 'estab': só o estabilizador da cabeça; 'rig': como no arquivo
    for pb in rig.pose.bones:
        for c in pb.constraints:
            c.mute = True if m == 'livre' else (not (pb.name == 'head' and c.type == 'COPY_ROTATION')) if m == 'estab' else cons0[(pb.name, c.name)]


def zerar():
    if rig.animation_data: rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    bpy.context.view_layer.update()


def girar_mundo(n, ex, g):
    pb = rig.pose.bones[n]; bpy.context.view_layer.update(); h = pb.head.copy()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, Vector(ex)) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()


def acao(nome, f):
    rig.animation_data_create(); ac = bpy.data.actions[nome]; rig.animation_data.action = ac
    try: rig.animation_data.action_slot = ac.slots[0]
    except Exception: pass
    sc.frame_set(f)


def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)


E = np.array([e.vertices[:] for e in me.edges])
modo('livre'); zerar(); R0 = deform()
eixo = np.array(rig.data.bones['neck'].head_local); d0 = R0[:, :2] - eixo[:2]; r0 = np.linalg.norm(d0, axis=1); z0 = R0[:, 2]
ang0 = np.degrees(np.arctan2(d0[:, 0], -d0[:, 1])) % 360; frontal = np.minimum(ang0, 360 - ang0)


ANEIS = (1.00, 1.03, 1.06, 1.09, 1.12)


def perimetros(C):
    out = []
    for zz in ANEIS:   # corte horizontal da malha em z = zz, perto do pescoço
        A, B = C[E[:, 0]], C[E[:, 1]]; s = (A[:, 2] - zz) * (B[:, 2] - zz) < 0
        p = A[s] + (B[s] - A[s]) * ((zz - A[s, 2]) / (B[s, 2] - A[s, 2]))[:, None]
        c = C[(np.abs(C[:, 2] - zz) < 0.05) & (r0 < 0.24)][:, :2].mean(0)
        p = p[np.linalg.norm(p[:, :2] - c, axis=1) < 0.24]
        if len(p) < 6: out.append(None); continue
        t = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0]); p = p[np.argsort(t)]
        out.append(float(np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1).sum()))
    return out


P0 = perimetros(R0)


def medidas(C, g_giro=None):
    L = np.linalg.norm(C[E[:, 0]] - C[E[:, 1]], axis=1) / np.linalg.norm(R0[E[:, 0]] - R0[E[:, 1]], axis=1) - 1
    reg = (z0 > 0.97) & (z0 < 1.16) & (r0 < 0.22); er = reg[E[:, 0]] & reg[E[:, 1]]
    out = {'arestas_>30%': int((L[er] > 0.3).sum()),
           'esticamento_max_%': round(float(L[er].max() * 100), 1), 'encolhimento_max_%': round(float(L[er].min() * 100), 1),
           'perimetro_%': {f'z{zz:.2f}': (None if p is None or q is None else round((p / q - 1) * 100, 1)) for zz, p, q in zip(ANEIS, perimetros(C), P0)}}
    if g_giro:
        d = C[:, :2] - eixo[:2]; dang = (np.degrees(np.arctan2(d[:, 0], -d[:, 1])) - np.degrees(np.arctan2(d0[:, 0], -d0[:, 1])) + 180) % 360 - 180
        prof = {}
        for zz in np.arange(0.96, 1.16, 0.02):
            s = (z0 >= zz) & (z0 < zz + 0.02) & (r0 > 0.05) & (r0 < 0.22) & (frontal >= 45)
            prof[f'{zz:.2f}'] = round(float(np.median(dang[s]) / g_giro * 100), 0) if s.sum() > 3 else None
        out['giro_acompanha_%'] = prof
    return out, L


# poses -------------------------------------------------------------------
def p_repouso(): modo('livre'); zerar()
def p_giro(g, m):
    def f(): modo(m); zerar(); girar_mundo('neck', (0, 0, 1), g)
    return f
def p_lado(g):
    def f(): modo('estab'); zerar(); girar_mundo('neck', (0, 1, 0), g)
    return f
def p_bracos():
    modo('livre'); zerar(); girar_mundo('upper_arm.L', (0, 1, 0), -150); girar_mundo('upper_arm.R', (0, 1, 0), 150)
def p_acao(nome, f):
    def g(): modo('rig'); zerar(); acao(nome, f)
    return g


def giro_neck():   # ângulo da rotação local do neck no quadro atual
    q = rig.pose.bones['neck'].matrix_basis.to_quaternion(); return math.degrees(2 * math.acos(min(1, abs(q.w))))


def quadros(nome):
    ac = bpy.data.actions[nome]; f0, f1 = (int(x) for x in ac.frame_range); return f0, f1


f0, f1 = quadros('KQ_Trotar'); modo('rig'); ang = []
for f in range(f0, f1 + 1): zerar(); acao('KQ_Trotar', f); ang.append((giro_neck(), f))
F_TROTE = max(ang)[1]; F_TROTE2 = f0 + 9   # 9: quadro com mais arestas a menos no teste (conferencia_teste_hc)
a0, a1 = quadros('Acenar'); alt = []
for f in range(a0, a1 + 1):
    zerar(); acao('Acenar', f); bpy.context.view_layer.update(); alt.append((max(rig.pose.bones['hand.L'].head.z, rig.pose.bones['hand.R'].head.z) if 'hand.L' in rig.pose.bones else 0, f))
F_ACENO = max(alt)[1]
POSES0 = [('repouso', 'Repouso', p_repouso, None),
         ('giro16', 'Pescoço girando 16°', p_giro(16, 'livre'), 16),
         ('giro24', 'Pescoço girando 24°', p_giro(24, 'livre'), 24),
         ('giro24_estab', 'Girando 24°, cabeça estabilizada', p_giro(24, 'estab'), 24),
         ('lado24_estab', 'Inclinando 24° de lado, cabeça estabilizada', p_lado(24), None),
         ('trote_a', f'Trote, quadro {F_TROTE} (maior giro do pescoço)', p_acao('KQ_Trotar', F_TROTE), None),
         ('trote_b', f'Trote, quadro {F_TROTE2}', p_acao('KQ_Trotar', F_TROTE2), None),
         ('bracos150', 'Braços erguidos de lado 150°', p_bracos, None),
         ('aceno', f'Aceno, quadro {F_ACENO} (braço mais alto)', p_acao('Acenar', F_ACENO), None)]

SO = a[2].split(',') if len(a) > 2 else None   # opcional: só estas poses
POSES = [p for p in POSES0 if not SO or p[0] in SO]

# cena --------------------------------------------------------------------
for o in list(bpy.data.objects):
    if o.type in ('CAMERA', 'LIGHT'): bpy.data.objects.remove(o)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.device = 'CPU'; sc.view_settings.view_transform = 'AgX'
sc.render.resolution_x = 420; sc.render.resolution_y = 440
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.93, 0.93, 0.93, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = 0.25; sc.world = w
for e, rot in [(2.2, (0.9, 0.15, 0.7)), (0.5, (1.1, 0, -2.4)), (0.8, (1.7, 0, 3.0)), (0.9, (2.5, 0, 0.3)), (0.6, (2.4, 0, 2.6))]:   # as duas últimas vêm de baixo
    L = bpy.data.objects.new('l', bpy.data.lights.new('l', 'SUN')); L.data.energy = e; L.rotation_euler = rot; sc.collection.objects.link(L)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = 0.52
argila = bpy.data.materials.new('argila'); argila.use_nodes = True; bs = argila.node_tree.nodes['Principled BSDF']
bs.inputs['Base Color'].default_value = (0.42, 0.38, 0.35, 1); bs.inputs['Roughness'].default_value = 0.45
ca = me.color_attributes.new('mk', 'FLOAT_COLOR', 'POINT')
mapa = bpy.data.materials.new('mapa'); mapa.use_nodes = True; nt = mapa.node_tree; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'mk'
nt.links.new(at.outputs['Color'], nt.nodes['Principled BSDF'].inputs[0])
mats0 = [s.material for s in ob.material_slots]
def material(m):
    for s in ob.material_slots: s.material = m
T = Vector((-0.07, -0.01, 1.06))
VIS = {'frente': Vector((0, -1, -0.30)), 'lado': Vector((-1, 0, -0.25)), 'tras': Vector((0, 1, -0.15)), 'tras34': Vector((-0.6, 1, 0.35))}   # um pouco de baixo: a cabeça cobre o pescoço
CH0 = (rig.matrix_world @ rig.data.bones['chest'].matrix_local).to_3x3()
def foto(arq, vis):   # a câmera acompanha o pescoço e o peito (no trote o corpo inteiro se move)
    rc = (rig.matrix_world @ rig.pose.bones['chest'].matrix).to_3x3() @ CH0.inverted()
    t = rig.matrix_world @ rig.pose.bones['neck'].head + rc @ (T - Vector(rig.data.bones['neck'].head_local))
    z = (rc @ VIS[vis]).normalized(); x = (rc @ Vector((0, 0, 1))).cross(z).normalized(); y = z.cross(x)
    m = Matrix.Identity(3); m.col[0], m.col[1], m.col[2] = x, y, z
    cam.location = t + z * 3; cam.rotation_euler = m.to_euler()
    sc.render.filepath = arq; bpy.ops.render.render(write_still=True)

R = {'rotulo': ROT, 'quadros': {'trote_maior_giro': F_TROTE, 'trote_b': F_TROTE2, 'aceno': F_ACENO}, 'poses': {}}
for chave, titulo, fn, g in POSES:
    fn(); C = deform(); med, L = medidas(C, g); R['poses'][chave] = {'titulo': titulo, **med}
    material(argila)
    for vis in ('frente', 'lado', 'tras'): foto(f'{PASTA}/{ROT}_{chave}_{vis}.png', vis)
    if chave != 'repouso':
        v = np.zeros(NV); np.maximum.at(v, E[:, 0], L); np.maximum.at(v, E[:, 1], L)
        vn = np.zeros(NV); np.minimum.at(vn, E[:, 0], L); np.minimum.at(vn, E[:, 1], L)
        t = np.where(v > -vn, np.clip(v / 0.6, 0, 1), -np.clip(-vn / 0.6, 0, 1))
        col = np.ones((NV, 4)); col[:, :3] = 0.85; p = t > 0.05; col[p, 0] = 0.85 + 0.15 * t[p]; col[p, 1] = 0.85 * (1 - t[p]); col[p, 2] = 0.85 * (1 - t[p])
        n = t < -0.05; col[n, 0] = 0.85 * (1 + t[n]); col[n, 1] = 0.85 * (1 + t[n]) * 0.9; col[n, 2] = 0.85 - 0.15 * t[n]
        ca.data.foreach_set('color', col.ravel()); me.update(); material(mapa)
        foto(f'{PASTA}/{ROT}_{chave}_mapa.png', 'tras34')
material(None)
for s, m in zip(ob.material_slots, mats0): s.material = m
modo('rig'); zerar()
if rig.animation_data: rig.animation_data.action = act0
json.dump(R, open(f'{PASTA}/{ROT}_medidas.json', 'w'), indent=1, ensure_ascii=False); print('FOTOS_OK', json.dumps(R['quadros']))
