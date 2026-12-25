"""Etapa 3b: tira os pesos de braço que vazaram para o tronco.

Abaixo do fundo da axila (z < 0,912) o braço e o tronco são peças separadas da malha
(confirmado por cortes horizontais). Vértices do tronco com peso de upper_arm,
forearm, hand ou dedos são puxados pelo braço e rasgam o lado do corpo.
Esses vértices recebem os pesos dos vizinhos do tronco (interpolação
harmônica). Geometria, cauda e demais pesos ficam iguais.

Uso: blender -b <entrada> --python este.py -- <saida.blend> <rel.json>
"""
import bpy, sys, json, collections
import numpy as np
SAIDA, REL = sys.argv[sys.argv.index('--') + 1:][:2]
ob = bpy.data.objects['Kumo']; me = ob.data; NV = len(me.vertices)
gn = {g.index: g.name for g in ob.vertex_groups}; NG = len(gn)
co = np.array([v.co for v in me.vertices]); ZAP = 0.912  # logo abaixo do ponto onde braço e tronco se unem (D 0,912, E 0,917)
BRACO = ('upper_arm', 'forearm', 'hand', 'dedo', 'polegar', 'metacarpo')
W = np.zeros((NV, NG))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
W0 = W.copy()
cauda = [i for i, n in gn.items() if n.startswith('tail_')]
# peças abaixo da axila
viz = collections.defaultdict(list)
for e in me.edges:
    a, b = e.vertices; viz[a].append(b); viz[b].append(a)
comp = -np.ones(NV, int); k = 0
for v in range(NV):
    if co[v, 2] >= ZAP or comp[v] >= 0: continue
    st = [v]; comp[v] = k
    while st:
        x = st.pop()
        for y in viz[x]:
            if co[y, 2] < ZAP and comp[y] < 0: comp[y] = k; st.append(y)
    k += 1
tronco = collections.Counter(comp[comp >= 0]).most_common(1)[0][0]
gb = [i for i, n in gn.items() if n.startswith(BRACO)]
A = np.where((comp == tronco) & (W[:, gb].sum(1) > 1e-4))[0]
assert not (W[A][:, cauda] > 0).any(), 'vazamento encostado na cauda'
antes = {gn[i]: [int((W[A, i] > 1e-4).sum()), round(float(W[A, i].max()), 3)] for i in gb if (W[A, i] > 1e-4).any()}
# interpolação harmônica (vetorial) dentro do tronco, com bordas fixas nos vizinhos sem vazamento
emA = np.zeros(NV, bool); emA[A] = True
W[A] = 0
for _ in range(2000):
    for i in A:
        nb = [j for j in viz[i] if comp[j] == tronco or co[j, 2] >= ZAP]
        W[i] = W[nb].mean(0)
for i in A:
    w = W[i].copy(); w[gb] = 0
    o = np.argsort(w)[::-1]; w[o[4:]] = 0; W[i] = w / w.sum()
for i in A:
    for gidx in range(NG):
        vg = ob.vertex_groups[gidx]
        if W[i, gidx] > 1e-5: vg.add([int(i)], float(W[i, gidx]), 'REPLACE')
        elif W0[i, gidx] > 0: vg.remove([int(i)])
R = {'vertices_corrigidos': int(len(A)), 'pesos_de_braco_no_tronco_antes': antes,
     'depois_osso_de_braco_no_tronco': int((W[comp == tronco][:, gb] > 1e-4).sum()),
     'z_dos_vertices': [round(float(co[A, 2].min()), 3), round(float(co[A, 2].max()), 3)],
     'x_dos_vertices': [round(float(co[A, 0].min()), 3), round(float(co[A, 0].max()), 3)],
     'cauda_igual': bool(np.array_equal(W0[:, cauda], W[:, cauda])),
     'outros_vertices_iguais': bool(np.array_equal(np.delete(W0, A, 0), np.delete(W, A, 0)))}
soma = np.array([sum(g.weight for g in v.groups) for v in me.vertices])
R['soma_min_max'] = [round(float(soma.min()), 4), round(float(soma.max()), 4)]
R['max_ossos'] = int(max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices))
assert R['cauda_igual'] and R['outros_vertices_iguais'] and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01 and R['max_ossos'] <= 4, R
json.dump({'indices': A.tolist()}, open(REL.replace('.json', '_vertices.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(R, open(REL, 'w'), indent=1); print('E3B_OK', R)
