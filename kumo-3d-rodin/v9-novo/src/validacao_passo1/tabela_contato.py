"""Braço, antebraço e mão contra o corpo, ação por ação e quadro por quadro, em várias versões (só leitura; usa os cx_/cy_ de manual_animacao/contato.py).
python3 src/validacao_passo1/tabela_contato.py <saida.json> <versao>=<pasta> ...     conta: as superfícies se cruzam E a pele fica mais de 15 mm para dentro"""
import sys, json, os; sys.path[:0] = ['src/auditoria_corpo', 'src/juntas_ombro']; from corpo import *
out = sys.argv[1]; V = dict(x.split('=') for x in sys.argv[2:]); I = PARTES.index; nP = len(PARTES); alvo = {'tronco': ['tronco'], 'cabeça': ['cabeca', 'pescoco'], 'perna': ['coxa.E', 'coxa.D', 'canela.E', 'canela.D'], 'cauda': ['cauda'], 'outro braço': None}; R = {}; T = {}
for v, O in V.items():
    n = len([f for f in os.listdir(O) if f.startswith('cx_')]); A = [np.load(f'{O}/cx_{k}.npz') for k in range(n)]; B = [np.load(f'{O}/cy_{k}.npz') for k in range(n)]; js = np.concatenate([a['js'] for a in A]); o = js.argsort(); fac = A[0]['fac']; Y = np.concatenate([b['Y'] for b in B])[o][:, :nP, :nP]; G = np.concatenate([a['G'] for a in A])[o]; Y = Y[1:]; G = G[1:]; Y = Y + Y.transpose(0, 2, 1); G = np.maximum(G, G.transpose(0, 2, 1)); assert len(Y) == len(fac)
    P = {}
    for l, u in (('E', 'D'), ('D', 'E')):
        for m in ('braco', 'antebraco', 'mao'):
            for n_, al in alvo.items():
                if m == 'braco' and n_ in ('tronco', 'outro braço'): continue   # braço e tronco são vizinhos: a axila é contada à parte
                x = [I(q) for q in (al or [f'mao.{u}', f'antebraco.{u}', f'braco.{u}'])]; g = G[:, I(f'{m}.{l}')][:, x]; y = Y[:, I(f'{m}.{l}')][:, x] > 0; P[(m, l, n_)] = np.where(y, g, 0).max(1)
    ax = {l: G[:, I('tronco'), I(f'braco.{l}')] for l in 'ED'}; T[v] = (fac, P, ax); mx = np.max(list(P.values()), 0)
    R[v] = {'quadros': len(fac), 'limpos': int((mx <= 15).sum()), 'mais de 15 mm': int((mx > 15).sum()), 'mais de 40 mm': int((mx > 40).sum()), 'por parte': {m: int((np.max([p for k, p in P.items() if k[0] == m], 0) > 15).sum()) for m in ('braco', 'antebraco', 'mao')}, 'por alvo': {n_: int((np.max([p for k, p in P.items() if k[2] == n_], 0) > 15).sum()) for n_ in alvo}, 'axila >15 mm': {l: int((ax[l] > 15).sum()) for l in 'ED'}, 'acoes': {}}
    for a in dict.fromkeys(fac.tolist()):
        k = fac == a; r = {}
        for n_ in alvo: p = np.max([q[k] for kk, q in P.items() if kk[2] == n_], 0); (p > 15).any() and r.update({n_: [int((p > 15).sum()), round(float(p.max()))]})
        m = np.max([q[k] for q in P.values()], 0); R[v]['acoes'][a] = {'quadros': int(k.sum()), 'entra': int((m > 15).sum()), 'pior_mm': round(float(m.max())), 'soma_mm': round(float(np.where(m > 15, m, 0).sum())), 'axila': [int((ax[l][k] > 15).sum()) for l in 'ED'], **r}
json.dump(R, open(out, 'w'), ensure_ascii=False, indent=1); vs = list(V); [print(v, {k: x for k, x in R[v].items() if k != 'acoes'}) for v in vs]
for a in R[vs[0]]['acoes']:
    if any(R[v]['acoes'].get(a, {}).get('entra') for v in vs): print(f'{a:20s}', ' | '.join(f"{v}: {R[v]['acoes'][a]['entra']:2d}/{R[v]['acoes'][a]['quadros']} {R[v]['acoes'][a]['pior_mm']:3d}mm {({k: x for k, x in R[v]['acoes'][a].items() if k in alvo})}" for v in vs if a in R[v]['acoes']))
if '--detalhe' in os.environ.get('DET', ''):
    for a in os.environ['ACOES'].split(','):
        for v in vs:
            fac, P, ax = T[v]; k = np.where(fac == a)[0]
            for kk, p in P.items():
                q = [(int(i), round(float(p[j]))) for i, j in enumerate(k) if p[j] > 0]
                if q: print(a, v, kk, q)
