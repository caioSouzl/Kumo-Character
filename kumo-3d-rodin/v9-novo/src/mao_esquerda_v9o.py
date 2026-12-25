"""V9-O: a mão esquerda veio do Rodin com 4 dedos + polegar; o Kumo tem 3 dedos + polegar (como a mão direita).

  blender -b <entrada.blend> --python src/mao_esquerda_v9o.py -- <saida.blend> <relatorio.json>

Pedido do Caio em 17/12 ("juntar 2 dedos"): os dois dedos do meio viram um só.
  1. acha as pontas dos 4 dedos (mínimos de altura na mão esquerda) e divide a mão pela distância na superfície;
  2. os dois dedos do meio andam inteiros (sem amassar) para o meio do vão entre o 1º e o 4º dedo, quase um
     sobre o outro: viram um dedo só, e as faces de dentro ficam escondidas. Na base a mudança some até a palma.
     Nenhum vértice é apagado: malha, UV e textura continuam.
Nada fora da mão esquerda muda (conferido no relatório). Cada vértice guarda o índice antigo no atributo
'id_v9', para comparar com o modelo aprovado.
"""
import bpy, bmesh, sys, json, heapq
import numpy as np
from mathutils import Vector

A = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = A[0], A[1]
o = bpy.data.objects['Kumo']; me = o.data
REP = {}

bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
idl = bm.verts.layers.int.get('id_v9') or bm.verts.layers.int.new('id_v9')
for v in bm.verts: v[idl] = v.index
P = np.array([v.co[:] for v in bm.verts]); NV = len(P)
viz = [[(e.other_vert(v).index, e.calc_length()) for e in v.link_edges] for v in bm.verts]

def geo(srcs, allowed, lim=0.3):
    dist = {i: 0.0 for i in srcs}; f = [(0.0, i) for i in srcs]
    while f:
        d, i = heapq.heappop(f)
        if d > dist[i] or d > lim: continue
        for j, w in viz[i]:
            if j in allowed and d + w < dist.get(j, 9.0): dist[j] = d + w; heapq.heappush(f, (d + w, j))
    return dist

# mão esquerda: parte ligada ao punho dentro da caixa, sem o quadril encostado
rig = bpy.data.objects['Kumo_Rig']; W = np.array(rig.data.bones['hand.L'].head_local)
cx = float(rig.data.bones['hips'].head_local[0])
m = (P[:, 0] > 0.08) & (P[:, 0] < 0.34) & (P[:, 1] > -0.28) & (P[:, 1] < 0.05) & (P[:, 2] > 0.42) & (P[:, 2] < 0.70)
m &= ~((np.abs(P[:, 0] - cx) < 0.20) & (P[:, 2] < 0.53))
cand = set(np.where(m)[0].tolist())
seed = min(cand, key=lambda i: np.linalg.norm(P[i] - W)); MAO = {seed}; st = [seed]
while st:
    x = st.pop()
    for y, _ in viz[x]:
        if y in cand and y not in MAO: MAO.add(y); st.append(y)
def aneis(i, k):
    S = {i}; F = {i}
    for _ in range(k): F = {y for x in F for y, _ in viz[x]} - S; S |= F
    return S
mins = [i for i in MAO if P[i, 2] < W[2] - 0.03 and all(P[j, 2] >= P[i, 2] for j in aneis(i, 3) if j in MAO)]
pol = max(mins, key=lambda i: P[i, 2]); dd = sorted([i for i in mins if i != pol], key=lambda i: P[i, 1])
assert len(dd) == 4, f'esperava 4 dedos na mão esquerda, achei {len(dd)}'
REP['pontas_antes'] = [np.round(P[i], 3).tolist() for i in dd]
G = [geo([t], MAO, 0.25) for t in dd]
dono = {}
for i in MAO:
    ds = [g.get(i, 9.0) for g in G]; k = int(np.argmin(ds))
    if ds[k] < 9: dono[i] = (k, ds[k])

# linha do meio de cada dedo (centros das fatias a cada 5 mm a partir da ponta)
def eixo(k, L=0.07):
    pts = []
    for a in np.arange(0.0, L, 0.005):
        fat = [P[i] for i, (kk, d) in dono.items() if kk == k and a <= d < a + 0.005]
        if fat: pts.append((a + 0.0025, np.mean(fat, 0)))
    return pts
def no_eixo(pts, d):
    a = [x for x, _ in pts]; return np.array([np.interp(d, a, [c[j] for _, c in pts]) for j in range(3)])
E2, E3 = eixo(1), eixo(2)
# até onde o dedo 3 é dedo: enquanto os vizinhos ainda não chegaram à mesma distância (o vão entre os dedos)
fundo_vao = min(d for i, (k, d) in dono.items() if k == 2 and any(dono.get(j, (k, 0))[0] != 2 for j, _ in viz[i]))
LIM = 0.065
REP['fundo_do_vao_m'] = round(float(fundo_vao), 4)

# 2 e 3. os dois dedos do meio vão juntos para o meio do vão entre o 1º e o 4º dedo, quase um sobre o outro:
# cada um se move inteiro (sem amassar) e as faces de dentro ficam escondidas uma na outra. Na base a mudança
# some aos poucos até a palma.
T = (P[dd[0]] + P[dd[3]]) / 2; sep = P[dd[2]] - P[dd[1]]
ALVO = {1: T - 0.12 * sep, 2: T + 0.12 * sep}
DESL = {k: ALVO[k] - P[dd[k]] for k in (1, 2)}
for k in (1, 2): DESL[k][2] = 0.0
REP['deslocamento_dos_dedos_mm'] = {f'dedo{k + 1}': np.round(DESL[k] * 1000, 1).tolist() for k in (1, 2)}
nova = P.copy(); movidos = 0
BASE = 0.085
for i, (k, d) in dono.items():
    if k not in (1, 2) or d > BASE: continue
    u = 1.0 if d < fundo_vao else float(np.clip((BASE - d) / (BASE - fundo_vao), 0, 1))
    u = u * u * (3 - 2 * u)
    nova[i] = P[i] + DESL[k] * u; movidos += 1
REP['vertices_movidos'] = movidos
for v in bm.verts: v.co = Vector(nova[v.index])
bm.to_mesh(me); bm.free(); me.update()
REP['vertices'] = [NV, len(me.vertices)]

# conferência: fora da mão esquerda nada saiu do lugar
ids = me.attributes['id_v9'].data
Q = np.array([v.co[:] for v in me.vertices]); I = np.array([x.value for x in ids])
fora = np.array([i not in MAO for i in I])
REP['fora_da_mao_max_mm'] = round(float(np.linalg.norm(Q[fora] - P[I[fora]], axis=1).max() * 1000), 4)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(REP, open(REL, 'w'), indent=1, ensure_ascii=False)
print('MAO_OK', REP)
