"""Simulação (não aplicar): variantes da passagem pescoço → peito, sempre numa cópia do e1e5.
Diagnóstico: quando o pescoço gira, o que se move é neck + head; o que fica é chest + ombros. No e1e5 essa troca
acontece em 3 a 10 cm de altura (no V9-O original, 6 a 14 cm), perto do alto do pescoço.

pesos <Z0> <Z1> <a|b>
  Na base do pescoço, dos lados e atrás (a frente, a garganta, fica igual), a parte que se move passa a subir
  suave de Z0 a Z1: movel = max(movel_atual, suave(Z0, Z1, z)). Só neck ganha; head não muda.
    a  só chest cede peso (ombros iguais; os braços não mudam)
    b  chest cede primeiro, depois os ombros (mexe no ombro: conferir os braços)
pesos <Zb> <Rmax> h|hc
  A parte que se move é refeita como campo harmônico na coluna do pescoço (z ≥ Zb, raio ≤ Rmax), presa nos valores
  atuais em volta (embaixo, na cabeça, na frente, no braço).
    h   chest e ombros cedem na proporção atual (muda os ombros: toda animação com ombro posado muda)
    hc  só chest e neck trocam entre si; ombros iguais. Só o giro do pescoço muda a deformação
  Malha, UVs, repouso, cauda e head iguais; soma = 1; no máximo 4 ossos por vértice.
pivo <dy> <dz>
  Só para diagnóstico: move a cabeça do osso neck (o pivô) dy, dz metros. Pesos iguais; neck é desligado de chest
  para chest não mudar. Muda o esqueleto e o jeito que as animações ficam: não é candidato a correção.
blender -b <e1e5.blend> --python src/simular_pescoco_peito.py -- <pesos|pivo> <p1> <p2> [<a|b>] <saida.blend> <relatorio.json>"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
MODO = a[0]
ob = bpy.data.objects['Kumo']; rig = bpy.data.objects['Kumo_Rig']; me = ob.data; NV = len(me.vertices)
R = {'modo': MODO}
if MODO == 'pivo':
    dy, dz = float(a[1]), float(a[2]); SAIDA, REL = a[3], a[4]
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    eb = rig.data.edit_bones['neck']; eb.use_connect = False; eb.head.y += dy; eb.head.z += dz
    R.update({'dy': dy, 'dz': dz, 'neck_cabeca': [round(x, 4) for x in eb.head], 'chest_ponta': [round(x, 4) for x in rig.data.edit_bones['chest'].tail]})
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.wm.save_as_mainfile(filepath=SAIDA); json.dump(R, open(REL, 'w'), indent=1); print('SIM_OK', R); sys.exit()
Z0, Z1, VAR, SAIDA, REL = float(a[1]), float(a[2]), a[3], a[4], a[5]
CO = np.array([v.co[:] for v in me.vertices]); gi = {g.name: g.index for g in ob.vertex_groups}; inv = {i: n for n, i in gi.items()}
W0 = {n: np.zeros(NV) for n in gi}
for v in me.vertices:
    for g in v.groups: W0[inv[g.group]][v.index] = g.weight
def escrever(n, w, idx):
    g = ob.vertex_groups[n]
    for k in idx:
        if w[k] > 1e-5: g.add([int(k)], float(w[k]), 'REPLACE')
        else: g.remove([int(k)])
sst = lambda e0, e1, x: np.clip((x - e0) / (e1 - e0), 0, 1) ** 2 * (3 - 2 * np.clip((x - e0) / (e1 - e0), 0, 1))
CH, NK, HD = W0['chest'], W0['neck'], W0['head']; SL, SR = W0['shoulder.L'], W0['shoulder.R']
base = CH + NK + HD + SL + SR
eixo = np.array(rig.data.bones['neck'].head_local)[:2]; d = CO[:, :2] - eixo; r = np.linalg.norm(d, axis=1); z = CO[:, 2]
ang = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) % 360; frontal = np.minimum(ang, 360 - ang)   # 0 = frente, 180 = trás
E = np.array([e.vertices[:] for e in me.edges]); s_ = np.concatenate([E[:, 0], E[:, 1]]); d_ = np.concatenate([E[:, 1], E[:, 0]])
deg = np.bincount(s_, minlength=NV)
mov0 = (NK + HD) / np.maximum(base, 1e-6)
nos0 = sum((w > 1e-4).astype(int) for w in W0.values())
if VAR in ('h', 'hc'):
    # harmonica <Zb> <Rmax>: a parte que se move é refeita como campo harmônico (média dos vizinhos, peso 1/comprimento)
    # dentro da coluna do pescoço; fica fixa (valor atual) abaixo de Zb, acima de z 1,15 ou onde head ≥ 0,3,
    # na frente (ângulo < 30°), fora do raio Rmax e onde há braço (upper_arm). Chest e ombros cedem na proporção atual.
    Zb, Rmax = Z0, Z1
    braco = sum(W0[n] for n in gi if n.startswith('upper_arm')) > 1e-4
    livre = (z >= Zb) & (z <= 1.15) & (HD < 0.3) & (frontal >= 30) & (r <= Rmax) & ~braco & (base > 0.5)
    L = np.linalg.norm(CO[E[:, 0]] - CO[E[:, 1]], axis=1); w_ = np.concatenate([1 / L, 1 / L])
    sw = np.bincount(s_, weights=w_, minlength=NV)
    M = mov0.copy()
    for _ in range(4000):
        nb = np.bincount(s_, weights=w_ * M[d_], minlength=NV) / np.maximum(sw, 1e-9)
        M[livre] = nb[livre]
    M = np.maximum(M, HD / np.maximum(base, 1e-6))            # head não muda: a parte que se move não cai abaixo dela
    nk = np.where(livre, M * base - HD, NK)
    nk[livre & (nos0 >= 4) & (NK <= 1e-4)] = 0                 # neck não entra como 5º osso
    if VAR == 'h':
        est0 = CH + SL + SR; est1 = base - HD - nk; fr = np.where(est0 > 1e-9, est1 / np.maximum(est0, 1e-9), 1)
        ch, sl, sr = np.where(livre, CH * fr, CH), np.where(livre, SL * fr, SL), np.where(livre, SR * fr, SR)
    else:   # hc: os ombros não mudam; só chest e neck trocam entre si (fora do pescoço girando, tudo fica igual)
        nk = np.where(livre, np.clip(nk, 0, NK + CH), NK)
        ch, sl, sr = np.where(livre, NK + CH - nk, CH), SL, SR
    de_ch = np.maximum(CH - ch, 0); de_om = np.maximum(SL + SR - sl - sr, 0)
    R['vertices_livres'] = int(livre.sum()); R['pulados_4_ossos'] = int((livre & (nos0 >= 4) & (NK <= 1e-4)).sum())
    mud = np.where((np.abs(nk - NK) > 1e-4) | (np.abs(ch - CH) > 1e-4))[0]
    escrever('neck', nk, mud); escrever('chest', ch, mud); escrever('shoulder.L', sl, mud); escrever('shoulder.R', sr, mud)
    cheio = np.zeros(NV, bool); m = livre.astype(float); alvo = M
if VAR not in ('h', 'hc'):
  # máscara: lados e trás, base do pescoço; a frente (garganta) fica fora
  m = sst(30, 60, frontal) * (1 - sst(0.24, 0.28, r)) * sst(Z0 - 0.02, Z0, z) * (1 - sst(1.15, 1.17, z)) * (base > 0.5)
  for _ in range(3): m = 0.5 * m + 0.5 * np.bincount(s_, weights=m[d_], minlength=NV) / np.maximum(deg, 1)
  m *= (base > 0.5) * (z >= Z0 - 0.02) * (frontal >= 30)   # a frente (garganta) fica igual
  alvo = np.maximum(mov0, sst(Z0, Z1, z))
  ganho = m * np.maximum(alvo - mov0, 0) * base          # peso a mais para neck
  cheio = (nos0 >= 4) & (NK <= 1e-4); ganho[cheio] = 0    # neck não entra como 5º osso
  de_ch = np.minimum(ganho, CH); resto = ganho - de_ch
  if VAR == 'b':
      om = SL + SR; de_om = np.minimum(resto, om); fr = np.where(om > 1e-9, de_om / np.maximum(om, 1e-9), 0)
      sl, sr = SL * (1 - fr), SR * (1 - fr)
  else:
      de_om = np.zeros(NV); sl, sr = SL, SR
  nk = NK + de_ch + de_om; ch = CH - de_ch
  mud = np.where(np.abs(nk - NK) > 1e-4)[0]
  escrever('neck', nk, mud); escrever('chest', ch, mud)
  if VAR == 'b': escrever('shoulder.L', sl, mud); escrever('shoulder.R', sr, mud)
W1 = {n: np.zeros(NV) for n in gi}
for v in me.vertices:
    for g in v.groups: W1[inv[g.group]][v.index] = g.weight
soma = sum(W1.values()); nos = sum((w > 1e-4).astype(int) for w in W1.values())
mudaram = sorted(n for n in gi if not np.array_equal(W0[n], W1[n]))
mov1 = (W1['neck'] + W1['head']) / np.maximum(base, 1e-6)
def faixa(mv, a0, a1):
    s = (frontal >= a0) & (frontal < a1) & (r < 0.26) & (z > 0.90) & (z < 1.20) & (base > 0.5)
    zs, p = z[s], mv[s]
    return [round(float(zs[p > 0.1].min()), 3), round(float(zs[p < 0.9].max()), 3)]
R.update({'Z0': Z0, 'Z1': Z1, 'variante': VAR, 'vertices_mudados': int(len(mud)), 'grupos_que_mudaram': mudaram,
          'peso_de_chest_para_neck_soma': round(float(de_ch.sum()), 2), 'peso_dos_ombros_para_neck_soma': round(float(de_om.sum()), 2),
          'vertices_pulados_ja_com_4_ossos': int((cheio & (m > 0.05) & (alvo > mov0 + 0.05)).sum()),
          'head_igual': bool(np.array_equal(W0['head'], W1['head'])),
          'cauda_igual': all(np.array_equal(W0[n], W1[n]) for n in gi if n.startswith('tail_')),
          'frente_igual_(angulo<30)': bool(all(np.array_equal(W0[n][frontal < 30], W1[n][frontal < 30]) for n in gi)),
          'soma_min_max': [round(float(soma.min()), 4), round(float(soma.max()), 4)], 'max_ossos': int(nos.max()),
          'movel_0.1_a_0.9': {lado: {'antes': faixa(mov0, a0, a1), 'depois': faixa(mov1, a0, a1)} for lado, (a0, a1) in
                              {'lados': (60, 120), 'tras': (150, 181)}.items()}})
assert R['head_igual'] and R['cauda_igual'] and R['frente_igual_(angulo<30)'] and R['max_ossos'] <= 4 and abs(soma.min() - 1) < 0.01 and abs(soma.max() - 1) < 0.01, R
json.dump({'indices': [int(k) for k in mud]}, open(REL.replace('.json', '_vertices.json'), 'w'))
bpy.ops.wm.save_as_mainfile(filepath=SAIDA); json.dump(R, open(REL, 'w'), indent=1); print('SIM_OK', json.dumps(R))
