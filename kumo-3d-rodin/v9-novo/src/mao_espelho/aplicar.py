"""Copia a mão esquerda para a direita, numa cópia experimental.
blender -b <copia.blend> --python src/mao_espelho/aplicar.py -- <copia.blend> <saida.json>
Só aceita arquivo com 'experimental' e 'mao_espelho' no nome; nunca mexe no oficial.
Mesmo osso, lado oposto, no sistema local de cada osso (a pose de repouso não é simétrica, então o espelho no mundo erra mais). Para cada vértice da mão direita, acha o vértice da mão esquerda mais perto no sistema local e leva o vértice direito a essa posição no osso direito.
Depois relaxa: aproxima do alvo sem esticar nem esmagar as arestas. Pesos não mudam; as formas de correção recebem o mesmo deslocamento."""
import bpy, sys, json, collections, numpy as np
from mathutils import Vector, Matrix
from mathutils.kdtree import KDTree
A = sys.argv[sys.argv.index('--') + 1:]; COPIA, SAIDA = A[0], A[1]
assert 'experimental' in COPIA and 'mao_espelho' in COPIA, 'so mexe na copia experimental'
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
Wm = ob.matrix_world; Wi = Wm.inverted(); gn = {g.index: g.name for g in ob.vertex_groups}
MAO = ('hand', 'metacarpo', 'dedo', 'polegar')
def dono(v):
    ws = [(g.weight, gn[g.group]) for g in v.groups]
    return max(ws)[1] if ws else ''
D = {v.index: dono(v) for v in me.vertices}
def bw(n): return rig.matrix_world @ rig.data.bones[n].matrix_local
cx = float(bw('hips').to_translation().x)
MX = Matrix.Translation((2 * cx, 0, 0)) @ Matrix.Scale(-1, 4, (1, 0, 0))
ehmao = lambda n: n.startswith(MAO)
# assimetria dos ossos da mão: cabeça de cada osso esquerdo espelhada contra a direita
pares = sorted({n[:-1] for n in D.values() if ehmao(n) and n[-1:] in 'LR'})
assim = {p: round(float(((MX @ bw(p + 'L').to_translation()) - bw(p + 'R').to_translation()).length) * 1000, 1) for p in pares}
ESQ = {}
for i, n in D.items():
    if ehmao(n) and n.endswith('.L'): ESQ.setdefault(n, []).append(i)
kd = {}
for nl, ids in ESQ.items():
    nr = nl[:-1] + 'R'
    k = KDTree(len(ids)); pts = {}
    for t, i in enumerate(ids):
        p = bw(nl).inverted() @ (Wm @ me.vertices[i].co)
        k.insert(p, t); pts[t] = p
    k.balance(); kd[nr] = (k, ids, pts)
R = [j for j, n in D.items() if ehmao(n) and n.endswith('.R')]; Rs = set(R)
nv = len(me.vertices)
antes = np.array([v.co[:] for v in me.vertices])
keys = list(me.shape_keys.key_blocks)
antes_k = [np.array([kb.data[j].co[:] for j in range(nv)]) for kb in keys]
pesos_antes = [sorted((g.group, round(g.weight, 6)) for g in v.groups) for v in me.vertices]
def arestas(co):
    out = {}
    for e in me.edges:
        a, b = e.vertices
        if a in Rs and b in Rs: out[(a, b)] = float(np.linalg.norm(co[a] - co[b]))
    return out
e_antes = arestas(antes)
novo, alvo = {}, {}
for j in R:
    nr = D[j]
    if nr not in kd: continue
    k, ids, pts = kd[nr]
    _, t, _ = k.find(bw(nr).inverted() @ (Wm @ me.vertices[j].co))
    novo[j] = Wi @ (bw(nr) @ pts[t]); alvo[j] = ids[t]
