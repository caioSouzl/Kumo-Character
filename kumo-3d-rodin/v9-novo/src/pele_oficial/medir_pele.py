"""Pele do tronco de cima e dos braços, animação por animação: oficial e1e7 contra a cópia com a pele da G25 (só leitura).
  python3 src/pele_oficial/medir_pele.py <pasta com c_*.npz e m_*.npz de e1e7, nova, G25 e p1> <juntas.json> <saida.json>
Mesmas regiões, arestas e cortes de src/juntas_ombro/fechamento.py (pescoço, ombros e axilas, peito e costas, cotovelos):
  esticada  aresta com mais que o dobro do comprimento de repouso        dobra  o ângulo entre faces vizinhas cresce mais de 60°
Também confere o que se espera da cópia: ossos e corretivas iguais aos do e1e7 em todos os quadros; pele igual à da G25 nas 42 ações
em que os braços não mudaram, e igual à do piloto aprovado em O_Acenar."""
import sys, json, collections, multiprocessing; import numpy as np
D, JUN, OUT = sys.argv[1:4]; V = ('e1e7', 'nova', 'G25', 'p1'); sys.path.insert(0, 'src/juntas_ombro')
sys.argv = ['fechamento.py', f'{D}/c_e1e7.npz', JUN, OUT] + [f'{v}={D}/m_{v}.npz,{D}/c_{v}.npz,{D}/c_{v}.npz' for v in V]; import fechamento as F
CIMA = ('pescoço', 'ombro e axila D', 'ombro e axila E', 'peito e costas', 'cotovelo D', 'cotovelo E'); L = {v: F.LBS(f'{D}/m_{v}.npz', f'{D}/c_{v}.npz') for v in V}; W = {v: np.load(f'{D}/c_{v}.npz')['W'] for v in V}; fac = np.array([str(x) for x in L['e1e7'].fac]); tudo = np.arange(len(F.co))
mE = np.stack([F.regE[k] for k in CIMA]); mA = np.stack([F.regA[k] for k in CIMA])   # uma aresta pode estar em duas regiões; soma por região, como nos relatórios antigos
def quadro(j):
    r = {}; X = {v: L[v].deform(W[v], j, tudo) for v in V}
    for v in ('e1e7', 'nova'):
        l = np.linalg.norm(X[v][F.E[:, 0]] - X[v][F.E[:, 1]], axis=1) / F.C0; g = F.ang(X[v]) - F.A0 > 60; r[v] = [(mE & (l > 2)).sum(1), (mA & g).sum(1), float(l[mE.any(0)].max()), np.where(mE.any(0) & (l > 2))[0], np.where(mA.any(0) & g)[0]]
    d = np.linalg.norm(X['nova'] - X['e1e7'], axis=1); ref = X['p1' if fac[j] == 'O_Acenar' else 'G25']; return j, r, float(d.max()), int((d > 1e-7).sum()), float(np.abs(X['nova'] - ref).max())
if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(4) as p: Q = p.map(quadro, range(len(fac)), chunksize=16)
    ig = {'maior diferença nos ossos': float(np.abs(L['nova'].M - L['e1e7'].M).max()), 'maior diferença nas corretivas da cabeça': float(np.abs(L['nova'].skv - L['e1e7'].skv).max()), 'maior diferença de pele para a G25 (42 ações) e o piloto (O_Acenar), em mm': round(max(q[4] for q in Q) * 1000, 6), 'maior número de vértices que andam num quadro': max(q[3] for q in Q), 'quadros': len(Q), 'ações': len(set(fac))}
    R = {'conferência': ig, 'total': {}, 'por região [e1e7, nova]': {}, 'por ação': {}}
    for v in ('e1e7', 'nova'): R['total'][v] = {'esticadas': int(sum(q[1][v][0].sum() for q in Q)), 'dobras': int(sum(q[1][v][1].sum() for q in Q)), 'pior esticamento (vezes)': round(max(q[1][v][2] for q in Q), 2)}
    for i, k in enumerate(CIMA): R['por região [e1e7, nova]'][k] = {n: [int(sum(q[1][v][c][i] for q in Q)) for v in ('e1e7', 'nova')] for c, n in enumerate(('esticadas', 'dobras'))}
    for c, n in enumerate(('esticadas', 'dobras')): u = np.array([x[1]['nova'][c][1:3] - x[1]['e1e7'][c][1:3] for x in Q]); R['total'][f'{n}, cada ombro sozinho [D, E]: quadros piores e maior aumento'] = [(u > 0).sum(0).tolist(), np.maximum(u.max(0), 0).tolist()]
    for a in dict.fromkeys(fac.tolist()):
        q = [x for x in Q if fac[x[0]] == a]; j0 = q[0][0]; r = {'quadros': len(q), 'maior diferença (mm)': round(max(x[2] for x in q) * 1000, 1)}
        for c, n in enumerate(('esticadas', 'dobras')): r[n] = [int(sum(x[1][v][c].sum() for x in q)) for v in ('e1e7', 'nova')]
        r['pior esticamento (vezes)'] = [round(max(x[1][v][2] for x in q), 2) for v in ('e1e7', 'nova')]; r['quadros piores [esticadas, dobras]'] = [sum(int(x[1]['nova'][c].sum() > x[1]['e1e7'][c].sum()) for x in q) for c in (0, 1)]
        for c, n in enumerate(('esticadas', 'dobras')): u = np.array([x[1]['nova'][c][1:3] - x[1]['e1e7'][c][1:3] for x in q]); r[f'{n}, cada ombro sozinho [D, E]: quadros piores e maior aumento'] = [(u > 0).sum(0).tolist(), np.maximum(u.max(0), 0).tolist()]
        novas = []   # o que aparece na cópia e não existia no oficial, aresta por aresta
        for c, n, K in ((3, 'esticada', F.E), (4, 'dobra', F.K)):
            A = {v: collections.defaultdict(list) for v in ('e1e7', 'nova')}; [A[v][int(e)].append(x[0] - j0) for v in A for x in q for e in x[1][v][c]]
            for e, qs in A['nova'].items():
                so = sorted(set(qs) - set(A['e1e7'][e]))
                if so: novas.append([len(so), n, f'{K[e][0]}-{K[e][1]}', so[0], so[-1], round(float(F.co[K[e]].mean(0)[0]), 3), round(float(F.co[K[e]].mean(0)[2]), 3)])
        novas.sort(reverse=True); r['só na cópia'] = {'quadros-aresta': sum(x[0] for x in novas), 'maiores [quadros, tipo, aresta, do quadro, ao quadro, x, z]': novas[:4]}; R['por ação'][a] = r
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps(ig, ensure_ascii=False)); print(json.dumps(R['total'], ensure_ascii=False)); print(json.dumps(R['por região [e1e7, nova]'], ensure_ascii=False))
    print(f"{'ação':18s} dif mm | esticadas        | dobras          | pior esticamento | quadros piores | só na cópia")
    for a, r in sorted(R['por ação'].items(), key=lambda t: t[1]['esticadas'][1] - t[1]['esticadas'][0]): print(f"{a:18s} {r['maior diferença (mm)']:6.1f} | {r['esticadas'][0]:6d} → {r['esticadas'][1]:6d} | {r['dobras'][0]:6d} → {r['dobras'][1]:5d} | {r['pior esticamento (vezes)'][0]:5.2f} → {r['pior esticamento (vezes)'][1]:5.2f} | {r['quadros piores [esticadas, dobras]']} de {r['quadros']} | {r['só na cópia']['quadros-aresta']}")
