"""Trocas entre animações gravadas no Godot (src/avaliacao_visual/gravar_trocas.gd): oficial e1e7 contra a cópia com a pele da G25 (só leitura).
  python3 src/pele_oficial/medir_trocas.py <pasta com c_*.npz e m_*.npz> <juntas.json> <pasta com e1e7 e nova .f32/.json> <saida.json>
Compara o movimento dos ossos amostra por amostra e, com ele, mede a pele como em medir_pele.py (aresta com mais que o dobro do repouso; dobra acima de 60°)."""
import sys, json, multiprocessing; import numpy as np
D, JUN, T, OUT = sys.argv[1:5]; sys.path.insert(0, 'src/pele_oficial'); sys.argv = ['medir_pele.py', D, JUN, OUT]; import medir_pele as M; F = M.F; V = ('e1e7', 'nova')
QT = np.array([[1, 0, 0, 0], [0, 0, 1, 0], [0, -1, 0, 0], [0, 0, 0, 1.]]); J = {v: json.load(open(f'{T}/{v}.json')) for v in V}; G = {v: np.fromfile(f'{T}/{v}.f32', '<f4').reshape(len(J[v]['amostras']), len(J[v]['ossos']), 3, 4) for v in V}
assert J['e1e7'] == J['nova']; Y = np.zeros(G['nova'].shape[:2] + (4, 4)); Y[..., :3, :] = G['nova']; Y[..., 3, 3] = 1; Y = np.linalg.inv(QT) @ Y @ QT; os_ = J['nova']['ossos']; nomes = M.L['nova'].nomes; X4 = np.tile(np.eye(4), (len(Y), len(nomes), 1, 1)); falta = [n for n in nomes if n not in os_]
for i, n in enumerate(nomes):
    if n in os_: X4[:, i] = Y[:, os_.index(n)]
assert not [n for n in falta if M.W['nova'][:, M.L['nova'].gn.index(n)].max() > 0], falta   # osso que não foi para o jogo não pode ter pele
for v in V: M.L[v].M = X4; M.L[v].base = lambda j, c=F.co: c   # sem as corretivas da cabeça, que não alcançam os ombros
def q(j):
    r = []
    for v in V: X = M.L[v].deform(M.W[v], j, M.tudo); l = np.linalg.norm(X[F.E[:, 0]] - X[F.E[:, 1]], axis=1) / F.C0; g = F.ang(X) - F.A0 > 60; r.append([(M.mE & (l > 2)).sum(), (M.mA & g).sum(), l[M.mE.any(0)].max()])
    return r
if __name__ == '__main__':
    with multiprocessing.get_context('fork').Pool(4) as p: A = np.array(p.map(q, range(len(X4)), chunksize=32))
    am = J['nova']['amostras']; tr = np.array([a[0] for a in am]); t = np.array([a[1] for a in am]); mi = (t > 1e-6) & (t <= J['nova']['mistura'] + 1e-6); R = {'trocas': len(set(tr)) // 2, 'cortes por troca': 2, 'amostras': len(am), 'mistura (s)': J['nova']['mistura'], 'maior diferença de movimento dos ossos': float(np.abs(G['nova'] - G['e1e7']).max())}
    for n, k in (('tudo', mi | True), ('só durante a mistura', mi)): R[n] = {c: [round(float(A[k, i, z].sum() if z < 2 else A[k, i, z].max()), 2) for i in (0, 1)] for z, c in enumerate(('esticadas', 'dobras', 'pior esticamento (vezes)'))} | {'amostras em que a cópia estica mais': int((A[k, 1, 0] > A[k, 0, 0]).sum()), 'amostras em que a cópia dobra mais': int((A[k, 1, 1] > A[k, 0, 1]).sum()), 'de': int(k.sum())}
    R['por troca, durante a mistura [e1e7, nova]'] = {a: {'esticadas': A[(tr == a) & mi, :, 0].sum(0).astype(int).tolist(), 'dobras': A[(tr == a) & mi, :, 1].sum(0).astype(int).tolist()} for a in dict.fromkeys(tr.tolist())}; pior = [(a, r) for a, r in R['por troca, durante a mistura [e1e7, nova]'].items() if r['esticadas'][1] > r['esticadas'][0] or r['dobras'][1] > r['dobras'][0]]; R['trocas em que a cópia fica pior'] = dict(pior)
    json.dump(R, open(OUT, 'w'), ensure_ascii=False, indent=1); print(json.dumps({k: v for k, v in R.items() if not k.startswith('por troca')}, ensure_ascii=False, indent=1))
