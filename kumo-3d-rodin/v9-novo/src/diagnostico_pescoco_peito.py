"""Diagnóstico da passagem pescoço → peito (só leitura; não salva o .blend).
Parte fixa (repouso):
  ossos        posição de chest, neck, head e ombros; limites de rotação do neck
  perfil       em 8 setores em volta do eixo do pescoço, a altura em que a parte do neck vai de 0,1 a 0,9
               (parte = neck / (chest + neck + head + ombros), o que puxa a pele na base do pescoço)
  malha        na faixa z 0,96 a 1,14: vértices por setor, fileiras, comprimento das arestas, triângulos, polos,
               arestas que atravessam a passagem inteira (uma ponta quase só chest, a outra quase só neck)
Parte que mexe (pescoço a 16, 24, 32 e 42°; as animações usam até 24°, sem constraints = livre, e com o estabilizador da cabeça = estabilizada):
  por região   maior esticamento e encolhimento de aresta, p95, arestas > 30% e > 50%
  vazamento    quanto o tórax abaixo de z 0,96 se move quando só o pescoço gira
  quentes      os vértices que mais esticam somando as poses a 24°, com seus pesos
Grava também as posições deformadas de cada pose (npz) para comparar variantes.
blender -b <arquivo.blend> --python src/diagnostico_pescoco_peito.py -- <saida.json> <saida.npz>"""
import bpy, sys, json, math
import numpy as np
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index('--') + 1:]; OUT, NPZ = a[0], a[1]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
if rig.animation_data: rig.animation_data.action = None
CO = np.array([v.co[:] for v in me.vertices]); gi = {g.name: g.index for g in ob.vertex_groups}
W = {n: np.zeros(NV) for n in gi}; inv = {i: n for n, i in gi.items()}
for v in me.vertices:
    for g in v.groups: W[inv[g.group]][v.index] = g.weight
