"""Etapa 4b: pesos do cotovelo esquerdo (upper_arm.L x forearm.L). Análise própria do lado esquerdo.

Diferenças medidas no lado E (não copiadas do D):
- a etapa 1 moveu o pivô do cotovelo E 32 mm (o D, 46 mm); a faixa atual tem 160 mm (2,1 x o raio de 75 mm);
- em repouso o braço E já dobra 14,5° (o D, 6,3°), então o plano bissetor é outro;
- o cotovelo E fica mais perto do corpo: abaixo de z 0,917 a peça do braço ainda encosta no tronco.
  Ela só se separa abaixo de z 0,915 (412 vértices), e a semente é o vértice com mais peso de forearm.L.
LARGURA e DESLOC são escolhidos pelos testes do lado E. Aqui a transição é refeita em
volta do pivô novo: plano bissetor entre o braço e o antebraço, faixa de LARGURA x raio, centro
deslocado DESLOC x raio para o lado do antebraço. Só muda a partilha entre upper_arm.L e forearm.L
(a soma dos dois em cada vértice fica igual); mão, ombro, peito e todo o resto ficam iguais.
Só vértices da peça do braço direito (abaixo do fundo da axila), dentro da ZONA ao longo do braço,
que cobre toda a faixa antiga (de -16 a +16 cm).

Uso: blender -b <entrada> --python este.py -- <saida.blend> <rel.json> [LARGURA] [DESLOC]
"""
import bpy, sys, json, collections
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
SAIDA, REL = a[0], a[1]; LARGURA = float(a[2]) if len(a) > 2 else 1.0; DESLOC = float(a[3]) if len(a) > 3 else 0.0
ZONA, ZAP, RAIO = (0.19, 0.21), 0.915, 0.0752   # zona: do plano bissetor, 19 cm para o braço e 21 cm para o antebraço; raio do cotovelo E medido na auditoria
ob = bpy.data.objects['Kumo']; me = ob.data; rig = bpy.data.objects['Kumo_Rig']; NV = len(me.vertices)
gi = {g.name: g.index for g in ob.vertex_groups}
co = np.array([v.co for v in me.vertices])
def ler(n):
    w = np.zeros(NV)
    for v in me.vertices:
        for g in v.groups:
            if g.group == gi[n]: w[v.index] = g.weight
    return w
UA, FA = ler('upper_arm.L'), ler('forearm.L')
cauda = [n for n in gi if n.startswith('tail_')]; T0 = {n: ler(n) for n in cauda}
mw = rig.matrix_world; bu, bf = rig.data.bones['upper_arm.L'], rig.data.bones['forearm.L']
J = np.array(mw @ bf.head_local); du = np.array(mw @ bu.tail_local) - np.array(mw @ bu.head_local); df = np.array(mw @ bf.tail_local) - J
du /= np.linalg.norm(du); df /= np.linalg.norm(df); n = du + df; n /= np.linalg.norm(n)
# peça do braço esquerdo: componente abaixo de ZAP que contém o vértice com mais forearm.L
viz = collections.defaultdict(list)
for e in me.edges:
    x, y = e.vertices; viz[x].append(y); viz[y].append(x)
ini = int(np.argmax(FA - (co[:, 2] >= ZAP) * 9)); peca = {ini}; st = [ini]
while st:
    x = st.pop()
    for y in viz[x]:
        if co[y, 2] < ZAP and y not in peca: peca.add(y); st.append(y)
peca = np.array(sorted(peca)); assert len(peca) < 600, len(peca)
s = (co - J) @ n                                     # distância com sinal ao plano bissetor
B = 0.5 * LARGURA * RAIO; c = DESLOC * RAIO
t = np.clip((s - (c - B)) / (2 * B), 0, 1); t = t * t * (3 - 2 * t)
bud = UA + FA
zona = np.zeros(NV, bool); zona[peca] = True; zona &= (s > -ZONA[0]) & (s < ZONA[1]) & (bud > 1e-4)
idx = np.where(zona)[0]
UA2, FA2 = UA.copy(), FA.copy(); UA2[idx] = bud[idx] * (1 - t[idx]); FA2[idx] = bud[idx] * t[idx]
for nome, w0, w1 in (('upper_arm.L', UA, UA2), ('forearm.L', FA, FA2)):
    g = ob.vertex_groups[gi[nome]]
    for i in idx:
        if w1[i] > 1e-5: g.add([int(i)], float(w1[i]), 'REPLACE')
        elif w0[i] > 0: g.remove([int(i)])
# salto na borda da zona: maior diferença de forearm.L numa aresta que cruza a borda
borda = max([abs(FA2[x] - FA2[y]) - abs(FA[x] - FA[y]) for e in me.edges for x, y in [e.vertices] if zona[x] != zona[y]] or [0])   # quanto o salto cresceu
soma = np.array([sum(g.weight for g in v.groups) for v in me.vertices])
faixa = idx[(FA2[idx] > 0.1 * bud[idx]) & (FA2[idx] < 0.9 * bud[idx])]
R = {'largura_x_raio': LARGURA, 'deslocamento_x_raio': DESLOC, 'vertices_na_zona': int(len(idx)),
     'faixa_antes_mm': round(float(np.ptp(s[np.where(zona & (FA > 0.1 * bud) & (FA < 0.9 * bud))[0]]) * 1000), 1),
     'faixa_depois_mm': round(float(np.ptp(s[faixa]) * 1000), 1) if len(faixa) else 0, 'salto_novo_na_borda': round(float(borda), 3),
     'cauda_igual': all(np.array_equal(T0[k], ler(k)) for k in cauda), 'soma_min_max': [round(float(soma.min()), 4), round(float(soma.max()), 4)],
     'max_ossos': int(max(sum(1 for g in v.groups if g.weight > 1e-4) for v in me.vertices)),
     'fora_da_zona_igual': bool(np.array_equal(np.delete(UA, idx), np.delete(ler('upper_arm.L'), idx)) and np.array_equal(np.delete(FA, idx), np.delete(ler('forearm.L'), idx)))}
assert R['cauda_igual'] and R['fora_da_zona_igual'] and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01 and R['max_ossos'] <= 4, R
json.dump({'indices': idx.tolist()}, open(REL.replace('.json', '_vertices.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA); json.dump(R, open(REL, 'w'), indent=1); print('E4B_OK', R)
