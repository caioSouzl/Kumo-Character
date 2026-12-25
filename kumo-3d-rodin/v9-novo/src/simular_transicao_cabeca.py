"""Simulação (não aplicar): alarga a passagem de neck para head no pescoço.
A etapa 3 deixou essa passagem com 1 a 3 cm de altura (head vai de 0,1 a 0,9 entre z 1,14 e 1,17).
Aqui, só na coluna do pescoço (raio < 16 cm do eixo, sumindo até 20 cm; z de 1,05 a 1,18), a soma neck + head
de cada vértice é repartida de novo: head = soma × suave(Z0 → Z1), neck = o resto.
- chest, ombros, mandíbula, pálpebras e todo o resto ficam iguais: a cabeça não ganha peso no tronco
  nem tira peso do peito;
- nada de head abaixo de Z0 (Z0 ≥ 1,07, acima da base do pescoço em 1,06);
- a parte de baixo da cabeça (raio ≥ 20 cm) não muda;
- onde o ombro pesa (≥ 0,25) a mudança some, e head não entra num vértice que já tem 4 ossos.
blender -b <entrada.blend> --python src/simular_transicao_cabeca.py -- <Z0> <Z1> <saida.blend> <relatorio.json>"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]; Z0, Z1, SAIDA, REL = float(a[0]), float(a[1]), a[2], a[3]
assert Z0 >= 1.07 and Z1 > Z0
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
CO = np.array([v.co[:] for v in me.vertices]); gi = {g.name: g.index for g in ob.vertex_groups}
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
sst = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
W0 = {n: ler(n) for n in gi}
NK, HD = W0['neck'], W0['head']; NH = NK + HD
eixo = np.array(rig.data.bones['neck'].head_local)[:2]; r = np.linalg.norm(CO[:, :2] - eixo, axis=1); z = CO[:, 2]
m = (1 - sst(0.16, 0.20, r)) * sst(1.04, 1.06, z) * (1 - sst(1.17, 1.19, z)) * (NH > 1e-4)
E = np.array([e.vertices[:] for e in me.edges]); s_ = np.concatenate([E[:, 0], E[:, 1]]); d_ = np.concatenate([E[:, 1], E[:, 0]])
deg = np.bincount(s_, minlength=NV)
for _ in range(3): m = 0.5 * m + 0.5 * np.bincount(s_, weights=m[d_], minlength=NV) / np.maximum(deg, 1)
ombro0 = np.maximum(W0['shoulder.L'], W0['shoulder.R'])
m *= (NH > 1e-4) * (z >= Z0 - 0.02) * (1 - sst(0.10, 0.25, ombro0))   # onde o ombro pesa, nada muda
# head não entra em vértice que já tem 4 ossos sem head (seria o 5º)
nos0 = sum((w > 1e-4).astype(int) for w in W0.values())
cheio = (nos0 >= 4) & (HD <= 1e-4); m[cheio] = 0
hd = HD + m * (NH * sst(Z0, Z1, z) - HD)
hd[z < Z0] = np.minimum(hd[z < Z0], HD[z < Z0])     # abaixo de Z0 head nunca cresce
nk = NH - hd
mud = np.where(np.abs(hd - HD) > 1e-4)[0]
escrever('head', hd, mud); escrever('neck', nk, mud)
W1 = {n: ler(n) for n in gi}
soma = sum(W1.values()); nos = sum((w > 1e-4).astype(int) for w in W1.values())
ombro = np.maximum(W1['shoulder.L'], W1['shoulder.R'])
def faixa(w, lado):
    d = CO[:, :2] - eixo; ang = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360
    sel = {'frente': (ang < 30) | (ang > 330), 'tras': (ang > 150) & (ang < 210)}[lado] & (r < 0.16) & (z > 1.0) & (z < 1.25)
    zs, h = z[sel], w[sel] / np.maximum(NH[sel] + W1['chest'][sel], 1e-6)
    return [round(float(zs[h > 0.1].min()), 3), round(float(zs[h < 0.9].max()), 3)]
R = {'Z0': Z0, 'Z1': Z1, 'vertices_mudados': int(len(mud)), 'vertices_ja_com_4_ossos_sem_head_pulados': int(((cheio) & (NH > 1e-4) & (z > Z0) & (z < 1.18) & (r < 0.2)).sum()),
     'so_neck_head_mudaram': all(np.array_equal(W0[n], W1[n]) for n in gi if n not in ('neck', 'head')),
     'cauda_igual': all(np.array_equal(W0[n], W1[n]) for n in gi if n.startswith('tail_')),
     'soma_min_max': [round(float(soma.min()), 4), round(float(soma.max()), 4)], 'max_ossos': int(nos.max()),
     'head_abaixo_de_z_1.06': int((W1['head'][z < 1.06] > 0.01).sum()),
     'head_onde_o_ombro_domina': {'antes': int(((HD > 0.01) & (ombro > NH)).sum()), 'depois': int(((W1['head'] > 0.01) & (ombro > W1['neck'] + W1['head'])).sum())},
     'head_no_tronco_z<1.00': int((W1['head'][z < 1.0] > 0.01).sum()),
     'faixa_head_0.1_a_0.9': {'frente': {'antes': faixa(HD, 'frente'), 'depois': faixa(W1['head'], 'frente')},
                              'tras': {'antes': faixa(HD, 'tras'), 'depois': faixa(W1['head'], 'tras')}}}
assert R['so_neck_head_mudaram'] and R['cauda_igual'] and R['head_abaixo_de_z_1.06'] == 0 and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01 and R['max_ossos'] <= 4, R
json.dump({'indices': [int(k) for k in mud]}, open(REL.replace('.json', '_vertices.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA); json.dump(R, open(REL, 'w'), indent=1); print('TRANS_OK', json.dumps(R))
