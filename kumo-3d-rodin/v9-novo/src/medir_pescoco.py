"""Mede o pescoço em movimentos da cabeça e do pescoço, com o estabilizador da cabeça desligado e ligado.
  livre        todas as constraints desligadas (como a auditoria); a cabeça gira pelo osso head
  estabilizada só o estabilizador ligado (head copia 80% da rotação de MCH_cabeca_mundo, como nas animações);
               a cabeça gira por MCH_cabeca_mundo
Poses a 16, 32 e 42°: pescoço para a frente, para trás, para o lado e girando; cabeça sozinha (pescoço parado)
para a frente, para trás, para o lado e girando.
Para cada pose:
  nuca / garganta   maior esticamento e maior encolhimento de aresta (região: regiao.json; nuca = metade de trás
                    da coluna do pescoço, garganta = metade da frente); também base_cabeca (casca de baixo da cabeça e
                    queixo), torax (z < 1,06) e toda (a região inteira), para ver se o esticamento só mudou de lugar.
                    p95 = 95% das arestas esticam menos que isso; arestas_>50% = quantas esticam mais de 50%
  volume            volume em volta da base da cabeça (raio 10 cm), posado / repouso
  vazamento_mm      quanto se movem os vértices do tronco e dos ombros (z < 1,06) quando só a cabeça gira
blender -b <arquivo.blend> --python src/medir_pescoco.py -- <saida.json> <regiao.json>"""
import bpy, sys, json, math, numpy as np
from mathutils import Matrix, Vector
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
def girar_mundo(n, eixo, graus):
    pb = rig.pose.bones[n]; bpy.context.view_layer.update(); h = pb.head.copy()
    e = (rig.matrix_world.to_3x3().inverted() @ Vector(eixo)).normalized()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(graus), 4, e) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
modo(False); zerar(); REST = deform()
G = set(json.load(open(REG))['indices'])
eixo = np.array(rig.data.bones['neck'].head_local)[:2]
EG = np.array([e.vertices[:] for e in me.edges if e.vertices[0] in G and e.vertices[1] in G])
L0 = np.linalg.norm(REST[EG[:, 0]] - REST[EG[:, 1]], axis=1)
mid = (REST[EG[:, 0]] + REST[EG[:, 1]]) / 2; dy = mid[:, 1] - eixo[1]; rr = np.linalg.norm(mid[:, :2] - eixo, axis=1)
col = (rr < 0.16) & (mid[:, 2] > 1.04) & (mid[:, 2] < 1.20)
REGIAO = {'nuca': col & (dy > 0.0), 'garganta': col & (dy < -0.02),
          'base_cabeca': (rr >= 0.14) & (mid[:, 2] >= 1.14),          # casca de baixo da cabeça, em volta do pescoço (inclui o queixo)
          'torax': mid[:, 2] < 1.06,                                  # topo do tronco e dos ombros
          'toda': np.ones(len(EG), bool)}                             # a região inteira
baixo = np.where(REST[:, 2] < 1.06)[0]
# volume em volta da base da cabeça
J0 = np.array(rig.matrix_world @ rig.data.bones['head'].head_local)
fc = [p.vertices[:] for p in me.polygons]; TRI = np.array([(f[0], f[i], f[i + 1]) for f in fc for i in range(1, len(f) - 1)])
cen = REST[TRI].mean(1); sel = np.linalg.norm(cen - J0, axis=1) < 0.13
def vol(co, J):
    p = co[TRI[sel]] - J; return float(np.einsum('ij,ij->i', p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() / 6)
V0 = vol(REST, J0)
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
# sentido "para a frente": a ponta do osso vai para −Y
def frente(n):
    zerar(); t0 = np.array(rig.pose.bones[n].tail); girar_mundo(n, X, 20); s = 1 if np.array(rig.pose.bones[n].tail)[1] < t0[1] else -1; zerar(); return s
R = {}
for estab in (False, True):
    modo(estab); sp = frente('neck'); quem = 'MCH_cabeca_mundo' if estab else 'head'
    sh = frente(quem)
    testes = {'pescoco_frente': ('neck', X, sp), 'pescoco_tras': ('neck', X, -sp), 'pescoco_lado': ('neck', Y, 1), 'pescoco_giro': ('neck', Z, 1),
              'cabeca_frente': (quem, X, sh), 'cabeca_tras': (quem, X, -sh), 'cabeca_lado': (quem, Y, 1), 'cabeca_giro': (quem, Z, 1)}
    for nome, (osso, e, s) in testes.items():
        k = f"{nome}_{'estabilizada' if estab else 'livre'}"; R[k] = {}
        for g in (16, 32, 42):
            zerar(); girar_mundo(osso, e, s * g); co = deform()
            L = np.linalg.norm(co[EG[:, 0]] - co[EG[:, 1]], axis=1) / L0 - 1
            J = np.array(rig.matrix_world @ rig.pose.bones['head'].head)
            r = {reg: {'estica_%': round(float(L[msk].max() * 100), 1), 'encolhe_%': round(float(-L[msk].min() * 100), 1), 'estica_p95_%': round(float(np.percentile(L[msk], 95) * 100), 1), 'encolhe_p95_%': round(float(-np.percentile(L[msk], 5) * 100), 1), 'arestas_>50%': int((L[msk] > 0.5).sum())} for reg, msk in REGIAO.items()}
            r['volume'] = round(vol(co, J) / V0, 3)
            if nome.startswith('cabeca'): r['vazamento_mm'] = round(float(np.linalg.norm(co[baixo] - REST[baixo], axis=1).max() * 1000), 2)
            R[k][g] = r
zerar(); json.dump(R, open(OUT, 'w'), indent=1); print('PESC_OK')
