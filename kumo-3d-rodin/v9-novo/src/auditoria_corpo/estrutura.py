"""Raio X parado: pivô, pesos e malha de cada junta. python3 src/auditoria_corpo/estrutura.py <pasta> <saida.json> versao ..."""
import sys, json; from corpo import *
D, OUT = sys.argv[1:3]; R = {}
JT = [(f'{n}.{e}', f'{f}.{l}', f'{p}.{l}' if p not in ('hips', 'chest') else p, r) for l, e in (('L', 'E'), ('R', 'D')) for n, f, p, r in (('ombro', 'upper_arm', 'shoulder', .09), ('cotovelo', 'forearm', 'upper_arm', .10), ('punho', 'hand', 'forearm', .08), ('quadril', 'thigh', 'hips', .10), ('joelho', 'shin', 'thigh', .10), ('tornozelo', 'foot', 'shin', .09))] + [('pescoço', 'neck', 'chest', .1), ('cauda base', 'tail_01', 'hips', .1)]
for v in sys.argv[3:]:
    c = Corpo(f'{D}/c_{v}.npz'); g = c.gn.index; R[v] = {}
    for n, f, p, r in JT:
        a = c.cab[f]; u = c.pon[f] - a; Lf = np.linalg.norm(u); u /= Lf; w0 = c.cab[p] if p not in ('hips', 'chest') else None; d0 = (a - w0) if w0 is not None and np.linalg.norm(a - w0) > .01 else u; d0 = d0 / np.linalg.norm(d0); ax = (u + d0); ax /= np.linalg.norm(ax)   # direção média do membro na junta
        ps = {'ombro': ('braco',), 'cotovelo': ('braco', 'antebraco'), 'punho': ('antebraco', 'mao'), 'quadril': ('coxa',), 'joelho': ('coxa', 'canela'), 'tornozelo': ('canela', 'pe'), 'pescoço': ('pescoco', 'tronco', 'cabeca'), 'cauda base': ('cauda',)}[n.split('.')[0]]; e = n[-1] if n[-2] == '.' else ''
        # corte do membro pelo plano da junta: arestas da pele das partes que cruzam o plano
        pv = np.isin(c.pv, [i for i, q in enumerate(PARTES) if q.split('.')[0] in ps and (q[-2] != '.' or q[-1] == e)]) & (np.linalg.norm(c.co - a, axis=1) < .22); h = (c.co - a) @ ax; k = c.edges[pv[c.edges].all(1)]; cr = (h[k[:, 0]] > 0) != (h[k[:, 1]] > 0); k = k[cr]; o = {}
        if len(k) >= 6:
            t = h[k[:, 0]] / (h[k[:, 0]] - h[k[:, 1]]); X = c.co[k[:, 0]] + (c.co[k[:, 1]] - c.co[k[:, 0]]) * t[:, None]; ce = (X.min(0) + X.max(0)) / 2; ra = float(np.linalg.norm(X - ce, axis=1).mean()); d = a - ce; d -= (d @ ax) * ax; o.update(raio_mm=round(ra * 1000), pivo_fora_mm=round(np.linalg.norm(d) * 1000), pivo_fora_raios=round(float(np.linalg.norm(d)) / ra, 2), pivo_dir=[round(float(x) * 1000) for x in d], arestas_na_volta=len(k))
        W = c.W; wf, wp = W[:, g(f)], W[:, g(p)]; m = (wf > .05) & (wp > .05); o['pontos_mistura'] = int(m.sum())
        if m.sum() > 3: s = (c.co[m] - a) @ ax; o['faixa_mm'] = round(float(np.percentile(s, 95) - np.percentile(s, 5)) * 1000); o['faixa_raios'] = round(o['faixa_mm'] / o.get('raio_mm', 1e9), 1); o['comprimento_osso_mm'] = round(Lf * 1000); near = (np.abs((c.co - a) @ ax) < .06) & pv; l = np.linalg.norm(c.co[c.edges[:, 0]] - c.co[c.edges[:, 1]], axis=1)[near[c.edges].all(1)]; o['aresta_media_mm'] = round(float(l.mean()) * 1000); o['voltas_na_faixa'] = round(o['faixa_mm'] / max(o['aresta_media_mm'], 1), 1)
        q = c.pv == [i for i, x in enumerate(PARTES) if x == parte_do_osso(f)][0]; o['rigido_%'] = round(100 * float((wf[q] > .9).mean())) if q.any() else None; R[v][n] = o
    A = np.array([(c.W[i] > .01).sum() for i in range(c.nv)]); R[v]['_ossos_por_ponto'] = np.bincount(A).tolist()
    # folga em repouso entre braço/mão e tronco: menor distância da pele de um à do outro
    tr = c.pf == PARTES.index('tronco'); tr = tr[c.dono]
    for e in 'ED':
        for x in ('antebraco', 'mao'):
            i = np.where(c.pv == PARTES.index(f'{x}.{e}'))[0]; d, _ = c.perto(c.co, tr, c.co[i]); R[v][f'_folga {x}.{e}_mm'] = [round(float(d.min()) * 1000), round(float(np.median(d)) * 1000)]
json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1)
for v in R:
    print('==', v)
    for n, o in R[v].items(): print(' ', n, o)
