"""v9: cauda refeita na malha nova + pesos do corpo.

  blender -b v9_rig.blend --python cauda_pesos.py -- <saida.blend> <relatorio.json>

1. Cauda: vértices atrás do corpo (y > CORTE, z < 0.75) ligados à ponta. Distância pela superfície desde
   o anel onde a cauda encosta no corpo; linha central = média de cada faixa de distância, alisada.
2. 26 ossos tail_01..26 ao longo da linha, mais curtos para a ponta. Eixo X de todos = normal do plano da
   espiral: girar em X enrola ou desenrola a cauda no plano dela (mesma regra do v8).
3. Pesos: corpo por calor (automático) só com os ossos do corpo; a cauda por posição na linha (2 ossos
   vizinhos), misturada com o quadril nos primeiros cm.
"""
import bpy, sys, json, heapq
import numpy as np
from mathutils import Vector

a = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = a[0], a[1]
CORTE, N = 0.21, 26
rig = bpy.data.objects['Kumo_Rig']; corpo = bpy.data.objects['Kumo']; me = corpo.data
P = np.array([tuple(v.co) for v in me.vertices]); NV = len(P)
viz = [[] for _ in range(NV)]
for e in me.edges:
    i, j = e.vertices; d = float(np.linalg.norm(P[i] - P[j])); viz[i].append((j, d)); viz[j].append((i, d))
C = (P[:, 1] > CORTE) & (P[:, 2] < 0.75)
st = [int(np.argmax(np.where(C, P[:, 1], -9)))]; T = set(st)
while st:
    x = st.pop()
    for y, _ in viz[x]:
        if C[y] and y not in T: T.add(y); st.append(y)
base = [i for i in T if any(j not in T for j, _ in viz[i])]
dist = {i: 0.0 for i in base}; fila = [(0.0, i) for i in base]
while fila:
    d, i = heapq.heappop(fila)
    if d > dist[i]: continue
    for j, w in viz[i]:
        if j in T and d + w < dist.get(j, 1e9): dist[j] = d + w; heapq.heappush(fila, (d + w, j))
idx = np.array(sorted(dist)); g = np.array([dist[i] for i in idx]); Q = P[idx]
raiz = P[base].mean(0); ponta = Q[int(np.argmax(g))]
pts = [raiz]
for k in range(1, int(g.max() / 0.03) + 1):
    s = (g >= (k - .5) * .03) & (g < (k + .5) * .03)
    if s.sum() >= 3: pts.append(Q[s].mean(0))
pts.append(ponta); L = np.array(pts)
for _ in range(4): L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
seg = np.linalg.norm(L[1:] - L[:-1], axis=1); acc = np.concatenate([[0], np.cumsum(seg)]); TOT = acc[-1]
def em(t):
    k = min(int(np.searchsorted(acc, t, side='right') - 1), len(L) - 2); u = (t - acc[k]) / max(seg[k], 1e-9)
    return L[k] + u * (L[k + 1] - L[k])
r = (0.012 / 0.09) ** (1 / (N - 1)); comp = 0.09 * r ** np.arange(N); comp *= TOT / comp.sum()
cort = np.concatenate([[0], np.cumsum(comp)])
# plano da espiral
c0 = L - L.mean(0); n = np.linalg.svd(c0)[2][2]
if n[0] < 0: n = -n
n = Vector(n)

bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); eb = rig.data.edit_bones
for i in range(N):
    b = eb[f'tail_{i + 1:02d}']
    b.head = Vector(em(cort[i])); b.tail = Vector(em(cort[i + 1]))
    y = (b.tail - b.head).normalized(); x = (n - y * n.dot(y)).normalized(); b.align_roll(x.cross(y))
    b.use_connect = i > 0
bpy.ops.object.mode_set(mode='OBJECT')

# ---------- pesos
CORPO = {'hips', 'spine', 'chest', 'neck', 'head'}
for s in 'LR':
    CORPO |= {f'shoulder.{s}', f'upper_arm.{s}', f'forearm.{s}', f'hand.{s}', f'metacarpo.{s}', f'thigh.{s}',
              f'shin.{s}', f'foot.{s}', f'dedo1_1.{s}', f'dedo1_2.{s}', f'dedo2_1.{s}', f'dedo2_2.{s}',
              f'dedo3_1.{s}', f'dedo3_2.{s}', f'polegar_1.{s}', f'polegar_2.{s}'}
dfm = {b.name: b.use_deform for b in rig.data.bones}
for b in rig.data.bones: b.use_deform = b.name in CORPO
for o in bpy.context.selected_objects: o.select_set(False)
corpo.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
for b in rig.data.bones: b.use_deform = dfm[b.name]
for i in range(N):
    nm = f'tail_{i + 1:02d}'
    if nm not in corpo.vertex_groups: corpo.vertex_groups.new(name=nm)
# posição de cada vértice da cauda na linha
s_of = np.zeros(len(idx)); best = np.full(len(idx), 1e9)
for k in range(len(L) - 1):
    d = L[k + 1] - L[k]; t = np.clip(((Q - L[k]) @ d) / max(d @ d, 1e-12), 0, 1)
    dd = np.linalg.norm(Q - (L[k] + t[:, None] * d), axis=1) + 10 * (np.abs(acc[k] + t * seg[k] - g) > 0.18)
    m = dd < best; best[m] = dd[m]; s_of[m] = acc[k] + t[m] * seg[k]
MIX = 0.07
for q, vi in enumerate(idx):
    s = s_of[q]; k = min(int(np.searchsorted(cort, s, side='right') - 1), N - 1)
    centro = (cort[k] + cort[k + 1]) / 2
    w = {k: 1.0}
    if s > centro and k + 1 < N: u = (s - centro) / comp[k]; w = {k: 1 - u * .5, k + 1: u * .5}
    elif s < centro and k > 0: u = (centro - s) / comp[k]; w = {k: 1 - u * .5, k - 1: u * .5}
    f = min(1.0, s / MIX); f = f * f * (3 - 2 * f)
    for gname in [vg.name for vg in corpo.vertex_groups]:
        g_ = corpo.vertex_groups[gname]
        try: old = g_.weight(int(vi))
        except RuntimeError: old = 0
        if gname.startswith('tail_'): continue
        if old: g_.add([int(vi)], old * (1 - f), 'REPLACE')
    for kk, ww in w.items():
        corpo.vertex_groups[f'tail_{kk + 1:02d}'].add([int(vi)], ww * f, 'REPLACE')
rep = {'cauda_vertices': len(T), 'base': len(base), 'comprimento_m': round(float(TOT), 3), 'ossos': N,
       'normal_plano': [round(x, 3) for x in n]}
# vértices sem peso
sem = sum(1 for v in me.vertices if sum(g.weight for g in v.groups) < 1e-4)
rep['sem_peso'] = sem
json.dump(rep, open(REL, 'w'), indent=1); print(rep)
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