nz = lambda n: W.get(n, np.zeros(NV))
CH, NK, HD = nz('chest'), nz('neck'), nz('head'); OM = nz('shoulder.L') + nz('shoulder.R')
NOS = sum((w > 1e-4).astype(int) for w in W.values())
eixo = np.array(rig.data.bones['neck'].head_local)[:2]
d = CO[:, :2] - eixo; r = np.linalg.norm(d, axis=1); z = CO[:, 2]
ang = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360        # 0 = frente (−y), 90 = +x (lado E do Kumo), 180 = trás
SET = ['frente', 'frente_E', 'lado_E', 'tras_E', 'tras', 'tras_D', 'lado_D', 'frente_D']
setor = ((ang + 22.5) // 45).astype(int) % 8
R = {}
# ---------- ossos
def bl(n):
    b = rig.data.bones[n]; return {'cabeca': [round(x, 4) for x in b.head_local], 'ponta': [round(x, 4) for x in b.tail_local], 'pai': b.parent.name if b.parent else None}
R['ossos'] = {n: bl(n) for n in ('chest', 'neck', 'head', 'shoulder.L', 'shoulder.R') if n in rig.data.bones}
lim = [c for c in rig.pose.bones['neck'].constraints if c.type == 'LIMIT_ROTATION']
if lim:
    c = lim[0]; R['ossos']['neck']['limite_graus'] = {k: [round(math.degrees(getattr(c, f'min_{k}')), 1), round(math.degrees(getattr(c, f'max_{k}')), 1)] for k in 'xyz'}
# ---------- perfil dos pesos
base = CH + NK + HD + OM; parte = NK / np.maximum(base, 1e-6)
col = (r < 0.26) & (z > 0.90) & (z < 1.20) & (base > 0.5)
perfil = {}
for k, nome in enumerate(SET):
    s = col & (setor == k)
    if not s.any(): continue
    zs, p = z[s], parte[s]
    faixa = [round(float(zs[p > 0.1].min()), 3) if (p > 0.1).any() else None, round(float(zs[p < 0.9].max()), 3) if (p < 0.9).any() else None]
    linhas = []
    for z0 in np.arange(0.94, 1.15, 0.02):
        t = s & (z >= z0) & (z < z0 + 0.02)
        if t.any(): linhas.append({'z': round(float(z0), 2), 'n': int(t.sum()), 'chest': round(float(CH[t].mean()), 2), 'neck': round(float(NK[t].mean()), 2), 'head': round(float(HD[t].mean()), 2), 'ombros': round(float(OM[t].mean()), 2), 'r_cm': round(float(r[t].mean() * 100), 1)})
    perfil[nome] = {'neck_0.1_a_0.9_z': faixa, 'altura_cm': round((faixa[1] - faixa[0]) * 100, 1) if None not in faixa else None, 'linhas': linhas}
R['perfil'] = perfil
# o que se move quando o pescoço gira (neck + head) contra o que fica (chest + ombros): a passagem pescoço → peito de verdade
MOV = (NK + HD) / np.maximum(base, 1e-6)
pm = {}
for k, nome in enumerate(SET):
    s = col & (setor == k)
    if not s.any(): continue
    zs, p = z[s], MOV[s]
    f = [round(float(zs[p > 0.1].min()), 3) if (p > 0.1).any() else None, round(float(zs[p < 0.9].max()), 3) if (p < 0.9).any() else None]
    pm[nome] = {'movel_0.1_a_0.9_z': f, 'altura_cm': round((f[1] - f[0]) * 100, 1) if None not in f else None}
R['perfil_movel'] = pm
# ---------- malha na passagem
E = np.array([e.vertices[:] for e in me.edges]); L0 = np.linalg.norm(CO[E[:, 0]] - CO[E[:, 1]], axis=1)
faixa = (z > 0.96) & (z < 1.14) & (r < 0.26)
eF = faixa[E[:, 0]] & faixa[E[:, 1]]
val = np.bincount(E.ravel(), minlength=NV)
polys = [p for p in me.polygons if faixa[list(p.vertices)].all()]
atravessa = eF & (np.minimum(parte[E[:, 0]], parte[E[:, 1]]) < 0.15) & (np.maximum(parte[E[:, 0]], parte[E[:, 1]]) > 0.85)
malha = {'vertices': int(faixa.sum()), 'faces': len(polys), 'triangulos': sum(len(p.vertices) == 3 for p in polys),
         'quads': sum(len(p.vertices) == 4 for p in polys), 'polos_(valencia_diferente_de_4)': int(((val != 4) & faixa).sum()),
         'aresta_cm': {'media': round(float(L0[eF].mean() * 100), 2), 'max': round(float(L0[eF].max() * 100), 2)},
         'arestas_que_atravessam_a_passagem_inteira': int(atravessa.sum()),
         'por_setor': {}}
for k, nome in enumerate(SET):
    s = faixa & (setor == k)
    zs = np.sort(z[s]); fil = 1 + int((np.diff(zs) > 0.006).sum()) if len(zs) else 0
    malha['por_setor'][nome] = {'vertices': int(s.sum()), 'fileiras_aprox': fil}
# acima e abaixo, para comparar a densidade
for nome, m in (('pescoco_z_1.06_a_1.14', (z > 1.06) & (z < 1.14) & (r < 0.18)), ('peito_z_0.86_a_0.96', (z > 0.86) & (z < 0.96) & (r < 0.26))):
    e = m[E[:, 0]] & m[E[:, 1]]; malha[nome] = {'vertices': int(m.sum()), 'aresta_cm_media': round(float(L0[e].mean() * 100), 2)}
R['malha'] = malha
R['passagem_4_ossos'] = {'vertices_na_faixa': int(faixa.sum()), 'com_4_ossos': int((faixa & (NOS >= 4)).sum())}
# ---------- deformação
def modo(estab):
    for pb in rig.pose.bones:
        for c in pb.constraints: c.mute = not (estab and pb.name == 'head' and c.type == 'COPY_ROTATION')
def zerar():
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    bpy.context.view_layer.update()
def deform():
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); m = eo.to_mesh()
    c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); eo.to_mesh_clear(); return c.reshape(-1, 3)
def girar_mundo(n, ex, g):
    pb = rig.pose.bones[n]; bpy.context.view_layer.update(); h = pb.head.copy()
    e = (rig.matrix_world.to_3x3().inverted() @ Vector(ex)).normalized()
    pb.matrix = Matrix.Translation(h) @ Matrix.Rotation(math.radians(g), 4, e) @ Matrix.Translation(-h) @ pb.matrix
    bpy.context.view_layer.update()
def frente(n):
    zerar(); t0 = np.array(rig.pose.bones[n].tail); girar_mundo(n, (1, 0, 0), 20); s = 1 if np.array(rig.pose.bones[n].tail)[1] < t0[1] else -1; zerar(); return s
