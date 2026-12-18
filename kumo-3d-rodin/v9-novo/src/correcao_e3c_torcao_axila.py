"""Etapa 3c: o lado do corpo sob a axila direita passa a seguir o peito, como o braço.

O braço direito fica quase encostado no corpo (0 a 1 cm). O braço gira com o peito (chest), mas o
lado do corpo sob a axila seguia sobretudo a coluna (spine, 0,7 a 0,8). Na torção do tronco os dois
giravam diferente e se atravessavam. Aqui o peso de spine perto da axila direita é passado para chest,
com queda suave até 0 a RAIO do fundo da axila. O lado esquerdo não tem o problema (braço mais
afastado) e não é mexido. Geometria, cauda e demais pesos ficam iguais.

Uso: blender -b <entrada> --python este.py -- <saida.blend> <rel.json>
"""
import bpy, sys, json
import numpy as np
SAIDA, REL = sys.argv[sys.argv.index('--') + 1:][:2]
ob = bpy.data.objects['Kumo']; me = ob.data; NV = len(me.vertices)
gi = {g.name: g.index for g in ob.vertex_groups}
co = np.array([v.co for v in me.vertices])
AXILA = np.array([-0.29, 0.04, 0.90]); RAIO = float(sys.argv[sys.argv.index('--') + 3]) if len(sys.argv) > sys.argv.index('--') + 3 else 0.12
def ler(n):
    w = np.zeros(NV)
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi[n]: w[v.index] = g.weight
    return w
cauda = [n for n in gi if n.startswith('tail_')]
T0 = {n: ler(n) for n in cauda}
SP, CH = ler('spine'), ler('chest')
d = np.linalg.norm(co - AXILA, axis=1); t = np.clip(1 - d / RAIO, 0, 1); f = t * t * (3 - 2 * t)
mud = np.where((f > 0) & (SP > 1e-4))[0]
assert not any((T0[n][mud] > 0).any() for n in cauda)
for i in mud:
    m = SP[i] * f[i]
    if SP[i] - m > 1e-5: ob.vertex_groups[gi['spine']].add([int(i)], float(SP[i] - m), 'REPLACE')
    else: ob.vertex_groups[gi['spine']].remove([int(i)])
    ob.vertex_groups[gi['chest']].add([int(i)], float(CH[i] + m), 'REPLACE')
cortados = 0
for i in mud:   # no máximo 4 ossos: tira o menor e renormaliza
    v = me.vertices[int(i)]; gs = sorted(((g.weight, g.group) for g in v.groups if g.weight > 1e-4), reverse=True)
    if len(gs) <= 4: continue
    tot = sum(w for w, _ in gs[:4]); cortados += 1
    for w, gidx in gs[4:]: ob.vertex_groups[gidx].remove([int(i)])
    for w, gidx in gs[:4]: ob.vertex_groups[gidx].add([int(i)], w / tot, 'REPLACE')
soma = np.array([sum(g.weight for g in v.groups) for v in me.vertices])
R = {'vertices_mudados': int(len(mud)), 'cortados_para_4_ossos': cortados, 'raio_m': RAIO, 'spine_passado_para_chest_max': round(float((SP * f).max()), 3),
     'cauda_igual': all(np.array_equal(T0[n], ler(n)) for n in cauda), 'soma_min_max': [round(float(soma.min()), 4), round(float(soma.max()), 4)],
     'max_ossos': int(max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices))}
assert R['cauda_igual'] and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01 and R['max_ossos'] <= 4, R
json.dump({'indices': mud.tolist()}, open(REL.replace('.json', '_vertices.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA); json.dump(R, open(REL, 'w'), indent=1); print('E3C_OK', R)
