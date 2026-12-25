"""Até que ângulo cada junta aguenta, por método, e quanto as animações pedem. python3 src/auditoria_corpo/amplitude_tabela.py <pasta> <saida.json>"""
import sys, json; from corpo import *
D, OUT = sys.argv[1:3]; c = Corpo(f'{D}/c_G25.npz'); cab = c.pq == 0; R = {}
JV = {'joelho': 'joelho', 'quadril': 'bacia', 'tornozelo': 'tornozelo', 'braço': 'peito e ombros', 'cotovelo': 'cotovelo', 'antebraço': 'cotovelo', 'tronco': 'cintura', 'cabeça': 'pescoço', 'cauda': 'cauda base'}
for m in ('lbs', 'dq', 'meio', 'corr', 'meio_corr'):
    z = np.load(f'{D}/amp_{m}.npz'); F, Q, V, E, fac, ang, N = (z[k] for k in ('F', 'Q', 'V', 'E', 'fac', 'ang', 'juntas')); N = list(N)
    for t in dict.fromkeys(fac):
        k = np.where(fac == t)[0]; d = np.zeros(len(k)); ar = np.zeros(len(k)); par = []
        for i, j in enumerate(k): f = np.where(cab & (c.pf[Q[j]] == 0), 0, F[j]); x = int(f.argmax()); d[i] = f[x]; ar[i] = c.aq[f > 5].sum() * 1e4; par.append(f'{PARTES[c.pq[x]]}→{PARTES[c.pf[Q[j, x]]]}')
        jv = JV[t.split()[0]]; jv += t[-2:] if f'{jv}.E' in N else ''; v = V[k, N.index(jv)]; a = ang[k]; pri = lambda q: int(a[q.argmax()]) if q.any() else None
        R.setdefault(t, {})[m] = dict(ate=int(a[-1]), dentro_15=pri(d > 15), dentro_40=pri(d > 40), vol_85=pri(v < .85), vol_70=pri(v < .70), vol_90g=round(float(v[min(18, len(v) - 1)]), 2), vol_fim=round(float(v[-1]), 2), fundo_90g=round(float(d[min(18, len(d) - 1)])), fundo_fim=round(float(d.max())), area_fim=round(float(ar.max())), par=par[int(d.argmax())], estica=int(E[k, 0].max()))
M = {v: np.load(f'{D}/m_{v}.npz') for v in ('G25', 'e1')}; DEM = {}
for v, z in M.items():
    nm = [str(x) for x in z['nomes']]; fac = z['fac']
    for n, (o, p) in dict([(f'{r}.{l}', (f'{a}.{s}', f'{b}.{s}' if b not in ('hips', 'chest') else b)) for l, s in (('E', 'L'), ('D', 'R')) for r, a, b in (('joelho', 'shin', 'thigh'), ('quadril', 'thigh', 'hips'), ('tornozelo', 'foot', 'shin'), ('cotovelo', 'forearm', 'upper_arm'), ('braço', 'upper_arm', 'chest'), ('punho', 'hand', 'forearm'))] + [('cabeça', ('head', 'chest')), ('tronco', ('chest', 'hips'))]).items():
        A, B = z['M'][:, nm.index(o), :3, :3], z['M'][:, nm.index(p), :3, :3]; K = np.einsum('nji,njk->nik', B, A); d = c.pon[o] - c.cab[o]; d /= np.linalg.norm(d); g = np.degrees(np.arccos(np.clip((K @ d) @ d, -1, 1))) if n.split('.')[0] in ('joelho', 'quadril', 'tornozelo', 'cotovelo', 'braço', 'punho') else np.degrees(np.arccos(np.clip((np.trace(K, axis1=1, axis2=2) - 1) / 2, -1, 1)))
        DEM.setdefault(n, {})[v] = dict(mediana=round(float(np.median(g))), p95=round(float(np.percentile(g, 95))), max=round(float(g.max())), onde=str(fac[g.argmax()]), acima_90=int((g > 90).sum()))
json.dump(dict(amplitude=R, pedido=DEM), open(OUT, 'w'), ensure_ascii=False, indent=1)
for t, r in R.items():
    print(t, '|'.join(f"{m}: 15mm@{x['dentro_15']} 40@{x['dentro_40']} v85@{x['vol_85']} v70@{x['vol_70']} v90g {x['vol_90g']} f90g {x['fundo_90g']} est {x['estica']}" for m, x in r.items() if m != 'corr'), r['lbs']['par'])
for n, d in DEM.items(): print(n, d)
