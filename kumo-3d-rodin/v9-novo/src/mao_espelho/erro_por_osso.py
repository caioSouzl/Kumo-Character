"""Onde a mão esquerda espelhada erra em relação à direita, por osso (só leitura). blender -b <e1e11.blend> --python src/mao_espelho/erro_por_osso.py -- <saida.json>
Espelho: no sistema local de cada osso, o osso esquerdo é levado para o direito com o sinal (1,1,1) (o melhor da análise). Erro = distância até o vértice mais próximo da mão direita (mm)."""
import bpy, sys, json, numpy as np; from mathutils import Matrix, Vector; from mathutils.kdtree import KDTree
OUT = sys.argv[sys.argv.index('--') + 1]; ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; gn = {g.index: g.name for g in ob.vertex_groups}; MAO = ('hand', 'metacarpo', 'dedo', 'polegar')
def dono(v):
    ws = [(g.weight, gn[g.group]) for g in v.groups if gn[g.group].startswith(MAO)]
    return max(ws)[1] if ws else ''
D = {v.index: dono(v) for v in me.vertices}; L = [i for i, n in D.items() if n.endswith('.L')]; R = [i for i, n in D.items() if n.endswith('.R')]
kd = KDTree(len(R)); [kd.insert(Vector(me.vertices[i].co), k) for k, i in enumerate(R)]; kd.balance()
Mb = {n: Matrix(rig.data.bones[n].matrix_local) for n in set(D.values()) if n}; out = {}
for i in L:
    n = D[i]; nr = n[:-2] + '.R'
    if nr not in Mb: continue
    q = Mb[nr] @ (Mb[n].inverted() @ Vector(me.vertices[i].co)).__class__(((-1 if False else 1) * 0,)) if False else Mb[nr] @ (Matrix.Diagonal((1, 1, 1, 1)) @ (Mb[n].inverted() @ Vector(me.vertices[i].co)))
    e = kd.find(q)[2] * 1000; out.setdefault(n, []).append(round(e, 1))
res = {n: [round(float(np.mean(v)), 1), round(float(np.max(v)), 1), len(v)] for n, v in sorted(out.items())}
for n, v in res.items(): print(n, 'média, pior, vértices:', v)
json.dump(res, open(OUT, 'w'), indent=1); print('ERRO_OK')
