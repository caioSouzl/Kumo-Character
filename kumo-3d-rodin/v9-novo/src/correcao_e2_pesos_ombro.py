"""Etapa 2: pesos do ombro refeitos por um campo harmônico sobre a superfície da malha (como o Bone Heat do Blender,
mas só na região do ombro). Em cada vértice da região, só a soma de chest + shoulder.X + upper_arm.X é redistribuída:
os outros ossos (pescoço, cabeça, coluna, antebraço, cauda…) ficam com o mesmo peso. Malha e cauda intocadas.
blender -b <e1.blend> --python src/correcao_e2_pesos_ombro.py -- <saida.blend> <relatorio.json>"""
import bpy, sys, json, math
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
# vizinhos pela malha (arestas)
E = np.array([e.vertices[:] for e in me.edges]); viz = [[] for _ in range(NV)]
for i, j in E: viz[i].append(j); viz[j].append(i)
deg = np.array([len(v) for v in viz]); src = np.concatenate([[i] * len(v) for i, v in enumerate(viz)]); dst = np.concatenate(viz)

def harmonico(fix0, fix1, livre, it=3000):
    t = np.where(fix1, 1.0, 0.0); t[livre] = 0.5
    for _ in range(it):
        s = np.bincount(src, weights=t[dst], minlength=NV) / np.maximum(deg, 1)
        t = np.where(livre, s, t)
    return t
sst = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
R = {}
CH = ler('chest')
for s in 'LR':
    b = rig.data.bones[f'upper_arm.{s}']; P = np.array(b.head_local); T = np.array(b.tail_local); L = np.linalg.norm(T - P); d = (T - P) / L
    proj = (CO - P) @ d; rad = np.linalg.norm((CO - P) - proj[:, None] * d, axis=1)
    UA, SH, FA, HA = ler(f'upper_arm.{s}'), ler(f'shoulder.{s}'), ler(f'forearm.{s}'), ler(f'hand.{s}')
    braco = UA + FA + HA
    rarm = 0.068
    nucleo_braco = (proj >= 0.40 * L) & (rad <= 1.6 * rarm) & (braco > 0.5)
    perto = np.linalg.norm(CO - P, axis=1) < 2.3 * rarm
    budget = CH + SH + UA
    livre = (perto | (budget > 0) & (UA > 0)) & ~nucleo_braco & (budget > 1e-4)
    livre &= np.linalg.norm(CO - P, axis=1) < 3.2 * rarm       # não vai longe no tronco
    fix1 = nucleo_braco; fix0 = ~livre & ~fix1
    t = harmonico(fix0, fix1, livre)
    mud = (livre | fix1) & (budget > 1e-4)
    ua_n = budget * sst(0.30, 0.80, t)
    resto = budget - ua_n
    proporcao_sh = np.where(SH + CH > 1e-6, SH / np.maximum(SH + CH, 1e-9), 0.5)
    alvo_sh = np.maximum(proporcao_sh, sst(0.0, 0.45, t))      # o ombro (clavícula) assume a região de transição
    sh_n = resto * alvo_sh; ch_n = resto - sh_n
    antes = {'upper_arm_no_tronco': int(((UA > 0.05) & (rad > 1.8 * rarm) & (proj < 0.3 * L)).sum())}
    UA2, SH2 = UA.copy(), SH.copy(); UA2[mud] = ua_n[mud]; SH2[mud] = sh_n[mud]; CH[mud] = ch_n[mud]
    escrever(f'upper_arm.{s}', UA2, np.where(mud)[0]); escrever(f'shoulder.{s}', SH2, np.where(mud)[0]); escrever('chest', CH, np.where(mud)[0])
    R[s] = {'vertices_refeitos': int(mud.sum()), 'nucleo_braco': int(fix1.sum()), 'livres': int(livre.sum()), 'antes': antes,
            'depois': {'upper_arm_no_tronco': int(((UA2 > 0.05) & (rad > 1.8 * rarm) & (proj < 0.3 * L)).sum())}}
# garantias: soma 1, cauda igual, malha igual
soma = np.zeros(NV)
for v in me.vertices: soma[v.index] = sum(g.weight for g in v.groups)
R['soma_min_max'] = [round(float(soma.min()), 4), round(float(soma.max()), 4)]
R['cauda_igual'] = all(np.array_equal(TAIL0[n], ler(n)) for n in TAIL0)
R['max_ossos'] = int(max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices))
assert R['cauda_igual'] and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01, R
bpy.ops.wm.save_as_mainfile(filepath=SAIDA)
json.dump(R, open(REL, 'w'), indent=1); print('E2_OK', R)
