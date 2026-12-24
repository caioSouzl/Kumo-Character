"""Tabela dos quatro critérios em O_Acenar e nas trocas. python3 src/piloto_acenar/resumo.py <pasta pa> <saida.json> [versões separadas por vírgula]"""
import sys, json, numpy as np; from scipy.spatial.transform import Rotation as Ro
D, out = sys.argv[1:3]; V = tuple(sys.argv[3].split(',')) if len(sys.argv) > 3 else ('orig', 'G25', 'g1', 'p1'); Z = {v: dict(np.load(f'{D}/md_{v}.npz')) for v in {*V, 'orig', 'G25', 'p1'}}; fac = Z['p1']['fac']; AL = ('tronco', 'cabeca', 'perna', 'outro'); ANG = ('frente', '3/4 dir', '3/4 esq', 'perfil esq', 'perfil dir'); R = {'acao': {}, 'trocas': {}}; k = fac == 'O_Acenar'; r1 = lambda x: None if np.isnan(x) else round(float(x), 1); olho = lambda x: [r1(100 * f(x)) if len(x) else None for x in [x[~np.isnan(x)]] for f in (np.mean, np.max)] # None = o olho não aparece nesse ângulo
ang = lambda A, B: np.degrees((Ro.from_matrix(A).inv() * Ro.from_matrix(B)).magnitude())
def classe(z, k, ai=1): d = z['dentro'][k][:, 1, :, ai].max(1); f = z['folga'][k][:, 1, :, ai].min(1); return {'entra >15': int((d > 15).sum()), 'entra 5 a 15': int(((d > 5) & (d <= 15)).sum()), 'encosta (<5)': int(((d <= 5) & (f < 5)).sum()), 'livre': int(((d <= 5) & (f >= 5)).sum()), 'pior dentro': r1(d.max()), 'folga': [r1(f[d <= 5].min()) if (d <= 5).any() else None, r1(np.median(f))]}
for v in V:
    z = Z[v]; q = {'quadros': int(k.sum()), 'cabeça': classe(z, k), 'mão x cabeça dentro': r1(z['dentro'][k][:, 1, 1, 1].max()), 'antebraço x cabeça dentro': r1(z['dentro'][k][:, 1, 0, 1].max()), 'outros alvos dentro': {f'{l} {a}': r1(z['dentro'][k][:, li, :, ai].max()) for li, l in enumerate('ED') for ai, a in enumerate(AL) if a != 'cabeca'}}
    q['palma para quem olha % (estimativa)'] = {n: r1(-100 * z[a][k][:, 1].mean()) for n, a in (('plano da mão', 'palma'), ('polegar x dedos', 'palma2'))}; q['dedos para cima'] = r1(100 * z['dedos'][k][:, 2].mean()); q['giro da mão vs G25'] = r1(ang(z['R'][k][:, 1], Z['G25']['R'][k][:, 1]).mean()); q['giro da mão vs original'] = r1(ang(z['R'][k][:, 1], Z['orig']['R'][k][:, 1]).mean())
    m = 1000 * z['mao'][k][:, 1]; q['balanço (mm, x e z)'] = [r1(np.ptp(m[:, 0])), r1(np.ptp(m[:, 2]))]; q['altura média'] = r1(m[:, 2].mean()); q['caminho da mão mm'] = r1(np.linalg.norm(np.diff(m, axis=0), axis=1).sum()); q['fecha o ciclo mm'] = r1(np.linalg.norm(m[-1] - m[0]))
    q['silhueta'] = {a: {'mão à vista %': r1(100 * z['oc'][k][:, i, 0].mean()), 'mão fora do contorno % (média, pior)': [r1(100 * z['oc'][k][:, i, 1].mean()), r1(100 * z['oc'][k][:, i, 1].min())], 'quadros com mais da metade fora %': r1(100 * (z['oc'][k][:, i, 1] > .5).mean()), 'cabeça tapada %': r1(100 * z['oc'][k][:, i, 2].mean()), 'olho tapado % (média, pior)': olho(z['oc'][k][:, i, 3]), 'mais da metade da mão na frente da cabeça % do tempo': r1(100 * (z['oc'][k][:, i, 5] > .5).mean()), 'mais da metade da mão escondida atrás da cabeça % do tempo': r1(100 * (z['oc'][k][:, i, 6] > .5).mean())} for i, a in enumerate(ANG)}; R['acao'][v] = q
for t in [t for t in dict.fromkeys(fac.tolist()) if '>' in t]:
    R['trocas'][t] = {}
    for v in V:
        z = Z[v]; i = np.where(fac == t)[0]; tt = z['tempo'][i]; mx = (tt >= -1e-6) & (tt <= .2501); p = 1000 * z['mao'][i, 1]; c = classe(z, i[mx]); vel = np.linalg.norm(np.diff(p, axis=0), axis=1); tr = np.linalg.norm(np.diff(p, 2, axis=0), axis=1); g = ang(z['R'][i[:-1], 1], z['R'][i[1:], 1]); na = (tt[1:] > 1e-6) & (tt[1:] <= .2501); tc = tt[1:-1]; nt = (tc >= -1e-6) & (tc <= .2501)   # só a troca, do início ao fim dela
        R['trocas'][t][v] = {'mistura': c, 'dentro do tronco': r1(z['dentro'][i[mx], 1, :, 0].max()), 'giro máx por imagem': r1(g[na].max()), 'giro total': r1(ang(z['R'][i[mx][:1], 1], z['R'][i[mx][-1:], 1])[0]), 'avanço máx mm': r1(vel[na].max()), 'tranco máx mm': r1(tr[nt].max()), 'tranco fora da troca mm': r1(tr[~nt].max()), 'caminho mm': r1(vel[na].sum())}
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1)
for kk in R['acao'][V[-1]]:
    if kk != 'silhueta': print(kk, '|', ' | '.join(f"{v}: {R['acao'][v][kk]}" for v in V))
for a in ANG:
    for m in R['acao'][V[-1]]['silhueta'][a]: print(a, m, '|', ' | '.join(f"{v}: {R['acao'][v]['silhueta'][a][m]}" for v in V))
for t, x in R['trocas'].items():
    print('##', t)
    for v in V: print('  ', v, {a: b for a, b in x[v].items()})
