"""A simulação cabe nas regras do jogo? Ajusta ossos (até 4 por ponto) e formas corretivas (shape keys) à perna simulada e mede a diferença, quadro a quadro.
  Vale para este movimento: os pesos saem dele. python3 src/agachar/fundo/ajuste.py <simulacao.npz> <caminho.npz> <saida.npz>"""
import sys; import numpy as np; from scipy.optimize import nnls
Z, C = np.load(sys.argv[1]), np.load(sys.argv[2]); r = Z['reg']; p = C['rep'][r]; V = Z['V'][:, r].astype(float); nF = len(V); H0 = C['V'][0][r].astype(float); d0 = H0 - V[0]; s0 = np.clip(1 - np.arange(nF) / 6, 0, 1); V += (s0 ** 2 * (3 - 2 * s0))[:, None, None] * d0   # em pé, o alvo é o Kumo de hoje: ninguém muda o Parado
PF = np.ones(nF); PF[0] = 4  # o quadro em pé pesa mais
nm = [str(x) for x in C['nomes']]; base = ['hips', 'spine', 'chest', 'tail_01', 'tail_02', 'tail_03', 'tail_04', 'tail_05', 'foot.L', 'foot.R']; novos = [str(x) for x in Z['novos']]
M = np.concatenate([C['M'][:, [nm.index(b) for b in base]], Z['MN']], 1); N = base + novos; ph = np.c_[p, np.ones(len(p))]; X = np.einsum('fbij,vj->vfbi', M[:, :, :3], ph)   # onde cada osso levaria cada ponto
mov = np.linalg.norm(V - V[0], axis=2).max(0); lado = np.where(p[:, 0] > -.11, 'L', 'R')
def ls(A, b): k = A.shape[1]; return nnls(np.r_[A, 2e-3 * np.eye(k)], np.r_[b, np.zeros(k)], maxiter=100 * k)[0]   # mínimos quadrados sem peso negativo
def pesos(bs, n=4):
    W = np.zeros((len(p), len(N)))
    for v in range(len(p)):
        ok = [i for i in bs if not (N[i].endswith(('.L', '.R')) and N[i][-1] != lado[v])]; A = np.concatenate([(X[v][:, ok] * PF[:, None, None]).transpose(0, 2, 1).reshape(-1, len(ok)), np.full((1, len(ok)), 10.)]); b = np.r_[(V[:, v] * PF[:, None]).ravel(), 10.]; w = ls(A, b)
        if (w > 1e-6).sum() > n: k = np.argsort(-w)[:n]; w = np.zeros(len(ok)); w[k] = ls(A[:, k], b)
        W[v, ok] = w / w.sum()
    return W
def erro(Y, nome):
    e = np.linalg.norm(Y - V, axis=2) * 1000; m = mov > .02; q = lambda f: f"{e[f][m].mean():.1f}/{np.percentile(e[f][m], 95):.0f}/{e[f][m].max():.0f}"; print(f'{nome:44s} média/p95/máx em mm:', ' '.join(f'{round(100*f/(nF-1))}%: {q(f)}' for f in (0, 6, 12, 18, 24)), '| todos', f'{e[:, m].mean():.1f}/{np.percentile(e[:, m], 95):.0f}/{e[:, m].max():.0f}'); return e
sm = lambda W: np.einsum('vb,vfbi->fvi', W, X); so3 = [i for i, n in enumerate(N) if not n.startswith('joelho')]; W1 = pesos(so3); erro(sm(W1), 'pivô no centro, sem osso auxiliar'); W2 = pesos(range(len(N))); Y2 = sm(W2); erro(Y2, 'pivô no centro + osso do joelho')
def chaves(W, qs):
    Y = sm(W); R = np.einsum('vb,fbij->fvij', W, M[:, :, :3, :3]); D = [np.einsum('vij,vj->vi', np.linalg.pinv(R[q], rcond=.05), V[q] - Y[q]) for q in qs]; O = Y.copy(); S = np.zeros((nF, len(qs)))
    for s, sel in (('L', lado == 'L'), ('R', lado == 'R')):
        for f in range(nF): E = np.stack([np.einsum('vij,vj->vi', R[f][sel], d[sel]) for d in D], 2); a = nnls(E.reshape(-1, len(qs)), (V[f] - Y[f])[sel].ravel())[0]; a = np.minimum(a, 1.2); O[f][sel] += E @ a; S[f] = a
    return O, D, S
FI = {}
for qs in ([24], [12, 24], [8, 16, 24]): O, D, Sx = chaves(W2, qs); FI[len(qs)] = O; e = erro(O, f'+ {len(qs)} forma(s) corretiva(s) por perna'); print('   quanto de cada forma:', [[round(float(x), 2) for x in Sx[f]] for f in (0, 6, 12, 18, 24)])
np.savez(sys.argv[3], Y=FI[2].astype(np.float32), Y3=FI[3].astype(np.float32), Y2=Y2.astype(np.float32), alvo=V.astype(np.float32), W=W2.astype(np.float32), ossos=np.array(N), reg=r); print('AJUSTE_OK')
