"""Pele enterrada por região e por ação: original × G25 × corrigida. python3 src/giro_bracos/comparar.py <pasta> <saida.json>"""
import sys, json, numpy as np
D, OUT = sys.argv[1:3]; V = {'original': 'orig', 'G25': 'G25', 'corrigida': 'g1', 'corrigida_sem_limites': 'gl'}; z = {k: np.load(f'{D}/r_{v}.npz') for k, v in V.items()}; G = [str(g) for g in z['G25']['grupos']]; fac = np.load(f'{D}/m_G25.npz')['fac'].astype(str); ac = list(dict.fromkeys(fac)); R = {'total': {}, 'por_regiao': {}, 'por_acao': {}}
BR = ['braço no tronco', 'mão na cabeça', 'mão na perna', 'um braço no outro', 'axila e ombro', 'cotovelo e punho', 'dedos']; k = [i for i, g in enumerate(G) if g not in ('dedos', 'cabeça e boca')]
for n, q in z.items(): F, A = q['F'], q['A']; R['total'][n] = {'limpos': int((F[:, k].max(1) <= 15).sum()), 'graves': int((F[:, k].max(1) > 40).sum()), 'area_cm2': round(float(A[:, k].sum(1).mean()))}
for i, g in enumerate(G): R['por_regiao'][g] = {n: [int((q['F'][:, i] > 15).sum()), int((q['F'][:, i] > 40).sum()), round(float(q['F'][:, i].max()))] for n, q in z.items()}
bi = [G.index(g) for g in BR if g != 'dedos']
for a in ac: j = fac == a; R['por_acao'][a] = {n: [int((q['F'][j][:, bi].max(1) > 15).sum()), int(j.sum()), round(float(q['F'][j][:, bi].max())), round(float(q['A'][j][:, bi].sum(1).mean()))] for n, q in z.items()}
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps(R['total'], ensure_ascii=False))
for g, v in R['por_regiao'].items(): print(f'{g:20}', *[f'{n[:9]} {x[0]}/{x[1]} {x[2]}mm' for n, x in v.items()], sep=' | ')
print('POR AÇÃO: [quadros>15 nas regiões do braço, total, pior mm, cm² médio]')
for a, v in R['por_acao'].items():
    if any(x[2] > 5 for x in v.values()): print(f'{a:18}', *[f'{x[0]:3} {x[2]:4}mm {x[3]:4}cm²' for x in v.values()], sep=' | ')
