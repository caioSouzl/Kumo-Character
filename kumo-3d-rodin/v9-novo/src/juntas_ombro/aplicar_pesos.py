"""Grava pesos de uma variante numa CÓPIA do arquivo aberto (o arquivo aberto nunca é salvo).
blender -b V9-O/correcao/kumo_v9_O_corrigido_e1e6.blend --python src/juntas_ombro/aplicar_pesos.py -- <pesos.npz> <copia.blend>
  pesos.npz: W (vértices × grupos) e gnomes (nome de cada coluna, a ordem do conferir).
  Só os vértices cuja linha difere são tocados; peso 0 tira o vértice do grupo. Confere a releitura antes de salvar."""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; Z = np.load(a[0]); OUT = os.path.abspath(a[1])
ATUAL = os.path.abspath(bpy.data.filepath)
assert OUT != ATUAL, 'a cópia não pode ter o nome do arquivo aberto'
ob = bpy.data.objects['Kumo']; me = ob.data; G = ob.vertex_groups; NG = len(G)
nomes = list(Z['gnomes']); assert sorted(nomes) == sorted(g.name for g in G) and len(nomes) == NG
W = Z['W'][:, [nomes.index(g.name) for g in G]]   # colunas na ordem dos grupos do objeto
assert W.shape == (len(me.vertices), NG)
def ler():
    A = np.zeros((len(me.vertices), NG))
    for v in me.vertices:
        for g in v.groups: A[v.index, g.group] = g.weight
    return A
W0 = ler(); mud = np.where(np.abs(W - W0).max(1) > 1e-6)[0]
for v in mud:
    for g in range(NG):
        if abs(W[v, g] - W0[v, g]) <= 1e-6: continue
        if W[v, g] > 0: G[g].add([int(v)], float(W[v, g]), 'REPLACE')
        else: G[g].remove([int(v)])
W1 = ler(); err = float(np.abs(W1 - W).max())
assert err < 1e-6, err
fora = np.setdiff1d(np.arange(len(W)), mud); assert np.array_equal(W1[fora], W0[fora])
bpy.ops.wm.save_as_mainfile(filepath=OUT, copy=True, compress=True)
print('PESOS_OK', len(mud), 'vertices', 'erro', err)