ids = list(novo.keys()); pos = {j: i for i, j in enumerate(ids)}
T = np.array([novo[j][:] for j in ids]); X = T.copy()
ar = [(e.vertices[0], e.vertices[1]) for e in me.edges if e.vertices[0] in Rs or e.vertices[1] in Rs]
ar = [(a, b, float(np.linalg.norm(antes[a] - antes[b]))) for a, b in ar]
H = np.full(len(ids), 2.0)
for a, b, _ in ar:
    if a in pos: H[pos[a]] += 2.0
    if b in pos: H[pos[b]] += 2.0
for it in range(800):
    G = 2.0 * (X - T)
    for a, b, l in ar:
        pa = X[pos[a]] if a in pos else antes[a]
        pb = X[pos[b]] if b in pos else antes[b]
        d = pa - pb; n = float(np.linalg.norm(d)) + 1e-12
        r = 2.0 * (n - l) * d / n
        if a in pos: G[pos[a]] += r
        if b in pos: G[pos[b]] -= r
    X -= 0.5 * G / H[:, None]
dist_alvo = np.linalg.norm(X - T, axis=1) * 1000
novo = {j: Vector(X[pos[j]]) for j in ids}
delta = {j: novo[j] - me.vertices[j].co for j in novo}
for j, p in novo.items(): me.vertices[j].co = p
for kb in keys:
    for j, d in delta.items(): kb.data[j].co += d
me.update()
depois = np.array([v.co[:] for v in me.vertices])
e_depois = arestas(depois)
fora = [v for v in range(nv) if v not in novo]
dif_fora = float(np.abs(depois[fora] - antes[fora]).max())
dif_pesos = sum(1 for v, p in enumerate(pesos_antes) if sorted((g.group, round(g.weight, 6)) for g in me.vertices[v].groups) != p)
dif_forma_R = 0.0; dif_forma_fora = 0.0
for k, kb in enumerate(keys):
    now = np.array([kb.data[j].co[:] for j in range(nv)])
    off_antes = antes_k[k] - antes; off_depois = now - depois
    idx = list(novo.keys())
    dif_forma_R = max(dif_forma_R, float(np.abs(off_antes[idx] - off_depois[idx]).max()))
    dif_forma_fora = max(dif_forma_fora, float(np.abs(antes_k[k][fora] - now[fora]).max()))
mov = np.array([np.linalg.norm(delta[j]) for j in novo]) * 1000
colapsadas = sum(1 for x in e_antes if e_depois[x] < 1e-6 and e_antes[x] > 1e-6)
ratio = [min(e_depois[x] / e_antes[x], e_antes[x] / e_depois[x]) for x in e_antes if e_antes[x] > 1e-9 and e_depois[x] > 1e-9]
res = {'centro_x_mm': round(cx * 1000, 1), 'assimetria_ossos_mm': assim,
       'mao_direita_vertices': len(R), 'movidos': len(novo), 'sem_par': len(R) - len(novo),
       'deslocamento_mm_media': round(float(mov.mean()), 2), 'deslocamento_mm_max': round(float(mov.max()), 2),
       'relaxamento_dist_alvo_mm_media': round(float(dist_alvo.mean()), 2), 'relaxamento_dist_alvo_mm_max': round(float(dist_alvo.max()), 2),
       'esquerda_usada_vertices': len(set(alvo.values())), 'maior_vezes_no_mesmo_vertice_esquerdo': max(collections.Counter(alvo.values()).values()),
       'arestas_da_mao_comparadas': len(ratio), 'arestas_coladas_a_zero': colapsadas,
       'arestas_pior_proporcao': round(float(min(ratio)), 3), 'arestas_mediana_proporcao': round(float(np.median(ratio)), 3),
       'fora_da_mao_max_mudanca': dif_fora, 'vertices_com_pesos_diferentes': dif_pesos,
       'formas_offset_da_mao_max_mudanca': dif_forma_R, 'formas_fora_da_mao_max_mudanca': dif_forma_fora, 'formas': len(keys)}
json.dump(res, open(SAIDA, 'w'), indent=1)
bpy.ops.wm.save_mainfile(filepath=COPIA)
print('MAO_OK', json.dumps(res))
