"""Caminho da mão: G25 e corrigida contra o V9-O original, quadro a quadro. python3 src/validacao_passo1/trajetoria_mao.py <pasta npz> <saida.json>"""
import sys, json; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *; from lbs import LBS
D, out = sys.argv[1:3]; V = ('orig', 'G25', 'g1'); C = {v: Corpo(f'{D}/c_{v}.npz') for v in V}; L = {v: LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz') for v in V}; fac = L['g1'].fac.astype(str); semb = lambda a: a.startswith('Cauda_') or a in ('Boca_Abrir', 'Lingua_Lancar', 'Piscar'); R = {'acoes': {}}; tot = {'G25': [], 'g1': []}
P = {(v, l): np.array([L[v].deform(C[v].W, j, np.where((C[v].pv == PARTES.index(f'mao.{l}')) & C[v].corpo)[0]).mean(0) for j in range(len(fac))]) * 1000 for v in V for l in 'ED'}; per = lambda p: float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())
for a in dict.fromkeys(fac):
    if semb(a): continue
    k = np.where(fac == a)[0]; R['acoes'][a] = {}
    for l in 'ED':
        r = {}
        for v in ('G25', 'g1'): d = np.linalg.norm(P[v, l][k] - P['orig', l][k], axis=1); tot[v] += d.tolist(); o = per(P['orig', l][k]); r[v] = {'mediana_mm': round(float(np.median(d))), 'max_mm': round(float(d.max())), 'percurso_%': round(100 * (per(P[v, l][k]) / o - 1)) if o > 50 else None}
        R['acoes'][a][l] = r
R['geral'] = {v: {'mediana_mm': round(float(np.median(x)), 1), 'p95_mm': round(float(np.percentile(x, 95)), 1), 'max_mm': round(max(x))} for v, x in tot.items()}
for l in 'ED': R['geral'][l] = {v: round(float(np.median(np.concatenate([np.linalg.norm(P[v, l][fac == a] - P['orig', l][fac == a], axis=1) for a in R['acoes']]))), 1) for v in ('G25', 'g1')}
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); print(R['geral']); [print(a, l, x) for a, y in R['acoes'].items() for l, x in y.items() if x['g1']['max_mm'] >= 60 or abs(x['g1']['percurso_%'] or 0) >= 12]
