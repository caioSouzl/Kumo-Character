"""Giro da pele de cada osso contra o V9-O original. python3 src/giro_bracos/conferir_poses.py <m_orig.npz> <m_G25.npz> <m_corrigida.npz> <m_corrigida_semlimite.npz> <saida.json>"""
import sys, json, numpy as np
from scipy.spatial.transform import Rotation as R
z = [np.load(a) for a in sys.argv[1:5]]; fac = z[0]['fac'].astype(str); N = [[str(x) for x in q['nomes']] for q in z]; o = {}; ang = lambda q, n, b: np.degrees((R.from_matrix(q['M'][:, n.index(b), :3, :3]) * R.from_matrix(z[0]['M'][:, N[0].index(b), :3, :3]).inv()).magnitude())
assert all((q['fac'].astype(str) == fac).all() for q in z)
for b in N[1]:
    if b not in N[0]: continue
    a, d, s = (ang(z[i], N[i], b) for i in (1, 2, 3)); fora = np.abs(z[2]['M'][:, N[2].index(b)] - z[1]['M'][:, N[1].index(b)]).max()
    if fora > 1e-5 or a.max() > .05: k = d > .1; o[b] = {'G25_max': round(float(a.max()), 2), 'corrigida_max': round(float(d.max()), 2), 'corrigida_quadros_acima_0.1': int(k.sum()), 'corrigida_sem_limite_max': round(float(s.max()), 3), 'onde': {str(x): [int((k & (fac == x)).sum()), round(float(d[fac == x].max()), 1)] for x in dict.fromkeys(fac[k])}}
mud = [b for b in N[1] if np.abs(z[2]['M'][:, N[2].index(b)] - z[1]['M'][:, N[1].index(b)]).max() > 1e-5]
r = {'ossos': o, 'ossos_que_mudaram': mud, 'acoes_iguais_a_G25': [str(x) for x in dict.fromkeys(fac) if np.abs(z[2]['M'][fac == x] - z[1]['M'][fac == x]).max() < 1e-6]}; json.dump(r, open(sys.argv[5], 'w'), ensure_ascii=False, indent=1)
for b, v in o.items(): print(b, v)
print(len(mud), mud); print(len(r['acoes_iguais_a_G25']), r['acoes_iguais_a_G25'])
