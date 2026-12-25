"""Etapa 3: pescoço. Campo harmônico na superfície entre o tronco (t=0) e a casca da cabeça (t=1); só a soma de
chest + neck + head de cada vértice é redistribuída (ombros, mandíbula, pálpebras… ficam iguais). O peso de `head`
que vazava para o tronco e os ombros volta para chest/neck. Malha e cauda intocadas.
blender -b <e2.blend> --python src/correcao_e3_pescoco.py -- <saida.blend> <relatorio.json>"""
import bpy, sys, json
import numpy as np

a = sys.argv[sys.argv.index('--') + 1:]; SAIDA, REL = a[0], a[1]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data
NV = len(me.vertices); CO = np.array([v.co[:] for v in me.vertices])
gi = {g.name: g.index for g in ob.vertex_groups}
def ler(n):
    w = np.zeros(NV); i = gi[n]
    for v in me.vertices:
        for g in v.groups:
            if g.group == i: w[v.index] = g.weight
    return w
def escrever(n, w, idx):
    g = ob.vertex_groups[n]
    for k in idx:
        if w[k] > 1e-5: g.add([int(k)], float(w[k]), 'REPLACE')
        else: g.remove([int(k)])
TAIL0 = {n: ler(n) for n in gi if n.startswith('tail_')}
E = np.array([e.vertices[:] for e in me.edges]); viz = [[] for _ in range(NV)]
for i, j in E: viz[i].append(j); viz[j].append(i)
deg = np.array([len(v) for v in viz]); src = np.concatenate([[i] * len(v) for i, v in enumerate(viz)]); dst = np.concatenate(viz)
sst = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))

CH, NK, HD = ler('chest'), ler('neck'), ler('head')
eixo = np.array(rig.data.bones['neck'].head_local)[:2]
z = CO[:, 2]; rad = np.linalg.norm(CO[:, :2] - eixo, axis=1)
budget = CH + NK + HD
Z0, Z1 = 1.00, 1.19
nucleo_cabeca = (z >= Z1) | ((rad >= 0.26) & (z >= 1.12))
nucleo_tronco = z < Z0
livre = ~nucleo_cabeca & ~nucleo_tronco & (budget > 1e-4)
t = np.where(nucleo_cabeca, 1.0, 0.0); t[livre] = np.clip((z[livre] - Z0) / (Z1 - Z0), 0, 1)
for _ in range(3000):
    s = np.bincount(src, weights=t[dst], minlength=NV) / np.maximum(deg, 1); t = np.where(livre, s, t)
mud = (livre | (nucleo_tronco & (HD > 0)) | (nucleo_cabeca & (z < 1.35) & (budget > 1e-4))) & (budget > 1e-4)
ch_n = budget * (1 - sst(0.0, 0.55, t)); hd_n = budget * sst(0.40, 1.0, t); nk_n = budget - ch_n - hd_n
nk_n = np.maximum(nk_n, 0); hd_n = budget - ch_n - nk_n
antes = {'head_no_tronco_z<1': int(((HD > 0.05) & (z < Z0)).sum()), 'vertices_dominados_por_neck': int(((NK >= CH) & (NK >= HD) & (NK > 0)).sum())}
for n, w in (('chest', ch_n), ('neck', nk_n), ('head', hd_n)):
    base = {'chest': CH, 'neck': NK, 'head': HD}[n].copy(); base[mud] = w[mud]; escrever(n, base, np.where(mud)[0])
# no máximo 4 ossos por vértice (o glTF e o three.js só levam 4); vértices da cauda nunca são tocados
cortados = 0
for v in me.vertices:
    gs = [(g.weight, g.group) for g in v.groups if g.weight > 1e-4]
    if len(gs) <= 4 or any(ob.vertex_groups[gidx].name.startswith('tail_') for _, gidx in gs): continue
    gs.sort(reverse=True); fica = gs[:4]; tot = sum(w for w, _ in fica)
    for w, gidx in gs[4:]: ob.vertex_groups[gidx].remove([v.index])
    for w, gidx in fica: ob.vertex_groups[gidx].add([v.index], w / tot, 'REPLACE')
    cortados += 1
CH2, NK2, HD2 = ler('chest'), ler('neck'), ler('head')
R = {'vertices_refeitos': int(mud.sum()), 'cortados_para_4_ossos': cortados, 'antes': antes,
     'depois': {'head_no_tronco_z<1': int(((HD2 > 0.05) & (z < Z0)).sum()), 'vertices_dominados_por_neck': int(((NK2 >= CH2) & (NK2 >= HD2) & (NK2 > 0)).sum())}}
soma = np.zeros(NV)
for v in me.vertices: soma[v.index] = sum(g.weight for g in v.groups)
R['soma_min_max'] = [round(float(soma.min()), 4), round(float(soma.max()), 4)]
R['cauda_igual'] = all(np.array_equal(TAIL0[n], ler(n)) for n in TAIL0)
R['max_ossos'] = int(max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices))
assert R['cauda_igual'] and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01, R
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(R, open(REL, 'w'), indent=1); print('E3_OK', R)