modo(False); zerar(); REST = deform()
REG = {'base_frente': (z > 0.97) & (z < 1.10) & (r < 0.26) & np.isin(setor, [7, 0, 1]),
       'base_tras': (z > 0.97) & (z < 1.10) & (r < 0.26) & np.isin(setor, [3, 4, 5]),
       'base_lados': (z > 0.97) & (z < 1.10) & (r < 0.30) & np.isin(setor, [2, 6]),
       'garganta': (r < 0.16) & (z > 1.06) & (z < 1.20) & (d[:, 1] < -0.02),
       'nuca': (r < 0.16) & (z > 1.06) & (z < 1.20) & (d[:, 1] > 0.0),
       'costas_alta': (z > 0.86) & (z <= 0.97) & (r < 0.30) & np.isin(setor, [2, 3, 4, 5, 6])}   # abaixo da passagem: o esticamento só desceu?
REGE = {k: m[E[:, 0]] & m[E[:, 1]] for k, m in REG.items()}
baixo = np.where(z < 0.96)[0]; baixo2 = np.where(z < 1.02)[0]
X, Y, Zx = (1, 0, 0), (0, 1, 0), (0, 0, 1)
POS = {}; DEF = {}; RES = {}
quente = np.zeros(NV)
for estab in (False, True):
    modo(estab); sp = frente('neck'); mk = 'estabilizada' if estab else 'livre'
    testes = {'frente': (X, sp), 'tras': (X, -sp), 'lado_E': (Y, -1), 'lado_D': (Y, 1), 'giro_E': (Zx, 1), 'giro_D': (Zx, -1)}
    for nome, (ex, s) in testes.items():
        for g in (16, 24, 32, 42):
            zerar(); girar_mundo('neck', ex, s * g); c = deform()
            L = np.linalg.norm(c[E[:, 0]] - c[E[:, 1]], axis=1) / L0 - 1
            vmax = np.zeros(NV); np.maximum.at(vmax, E[:, 0], L); np.maximum.at(vmax, E[:, 1], L)
            if g == 24: quente += np.clip(vmax, 0, None)
            k = f'{nome}_{mk}_{g}'; POS[k] = c.astype(np.float32); DEF[k] = vmax.astype(np.float32)
            RES[k] = {reg: {'estica_%': round(float(L[m].max() * 100), 1), 'encolhe_%': round(float(-L[m].min() * 100), 1),
                            'p95_%': round(float(np.percentile(L[m], 95) * 100), 1), '>30%': int((L[m] > 0.3).sum()), '>50%': int((L[m] > 0.5).sum())}
                      for reg, m in REGE.items()}
            RES[k]['vazamento_torax_mm'] = round(float(np.linalg.norm(c[baixo] - REST[baixo], axis=1).max() * 1000), 1)
            RES[k]['vazamento_z<1.02_mm'] = round(float(np.linalg.norm(c[baixo2] - REST[baixo2], axis=1).max() * 1000), 1)
    # cabeça sozinha: só para conferir que a correção da cabeça não muda entre variantes
    quem = 'MCH_cabeca_mundo' if estab else 'head'; sh = frente(quem)
    for nome, (ex, s) in {'cab_frente': (X, sh), 'cab_tras': (X, -sh), 'cab_lado': (Y, 1), 'cab_giro': (Zx, 1)}.items():
        zerar(); girar_mundo(quem, ex, s * 42); POS[f'{nome}_{mk}_42'] = deform().astype(np.float32)
zerar()
R['poses'] = RES
tot = {mk: {reg: {'soma_>30%': sum(RES[k][reg]['>30%'] for k in RES if f'_{mk}_' in k), 'soma_>50%': sum(RES[k][reg]['>50%'] for k in RES if f'_{mk}_' in k)} for reg in REG} for mk in ('livre', 'estabilizada')}
R['totais'] = tot
ordem = np.argsort(-quente)[:25]
def pesos(i): return {n: round(float(W[n][i]), 3) for n in W if W[n][i] > 1e-3}
R['quentes'] = [{'v': int(i), 'soma_estica_24': round(float(quente[i]), 2), 'z': round(float(z[i]), 3), 'r_cm': round(float(r[i] * 100), 1), 'setor': SET[setor[i]], 'pesos': pesos(i)} for i in ordem]
grupos = {}
for i in ordem:
    for n, w in pesos(i).items(): grupos[n] = grupos.get(n, 0) + 1
R['quentes_grupos'] = dict(sorted(grupos.items(), key=lambda t: -t[1]))
np.savez_compressed(NPZ, rest=REST.astype(np.float32), mov=MOV, chest=CH, neck=NK, head=HD, ombros=OM, edges=E, quente=quente, nomes=np.array(list(POS)), pos=np.stack(list(POS.values())),
                    defn=np.array(list(DEF)), dmax=np.stack(list(DEF.values())))
json.dump(R, open(OUT, 'w'), indent=1); print('DIAG_OK')
