"""Mede a região do pescoço em dois modos, porque o rig tem o estabilizador da cabeça (head copia a rotação de
MCH_cabeca_mundo a 80%, como nas animações):
  livre        todas as constraints desligadas, como na auditoria e na investigação dos cruzamentos
  estabilizada só o estabilizador da cabeça ligado (os limites de giro desligados, para o ângulo ser o pedido)
Poses: pescoço para a frente e para trás (16, 32, 42°) nos dois modos; cabeça sozinha para a frente e para trás
só no modo livre (com o estabilizador ela quase não gira).
Mede: maior encolhimento e esticamento de aresta na região, as 3 piores arestas e o quanto os 14 pontos da
garganta seguem a cabeça (1 = presos à cabeça, 0 = não seguem).
blender -b <arquivo.blend> --python src/medir_garganta.py -- <saida.json> <regiao.json>
regiao.json: {"indices": [...]} com os vértices do pescoço (feito com o e1e4a, o mesmo para todos os arquivos)."""
import bpy, sys, json, math, numpy as np
from mathutils import Matrix
a = sys.argv[sys.argv.index('--') + 1:]; OUT, REG = a[0], a[1]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
if rig.animation_data: rig.animation_data.action = None
def modo(estab):
    for pb in rig.pose.bones:
        for c in pb.constraints: c.mute = not (estab and pb.name == 'head' and c.type == 'COPY_ROTATION')
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
def ponta(n): bpy.context.view_layer.update(); return np.array(rig.matrix_world @ rig.pose.bones[n].tail)
def sinal(n):
    zerar(); p0 = ponta(n); rig.pose.bones[n].rotation_quaternion = Matrix.Rotation(math.radians(30), 4, 'X').to_quaternion()
    s = 1 if (ponta(n) - p0)[1] < 0 else -1; zerar(); return s
modo(False); zerar(); REST = deform()
G = set(json.load(open(REG))['indices'])
P = [958, 959, 960, 962, 963, 1039, 2615, 2616, 2617, 2618, 2619, 2620, 2621, 2622]
EG = np.array([e.vertices[:] for e in me.edges if e.vertices[0] in G and e.vertices[1] in G])
L0 = np.linalg.norm(REST[EG[:, 0]] - REST[EG[:, 1]], axis=1)
def lugar(v):
    x, y, z = REST[v]; lado = 'E' if x > -0.07 else 'D'
    return f"{'frente' if y < -0.04 else 'trás' if y > 0.0 else 'lado'} {lado}, z {z:.2f}"
R = {}
testes = [('pescoco_frente', 'neck', 1, False), ('pescoco_tras', 'neck', -1, False), ('cabeca_frente', 'head', 1, False), ('cabeca_tras', 'head', -1, False),
          ('pescoco_frente_estabilizada', 'neck', 1, True), ('pescoco_tras_estabilizada', 'neck', -1, True)]
for nome, osso, s, estab in testes:
    modo(False); sg = sinal(osso) * s; modo(estab); R[nome] = {}
    for g in (16, 32, 42):
        zerar(); rig.pose.bones[osso].rotation_quaternion = Matrix.Rotation(math.radians(sg * g), 4, 'X').to_quaternion(); bpy.context.view_layer.update()
        co = deform(); L = np.linalg.norm(co[EG[:, 0]] - co[EG[:, 1]], axis=1) / L0 - 1
        H = np.array(rig.pose.bones['head'].matrix @ rig.data.bones['head'].matrix_local.inverted())
        presa = (H[:3, :3] @ REST[P].T).T + H[:3, 3]; mov = np.linalg.norm(presa - REST[P], axis=1)
        segue = float(np.mean(np.linalg.norm(co[P] - REST[P], axis=1) / np.maximum(mov, 1e-6))) if mov.mean() > 1e-4 else None
        R[nome][g] = {'encolhe_max_%': round(float(-L.min() * 100), 1), 'estica_max_%': round(float(L.max() * 100), 1),
                      'garganta_segue_cabeca': None if segue is None else round(segue, 2),
                      'piores_esticadas': [[int(EG[k, 0]), int(EG[k, 1]), round(float(L[k] * 100)), lugar(EG[k, 0])] for k in np.argsort(-L)[:3]],
                      'piores_encolhidas': [[int(EG[k, 0]), int(EG[k, 1]), round(float(-L[k] * 100)), lugar(EG[k, 0])] for k in np.argsort(L)[:3]]}
zerar(); json.dump(R, open(OUT, 'w'), indent=1); print('MED_OK')
