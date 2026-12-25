"""Distância entre os membros: fundo quando um entra no outro, folga quando não entra. python3 src/avaliacao_visual/distancia.py <pasta av> <pasta com ct_<v>> <saida.json>
Perto = quando o original deixa a mão ou o antebraço entre 0 e 60 mm do alvo (se o próprio original já está dentro, ele não serve de referência). "Descolou" = a folga passa a do original em mais de 25 mm ali. Cortes propostos."""
import sys, json, os; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *
D, CT, out = sys.argv[1:4]; V = ('orig', 'G25', 'g1'); I = PARTES.index; nP = len(PARTES); AL = ('tronco', 'cabeça', 'perna', 'outro braço', 'cauda'); P = {'tronco': ['tronco'], 'cabeça': ['cabeca', 'pescoco'], 'perna': ['coxa.E', 'coxa.D', 'canela.E', 'canela.D'], 'cauda': ['cauda']}; Q = json.load(open(f'{D}/quadros.json')); S = {}
for v in V:
    O = f'{CT}/ct_{v}'; n = len([f for f in os.listdir(O) if f.startswith('cx_')]); A = [np.load(f'{O}/cx_{k}.npz') for k in range(n)]; B = [np.load(f'{O}/cy_{k}.npz') for k in range(n)]; o = np.concatenate([a['js'] for a in A]).argsort(); Y = np.concatenate([b['Y'] for b in B])[o][1:, :nP, :nP]; G = np.concatenate([a['G'] for a in A])[o][1:]; Y = Y + Y.transpose(0, 2, 1); G = np.maximum(G, G.transpose(0, 2, 1)); z = np.load(f'{D}/{v}.npz'); fac = z['fac']; F = z['folga']; d = np.zeros((len(fac), 2, 2, 5)); assert len(Y) == len(fac)
    for li, l in enumerate('ED'):
        for mi, m in enumerate(('antebraco', 'mao')):
            for ai, al in enumerate(AL): x = [I(q) for q in (P.get(al) or [f'{b}.{"D" if l == "E" else "E"}' for b in ('mao', 'antebraco', 'braco')])]; g = np.where(Y[:, I(f'{m}.{l}')][:, x] > 0, G[:, I(f'{m}.{l}')][:, x], 0).max(1); d[:, li, mi, ai] = np.where(g > 3, -g, F[:, li, mi, ai])
    S[v] = d
np.savez_compressed(f'{D}/distancia.npz', fac=fac, **S); R = {'acoes': {}}
for a in Q:
    k = fac == a; r = {}
    for li, l in enumerate('ED'):
        for ai, al in enumerate(AL):
            x = {v: S[v][k][:, li, :, ai].min(1) for v in V}
            pt = (x['orig'] >= 0) & (x['orig'] < 60); e = {v: {'quadros_dentro': int((x[v] < -15).sum()), 'pior': round(float(x[v].min())), 'mediana': round(float(np.median(x[v]))), 'descolou': int((pt & (x[v] > np.maximum(x['orig'], 0) + 25)).sum()), 'encostou': int(((x['orig'] > 15) & (x[v] < 5)).sum())} for v in V}
            if min(x[v].min() for v in V) < 60: r[f'{l} {al}'] = e
    R['acoes'][a] = r
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1)
print('totais por versão: dentro / encostou / descolou'); m = np.isin(fac, list(Q))
for li, l in enumerate('ED'):
    for ai, al in enumerate(AL):
        x = {v: S[v][m][:, li, :, ai].min(1) for v in V}; print(l, al, {v: (int((x[v] < -15).sum()), int(((x['orig'] > 15) & (x[v] < 5)).sum()), int(((x['orig'] < 60) & (x['orig'] >= 0) & (x[v] > x['orig'] + 25)).sum()), 'folga med', round(float(np.median(x[v][x['orig'] < 60]))) if (x['orig'] < 60).any() else None) for v in V})
for a, r in R['acoes'].items():
    for t, e in r.items():
        if any(e[v]['descolou'] or e[v]['encostou'] for v in ('G25', 'g1')) or abs(e['g1']['quadros_dentro'] - e['G25']['quadros_dentro']) > 2: print(f'{a:18s}{t:14s}', ' | '.join(f"{v} dentro {e[v]['quadros_dentro']:2d} pior {e[v]['pior']:4d} med {e[v]['mediana']:4d} encostou {e[v]['encostou']:2d} descolou {e[v]['descolou']:2d}" for v in V))
