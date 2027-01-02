"""Confere se a mão esquerda espelha a direita (só leitura). blender -b <e1e11.blend> --python src/mao_espelho/analisar.py -- <saida.json>
Mão = vértices cujo grupo dominante é de mão, dedo, metacarpo ou polegar. Para cada combinação de sinais nos eixos locais do osso, leva a mão esquerda para o lado direito e mede a distância até a mão direita (mm)."""
import bpy, sys, json, itertools, numpy as np; from mathutils import Matrix, Vector; from mathutils.kdtree import KDTree
OUT = sys.argv[sys.argv.index('--') + 1]; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; gn = {g.index: g.name for g in ob.vertex_groups}; MAO = ('hand', 'metacarpo', 'dedo', 'polegar')
def dono(v):
    ws = [(g.weight, gn[g.group]) for g in v.groups if gn[g.group].startswith(MAO)]
    return max(ws)[1] if ws else ''
D = {v.index: dono(v) for v in me.vertices}
def mao(l): return [i for i, n in D.items() if n.endswith('.' + l)]
L, R = mao('L'), mao('R'); X = {i: np.array(me.vertices[i].co[:]) for i in L + R}
print('vertices L/R:', len(L), len(R)); print('grupos L:', sorted({D[i] for i in L})); print('grupos R:', sorted({D[i] for i in R}))
bones = {n: rig.data.bones[n] for n in set(D.values()) if n}
Mb = {n: Matrix(b.matrix_local) for n, b in bones.items()}
kd = KDTree(len(R)); [kd.insert(Vector(X[i]), k) for k, i in enumerate(R)]; kd.balance()
res = []
for s in itertools.product((1, -1), repeat=3):
    S = Matrix.Diagonal((*s, 1)); err = []
    for i in L:
        n = D[i]; nr = n[:-2] + '.R'
        if nr not in Mb: err.append(99); continue
        p = Mb[n].inverted() @ Vector(X[i]); q = Mb[nr] @ (S @ p) if False else Mb[nr] @ (Matrix.Diagonal((*s, 1)) @ p)
        err.append(kd.find(q)[2])
    res.append((float(np.mean(err)) * 1000, s, float(np.max(err)) * 1000))
for r in sorted(res): print('sinais', r[1], 'erro médio mm', round(r[0], 2), 'pior', round(r[2], 2))
json.dump(sorted(res), open(OUT, 'w'))
print('ANALISE_OK')
