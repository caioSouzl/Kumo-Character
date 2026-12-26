"""Corte da perna ao meio (só leitura): cor = corpo uma vez; vermelho = um pedaço do corpo dentro do outro.
  ENTERRADO_SO=<enterrado.so> python3 src/agachar/fundo/corte.py <c_versao.npz> <simulacao.npz> <saida.png> nome=arquivo.npz:chave ...   (ou nome=tet: superfície dos tetraedros da simulação)"""
import sys; sys.path.insert(0, 'src/auditoria_corpo'); from corpo import *; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def segs(X, T, o, n):   # cortes da malha com o plano (o, n), orientados
    s = (X - o) @ n; P, sT = X[T], s[T]; m = (sT.max(1) > 0) & (sT.min(1) <= 0); P, sT = P[m], sT[m]; N = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); E = [[] for _ in P]
    for a, b in ((0, 1), (1, 2), (2, 0)):
        k = np.where((sT[:, a] > 0) != (sT[:, b] > 0))[0]; t = sT[k, a] / (sT[k, a] - sT[k, b]); q = P[k, a] + (P[k, b] - P[k, a]) * t[:, None]
        for i, z in zip(k, q): E[i].append(z)
    S = np.array([e for e in E if len(e) == 2]); N = N[[len(e) == 2 for e in E]]; d = np.cross(N, n); f = ((S[:, 1] - S[:, 0]) * d).sum(1) < 0; S[f] = S[f][:, ::-1]; return S
def voltas2(S, u, xs, ys):
    A = np.stack([S @ u, S[..., 2]], -1); D = np.zeros((len(ys), len(xs) + 1), int)
    for (x0, y0), (x1, y1) in A:
        if y0 == y1: continue
        r = np.where((ys >= min(y0, y1)) & (ys < max(y0, y1)))[0]
        if len(r): x = x0 + (x1 - x0) * (ys[r] - y0) / (y1 - y0); np.add.at(D, (r, np.searchsorted(xs, x)), 1 if y1 > y0 else -1)
    return D.cumsum(1)[:, :-1]
if __name__ == '__main__':
    c = Corpo(sys.argv[1]); Z = np.load(sys.argv[2]); on = [str(x) for x in Z['novos']]; M = Z['MN'][-1]; casos = [a.split('=') for a in sys.argv[4:]]; fig, ax = plt.subplots(2, len(casos), figsize=(5.2 * len(casos), 9.6), dpi=90); ax = ax.reshape(2, -1)
    J = dict(zip('LR', Z['artic']))
    for j, l in enumerate('LR'):
        H, K, A = [np.array(x) / 1000 for x in J[l]]; w = lambda b, p: M[on.index(f'{b}.{l}')][:3, :3] @ p + M[on.index(f'{b}.{l}')][:3, 3]; H1, K1, K2, A1 = w('coxa', H), w('coxa', K), w('canela', K), w('canela', A); u = (K1 - H1) * [1, 1, 0]; u /= np.linalg.norm(u); n = np.cross(u, [0, 0, 1]); xs = np.arange(-.16, .36, .001) + H1 @ u; ys = np.arange(-.01, .50, .001)
        for k, (nome, onde) in enumerate(casos):
            if onde == 'tet': X, T = Z['x'].astype(float), Z['pele']
            else: f, ch = onde.rsplit(':', 1); X, T = np.load(f)[ch].astype(float), c.T
            W = np.abs(voltas2(segs(X, T, H1, n), u, xs, ys)); I = np.ones(W.shape + (3,)); I[W == 1] = (.62, .83, .52); I[W >= 2] = (.88, .25, .2); a = ax[j, k]; a.imshow(I, origin='lower', extent=[xs[0], xs[-1], ys[0], ys[-1]]); a.set_title(f'{nome} perna {"ED"[j]}: vermelho {(W >= 2).sum() / 100:.0f} cm² de {(W >= 1).sum() / 100:.0f}'); a.plot([p @ u for p in (H1, K1)], [H1[2], K1[2]], 'k-o', lw=1, ms=3); a.plot([p @ u for p in (K2, A1)], [K2[2], A1[2]], 'k-o', lw=1, ms=3); a.set_xticks([]); a.set_yticks([])
    plt.tight_layout(); plt.savefig(sys.argv[3]); print('CORTE_OK')
